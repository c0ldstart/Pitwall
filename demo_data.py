"""Deterministic, clearly labelled offline F1 demo telemetry, full season calendar, and strategy datasets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from season_data import (
    DRIVERS,
    SEASON_2024_CALENDAR,
    SEASON_2024_DRIVERS,
    SEASON_2025_CALENDAR,
    SEASON_2025_DRIVERS,
    SEASON_CALENDARS,
    SEASONS,
    SESSIONS_BY_SEASON_GP,
    TEAM_COLORS,
    DriverProfile,
    SeasonRoundSpec,
    format_gp_option,
    get_available_drivers,
    get_available_gps,
    get_available_sessions,
    get_driver_profile,
    get_round_spec,
    get_season_calendar,
)


@dataclass(frozen=True)
class CornerSpec:
    number: int
    name: str
    start_m: float
    apex_m: float
    exit_m: float
    base_apex_kmh: float
    entry_kmh: float


@dataclass(frozen=True)
class CircuitSpec:
    key: str
    name: str
    country: str
    round_number: int
    length_m: float
    s1_end_m: float
    s2_end_m: float
    race_laps: int
    base_race_lap_s: float
    drs_zones: tuple[tuple[float, float], ...]
    corners: tuple[CornerSpec, ...]
    control_points: tuple[tuple[float, float], ...]
    geometry_note: str


def _make_circuit(
    key: str,
    name: str,
    country: str,
    round_number: int,
    length_m: float,
    race_laps: int,
    base_race_lap_s: float,
    drs_zones: tuple[tuple[float, float], ...],
    corner_defs: list[tuple[int, str, float, float, float]],
    control_points: tuple[tuple[float, float], ...],
) -> CircuitSpec:
    """Construct a physically consistent CircuitSpec from fractional corner locations."""
    corners = []
    for num, cname, frac, apex_kmh, entry_kmh in corner_defs:
        apex_m = round(frac * length_m, 1)
        start_m = max(60.0, round(apex_m - 125.0, 1))
        exit_m = min(length_m - 60.0, round(apex_m + 145.0, 1))
        corners.append(CornerSpec(num, cname, start_m, apex_m, exit_m, apex_kmh, entry_kmh))
    return CircuitSpec(
        key=key,
        name=name,
        country=country,
        round_number=round_number,
        length_m=length_m,
        s1_end_m=round(length_m * 0.33, 0),
        s2_end_m=round(length_m * 0.68, 0),
        race_laps=race_laps,
        base_race_lap_s=base_race_lap_s,
        drs_zones=drs_zones,
        corners=tuple(corners),
        control_points=control_points,
        geometry_note="Schematic closed-loop demo geometry (not FIA/GPS surveyed coordinates).",
    )


CIRCUITS: dict[str, CircuitSpec] = {
    "Australian GP": _make_circuit(
        "Australian GP", "Albert Park Circuit (Demo Layout)", "Australia", 1, 5278.0, 58, 81.4,
        ((150.0, 620.0), (1320.0, 1890.0), (3240.0, 3810.0)),
        [(1, "Jones", 0.09, 138.0, 304.0), (3, "Brabham", 0.24, 108.0, 292.0), (6, "Clark", 0.42, 194.0, 286.0),
         (9, "Waite Chicane", 0.61, 212.0, 318.0), (11, "Stewart", 0.76, 126.0, 302.0), (13, "Prost", 0.89, 114.0, 276.0)],
        ((0.0, 0.0), (1.5, 0.2), (2.4, 0.9), (1.9, 1.8), (0.8, 2.2), (-0.2, 1.6), (-0.7, 0.7)),
    ),
    "Chinese GP": _make_circuit(
        "Chinese GP", "Shanghai International Circuit (Demo Layout)", "China", 2, 5451.0, 56, 95.8,
        ((240.0, 740.0), (3620.0, 4460.0)),
        [(1, "Snail T1-T3", 0.11, 96.0, 314.0), (6, "Hairpin T6", 0.28, 78.0, 284.0), (8, "Esses T7-T8", 0.43, 216.0, 274.0),
         (11, "Back Entry", 0.59, 112.0, 276.0), (14, "Long Back Hairpin", 0.84, 68.0, 336.0), (16, "Final Sweeper", 0.94, 168.0, 268.0)],
        ((0.0, 0.0), (1.4, 0.3), (2.1, 1.2), (1.3, 1.6), (1.8, 2.5), (0.5, 2.4), (-0.4, 1.4), (-0.6, 0.4)),
    ),
    "Suzuka GP": CircuitSpec(
        key="Suzuka GP",
        name="Suzuka International Racing Course (Demo Layout)",
        country="Japan",
        round_number=3,
        length_m=5807.0,
        s1_end_m=2150.0,
        s2_end_m=4180.0,
        race_laps=53,
        base_race_lap_s=92.1,
        drs_zones=((5280.0, 5780.0),),
        corners=(
            CornerSpec(1, "First Curve", 340.0, 470.0, 610.0, 188.0, 316.0),
            CornerSpec(3, "S-Curves", 810.0, 1080.0, 1340.0, 174.0, 258.0),
            CornerSpec(7, "Dunlop", 1480.0, 1650.0, 1820.0, 198.0, 252.0),
            CornerSpec(8, "Degner 1", 2140.0, 2245.0, 2345.0, 168.0, 284.0),
            CornerSpec(9, "Degner 2", 2400.0, 2490.0, 2600.0, 114.0, 212.0),
            CornerSpec(11, "Hairpin", 2890.0, 3005.0, 3140.0, 68.0, 276.0),
            CornerSpec(13, "Spoon", 3740.0, 3930.0, 4120.0, 142.0, 288.0),
            CornerSpec(15, "130R", 4760.0, 4880.0, 5010.0, 286.0, 319.0),
            CornerSpec(16, "Casio Triangle", 5140.0, 5265.0, 5400.0, 82.0, 308.0),
        ),
        control_points=(
            (0.0, 0.0), (1.1, 0.4), (1.8, 1.3), (1.2, 2.1), (2.2, 2.7),
            (3.1, 2.3), (2.5, 1.4), (1.6, 1.1), (0.7, 0.8), (-0.4, 0.1),
        ),
        geometry_note="Schematic closed-loop demo geometry (not FIA/GPS surveyed coordinates).",
    ),
    "Bahrain GP": _make_circuit(
        "Bahrain GP", "Bahrain International Circuit (Demo Layout)", "Bahrain", 4, 5412.0, 57, 94.6,
        ((180.0, 740.0), (1240.0, 1840.0), (3680.0, 4280.0)),
        [(1, "Turn 1 Hairpin", 0.14, 72.0, 322.0), (4, "Turn 4", 0.34, 134.0, 294.0), (8, "Turn 8", 0.51, 88.0, 256.0),
         (10, "Turn 10 Double-Apex", 0.63, 76.0, 268.0), (11, "Turn 11 Sweeper", 0.75, 198.0, 292.0), (14, "Turn 14", 0.90, 108.0, 308.0)],
        ((0.0, 0.0), (1.7, 0.1), (2.1, 1.0), (1.3, 1.5), (1.7, 2.4), (0.6, 2.6), (-0.3, 1.7), (-0.5, 0.5)),
    ),
    "Saudi Arabian GP": _make_circuit(
        "Saudi Arabian GP", "Jeddah Corniche Circuit (Demo Layout)", "Saudi Arabia", 5, 6174.0, 50, 91.2,
        ((210.0, 820.0), (3820.0, 4560.0), (5420.0, 6080.0)),
        [(1, "Turn 1-2 Chicane", 0.11, 106.0, 326.0), (4, "High-Speed Esses", 0.25, 224.0, 292.0), (13, "Banked Hairpin", 0.48, 136.0, 304.0),
         (16, "Turn 16-17", 0.62, 232.0, 312.0), (22, "Turn 22-23", 0.79, 208.0, 328.0), (27, "Final Hairpin", 0.91, 92.0, 316.0)],
        ((0.0, 0.0), (1.9, 0.3), (2.8, 0.9), (2.3, 1.7), (1.2, 1.4), (0.3, 1.9), (-0.6, 1.2), (-0.4, 0.2)),
    ),
    "Miami GP": _make_circuit(
        "Miami GP", "Miami International Autodrome (Demo Layout)", "United States", 6, 5412.0, 57, 90.8,
        ((180.0, 700.0), (2420.0, 3060.0), (4320.0, 5020.0)),
        [(1, "Turn 1", 0.10, 114.0, 308.0), (4, "Turn 4-5 Sweeper", 0.27, 206.0, 294.0), (7, "Turn 7-8", 0.41, 96.0, 284.0),
         (11, "Turn 11", 0.58, 104.0, 318.0), (14, "Tight Chicane", 0.73, 74.0, 232.0), (17, "Turn 17 Hairpin", 0.90, 78.0, 328.0)],
        ((0.0, 0.0), (1.6, 0.1), (2.4, 0.8), (1.9, 1.9), (0.9, 2.2), (0.2, 1.5), (-0.5, 0.8)),
    ),
    "Emilia Romagna GP": _make_circuit(
        "Emilia Romagna GP", "Autodromo Enzo e Dino Ferrari (Demo Layout)", "Italy", 7, 4909.0, 63, 78.9,
        ((4150.0, 4840.0),),
        [(2, "Tamburello", 0.16, 158.0, 316.0), (5, "Villeneuve", 0.29, 146.0, 292.0), (7, "Tosa", 0.42, 84.0, 286.0),
         (9, "Piratella", 0.55, 198.0, 276.0), (12, "Acque Minerali", 0.68, 124.0, 288.0), (14, "Variante Alta", 0.80, 112.0, 294.0), (17, "Rivazza", 0.90, 116.0, 304.0)],
        ((0.0, 0.0), (1.5, 0.2), (2.2, 0.9), (1.7, 2.0), (0.6, 2.1), (-0.2, 1.3), (-0.6, 0.4)),
    ),
    "Monaco GP": _make_circuit(
        "Monaco GP", "Circuit de Monaco (Demo Layout)", "Monaco", 8, 3337.0, 78, 74.2,
        ((2890.0, 3290.0),),
        [(1, "Sainte Devote", 0.11, 88.0, 274.0), (3, "Massenet / Casino", 0.28, 128.0, 258.0), (5, "Mirabeau", 0.41, 66.0, 210.0),
         (6, "Fairmont Hairpin", 0.49, 48.0, 126.0), (10, "Nouvelle Chicane", 0.67, 74.0, 284.0), (12, "Tabac / Swimming Pool", 0.80, 146.0, 248.0), (18, "Rascasse", 0.92, 62.0, 224.0)],
        ((0.0, 0.0), (0.9, 0.5), (1.6, 1.3), (1.1, 2.0), (0.3, 1.7), (-0.3, 1.0), (-0.4, 0.2)),
    ),
    "Spanish GP": _make_circuit(
        "Spanish GP", "Circuit de Barcelona-Catalunya (Demo Layout)", "Spain", 9, 4657.0, 66, 77.6,
        ((4020.0, 4600.0), (1850.0, 2380.0)),
        [(1, "Elf", 0.14, 134.0, 314.0), (3, "Renault", 0.29, 232.0, 268.0), (5, "Repsol", 0.42, 94.0, 276.0),
         (9, "Campsa", 0.59, 224.0, 282.0), (10, "La Caixa", 0.73, 88.0, 304.0), (14, "Final Sweeper", 0.91, 212.0, 274.0)],
        ((0.0, 0.0), (1.7, 0.1), (2.3, 1.0), (1.4, 1.8), (0.5, 2.3), (-0.3, 1.4), (-0.6, 0.5)),
    ),
    "Canadian GP": _make_circuit(
        "Canadian GP", "Circuit Gilles-Villeneuve (Demo Layout)", "Canada", 10, 4361.0, 70, 75.4,
        ((2960.0, 3580.0), (3820.0, 4300.0)),
        [(1, "Senna Esses", 0.12, 92.0, 294.0), (3, "Turn 3-4 Chicane", 0.28, 128.0, 276.0), (6, "Turn 6-7", 0.47, 108.0, 286.0),
         (8, "Turn 8-9 Chicane", 0.62, 118.0, 294.0), (10, "L'Epingle Hairpin", 0.76, 68.0, 298.0), (13, "Wall of Champions", 0.93, 136.0, 326.0)],
        ((0.0, 0.0), (1.8, 0.2), (2.5, 0.7), (1.9, 1.4), (0.7, 1.3), (-0.4, 0.8), (-0.7, 0.2)),
    ),
    "Austrian GP": _make_circuit(
        "Austrian GP", "Red Bull Ring (Demo Layout)", "Austria", 11, 4318.0, 71, 67.8,
        ((3810.0, 4260.0), (420.0, 960.0), (1240.0, 1890.0)),
        [(1, "Niki Lauda Kurve", 0.12, 126.0, 308.0), (3, "Remus", 0.30, 78.0, 318.0), (4, "Schlossgold", 0.49, 112.0, 312.0),
         (6, "Rauch", 0.64, 194.0, 282.0), (9, "Rindt", 0.83, 214.0, 288.0), (10, "Red Bull Mobile", 0.92, 178.0, 284.0)],
        ((0.0, 0.0), (1.6, 0.4), (2.2, 1.4), (1.3, 2.0), (0.3, 1.6), (-0.4, 0.8)),
    ),
    "Silverstone GP": CircuitSpec(
        key="Silverstone GP",
        name="Silverstone Circuit (Demo Layout)",
        country="United Kingdom",
        round_number=12,
        length_m=5891.0,
        s1_end_m=1880.0,
        s2_end_m=4120.0,
        race_laps=52,
        base_race_lap_s=89.4,
        drs_zones=((1320.0, 1780.0), (3560.0, 4240.0)),
        corners=(
            CornerSpec(1, "Abbey", 260.0, 355.0, 470.0, 248.0, 294.0),
            CornerSpec(3, "Village", 650.0, 745.0, 860.0, 118.0, 272.0),
            CornerSpec(4, "The Loop", 890.0, 975.0, 1085.0, 86.0, 152.0),
            CornerSpec(6, "Brooklands", 1740.0, 1855.0, 1985.0, 134.0, 314.0),
            CornerSpec(7, "Luffield", 2040.0, 2190.0, 2340.0, 126.0, 198.0),
            CornerSpec(9, "Copse", 2820.0, 2935.0, 3070.0, 264.0, 305.0),
            CornerSpec(11, "Maggotts-Becketts", 3220.0, 3415.0, 3580.0, 204.0, 296.0),
            CornerSpec(15, "Stowe", 4220.0, 4345.0, 4490.0, 186.0, 322.0),
            CornerSpec(16, "Vale / Club", 5020.0, 5210.0, 5420.0, 102.0, 286.0),
        ),
        control_points=(
            (0.0, 0.0), (0.8, 0.5), (1.0, 1.5), (0.4, 2.0), (0.5, 2.9),
            (1.6, 3.3), (2.6, 2.8), (2.8, 1.7), (2.1, 0.6), (1.0, -0.3),
        ),
        geometry_note="Schematic closed-loop demo geometry (not FIA/GPS surveyed coordinates).",
    ),
    "Belgian GP": _make_circuit(
        "Belgian GP", "Circuit de Spa-Francorchamps (Demo Layout)", "Belgium", 13, 7004.0, 44, 106.8,
        ((950.0, 1780.0), (6420.0, 6940.0)),
        [(1, "La Source", 0.08, 72.0, 296.0), (3, "Eau Rouge / Raidillon", 0.17, 294.0, 306.0), (5, "Les Combes", 0.31, 134.0, 328.0),
         (10, "Pouhon", 0.51, 228.0, 298.0), (14, "Stavelot", 0.69, 178.0, 286.0), (17, "Blanchimont", 0.84, 292.0, 314.0), (18, "Bus Stop Chicane", 0.94, 78.0, 322.0)],
        ((0.0, 0.0), (1.3, 0.8), (2.4, 1.8), (1.7, 2.7), (0.4, 2.5), (-0.4, 1.5), (-0.7, 0.5)),
    ),
    "Hungarian GP": _make_circuit(
        "Hungarian GP", "Hungaroring (Demo Layout)", "Hungary", 14, 4381.0, 70, 80.2,
        ((3820.0, 4320.0), (490.0, 960.0)),
        [(1, "Turn 1 Hairpin", 0.13, 92.0, 312.0), (2, "Turn 2", 0.25, 114.0, 248.0), (4, "Turn 4 Blind Left", 0.39, 208.0, 272.0),
         (6, "Chicane", 0.53, 96.0, 268.0), (11, "Turn 11", 0.74, 186.0, 266.0), (14, "Final Hairpin", 0.91, 128.0, 258.0)],
        ((0.0, 0.0), (1.5, 0.1), (2.1, 0.9), (1.5, 1.8), (0.6, 2.1), (-0.2, 1.4), (-0.5, 0.4)),
    ),
    "Dutch GP": _make_circuit(
        "Dutch GP", "Circuit Zandvoort (Demo Layout)", "Netherlands", 15, 4259.0, 72, 74.1,
        ((2720.0, 3240.0), (3680.0, 4200.0)),
        [(1, "Tarzanbocht", 0.12, 98.0, 304.0), (3, "Hugenholtzbocht", 0.26, 112.0, 248.0), (7, "Scheivlak", 0.46, 224.0, 286.0),
         (9, "Mastersbocht", 0.61, 124.0, 264.0), (11, "Hans Ernst", 0.74, 116.0, 272.0), (14, "Arie Luyendyk", 0.91, 268.0, 288.0)],
        ((0.0, 0.0), (1.4, 0.3), (1.9, 1.3), (1.1, 2.1), (0.2, 1.8), (-0.4, 0.9)),
    ),
    "Monza GP": CircuitSpec(
        key="Monza GP",
        name="Autodromo Nazionale Monza (Demo Layout)",
        country="Italy",
        round_number=16,
        length_m=5793.0,
        s1_end_m=1860.0,
        s2_end_m=3920.0,
        race_laps=53,
        base_race_lap_s=83.2,
        drs_zones=((480.0, 990.0), (5080.0, 5740.0)),
        corners=(
            CornerSpec(1, "Variante del Rettifilo", 980.0, 1110.0, 1255.0, 74.0, 344.0),
            CornerSpec(3, "Curva Grande", 1480.0, 1690.0, 1890.0, 292.0, 304.0),
            CornerSpec(4, "Variante della Roggia", 2060.0, 2180.0, 2320.0, 108.0, 336.0),
            CornerSpec(6, "Lesmo 1", 2620.0, 2735.0, 2860.0, 174.0, 286.0),
            CornerSpec(7, "Lesmo 2", 3040.0, 3150.0, 3275.0, 162.0, 268.0),
            CornerSpec(8, "Variante Ascari", 3980.0, 4150.0, 4340.0, 154.0, 332.0),
            CornerSpec(11, "Curva Alboreto (Parabolica)", 4910.0, 5090.0, 5290.0, 186.0, 338.0),
        ),
        control_points=(
            (0.0, 0.0), (1.8, 0.0), (2.4, 0.8), (2.1, 1.9),
            (1.1, 2.2), (0.3, 1.5), (-0.4, 0.6), (-0.8, 0.1),
        ),
        geometry_note="Schematic closed-loop demo geometry (not FIA/GPS surveyed coordinates).",
    ),
    "Azerbaijan GP": _make_circuit(
        "Azerbaijan GP", "Baku City Circuit (Demo Layout)", "Azerbaijan", 17, 6003.0, 51, 105.4,
        ((4720.0, 5920.0), (760.0, 1340.0)),
        [(1, "Turn 1", 0.10, 96.0, 338.0), (2, "Turn 2", 0.21, 92.0, 306.0), (3, "Turn 3", 0.34, 88.0, 304.0),
         (8, "Castle Section", 0.51, 78.0, 218.0), (15, "Turn 15", 0.70, 94.0, 286.0), (16, "Turn 16", 0.78, 104.0, 268.0)],
        ((0.0, 0.0), (2.1, 0.1), (2.5, 0.9), (1.8, 1.8), (0.6, 1.7), (-0.3, 1.1), (-0.8, 0.3)),
    ),
    "Singapore GP": _make_circuit(
        "Singapore GP", "Marina Bay Street Circuit (Demo Layout)", "Singapore", 18, 4940.0, 62, 97.6,
        ((4380.0, 4880.0), (1240.0, 1820.0), (2980.0, 3490.0)),
        [(1, "Sheares", 0.10, 108.0, 298.0), (5, "Raffles Boulevard Entry", 0.25, 118.0, 274.0), (7, "Memorial", 0.39, 92.0, 308.0),
         (10, "Singapore Sling", 0.55, 104.0, 268.0), (14, "Esplanade", 0.71, 86.0, 304.0), (18, "Anderson Bridge", 0.87, 118.0, 262.0)],
        ((0.0, 0.0), (1.6, 0.3), (2.2, 1.1), (1.6, 2.0), (0.7, 2.1), (-0.2, 1.3), (-0.5, 0.4)),
    ),
    "United States GP": _make_circuit(
        "United States GP", "Circuit of The Americas (Demo Layout)", "United States", 19, 5513.0, 56, 97.2,
        ((4860.0, 5450.0), (2420.0, 3140.0)),
        [(1, "Big Red Uphill", 0.11, 84.0, 314.0), (3, "Maggotts-style Esses", 0.25, 214.0, 288.0), (11, "Turn 11 Hairpin", 0.44, 72.0, 276.0),
         (12, "Back Straight Braking", 0.62, 82.0, 328.0), (15, "Stadium Section", 0.74, 106.0, 246.0), (19, "Turn 19", 0.89, 174.0, 286.0)],
        ((0.0, 0.0), (1.5, 0.6), (2.4, 1.3), (1.7, 2.3), (0.5, 2.2), (-0.3, 1.3), (-0.5, 0.3)),
    ),
    "Mexico City GP": _make_circuit(
        "Mexico City GP", "Autodromo Hermanos Rodriguez (Demo Layout)", "Mexico", 20, 4304.0, 71, 79.8,
        ((3740.0, 4250.0), (480.0, 960.0)),
        [(1, "Turn 1-3 Chicane", 0.16, 86.0, 342.0), (4, "Turn 4-6", 0.35, 98.0, 296.0), (7, "Esses", 0.56, 206.0, 278.0),
         (12, "Foro Sol Entry", 0.78, 96.0, 292.0), (16, "Foro Sol Exit", 0.86, 108.0, 218.0), (17, "Peraltada", 0.93, 216.0, 264.0)],
        ((0.0, 0.0), (1.9, 0.0), (2.4, 0.9), (1.6, 1.7), (0.5, 1.9), (-0.3, 1.1), (-0.6, 0.2)),
    ),
    "Sao Paulo GP": _make_circuit(
        "Sao Paulo GP", "Autodromo Jose Carlos Pace (Demo Layout)", "Brazil", 21, 4309.0, 71, 73.6,
        ((3720.0, 4260.0), (920.0, 1490.0)),
        [(1, "Senna S", 0.12, 118.0, 322.0), (4, "Descida do Lago", 0.33, 134.0, 314.0), (6, "Ferradura", 0.49, 178.0, 274.0),
         (8, "Laranjinha", 0.60, 104.0, 258.0), (10, "Bico de Pato", 0.72, 86.0, 242.0), (12, "Juncao", 0.84, 108.0, 284.0)],
        ((0.0, 0.0), (1.6, 0.3), (2.2, 1.2), (1.4, 1.9), (0.4, 1.7), (-0.3, 0.9)),
    ),
    "Las Vegas GP": _make_circuit(
        "Las Vegas GP", "Las Vegas Strip Circuit (Demo Layout)", "United States", 22, 6201.0, 50, 95.8,
        ((3840.0, 4960.0), (1460.0, 2120.0)),
        [(1, "Turn 1 Hairpin", 0.10, 94.0, 314.0), (4, "Turn 4", 0.24, 168.0, 286.0), (7, "Sphere Chicane", 0.41, 104.0, 282.0),
         (12, "Strip Entry", 0.60, 118.0, 288.0), (14, "Strip Braking", 0.82, 82.0, 344.0), (17, "Final Kink", 0.93, 242.0, 312.0)],
        ((0.0, 0.0), (2.0, 0.2), (2.7, 0.8), (2.0, 1.6), (0.8, 1.5), (-0.2, 0.9), (-0.7, 0.2)),
    ),
    "Qatar GP": _make_circuit(
        "Qatar GP", "Lusail International Circuit (Demo Layout)", "Qatar", 23, 5419.0, 57, 84.9,
        ((4780.0, 5360.0),),
        [(1, "Turn 1", 0.13, 128.0, 318.0), (4, "Turn 4-5", 0.30, 174.0, 286.0), (6, "Hairpin", 0.43, 98.0, 264.0),
         (10, "High-Speed Left", 0.60, 224.0, 294.0), (12, "Triple Apex Right", 0.74, 246.0, 302.0), (16, "Final Sweeper", 0.90, 152.0, 296.0)],
        ((0.0, 0.0), (1.7, 0.1), (2.3, 1.0), (1.6, 2.0), (0.5, 2.1), (-0.3, 1.3), (-0.6, 0.4)),
    ),
    "Abu Dhabi GP": _make_circuit(
        "Abu Dhabi GP", "Yas Marina Circuit (Demo Layout)", "UAE", 24, 5281.0, 58, 87.3,
        ((1520.0, 2240.0), (2560.0, 3180.0)),
        [(1, "Turn 1", 0.10, 148.0, 308.0), (5, "Hairpin", 0.28, 72.0, 286.0), (6, "Back Chicane", 0.43, 108.0, 324.0),
         (9, "Marsas Sweeper", 0.61, 214.0, 316.0), (12, "Hotel Section", 0.79, 114.0, 268.0), (16, "Final Corner", 0.93, 134.0, 276.0)],
        ((0.0, 0.0), (1.7, 0.2), (2.4, 1.0), (1.7, 1.9), (0.6, 2.1), (-0.3, 1.3), (-0.6, 0.4)),
    ),
}





# Periodic harmonic elevation signatures: (amplitude_m, [(harmonic_k, weight, phase), ...])
_CIRCUIT_ELEVATION_HARMONICS: dict[str, tuple[float, tuple[tuple[int, float, float], ...]]] = {
    "Belgian GP": (48.0, ((1, 0.72, 0.24), (2, 0.34, 0.14), (3, 0.18, 0.55))),
    "Austrian GP": (32.0, ((1, 0.80, 0.28), (2, 0.28, 0.10), (3, 0.12, 0.62))),
    "United States GP": (21.0, ((1, 0.58, 0.12), (2, 0.44, 0.08), (3, 0.22, 0.42))),
    "Sao Paulo GP": (22.0, ((1, 0.74, 0.88), (2, 0.30, 0.32), (3, 0.16, 0.15))),
    "Suzuka GP": (20.0, ((1, 0.52, 0.30), (2, 0.48, 0.78), (3, 0.24, 0.12))),
    "Monaco GP": (21.0, ((1, 0.78, 0.26), (2, 0.32, 0.58), (3, 0.14, 0.10))),
    "Emilia Romagna GP": (16.0, ((1, 0.65, 0.45), (2, 0.35, 0.18))),
    "Spanish GP": (15.0, ((1, 0.70, 0.35), (2, 0.28, 0.75))),
    "Dutch GP": (10.0, ((1, 0.55, 0.20), (2, 0.42, 0.60), (3, 0.20, 0.12))),
    "Hungarian GP": (18.0, ((1, 0.68, 0.40), (2, 0.36, 0.14))),
    "Silverstone GP": (7.5, ((1, 0.60, 0.42), (2, 0.38, 0.15), (3, 0.22, 0.72))),
    "Monza GP": (5.5, ((1, 0.64, 0.52), (2, 0.32, 0.20))),
}


def get_circuit_xy(circuit: CircuitSpec, n_points: int = 400) -> pd.DataFrame:
    """Build a smooth closed 3D demo outline (X, Y, Elevation_m) using periodic Catmull-Rom interpolation."""
    pts = np.array(circuit.control_points, dtype=float)
    n = len(pts)
    t_vals = np.linspace(0.0, 1.0, n_points, endpoint=False)
    xs = np.zeros(n_points, dtype=float)
    ys = np.zeros(n_points, dtype=float)

    for idx, t in enumerate(t_vals):
        scaled = t * n
        i = int(np.floor(scaled)) % n
        u = scaled - np.floor(scaled)
        p0 = pts[(i - 1) % n]
        p1 = pts[i % n]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        u2 = u * u
        u3 = u2 * u
        point = 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * u
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u3
        )
        xs[idx] = point[0]
        ys[idx] = point[1]

    dx = np.diff(np.append(xs, xs[0]))
    dy = np.diff(np.append(ys, ys[0]))
    ds = np.hypot(dx, dy)
    cum = np.concatenate([[0.0], np.cumsum(ds[:-1])])
    total = cum[-1] + ds[-1]
    dist_m = (cum / total) * circuit.length_m

    amp_m, harmonics = _CIRCUIT_ELEVATION_HARMONICS.get(
        circuit.key,
        (6.0, ((1, 0.62, 0.25), (2, 0.35, 0.68))),
    )
    phase_vals = dist_m / max(circuit.length_m, 1.0)
    elev = np.zeros(n_points, dtype=float)
    for k, weight, phase in harmonics:
        elev += weight * np.cos(2.0 * np.pi * (k * phase_vals - phase))
    elev = (elev - elev.min())
    if elev.max() > 1e-6:
        elev = (elev / elev.max()) * (amp_m * 2.0)

    return pd.DataFrame({"Distance_m": dist_m, "X": xs, "Y": ys, "Elevation_m": np.round(elev, 2)})


def _gear_from_speed(speed_kmh: np.ndarray) -> np.ndarray:
    thresholds = [0.0, 96.0, 134.0, 174.0, 214.0, 250.0, 282.0, 308.0]
    gears = np.ones_like(speed_kmh, dtype=int)
    for g_idx, thr in enumerate(thresholds[1:], start=2):
        gears = np.where(speed_kmh >= thr, g_idx, gears)
    return np.clip(gears, 1, 8)


def _rpm_from_speed_gear(speed_kmh: np.ndarray, gears: np.ndarray, shift_bias: float) -> np.ndarray:
    gear_top = np.array([0.0, 108.0, 146.0, 186.0, 226.0, 262.0, 294.0, 322.0, 362.0])
    gear_low = np.array([0.0, 35.0, 82.0, 118.0, 158.0, 198.0, 234.0, 266.0, 292.0])
    low = gear_low[gears]
    high = gear_top[gears]
    ratio = np.clip((speed_kmh - low) / np.maximum(high - low, 1.0), 0.0, 1.0)
    rpm = 8900.0 + ratio * 3350.0 + shift_bias
    return np.round(np.clip(rpm, 6200.0, 12850.0), 0)


def get_available_laps(season: str, gp: str, session: str, driver_code: str) -> list[dict[str, Any]]:
    """Return available demo laps for a driver in a given session."""
    if session == "Qualifying":
        return [
            {"lap_number": 14, "label": "Lap 14 · Q3 Flying (Best)", "pace_offset_s": 0.0, "compound": "SOFT"},
            {"lap_number": 11, "label": "Lap 11 · Q3 Banker", "pace_offset_s": 0.28, "compound": "SOFT"},
            {"lap_number": 7, "label": "Lap 7 · Q2 Flying", "pace_offset_s": 0.44, "compound": "SOFT"},
        ]
    if session == "Sprint":
        return [
            {"lap_number": 16, "label": "Lap 16 · Sprint Push (Best)", "pace_offset_s": 0.0, "compound": "MEDIUM"},
            {"lap_number": 8, "label": "Lap 8 · Mid-Sprint Pace", "pace_offset_s": 0.34, "compound": "MEDIUM"},
        ]
    if "Practice 2" in session:
        return [
            {"lap_number": 9, "label": "Lap 9 · Inter Flying (Best)", "pace_offset_s": 0.0, "compound": "INTERMEDIATE"},
            {"lap_number": 6, "label": "Lap 6 · Inter Baseline (No RPM)", "pace_offset_s": 0.52, "compound": "INTERMEDIATE"},
        ]
    return [
        {"lap_number": 44, "label": "Lap 44 · Stint 3 Flying (Best)", "pace_offset_s": 0.0, "compound": "MEDIUM"},
        {"lap_number": 28, "label": "Lap 28 · Stint 2 Peak", "pace_offset_s": 0.39, "compound": "HARD"},
        {"lap_number": 12, "label": "Lap 12 · Stint 1 High Fuel", "pace_offset_s": 1.15, "compound": "MEDIUM"},
    ]


def get_fastest_lap_number(season: str, gp: str, session: str, driver_code: str) -> int:
    """Return the fastest available lap number for auto-loading on GP/session switches."""
    laps = get_available_laps(season, gp, session, driver_code)
    best = min(laps, key=lambda item: float(item["pace_offset_s"]))
    return int(best["lap_number"])


def generate_session_grid_laps(season: str, gp: str, session: str) -> list[dict[str, Any]]:
    """Generate the fastest deterministic demo lap across all 20 active drivers for a GP/session."""
    codes = get_available_drivers(season, gp=gp)
    return [
        generate_lap_telemetry(season, gp, session, code, get_fastest_lap_number(season, gp, session, code))
        for code in codes
    ]


def generate_lap_telemetry(
    season: str,
    gp: str,
    session: str,
    driver_code: str,
    lap_number: int,
) -> dict[str, Any]:
    """Generate non-uniform raw demo telemetry and lap metadata for one driver lap."""
    circuit = CIRCUITS[gp]
    driver = get_driver_profile(driver_code, season, gp=gp)
    laps_meta = get_available_laps(season, gp, session, driver_code)
    lap_info = next((l for l in laps_meta if l["lap_number"] == lap_number), laps_meta[0])

    is_wet = "Wet" in session
    is_race = session in ("Race", "Sprint")
    season_speed_gain = 1.6 if "2025" in season else 0.0
    wet_factor = 0.885 if is_wet else 1.0
    race_fuel_factor = 0.974 if session == "Sprint" else (0.968 if is_race else 1.0)
    lap_offset_factor = 1.0 - (lap_info["pace_offset_s"] * 0.0042)

    rng = np.random.default_rng(abs(hash((season, gp, session, driver_code, lap_number))) % (2**32))
    base_n = 520
    raw_dist = np.linspace(0.0, circuit.length_m, base_n)
    jitter = rng.normal(0.0, 1.4, size=base_n)
    jitter[0] = 0.0
    jitter[-1] = 0.0
    raw_dist = np.sort(np.clip(raw_dist + jitter, 0.0, circuit.length_m))
    raw_dist[0] = 0.0
    raw_dist[-1] = circuit.length_m

    base_straight = (341.0 if gp in ("Monza GP", "Las Vegas GP", "Azerbaijan GP") else 316.0) + season_speed_gain + driver.top_speed_offset_kmh
    base_straight *= wet_factor * race_fuel_factor * lap_offset_factor

    speed = np.full(base_n, base_straight, dtype=float)
    throttle = np.full(base_n, 100.0, dtype=float)
    brake = np.zeros(base_n, dtype=float)

    for c_idx, corner in enumerate(circuit.corners):
        corner_bias = ((c_idx % 3) - 1) * 0.85
        late_shift = driver.braking_late_m + (1.5 if c_idx % 2 == 0 else -1.0)
        apex_pos = corner.apex_m
        brake_start = max(0.0, corner.start_m + late_shift)
        exit_end = min(circuit.length_m, corner.exit_m)

        apex_speed = (
            corner.base_apex_kmh + driver.apex_delta_kmh + corner_bias + season_speed_gain * 0.7
        ) * wet_factor * race_fuel_factor * lap_offset_factor

        in_brake = (raw_dist >= brake_start) & (raw_dist <= apex_pos)
        if np.any(in_brake):
            u = (raw_dist[in_brake] - brake_start) / max(apex_pos - brake_start, 1.0)
            entry_spd = min(speed[in_brake][0], corner.entry_kmh * wet_factor * race_fuel_factor)
            decel = entry_spd - (entry_spd - apex_speed) * (1.0 - (1.0 - u) ** 1.65)
            speed[in_brake] = np.minimum(speed[in_brake], decel)
            speed_drop = max(0.0, corner.entry_kmh - corner.base_apex_kmh)
            brake_peak = 0.0 if speed_drop < 25.0 else min(96.0, 22.0 + speed_drop * 0.45)
            brake_curve = np.where(
                u < 0.72,
                brake_peak * np.sin(np.pi * np.clip(u / 0.85, 0.0, 1.0)),
                brake_peak * 0.24 * (1.0 - u),
            )
            brake[in_brake] = np.maximum(brake[in_brake], np.clip(brake_curve, 0.0, 100.0))
            throttle[in_brake] = np.where(
                brake_peak < 10.0,
                np.where(u < 0.65, 82.0, 100.0),
                np.where(u < 0.82, 0.0, 18.0 * (u - 0.82) / 0.18),
            )

        recovery_end = min(circuit.length_m, exit_end + 340.0)
        in_exit = (raw_dist > apex_pos) & (raw_dist <= recovery_end)
        if np.any(in_exit):
            u = (raw_dist[in_exit] - apex_pos) / max(recovery_end - apex_pos, 1.0)
            traction_exp = max(0.55, 0.72 - driver.exit_traction_gain * 3.0)
            accel = apex_speed + (base_straight - apex_speed) * (u ** traction_exp)
            speed[in_exit] = np.minimum(speed[in_exit], accel)
            thr_ramp = np.where(u < 0.35, 38.0 + (u / 0.35) * 62.0, 100.0)
            throttle[in_exit] = np.minimum(throttle[in_exit], thr_ramp)

    speed = np.clip(speed + rng.normal(0.0, 0.35, size=base_n), 45.0, 358.0)
    throttle = np.clip(throttle, 0.0, 100.0)
    brake = np.clip(brake, 0.0, 100.0)
    throttle = np.where(brake > 12.0, 0.0, throttle)

    gears = _gear_from_speed(speed)

    rpm_missing = "Practice 2" in session and lap_number == 6
    rpm = None if rpm_missing else _rpm_from_speed_gear(speed, gears, driver.shift_rpm_bias)

    drs_available = not is_wet
    if drs_available:
        drs = np.zeros(base_n, dtype=float)
        for z_start, z_end in circuit.drs_zones:
            drs = np.where((raw_dist >= z_start) & (raw_dist <= z_end) & (throttle > 95.0), 1.0, drs)
        speed = np.where(drs > 0.5, speed + 8.5, speed)
    else:
        drs = None

    v_ms = speed / 3.6
    ds = np.diff(raw_dist)
    v_avg = 0.5 * (v_ms[:-1] + v_ms[1:])
    dt = ds / v_avg
    time_s = np.concatenate([[0.0], np.cumsum(dt)])

    t_s1 = float(np.interp(circuit.s1_end_m, raw_dist, time_s))
    t_s2 = float(np.interp(circuit.s2_end_m, raw_dist, time_s)) - t_s1
    t_s3 = float(time_s[-1]) - t_s1 - t_s2

    df = pd.DataFrame(
        {
            "Distance_m": raw_dist,
            "Time_s": time_s,
            "Speed_kmh": np.round(speed, 2),
            "Throttle_pct": np.round(throttle, 1),
            "Brake_pct": np.round(brake, 1),
            "Gear": gears,
            "RPM": rpm if rpm is not None else np.nan,
            "DRS": drs if drs is not None else np.nan,
        }
    )

    return {
        "source_mode": "DEMO",
        "driver": driver,
        "circuit": circuit,
        "season": season,
        "session": session,
        "lap_number": lap_number,
        "lap_label": lap_info["label"],
        "compound": lap_info["compound"],
        "lap_time_s": float(time_s[-1]),
        "sector_1_s": t_s1,
        "sector_2_s": t_s2,
        "sector_3_s": t_s3,
        "telemetry": df,
        "channel_status": {
            "Speed_kmh": "measured (demo)",
            "Throttle_pct": "measured (demo)",
            "Brake_pct": "measured (demo)",
            "Gear": "measured (demo)",
            "RPM": "unavailable" if rpm_missing else "measured (demo)",
            "DRS": "unavailable (wet / disabled)" if not drs_available else "measured (demo)",
        },
    }


def _build_stint_plan(driver_code: str, total_laps: int) -> list[tuple[str, int, int]]:
    """Build deterministic realistic 1-stop or 2-stop stint plan scaled to any circuit's lap count."""
    s1_end = max(8, int(round(total_laps * 0.34)))
    s2_end = max(s1_end + 8, int(round(total_laps * 0.71)))
    if s2_end >= total_laps - 4:
        return [("MEDIUM", 1, s1_end), ("HARD", s1_end + 1, total_laps)]

    variant = sum(ord(ch) for ch in driver_code) % 4
    if variant == 0:
        return [("MEDIUM", 1, s1_end), ("HARD", s1_end + 1, s2_end), ("SOFT", s2_end + 1, total_laps)]
    if variant == 1:
        return [("MEDIUM", 1, s1_end + 2), ("HARD", s1_end + 3, s2_end + 2), ("MEDIUM", s2_end + 3, total_laps)]
    if variant == 2:
        return [("SOFT", 1, max(6, s1_end - 3)), ("HARD", max(7, s1_end - 2), s2_end), ("MEDIUM", s2_end + 1, total_laps)]
    return [("MEDIUM", 1, s1_end + 4), ("HARD", s1_end + 5, total_laps)]


