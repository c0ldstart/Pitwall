"""Checks that grouped workspaces stay reachable and correctly selected."""

import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtWidgets import QApplication, QLabel, QMessageBox
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "PySide6 is not installed")
class NavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import main
        import desktop_views

        class MockWebView(QLabel):
            def setUrl(self, _url):
                pass

            def reload(self):
                pass

            def setHtml(self, _html):
                pass

        cls.main = main
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyleSheet(main.STYLE)
        cls.patches = [
            patch.object(main, "QWebEngineView", MockWebView),
            patch.object(desktop_views, "QWebEngineView", MockWebView),
            patch.object(QMessageBox, "critical", side_effect=AssertionError),
        ]
        for item in cls.patches:
            item.start()
        cls.window = main.Pitwall()
        cls.window.show()
        cls.app.processEvents()

    @classmethod
    def tearDownClass(cls):
        cls.window.close()
        for item in reversed(cls.patches):
            item.stop()

    def setUp(self):
        self.window.open_page(7)
        self.app.processEvents()

    def test_every_grouped_workspace_opens_and_highlights(self):
        self.assertEqual(
            [action.text() for action in self.window.workspace_menu.actions()],
            self.main.WORKSPACES[2:],
        )
        for index in range(2, len(self.main.WORKSPACES)):
            with self.subTest(index=index):
                self.window.workspace_actions[index].trigger()
                self.app.processEvents()
                self.assertEqual(self.window.pages.currentIndex(), index)
                self.assertTrue(self.window.workspace_button.property("workspaceActive"))
                self.assertEqual(self.window.workspace_button.text(), "Workspaces")
                self.assertIn(self.main.WORKSPACES[index], self.window.workspace_button.accessibleName())

    def test_dismissing_menu_does_not_change_active_page(self):
        QTimer.singleShot(100, self.window.workspace_menu.close)
        self.window.workspace_button.click()
        self.app.processEvents()
        self.assertEqual(self.window.pages.currentIndex(), 7)
        self.assertFalse(self.window.workspace_button.property("workspaceActive"))
        self.assertTrue(self.window.home_button.isChecked())

    def test_navigation_stays_centered_for_all_workspaces(self):
        for width in (1000, 1440):
            self.window.resize(width, 800)
            self.app.processEvents()
            for index in (7, *range(len(self.main.WORKSPACES))):
                with self.subTest(width=width, page=index):
                    self.window.open_page(index)
                    self.app.processEvents()
                    nav = self.window.home_button.parentWidget()
                    root = self.window.centralWidget()
                    for button in (self.window.home_button, *self.window.buttons, self.window.workspace_button):
                        self.assertGreaterEqual(button.height(), 42)
                        self.assertGreaterEqual(button.geometry().left(), 0)
                        self.assertLess(button.geometry().right(), nav.width())
                    self.assertLessEqual(abs(nav.geometry().center().x() - root.rect().center().x()), 2)
                    self.assertLessEqual(abs(self.window.header_caption.geometry().center().x() - root.rect().center().x()), 2)
                    self.assertLessEqual(nav.width(), nav.layout().sizeHint().width() + 2)
                    left = self.window.home_button.geometry().left()
                    right = nav.width() - self.window.workspace_button.geometry().right() - 1
                    self.assertLessEqual(abs(left - right), 2)
                    self.assertLessEqual(self.window.workspace_button.width(), self.window.workspace_button.sizeHint().width() + 2)

    def test_session_controls_remain_aligned_and_readable(self):
        window = self.window
        controls = (window.season, window.gp, window.session, window.driver_a, window.driver_b)
        for width in (1000, 1440):
            window.resize(width, 800)
            self.app.processEvents()
            with self.subTest(width=width):
                self.assertTrue(all(control.isVisible() for control in controls))
                self.assertEqual(len({control.height() for control in controls}), 1)
                self.assertEqual(len({control.geometry().top() for control in controls}), 1)
                self.assertGreater(window.gp.width(), window.season.width())
                for left, right in zip(controls, controls[1:]):
                    self.assertLess(left.geometry().right(), right.geometry().left())
                for control in controls:
                    self.assertGreaterEqual(control.width(), control.fontMetrics().horizontalAdvance(control.currentText()) + 28, control.accessibleName())

    def test_car_mouse_controls_are_opt_in(self):
        button = self.window.car_interaction_button
        view = self.window.blueprint_view
        self.assertFalse(button.isChecked())
        self.assertTrue(view.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents))
        self.assertEqual(view.focusPolicy(), Qt.FocusPolicy.NoFocus)
        button.click()
        self.assertFalse(view.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents))
        self.assertEqual(view.focusPolicy(), Qt.FocusPolicy.StrongFocus)
        self.assertEqual(button.text(), "Disable car interaction")
        button.click()
        self.assertTrue(view.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents))
        self.assertEqual(button.text(), "Enable car interaction")

    def test_theme_icon_toggles_without_changing_layout_preferences(self):
        window = self.window
        button = window.theme_button
        initial_density = window.density.currentText()
        initial_mode = window.light_mode
        try:
            self.assertFalse(window.light_mode)
            self.assertEqual(button.text(), "")
            self.assertEqual(button.accessibleName(), "Switch to light mode")
            self.assertFalse(button.icon().isNull())
            sun = button.icon().pixmap(18, 18).toImage()
            button.click()
            self.app.processEvents()
            self.assertTrue(window.light_mode)
            self.assertTrue("#F8FAFC" in self.app.styleSheet())
            self.assertEqual(button.accessibleName(), "Switch to dark mode")
            self.assertEqual(button.toolTip(), button.accessibleName())
            self.assertFalse(button.icon().isNull())
            self.assertNotEqual(sun, button.icon().pixmap(18, 18).toImage())
            self.assertEqual(window.density.currentText(), initial_density)

            for density in ("Compact", "Focused", "Standard"):
                window.density.setCurrentText(density)
                self.app.processEvents()
                self.assertTrue(window.light_mode)
                self.assertEqual(button.width(), button.height())
                self.assertEqual(button.height(), window.density.height())
                self.assertEqual(button.geometry().center().y(), window.density.geometry().center().y())

            button.click()
            self.app.processEvents()
            self.assertFalse(window.light_mode)
            self.assertIn("#090B0E", self.app.styleSheet())
            self.assertEqual(button.icon().pixmap(18, 18).toImage(), sun)
            self.assertEqual(window.pages.currentIndex(), 7)
        finally:
            window.density.setCurrentText(initial_density)
            if window.light_mode != initial_mode:
                button.click()
            self.app.processEvents()
