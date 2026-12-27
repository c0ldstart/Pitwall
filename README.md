# Pitwall

A desktop Formula 1 engineering workstation, it uses offline, deterministic demonstration data and does not contain real F1 telemetry.

## Run on Windows

Install Python 3.11 or newer, then in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Pitwall runs in a desktop window. It does not need Streamlit or a server. Plotly is rendered inside Qt WebEngine and is bundled locally by the Python package.

## Current port status

The desktop foundation includes a 2024/2025 session selector, demo timing tower, driver comparison, and interactive synchronized telemetry graphs. The remaining workspaces and the 3D car are not yet ported; their navigation entries are clearly marked. Original GPiq-Lab calculation and demonstration data modules are included for the migration.

Delta is Time B minus Time A: a positive result means Driver A is ahead. Missing channels are identified as unavailable, never replaced with zero.
