"""Regression checks for desktop analysis built on deterministic demo data."""
from analysis_model import analyze_session
from calculations import simulate_pit_window_what_if
from charts import build_telemetry_lab_figure, build_track_map_figure
from season_data import get_available_gps


def test_demo_analysis_is_consistent():
    result = analyze_session("2025 (Demo)", "Australian GP", "Qualifying", "VER", "NOR")
    assert len(result["tower"]) == 20
    assert len(result["segments"]) == 90
    assert len(result["corners"]) > 0
    assert len(result["intervals"]) > 100
    assert result["frame"]["Delta_s"].iloc[0] == 0
    assert set(result["exports"]) == {"telemetry_csv", "corners_csv", "comparison_csv"}
    assert all(len(get_available_gps(year)) == 24 for year in ("2024 (Demo)", "2025 (Demo)"))


def test_wet_session_marks_drs_missing():
    result = analyze_session("2025 (Demo)", "Australian GP", "Practice (Wet)", "VER", "NOR")
    assert not result["sync"]["availability"]["DRS"]["available"]
    assert result["frame"]["DRS_A"].isna().all()
    assert result["frame"]["DRS_B"].isna().all()


def test_charts_and_simulation_build_from_demo_data():
    d = analyze_session("2025 (Demo)", "Australian GP", "Qualifying", "VER", "NOR")
    a, b = d["lap_a"], d["lap_b"]
    circuit = a["circuit"]
    figure = build_telemetry_lab_figure(
        d["frame"], d["sync"]["availability"], ["Speed", "Delta", "Brake"],
        "VER", "NOR", a["lap_number"], b["lap_number"],
        circuit.s1_end_m, circuit.s2_end_m, 0, delta_10m_df=d["intervals"],
    )
    assert len(figure.data) > 0
    track = build_track_map_figure(d["segments"], d["track"], circuit.corners, "VER", "NOR")
    assert len(track.data) > 0
    sim = simulate_pit_window_what_if(d["strategy"]["laps_df"], "VER", "NOR", 20, "HARD", 22, 22, "HARD", 22)
    assert len(sim["sim_df"]) == d["strategy"]["total_laps"]
