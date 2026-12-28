"""Pitwall desktop foundation. All telemetry is deterministic demo data."""

import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QByteArray, Qt, QUrl
from PySide6.QtGui import QKeySequence, QPainter, QPixmap, QShortcut
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QSpinBox, QStackedWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from calculations import format_delta, format_lap_time, synchronize_telemetry
from demo_data import generate_lap_telemetry, get_available_laps, get_fastest_lap_number
from analysis_model import analyze_session
from charts import build_telemetry_lab_figure
from desktop_views import DesktopViews
from blueprint import get_f1_blueprint_svg
from season_data import (
    SEASONS, get_available_drivers, get_available_gps, get_available_sessions, get_season_calendar,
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
        self.data = None
        self.zoom_window = None
        self.light_mode = False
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
        self.logo = QLabel()
        self.logo.setObjectName("logo")
        self.logo.setAccessibleName("Pitwall")
        self.update_logo()
        menu.addWidget(self.logo)
        caption = QLabel("RACE ENGINEERING")
        caption.setObjectName("muted")
        menu.addWidget(caption)
        menu.addSpacing(28)
        home_button = QPushButton("HOME   /   WORKSPACES")
        home_button.clicked.connect(lambda: self.open_page(7))
        menu.addWidget(home_button)
        for index, name in enumerate(WORKSPACES):
            button = QPushButton(f"{index + 1:02}   {name}")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.open_page(i))
            menu.addWidget(button)
            self.buttons.append(button)
            shortcut = QShortcut(QKeySequence(f"Ctrl+{index + 1}"), self)
            shortcut.activated.connect(lambda i=index: self.open_page(i))
        menu.addStretch()
        self.theme = QComboBox()
        self.theme.addItems(["Dark", "Light"])
        self.theme.currentTextChanged.connect(self.apply_preferences)
        menu.addWidget(self.theme)
        self.density = QComboBox()
        self.density.addItems(["Standard", "Compact", "Focused"])
        self.density.currentTextChanged.connect(self.apply_preferences)
        menu.addWidget(self.density)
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
        overview = self.table_page("Overview", self.overview_info, self.tower)
        picks = QHBoxLayout()
        for label, combo in (("Set selected driver as A", self.driver_a), ("Set selected driver as B", self.driver_b)):
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, target=combo: self.choose_tower_driver(target))
            picks.addWidget(button)
        calendar_button = QPushButton("Season calendar")
        calendar_button.clicked.connect(self.show_calendar)
        picks.addWidget(calendar_button)
        overview.layout().insertLayout(2, picks)
        self.pages.addWidget(overview)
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
        lab_controls = QHBoxLayout()
        self.lap_a_selector, self.lap_b_selector, self.ghost_selector = QComboBox(), QComboBox(), QComboBox()
        for label, combo in (("LAP A", self.lap_a_selector), ("LAP B", self.lap_b_selector), ("GHOST", self.ghost_selector)):
            lab_controls.addWidget(QLabel(label))
            lab_controls.addWidget(combo)
        self.lap_a_selector.currentIndexChanged.connect(self.refresh)
        self.lap_b_selector.currentIndexChanged.connect(self.refresh)
        self.ghost_selector.currentIndexChanged.connect(self.draw_lab)
        self.turn_selector = QComboBox()
        self.turn_selector.currentIndexChanged.connect(self.jump_to_turn)
        lab_controls.addWidget(QLabel("JUMP TO TURN"))
        lab_controls.addWidget(self.turn_selector)
        self.cursor = QSpinBox()
        self.cursor.setSuffix(" m")
        self.cursor.valueChanged.connect(self.draw_lab)
        lab_controls.addWidget(QLabel("CURSOR"))
        lab_controls.addWidget(self.cursor)
        intervals = QPushButton("10 m breakdown")
        intervals.clicked.connect(self.show_intervals)
        lab_controls.addWidget(intervals)
        lab_layout.addLayout(lab_controls)
        lab_layout.addWidget(self.chart, 1)
        self.pages.addWidget(lab)
        self.comparison = QTableWidget()
        self.compare_info = QLabel("Demo laps · driver metrics and sector comparison")
        comparison_page = self.table_page("Driver Comparison", self.compare_info, self.comparison)
        self.corner_table = QTableWidget()
        comparison_page.layout().addWidget(QLabel("CORNER ENTRY / APEX / EXIT"))
        comparison_page.layout().addWidget(self.corner_table)
        self.pages.addWidget(comparison_page)
        self.extra = DesktopViews(self)
        for page in self.extra.pages():
            self.pages.addWidget(page)
        self.pages.addWidget(self.build_home())

        self.season.addItems(SEASONS)
        self.season.currentTextChanged.connect(self.load_gps)
        self.gp.currentTextChanged.connect(self.load_session_options)
        self.session.currentTextChanged.connect(self.load_laps)
        self.driver_a.currentTextChanged.connect(self.load_laps)
        self.driver_b.currentTextChanged.connect(self.load_laps)
        self.load_gps()
        self.open_page(7)

    def build_home(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        title = QLabel("RACE ENGINEERING / PITWALL")
        title.setObjectName("heading")
        layout.addWidget(title)
        note = QLabel("A desktop workstation for telemetry, strategy and performance analysis.")
        note.setObjectName("muted")
        layout.addWidget(note)
        self.blueprint_view = QWebEngineView()
        self.blueprint_view.setMinimumHeight(240)
        layout.addWidget(self.blueprint_view, 2)
        self.draw_blueprint()
        cards = QGridLayout()
        for index, name in enumerate(WORKSPACES):
            button = QPushButton(f"0{index + 1}  /  {name}  →")
            button.clicked.connect(lambda checked=False, i=index: self.open_page(i))
            cards.addWidget(button, index // 4, index % 4)
        layout.addLayout(cards)
        calendar = QPushButton("VIEW 24-ROUND SEASON CALENDAR  →")
        calendar.clicked.connect(self.show_calendar)
        layout.addWidget(calendar)
        return page

    def draw_blueprint(self):
        svg = get_f1_blueprint_svg(self.light_mode)
        background = "#F8FAFC" if self.light_mode else "#090B0E"
        foreground = "#111827" if self.light_mode else "#F0F2F4"
        html = f"""<!doctype html><html><head><meta charset='utf-8'><style>
        body {{ margin: 0; background: {background}; color: {foreground}; font: 12px monospace; }}
        .pitwall-bp-zone {{ cursor: pointer; }} .pitwall-bp-zone:hover {{ filter: brightness(1.6); }}
        #info {{ padding: 8px 20px; color: #4C9AFF; }} svg {{ width: 100%; height: auto; max-height: 290px; }}
        </style></head><body>{svg}<div id='info'>HOVER OR CLICK A COMPONENT TO INSPECT · SCHEMATIC DEMO</div>
        <script>document.querySelectorAll('[data-bp-zone]').forEach(zone => {{
          const show = () => document.getElementById('info').textContent = zone.dataset.bpTitle + ' — ' + zone.dataset.bpSpec;
          zone.addEventListener('mouseenter', show); zone.addEventListener('click', show);
        }});</script></body></html>"""
        self.blueprint_view.setHtml(html)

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
        self.load_laps()

    def load_laps(self, *_):
        season, gp, session = self.season.currentText(), self.gp.currentText(), self.session.currentText()
        if not all((season, gp, session, self.driver_a.currentText(), self.driver_b.currentText())):
            return
        for combo, driver in ((self.lap_a_selector, self.driver_a.currentText()), (self.lap_b_selector, self.driver_b.currentText())):
            combo.blockSignals(True)
            combo.clear()
            for lap in get_available_laps(season, gp, session, driver):
                combo.addItem(lap['label'], lap['lap_number'])
            combo.blockSignals(False)
        previous = self.ghost_selector.currentText()
        self.ghost_selector.blockSignals(True)
        self.ghost_selector.clear()
        self.ghost_selector.addItem("None")
        self.ghost_selector.addItems(get_available_drivers(season, gp))
        idx = self.ghost_selector.findText(previous)
        if idx >= 0:
            self.ghost_selector.setCurrentIndex(idx)
        self.ghost_selector.blockSignals(False)
        self.refresh()

    def choose_tower_driver(self, target):
        row = self.tower.currentRow()
        if row >= 0 and self.tower.item(row, 1):
            target.setCurrentText(self.tower.item(row, 1).text())

    def update_logo(self):
        """Render the shared wordmark, with a readable light-theme variant."""
        asset_path = Path(__file__).resolve().parent / "assets" / "pitwall.svg"
        try:
            svg = asset_path.read_bytes()
        except OSError:
            self.logo.setText("PITWALL")
            return

        if self.light_mode:
            svg = svg.replace(b"#f6efe6", b"#111827")
        renderer = QSvgRenderer(QByteArray(svg))
        if not renderer.isValid():
            self.logo.setText("PITWALL")
            return

        pixmap = QPixmap(185, 32)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()
        self.logo.setPixmap(pixmap)

    def apply_preferences(self, *_):
        self.light_mode = self.theme.currentText() == "Light"
        stylesheet = STYLE
        if self.light_mode:
            for dark, light in (("#090B0E", "#F8FAFC"), ("#101318", "#FFFFFF"),
                                ("#151A20", "#FFFFFF"), ("#292F38", "#CBD5E1"),
                                ("#3D4654", "#94A3B8"), ("#F0F2F4", "#111827"),
                                ("#929BA6", "#475569"), ("#252116", "#FFF8DE"),
                                ("#E5C453", "#765800")):
                stylesheet = stylesheet.replace(dark, light)
        size = {"Compact": "10px", "Standard": "12px", "Focused": "14px"}[self.density.currentText()]
        QApplication.instance().setStyleSheet(stylesheet.replace("font-size: 12px", f"font-size: {size}"))
        self.update_logo()
        if self.data:
            self.draw_blueprint()
            self.draw_lab()
            self.extra.update(self.data)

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
            self.data = analyze_session(season, gp, session, a, b, self.lap_a_selector.currentData(), self.lap_b_selector.currentData())
            d = self.data
            self.zoom_window = None
            self.populate(self.tower, d["tower"])
            self.populate(self.comparison, d["comparison"])
            self.populate(self.corner_table, d["corners"])
            lap_a, lap_b = d["lap_a"], d["lap_b"]
            delta = lap_b["lap_time_s"] - lap_a["lap_time_s"]
            self.overview_info.setText(f"{gp} · {session} · {len(d['tower'])} demo drivers · {a} vs {b}: {format_delta(delta)}")
            missing = [f"{name}: {status['provenance']}" for name, status in d["sync"]["availability"].items() if not status.get("available", True)]
            self.lab_info.setText(f"{a}: {format_lap_time(lap_a['lap_time_s'])}    {b}: {format_lap_time(lap_b['lap_time_s'])}    Delta = Time B − Time A; positive = A ahead.  " + ("  ".join(missing) if missing else "5 m synchronized grid."))
            self.turn_selector.blockSignals(True)
            self.turn_selector.clear()
            self.turn_selector.addItem("Full lap", None)
            for corner in lap_a["circuit"].corners:
                self.turn_selector.addItem(f"T{corner.number} · {corner.name}", (max(0, corner.start_m - 100), corner.exit_m + 100))
            self.turn_selector.blockSignals(False)
            self.cursor.blockSignals(True)
            self.cursor.setRange(0, int(lap_a['circuit'].length_m))
            self.cursor.setValue(0)
            self.cursor.blockSignals(False)
            self.draw_lab()
            self.extra.update(d)
        except Exception as exc:
            QMessageBox.critical(self, "Could not load demo session", str(exc))

    def draw_lab(self, *_):
        if not self.data:
            return
        d = self.data
        a, b = d["lap_a"], d["lap_b"]
        circuit = a["circuit"]
        ghost_code = self.ghost_selector.currentText()
        ghost_sync = None
        ghost_lap = None
        if ghost_code and ghost_code != "None":
            ghost_lap = get_fastest_lap_number(a["season"], circuit.key, a["session"], ghost_code)
            ghost = generate_lap_telemetry(a["season"], circuit.key, a["session"], ghost_code, ghost_lap)
            ghost_sync = synchronize_telemetry(a, ghost)["synced_df"]
        fig = build_telemetry_lab_figure(
            d["frame"], d["sync"]["availability"],
            ["Speed", "Delta", "Throttle", "Brake", "Gear", "RPM", "DRS"],
            a["driver"].code, b["driver"].code, a["lap_number"], b["lap_number"],
            circuit.s1_end_m, circuit.s2_end_m,
            self.cursor.value(), zoom_range_m=self.zoom_window,
            delta_10m_df=d["intervals"],
            light_mode=self.light_mode,
            ghost_synced_df=ghost_sync, ghost_code=ghost_code if ghost_sync is not None else None,
            ghost_lap_num=ghost_lap,
        )
        self.chart_path.write_text(fig.to_html(full_html=True, include_plotlyjs=True), encoding="utf-8")
        self.chart.setUrl(QUrl.fromLocalFile(str(self.chart_path)))
        self.chart.reload()

    def jump_to_turn(self, *_):
        self.zoom_window = self.turn_selector.currentData()
        self.draw_lab()

    def show_intervals(self):
        if not self.data:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("10 m delta breakdown")
        dialog.resize(900, 650)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Demo data · Delta = Time B − Time A; positive means Driver A is ahead."))
        table = QTableWidget()
        self.populate(table, self.data["intervals"])
        layout.addWidget(table)
        dialog.exec()

    def show_calendar(self):
        import pandas as pd
        dialog = QDialog(self)
        dialog.setWindowTitle(f"{self.season.currentText()} season calendar")
        dialog.resize(850, 650)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("24 rounds · demo season"))
        table = QTableWidget()
        rows = [{"Round": item.round_number, "Grand Prix": item.gp_key,
                 "Circuit": item.circuit_name, "Date": item.race_date,
                 "Sprint": "Yes" if item.sprint_weekend else "No"}
                for item in get_season_calendar(self.season.currentText())]
        self.populate(table, pd.DataFrame(rows))
        layout.addWidget(table)
        dialog.exec()


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = Pitwall()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
