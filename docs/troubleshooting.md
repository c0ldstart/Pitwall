# Troubleshooting

This guide covers common things to check when setting up and using Pitwall.

## Pitwall does not start

Make sure you are in the Pitwall project folder and have installed the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Pitwall requires **Python 3.11 or newer**. To check your Python version:

```powershell
py --version
```

If installation fails, read the terminal error for the package that failed to install and include it when reporting the issue.

## Python cannot find a module

The dependencies may not be installed in the environment used to start Pitwall.

From the project folder, run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Using the same environment for both commands helps ensure Pitwall can find the installed packages.

## The 3D car is blank or unavailable

The interactive car requires the local Three.js asset and a working WebGL setup.

Check that:

- The `assets/vendor/three_pitwall.js` file exists in your project folder.
- You downloaded or cloned the complete repository, including the `assets` folder.
- Your graphics setup supports WebGL.

If the scene still does not load, include your operating system, graphics hardware, and any error message when opening an issue. A 2D blueprint may be shown when the local 3D asset is unavailable.

## A telemetry channel is unavailable

Some channels are intentionally missing from certain demo laps or sessions. For example, DRS may be unavailable during wet practice.

Pitwall marks missing channels instead of filling them with zeroes. Try another session or lap if you want to inspect that channel.

## The pit-window simulation does not appear

Make sure **Driver A** and **Driver B** are different drivers. The current pit-window simulator requires two different drivers.

## CSV exports did not appear where expected

Choose a folder in the **Export CSV files** dialog and check that you have permission to write to it.

Pitwall uses fixed filenames for CSV exports and never replaces existing files or symbolic links. If the export is refused, choose a different folder or move the existing files. If an export fails partway through, check the files listed in the warning; they may be incomplete.

## A PDF report is missing or does not open

Try saving the report to a folder where you have write permission, then check that the resulting PDF opens.

PDF export still needs further testing across systems. If it fails, report your operating system, the session selected, where you attempted to save the file, and any error message you saw.

## Reporting an issue

When opening a bug report, include:

- Your operating system and Python version
- The Pitwall version or commit, if known
- What you were trying to do
- The steps needed to reproduce the problem
- What you expected and what happened instead
- Any relevant error message or screenshot

Please do not include passwords, API keys, tokens, or other private information.

Report security vulnerabilities privately using the [Security Policy](../SECURITY.md).
