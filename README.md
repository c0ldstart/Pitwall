# Pitwall

**Your desktop race engineering workstation.**

Pitwall is a Formula 1-inspired desktop application for exploring telemetry, comparing drivers, and analyzing race performance.

> Pitwall is in early development. Its current datasets are deterministic, offline demos—not real Formula 1 telemetry.

## What's Available

- **Session Selection:** Explore demo sessions from the 2024 and 2025 seasons.
- **Overview:** View a 20-driver demo timing tower.
- **Telemetry Lab:** Compare synchronized speed, time delta, throttle, and braking traces.
- **Driver Comparison:** Examine lap, sector, and performance metrics side by side.

Track Analysis, Race Strategy, Performance Insights, Reports, and the 3D car experience are planned and are not yet available.

## Get Started on Windows

Install Python 3.11 or newer, open PowerShell in the `pitwall` folder, and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Pitwall opens in its own desktop window and runs its demo data offline. Interactive charts are displayed inside the application.

## Understanding the Data

Demo data is generated consistently for the same session and driver selection. Delta is calculated as **Time B − Time A**: a positive value means Driver A is ahead. When a channel is unavailable, Pitwall marks it as missing instead of replacing it with zero.
