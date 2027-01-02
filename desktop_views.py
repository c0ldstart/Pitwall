"""Desktop workspaces using Pitwall's offline analysis engine."""
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton,
    QSpinBox, QTableWidget, QVBoxLayout, QWidget,
)
from webengine import create_local_web_view
from csv_export import write_csv_exports

from calculations import build_print_report_html, simulate_pit_window_what_if
from charts import (
    build_pit_what_if_figure, build_stint_pace_figure,
    build_stint_timeline_figure, build_track_map_figure,
)


class DesktopViews:
    def __init__(self, owner):
        self.owner = owner
        self.data = None
        directory = Path(owner.chart_directory.name)
        self.track_view = create_local_web_view(directory / "track.html", webgl=True)
        self.strategy_view = create_local_web_view(directory / "strategy.html")
        self.report_view = create_local_web_view(directory / "report.html", javascript=False)
        self.mode = QComboBox()
        self.mode.addItems(["Time Delta", "Speed Delta", "Brake Heat", "Throttle Heat"])
        self.mode.currentTextChanged.connect(self.draw_track)
        self.dimension = QComboBox()
        self.dimension.addItems(["2D track", "3D elevation"])
        self.dimension.currentTextChanged.connect(self.draw_track)
        self.strategy_mode = QComboBox()
        self.strategy_mode.addItems(["Stint timeline", "Tyre wear and lap pace", "Pit window simulation"])
        self.strategy_mode.currentTextChanged.connect(self.draw_strategy)
        self.pit_a, self.pit_b = QSpinBox(), QSpinBox()
        for spin, value in ((self.pit_a, 20), (self.pit_b, 22)):
            spin.setRange(1, 100)
            spin.setValue(value)
            spin.valueChanged.connect(self.draw_strategy)
        self.compound_a, self.compound_b = QComboBox(), QComboBox()
        for combo in (self.compound_a, self.compound_b):
            combo.addItems(["HARD", "MEDIUM", "SOFT"])
            combo.currentTextChanged.connect(self.draw_strategy)
        self.strategy_info = QLabel()
        self.strategy_info.setWordWrap(True)
        self.degradation = QTableWidget()
        self.degradation.setMaximumHeight(200)
        self.insight_table = QTableWidget()
        self.insight_table.cellDoubleClicked.connect(self.jump_to_insight)

    def frame(self, title):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        label = QLabel(title)
        label.setObjectName("heading")
        layout.addWidget(label)
        return widget, layout

    def pages(self):
        track, layout = self.frame("Track Analysis")
        layout.addWidget(QLabel("Schematic circuit · colour by selected metric"))
        layout.addWidget(self.mode)
        layout.addWidget(self.dimension)
        layout.addWidget(self.track_view, 1)

        strategy, layout = self.frame("Race Strategy")
        controls = QHBoxLayout()
        for label, widget in (("View", self.strategy_mode), ("A pit lap", self.pit_a),
                              ("A tyre", self.compound_a), ("B pit lap", self.pit_b),
                              ("B tyre", self.compound_b)):
            controls.addWidget(QLabel(label))
            controls.addWidget(widget)
        layout.addLayout(controls)
        layout.addWidget(self.strategy_info)
        layout.addWidget(self.strategy_view, 1)
        layout.addWidget(self.degradation)

        insights, layout = self.frame("Performance Insights")
        layout.addWidget(QLabel("Double-click a finding to jump to its location in the telemetry lab."))
        layout.addWidget(self.insight_table)

        reports, layout = self.frame("Reports")
        layout.addWidget(QLabel("Export the current analysis as CSV or a PDF engineering dossier."))
        actions = QHBoxLayout()
        for text, handler in (("Export CSV files", self.export_csv), ("Save report as PDF", self.export_pdf)):
            button = QPushButton(text)
            button.clicked.connect(handler)
            actions.addWidget(button)
        layout.addLayout(actions)
        layout.addWidget(self.report_view, 1)
        return [track, strategy, insights, reports]

    def show_figure(self, view, fig, name):
        path = Path(self.owner.chart_directory.name) / f"{name}.html"
        path.write_text(fig.to_html(
            full_html=True, include_plotlyjs=True,
            config={"modeBarButtonsToRemove": ["toImage"]},
        ), encoding="utf-8")
        view.setUrl(QUrl.fromLocalFile(str(path)))

    def update(self, data):
        self.data = data
        self.owner.populate(self.degradation, data["degradation"])
        import pandas as pd
        rows = [{"Finding": i["title"], "Evidence": i["evidence"], "Location": i["track_position"],
                 "Confidence": i["confidence"]} for i in data["insights"]]
        self.owner.populate(self.insight_table, pd.DataFrame(rows))
        total = int(data["strategy"]["total_laps"])
        for spin in (self.pit_a, self.pit_b):
            spin.blockSignals(True)
            spin.setMaximum(max(1, total - 1))
            spin.blockSignals(False)
        self.draw_track()
        self.draw_strategy()
        a, b = data["lap_a"], data["lap_b"]
        html = build_print_report_html(a["season"], a["circuit"].key, a["session"], a, b,
                                       data["comparison"], data["corners"], data["insights"], "",
                                       show_print_button=False)
        path = Path(self.owner.chart_directory.name) / "report.html"
        path.write_text(html, encoding="utf-8")
        self.report_view.setUrl(QUrl.fromLocalFile(str(path)))

    def draw_track(self, *_):
        if not self.data:
            return
        d = self.data
        a, b = d["lap_a"]["driver"].code, d["lap_b"]["driver"].code
        if self.dimension.currentText() == "3D elevation":
            track = d["track"]
            frame = d["frame"]
            metric = self.mode.currentText()
            values = {"Time Delta": frame["Delta_s"],
                      "Speed Delta": frame["Speed_A_kmh"] - frame["Speed_B_kmh"],
                      "Brake Heat": (frame["Brake_A_pct"] + frame["Brake_B_pct"]) / 2,
                      "Throttle Heat": (frame["Throttle_A_pct"] + frame["Throttle_B_pct"]) / 2}[metric]
            color = np.interp(track["Distance_m"], frame["Distance_m"], values)
            fig = go.Figure(go.Scatter3d(x=track["X"], y=track["Y"], z=track["Elevation_m"],
                                        mode="lines+markers", marker=dict(size=4, color=color, colorscale="RdBu", colorbar=dict(title=metric)),
                                        line=dict(color="#929BA6", width=4), text=track["Distance_m"],
                                        hovertemplate="Distance: %{text:.0f} m<br>Elevation: %{z:.1f} m<extra></extra>"))
            fig.update_layout(paper_bgcolor="#FFFFFF" if self.owner.light_mode else "#101318", font_color="#111827" if self.owner.light_mode else "#F0F2F4", scene=dict(bgcolor="#F8FAFC" if self.owner.light_mode else "#090B0E"),
                              title=f"Schematic elevation · {metric}")
        else:
            fig = build_track_map_figure(d["segments"], d["track"], d["lap_a"]["circuit"].corners,
                                         a, b, heat_mode=self.mode.currentText(), light_mode=self.owner.light_mode)
        self.show_figure(self.track_view, fig, "track")

    def draw_strategy(self, *_):
        if not self.data:
            return
        d = self.data
        a, b = d["lap_a"]["driver"].code, d["lap_b"]["driver"].code
        laps = d["strategy"]["laps_df"]
        mode = self.strategy_mode.currentText()
        self.strategy_info.setText("Synthetic strategy data · tyre wear uses OLS on clean laps.")
        if mode == "Stint timeline":
            fig = build_stint_timeline_figure(laps, a, b, light_mode=self.owner.light_mode)
        elif mode == "Tyre wear and lap pace":
            fig = build_stint_pace_figure(laps, d["degradation"], a, b, light_mode=self.owner.light_mode)
        elif a == b:
            self.strategy_info.setText("Select two different drivers to simulate a pit window.")
            fig = go.Figure()
        else:
            pa, pb = self.pit_a.value(), self.pit_b.value()
            sim = simulate_pit_window_what_if(laps, a, b, pa, self.compound_a.currentText(), 22.0,
                                              pb, self.compound_b.currentText(), 22.0)
            self.strategy_info.setText(f"One-stop simulation · 22 s pit loss · projected B − A: {sim['simulated_gap_s']:+.3f} s · strategy swing: {sim['strategy_swing_s']:+.3f} s")
            fig = build_pit_what_if_figure(sim["sim_df"], a, b, pa, pb, light_mode=self.owner.light_mode)
        self.show_figure(self.strategy_view, fig, "strategy")

    def jump_to_insight(self, row, _column):
        if self.data and row < len(self.data["insights"]):
            self.owner.zoom_window = self.data["insights"][row]["zoom_window_m"]
            self.owner.open_page(1)
            self.owner.draw_lab()

    def export_csv(self):
        if not self.data:
            return
        directory = QFileDialog.getExistingDirectory(self.owner, "Choose export folder")
        if not directory:
            return
        try:
            write_csv_exports(directory, self.data["exports"])
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self.owner, "CSV export not completed", str(exc))
            return
        QMessageBox.information(self.owner, "Export complete", "Telemetry, corners, and comparison CSV files saved.")

    def export_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self.owner, "Save engineering report", "pitwall-report.pdf", "PDF files (*.pdf)")
        if path:
            self.report_view.page().printToPdf(path)
