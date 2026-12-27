"""Offline session analysis shared by the desktop workspaces."""

from calculations import (
    build_csv_exports, build_timing_tower_from_laps, calculate_interval_lap_deltas,
    compute_corner_metrics, compute_driver_comparison_metrics,
    compute_stint_degradation, compute_track_segment_deltas,
    generate_engineering_insights, synchronize_telemetry,
)
from demo_data import (
    generate_lap_telemetry, generate_race_strategy_laps,
    generate_session_grid_laps, get_circuit_xy, get_fastest_lap_number,
)


def analyze_session(season, gp, session, driver_a, driver_b, lap_a=None, lap_b=None):
    """Build a consistent set of synthetic session results for every workspace."""
    lap_a = lap_a if lap_a is not None else get_fastest_lap_number(season, gp, session, driver_a)
    lap_b = lap_b if lap_b is not None else get_fastest_lap_number(season, gp, session, driver_b)
    first = generate_lap_telemetry(season, gp, session, driver_a, lap_a)
    second = generate_lap_telemetry(season, gp, session, driver_b, lap_b)
    sync = synchronize_telemetry(first, second)
    frame = sync["synced_df"]
    corners = compute_corner_metrics(frame, first["circuit"].corners)
    comparison = compute_driver_comparison_metrics(frame, first, second, corners)
    track = get_circuit_xy(first["circuit"])
    strategy = generate_race_strategy_laps(season, gp, driver_a, driver_b)
    return {
        "lap_a": first, "lap_b": second, "sync": sync, "frame": frame,
        "corners": corners, "comparison": comparison, "track": track,
        "segments": compute_track_segment_deltas(frame, track),
        "intervals": calculate_interval_lap_deltas(first, second, interval_m=10),
        "insights": generate_engineering_insights(frame, corners, sync["availability"], driver_a, driver_b),
        "tower": build_timing_tower_from_laps(generate_session_grid_laps(season, gp, session)),
        "strategy": strategy,
        "degradation": compute_stint_degradation(strategy["laps_df"]),
        "exports": build_csv_exports(frame, corners, comparison),
    }
