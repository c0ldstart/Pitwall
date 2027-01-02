# Changelog

Notable changes to Pitwall are documented here.

## [Unreleased]

### 2027-01-02

- Made CSV exports refuse occupied filenames, including symbolic links, and use exclusive file creation to prevent overwrites during concurrent exports. Added clear failure messages and regression tests.
- Added weekly Dependabot checks for Python packages and GitHub Actions, plus automated Python dependency vulnerability audits.
- Restricted embedded Qt WebEngine views to their generated local documents, with isolated off-the-record profiles and explicit permission denials. Kept interactive graphics enabled only where needed and moved report printing to the native PDF export. Removed the unsupported browser chart-image download control and added WebEngine security regression tests.

### 2026-12-29

- Unified application and car control buttons around the borderless navigation style.
- Made 3D car mouse interaction opt-in so the home page can scroll over the car by default.
- Sized the Workspaces tab to its label and matched secondary button styling to navigation controls.
- Increased the size and emphasis of the main navigation tabs while keeping the workspace menu centered.
- Made the session selector more compact with tighter spacing and aligned controls.
- Refined button sizing and keyboard focus, removed excess outlines from the car controls and navigation, and simplified workspace cards.
- Centered the workstation title in the header and sized the navigation bar to its controls.
- Reduced button padding and removed default outlines, while retaining hover, pressed and keyboard focus feedback.
- Simplified the top navigation and grouped the remaining tools under a Workspaces menu.
- Centered the top navigation and kept its workspace menu readable across window sizes.
- Replaced the theme dropdown with a one-click sun/moon button, with accessible labels and tooltips for both modes.
- Improved button styling and text readability across the home screen and 3D car controls.

### 2026-12-28

- An interactive 3D Formula 1 car showcase on the home screen, with component inspection, camera presets, airflow and dimension overlays, an exploded view, auto-orbit, and reset controls.
- A locally bundled Three.js dependency for the car scene, including its MIT license notice.
- A quick-launch dock and workspace cards for opening the seven analysis areas.
- A contributing guide and security policy.
- Regression checks for the car scene, including local asset use and escaping of labels.
- Reworked the interface around a top navigation bar and a shared session selector.
- Updated the home screen, workspace cards, telemetry controls, and layout for different window sizes.
- Refined spacing, typography, scrollbars, focus states, and control alignment across the interface.
- Removed the prominent offline-demo badge and banner while retaining demo labels in session selectors and reports.
- Clarified simulated-data labels in the strategy charts.
- Added the Pitwall wordmark to the application and adapted it for light mode.
- Refreshed the README with the logo, badges, setup instructions, 3D car controls, and project information.
- Expanded `.gitignore` to exclude common local credential files, secret folders, SSH files, and private keys.

### Notes

- The 3D scene requires a working WebGL-capable graphics setup and shows a fallback message if it cannot start.
- The application interface, 3D rendering, and PDF export need further testing across systems.
- All telemetry and race data currently comes from deterministic offline demos.

## [v0.1] - 2026-12-28

First pre-release of Pitwall.

### Added

- **Home:** A schematic 2D car blueprint and links to the workspaces.
- **Overview:** A 20-driver timing tower with Driver A and Driver B selection.
- **Telemetry Lab:** Synchronized telemetry traces, lap and ghost-driver selection, corner jumps, a distance cursor, and a 10-metre delta breakdown.
- **Driver Comparison:** Lap and sector metrics, plus corner entry, apex, and exit analysis.
- **Track Analysis:** Schematic 2D circuit maps and a 3D elevation view with telemetry-based colouring.
- **Race Strategy:** Stint timelines, tyre degradation estimates, and a one-stop pit-window simulation.
- **Performance Insights:** Findings linked to positions in the telemetry lab.
- **Reports:** CSV exports and a print-ready engineering report with PDF export.
- Demo sessions and 24-round calendars for the 2024 and 2025 seasons.
- Dark and light themes, three layout density settings, and workspace keyboard shortcuts.
- GPL-3.0 licensing and an initial copyright notice.

### Data and limitations

- Session data is simulated and generated deterministically; it is not live or historical Formula 1 telemetry.
- Delta is calculated as **Time B − Time A**. A positive value means Driver A is ahead.
- Unavailable telemetry channels are marked as missing rather than filled with zeroes.
- The interface and PDF export were not fully verified at the time of this release.

[Unreleased]: https://github.com/c0ldstart/Pitwall/compare/v0.1...main
[v0.1]: https://github.com/c0ldstart/Pitwall/releases/tag/v0.1
