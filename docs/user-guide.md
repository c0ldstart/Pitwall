# User Guide

Pitwall brings telemetry, driver comparisons, circuit analysis, and race strategy together in one place.

The current version uses **synthetic demo data**. Results are for exploring Pitwall's tools and do not represent real Formula 1 sessions.

## Starting Pitwall

From the project folder, run:

```powershell
.\.venv\Scripts\python.exe main.py
```

If you haven't set up Pitwall yet, follow the installation steps in the [README](../README.md).

## Selecting a session

Use the session controls near the top of the window to choose:

- **Season**
- **Grand Prix**
- **Session**
- **Driver A**
- **Driver B**

Your selections provide the context for the analysis workspaces. Changing a selection updates the available data and results.

## Navigating Pitwall

Use the top navigation to open **Home**, **Overview**, or **Telemetry**. The **Workspaces** menu contains the remaining analysis tools.

You can also use these keyboard shortcuts:

| Shortcut | Workspace |
| --- | --- |
| `Ctrl+1` | Overview |
| `Ctrl+2` | Telemetry Lab |
| `Ctrl+3` | Driver Comparison |
| `Ctrl+4` | Track Analysis |
| `Ctrl+5` | Race Strategy |
| `Ctrl+6` | Performance Insights |
| `Ctrl+7` | Reports |

The home screen also has a quick-launch selector and workspace cards.

## Home and the 3D car

The home screen contains an interactive schematic Formula 1 car.

Select **Enable car interaction** above the car to use its mouse controls. Select **Disable car interaction** to scroll over the car again.

Use the car controls to:

- Switch between camera views.
- Hover over or select components for inspection.
- Show airflow and dimension overlays.
- Explore the car in an exploded view.
- Use auto-orbit or reset the view.

The interactive scene requires a working WebGL setup. See [Troubleshooting](troubleshooting.md) if it does not appear.

## Overview

Overview shows a timing tower for the selected session.

Select a driver in the table, then use the buttons above it to set that driver as **Driver A** or **Driver B**. You can also open the season calendar from this workspace.

## Telemetry Lab

Telemetry Lab compares the selected drivers' laps along a shared distance scale.

Use its controls to:

- Choose a lap for each driver.
- Add a ghost driver.
- Jump to a turn.
- Move the distance cursor.
- Open the 10-metre delta breakdown.

Available traces include speed, delta, throttle, brake, gear, RPM, and DRS. Some channels may be unavailable for a selected demo session or lap.

Pitwall uses:

**Delta = Time B − Time A**

A positive delta means Driver A is ahead at that point; a negative delta means Driver B is ahead.

## Driver Comparison

Open Driver Comparison to review lap and sector metrics alongside corner entry, apex, exit, braking, and delta information.

The figures are calculated from generated demo telemetry. See [Data and Methodology](data-and-methodology.md) for details.

## Track Analysis

Choose a map view and a metric to explore the circuit.

Available metrics include time delta, speed delta, braking, and throttle. You can switch between a 2D track view and a 3D elevation view.

The circuit layouts and elevation are schematic.

## Race Strategy

Race Strategy provides three views:

- **Stint timeline** — review the generated tyre stints.
- **Tyre wear and lap pace** — inspect lap pace and degradation estimates.
- **Pit window simulation** — compare a simplified one-stop scenario.

For the simulation, select different drivers, choose their pit laps and tyre compounds, and compare the projected results. The current interface uses a fixed 22-second pit loss for each driver.

These are simulated scenarios, not predictions of a real race.

## Performance Insights

Performance Insights highlights findings from the current comparison.

Double-click a finding to open its location in Telemetry Lab.

## Reports and exports

In the Reports workspace:

- Select **Export CSV files** and choose a folder to save telemetry, corner, and comparison data.
- Select **Save report as PDF** and choose where to save the engineering report.

**CSV files use fixed names.** Pitwall will refuse to replace an existing file or symbolic link. Choose a new folder or move the earlier exports before saving again. If a write fails partway through, Pitwall lists any files created during that attempt.

PDF export needs further testing across systems. Check that the saved file opens and contains the expected report.

## Appearance

Use the sun or moon button in the header to switch between light and dark themes.

The density selector changes the interface text density:

- **Standard**
- **Compact**
- **Focused**

## More information

- [Data and Methodology](data-and-methodology.md)
- [Troubleshooting](troubleshooting.md)
- [Architecture](architecture.md)
