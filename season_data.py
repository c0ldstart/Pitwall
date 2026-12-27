"""Comprehensive Formula 1 season calendar, Sprint schedule, and round-aware driver catalog."""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class DriverProfile:
    code: str
    name: str
    number: int
    team: str
    nationality: str
    top_speed_offset_kmh: float
    braking_late_m: float
    apex_delta_kmh: float
    exit_traction_gain: float
    shift_rpm_bias: float
    race_base_pace_s: float
    deg_rate_factor: float
    team_color_dark: str
    team_color_light: str
    portrait_path: str
    championships: int
    wins: int
    podiums: int
    poles: int
    fastest_laps: int
    career_starts: int


@dataclass(frozen=True)
class SeasonRoundSpec:
    season: str
    round_number: int
    gp_key: str
    official_name: str
    circuit_name: str
    country: str
    race_date: str
    date_short: str
    sprint_weekend: bool
    sessions: tuple[str, ...]


TEAM_COLORS: dict[str, tuple[str, str]] = {
    "Red Bull Racing": ("#4C9AFF", "#1D4ED8"),
    "McLaren": ("#FF8C24", "#C2410C"),
    "Ferrari": ("#F03248", "#B91C1C"),
    "Mercedes": ("#27F4D2", "#0F766E"),
    "Aston Martin": ("#358C75", "#047857"),
    "Alpine": ("#FF87BC", "#BE185D"),
    "Haas": ("#B6BABD", "#475569"),
    "Racing Bulls": ("#6692FF", "#2563EB"),
    "Williams": ("#37BEDD", "#0284C7"),
    "Kick Sauber": ("#52E252", "#15803D"),
}


