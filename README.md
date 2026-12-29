<p align="center">
  <img src="assets/pitwall.svg" alt="pitwall logo" width="600">
</p>


                                              

<p align="center">
<img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white">&nbsp;<img src="https://img.shields.io/badge/Formula_1-Telemetry-E10600?style=flat-square&logo=f1&logoColor=white">&nbsp;<img src="https://img.shields.io/badge/License-GPLv3-2EA44F?style=flat-square&logo=gnu&logoColor=white">
</p>

##

                                                
**Pitwall** is a Formula 1 telemetry and race analysis project. Compare drivers, trace where lap time is gained or lost, explore circuits, and test strategy decisions - all in one place.

> Pitwall is in early development and currently uses offline demo data.

## Inside Pitwall

### 3D Car Showcase

Explore a schematic Formula 1 car in 3D. Hover or click components to inspect them, switch camera views, and use the airflow, dimensions, and exploded-view controls.

### Overview

Start with a 20-driver timing tower. Pick two drivers and see how they stack up across a session.

### Telemetry Lab

Get into the details of a lap. Compare speed, throttle, braking, gears, RPM, and DRS on a shared distance scale. Jump to a corner, add a ghost driver, or inspect the delta in 10-metre intervals.

### Driver Comparison

See where two drivers differ across sectors and corners—from braking and entry speed to the apex and exit.

### Track Analysis

Explore a circuit through 2D maps and a 3D elevation view. Colour the track by time delta, speed difference, braking, or throttle.

### Race Strategy

Look at stint timelines and tyre degradation, then experiment with pit windows to see how an undercut or overcut could change the race.

### Performance Insights

Find the moments that shaped the comparison, with observations linked to positions on the track.

### Reports

Export telemetry, corner, and comparison data as CSV files or generate an engineering report as a PDF.

Use the top navigation or the Workspaces menu to switch tools. Pitwall also includes dark and light themes, layout density settings, and keyboard shortcuts (`Ctrl+1`–`Ctrl+7`).

## Getting Started

You'll need **Python 3.11 or newer**.

Clone the repository:

```bash
git clone https://github.com/c0ldstart/Pitwall.git
cd Pitwall
```

On Windows, open PowerShell in the project folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The 3D car uses WebGL. If your graphics setup cannot run the scene, Pitwall displays a fallback message.

## A Note on the Data

Pitwall currently runs on deterministic demo data, so the same selection produces the same results. It does not use live or historical Formula 1 telemetry.

**Delta = Time B − Time A.** A positive delta means Driver A is ahead. If a channel is unavailable, Pitwall marks it as missing instead of filling it with zeroes.

## Documentation

- [User Guide](docs/user-guide.md) - Learn your way around Pitwall.
- [Data and Methodology](docs/data-and-methodology.md) - Understand the data, calculations, and limitations.
- [Troubleshooting](docs/troubleshooting.md) - Find help with setup and common issues.
- [Architecture](docs/architecture.md) - Explore how the project fits together.

## Project Status

Pitwall is in early development. It need further testing across different systems.

See the [Changelog](CHANGELOG.md) for a detailed history of updates.

## Security

Found a security vulnerability? Please report it privately instead of opening a public issue.

See our [Security Policy](SECURITY.md) for details.

## Contributing

Found a bug or have an idea for Pitwall? Whether it’s a fix, a feature, or a documentation improvement, contributions are welcome.

Read the [Contributing Guide](CONTRIBUTING.md) to get started.

## License

Pitwall is licensed under the [General Public License v3.0](LICENSE.md).
