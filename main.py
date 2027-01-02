"""Pitwall desktop foundation. All telemetry is deterministic demo data."""

import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QByteArray, QSize, Qt, QUrl
from PySide6.QtGui import QIcon, QKeySequence, QPainter, QPixmap, QShortcut
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QMainWindow,
    QMenu, QMessageBox, QPushButton, QScrollArea, QSizePolicy, QSpinBox, QStackedWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)
from webengine import create_local_web_view

from calculations import format_delta, format_lap_time, synchronize_telemetry
from demo_data import generate_lap_telemetry, get_available_laps, get_fastest_lap_number
from analysis_model import analyze_session
from charts import build_telemetry_lab_figure
from desktop_views import DesktopViews
from blueprint import get_f1_blueprint_svg
from car_showcase import build_f1_car_3d_html
from season_data import (
    SEASONS, get_available_drivers, get_available_gps, get_available_sessions, get_season_calendar,
)


STYLE = """
QMainWindow, QWidget#appRoot { background: #090B0E; }
QWidget { color: #F0F2F4; font-family: 'Segoe UI'; font-size: 14px; }
QLabel { background: transparent; }
QFrame#navBar, QFrame#sessionBar, QFrame#workspaceCard, QFrame#launchDock { background: #101318; border: 1px solid #292F38; border-radius: 8px; }
QFrame#navBar { border: 0; }
QFrame#workspaceCard QLabel, QFrame#launchDock QLabel, QFrame#sessionBar QLabel { background: transparent; border: 0; }
QLabel#logo { font-size: 24px; font-weight: 800; color: #F0F2F4; }
QLabel#muted { color: #929BA6; }
QLabel#heading { font-size: 26px; font-weight: 600; }
QLabel#heroKicker, QLabel#eyebrow { color: #929BA6; font-family: 'Consolas'; font-size: 13px; }
QLabel#heroTitle { font-size: 36px; font-weight: 600; }
QLabel#cardTitle { font-size: 16px; font-weight: 600; }
QPushButton { text-align: center; border: 0; border-radius: 6px; padding: 10px 20px; min-height: 22px; font-size: 15px; font-weight: 600; color: #929BA6; background: transparent; }
QPushButton:hover { color: #F0F2F4; background: #151A20; }
QPushButton:pressed { background: #292F38; }
QPushButton:focus { color: #F0F2F4; background: #3D4654; }
QPushButton#themeButton { text-align: center; padding: 0; min-height: 0; }
QPushButton#navButton { text-align: center; border: 0; padding: 10px 20px; min-height: 22px; font-size: 15px; font-weight: 600; color: #929BA6; background: transparent; }
QPushButton#navButton:hover { color: #F0F2F4; background: #151A20; }
QPushButton#navButton:checked, QPushButton#navButton[workspaceActive="true"] { color: #F0F2F4; background: #20262D; }
QPushButton#navButton:focus { color: #F0F2F4; background: #3D4654; }
QMenu { background: #151A20; color: #F0F2F4; border: 1px solid #3D4654; padding: 4px; }
QMenu::item { padding: 8px 20px; }
QMenu::item:selected { background: #292F38; }
QComboBox, QSpinBox { background: #151A20; border: 1px solid #3D4654; border-radius: 4px; padding: 6px; min-width: 80px; min-height: 20px; }
QFrame#sessionBar QComboBox { padding: 3px 6px; min-height: 20px; }
QFrame#sessionBar QComboBox#seasonSelector { min-width: 190px; }
QFrame#sessionBar QComboBox#sessionSelector { min-width: 160px; }
QScrollArea { border: 0; background: transparent; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 0; }
QScrollBar::handle:vertical { background: #3D4654; min-height: 28px; border-radius: 4px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QScrollBar:horizontal { background: transparent; height: 8px; margin: 0; }
QScrollBar::handle:horizontal { background: #3D4654; min-width: 28px; border-radius: 4px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
QTableWidget { background: #101318; alternate-background-color: #151A20; border: 1px solid #292F38; gridline-color: #292F38; }
QHeaderView::section { background: #151A20; color: #929BA6; padding: 8px; border: 0; }
QTableCornerButton::section { background: #151A20; border: 0; }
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
        self.car_path = Path(self.chart_directory.name) / "car.html"
        self.pages = QStackedWidget()
        root = QWidget()
        self.setCentralWidget(root)
        root.setObjectName("appRoot")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(28, 20, 28, 20)
        outer.setSpacing(12)

        brand = QGridLayout()
        brand.setContentsMargins(0, 0, 0, 0)
        brand.setColumnStretch(0, 1)
        brand.setColumnStretch(2, 1)
        self.logo = QLabel()
        self.logo.setObjectName("logo")
        self.logo.setAccessibleName("Pitwall")
        self.update_logo()
        brand.addWidget(self.logo, 0, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        caption = QLabel("F1 Analysis Workstation")
        caption.setObjectName("eyebrow")
        caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_caption = caption
        brand.addWidget(caption, 0, 1, Qt.AlignmentFlag.AlignCenter)
        brand_controls = QHBoxLayout()
        brand_controls.addStretch()
        self.theme_button = QPushButton()
        self.theme_button.setObjectName("themeButton")
        self.theme_button.setIconSize(QSize(18, 18))
        self.theme_button.clicked.connect(self.toggle_theme)
        brand_controls.addWidget(self.theme_button)
        self.density = QComboBox()
        self.density.setAccessibleName("Layout density")
        self.density.addItems(["Standard", "Compact", "Focused"])
        self.density.currentTextChanged.connect(self.apply_preferences)
        brand_controls.addWidget(self.density)
        brand.addLayout(brand_controls, 0, 2)
        self.update_theme_button()
        outer.addLayout(brand)

        nav = QFrame()
        nav.setObjectName("navBar")
        nav.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(8, 4, 8, 4)
        nav_layout.setSpacing(4)
        self.home_button = QPushButton("Home")
        self.home_button.setObjectName("navButton")
        self.home_button.setCheckable(True)
        self.home_button.clicked.connect(lambda: self.open_page(7))
        nav_layout.addWidget(self.home_button)
        for index, short_name in enumerate(("Overview", "Telemetry")):
            name = WORKSPACES[index]
            button = QPushButton(short_name)
            button.setObjectName("navButton")
            button.setAccessibleName(name)
            button.setToolTip(f"{name} (Ctrl+{index + 1})")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.open_page(i))
            nav_layout.addWidget(button)
            self.buttons.append(button)
        self.workspace_button = QPushButton("Workspaces")
        self.workspace_button.setObjectName("navButton")
        self.workspace_button.setAccessibleName("More workspaces")
        self.workspace_button.setProperty("workspaceActive", False)
        self.workspace_menu = QMenu(self.workspace_button)
        self.workspace_actions = {}
        for index in range(2, len(WORKSPACES)):
            action = self.workspace_menu.addAction(WORKSPACES[index])
            action.triggered.connect(lambda checked=False, i=index: self.open_page(i))
            self.workspace_actions[index] = action
        self.workspace_button.setMenu(self.workspace_menu)
        nav_layout.addWidget(self.workspace_button)
        for index in range(len(WORKSPACES)):
            shortcut = QShortcut(QKeySequence(f"Ctrl+{index + 1}"), self)
            shortcut.activated.connect(lambda i=index: self.open_page(i))
        outer.addWidget(nav, 0, Qt.AlignmentFlag.AlignHCenter)

        session_bar = QFrame()
        session_bar.setObjectName("sessionBar")
        controls = QHBoxLayout(session_bar)
        controls.setContentsMargins(12, 4, 12, 4)
        controls.setSpacing(8)
        self.season, self.gp, self.session = QComboBox(), QComboBox(), QComboBox()
        self.season.setObjectName("seasonSelector")
        self.session.setObjectName("sessionSelector")
        self.driver_a, self.driver_b = QComboBox(), QComboBox()
        for label, combo in [("Season", self.season), ("Grand Prix", self.gp),
                             ("Session", self.session), ("Driver A", self.driver_a),
                             ("Driver B", self.driver_b)]:
            col = QVBoxLayout()
            col.setSpacing(2)
            text = QLabel(label)
            text.setObjectName("eyebrow")
            combo.setAccessibleName(label)
            col.addWidget(text)
            col.addWidget(combo)
            controls.addLayout(col, 2 if label == "Grand Prix" else 1)
        outer.addWidget(session_bar)
        outer.addWidget(self.pages, 1)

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
        self.chart = create_local_web_view(self.chart_path)
        lab_layout.addWidget(heading)
        lab_layout.addWidget(self.lab_info)
        lab_controls = QGridLayout()
        lab_controls.setHorizontalSpacing(8)
        lab_controls.setVerticalSpacing(8)
        self.lap_a_selector, self.lap_b_selector, self.ghost_selector = QComboBox(), QComboBox(), QComboBox()
        for index, (label, combo) in enumerate((("Lap A", self.lap_a_selector), ("Lap B", self.lap_b_selector), ("Ghost", self.ghost_selector))):
            combo.setAccessibleName(label)
            lab_controls.addWidget(QLabel(label), 0, index * 2)
            lab_controls.addWidget(combo, 0, index * 2 + 1)
            lab_controls.setColumnStretch(index * 2 + 1, 1)
        self.lap_a_selector.currentIndexChanged.connect(self.refresh)
        self.lap_b_selector.currentIndexChanged.connect(self.refresh)
        self.ghost_selector.currentIndexChanged.connect(self.draw_lab)
        self.turn_selector = QComboBox()
        self.turn_selector.setAccessibleName("Jump to turn")
        self.turn_selector.currentIndexChanged.connect(self.jump_to_turn)
        lab_controls.addWidget(QLabel("Turn"), 1, 0)
        lab_controls.addWidget(self.turn_selector, 1, 1)
        self.cursor = QSpinBox()
        self.cursor.setAccessibleName("Distance cursor")
        self.cursor.setSuffix(" m")
        self.cursor.valueChanged.connect(self.draw_lab)
        lab_controls.addWidget(QLabel("Cursor"), 1, 2)
        lab_controls.addWidget(self.cursor, 1, 3)
        intervals = QPushButton("10 m breakdown")
        intervals.clicked.connect(self.show_intervals)
        lab_controls.addWidget(intervals, 1, 5)
        lab_layout.addLayout(lab_controls)
        lab_layout.addWidget(self.chart, 1)
        self.pages.addWidget(lab)
        self.comparison = QTableWidget()
        self.compare_info = QLabel("Driver metrics and sector comparison")
        comparison_page = self.table_page("Driver Comparison", self.compare_info, self.comparison)
        self.corner_table = QTableWidget()
        comparison_page.layout().addWidget(QLabel("Corner entry / apex / exit"))
        comparison_page.layout().addWidget(self.corner_table)
        self.pages.addWidget(comparison_page)
        self.extra = DesktopViews(self)
        for page in self.extra.pages():
            self.pages.addWidget(page)
        self.pages.addWidget(self.build_home())
        for button in self.findChildren(QPushButton):
            button.setFocusPolicy(Qt.FocusPolicy.TabFocus)

        self.season.addItems(SEASONS)
        self.season.currentTextChanged.connect(self.load_gps)
        self.gp.currentTextChanged.connect(self.load_session_options)
        self.session.currentTextChanged.connect(self.load_laps)
        self.driver_a.currentTextChanged.connect(self.load_laps)
        self.driver_b.currentTextChanged.connect(self.load_laps)
        self.load_gps()
        self.open_page(7)

    def build_home(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        page = QWidget()
        page.setObjectName("appRoot")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 8, 0, 24)
        layout.setSpacing(16)

        kicker = QLabel("Formula 1 / Telemetry & engineering")
        kicker.setObjectName("heroKicker")
        kicker.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(kicker)
        title = QLabel("Racing, decoded")
        title.setObjectName("heroTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.car_interaction_button = QPushButton("Enable car interaction")
        self.car_interaction_button.setCheckable(True)
        self.car_interaction_button.setToolTip("Enable mouse controls for the 3D car")
        self.car_interaction_button.toggled.connect(self.set_car_interaction)
        layout.addWidget(self.car_interaction_button, 0, Qt.AlignmentFlag.AlignHCenter)
        self.blueprint_view = create_local_web_view(self.car_path, webgl=True)
        self.blueprint_view.setAccessibleName("Interactive Formula 1 car showcase")
        self.blueprint_view.setMinimumHeight(480)
        self.blueprint_view.setMaximumHeight(480)
        self.set_car_interaction(False)
        layout.addWidget(self.blueprint_view)
        self.draw_blueprint()

        dock = QFrame()
        dock.setObjectName("launchDock")
        dock_layout = QHBoxLayout(dock)
        dock_layout.setContentsMargins(16, 12, 16, 12)
        dock_layout.setSpacing(12)
        dock_label = QVBoxLayout()
        dock_kicker = QLabel("Quick launch")
        dock_kicker.setObjectName("eyebrow")
        dock_title = QLabel("Choose a workspace")
        dock_title.setObjectName("cardTitle")
        dock_label.addWidget(dock_kicker)
        dock_label.addWidget(dock_title)
        dock_layout.addLayout(dock_label, 1)
        self.launch_selector = QComboBox()
        self.launch_selector.setAccessibleName("Workspace to launch")
        self.launch_selector.addItems(WORKSPACES)
        dock_layout.addWidget(self.launch_selector)
        launch = QPushButton("Enter cockpit")
        launch.setObjectName("primaryAction")
        launch.clicked.connect(lambda: self.open_page(self.launch_selector.currentIndex()))
        dock_layout.addWidget(launch)
        layout.addWidget(dock)

        section = QLabel("Workspaces")
        section.setObjectName("eyebrow")
        layout.addWidget(section)
        descriptions = [
            "Session timing and the full driver grid",
            "Trace speed, braking and throttle through the lap",
            "Compare sectors and corner performance",
            "Explore the circuit through telemetry and elevation",
            "Examine tyre wear, stints and pit windows",
            "Find the moments behind the lap-time delta",
            "Export the session data and engineering report",
        ]
        cards = QGridLayout()
        cards.setSpacing(12)
        cards.setColumnStretch(0, 1)
        cards.setColumnStretch(1, 1)
        self.home_card_layout = cards
        self.home_cards = []
        self.home_card_columns = 2
        for index, (name, description) in enumerate(zip(WORKSPACES, descriptions)):
            card = QFrame()
            card.setObjectName("workspaceCard")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(16, 16, 16, 16)
            card_layout.setSpacing(8)
            card_title = QLabel(name)
            card_title.setObjectName("cardTitle")
            card_layout.addWidget(card_title)
            detail = QLabel(description)
            detail.setObjectName("muted")
            detail.setWordWrap(True)
            card_layout.addWidget(detail, 1)
            button = QPushButton(f"Open {name}  →")
            button.clicked.connect(lambda checked=False, i=index: self.open_page(i))
            card_layout.addWidget(button)
            self.home_cards.append(card)
            cards.addWidget(card, index // 2, index % 2)
        layout.addLayout(cards)
        calendar = QPushButton("View the 24-round season calendar  →")
        calendar.clicked.connect(self.show_calendar)
        layout.addWidget(calendar)
        scroll.setWidget(page)
        return scroll

    def set_car_interaction(self, enabled):
        self.blueprint_view.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, not enabled)
        self.blueprint_view.setFocusPolicy(Qt.FocusPolicy.StrongFocus if enabled else Qt.FocusPolicy.NoFocus)
        if not enabled:
            self.blueprint_view.clearFocus()
        label = "Disable car interaction" if enabled else "Enable car interaction"
        self.car_interaction_button.setText(label)
        self.car_interaction_button.setAccessibleName(label)
        self.car_interaction_button.setToolTip("Return to page scrolling" if enabled else "Enable mouse controls for the 3D car")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not hasattr(self, "home_card_layout"):
            return
        columns = 3 if self.width() >= 1200 else 2
        if columns != self.home_card_columns:
            for index, card in enumerate(self.home_cards):
                self.home_card_layout.addWidget(card, index // columns, index % columns)
            for column in range(3):
                self.home_card_layout.setColumnStretch(column, 1 if column < columns else 0)
            self.home_card_columns = columns

    def draw_blueprint(self):
        asset = Path(__file__).resolve().parent / "assets" / "vendor" / "three_pitwall.js"
        if not asset.is_file():
            svg = get_f1_blueprint_svg(self.light_mode)
            self.car_path.write_text(f"<html><body>{svg}<p>3D car assets are unavailable.</p></body></html>", encoding="utf-8")
            self.blueprint_view.setUrl(QUrl.fromLocalFile(str(self.car_path)))
            return
        if self.data:
            a = self.data["lap_a"]["driver"]
            b = self.data["lap_b"]["driver"]
            primary = a.team_color_light if self.light_mode else a.team_color_dark
            accent = b.team_color_light if self.light_mode else b.team_color_dark
            label_a = f"{a.code} #{a.number} · {a.team}"
            label_b = f"{b.code} #{b.number} · {b.team}"
            gp = self.data["lap_a"]["circuit"].key
        else:
            primary, accent = "#4C9AFF", "#E10600"
            label_a, label_b, gp = "DRIVER A", "DRIVER B", "SELECT A SESSION"
        html = build_f1_car_3d_html(primary, accent, label_a, label_b, gp,
                                     light_mode=self.light_mode, height_px=480,
                                     three_script=asset.read_text(encoding="utf-8"))
        self.car_path.write_text(html, encoding="utf-8")
        self.blueprint_view.setUrl(QUrl.fromLocalFile(str(self.car_path)))

    @staticmethod
    def table_page(title, info, table):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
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
        self.home_button.setChecked(index == 7)
        for i, button in enumerate(self.buttons):
            button.setChecked(i == index)
        in_menu = 2 <= index < len(WORKSPACES)
        self.workspace_button.setAccessibleName(f"{WORKSPACES[index]}, more workspaces" if in_menu else "More workspaces")
        self.workspace_button.setProperty("workspaceActive", in_menu)
        self.workspace_button.style().unpolish(self.workspace_button)
        self.workspace_button.style().polish(self.workspace_button)
        self.workspace_button.update()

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

    def toggle_theme(self):
        self.light_mode = not self.light_mode
        self.apply_preferences()

    def update_theme_button(self):
        """Show the icon and accessible label for the next theme."""
        if self.light_mode:
            label, color = "Switch to dark mode", "#111827"
            shape = '<path d="M20.9 13.35A9 9 0 0 1 10.65 3.1 9 9 0 1 0 20.9 13.35Z"/>'
        else:
            label, color = "Switch to light mode", "#F0F2F4"
            shape = ('<circle cx="12" cy="12" r="4"/>'
                     '<path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
               f'fill="none" stroke="{color}" stroke-width="1.8" '
               f'stroke-linecap="round" stroke-linejoin="round">{shape}</svg>')
        renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
        pixmap = QPixmap(36, 36)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()
        pixmap.setDevicePixelRatio(2)
        self.theme_button.setIcon(QIcon(pixmap))
        self.theme_button.setAccessibleName(label)
        self.theme_button.setToolTip(label)
        height = self.density.sizeHint().height()
        self.theme_button.setFixedSize(height, height)

    def apply_preferences(self, *_):
        stylesheet = STYLE
        if self.light_mode:
            for dark, light in (("#090B0E", "#F8FAFC"), ("#101318", "#FFFFFF"),
                                ("#151A20", "#FFFFFF"), ("#292F38", "#CBD5E1"),
                                ("#3D4654", "#94A3B8"), ("#20262D", "#E2E8F0"), ("#F0F2F4", "#111827"),
                                ("#929BA6", "#475569"), ("#252116", "#FFF8DE"),
                                ("#E5C453", "#765800")):
                stylesheet = stylesheet.replace(dark, light)
            stylesheet += """