DRIVERS: dict[str, DriverProfile] = {
    "VER": DriverProfile(
        code="VER",
        name="Max Verstappen (Demo)",
        number=1,
        team="Red Bull Racing",
        nationality="NED",
        top_speed_offset_kmh=1.8,
        braking_late_m=7.5,
        apex_delta_kmh=2.1,
        exit_traction_gain=0.015,
        shift_rpm_bias=140.0,
        race_base_pace_s=0.0,
        deg_rate_factor=0.95,
        team_color_dark="#4C9AFF",
        team_color_light="#1D4ED8",
        portrait_path="assets/drivers/ver.jpg",
        championships=4,
        wins=63,
        podiums=112,
        poles=40,
        fastest_laps=33,
        career_starts=209,
    ),
    "NOR": DriverProfile(
        code="NOR",
        name="Lando Norris (Demo)",
        number=4,
        team="McLaren",
        nationality="GBR",
        top_speed_offset_kmh=0.6,
        braking_late_m=3.5,
        apex_delta_kmh=2.8,
        exit_traction_gain=0.028,
        shift_rpm_bias=80.0,
        race_base_pace_s=0.08,
        deg_rate_factor=0.88,
        team_color_dark="#FF8C24",
        team_color_light="#C2410C",
        portrait_path="assets/drivers/nor.jpg",
        championships=0,
        wins=4,
        podiums=26,
        poles=9,
        fastest_laps=12,
        career_starts=128,
    ),
    "PIA": DriverProfile(
        code="PIA",
        name="Oscar Piastri (Demo)",
        number=81,
        team="McLaren",
        nationality="AUS",
        top_speed_offset_kmh=0.8,
        braking_late_m=4.2,
        apex_delta_kmh=2.4,
        exit_traction_gain=0.024,
        shift_rpm_bias=65.0,
        race_base_pace_s=0.12,
        deg_rate_factor=0.90,
        team_color_dark="#FF8C24",
        team_color_light="#C2410C",
        portrait_path="assets/drivers/pia.jpg",
        championships=0,
        wins=2,
        podiums=10,
        poles=0,
        fastest_laps=3,
        career_starts=46,
    ),
    "LEC": DriverProfile(
        code="LEC",
        name="Charles Leclerc (Demo)",
        number=16,
        team="Ferrari",
        nationality="MON",
        top_speed_offset_kmh=2.2,
        braking_late_m=8.2,
        apex_delta_kmh=1.4,
        exit_traction_gain=0.012,
        shift_rpm_bias=190.0,
        race_base_pace_s=0.14,
        deg_rate_factor=1.06,
        team_color_dark="#F03248",
        team_color_light="#B91C1C",
        portrait_path="assets/drivers/lec.jpg",
        championships=0,
        wins=8,
        podiums=43,
        poles=26,
        fastest_laps=10,
        career_starts=147,
    ),
    "HAM": DriverProfile(
        code="HAM",
        name="Lewis Hamilton (Demo)",
        number=44,
        team="Ferrari",
        nationality="GBR",
        top_speed_offset_kmh=0.9,
        braking_late_m=4.8,
        apex_delta_kmh=1.9,
        exit_traction_gain=0.020,
        shift_rpm_bias=-60.0,
        race_base_pace_s=0.19,
        deg_rate_factor=0.92,
        team_color_dark="#F03248",
        team_color_light="#B91C1C",
        portrait_path="assets/drivers/ham.jpg",
        championships=7,
        wins=105,
        podiums=202,
        poles=104,
        fastest_laps=67,
        career_starts=356,
    ),
    "RUS": DriverProfile(
        code="RUS",
        name="George Russell (Demo)",
        number=63,
        team="Mercedes",
        nationality="GBR",
        top_speed_offset_kmh=1.1,
        braking_late_m=5.1,
        apex_delta_kmh=1.7,
        exit_traction_gain=0.016,
        shift_rpm_bias=50.0,
        race_base_pace_s=0.22,
        deg_rate_factor=0.96,
        team_color_dark="#27F4D2",
        team_color_light="#0F766E",
        portrait_path="assets/drivers/rus.jpg",
        championships=0,
        wins=3,
        podiums=15,
        poles=5,
        fastest_laps=8,
        career_starts=128,
    ),
    "ANT": DriverProfile(
        code="ANT",
        name="Kimi Antonelli (Demo)",
        number=12,
        team="Mercedes",
        nationality="ITA",
        top_speed_offset_kmh=0.7,
        braking_late_m=4.0,
        apex_delta_kmh=1.5,
        exit_traction_gain=0.014,
        shift_rpm_bias=95.0,
        race_base_pace_s=0.38,
        deg_rate_factor=1.03,
        team_color_dark="#27F4D2",
        team_color_light="#0F766E",
        portrait_path="assets/drivers/ant.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=0,
    ),
    "LAW": DriverProfile(
        code="LAW",
        name="Liam Lawson (Demo)",
        number=30,
        team="Red Bull Racing",
        nationality="NZL",
        top_speed_offset_kmh=0.5,
        braking_late_m=3.8,
        apex_delta_kmh=1.2,
        exit_traction_gain=0.011,
        shift_rpm_bias=40.0,
        race_base_pace_s=0.41,
        deg_rate_factor=1.04,
        team_color_dark="#4C9AFF",
        team_color_light="#1D4ED8",
        portrait_path="assets/drivers/law.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=11,
    ),
    "ALO": DriverProfile(
        code="ALO",
        name="Fernando Alonso (Demo)",
        number=14,
        team="Aston Martin",
        nationality="ESP",
        top_speed_offset_kmh=-0.2,
        braking_late_m=6.0,
        apex_delta_kmh=1.3,
        exit_traction_gain=0.018,
        shift_rpm_bias=-40.0,
        race_base_pace_s=0.48,
        deg_rate_factor=0.94,
        team_color_dark="#358C75",
        team_color_light="#047857",
        portrait_path="assets/drivers/alo.jpg",
        championships=2,
        wins=32,
        podiums=106,
        poles=22,
        fastest_laps=26,
        career_starts=401,
    ),
    "STR": DriverProfile(
        code="STR",
        name="Lance Stroll (Demo)",
        number=18,
        team="Aston Martin",
        nationality="CAN",
        top_speed_offset_kmh=-0.5,
        braking_late_m=2.2,
        apex_delta_kmh=0.6,
        exit_traction_gain=0.008,
        shift_rpm_bias=-80.0,
        race_base_pace_s=0.68,
        deg_rate_factor=1.05,
        team_color_dark="#358C75",
        team_color_light="#047857",
        portrait_path="assets/drivers/str.jpg",
        championships=0,
        wins=0,
        podiums=3,
        poles=1,
        fastest_laps=0,
        career_starts=166,
    ),
    "GAS": DriverProfile(
        code="GAS",
        name="Pierre Gasly (Demo)",
        number=10,
        team="Alpine",
        nationality="FRA",
        top_speed_offset_kmh=0.1,
        braking_late_m=4.1,
        apex_delta_kmh=0.9,
        exit_traction_gain=0.010,
        shift_rpm_bias=25.0,
        race_base_pace_s=0.54,
        deg_rate_factor=1.01,
        team_color_dark="#FF87BC",
        team_color_light="#BE185D",
        portrait_path="assets/drivers/gas.jpg",
        championships=0,
        wins=1,
        podiums=5,
        poles=0,
        fastest_laps=3,
        career_starts=153,
    ),
    "DOO": DriverProfile(
        code="DOO",
        name="Jack Doohan (Demo)",
        number=7,
        team="Alpine",
        nationality="AUS",
        top_speed_offset_kmh=-0.4,
        braking_late_m=2.6,
        apex_delta_kmh=0.5,
        exit_traction_gain=0.007,
        shift_rpm_bias=15.0,
        race_base_pace_s=0.72,
        deg_rate_factor=1.06,
        team_color_dark="#FF87BC",
        team_color_light="#BE185D",
        portrait_path="assets/drivers/doo.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=1,
    ),
    "OCO": DriverProfile(
        code="OCO",
        name="Esteban Ocon (Demo)",
        number=31,
        team="Haas",
        nationality="FRA",
        top_speed_offset_kmh=0.2,
        braking_late_m=3.9,
        apex_delta_kmh=0.8,
        exit_traction_gain=0.009,
        shift_rpm_bias=-20.0,
        race_base_pace_s=0.58,
        deg_rate_factor=0.99,
        team_color_dark="#B6BABD",
        team_color_light="#475569",
        portrait_path="assets/drivers/oco.jpg",
        championships=0,
        wins=1,
        podiums=4,
        poles=0,
        fastest_laps=1,
        career_starts=156,
    ),
    "BEA": DriverProfile(
        code="BEA",
        name="Oliver Bearman (Demo)",
        number=87,
        team="Haas",
        nationality="GBR",
        top_speed_offset_kmh=0.0,
        braking_late_m=3.4,
        apex_delta_kmh=0.7,
        exit_traction_gain=0.009,
        shift_rpm_bias=55.0,
        race_base_pace_s=0.64,
        deg_rate_factor=1.03,
        team_color_dark="#B6BABD",
        team_color_light="#475569",
        portrait_path="assets/drivers/bea.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=3,
    ),
    "TSU": DriverProfile(
        code="TSU",
        name="Yuki Tsunoda (Demo)",
        number=22,
        team="Racing Bulls",
        nationality="JPN",
        top_speed_offset_kmh=0.4,
        braking_late_m=4.6,
        apex_delta_kmh=1.1,
        exit_traction_gain=0.011,
        shift_rpm_bias=75.0,
        race_base_pace_s=0.52,
        deg_rate_factor=1.02,
        team_color_dark="#6692FF",
        team_color_light="#2563EB",
        portrait_path="assets/drivers/tsu.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=1,
        career_starts=87,
    ),
    "HAD": DriverProfile(
        code="HAD",
        name="Isack Hadjar (Demo)",
        number=6,
        team="Racing Bulls",
        nationality="FRA",
        top_speed_offset_kmh=0.1,
        braking_late_m=3.3,
        apex_delta_kmh=0.8,
        exit_traction_gain=0.010,
        shift_rpm_bias=60.0,
        race_base_pace_s=0.66,
        deg_rate_factor=1.05,
        team_color_dark="#6692FF",
        team_color_light="#2563EB",
        portrait_path="assets/drivers/had.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=0,
    ),
    "RIC": DriverProfile(
        code="RIC",
        name="Daniel Ricciardo (Demo)",
        number=3,
        team="Racing Bulls",
        nationality="AUS",
        top_speed_offset_kmh=0.2,
        braking_late_m=5.3,
        apex_delta_kmh=0.9,
        exit_traction_gain=0.009,
        shift_rpm_bias=10.0,
        race_base_pace_s=0.59,
        deg_rate_factor=1.01,
        team_color_dark="#6692FF",
        team_color_light="#2563EB",
        portrait_path="assets/drivers/ric.jpg",
        championships=0,
        wins=8,
        podiums=32,
        poles=3,
        fastest_laps=17,
        career_starts=257,
    ),
    "ALB": DriverProfile(
        code="ALB",
        name="Alexander Albon (Demo)",
        number=23,
        team="Williams",
        nationality="THA",
        top_speed_offset_kmh=1.5,
        braking_late_m=3.7,
        apex_delta_kmh=0.6,
        exit_traction_gain=0.008,
        shift_rpm_bias=-15.0,
        race_base_pace_s=0.57,
        deg_rate_factor=0.98,
        team_color_dark="#37BEDD",
        team_color_light="#0284C7",
        portrait_path="assets/drivers/alb.jpg",
        championships=0,
        wins=0,
        podiums=2,
        poles=0,
        fastest_laps=0,
        career_starts=104,
    ),
    "SAI": DriverProfile(
        code="SAI",
        name="Carlos Sainz (Demo)",
        number=55,
        team="Williams",
        nationality="ESP",
        top_speed_offset_kmh=1.3,
        braking_late_m=5.6,
        apex_delta_kmh=1.5,
        exit_traction_gain=0.017,
        shift_rpm_bias=45.0,
        race_base_pace_s=0.35,
        deg_rate_factor=0.93,
        team_color_dark="#37BEDD",
        team_color_light="#0284C7",
        portrait_path="assets/drivers/sai.jpg",
        championships=0,
        wins=4,
        podiums=27,
        poles=6,
        fastest_laps=4,
        career_starts=206,
    ),
    "SAR": DriverProfile(
        code="SAR",
        name="Logan Sargeant (Demo)",
        number=2,
        team="Williams",
        nationality="USA",
        top_speed_offset_kmh=0.4,
        braking_late_m=2.4,
        apex_delta_kmh=0.3,
        exit_traction_gain=0.005,
        shift_rpm_bias=-35.0,
        race_base_pace_s=0.81,
        deg_rate_factor=1.08,
        team_color_dark="#37BEDD",
        team_color_light="#0284C7",
        portrait_path="assets/drivers/sar.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=36,
    ),
    "COL": DriverProfile(
        code="COL",
        name="Franco Colapinto (Demo)",
        number=43,
        team="Williams",
        nationality="ARG",
        top_speed_offset_kmh=1.0,
        braking_late_m=4.1,
        apex_delta_kmh=0.8,
        exit_traction_gain=0.011,
        shift_rpm_bias=50.0,
        race_base_pace_s=0.61,
        deg_rate_factor=1.04,
        team_color_dark="#37BEDD",
        team_color_light="#0284C7",
        portrait_path="assets/drivers/col.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=9,
    ),
    "HUL": DriverProfile(
        code="HUL",
        name="Nico Hulkenberg (Demo)",
        number=27,
        team="Kick Sauber",
        nationality="GER",
        top_speed_offset_kmh=0.5,
        braking_late_m=4.3,
        apex_delta_kmh=0.9,
        exit_traction_gain=0.010,
        shift_rpm_bias=10.0,
        race_base_pace_s=0.61,
        deg_rate_factor=1.02,
        team_color_dark="#52E252",
        team_color_light="#15803D",
        portrait_path="assets/drivers/hul.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=1,
        fastest_laps=2,
        career_starts=227,
    ),
    "BOR": DriverProfile(
        code="BOR",
        name="Gabriel Bortoleto (Demo)",
        number=5,
        team="Kick Sauber",
        nationality="BRA",
        top_speed_offset_kmh=0.2,
        braking_late_m=3.1,
        apex_delta_kmh=0.7,
        exit_traction_gain=0.008,
        shift_rpm_bias=35.0,
        race_base_pace_s=0.74,
        deg_rate_factor=1.06,
        team_color_dark="#52E252",
        team_color_light="#15803D",
        portrait_path="assets/drivers/bor.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=0,
        career_starts=0,
    ),
    "PER": DriverProfile(
        code="PER",
        name="Sergio Perez (Demo)",
        number=11,
        team="Red Bull Racing",
        nationality="MEX",
        top_speed_offset_kmh=1.2,
        braking_late_m=4.0,
        apex_delta_kmh=1.1,
        exit_traction_gain=0.012,
        shift_rpm_bias=20.0,
        race_base_pace_s=0.39,
        deg_rate_factor=0.97,
        team_color_dark="#4C9AFF",
        team_color_light="#1D4ED8",
        portrait_path="assets/drivers/per.jpg",
        championships=0,
        wins=6,
        podiums=39,
        poles=3,
        fastest_laps=12,
        career_starts=281,
    ),
    "MAG": DriverProfile(
        code="MAG",
        name="Kevin Magnussen (Demo)",
        number=20,
        team="Haas",
        nationality="DEN",
        top_speed_offset_kmh=0.4,
        braking_late_m=4.4,
        apex_delta_kmh=0.6,
        exit_traction_gain=0.008,
        shift_rpm_bias=15.0,
        race_base_pace_s=0.67,
        deg_rate_factor=1.05,
        team_color_dark="#B6BABD",
        team_color_light="#475569",
        portrait_path="assets/drivers/mag.jpg",
        championships=0,
        wins=0,
        podiums=1,
        poles=1,
        fastest_laps=3,
        career_starts=185,
    ),
    "BOT": DriverProfile(
        code="BOT",
        name="Valtteri Bottas (Demo)",
        number=77,
        team="Kick Sauber",
        nationality="FIN",
        top_speed_offset_kmh=0.6,
        braking_late_m=3.9,
        apex_delta_kmh=0.8,
        exit_traction_gain=0.009,
        shift_rpm_bias=-25.0,
        race_base_pace_s=0.69,
        deg_rate_factor=1.00,
        team_color_dark="#52E252",
        team_color_light="#15803D",
        portrait_path="assets/drivers/bot.jpg",
        championships=0,
        wins=10,
        podiums=67,
        poles=20,
        fastest_laps=19,
        career_starts=246,
    ),
    "ZHO": DriverProfile(
        code="ZHO",
        name="Zhou Guanyu (Demo)",
        number=24,
        team="Kick Sauber",
        nationality="CHN",
        top_speed_offset_kmh=0.1,
        braking_late_m=2.8,
        apex_delta_kmh=0.5,
        exit_traction_gain=0.007,
        shift_rpm_bias=-30.0,
        race_base_pace_s=0.76,
        deg_rate_factor=1.04,
        team_color_dark="#52E252",
        team_color_light="#15803D",
        portrait_path="assets/drivers/zho.jpg",
        championships=0,
        wins=0,
        podiums=0,
        poles=0,
        fastest_laps=2,
        career_starts=68,
    ),
}


