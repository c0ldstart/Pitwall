"""Plotly instrumentation chart builders for Pitwall (dual-theme + team colors + cursor sync)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from styles import get_palette

COMPOUND_COLORS = {
    "SOFT": "#E10600",
    "MEDIUM": "#E5C453",
    "HARD": "#F0F2F4",
    "INTERMEDIATE": "#36B37E",
}


def _apply_instrumentation_layout(fig: go.Figure, height: int, light_mode: bool = False) -> go.Figure:
    pal = get_palette(light_mode)
    fig.update_layout(
        height=height,
        paper_bgcolor=pal["bg_panel"],
        plot_bgcolor=pal["bg_main"],
        font=dict(family="IBM Plex Mono, monospace", size=11, color=pal["text_primary"]),
        margin=dict(l=64, r=20, t=28, b=38),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color=pal["text_secondary"]),
        ),
        hoverlabel=dict(
            bgcolor=pal["bg_secondary"],
            bordercolor=pal["border"],
            font=dict(family="IBM Plex Mono, monospace", size=11, color=pal["text_primary"]),
        ),
    )
    return fig


def build_telemetry_lab_figure(
    synced_df: pd.DataFrame,
    availability: dict[str, dict[str, Any]],
    selected_channels: list[str],
    driver_a_code: str,
    driver_b_code: str,
    lap_a_num: int,
    lap_b_num: int,
    s1_end_m: float,
    s2_end_m: float,
    distance_cursor_m: float,
    zoom_range_m: tuple[float, float] | None = None,
    light_mode: bool = False,
    delta_10m_df: pd.DataFrame | None = None,
    show_delta_overlay: bool = True,
    color_a: str | None = None,
    color_b: str | None = None,
    dash_b: str = "solid",
    height_scale: float = 1.0,
    ghost_synced_df: pd.DataFrame | None = None,
    ghost_code: str | None = None,
    ghost_lap_num: int | None = None,
    ghost_color: str = "#94A3B8",
    zero_scroll_100vh: bool = False,
) -> go.Figure:
    """Build synchronized multi-channel Plotly telemetry figure on a shared distance axis with optional Ghost baseline."""
    pal = get_palette(light_mode)
    col_a = color_a or pal["telemetry_blue"]
    col_b = color_b or pal["telemetry_yellow"]
    has_ghost = ghost_synced_df is not None and not ghost_synced_df.empty and bool(ghost_code)
    ghost_lbl = f"{ghost_code} (Ghost L{ghost_lap_num or ''})" if has_ghost else "Ghost"

    active_channels = [
        ch for ch in selected_channels if availability.get(ch, {}).get("available", False)
    ]
    if not active_channels:
        fig = go.Figure()
        _apply_instrumentation_layout(fig, height=260, light_mode=light_mode)
        fig.add_annotation(
            text="No available telemetry channels selected.",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(color=pal["text_secondary"], size=13),
        )
        return fig

    row_weights = {
        "Speed": 2.2,
        "Delta": 1.35,
        "Throttle": 1.0,
        "Brake": 1.0,
        "Gear": 0.9,
        "RPM": 1.1,
        "DRS": 0.7,
    }
    heights = [row_weights.get(ch, 1.0) for ch in active_channels]
    total_w = sum(heights)
    row_heights = [h / total_w for h in heights]

    specs = [[{"secondary_y": (ch == "Speed" and show_delta_overlay)}] for ch in active_channels]
    fig = make_subplots(
        rows=len(active_channels),
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.028,
        row_heights=row_heights,
        specs=specs,
    )

    dist = synced_df["Distance_m"]
    dist_arr = dist.to_numpy()
    delta_arr = synced_df["Delta_s"].to_numpy()
    speed_diff = synced_df["Speed_A_kmh"].to_numpy() - synced_df["Speed_B_kmh"].to_numpy()
    thr_diff = synced_df["Throttle_A_pct"].to_numpy() - synced_df["Throttle_B_pct"].to_numpy()
    brk_diff = synced_df["Brake_A_pct"].to_numpy() - synced_df["Brake_B_pct"].to_numpy()
    gear_diff = synced_df["Gear_A"].to_numpy() - synced_df["Gear_B"].to_numpy()

    label_a = f"{driver_a_code} (L{lap_a_num})"
    label_b = f"{driver_b_code} (L{lap_b_num})"

    y_titles = {
        "Speed": "Speed [km/h]",
        "Delta": "Delta [s]",
        "Throttle": "Throttle [%]",
        "Brake": "Brake [%]",
        "Gear": "Gear",
        "RPM": "RPM",
        "DRS": "DRS [0/1]",
    }

    def _add_hover_delta_trace(
        y_anchor: Any,
        custom_vals: Any,
        hover_tmpl: str,
        row_num: int,
    ) -> None:
        fig.add_trace(
            go.Scatter(
                x=dist,
                y=y_anchor,
                mode="lines",
                line=dict(width=0, color="rgba(0,0,0,0)"),
                opacity=0,
                showlegend=False,
                name="Delta",
                customdata=custom_vals,
                hovertemplate=hover_tmpl,
            ),
            row=row_num,
            col=1,
        )

    pos_fill = "rgba(21, 128, 61, 0.14)" if light_mode else "rgba(54, 179, 126, 0.16)"
    neg_fill = "rgba(185, 28, 28, 0.14)" if light_mode else "rgba(224, 82, 82, 0.16)"

    for row_idx, ch in enumerate(active_channels, start=1):
        show_leg = row_idx == 1
        if ch == "Speed":
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Speed_A_kmh"],
                    name=label_a,
                    legendgroup="A",
                    showlegend=show_leg,
                    line=dict(color=col_a, width=1.9),
                    hovertemplate=f"{label_a}: %{{y:.1f}} km/h<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Speed_B_kmh"],
                    name=label_b,
                    legendgroup="B",
                    showlegend=show_leg,
                    line=dict(color=col_b, width=1.9, dash=dash_b),
                    hovertemplate=f"{label_b}: %{{y:.1f}} km/h<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            if has_ghost:
                fig.add_trace(
                    go.Scatter(
                        x=ghost_synced_df["Distance_m"],
                        y=ghost_synced_df["Speed_B_kmh"],
                        name=ghost_lbl,
                        legendgroup="GHOST",
                        showlegend=show_leg,
                        line=dict(color=ghost_color, width=1.35, dash="dot"),
                        hovertemplate=f"{ghost_lbl}: %{{y:.1f}} km/h<extra></extra>",
                    ),
                    row=row_idx,
                    col=1,
                )
            _add_hover_delta_trace(
                synced_df["Speed_A_kmh"],
                np.column_stack([speed_diff, delta_arr]),
                f"ΔSpeed ({driver_a_code}−{driver_b_code}): %{{customdata[0]:+.1f}} km/h | Lap Δt: %{{customdata[1]:+.3f}} s<extra></extra>",
                row_idx,
            )
            if show_delta_overlay:
                ov_df = delta_10m_df if delta_10m_df is not None else synced_df.iloc[::2].copy()
                ov_dist = ov_df["Distance_m"]
                ov_delta = ov_df["Delta_s"].to_numpy(dtype=float)
                ov_int = (
                    ov_df["Interval_Delta_s"].to_numpy(dtype=float)
                    if "Interval_Delta_s" in ov_df.columns
                    else np.concatenate([[0.0], np.diff(ov_delta)])
                )
                ov_pos = np.where(ov_delta >= 0, ov_delta, np.nan)
                ov_neg = np.where(ov_delta < 0, ov_delta, np.nan)
                fig.add_trace(
                    go.Scatter(
                        x=ov_dist,
                        y=ov_pos,
                        name=f"Delta Overlay ({driver_a_code} ahead)",
                        showlegend=True,
                        line=dict(color=pal["delta_positive"], width=1.4, dash="dot"),
                        hoverinfo="skip",
                    ),
                    row=row_idx,
                    col=1,
                    secondary_y=True,
                )
                fig.add_trace(
                    go.Scatter(
                        x=ov_dist,
                        y=ov_neg,
                        name=f"Delta Overlay ({driver_b_code} ahead)",
                        showlegend=True,
                        line=dict(color=pal["delta_negative"], width=1.4, dash="dot"),
                        hoverinfo="skip",
                    ),
                    row=row_idx,
                    col=1,
                    secondary_y=True,
                )
                fig.add_trace(
                    go.Scatter(
                        x=ov_dist,
                        y=ov_delta,
                        name="Delta Overlay (10 m)",
                        showlegend=False,
                        line=dict(color="rgba(15, 23, 42, 0.40)" if light_mode else "rgba(240, 242, 244, 0.42)", width=1.0),
                        customdata=ov_int,
                        hovertemplate="Delta Overlay (10m): %{y:+.3f} s (10m gain: %{customdata:+.4f} s)<extra></extra>",
                    ),
                    row=row_idx,
                    col=1,
                    secondary_y=True,
                )
                fig.update_yaxes(
                    title_text="Δt [s] (10m)",
                    title_font=dict(size=10, color=pal["text_secondary"]),
                    showgrid=False,
                    zeroline=True,
                    zerolinecolor=pal["border_strong"],
                    zerolinewidth=1,
                    tickfont=dict(size=10, color=pal["text_secondary"]),
                    row=row_idx,
                    col=1,
                    secondary_y=True,
                )
        elif ch == "Delta":
            pos_y = np.where(delta_arr >= 0, delta_arr, 0.0)
            neg_y = np.where(delta_arr < 0, delta_arr, 0.0)
            fig.add_hline(y=0, line_width=1, line_dash="dot", line_color=pal["text_secondary"], row=row_idx, col=1)
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=pos_y,
                    name=f"{driver_a_code} ahead (+)",
                    showlegend=True,
                    line=dict(color=pal["delta_positive"], width=1.4),
                    fill="tozeroy",
                    fillcolor=pos_fill,
                    hoverinfo="skip",
                ),
                row=row_idx,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=neg_y,
                    name=f"{driver_b_code} ahead (-)",
                    showlegend=True,
                    line=dict(color=pal["delta_negative"], width=1.4),
                    fill="tozeroy",
                    fillcolor=neg_fill,
                    hoverinfo="skip",
                ),
                row=row_idx,
                col=1,
            )
            leader_tags = np.where(
                delta_arr > 0.0005,
                f"{driver_a_code} ahead",
                np.where(delta_arr < -0.0005, f"{driver_b_code} ahead", "Level"),
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=delta_arr,
                    name="Cumulative Δt",
                    showlegend=False,
                    line=dict(color=pal["text_primary"], width=1.2),
                    customdata=np.column_stack([leader_tags, speed_diff]),
                    hovertemplate="Δt (B − A): %{y:+.3f} s (%{customdata[0]}) | ΔSpeed: %{customdata[1]:+.1f} km/h<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            if has_ghost:
                fig.add_trace(
                    go.Scatter(
                        x=ghost_synced_df["Distance_m"],
                        y=ghost_synced_df["Delta_s"],
                        name=f"{ghost_code} Ghost Δt vs {driver_a_code}",
                        legendgroup="GHOST",
                        showlegend=False,
                        line=dict(color=ghost_color, width=1.3, dash="dot"),
                        hovertemplate=f"Ghost Δt ({ghost_code} − {driver_a_code}): %{{y:+.3f}} s<extra></extra>",
                    ),
                    row=row_idx,
                    col=1,
                )
        elif ch == "Throttle":
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Throttle_A_pct"],
                    name=label_a,
                    legendgroup="A",
                    showlegend=False,
                    line=dict(color=col_a, width=1.5),
                    hovertemplate=f"{label_a}: %{{y:.1f}}%<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Throttle_B_pct"],
                    name=label_b,
                    legendgroup="B",
                    showlegend=False,
                    line=dict(color=col_b, width=1.5, dash=dash_b),
                    hovertemplate=f"{label_b}: %{{y:.1f}}%<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            _add_hover_delta_trace(
                synced_df["Throttle_A_pct"],
                np.column_stack([thr_diff, delta_arr]),
                f"ΔThrottle ({driver_a_code}−{driver_b_code}): %{{customdata[0]:+.1f}} pp | Lap Δt: %{{customdata[1]:+.3f}} s<extra></extra>",
                row_idx,
            )
            if has_ghost:
                fig.add_trace(
                    go.Scatter(
                        x=ghost_synced_df["Distance_m"],
                        y=ghost_synced_df["Throttle_B_pct"],
                        name=ghost_lbl,
                        legendgroup="GHOST",
                        showlegend=False,
                        line=dict(color=ghost_color, width=1.2, dash="dot"),
                        hovertemplate=f"{ghost_lbl}: %{{y:.1f}}%<extra></extra>",
                    ),
                    row=row_idx,
                    col=1,
                )
            fig.update_yaxes(range=[-4, 106], row=row_idx, col=1)
        elif ch == "Brake":
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Brake_A_pct"],
                    name=label_a,
                    legendgroup="A",
                    showlegend=False,
                    line=dict(color=col_a, width=1.5),
                    hovertemplate=f"{label_a}: %{{y:.1f}}%<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Brake_B_pct"],
                    name=label_b,
                    legendgroup="B",
                    showlegend=False,
                    line=dict(color=col_b, width=1.5, dash=dash_b),
                    hovertemplate=f"{label_b}: %{{y:.1f}}%<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            _add_hover_delta_trace(
                synced_df["Brake_A_pct"],
                np.column_stack([brk_diff, delta_arr]),
                f"ΔBrake ({driver_a_code}−{driver_b_code}): %{{customdata[0]:+.1f}} pp | Lap Δt: %{{customdata[1]:+.3f}} s<extra></extra>",
                row_idx,
            )
            if has_ghost:
                fig.add_trace(
                    go.Scatter(
                        x=ghost_synced_df["Distance_m"],
                        y=ghost_synced_df["Brake_B_pct"],
                        name=ghost_lbl,
                        legendgroup="GHOST",
                        showlegend=False,
                        line=dict(color=ghost_color, width=1.2, dash="dot"),
                        hovertemplate=f"{ghost_lbl}: %{{y:.1f}}%<extra></extra>",
                    ),
                    row=row_idx,
                    col=1,
                )
            fig.update_yaxes(range=[-4, 106], row=row_idx, col=1)
        elif ch == "Gear":
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Gear_A"],
                    name=label_a,
                    legendgroup="A",
                    showlegend=False,
                    line=dict(color=col_a, width=1.5, shape="hv"),
                    hovertemplate=f"{label_a}: G%{{y:d}}<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["Gear_B"],
                    name=label_b,
                    legendgroup="B",
                    showlegend=False,
                    line=dict(color=col_b, width=1.5, shape="hv", dash=dash_b),
                    hovertemplate=f"{label_b}: G%{{y:d}}<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            _add_hover_delta_trace(
                synced_df["Gear_A"],
                np.column_stack([gear_diff, delta_arr]),
                f"ΔGear ({driver_a_code}−{driver_b_code}): %{{customdata[0]:+d}} | Lap Δt: %{{customdata[1]:+.3f}} s<extra></extra>",
                row_idx,
            )
            fig.update_yaxes(dtick=2, range=[0.5, 8.5], row=row_idx, col=1)
        elif ch == "RPM":
            rpm_diff = synced_df["RPM_A"].to_numpy() - synced_df["RPM_B"].to_numpy()
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["RPM_A"],
                    name=label_a,
                    legendgroup="A",
                    showlegend=False,
                    line=dict(color=col_a, width=1.4),
                    hovertemplate=f"{label_a}: %{{y:.0f}} rpm<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["RPM_B"],
                    name=label_b,
                    legendgroup="B",
                    showlegend=False,
                    line=dict(color=col_b, width=1.4, dash=dash_b),
                    hovertemplate=f"{label_b}: %{{y:.0f}} rpm<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            _add_hover_delta_trace(
                synced_df["RPM_A"],
                np.column_stack([rpm_diff, delta_arr]),
                f"ΔRPM ({driver_a_code}−{driver_b_code}): %{{customdata[0]:+.0f}} rpm | Lap Δt: %{{customdata[1]:+.3f}} s<extra></extra>",
                row_idx,
            )
        elif ch == "DRS":
            drs_a_str = np.where(synced_df["DRS_A"].to_numpy() >= 0.5, "ON", "OFF")
            drs_b_str = np.where(synced_df["DRS_B"].to_numpy() >= 0.5, "ON", "OFF")
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["DRS_A"],
                    name=label_a,
                    legendgroup="A",
                    showlegend=False,
                    line=dict(color=col_a, width=1.4, shape="hv"),
                    hovertemplate=f"{label_a}: %{{y:.0f}}<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=dist,
                    y=synced_df["DRS_B"],
                    name=label_b,
                    legendgroup="B",
                    showlegend=False,
                    line=dict(color=col_b, width=1.4, shape="hv", dash=dash_b),
                    hovertemplate=f"{label_b}: %{{y:.0f}}<extra></extra>",
                ),
                row=row_idx,
                col=1,
            )
            _add_hover_delta_trace(
                synced_df["DRS_A"],
                np.column_stack([drs_a_str, drs_b_str, delta_arr]),
                f"DRS ({driver_a_code}/{driver_b_code}): %{{customdata[0]}} / %{{customdata[1]}} | Lap Δt: %{{customdata[2]:+.3f}} s<extra></extra>",
                row_idx,
            )
            fig.update_yaxes(tickvals=[0, 1], range=[-0.15, 1.15], row=row_idx, col=1)

        fig.update_yaxes(
            title_text=y_titles.get(ch, ch),
            title_font=dict(size=10, color=pal["text_secondary"]),
            gridcolor=pal["border"],
            zerolinecolor=pal["border"],
            tickfont=dict(size=10, color=pal["text_secondary"]),
            row=row_idx,
            col=1,
            secondary_y=False,
        )

    # Sector boundaries across all subplots
    for sx, slabel in [(s1_end_m, "S1"), (s2_end_m, "S2")]:
        fig.add_vline(x=sx, line_width=1, line_dash="dot", line_color=pal["border_strong"])
        fig.add_annotation(
            x=sx,
            y=1.0,
            yref="paper",
            text=slabel,
            showarrow=False,
            yanchor="bottom",
            font=dict(size=10, color=pal["text_secondary"]),
        )

    # Persistent vertical crosshair with live delta readout badge at cursor distance
    cursor_dt = float(np.interp(distance_cursor_m, dist_arr, delta_arr))
    cursor_dv = float(np.interp(distance_cursor_m, dist_arr, speed_diff))
    cursor_dt_col = pal["delta_positive"] if cursor_dt > 0 else (pal["delta_negative"] if cursor_dt < 0 else pal["text_secondary"])
    fig.add_vline(x=distance_cursor_m, line_width=1.6, line_color=pal["racing_red"])
    fig.add_annotation(
        x=distance_cursor_m,
        y=1.0,
        yref="paper",
        text=f"{distance_cursor_m:.0f} m · Δt {cursor_dt:+.3f} s · Δv {cursor_dv:+.1f} km/h",
        showarrow=False,
        yanchor="bottom",
        xanchor="center",
        bgcolor=pal["bg_secondary"],
        bordercolor=pal["racing_red"],
        borderwidth=1,
        borderpad=3,
        font=dict(size=10, color=cursor_dt_col),
    )

    if zero_scroll_100vh:
        base_height = max(360, min(525, 110 + len(active_channels) * 95))
    else:
        base_height = max(440, min(1050, 165 + len(active_channels) * 132))
    total_height = int(round(base_height * height_scale))
    _apply_instrumentation_layout(fig, height=total_height, light_mode=light_mode)

    right_margin = 64 if ("Speed" in active_channels and show_delta_overlay) else 20
    fig.update_layout(
        hovermode="x unified",
        dragmode="zoom",
        margin=dict(l=64, r=right_margin, t=42, b=38),
    )
    fig.update_xaxes(
        gridcolor=pal["border"],
        tickfont=dict(size=10, color=pal["text_secondary"]),
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikedash="solid",
        spikecolor=pal["text_secondary"],
        spikethickness=1,
    )
    fig.update_xaxes(
        title_text="Track Distance [m]",
        title_font=dict(size=11, color=pal["text_secondary"]),
        row=len(active_channels),
        col=1,
    )
    if zoom_range_m is not None:
        fig.update_xaxes(range=[zoom_range_m[0], zoom_range_m[1]])

    return fig


def build_track_map_figure(
    segment_df: pd.DataFrame,
    track_xy: pd.DataFrame,
    corners: tuple[Any, ...],
    driver_a_code: str,
    driver_b_code: str,
    light_mode: bool = False,
    cursor_m: float | None = None,
    cursor_delta_s: float | None = None,
    height: int = 490,
    heat_mode: str = "Time Delta",
) -> go.Figure:
    """Render top-down demo circuit outline colored by Time Delta, Brake Heat, Throttle Heat, or Speed Delta."""
    pal = get_palette(light_mode)
    fig = go.Figure()

    mid_x = 0.5 * (segment_df["X0"] + segment_df["X1"])
    mid_y = 0.5 * (segment_df["Y0"] + segment_df["Y1"])
    mid_dist = 0.5 * (segment_df["Start_m"] + segment_df["End_m"])

    if heat_mode == "Brake Heat" and "Brake_Max_pct" in segment_df.columns:
        buckets = [
            ("Coasting / Straight (<15%)", segment_df[segment_df["Brake_Max_pct"] < 15.0], pal["border_strong"]),
            ("Trail Braking (15–60%)", segment_df[(segment_df["Brake_Max_pct"] >= 15.0) & (segment_df["Brake_Max_pct"] < 60.0)], pal["telemetry_yellow"]),
            ("Heavy Braking (>=60%)", segment_df[segment_df["Brake_Max_pct"] >= 60.0], pal["racing_red"]),
        ]
        mid_custom = [
            [float(d), f"Seg {int(r['Segment'])} ({r['Start_m']:.0f}–{r['End_m']:.0f} m)<br>Max Brake: {r['Brake_Max_pct']:.0f}% ({driver_a_code} {r['Brake_Heat_A_pct']:.0f}% / {driver_b_code} {r['Brake_Heat_B_pct']:.0f}%)"]
            for d, (_, r) in zip(mid_dist, segment_df.iterrows())
        ]
    elif heat_mode == "Throttle Heat" and "Throttle_Mean_pct" in segment_df.columns:
        buckets = [
            ("Off-Throttle / Corner (<40%)", segment_df[segment_df["Throttle_Mean_pct"] < 40.0], pal["delta_negative"]),
            ("Modulation / Apex Exit (40–85%)", segment_df[(segment_df["Throttle_Mean_pct"] >= 40.0) & (segment_df["Throttle_Mean_pct"] < 85.0)], pal["telemetry_yellow"]),
            ("Full Throttle (>=85%)", segment_df[segment_df["Throttle_Mean_pct"] >= 85.0], pal["delta_positive"]),
        ]
        mid_custom = [
            [float(d), f"Seg {int(r['Segment'])} ({r['Start_m']:.0f}–{r['End_m']:.0f} m)<br>Mean Throttle: {r['Throttle_Mean_pct']:.0f}% ({driver_a_code} {r['Throttle_Heat_A_pct']:.0f}% / {driver_b_code} {r['Throttle_Heat_B_pct']:.0f}%)"]
            for d, (_, r) in zip(mid_dist, segment_df.iterrows())
        ]
    elif heat_mode == "Speed Delta" and "Speed_Diff_kmh" in segment_df.columns:
        buckets = [
            (f"{driver_a_code} faster (>+1.2 km/h)", segment_df[segment_df["Speed_Diff_kmh"] > 1.2], pal["telemetry_blue"]),
            (f"{driver_b_code} faster (<-1.2 km/h)", segment_df[segment_df["Speed_Diff_kmh"] < -1.2], pal["racing_red"]),
            ("Matched Speed", segment_df[segment_df["Speed_Diff_kmh"].abs() <= 1.2], pal["border_strong"]),
        ]
        mid_custom = [
            [float(d), f"Seg {int(r['Segment'])} ({r['Start_m']:.0f}–{r['End_m']:.0f} m)<br>Speed Δ ({driver_a_code}−{driver_b_code}): {r['Speed_Diff_kmh']:+.1f} km/h"]
            for d, (_, r) in zip(mid_dist, segment_df.iterrows())
        ]
    else:
        buckets = [
            (f"{driver_a_code} gaining", segment_df[segment_df["Leader"] == "Driver A"], pal["delta_positive"]),
            (f"{driver_b_code} gaining", segment_df[segment_df["Leader"] == "Driver B"], pal["delta_negative"]),
            ("Even (<2.5 ms/seg)", segment_df[segment_df["Leader"] == "Neutral"], pal["border_strong"]),
        ]
        mid_custom = [
            [float(d), f"Segment {int(r['Segment'])} ({r['Start_m']:.0f}–{r['End_m']:.0f} m)<br>Local Δt: {r['Local_Delta_s']:+.4f} s"]
            for d, (_, r) in zip(mid_dist, segment_df.iterrows())
        ]

    for lbl, sub, col_val in buckets:
        if sub.empty:
            continue
        xs: list[float | None] = []
        ys: list[float | None] = []
        for _, seg in sub.iterrows():
            xs.extend([float(seg["X0"]), float(seg["X1"]), None])
            ys.extend([float(seg["Y0"]), float(seg["Y1"]), None])
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines",
                line=dict(color=col_val, width=6),
                name=lbl,
                hoverinfo="skip",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=mid_x,
            y=mid_y,
            mode="markers",
            marker=dict(size=11, color="rgba(0,0,0,0)"),
            showlegend=False,
            customdata=mid_custom,
            hovertemplate="%{customdata[1]}<extra></extra>",
        )
    )

    # Start / Finish marker
    sf_x = float(track_xy["X"].iloc[0])
    sf_y = float(track_xy["Y"].iloc[0])
    fig.add_trace(
        go.Scatter(
            x=[sf_x],
            y=[sf_y],
            mode="markers+text",
            marker=dict(size=9, color=pal["racing_red"], symbol="square"),
            text=["S/F"],
            textposition="bottom center",
            textfont=dict(size=10, color=pal["racing_red"]),
            name="Start / Finish",
            customdata=[[0.0]],
            hovertemplate="Start / Finish Line (0 m)<extra></extra>",
        )
    )

    # Corner markers carrying apex_m in customdata[0]
    xy_dist = track_xy["Distance_m"].to_numpy()
    xy_x = track_xy["X"].to_numpy()
    xy_y = track_xy["Y"].to_numpy()
    cx = [float(np.interp(c.apex_m, xy_dist, xy_x)) for c in corners]
    cy = [float(np.interp(c.apex_m, xy_dist, xy_y)) for c in corners]
    ctext = [f"T{c.number}" for c in corners]
    corner_custom = [[float(c.apex_m), f"T{c.number} {c.name} ({c.apex_m:.0f} m)"] for c in corners]

    fig.add_trace(
        go.Scatter(
            x=cx,
            y=cy,
            mode="markers+text",
            marker=dict(size=7, color=pal["bg_main"], line=dict(color=pal["text_primary"], width=1.5)),
            text=ctext,
            textposition="top center",
            textfont=dict(size=10, color=pal["text_primary"]),
            customdata=corner_custom,
            hovertemplate="%{customdata[1]}<extra></extra>",
            name="Corners",
        )
    )

    # Synchronized live distance cursor pin on track XY
    if cursor_m is not None:
        max_xy_d = float(xy_dist[-1])
        clamped_c = max(0.0, min(float(cursor_m), max_xy_d))
        pin_x = float(np.interp(clamped_c, xy_dist, xy_x))
        pin_y = float(np.interp(clamped_c, xy_dist, xy_y))
        delta_txt = f" · Δt {cursor_delta_s:+.3f} s" if cursor_delta_s is not None else ""
        fig.add_trace(
            go.Scatter(
                x=[pin_x],
                y=[pin_y],
                mode="markers+text",
                marker=dict(
                    size=13,
                    color=pal["racing_red"],
                    symbol="diamond",
                    line=dict(color=pal["bg_secondary"], width=2),
                ),
                text=[f"{clamped_c:.0f} m"],
                textposition="middle right",
                textfont=dict(size=10, color=pal["racing_red"]),
                name=f"Cursor ({clamped_c:.0f} m)",
                hovertemplate=f"Synced Cursor @ {clamped_c:.0f} m{delta_txt}<extra></extra>",
            )
        )

    _apply_instrumentation_layout(fig, height=height, light_mode=light_mode)
    fig.update_layout(
        margin=dict(l=16, r=16, t=36, b=16),
        xaxis=dict(visible=False, scaleanchor="y", scaleratio=1),
        yaxis=dict(visible=False),
    )
    return fig


def build_stint_timeline_figure(
    laps_df: pd.DataFrame,
    driver_a: str,
    driver_b: str,
    light_mode: bool = False,
) -> go.Figure:
    """Horizontal stint timeline by tyre compound for Driver A and Driver B."""
    pal = get_palette(light_mode)
    fig = go.Figure()
    shown_compounds: set[str] = set()

    for driver in [driver_b, driver_a]:
        drv_df = laps_df[laps_df["Driver"] == driver]
        for stint_num, grp in drv_df.groupby("Stint", sort=True):
            comp = str(grp["Compound"].iloc[0])
            s_start = int(grp["LapNumber"].min())
            s_end = int(grp["LapNumber"].max())
            length = s_end - s_start + 1
            show_leg = comp not in shown_compounds
            shown_compounds.add(comp)
            color = "#64748B" if (comp == "HARD" and light_mode) else COMPOUND_COLORS.get(comp, pal["text_secondary"])
            text_col = "#FFFFFF" if (comp == "HARD" and light_mode) else ("#090B0E" if comp in ("MEDIUM", "HARD", "INTERMEDIATE") else "#F0F2F4")

            fig.add_trace(
                go.Bar(
                    x=[length],
                    y=[driver],
                    base=[s_start - 1],
                    orientation="h",
                    name=comp,
                    legendgroup=comp,
                    showlegend=show_leg,
                    marker=dict(color=color, line=dict(color=pal["bg_panel"], width=1.5)),
                    text=f"S{int(stint_num)} · {comp[0]} ({length}L)",
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(size=10, color=text_col),
                    hovertemplate=f"{driver} Stint {int(stint_num)}: {comp} · Laps {s_start}–{s_end} ({length} laps)<extra></extra>",
                )
            )

    _apply_instrumentation_layout(fig, height=220, light_mode=light_mode)
    fig.update_layout(
        barmode="stack",
        margin=dict(l=54, r=18, t=32, b=36),
        xaxis=dict(
            title="Race Lap",
            gridcolor=pal["border"],
            tickfont=dict(size=10, color=pal["text_secondary"]),
        ),
        yaxis=dict(
            gridcolor=pal["border"],
            tickfont=dict(size=11, color=pal["text_primary"]),
        ),
    )
    return fig


def build_stint_pace_figure(
    laps_df: pd.DataFrame,
    deg_df: pd.DataFrame,
    driver_a: str,
    driver_b: str,
    light_mode: bool = False,
    color_a: str | None = None,
    color_b: str | None = None,
    dash_b: str = "solid",
) -> go.Figure:
    """Plot clean demo race lap times with OLS degradation trend lines."""
    pal = get_palette(light_mode)
    col_a = color_a or pal["telemetry_blue"]
    col_b = color_b or pal["telemetry_yellow"]
    fig = go.Figure()
    clean = laps_df[(~laps_df["PitInLap"]) & (~laps_df["PitOutLap"])].copy()

    drv_colors = {driver_a: col_a, driver_b: col_b}
    for drv in [driver_a, driver_b]:
        sub = clean[clean["Driver"] == drv]
        fig.add_trace(
            go.Scatter(
                x=sub["LapNumber"],
                y=sub["LapTime_s"],
                mode="markers+lines",
                name=f"{drv} Measured (Demo)",
                line=dict(color=drv_colors[drv], width=1.4, dash=dash_b if drv == driver_b else "solid"),
                marker=dict(size=5, color=drv_colors[drv]),
                hovertemplate=f"{drv} Lap %{{x}}: %{{y:.3f}} s<extra></extra>",
            )
        )

        drv_deg = deg_df[(deg_df["Driver"] == drv) & (~deg_df["Deg_Slope_s_per_lap"].isna())]
        for _, row in drv_deg.iterrows():
            stint_sub = sub[sub["Stint"] == row["Stint"]].sort_values("LapNumber")
            if len(stint_sub) < 3:
                continue
            x_laps = stint_sub["LapNumber"].to_numpy(dtype=float)
            y_laps = stint_sub["LapTime_s"].to_numpy(dtype=float)
            slope = float(row["Deg_Slope_s_per_lap"])
            intercept = float(np.mean(y_laps) - slope * np.mean(x_laps))
            y_fit = slope * x_laps + intercept
            fig.add_trace(
                go.Scatter(
                    x=x_laps,
                    y=y_fit,
                    mode="lines",
                    name=f"{drv} S{int(row['Stint'])} OLS Fit ({slope:+.3f} s/L)",
                    line=dict(color=drv_colors[drv], width=1.4, dash="dash"),
                    hovertemplate=f"{drv} Model Estimate: %{{y:.3f}} s<extra></extra>",
                )
            )

    _apply_instrumentation_layout(fig, height=390, light_mode=light_mode)
    fig.update_xaxes(title_text="Race Lap", gridcolor=pal["border"], tickfont=dict(color=pal["text_secondary"]))
    fig.update_yaxes(title_text="Lap Time [s]", gridcolor=pal["border"], tickfont=dict(color=pal["text_secondary"]))
    return fig


def build_pit_what_if_figure(
    sim_df: pd.DataFrame,
    driver_a: str,
    driver_b: str,
    pit_lap_a: int,
    pit_lap_b: int,
    light_mode: bool = False,
    color_a: str | None = None,
    color_b: str | None = None,
) -> go.Figure:
    """Plot baseline vs simulated cumulative race gap (t_B - t_A) with pit-window vertical markers."""
    pal = get_palette(light_mode)
    col_a = color_a or pal["telemetry_blue"]
    col_b = color_b or pal["telemetry_yellow"]
    fig = go.Figure()

    fig.add_hline(y=0, line_width=1, line_dash="dot", line_color=pal["text_secondary"])
    fig.add_trace(
        go.Scatter(
            x=sim_df["LapNumber"],
            y=sim_df["Gap_Baseline_s"],
            mode="lines",
            name="Measured Demo Gap (B − A)",
            line=dict(color=pal["text_secondary"], width=1.4, dash="dot"),
            hovertemplate="Lap %{x} Baseline Gap: %{y:+.2f} s<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sim_df["LapNumber"],
            y=sim_df["Gap_Simulated_s"],
            mode="lines",
            name=f"Simulated Pit Gap ({driver_a} ahead > 0)",
            line=dict(color=pal["delta_positive"], width=2.1),
            fill="tozeroy",
            fillcolor="rgba(54, 179, 126, 0.14)" if not light_mode else "rgba(21, 128, 61, 0.12)",
            hovertemplate="Lap %{x} What-If Gap: %{y:+.2f} s<extra></extra>",
        )
    )
    fig.add_vline(x=pit_lap_a, line_width=1.4, line_dash="dash", line_color=col_a)
    fig.add_vline(x=pit_lap_b, line_width=1.4, line_dash="dash", line_color=col_b)
    fig.add_annotation(
        x=pit_lap_a, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
        text=f"{driver_a} Pit L{pit_lap_a}", font=dict(size=10, color=col_a),
    )
    fig.add_annotation(
        x=pit_lap_b, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
        text=f"{driver_b} Pit L{pit_lap_b}", font=dict(size=10, color=col_b),
    )

    _apply_instrumentation_layout(fig, height=320, light_mode=light_mode)
    fig.update_xaxes(title_text="Race Lap", gridcolor=pal["border"], tickfont=dict(color=pal["text_secondary"]))
    fig.update_yaxes(title_text="Cumulative Gap (t_B − t_A) [s]", gridcolor=pal["border"], tickfont=dict(color=pal["text_secondary"]))
    return fig

