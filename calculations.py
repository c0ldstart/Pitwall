"""Pure telemetry synchronization, delta integration, corner extraction, and report builders."""

from __future__ import annotations

import html
from datetime import datetime
from typing import Any

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.stats import linregress

DELTA_CONVENTION = "Delta = Time_B - Time_A (positive = Driver A ahead, negative = Driver B ahead)"


def format_lap_time(seconds: float | None) -> str:
    if seconds is None or np.isnan(seconds):
        return "N/A"
    mins = int(seconds // 60)
    rem = seconds - mins * 60
    return f"{mins}:{rem:06.3f}"


def format_delta(seconds: float | None, precision: int = 3) -> str:
    if seconds is None or np.isnan(seconds):
        return "N/A"
    sign = "+" if seconds > 0 else ("-" if seconds < 0 else "")
    return f"{sign}{abs(seconds):.{precision}f} s"


def validate_comparison_selection(
    driver_a: str,
    driver_b: str,
    lap_a: int,
    lap_b: int,
) -> dict[str, Any]:
    if driver_a == driver_b and lap_a == lap_b:
        return {
            "is_identical": True,
            "message": (
                f"Driver A and Driver B both reference {driver_a} Lap {lap_a}. "
                "Deltas will be 0.000 s. Select a different driver or lap for a meaningful comparison."
            ),
        }
    return {"is_identical": False, "message": ""}


def _interp_continuous(src_dist: np.ndarray, src_vals: np.ndarray, grid: np.ndarray) -> np.ndarray:
    # Deduplicate monotonic distance points defensively
    order = np.argsort(src_dist)
    x = src_dist[order]
    y = src_vals[order]
    unique_mask = np.concatenate([[True], np.diff(x) > 1e-6])
    x = x[unique_mask]
    y = y[unique_mask]
    if len(x) < 4:
        return np.interp(grid, x, y)
    interpolator = PchipInterpolator(x, y, extrapolate=False)
    return interpolator(grid)


def _interp_discrete(src_dist: np.ndarray, src_vals: np.ndarray, grid: np.ndarray) -> np.ndarray:
    order = np.argsort(src_dist)
    x = src_dist[order]
    y = src_vals[order]
    idx = np.searchsorted(x, grid, side="left")
    idx = np.clip(idx, 0, len(x) - 1)
    left = np.clip(idx - 1, 0, len(x) - 1)
    choose_left = np.abs(grid - x[left]) < np.abs(x[idx] - grid)
    nearest_idx = np.where(choose_left, left, idx)
    return y[nearest_idx]


def synchronize_telemetry(
    lap_a_data: dict[str, Any],
    lap_b_data: dict[str, Any],
    step_m: float = 5.0,
) -> dict[str, Any]:
    """Interpolate Driver A and Driver B telemetry onto a shared distance grid without extrapolation."""
    df_a = lap_a_data["telemetry"]
    df_b = lap_b_data["telemetry"]

    min_d = max(float(df_a["Distance_m"].min()), float(df_b["Distance_m"].min()))
    max_d = min(float(df_a["Distance_m"].max()), float(df_b["Distance_m"].max()))
    if max_d <= min_d:
        raise ValueError("Telemetry distance ranges do not overlap; cannot synchronize without extrapolation.")

    grid = np.arange(min_d, max_d, step_m, dtype=float)
    if grid[-1] < max_d:
        grid = np.append(grid, max_d)

    dist_a = df_a["Distance_m"].to_numpy(dtype=float)
    dist_b = df_b["Distance_m"].to_numpy(dtype=float)

    speed_a = _interp_continuous(dist_a, df_a["Speed_kmh"].to_numpy(dtype=float), grid)
    speed_b = _interp_continuous(dist_b, df_b["Speed_kmh"].to_numpy(dtype=float), grid)
    thr_a = np.clip(_interp_continuous(dist_a, df_a["Throttle_pct"].to_numpy(dtype=float), grid), 0.0, 100.0)
    thr_b = np.clip(_interp_continuous(dist_b, df_b["Throttle_pct"].to_numpy(dtype=float), grid), 0.0, 100.0)
    brk_a = np.clip(_interp_continuous(dist_a, df_a["Brake_pct"].to_numpy(dtype=float), grid), 0.0, 100.0)
    brk_b = np.clip(_interp_continuous(dist_b, df_b["Brake_pct"].to_numpy(dtype=float), grid), 0.0, 100.0)
    gear_a = _interp_discrete(dist_a, df_a["Gear"].to_numpy(dtype=float), grid).astype(int)
    gear_b = _interp_discrete(dist_b, df_b["Gear"].to_numpy(dtype=float), grid).astype(int)

    # Optional channels: RPM and DRS
    rpm_a_valid = not df_a["RPM"].isna().all()
    rpm_b_valid = not df_b["RPM"].isna().all()
    rpm_available = rpm_a_valid and rpm_b_valid
    if rpm_available:
        rpm_a = _interp_continuous(dist_a, df_a["RPM"].to_numpy(dtype=float), grid)
        rpm_b = _interp_continuous(dist_b, df_b["RPM"].to_numpy(dtype=float), grid)
    else:
        rpm_a = np.full_like(grid, np.nan)
        rpm_b = np.full_like(grid, np.nan)

    drs_a_valid = not df_a["DRS"].isna().all()
    drs_b_valid = not df_b["DRS"].isna().all()
    drs_available = drs_a_valid and drs_b_valid
    if drs_available:
        drs_a = _interp_discrete(dist_a, df_a["DRS"].to_numpy(dtype=float), grid)
        drs_b = _interp_discrete(dist_b, df_b["DRS"].to_numpy(dtype=float), grid)
    else:
        drs_a = np.full_like(grid, np.nan)
        drs_b = np.full_like(grid, np.nan)

    # Cumulative delta via trapezoidal integration: dt = ds * (1/v_B - 1/v_A)
    va_ms = np.maximum(speed_a / 3.6, 1.0)
    vb_ms = np.maximum(speed_b / 3.6, 1.0)
    integrand = (1.0 / vb_ms) - (1.0 / va_ms)
    ds = np.diff(grid)
    delta_step = 0.5 * (integrand[:-1] + integrand[1:]) * ds
    delta_s = np.concatenate([[0.0], np.cumsum(delta_step)])

    # Integrated elapsed times for hover inspection
    t_a_grid = np.concatenate([[0.0], np.cumsum(0.5 * ((1.0 / va_ms[:-1]) + (1.0 / va_ms[1:])) * ds)])
    t_b_grid = np.concatenate([[0.0], np.cumsum(0.5 * ((1.0 / vb_ms[:-1]) + (1.0 / vb_ms[1:])) * ds)])

    synced_df = pd.DataFrame(
        {
            "Distance_m": grid,
            "Time_A_s": t_a_grid,
            "Time_B_s": t_b_grid,
            "Delta_s": delta_s,
            "Speed_A_kmh": speed_a,
            "Speed_B_kmh": speed_b,
            "Throttle_A_pct": thr_a,
            "Throttle_B_pct": thr_b,
            "Brake_A_pct": brk_a,
            "Brake_B_pct": brk_b,
            "Gear_A": gear_a,
            "Gear_B": gear_b,
            "RPM_A": rpm_a,
            "RPM_B": rpm_b,
            "DRS_A": drs_a,
            "DRS_B": drs_b,
        }
    )

    availability = {
        "Speed": {"available": True, "provenance": f"Interpolated ({step_m:.0f} m PCHIP grid)"},
        "Throttle": {"available": True, "provenance": f"Interpolated ({step_m:.0f} m PCHIP grid)"},
        "Brake": {"available": True, "provenance": f"Interpolated ({step_m:.0f} m PCHIP grid)"},
        "Gear": {"available": True, "provenance": f"Interpolated ({step_m:.0f} m nearest step)"},
        "RPM": {
            "available": rpm_available,
            "provenance": f"Interpolated ({step_m:.0f} m PCHIP grid)" if rpm_available else "Unavailable on selected lap",
        },
        "DRS": {
            "available": drs_available,
            "provenance": f"Interpolated ({step_m:.0f} m nearest step)" if drs_available else "Unavailable (disabled / wet)",
        },
        "Delta": {"available": True, "provenance": "Estimated (trapezoidal integration of 1/v)"},
    }

    return {
        "synced_df": synced_df,
        "availability": availability,
        "step_m": step_m,
        "overlap_range_m": (min_d, max_d),
    }


def calculate_interval_lap_deltas(
    lap_a_data: dict[str, Any],
    lap_b_data: dict[str, Any],
    interval_m: float = 10.0,
) -> pd.DataFrame:
    """Calculate cumulative and per-interval time delta between Driver A and Driver B every N meters."""
    if interval_m <= 0:
        raise ValueError("interval_m must be strictly positive.")

    sync_res = synchronize_telemetry(lap_a_data, lap_b_data, step_m=interval_m)
    df = sync_res["synced_df"]
    delta_s = df["Delta_s"].to_numpy(dtype=float)
    interval_delta = np.concatenate([[0.0], np.diff(delta_s)])
    speed_diff = df["Speed_A_kmh"].to_numpy(dtype=float) - df["Speed_B_kmh"].to_numpy(dtype=float)

    a_code = lap_a_data["driver"].code
    b_code = lap_b_data["driver"].code
    advantage = np.where(
        interval_delta > 0.0002,
        a_code,
        np.where(interval_delta < -0.0002, b_code, "Even"),
    )

    return pd.DataFrame(
        {
            "Distance_m": df["Distance_m"],
            "Time_A_s": df["Time_A_s"],
            "Time_B_s": df["Time_B_s"],
            "Delta_s": delta_s,
            "Interval_Delta_s": interval_delta,
            "Speed_A_kmh": df["Speed_A_kmh"],
            "Speed_B_kmh": df["Speed_B_kmh"],
            "Speed_Diff_kmh": speed_diff,
            "Advantage": advantage,
        }
    )


def calculate_lap_by_lap_interval_deltas(
    lap_pairs: list[tuple[dict[str, Any], dict[str, Any]]],
    interval_m: float = 10.0,
) -> dict[str, pd.DataFrame]:
    """Compute 10 m interval time deltas across multiple lap-by-lap pairs in a session."""
    summary_rows: list[dict[str, Any]] = []
    interval_frames: list[pd.DataFrame] = []

    for idx, (lap_a_data, lap_b_data) in enumerate(lap_pairs, start=1):
        a_code = lap_a_data["driver"].code
        b_code = lap_b_data["driver"].code
        df_int = calculate_interval_lap_deltas(lap_a_data, lap_b_data, interval_m=interval_m)
        df_tagged = df_int.copy()
        df_tagged.insert(0, "Lap_Pair", idx)
        df_tagged.insert(1, "Lap_A", int(lap_a_data["lap_number"]))
        df_tagged.insert(2, "Lap_B", int(lap_b_data["lap_number"]))
        interval_frames.append(df_tagged)

        max_gain_idx = int(df_int["Interval_Delta_s"].idxmax())
        max_loss_idx = int(df_int["Interval_Delta_s"].idxmin())
        net_delta = float(df_int["Delta_s"].iloc[-1])
        adv = a_code if net_delta > 0.002 else (b_code if net_delta < -0.002 else "Even")

        summary_rows.append(
            {
                "Pair": f"#{idx}",
                f"{a_code} Lap": f"L{lap_a_data['lap_number']} ({format_lap_time(lap_a_data['lap_time_s'])})",
                f"{b_code} Lap": f"L{lap_b_data['lap_number']} ({format_lap_time(lap_b_data['lap_time_s'])})",
                "Net Δt (B-A)": format_delta(net_delta),
                f"Best {interval_m:.0f}m Gain ({a_code})": (
                    f"{df_int.loc[max_gain_idx, 'Interval_Delta_s']:+.4f} s @ {df_int.loc[max_gain_idx, 'Distance_m']:.0f} m"
                ),
                f"Best {interval_m:.0f}m Gain ({b_code})": (
                    f"{-df_int.loc[max_loss_idx, 'Interval_Delta_s']:+.4f} s @ {df_int.loc[max_loss_idx, 'Distance_m']:.0f} m"
                ),
                "Advantage": adv,
            }
        )

    intervals_df = pd.concat(interval_frames, ignore_index=True) if interval_frames else pd.DataFrame()
    return {
        "summary_df": pd.DataFrame(summary_rows),
        "intervals_df": intervals_df,
    }


def compute_corner_metrics(synced_df: pd.DataFrame, corners: tuple[Any, ...]) -> pd.DataFrame:
    """Extract corner entry, minimum apex, exit speed, braking point, and corner delta."""
    rows = []
    dist = synced_df["Distance_m"].to_numpy()
    for c in corners:
        entry_mask = (dist >= c.start_m - 25.0) & (dist <= c.start_m + 10.0)
        corner_mask = (dist >= c.start_m) & (dist <= c.exit_m)
        exit_mask = (dist >= c.exit_m - 15.0) & (dist <= c.exit_m + 20.0)
        brake_window = (dist >= max(0.0, c.start_m - 55.0)) & (dist <= c.apex_m)

        if not np.any(corner_mask):
            continue

        entry_a = float(synced_df.loc[entry_mask, "Speed_A_kmh"].mean()) if np.any(entry_mask) else float(synced_df.loc[corner_mask, "Speed_A_kmh"].iloc[0])
        entry_b = float(synced_df.loc[entry_mask, "Speed_B_kmh"].mean()) if np.any(entry_mask) else float(synced_df.loc[corner_mask, "Speed_B_kmh"].iloc[0])

        min_a = float(synced_df.loc[corner_mask, "Speed_A_kmh"].min())
        min_b = float(synced_df.loc[corner_mask, "Speed_B_kmh"].min())

        exit_a = float(synced_df.loc[exit_mask, "Speed_A_kmh"].mean()) if np.any(exit_mask) else float(synced_df.loc[corner_mask, "Speed_A_kmh"].iloc[-1])
        exit_b = float(synced_df.loc[exit_mask, "Speed_B_kmh"].mean()) if np.any(exit_mask) else float(synced_df.loc[corner_mask, "Speed_B_kmh"].iloc[-1])

        # Braking initiation point where brake exceeds 10%
        bw_df = synced_df.loc[brake_window]
        brk_pts_a = bw_df.loc[bw_df["Brake_A_pct"] >= 10.0, "Distance_m"]
        brk_pts_b = bw_df.loc[bw_df["Brake_B_pct"] >= 10.0, "Distance_m"]
        brake_m_a = float(brk_pts_a.iloc[0]) if len(brk_pts_a) > 0 else np.nan
        brake_m_b = float(brk_pts_b.iloc[0]) if len(brk_pts_b) > 0 else np.nan

        delta_start = float(np.interp(c.start_m, dist, synced_df["Delta_s"].to_numpy()))
        delta_end = float(np.interp(c.exit_m, dist, synced_df["Delta_s"].to_numpy()))
        corner_delta = delta_end - delta_start

        if abs(corner_delta) < 0.004:
            adv = "Even"
        elif corner_delta > 0:
            adv = "Driver A"
        else:
            adv = "Driver B"

        rows.append(
            {
                "Turn": f"T{c.number}",
                "Corner": c.name,
                "Start_m": round(c.start_m, 1),
                "Apex_m": round(c.apex_m, 1),
                "Exit_m": round(c.exit_m, 1),
                "Entry_A_kmh": round(entry_a, 1),
                "Entry_B_kmh": round(entry_b, 1),
                "Min_A_kmh": round(min_a, 1),
                "Min_B_kmh": round(min_b, 1),
                "Exit_A_kmh": round(exit_a, 1),
                "Exit_B_kmh": round(exit_b, 1),
                "Brake_A_m": round(brake_m_a, 1) if not np.isnan(brake_m_a) else np.nan,
                "Brake_B_m": round(brake_m_b, 1) if not np.isnan(brake_m_b) else np.nan,
                "Corner_Delta_s": round(corner_delta, 4),
                "Advantage": adv,
            }
        )

    return pd.DataFrame(rows)


def compute_driver_comparison_metrics(
    synced_df: pd.DataFrame,
    lap_a_data: dict[str, Any],
    lap_b_data: dict[str, Any],
    corner_df: pd.DataFrame,
) -> pd.DataFrame:
    """Build structured driver-vs-driver comparison table with explicit advantage tags."""
    a_code = lap_a_data["driver"].code
    b_code = lap_b_data["driver"].code

    def _adv_lower(va: float, vb: float, tol: float = 0.002) -> str:
        if abs(va - vb) <= tol:
            return "Even"
        return a_code if va < vb else b_code

    def _adv_higher(va: float, vb: float, tol: float = 0.2) -> str:
        if abs(va - vb) <= tol:
            return "Even"
        return a_code if va > vb else b_code

    max_spd_a = float(synced_df["Speed_A_kmh"].max())
    max_spd_b = float(synced_df["Speed_B_kmh"].max())
    avg_spd_a = float(synced_df["Speed_A_kmh"].mean())
    avg_spd_b = float(synced_df["Speed_B_kmh"].mean())

    full_thr_a = float((synced_df["Throttle_A_pct"] >= 98.0).mean() * 100.0)
    full_thr_b = float((synced_df["Throttle_B_pct"] >= 98.0).mean() * 100.0)
    heavy_brk_a = float((synced_df["Brake_A_pct"] >= 20.0).mean() * 100.0)
    heavy_brk_b = float((synced_df["Brake_B_pct"] >= 20.0).mean() * 100.0)

    valid_brk = corner_df.dropna(subset=["Brake_A_m", "Brake_B_m"])
    mean_brk_diff_m = float((valid_brk["Brake_A_m"] - valid_brk["Brake_B_m"]).mean()) if len(valid_brk) > 0 else 0.0
    mean_min_a = float(corner_df["Min_A_kmh"].mean()) if len(corner_df) > 0 else np.nan
    mean_min_b = float(corner_df["Min_B_kmh"].mean()) if len(corner_df) > 0 else np.nan
    mean_exit_a = float(corner_df["Exit_A_kmh"].mean()) if len(corner_df) > 0 else np.nan
    mean_exit_b = float(corner_df["Exit_B_kmh"].mean()) if len(corner_df) > 0 else np.nan

    rows = [
        {
            "Metric": "Lap Time",
            "Driver_A": format_lap_time(lap_a_data["lap_time_s"]),
            "Driver_B": format_lap_time(lap_b_data["lap_time_s"]),
            "Difference": format_delta(lap_b_data["lap_time_s"] - lap_a_data["lap_time_s"]),
            "Advantage": _adv_lower(lap_a_data["lap_time_s"], lap_b_data["lap_time_s"]),
            "Provenance": "Measured (Demo)",
        },
        {
            "Metric": "Sector 1",
            "Driver_A": f"{lap_a_data['sector_1_s']:.3f} s",
            "Driver_B": f"{lap_b_data['sector_1_s']:.3f} s",
            "Difference": format_delta(lap_b_data["sector_1_s"] - lap_a_data["sector_1_s"]),
            "Advantage": _adv_lower(lap_a_data["sector_1_s"], lap_b_data["sector_1_s"]),
            "Provenance": "Measured (Demo)",
        },
        {
            "Metric": "Sector 2",
            "Driver_A": f"{lap_a_data['sector_2_s']:.3f} s",
            "Driver_B": f"{lap_b_data['sector_2_s']:.3f} s",
            "Difference": format_delta(lap_b_data["sector_2_s"] - lap_a_data["sector_2_s"]),
            "Advantage": _adv_lower(lap_a_data["sector_2_s"], lap_b_data["sector_2_s"]),
            "Provenance": "Measured (Demo)",
        },
        {
            "Metric": "Sector 3",
            "Driver_A": f"{lap_a_data['sector_3_s']:.3f} s",
            "Driver_B": f"{lap_b_data['sector_3_s']:.3f} s",
            "Difference": format_delta(lap_b_data["sector_3_s"] - lap_a_data["sector_3_s"]),
            "Advantage": _adv_lower(lap_a_data["sector_3_s"], lap_b_data["sector_3_s"]),
            "Provenance": "Measured (Demo)",
        },
        {
            "Metric": "Maximum Speed",
            "Driver_A": f"{max_spd_a:.1f} km/h",
            "Driver_B": f"{max_spd_b:.1f} km/h",
            "Difference": f"{max_spd_a - max_spd_b:+.1f} km/h",
            "Advantage": _adv_higher(max_spd_a, max_spd_b),
            "Provenance": "Interpolated (5 m)",
        },
        {
            "Metric": "Average Speed",
            "Driver_A": f"{avg_spd_a:.1f} km/h",
            "Driver_B": f"{avg_spd_b:.1f} km/h",
            "Difference": f"{avg_spd_a - avg_spd_b:+.1f} km/h",
            "Advantage": _adv_higher(avg_spd_a, avg_spd_b),
            "Provenance": "Interpolated (5 m)",
        },
        {
            "Metric": "Mean Corner Min Speed",
            "Driver_A": f"{mean_min_a:.1f} km/h" if not np.isnan(mean_min_a) else "N/A",
            "Driver_B": f"{mean_min_b:.1f} km/h" if not np.isnan(mean_min_b) else "N/A",
            "Difference": f"{mean_min_a - mean_min_b:+.1f} km/h" if not np.isnan(mean_min_a) else "N/A",
            "Advantage": _adv_higher(mean_min_a, mean_min_b) if not np.isnan(mean_min_a) else "Even",
            "Provenance": "Interpolated (5 m)",
        },
        {
            "Metric": "Mean Corner Exit Speed",
            "Driver_A": f"{mean_exit_a:.1f} km/h" if not np.isnan(mean_exit_a) else "N/A",
            "Driver_B": f"{mean_exit_b:.1f} km/h" if not np.isnan(mean_exit_b) else "N/A",
            "Difference": f"{mean_exit_a - mean_exit_b:+.1f} km/h" if not np.isnan(mean_exit_a) else "N/A",
            "Advantage": _adv_higher(mean_exit_a, mean_exit_b) if not np.isnan(mean_exit_a) else "Even",
            "Provenance": "Interpolated (5 m)",
        },
        {
            "Metric": "Mean Braking Point Offset",
            "Driver_A": "Baseline" if abs(mean_brk_diff_m) < 0.5 else f"{mean_brk_diff_m:+.1f} m",
            "Driver_B": "Baseline" if abs(mean_brk_diff_m) < 0.5 else f"{-mean_brk_diff_m:+.1f} m",
            "Difference": f"{abs(mean_brk_diff_m):.1f} m later" if abs(mean_brk_diff_m) >= 0.5 else "0.0 m",
            "Advantage": "Even" if abs(mean_brk_diff_m) < 0.5 else (a_code if mean_brk_diff_m > 0 else b_code),
            "Provenance": "Estimated (Brake >= 10%)",
        },
        {
            "Metric": "Full Throttle Share (>=98%)",
            "Driver_A": f"{full_thr_a:.1f} %",
            "Driver_B": f"{full_thr_b:.1f} %",
            "Difference": f"{full_thr_a - full_thr_b:+.1f} pp",
            "Advantage": _adv_higher(full_thr_a, full_thr_b, tol=0.3),
            "Provenance": "Interpolated (5 m)",
        },
        {
            "Metric": "Braking Distance Share (>=20%)",
            "Driver_A": f"{heavy_brk_a:.1f} %",
            "Driver_B": f"{heavy_brk_b:.1f} %",
            "Difference": f"{heavy_brk_a - heavy_brk_b:+.1f} pp",
            "Advantage": _adv_lower(heavy_brk_a, heavy_brk_b, tol=0.3),
            "Provenance": "Interpolated (5 m)",
        },
    ]
    return pd.DataFrame(rows)


def compute_track_segment_deltas(
    synced_df: pd.DataFrame,
    track_xy: pd.DataFrame,
    n_segments: int = 90,
) -> pd.DataFrame:
    """Compute XY track segments colored by local time gain/loss d(Delta_s) plus brake, throttle, and speed heat."""
    max_d = float(synced_df["Distance_m"].max())
    edges = np.linspace(0.0, max_d, n_segments + 1)
    sync_dist = synced_df["Distance_m"].to_numpy()
    sync_delta = synced_df["Delta_s"].to_numpy()
    brk_a = synced_df["Brake_A_pct"].to_numpy()
    brk_b = synced_df["Brake_B_pct"].to_numpy()
    thr_a = synced_df["Throttle_A_pct"].to_numpy()
    thr_b = synced_df["Throttle_B_pct"].to_numpy()
    spd_a = synced_df["Speed_A_kmh"].to_numpy()
    spd_b = synced_df["Speed_B_kmh"].to_numpy()

    max_xy_d = float(synced_df["Distance_m"].max())
    xy_dist = np.append(track_xy["Distance_m"].to_numpy(), max_xy_d)
    xy_x = np.append(track_xy["X"].to_numpy(), float(track_xy["X"].iloc[0]))
    xy_y = np.append(track_xy["Y"].to_numpy(), float(track_xy["Y"].iloc[0]))

    rows = []
    for i in range(n_segments):
        d0, d1 = float(edges[i]), float(edges[i + 1])
        x0 = float(np.interp(d0, xy_dist, xy_x))
        y0 = float(np.interp(d0, xy_dist, xy_y))
        x1 = float(np.interp(d1, xy_dist, xy_x))
        y1 = float(np.interp(d1, xy_dist, xy_y))
        dt0 = float(np.interp(d0, sync_dist, sync_delta))
        dt1 = float(np.interp(d1, sync_dist, sync_delta))
        local_gain = dt1 - dt0

        if local_gain > 0.0025:
            leader = "Driver A"
        elif local_gain < -0.0025:
            leader = "Driver B"
        else:
            leader = "Neutral"

        seg_mask = (sync_dist >= d0) & (sync_dist <= d1)
        if np.any(seg_mask):
            b_a = float(np.max(brk_a[seg_mask]))
            b_b = float(np.max(brk_b[seg_mask]))
            t_a = float(np.mean(thr_a[seg_mask]))
            t_b = float(np.mean(thr_b[seg_mask]))
            v_diff = float(np.mean(spd_a[seg_mask] - spd_b[seg_mask]))
        else:
            mid = 0.5 * (d0 + d1)
            b_a = float(np.interp(mid, sync_dist, brk_a))
            b_b = float(np.interp(mid, sync_dist, brk_b))
            t_a = float(np.interp(mid, sync_dist, thr_a))
            t_b = float(np.interp(mid, sync_dist, thr_b))
            v_diff = float(np.interp(mid, sync_dist, spd_a - spd_b))

        rows.append(
            {
                "Segment": i + 1,
                "Start_m": round(d0, 1),
                "End_m": round(d1, 1),
                "X0": x0,
                "Y0": y0,
                "X1": x1,
                "Y1": y1,
                "Local_Delta_s": local_gain,
                "Leader": leader,
                "Brake_Heat_A_pct": round(b_a, 1),
                "Brake_Heat_B_pct": round(b_b, 1),
                "Brake_Max_pct": round(max(b_a, b_b), 1),
                "Throttle_Heat_A_pct": round(t_a, 1),
                "Throttle_Heat_B_pct": round(t_b, 1),
                "Throttle_Mean_pct": round(0.5 * (t_a + t_b), 1),
                "Speed_Diff_kmh": round(v_diff, 1),
            }
        )
    return pd.DataFrame(rows)


def build_timing_tower_from_laps(laps: list[dict[str, Any]]) -> pd.DataFrame:
    """Sort 20-driver session laps into a classified F1 timing tower with pole gaps."""
    if not laps:
        return pd.DataFrame()
    sorted_laps = sorted(laps, key=lambda item: float(item["lap_time_s"]))
    pole_s = float(sorted_laps[0]["lap_time_s"])
    rows = []
    for pos, lap in enumerate(sorted_laps, start=1):
        drv = lap["driver"]
        t_s = float(lap["lap_time_s"])
        gap_s = t_s - pole_s
        rows.append(
            {
                "Pos": pos,
                "Code": drv.code,
                "Number": int(drv.number),
                "Name": drv.name.replace(" (Demo)", ""),
                "Team": drv.team,
                "TeamColor": drv.team_color_dark,
                "BestLap_s": t_s,
                "BestLap_str": format_lap_time(t_s),
                "GapToPole_s": gap_s,
                "GapToPole_str": "POLE" if pos == 1 else f"+{gap_s:.3f} s",
                "S1_s": float(lap["sector_1_s"]),
                "S2_s": float(lap["sector_2_s"]),
                "S3_s": float(lap["sector_3_s"]),
                "Compound": str(lap["compound"]),
                "BestLapNumber": int(lap["lap_number"]),
                "Vmax_kmh": round(float(lap["telemetry"]["Speed_kmh"].max()), 1),
            }
        )
    return pd.DataFrame(rows)


def simulate_pit_window_what_if(
    laps_df: pd.DataFrame,
    driver_a: str,
    driver_b: str,
    pit_lap_a: int,
    to_compound_a: str,
    pit_loss_a_s: float,
    pit_lap_b: int,
    to_compound_b: str,
    pit_loss_b_s: float,
    deg_factor_a: float = 1.0,
    deg_factor_b: float = 1.0,
) -> dict[str, Any]:
    """Simulate 1-stop undercut/overcut race projections from clean baseline pace without mutating measured data."""
    compound_offset = {"SOFT": -0.68, "MEDIUM": 0.0, "HARD": 0.56}
    compound_deg = {"SOFT": 0.088, "MEDIUM": 0.056, "HARD": 0.032}

    total_laps = int(laps_df["LapNumber"].max())
    clean = laps_df[(~laps_df["PitInLap"]) & (~laps_df["PitOutLap"])]

    base_a_df = laps_df[laps_df["Driver"] == driver_a].sort_values("LapNumber")
    base_b_df = laps_df[laps_df["Driver"] == driver_b].sort_values("LapNumber")
    base_tot_a = float(base_a_df["LapTime_s"].sum())
    base_tot_b = float(base_b_df["LapTime_s"].sum())

    def _sim_driver(drv_df: pd.DataFrame, drv_code: str, pit_lap: int, new_comp: str, pit_loss_s: float, deg_factor: float) -> np.ndarray:
        drv_clean = clean[clean["Driver"] == drv_code]
        start_comp = str(drv_df["Compound"].iloc[0]) if not drv_df.empty else "MEDIUM"
        # Estimate base zero-deg fuel-neutral reference lap from clean lap 1 baseline
        ref_row = drv_clean.iloc[0] if not drv_clean.empty else drv_df.iloc[0]
        ref_lap_n = int(ref_row["LapNumber"])
        ref_age = int(ref_row["TyreLife"])
        ref_comp = str(ref_row["Compound"])
        fuel_ref = (total_laps - ref_lap_n) * 0.031
        deg_ref = (ref_age - 1) * compound_deg.get(ref_comp, 0.056) * deg_factor
        base_pace = float(ref_row["LapTime_s"]) - compound_offset.get(ref_comp, 0.0) - fuel_ref - deg_ref

        sim_times = np.zeros(total_laps, dtype=float)
        for lap in range(1, total_laps + 1):
            if lap <= pit_lap:
                comp = start_comp
                age = lap
            else:
                comp = new_comp
                age = lap - pit_lap
            fuel_eff = (total_laps - lap) * 0.031
            deg = (age - 1) * compound_deg.get(comp, 0.056) * deg_factor
            pit_pen = pit_loss_s if lap == pit_lap + 1 else 0.0
            sim_times[lap - 1] = base_pace + compound_offset.get(comp, 0.0) + fuel_eff + deg + pit_pen
        return sim_times

    sim_a = _sim_driver(base_a_df, driver_a, pit_lap_a, to_compound_a, pit_loss_a_s, deg_factor_a)
    sim_b = _sim_driver(base_b_df, driver_b, pit_lap_b, to_compound_b, pit_loss_b_s, deg_factor_b)

    lap_nums = np.arange(1, total_laps + 1)
    cum_base_gap = np.cumsum(base_b_df["LapTime_s"].to_numpy(dtype=float)) - np.cumsum(base_a_df["LapTime_s"].to_numpy(dtype=float))
    cum_sim_gap = np.cumsum(sim_b) - np.cumsum(sim_a)

    sim_df = pd.DataFrame(
        {
            "LapNumber": lap_nums,
            "LapTime_Sim_A": np.round(sim_a, 3),
            "LapTime_Sim_B": np.round(sim_b, 3),
            "Gap_Baseline_s": np.round(cum_base_gap, 3),
            "Gap_Simulated_s": np.round(cum_sim_gap, 3),
        }
    )

    sim_tot_a = float(np.sum(sim_a))
    sim_tot_b = float(np.sum(sim_b))
    baseline_gap_s = base_tot_b - base_tot_a
    sim_gap_s = sim_tot_b - sim_tot_a
    swing_s = sim_gap_s - baseline_gap_s

    return {
        "sim_df": sim_df,
        "base_total_a_s": round(base_tot_a, 2),
        "base_total_b_s": round(base_tot_b, 2),
        "sim_total_a_s": round(sim_tot_a, 2),
        "sim_total_b_s": round(sim_tot_b, 2),
        "baseline_gap_s": round(baseline_gap_s, 3),
        "simulated_gap_s": round(sim_gap_s, 3),
        "strategy_swing_s": round(swing_s, 3),
    }


def compute_stint_degradation(laps_df: pd.DataFrame) -> pd.DataFrame:
    """Fit linear OLS tyre degradation slope per driver stint, excluding pit in/out laps."""
    rows = []
    clean = laps_df.loc[(~laps_df["PitInLap"]) & (~laps_df["PitOutLap"])].copy()
    for (driver, stint, compound), grp in clean.groupby(["Driver", "Stint", "Compound"], sort=True):
        grp_sorted = grp.sort_values("TyreLife")
        x = grp_sorted["TyreLife"].to_numpy(dtype=float)
        y = grp_sorted["LapTime_s"].to_numpy(dtype=float)
        mean_lap = float(np.mean(y))
        best_lap = float(np.min(y))

        if len(grp_sorted) >= 3 and np.ptp(x) > 0:
            res = linregress(x, y)
            slope = float(res.slope)
            r2 = float(res.rvalue ** 2)
            status = "Model Estimate (Linear OLS)"
        else:
            slope = np.nan
            r2 = np.nan
            status = "Insufficient clean laps (<3)"

        rows.append(
            {
                "Driver": driver,
                "Stint": int(stint),
                "Compound": compound,
                "Laps": f"{int(grp_sorted['LapNumber'].min())}-{int(grp_sorted['LapNumber'].max())}",
                "Clean_Lap_Count": int(len(grp_sorted)),
                "Best_Lap_s": round(best_lap, 3),
                "Mean_Lap_s": round(mean_lap, 3),
                "Deg_Slope_s_per_lap": round(slope, 4) if not np.isnan(slope) else np.nan,
                "Fit_R2": round(r2, 3) if not np.isnan(r2) else np.nan,
                "Classification": status,
            }
        )
    return pd.DataFrame(rows)


def generate_engineering_insights(
    synced_df: pd.DataFrame,
    corner_df: pd.DataFrame,
    availability: dict[str, dict[str, Any]],
    driver_a_code: str,
    driver_b_code: str,
) -> list[dict[str, Any]]:
    """Produce deterministic, evidence-backed engineering insights from computed telemetry."""
    insights: list[dict[str, Any]] = []
    if corner_df.empty:
        return insights

    quality_label = (
        "High · Complete channels (5 m grid)"
        if availability["DRS"]["available"] and availability["RPM"]["available"]
        else "Moderate · Missing optional channel(s)"
    )

    # 1. Strongest corner gain for Driver A / Driver B
    best_a_row = corner_df.sort_values("Corner_Delta_s", ascending=False).iloc[0]
    if best_a_row["Corner_Delta_s"] > 0.005:
        insights.append(
            {
                "category": "Cornering Performance",
                "title": f"{driver_a_code} gains decisive time through {best_a_row['Turn']} ({best_a_row['Corner']})",
                "evidence": (
                    f"Minimum speed {best_a_row['Min_A_kmh']:.1f} vs {best_a_row['Min_B_kmh']:.1f} km/h; "
                    f"exit speed {best_a_row['Exit_A_kmh']:.1f} vs {best_a_row['Exit_B_kmh']:.1f} km/h."
                ),
                "track_position": f"{best_a_row['Turn']} · {best_a_row['Start_m']:.0f}–{best_a_row['Exit_m']:.0f} m",
                "target_distance_m": float(best_a_row["Apex_m"]),
                "zoom_window_m": (max(0.0, float(best_a_row["Start_m"]) - 70.0), float(best_a_row["Exit_m"]) + 90.0),
                "time_impact_s": float(best_a_row["Corner_Delta_s"]),
                "favored": driver_a_code,
                "confidence": quality_label,
            }
        )

    best_b_row = corner_df.sort_values("Corner_Delta_s", ascending=True).iloc[0]
    if best_b_row["Corner_Delta_s"] < -0.005:
        insights.append(
            {
                "category": "Cornering Performance",
                "title": f"{driver_b_code} outperforms through {best_b_row['Turn']} ({best_b_row['Corner']})",
                "evidence": (
                    f"Minimum speed {best_b_row['Min_B_kmh']:.1f} vs {best_b_row['Min_A_kmh']:.1f} km/h; "
                    f"exit speed {best_b_row['Exit_B_kmh']:.1f} vs {best_b_row['Exit_A_kmh']:.1f} km/h."
                ),
                "track_position": f"{best_b_row['Turn']} · {best_b_row['Start_m']:.0f}–{best_b_row['Exit_m']:.0f} m",
                "target_distance_m": float(best_b_row["Apex_m"]),
                "zoom_window_m": (max(0.0, float(best_b_row["Start_m"]) - 70.0), float(best_b_row["Exit_m"]) + 90.0),
                "time_impact_s": float(best_b_row["Corner_Delta_s"]),
                "favored": driver_b_code,
                "confidence": quality_label,
            }
        )

    # 2. Braking initiation differential on heavy braking corners
    brk_valid = corner_df.dropna(subset=["Brake_A_m", "Brake_B_m"]).copy()
    if not brk_valid.empty:
        brk_valid["Brake_Diff_m"] = brk_valid["Brake_A_m"] - brk_valid["Brake_B_m"]
        max_brk_row = brk_valid.reindex(brk_valid["Brake_Diff_m"].abs().sort_values(ascending=False).index).iloc[0]
        diff_m = float(max_brk_row["Brake_Diff_m"])
        if abs(diff_m) >= 2.0:
            later_drv = driver_a_code if diff_m > 0 else driver_b_code
            earlier_drv = driver_b_code if diff_m > 0 else driver_a_code
            insights.append(
                {
                    "category": "Braking Stability",
                    "title": f"{later_drv} brakes {abs(diff_m):.1f} m later into {max_brk_row['Turn']} ({max_brk_row['Corner']})",
                    "evidence": (
                        f"Brake >= 10% initiated at {max_brk_row['Brake_A_m']:.0f} m ({driver_a_code}) vs "
                        f"{max_brk_row['Brake_B_m']:.0f} m ({driver_b_code}); entry speed "
                        f"{max_brk_row['Entry_A_kmh']:.1f} vs {max_brk_row['Entry_B_kmh']:.1f} km/h."
                    ),
                    "track_position": f"{max_brk_row['Turn']} Braking Zone · {max_brk_row['Start_m']:.0f} m",
                    "target_distance_m": float(max_brk_row["Start_m"]),
                    "zoom_window_m": (max(0.0, float(max_brk_row["Start_m"]) - 90.0), float(max_brk_row["Apex_m"]) + 80.0),
                    "time_impact_s": float(max_brk_row["Corner_Delta_s"]),
                    "favored": later_drv if (diff_m * max_brk_row["Corner_Delta_s"]) >= 0 else earlier_drv,
                    "confidence": "High · Derived from 5 m brake trace",
                }
            )

    # 3. Exit traction / acceleration differential
    corner_df_copy = corner_df.copy()
    corner_df_copy["Exit_Diff_kmh"] = corner_df_copy["Exit_A_kmh"] - corner_df_copy["Exit_B_kmh"]
    top_exit = corner_df_copy.reindex(corner_df_copy["Exit_Diff_kmh"].abs().sort_values(ascending=False).index).iloc[0]
    exit_diff = float(top_exit["Exit_Diff_kmh"])
    if abs(exit_diff) >= 1.0:
        exit_leader = driver_a_code if exit_diff > 0 else driver_b_code
        insights.append(
            {
                "category": "Corner Exit & Traction",
                "title": f"{exit_leader} carries {abs(exit_diff):.1f} km/h higher exit speed out of {top_exit['Turn']}",
                "evidence": (
                    f"Exit speed {top_exit['Exit_A_kmh']:.1f} km/h ({driver_a_code}) vs "
                    f"{top_exit['Exit_B_kmh']:.1f} km/h ({driver_b_code}) onto subsequent straight."
                ),
                "track_position": f"{top_exit['Turn']} Exit · {top_exit['Exit_m']:.0f} m",
                "target_distance_m": float(top_exit["Exit_m"]),
                "zoom_window_m": (max(0.0, float(top_exit["Apex_m"]) - 40.0), float(top_exit["Exit_m"]) + 180.0),
                "time_impact_s": float(top_exit["Corner_Delta_s"]),
                "favored": exit_leader,
                "confidence": quality_label,
            }
        )

    # 4. Straight-line speed & DRS availability observation
    vmax_a = float(synced_df["Speed_A_kmh"].max())
    vmax_b = float(synced_df["Speed_B_kmh"].max())
    vmax_idx_a = int(synced_df["Speed_A_kmh"].idxmax())
    vmax_dist = float(synced_df.loc[vmax_idx_a, "Distance_m"])
    max_lap_d = float(synced_df["Distance_m"].max())
    drs_note = "DRS active on designated zones." if availability["DRS"]["available"] else "DRS unavailable in this session."
    spd_leader = driver_a_code if vmax_a >= vmax_b else driver_b_code
    total_delta = float(synced_df["Delta_s"].iloc[-1])
    insights.append(
        {
            "category": "Straight-Line Efficiency",
            "title": f"{spd_leader} records {abs(vmax_a - vmax_b):.1f} km/h higher peak speed",
            "evidence": (
                f"Peak speed {vmax_a:.1f} km/h ({driver_a_code}) vs {vmax_b:.1f} km/h ({driver_b_code}) "
                f"near {vmax_dist:.0f} m. {drs_note}"
            ),
            "track_position": f"Peak Velocity Trap · {vmax_dist:.0f} m",
            "target_distance_m": vmax_dist,
            "zoom_window_m": (max(0.0, vmax_dist - 350.0), min(max_lap_d, vmax_dist + 200.0)),
            "time_impact_s": total_delta,
            "favored": driver_a_code if total_delta >= 0 else driver_b_code,
            "confidence": quality_label,
        }
    )

    return insights


def build_csv_exports(
    synced_df: pd.DataFrame,
    corner_df: pd.DataFrame,
    comparison_df: pd.DataFrame,
) -> dict[str, str]:
    """Serialize analysis DataFrames into clean CSV strings."""
    return {
        "telemetry_csv": synced_df.to_csv(index=False),
        "corners_csv": corner_df.to_csv(index=False),
        "comparison_csv": comparison_df.to_csv(index=False),
    }


def build_print_report_html(
    season: str,
    gp: str,
    session: str,
    lap_a_data: dict[str, Any],
    lap_b_data: dict[str, Any],
    comparison_df: pd.DataFrame,
    corner_df: pd.DataFrame,
    insights: list[dict[str, Any]],
    logo_svg_light: str,
    portrait_a_uri: str = "",
    portrait_b_uri: str = "",
    livery_a_svg: str = "",
    livery_b_svg: str = "",
    included_sections: set[str] | None = None,
    ghost_summary: str = "",
    *,
    show_print_button: bool = True,
) -> str:
    """Build a self-contained print-ready HTML document for browser Print-to-PDF export with modular sections."""
    sections = included_sections if included_sections is not None else {"duel", "scorecard", "corners", "insights"}
    a_code = lap_a_data["driver"].code
    b_code = lap_b_data["driver"].code
    net_delta = lap_b_data["lap_time_s"] - lap_a_data["lap_time_s"]

    def _df_to_html_table(df: pd.DataFrame) -> str:
        headers = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
        body_rows = []
        for _, row in df.iterrows():
            cells = "".join(f"<td>{html.escape(str(val))}</td>" for val in row.values)
            body_rows.append(f"<tr>{cells}</tr>")
        return f"<table><thead><tr>{headers}</tr></thead><tbody>{''.join(body_rows)}</tbody></table>"

    insights_html = "".join(
        f"""
        <div class="insight-item">
          <div class="insight-meta">{html.escape(item['category'])} · {html.escape(item['track_position'])} · Impact: {format_delta(item['time_impact_s'])} · {html.escape(item['confidence'])}</div>
          <div class="insight-title">{html.escape(item['title'])}</div>
          <div class="insight-evidence">{html.escape(item['evidence'])}</div>
        </div>
        """
        for item in insights
    )

    portraits_html = ""
    if "duel" in sections and (portrait_a_uri or portrait_b_uri or livery_a_svg or livery_b_svg):
        img_a = f'<img src="{html.escape(portrait_a_uri)}" alt="{html.escape(a_code)}" class="drv-avatar" />' if portrait_a_uri else ""
        img_b = f'<img src="{html.escape(portrait_b_uri)}" alt="{html.escape(b_code)}" class="drv-avatar" />' if portrait_b_uri else ""
        portraits_html = (
            f'<div class="drv-strip">{img_a}{livery_a_svg}<span>{html.escape(a_code)}</span>'
            f'<span style="color:#64748B;">vs</span>{img_b}{livery_b_svg}<span>{html.escape(b_code)}</span></div>'
        )

    ghost_line = f"<div>Ghost Baseline: {html.escape(ghost_summary)}</div>" if ghost_summary else ""
    sec_num = 1
    body_sections: list[str] = []
    if "scorecard" in sections:
        body_sections.append(f"<h2>{sec_num}. Driver &amp; Sector Scorecard</h2>{_df_to_html_table(comparison_df)}")
        sec_num += 1
    if "corners" in sections:
        body_sections.append(f"<h2>{sec_num}. Corner-by-Corner Telemetry Breakdown</h2>{_df_to_html_table(corner_df)}")
        sec_num += 1
    if "insights" in sections:
        body_sections.append(f"<h2>{sec_num}. Evidence-Backed Engineering Findings</h2>{insights_html}")

    print_button = '<button class="print-btn" onclick="window.print()">Print / Save as PDF</button>' if show_print_button else ""
    generated_ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Pitwall Engineering Report — {html.escape(gp)} {html.escape(session)}</title>
  <style>
    @page {{ size: A4 landscape; margin: 12mm; }}
    body {{
      font-family: 'IBM Plex Sans', 'Segoe UI', Arial, sans-serif;
      color: #090B0E;
      background: #FFFFFF;
      margin: 24px;
      font-size: 12px;
      line-height: 1.45;
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      border-bottom: 2px solid #090B0E;
      padding-bottom: 10px;
      margin-bottom: 16px;
    }}
    .tagline {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 10px;
      letter-spacing: 0.14em;
      color: #475569;
      margin-top: 4px;
    }}
    .meta {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-align: right;
      color: #334155;
    }}
    .drv-strip {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      margin-top: 6px;
      font-weight: 600;
    }}
    .drv-avatar {{
      width: 28px;
      height: 28px;
      object-fit: cover;
      object-position: center top;
      border: 1px solid #CBD5E1;
      border-radius: 2px;
    }}
    .banner {{
      border: 1px solid #CBD5E1;
      background: #F8FAFC;
      padding: 8px 12px;
      margin-bottom: 16px;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
    }}
    h2 {{
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      border-bottom: 1px solid #CBD5E1;
      padding-bottom: 4px;
      margin: 18px 0 8px 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      font-variant-numeric: tabular-nums;
      margin-bottom: 14px;
    }}
    th, td {{
      border: 1px solid #CBD5E1;
      padding: 5px 7px;
      text-align: left;
    }}
    th {{
      background: #F1F5F9;
      font-weight: 600;
    }}
    .insight-item {{
      border: 1px solid #CBD5E1;
      padding: 8px 10px;
      margin-bottom: 8px;
      break-inside: avoid;
    }}
    .insight-meta {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 10px;
      color: #475569;
      margin-bottom: 3px;
    }}
    .insight-title {{
      font-weight: 600;
      margin-bottom: 2px;
    }}
    .print-btn {{
      padding: 6px 14px;
      border: 1px solid #090B0E;
      background: #090B0E;
      color: #FFFFFF;
      cursor: pointer;
      font-size: 12px;
      margin-bottom: 14px;
    }}
    @media print {{
      .print-btn {{ display: none; }}
      body {{ margin: 0; }}
    }}
  </style>
</head>
<body>
  {print_button}
  <div class="header">
    <div>
      {logo_svg_light}
      <div class="tagline">RACING, DECODED. · ENGINEERING SESSION REPORT</div>
    </div>
    <div class="meta">
      <div><strong>{html.escape(season)} · {html.escape(gp)} · {html.escape(session)}</strong></div>
      <div>{html.escape(a_code)} Lap {lap_a_data['lap_number']} vs {html.escape(b_code)} Lap {lap_b_data['lap_number']} · Net Δ {format_delta(net_delta)}</div>
      {ghost_line}
      <div>Generated: {generated_ts} · Data Source: OFFLINE DEMO DATASET</div>
      {portraits_html}
    </div>
  </div>
  <div class="banner">
    PROVENANCE NOTICE: All telemetry values in this report originate from Pitwall's deterministic offline demo dataset.
    Sign convention: {html.escape(DELTA_CONVENTION)}.
  </div>
  {"".join(body_sections)}
</body>
</html>
"""