SEASONS = ["2025 (Demo)", "2024 (Demo)"]

SEASON_2025_DRIVERS = [
    "VER", "LAW", "NOR", "PIA", "LEC", "HAM", "RUS", "ANT", "ALO", "STR",
    "GAS", "DOO", "OCO", "BEA", "TSU", "HAD", "ALB", "SAI", "HUL", "BOR",
]

# 2024 opening-round baseline 20-driver grid (mid-season swaps applied dynamically per GP)
SEASON_2024_DRIVERS = [
    "VER", "PER", "NOR", "PIA", "LEC", "SAI", "HAM", "RUS", "ALO", "STR",
    "GAS", "OCO", "HUL", "MAG", "TSU", "RIC", "ALB", "SAR", "BOT", "ZHO",
]

_SEASON_2024_TEAM_OVERRIDES: dict[str, str] = {
    "HAM": "Mercedes",
    "SAI": "Ferrari",
    "OCO": "Alpine",
    "HUL": "Haas",
    "LAW": "Racing Bulls",
    "BEA": "Haas",
}


def _round(
    season: str,
    round_number: int,
    gp_key: str,
    official_name: str,
    circuit_name: str,
    country: str,
    race_date: str,
    date_short: str,
    sprint_weekend: bool = False,
    custom_sessions: tuple[str, ...] | None = None,
) -> SeasonRoundSpec:
    sessions = custom_sessions or (
        ("Qualifying", "Sprint", "Race") if sprint_weekend else ("Qualifying", "Race")
    )
    return SeasonRoundSpec(
        season=season,
        round_number=round_number,
        gp_key=gp_key,
        official_name=official_name,
        circuit_name=circuit_name,
        country=country,
        race_date=race_date,
        date_short=date_short,
        sprint_weekend=sprint_weekend,
        sessions=sessions,
    )


