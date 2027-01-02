"""Write Pitwall's CSV exports without replacing existing filesystem entries."""
from pathlib import Path


_EXPORT_FILES = (
    ("telemetry_csv", "telemetry.csv"),
    ("corners_csv", "corners.csv"),
    ("comparison_csv", "comparison.csv"),
)


def write_csv_exports(directory, exports):
    """Create the three CSV files exclusively in the selected directory.

    Existing files, directories and links are never replaced. If a write fails
    after creation has started, report any new files rather than deleting paths
    that may have changed in the meantime.
    """
    if set(exports) != {key for key, _ in _EXPORT_FILES}:
        raise ValueError("The CSV export data is missing or contains unexpected entries.")
    if any(not isinstance(exports[key], str) for key, _ in _EXPORT_FILES):
        raise ValueError("The CSV export data is invalid.")

    # Encode before creating anything and use binary mode to preserve CSV
    # line endings on both Windows and Linux.
    payloads = [(filename, exports[key].encode("utf-8")) for key, filename in _EXPORT_FILES]
    directory = Path(directory).resolve(strict=True)
    if not directory.is_dir():
        raise NotADirectoryError("Choose a folder for the CSV exports.")

    conflicts = []
    for filename, _ in payloads:
        try:
            (directory / filename).lstat()
        except FileNotFoundError:
            continue
        conflicts.append(filename)
    if conflicts:
        raise FileExistsError(
            "The selected folder already contains: " + ", ".join(conflicts)
            + ". Choose a different folder or move the existing files. No files were changed."
        )

    created = []
    for filename, content in payloads:
        try:
            # Exclusive creation closes the race between checking and opening.
            # It also rejects symlinks (including dangling links) at the target.
            with (directory / filename).open("xb") as file:
                created.append(filename)
                file.write(content)
        except OSError as exc:
            if isinstance(exc, FileExistsError):
                message = f"{filename} already exists. Choose a different folder."
            else:
                message = f"Could not save {filename}: {exc.strerror or exc}"
            if created:
                message += "\nFiles created during this attempt may be incomplete: " + ", ".join(created) + "."
            raise OSError(message) from exc

    return tuple(directory / filename for filename in created)
