# Data and Methodology

Pitwall provides tools for exploring Formula 1 telemetry and race strategy. Its current datasets are generated for demonstration and are not real Formula 1 session recordings.

This guide explains where the data comes from, how the main calculations work, and what their limits are.

## Data sources

Pitwall currently uses locally generated demo data for its 2024 and 2025 seasons. The application does not fetch live or historical telemetry.

The demo datasets include:

- Drivers and session timing
- Lap telemetry
- Circuit coordinates and elevation
- Tyre stints and race pace
- Season calendars

Driver names, teams, and event names provide context for the demonstration. Their presence does not make the generated telemetry or strategy data historical.

## Reproducibility

Pitwall generates data from the selected season, event, session, driver, and lap. Repeating a selection within the same application run produces consistent results.

**Current limitation:** Lap telemetry uses Python's built-in `hash()` to seed part of its random generation. Because Python can randomize hashes between processes, the same selection may produce different telemetry after restarting the application. Cross-run reproducibility is not guaranteed until this seed is replaced with a stable one.

## Telemetry synchronization

Driver laps can contain samples at different distances. Before comparison, Pitwall aligns them to a shared distance grid:

1. It finds the distance range covered by both laps.
2. It creates a grid at approximately **5-metre intervals** within that range.
3. It interpolates continuous channels, including speed, throttle, brake, and available RPM.
4. It matches discrete channels, such as gear and available DRS, to the nearest sample.

Continuous channels use **PCHIP interpolation** when enough samples are available. With fewer points, the calculation falls back to linear interpolation.

The comparison does not extrapolate beyond the shared distance range. The final grid interval may be shorter than 5 metres so that it reaches the end of the overlap.

## Delta calculation

Pitwall uses this convention:

**Delta = Time B − Time A**

- A **positive** delta means Driver A has taken less time to reach that point.
- A **negative** delta means Driver B has taken less time.
- A delta near zero means the drivers reached that point in approximately the same time.

Pitwall estimates elapsed time from speed over distance using trapezoidal integration. The cumulative delta starts at zero at the beginning of the shared distance range.

The result is an estimate based on the synchronized speed data. It should not be treated as an official timing measurement.

### 10-metre breakdown

The Telemetry Lab can show a breakdown at approximately 10-metre intervals. It includes cumulative delta and the change in delta across each interval, helping identify where one driver gains or loses time.

## Missing channels

Pitwall marks unavailable channels as missing instead of replacing them with zeroes.

For example, DRS may be unavailable in a wet demo session, and RPM may be omitted from a selected lap. If an optional channel is unavailable for either driver, the synchronized comparison marks that channel unavailable for both drivers.

A missing value means there is no usable comparison for that channel. It does not mean the driver used zero throttle, zero RPM, or no DRS.

## Driver and corner comparisons

Driver Comparison uses the synchronized telemetry and predefined circuit sections to present lap, sector, and corner metrics.

For each corner, Pitwall estimates:

- **Entry speed:** Average speed in a window around the corner start.
- **Apex speed:** Minimum speed within the defined corner range.
- **Exit speed:** Average speed in a window around the corner exit.
- **Braking point:** The first point in the braking window where brake input reaches at least 10%.
- **Corner delta:** The estimated time difference across the corner.

These values depend on the defined corner boundaries, sampling grid, and generated telemetry. They are useful for comparing demo laps, not for describing a real driver's technique.

## Track analysis

Pitwall displays schematic circuit maps and elevation views. Track colouring can represent time delta, speed difference, braking, or throttle.

The 2D analysis divides the synchronized lap into track segments and associates telemetry values with their positions on the schematic circuit. The 3D view combines the schematic track and elevation data with the selected metric.

Circuit geometry and elevation are illustrative. They should not be used for surveying, navigation, or precise vehicle modelling.

## Tyre wear estimates

Pitwall estimates tyre degradation for each driver stint using **ordinary least squares (OLS)** linear regression.

It fits lap time against tyre age after excluding pit-in and pit-out laps. A slope is calculated when there are at least three clean laps and tyre age varies within the stint.

The slope is expressed as an estimated change in lap time per lap of tyre age. An R² value indicates how closely the fitted line describes the selected demo data. If there is not enough suitable data, the estimate is marked unavailable.

Lap time can be influenced by more than tyre wear. Even with real data, a simple linear slope would not isolate every factor affecting pace.

## Pit-window simulation

The Race Strategy workspace includes a simplified **one-stop undercut and overcut simulator**.

It uses the generated race-lap data together with selected pit laps, tyre compounds, and model assumptions to estimate how two strategies might compare. The current interface uses a fixed **22-second pit loss** for each driver.

The model uses predefined compound pace offsets and degradation rates. Its results are scenarios based on those assumptions—not predictions of an actual race.

The simulation does not represent every race variable, such as safety cars, traffic, changing weather, overtaking difficulty, or unexpected incidents.

## Performance insights

Performance Insights are generated from the calculated demo telemetry and corner comparisons. They highlight areas that may be worth investigating and can link back to the corresponding location in the Telemetry Lab.

An insight is a prompt for further inspection, not proof of a cause or an official engineering conclusion.

## Exports

Pitwall can export telemetry, corner, and driver comparison data as CSV files. It can also generate an HTML engineering report for PDF export.

Exported values are derived from the selected demo session and the calculations described above. They inherit the same assumptions and limitations as the views in the application.

## Summary of limitations

- Data is synthetic, not live or historical telemetry.
- Lap telemetry is not currently guaranteed to reproduce exactly across application restarts.
- Circuit layouts and elevation are schematic.
- Delta and corner metrics are estimates based on interpolated samples.
- Tyre degradation uses a simplified linear model.
- Strategy results depend on fixed assumptions and do not capture all race conditions.
- Results are intended for demonstration and learning, not professional race decisions.