SEASON_2024_CALENDAR: tuple[SeasonRoundSpec, ...] = (
    _round("2024 (Demo)", 1, "Bahrain GP", "Bahrain Grand Prix", "Bahrain International Circuit", "Bahrain", "2024-03-02", "Mar 02"),
    _round("2024 (Demo)", 2, "Saudi Arabian GP", "Saudi Arabian Grand Prix", "Jeddah Corniche Circuit", "Saudi Arabia", "2024-03-09", "Mar 09"),
    _round("2024 (Demo)", 3, "Australian GP", "Australian Grand Prix", "Albert Park Circuit", "Australia", "2024-03-24", "Mar 24"),
    _round(
        "2024 (Demo)", 4, "Suzuka GP", "Japanese Grand Prix", "Suzuka International Racing Course", "Japan",
        "2024-04-07", "Apr 07", custom_sessions=("Qualifying", "Practice 2 (Wet · No DRS)", "Race"),
    ),
    _round("2024 (Demo)", 5, "Chinese GP", "Chinese Grand Prix", "Shanghai International Circuit", "China", "2024-04-21", "Apr 21", sprint_weekend=True),
    _round("2024 (Demo)", 6, "Miami GP", "Miami Grand Prix", "Miami International Autodrome", "United States", "2024-05-05", "May 05", sprint_weekend=True),
    _round("2024 (Demo)", 7, "Emilia Romagna GP", "Emilia Romagna Grand Prix", "Autodromo Enzo e Dino Ferrari", "Italy", "2024-05-19", "May 19"),
    _round("2024 (Demo)", 8, "Monaco GP", "Monaco Grand Prix", "Circuit de Monaco", "Monaco", "2024-05-26", "May 26"),
    _round("2024 (Demo)", 9, "Canadian GP", "Canadian Grand Prix", "Circuit Gilles-Villeneuve", "Canada", "2024-06-09", "Jun 09"),
    _round("2024 (Demo)", 10, "Spanish GP", "Spanish Grand Prix", "Circuit de Barcelona-Catalunya", "Spain", "2024-06-23", "Jun 23"),
    _round("2024 (Demo)", 11, "Austrian GP", "Austrian Grand Prix", "Red Bull Ring", "Austria", "2024-06-30", "Jun 30", sprint_weekend=True),
    _round("2024 (Demo)", 12, "Silverstone GP", "British Grand Prix", "Silverstone Circuit", "United Kingdom", "2024-07-07", "Jul 07"),
    _round("2024 (Demo)", 13, "Hungarian GP", "Hungarian Grand Prix", "Hungaroring", "Hungary", "2024-07-21", "Jul 21"),
    _round("2024 (Demo)", 14, "Belgian GP", "Belgian Grand Prix", "Circuit de Spa-Francorchamps", "Belgium", "2024-07-28", "Jul 28"),
    _round("2024 (Demo)", 15, "Dutch GP", "Dutch Grand Prix", "Circuit Zandvoort", "Netherlands", "2024-08-25", "Aug 25"),
    _round("2024 (Demo)", 16, "Monza GP", "Italian Grand Prix", "Autodromo Nazionale Monza", "Italy", "2024-09-01", "Sep 01"),
    _round("2024 (Demo)", 17, "Azerbaijan GP", "Azerbaijan Grand Prix", "Baku City Circuit", "Azerbaijan", "2024-09-15", "Sep 15"),
    _round("2024 (Demo)", 18, "Singapore GP", "Singapore Grand Prix", "Marina Bay Street Circuit", "Singapore", "2024-09-22", "Sep 22"),
    _round("2024 (Demo)", 19, "United States GP", "United States Grand Prix", "Circuit of the Americas", "United States", "2024-10-20", "Oct 20", sprint_weekend=True),
    _round("2024 (Demo)", 20, "Mexico City GP", "Mexico City Grand Prix", "Autodromo Hermanos Rodriguez", "Mexico", "2024-10-27", "Oct 27"),
    _round("2024 (Demo)", 21, "Sao Paulo GP", "Sao Paulo Grand Prix", "Autodromo Jose Carlos Pace", "Brazil", "2024-11-03", "Nov 03", sprint_weekend=True),
    _round("2024 (Demo)", 22, "Las Vegas GP", "Las Vegas Grand Prix", "Las Vegas Strip Circuit", "United States", "2024-11-23", "Nov 23"),
    _round("2024 (Demo)", 23, "Qatar GP", "Qatar Grand Prix", "Lusail International Circuit", "Qatar", "2024-12-01", "Dec 01", sprint_weekend=True),
    _round("2024 (Demo)", 24, "Abu Dhabi GP", "Abu Dhabi Grand Prix", "Yas Marina Circuit", "UAE", "2024-12-08", "Dec 08"),
)


