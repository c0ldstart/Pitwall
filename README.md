# Pitwall

**Your race engineering workstation.**

 Pitwall is a Formula 1 telemetry analysis platform built with Python, designed to explore race data, visualize driver performance, compare lap times, analyze speed and telemetry traces, and uncover insights from on-track performance.

> Pitwall is in early development. Its current datasets are deterministic, offline demos—not real Formula 1 telemetry.

## What's available

- **Home:** Inspect a schematic 2D car blueprint and open any workspace from the launch panel.
- **Session selection:** Explore demo sessions and 24-round calendars for the 2024 and 2025 seasons.
- **Overview:** View a 20-driver demo timing tower and select drivers for comparison.
- **Telemetry Lab:** Compare synchronized channels, select laps and a ghost driver, jump to corners, and inspect a 10 m delta breakdown.
- **Driver Comparison:** Examine lap and sector metrics alongside corner entry, apex, and exit data.
- **Track Analysis:** Inspect schematic 2D metric maps and a 3D elevation view.
- **Race Strategy:** Explore stints, tyre degradation estimates, and a one-stop pit-window simulation.
- **Performance Insights:** Review evidence-backed findings and jump to their positions in the telemetry lab.
- **Reports:** Export CSV files and a PDF engineering dossier.

Dark and light themes, three text densities, and Ctrl+1 through Ctrl+7 workspace shortcuts are available. The interactive 3D car landing experience, exploded view, and 3D airflow and dimension overlays are not yet implemented. This version's desktop interface and PDF export still need runtime verification.

## Get started on Windows

Install Python 3.11 or newer, open PowerShell in the `pitwall` folder, and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Pitwall opens in its own desktop window and runs its demo data offline. Interactive charts are displayed inside the application.

## Understanding the data

Demo data is generated consistently for the same session and driver selection. Delta is calculated as **Time B − Time A**: a positive value means Driver A is ahead. When a channel is unavailable, Pitwall marks it as missing instead of replacing it with zero.

## Built with

Python, PySide6, Plotly, Pandas, NumPy, and SciPy.

## License

Pitwall is licensed under the [GNU General Public License v3.0](LICENSE.md).
See [NOTICE](NOTICE.md) for copyright and third-party licensing information.
