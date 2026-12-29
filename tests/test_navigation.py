"""Checks that grouped workspaces stay reachable and correctly selected."""

import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtCore import QTimer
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
                self.assertEqual(self.window.workspace_button.text(), self.main.WORKSPACES[index])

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
                    left = self.window.home_button.geometry().left()
                    right = nav.width() - self.window.workspace_button.geometry().right() - 1
                    self.assertLessEqual(abs(left - right), 2)
                    self.assertGreaterEqual(
                        self.window.workspace_button.width(),
                        self.window.workspace_button.fontMetrics().horizontalAdvance(
                            self.window.workspace_button.text()
                        ) + 48,
                    )