SEASON_2025_CALENDAR: tuple[SeasonRoundSpec, ...] = (
    _round("2025 (Demo)", 1, "Australian GP", "Australian Grand Prix", "Albert Park Circuit", "Australia", "2025-03-16", "Mar 16"),
    _round("2025 (Demo)", 2, "Chinese GP", "Chinese Grand Prix", "Shanghai International Circuit", "China", "2025-03-23", "Mar 23", sprint_weekend=True),
    _round("2025 (Demo)", 3, "Suzuka GP", "Japanese Grand Prix", "Suzuka International Racing Course", "Japan", "2025-04-06", "Apr 06"),
    _round("2025 (Demo)", 4, "Bahrain GP", "Bahrain Grand Prix", "Bahrain International Circuit", "Bahrain", "2025-04-13", "Apr 13"),
    _round("2025 (Demo)", 5, "Saudi Arabian GP", "Saudi Arabian Grand Prix", "Jeddah Corniche Circuit", "Saudi Arabia", "2025-04-20", "Apr 20"),
    _round("2025 (Demo)", 6, "Miami GP", "Miami Grand Prix", "Miami International Autodrome", "United States", "2025-05-04", "May 04", sprint_weekend=True),
    _round("2025 (Demo)", 7, "Emilia Romagna GP", "Emilia Romagna Grand Prix", "Autodromo Enzo e Dino Ferrari", "Italy", "2025-05-18", "May 18"),
    _round("2025 (Demo)", 8, "Monaco GP", "Monaco Grand Prix", "Circuit de Monaco", "Monaco", "2025-05-25", "May 25"),
    _round("2025 (Demo)", 9, "Spanish GP", "Spanish Grand Prix", "Circuit de Barcelona-Catalunya", "Spain", "2025-06-01", "Jun 01"),
    _round("2025 (Demo)", 10, "Canadian GP", "Canadian Grand Prix", "Circuit Gilles-Villeneuve", "Canada", "2025-06-15", "Jun 15"),
    _round("2025 (Demo)", 11, "Austrian GP", "Austrian Grand Prix", "Red Bull Ring", "Austria", "2025-06-29", "Jun 29"),
    _round("2025 (Demo)", 12, "Silverstone GP", "British Grand Prix", "Silverstone Circuit", "United Kingdom", "2025-07-06", "Jul 06"),
    _round("2025 (Demo)", 13, "Belgian GP", "Belgian Grand Prix", "Circuit de Spa-Francorchamps", "Belgium", "2025-07-27", "Jul 27", sprint_weekend=True),
    _round("2025 (Demo)", 14, "Hungarian GP", "Hungarian Grand Prix", "Hungaroring", "Hungary", "2025-08-03", "Aug 03"),
    _round("2025 (Demo)", 15, "Dutch GP", "Dutch Grand Prix", "Circuit Zandvoort", "Netherlands", "2025-08-31", "Aug 31"),
    _round("2025 (Demo)", 16, "Monza GP", "Italian Grand Prix", "Autodromo Nazionale Monza", "Italy", "2025-09-07", "Sep 07"),
    _round("2025 (Demo)", 17, "Azerbaijan GP", "Azerbaijan Grand Prix", "Baku City Circuit", "Azerbaijan", "2025-09-21", "Sep 21"),
    _round("2025 (Demo)", 18, "Singapore GP", "Singapore Grand Prix", "Marina Bay Street Circuit", "Singapore", "2025-10-05", "Oct 05"),
    _round("2025 (Demo)", 19, "United States GP", "United States Grand Prix", "Circuit of the Americas", "United States", "2025-10-19", "Oct 19", sprint_weekend=True),
    _round("2025 (Demo)", 20, "Mexico City GP", "Mexico City Grand Prix", "Autodromo Hermanos Rodriguez", "Mexico", "2025-11-02", "Nov 02"),
    _round("2025 (Demo)", 21, "Sao Paulo GP", "Sao Paulo Grand Prix", "Autodromo Jose Carlos Pace", "Brazil", "2025-11-09", "Nov 09", sprint_weekend=True),
    _round("2025 (Demo)", 22, "Las Vegas GP", "Las Vegas Grand Prix", "Las Vegas Strip Circuit", "United States", "2025-11-22", "Nov 22"),
    _round("2025 (Demo)", 23, "Qatar GP", "Qatar Grand Prix", "Lusail International Circuit", "Qatar", "2025-11-30", "Nov 30", sprint_weekend=True),
    _round("2025 (Demo)", 24, "Abu Dhabi GP", "Abu Dhabi Grand Prix", "Yas Marina Circuit", "UAE", "2025-12-07", "Dec 07"),
)


