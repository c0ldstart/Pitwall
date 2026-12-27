"""Pitwall desktop foundation. All telemetry is deterministic demo data."""

import sys
import tempfile
from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QStackedWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from calculations import (
    build_timing_tower_from_laps, compute_corner_metrics,
    compute_driver_comparison_metrics, format_delta, format_lap_time,
    synchronize_telemetry,
)
from demo_data import (
    generate_lap_telemetry, generate_session_grid_laps, get_fastest_lap_number,
)
from season_data import (
    SEASONS, get_available_drivers, get_available_gps, get_available_sessions,
)


STYLE = """
QMainWindow, QWidget { background: #090B0E; color: #F0F2F4; font-family: 'Segoe UI'; font-size: 12px; }
QFrame#sidebar { background: #101318; border-right: 1px solid #292F38; }
QLabel#logo { font-size: 24px; font-weight: 800; color: #F0F2F4; }
QLabel#muted { color: #929BA6; }
QLabel#heading { font-size: 25px; font-weight: 700; }
QLabel#notice { color: #E5C453; background: #252116; padding: 8px; }
QPushButton { text-align: left; border: 0; padding: 11px; color: #929BA6; background: transparent; }
QPushButton:hover { background: #151A20; color: #F0F2F4; }
QPushButton:checked { background: #151A20; color: #F0F2F4; border-left: 3px solid #E10600; }
QComboBox { background: #151A20; border: 1px solid #3D4654; padding: 7px; min-width: 90px; }
QTableWidget { background: #101318; border: 1px solid #292F38; gridline-color: #292F38; }
QHeaderView::section { background: #151A20; color: #929BA6; padding: 8px; border: 0; }
"""

WORKSPACES = ["Overview", "Telemetry Lab", "Driver Comparison", "Track Analysis",
              "Race Strategy", "Performance Insights", "Reports"]


