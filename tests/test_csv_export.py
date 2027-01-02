"""Regression tests for non-destructive CSV exports."""
from pathlib import Path

import pytest

from csv_export import write_csv_exports


DATA = {
    "telemetry_csv": "speed,brake\r\n200,50\r\n",
    "corners_csv": "corner,delta\nT1,0.02\n",
    "comparison_csv": "driver,sector\nVER,S1\n",
}


def test_exports_use_fixed_names_and_preserve_bytes(tmp_path):
    result = write_csv_exports(tmp_path, DATA)
    assert [path.name for path in result] == ["telemetry.csv", "corners.csv", "comparison.csv"]
    for path, content in zip(result, DATA.values()):
        assert path.read_bytes() == content.encode("utf-8")


def test_existing_file_refuses_entire_export(tmp_path):
    existing = tmp_path / "corners.csv"
    existing.write_bytes(b"previous analysis")
    with pytest.raises(FileExistsError, match="corners.csv"):
        write_csv_exports(tmp_path, DATA)
    assert existing.read_bytes() == b"previous analysis"
    assert list(tmp_path.iterdir()) == [existing]


def test_existing_directory_refuses_entire_export(tmp_path):
    occupied = tmp_path / "comparison.csv"
    occupied.mkdir()
    with pytest.raises(FileExistsError, match="comparison.csv"):
        write_csv_exports(tmp_path, DATA)
    assert list(tmp_path.iterdir()) == [occupied]


@pytest.mark.parametrize("dangling", [False, True])
def test_symbolic_link_refuses_export(tmp_path, dangling):
    destination = tmp_path / "export"
    destination.mkdir()
    outside = tmp_path / "outside.txt"
    if not dangling:
        outside.write_bytes(b"untouched")
    link = destination / "telemetry.csv"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links are not available on this system")
    with pytest.raises(FileExistsError, match="telemetry.csv"):
        write_csv_exports(destination, DATA)
    assert link.is_symlink()
    assert list(destination.iterdir()) == [link]
    if dangling:
        assert not outside.exists()
    else:
        assert outside.read_bytes() == b"untouched"


def test_unexpected_export_keys_are_rejected_before_writing(tmp_path):
    with pytest.raises(ValueError, match="unexpected entries"):
        write_csv_exports(tmp_path, {**DATA, "../unsafe_csv": "bad"})
    assert not list(tmp_path.iterdir())


def test_file_created_after_preflight_is_not_overwritten(tmp_path, monkeypatch):
    original_open = Path.open
    occupied = tmp_path / "corners.csv"

    def racing_open(path, mode="r", *args, **kwargs):
        if path == occupied and mode == "xb":
            with original_open(path, "xb") as competing_file:
                competing_file.write(b"concurrent export")
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", racing_open)
    with pytest.raises(OSError, match="corners.csv already exists") as error:
        write_csv_exports(tmp_path, DATA)
    assert "telemetry.csv" in str(error.value)
    assert occupied.read_bytes() == b"concurrent export"
    assert (tmp_path / "telemetry.csv").read_bytes() == DATA["telemetry_csv"].encode("utf-8")
    assert not (tmp_path / "comparison.csv").exists()


def test_link_created_after_preflight_is_not_followed(tmp_path, monkeypatch):
    destination = tmp_path / "export"
    destination.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_bytes(b"untouched")
    probe = tmp_path / "probe"
    try:
        probe.symlink_to(outside)
        probe.unlink()
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links are not available on this system")

    original_open = Path.open
    link = destination / "telemetry.csv"

    def racing_open(path, mode="r", *args, **kwargs):
        if path == link and mode == "xb":
            path.symlink_to(outside)
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", racing_open)
    with pytest.raises(OSError, match="telemetry.csv already exists"):
        write_csv_exports(destination, DATA)
    assert link.is_symlink()
    assert outside.read_bytes() == b"untouched"
    assert list(destination.iterdir()) == [link]


def test_export_action_warns_instead_of_reporting_success(tmp_path, monkeypatch):
    from types import SimpleNamespace

    pytest.importorskip("PySide6.QtWebEngineCore")
    from desktop_views import DesktopViews, QFileDialog, QMessageBox

    existing = tmp_path / "telemetry.csv"
    existing.write_bytes(b"previous analysis")
    warnings = []
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *_: str(tmp_path))
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: warnings.append(args[-1]))
    monkeypatch.setattr(QMessageBox, "information", lambda *_: pytest.fail("Unexpected success message"))
    view = SimpleNamespace(owner=None, data={"exports": DATA})

    DesktopViews.export_csv(view)

    assert len(warnings) == 1 and "telemetry.csv" in warnings[0]
    assert existing.read_bytes() == b"previous analysis"
    assert list(tmp_path.iterdir()) == [existing]