SEASON_CALENDARS: dict[str, tuple[SeasonRoundSpec, ...]] = {
    "2025 (Demo)": SEASON_2025_CALENDAR,
    "2024 (Demo)": SEASON_2024_CALENDAR,
}

_ROUND_LOOKUP: dict[tuple[str, str], SeasonRoundSpec] = {
    (spec.season, spec.gp_key): spec
    for calendar in SEASON_CALENDARS.values()
    for spec in calendar
}

SESSIONS_BY_SEASON_GP: dict[tuple[str, str], list[str]] = {
    (spec.season, spec.gp_key): list(spec.sessions)
    for calendar in SEASON_CALENDARS.values()
    for spec in calendar
}


def get_season_calendar(season: str) -> list[SeasonRoundSpec]:
    """Return chronologically sorted round specifications for a given season."""
    return list(SEASON_CALENDARS.get(season, SEASON_2025_CALENDAR))


def get_round_spec(season: str, gp: str) -> SeasonRoundSpec | None:
    """Return SeasonRoundSpec for a season and Grand Prix key."""
    return _ROUND_LOOKUP.get((season, gp))


def format_gp_option(season: str, gp: str) -> str:
    """Format a Grand Prix selector label with round number, GP name, race date, and Sprint tag."""
    spec = get_round_spec(season, gp)
    if spec is None:
        return gp
    sprint_suffix = " · Sprint" if spec.sprint_weekend else ""
    return f"R{spec.round_number:02d} · {spec.gp_key} · {spec.date_short}{sprint_suffix}"