class Pitwall(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pitwall — Race Engineering Workstation")
        self.resize(1440, 900)
        self.setMinimumSize(1000, 650)
        self.buttons = []
        self.chart_directory = tempfile.TemporaryDirectory(prefix="pitwall-")
        self.chart_path = Path(self.chart_directory.name) / "telemetry.html"
        self.pages = QStackedWidget()
        root = QWidget()
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        menu = QVBoxLayout(sidebar)
        menu.setContentsMargins(18, 25, 12, 20)
        logo = QLabel("PITWALL  / /")
        logo.setObjectName("logo")
        menu.addWidget(logo)
        caption = QLabel("RACE ENGINEERING")
        caption.setObjectName("muted")
        menu.addWidget(caption)
        menu.addSpacing(28)
        for index, name in enumerate(WORKSPACES):
            button = QPushButton(f"{index + 1:02}   {name}")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.open_page(i))
            menu.addWidget(button)
            self.buttons.append(button)
        menu.addStretch()
        demo = QLabel("●  OFFLINE DEMO MODE")
        demo.setObjectName("muted")
        menu.addWidget(demo)
        outer.addWidget(sidebar)

        body = QVBoxLayout()
        body.setContentsMargins(28, 25, 28, 20)
        body.setSpacing(14)
        outer.addLayout(body, 1)
        controls = QHBoxLayout()
        self.season, self.gp, self.session = QComboBox(), QComboBox(), QComboBox()
        self.driver_a, self.driver_b = QComboBox(), QComboBox()
        for label, combo in [("SEASON", self.season), ("GRAND PRIX", self.gp),
                             ("SESSION", self.session), ("DRIVER A", self.driver_a),
                             ("DRIVER B", self.driver_b)]:
            col = QVBoxLayout()
            text = QLabel(label)
            text.setObjectName("muted")
            col.addWidget(text)
            col.addWidget(combo)
            controls.addLayout(col, 1)
        body.addLayout(controls)
        notice = QLabel("DEMO DATA  ·  Synthetic telemetry and schematic circuits. Not official F1 data.")
        notice.setObjectName("notice")
        body.addWidget(notice)
        body.addWidget(self.pages, 1)

        self.tower = QTableWidget()
        self.overview_info = QLabel()
        self.pages.addWidget(self.table_page("Overview", self.overview_info, self.tower))
        lab = QWidget()
        lab_layout = QVBoxLayout(lab)
        lab_layout.setContentsMargins(0, 0, 0, 0)
        heading = QLabel("Telemetry Lab")
        heading.setObjectName("heading")
        self.lab_info = QLabel()
        self.lab_info.setWordWrap(True)
        self.lab_info.setObjectName("muted")
        self.chart = QWebEngineView()
        lab_layout.addWidget(heading)
        lab_layout.addWidget(self.lab_info)
        lab_layout.addWidget(self.chart, 1)
        self.pages.addWidget(lab)
        self.comparison = QTableWidget()
        self.compare_info = QLabel("Demo laps · driver metrics and sector comparison")
        self.pages.addWidget(self.table_page("Driver Comparison", self.compare_info, self.comparison))
        for name in WORKSPACES[3:]:
            placeholder = QWidget()
            layout = QVBoxLayout(placeholder)
            title = QLabel(name)
            title.setObjectName("heading")
            explanation = QLabel("Desktop port in progress. This workspace is not available yet.")
            explanation.setObjectName("muted")
            layout.addWidget(title)
            layout.addWidget(explanation)
            layout.addStretch()
            self.pages.addWidget(placeholder)

        self.season.addItems(SEASONS)
        self.season.currentTextChanged.connect(self.load_gps)
        self.gp.currentTextChanged.connect(self.load_session_options)
        self.session.currentTextChanged.connect(self.refresh)
        self.driver_a.currentTextChanged.connect(self.refresh)
        self.driver_b.currentTextChanged.connect(self.refresh)
        self.load_gps()
        self.open_page(0)

    @staticmethod
    def table_page(title, info, table):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        header = QLabel(title)
        header.setObjectName("heading")
        info.setObjectName("muted")
        info.setWordWrap(True)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(False)
        layout.addWidget(header)
        layout.addWidget(info)
        layout.addWidget(table, 1)
        return page

    def open_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.buttons):
            button.setChecked(i == index)

    def load_gps(self, *_):
        self.gp.blockSignals(True)
        self.gp.clear()
        self.gp.addItems(get_available_gps(self.season.currentText()))
        self.gp.blockSignals(False)
        self.load_session_options()

    def load_session_options(self, *_):
        season, gp = self.season.currentText(), self.gp.currentText()
        if not season or not gp:
            return
        for combo in (self.session, self.driver_a, self.driver_b):
            combo.blockSignals(True)
            combo.clear()
        self.session.addItems(get_available_sessions(season, gp))
        drivers = get_available_drivers(season, gp)
        self.driver_a.addItems(drivers)
        self.driver_b.addItems(drivers)
        if len(drivers) > 1:
            self.driver_b.setCurrentIndex(1)
        for combo in (self.session, self.driver_a, self.driver_b):
            combo.blockSignals(False)
        self.refresh()

    @staticmethod
    def populate(table, frame):
        table.clear()
        table.setRowCount(len(frame))
        table.setColumnCount(len(frame.columns))
        table.setHorizontalHeaderLabels([str(c) for c in frame.columns])
        for row, values in enumerate(frame.itertuples(index=False, name=None)):
            for col, value in enumerate(values):
                text = f"{value:.3f}" if isinstance(value, float) else str(value)
                table.setItem(row, col, QTableWidgetItem(text))
        table.resizeColumnsToContents()

    def refresh(self, *_):
        season, gp, session = self.season.currentText(), self.gp.currentText(), self.session.currentText()
        a, b = self.driver_a.currentText(), self.driver_b.currentText()
        if not all((season, gp, session, a, b)):
            return
        try:
            lap_a = generate_lap_telemetry(season, gp, session, a, get_fastest_lap_number(season, gp, session, a))
            lap_b = generate_lap_telemetry(season, gp, session, b, get_fastest_lap_number(season, gp, session, b))
            result = synchronize_telemetry(lap_a, lap_b)
            frame = result["synced_df"]
            corners = compute_corner_metrics(frame, lap_a["circuit"].corners)
            comparison = compute_driver_comparison_metrics(frame, lap_a, lap_b, corners)
            tower = build_timing_tower_from_laps(generate_session_grid_laps(season, gp, session))
            self.populate(self.tower, tower)
            self.populate(self.comparison, comparison)
            delta = lap_b["lap_time_s"] - lap_a["lap_time_s"]
            self.overview_info.setText(f"{gp}  ·  {session}  ·  {len(tower)} demo drivers  ·  {a} vs {b}: {format_delta(delta)}")
            missing = [f"{name}: {status['provenance']}" for name, status in result["availability"].items() if not status.get("available", True)]
            self.lab_info.setText(f"{a}: {format_lap_time(lap_a['lap_time_s'])}    {b}: {format_lap_time(lap_b['lap_time_s'])}    Delta = Time B − Time A; positive = A ahead.  " + ("  ".join(missing) if missing else "5 m synchronized grid."))
            fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.035,
                                subplot_titles=("Speed · km/h", "Cumulative delta · s", "Throttle · %", "Brake · %"))
            for row, channel in [(1, "Speed"), (3, "Throttle"), (4, "Brake")]:
                unit = "kmh" if channel == "Speed" else "pct"
                for key, code, color in [("A", a, "#E10600"), ("B", b, "#4C9AFF")]:
                    col = f"{channel}_{key}_{unit}"
                    if col in frame:
                        fig.add_trace(go.Scatter(x=frame["Distance_m"], y=frame[col], name=code,
                                                 legendgroup=key, showlegend=row == 1,
                                                 line=dict(color=color, width=1.6)), row=row, col=1)
            fig.add_trace(go.Scatter(x=frame["Distance_m"], y=frame["Delta_s"], name="Delta",
                                     line=dict(color="#E5C453"), showlegend=False), row=2, col=1)
            fig.update_layout(height=800, paper_bgcolor="#101318", plot_bgcolor="#090B0E",
                              font=dict(color="#F0F2F4", family="monospace"), hovermode="x unified",
                              margin=dict(l=60, r=25, t=45, b=45), legend=dict(orientation="h"))
            fig.update_xaxes(gridcolor="#292F38")
            fig.update_yaxes(gridcolor="#292F38")
            fig.update_xaxes(title_text="Distance (m)", row=4, col=1)
            self.chart_path.write_text(fig.to_html(full_html=True, include_plotlyjs=True), encoding="utf-8")
            self.chart.setUrl(QUrl.fromLocalFile(str(self.chart_path)))
            self.chart.reload()
        except Exception as exc:
            QMessageBox.critical(self, "Could not load demo session", str(exc))


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = Pitwall()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
