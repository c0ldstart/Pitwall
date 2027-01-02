"""Checks for the locally bundled car scene."""

from pathlib import Path

from car_showcase import build_f1_car_3d_html


def test_car_scene_uses_local_bundle_and_has_webgl_fallback():
    html = build_f1_car_3d_html(
        "#4C9AFF", "#E10600", "VER #1", "NOR #4", "Australian GP"
    )
    bundle = Path(__file__).resolve().parents[1] / "assets" / "vendor" / "three_pitwall.js"
    assert bundle.is_file()
    assert 'src="three_pitwall.js"' in html
    assert "window.PITWALL_THREE" in html
    assert "WebGL2 context could not be initialized" in html
    assert "https://" not in html


def test_car_scene_escapes_closing_script_in_labels():
    html = build_f1_car_3d_html(
        "#4C9AFF", "#E10600", "</script><script>alert(1)</script>", "NOR", "Demo"
    )
    assert "</script><script>alert(1)" not in html
    assert "<\\/script>" in html


def test_car_scene_rejects_css_in_color_values():
    html = build_f1_car_3d_html(
        'red; color:expression(1)', '#E10600', 'VER', 'NOR', 'Demo'
    )
    assert 'red; color:expression(1)' not in html
    assert 'background:#4C9AFF' in html


def test_car_scene_can_embed_the_local_library_without_file_access():
    html = build_f1_car_3d_html(
        "#4C9AFF", "#E10600", "VER", "NOR", "Demo",
        three_script='window.test = "</ScRiPt>";',
    )
    assert 'src="three_pitwall.js"' not in html
    assert 'window.test = "<\\/ScRiPt>";' in html