def get_available_gps(season: str) -> list[str]:
    """Return ordered Grand Prix keys for the requested season."""
    return [spec.gp_key for spec in get_season_calendar(season)]


def get_available_sessions(season: str, gp: str) -> list[str]:
    """Return available session labels for a season and Grand Prix."""
    return list(SESSIONS_BY_SEASON_GP.get((season, gp), ["Qualifying", "Race"]))


def _get_2024_round_overrides(round_number: int) -> tuple[dict[str, str], dict[str, tuple[str, int]]]:
    """Return (driver_replacements, driver_team_number_overrides) for a 2024 round number."""
    replacements: dict[str, str] = {}
    role_overrides: dict[str, tuple[str, int]] = {}

    # Round 2 (Jeddah): Oliver Bearman subbed for Carlos Sainz at Ferrari (#38)
    if round_number == 2:
        replacements["SAI"] = "BEA"
        role_overrides["BEA"] = ("Ferrari", 38)

    # Rounds 16-24 (Monza -> Abu Dhabi): Franco Colapinto replaced Logan Sargeant at Williams (#43)
    if round_number >= 16:
        replacements["SAR"] = "COL"

    # Rounds 17 (Baku) & 21 (Sao Paulo): Oliver Bearman subbed for Kevin Magnussen at Haas (#50)
    if round_number in (17, 21):
        replacements["MAG"] = "BEA"
        role_overrides["BEA"] = ("Haas", 50)

    # Rounds 19-24 (Austin -> Abu Dhabi): Liam Lawson replaced Daniel Ricciardo at Racing Bulls (#30)
    if round_number >= 19:
        replacements["RIC"] = "LAW"

    # Round 24 (Abu Dhabi): Jack Doohan replaced Esteban Ocon at Alpine (#61)
    if round_number == 24:
        replacements["OCO"] = "DOO"
        role_overrides["DOO"] = ("Alpine", 61)

    return replacements, role_overrides