def generate_race_strategy_laps(
    season: str,
    gp: str,
    driver_a: str,
    driver_b: str,
) -> dict[str, Any]:
    """Generate clearly labelled demo stint and lap-time history for Race Strategy across any driver/circuit."""
    circuit = CIRCUITS[gp]
    total_laps = circuit.race_laps
    base_lap_s = circuit.base_race_lap_s
    if "2024" in season:
        base_lap_s += 0.55

    import zlib
    compound_offset = {"SOFT": -0.68, "MEDIUM": 0.0, "HARD": 0.56}
    compound_deg = {"SOFT": 0.092, "MEDIUM": 0.060, "HARD": 0.044}

    rows = []
    pit_events = []
    for code in [driver_a, driver_b]:
        drv = get_driver_profile(code, season, gp=gp)
        seed = zlib.crc32(f"race|{season}|{gp}|{code}".encode("utf-8"))
        rng = np.random.default_rng(seed)
        plan = _build_stint_plan(code, total_laps)
        for stint_idx, (compound, start_lap, end_lap) in enumerate(plan, start=1):
            is_last_stint = stint_idx == len(plan)
            for lap in range(start_lap, end_lap + 1):
                tyre_age = lap - start_lap + 1
                fuel_effect = (total_laps - lap) * 0.022
                deg = (tyre_age - 1) * compound_deg[compound] * drv.deg_rate_factor
                noise = float(rng.normal(0.0, 0.08))
                pit_in = (lap == end_lap) and not is_last_stint
                pit_out = (lap == start_lap) and (stint_idx > 1)
                pit_penalty = 3.8 if pit_in else (18.4 if pit_out else 0.0)
                lap_time = base_lap_s + drv.race_base_pace_s + compound_offset[compound] + fuel_effect + deg + noise + pit_penalty
                rows.append(
                    {
                        "Driver": code,
                        "LapNumber": lap,
                        "Stint": stint_idx,
                        "Compound": compound,
                        "TyreLife": tyre_age,
                        "LapTime_s": round(lap_time, 3),
                        "PitInLap": pit_in,
                        "PitOutLap": pit_out,
                        "Provenance": "Measured (Demo)",
                    }
                )
            if not is_last_stint:
                next_compound = plan[stint_idx][0]
                pit_events.append(
                    {
                        "Driver": code,
                        "PitLap": end_lap,
                        "FromCompound": compound,
                        "ToCompound": next_compound,
                        "PitLoss_s": round(21.4 + float(rng.uniform(0.1, 1.1)), 2),
                    }
                )

    return {
        "source_mode": "DEMO",
        "circuit": circuit,
        "total_laps": total_laps,
        "laps_df": pd.DataFrame(rows),
        "pit_stops_df": pd.DataFrame(pit_events),
    }