QPushButton { background: transparent; }
QPushButton:hover { background: #E2E8F0; }
QPushButton:pressed { background: #94A3B8; }
QPushButton#navButton { background: transparent; }
QPushButton#navButton:hover, QPushButton#navButton:checked,
QPushButton#navButton[workspaceActive="true"] { background: #E2E8F0; }
QPushButton:focus, QPushButton#navButton:focus { color: #111827; background: #CBD5E1; }
"""
        size = {"Compact": "13px", "Standard": "14px", "Focused": "15px"}[self.density.currentText()]
        base_font = "font-family: 'Segoe UI'; font-size: 14px"
        QApplication.instance().setStyleSheet(stylesheet.replace(base_font, f"font-family: 'Segoe UI'; font-size: {size}"))
        self.update_logo()
        self.update_theme_button()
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
            self.overview_info.setText(f"{gp} · {session} · {len(d['tower'])} drivers · {a} vs {b}: {format_delta(delta)}")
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
            self.draw_blueprint()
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
        self.chart_path.write_text(fig.to_html(
            full_html=True, include_plotlyjs=True,
            config={"modeBarButtonsToRemove": ["toImage"]},
        ), encoding="utf-8")
        self.chart.setUrl(QUrl.fromLocalFile(str(self.chart_path)))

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
        layout.addWidget(QLabel("Delta = Time B − Time A; positive means Driver A is ahead."))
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
        layout.addWidget(QLabel("24 rounds"))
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