def get_available_drivers(season: str, gp: str | None = None) -> list[str]:
    """Return the 20 active driver codes for the chosen season and optional Grand Prix round."""
    if "2024" not in season:
        return list(SEASON_2025_DRIVERS)

    grid = list(SEASON_2024_DRIVERS)
    if not gp:
        return grid

    spec = get_round_spec(season, gp)
    if spec is None:
        return grid

    replacements, _ = _get_2024_round_overrides(spec.round_number)
    if not replacements:
        return grid
    return [replacements.get(code, code) for code in grid]


def get_driver_profile(
    driver_code: str,
    season: str = "2025 (Demo)",
    gp: str | None = None,
) -> DriverProfile:
    """Return DriverProfile adjusted for season and optional Grand Prix round overrides."""
    prof = DRIVERS[driver_code]
    if "2024" not in season:
        return prof

    team = _SEASON_2024_TEAM_OVERRIDES.get(driver_code, prof.team)
    number = prof.number

    if gp:
        spec = get_round_spec(season, gp)
        if spec is not None:
            _, role_overrides = _get_2024_round_overrides(spec.round_number)
            if driver_code in role_overrides:
                team, number = role_overrides[driver_code]

    if team != prof.team or number != prof.number:
        dark_c, light_c = TEAM_COLORS.get(team, (prof.team_color_dark, prof.team_color_light))
        return replace(
            prof,
            team=team,
            number=number,
            team_color_dark=dark_c,
            team_color_light=light_c,
        )
    return prof

