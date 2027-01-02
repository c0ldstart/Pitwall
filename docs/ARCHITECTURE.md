# Architecture

Pitwall is a Formula 1 telemetry and race analysis application built with Python. It combines a PySide6 interface with an offline demo data engine, analysis functions, and interactive visualizations.

## How it fits together

Pitwall follows a simple flow:

1. The user selects a season, Grand Prix, session, and drivers.
2. The demo data engine generates the selected session data.
3. The analysis layer calculates telemetry comparisons, corner metrics, strategy data, and insights.
4. The interface presents the results across Pitwall's workspaces.
5. Users can export the analysis as CSV files or a PDF report.

All session data is currently synthetic and generated offline.

## Project structure

| File | Responsibility |
| --- | --- |
| `main.py` | Application entry point, main window, navigation, session controls, home screen, and Telemetry Lab |
| `desktop_views.py` | Track Analysis, Race Strategy, Performance Insights, and Reports workspaces |
| `analysis_model.py` | Brings data generation and calculations together for the selected session |
| `demo_data.py` | Generates deterministic demo telemetry, session grids, circuit coordinates, and race strategy data |
| `season_data.py` | Defines available seasons, calendars, drivers, circuits, and sessions |
| `calculations.py` | Synchronizes telemetry and calculates comparisons, corner metrics, strategy estimates, insights, and exports |
| `csv_export.py` | Saves the three CSV datasets without replacing existing filesystem entries |
| `charts.py` | Creates interactive Plotly charts for telemetry, circuits, and strategy |
| `car_showcase.py` | Builds the interactive 3D car scene and its controls |
| `webengine.py` | Restricts embedded views to local documents and rendering resources |
| `blueprint.py` | Provides the schematic car blueprint used as a fallback |
| `styles.py` | Shared visual styling and colour values |
| `assets/` | Contains the Pitwall logo and locally bundled Three.js files |
| `tests/` | Contains regression checks for analysis, navigation, and the car showcase |

## Interface

The application uses **PySide6** for its window, navigation, controls, tables, and dialogs.

Pitwall has seven analysis workspaces:

- Overview
- Telemetry Lab
- Driver Comparison
- Track Analysis
- Race Strategy
- Performance Insights
- Reports

The home screen provides access to these workspaces and the interactive car showcase.

## Data and analysis

`analysis_model.py` acts as the bridge between the selected session and the workspaces. It calls the demo data and calculation modules, then returns a collection of results used throughout the application.

Telemetry is synchronized by distance before comparison. The delta convention used throughout Pitwall is:

**Delta = Time B − Time A**

A positive delta means Driver A is ahead. Unavailable telemetry channels are marked as missing rather than treated as zero.

Strategy results and circuit views are based on simulated data. They are intended for exploring the interface and analysis workflow, not for drawing conclusions about real Formula 1 sessions.

## Visualizations

Pitwall uses **Plotly** for telemetry traces, circuit views, and strategy charts. These are displayed in embedded web views within the application.

The car showcase uses **Three.js** to render an interactive schematic car. The Three.js dependency is included in `assets/vendor/`, so the car scene does not need to download it at runtime.

Each visualization uses a separate off-the-record Qt WebEngine profile and an allowlist for its generated HTML file. The car HTML embeds the bundled script, so local-file subresource access is unnecessary. Reports do not execute JavaScript; PDF export is handled by the native application.

The application also includes a 2D blueprint fallback if the local 3D asset is unavailable. A working WebGL setup is needed for the interactive 3D scene.

## Reports and exports

The analysis layer prepares CSV data for telemetry, corners, and driver comparisons. The CSV writer uses exclusive file creation to reject existing files or links. The Reports workspace also creates an HTML engineering report that can be saved as a PDF.

## Tests

The `tests/` directory includes checks for:

- Demo analysis and missing telemetry channels
- Chart and strategy simulation generation
- Workspace navigation and theme controls
- Local 3D asset use and car scene input handling
- Embedded WebEngine URL and permission restrictions, local script isolation, and native PDF output

Some interface tests use simulated web views. They do not replace testing the real charts, 3D scene, and PDF export in a running application.

## Current limitations

- Pitwall does not currently use live or historical Formula 1 telemetry.
- Circuit layouts, elevation views, and strategy results are schematic or simulated.
- Full application behavior, 3D rendering, and PDF exports need further testing across systems.
