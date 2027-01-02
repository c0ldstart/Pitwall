"""Regression checks for the restricted embedded browser."""
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6.QtWebEngineCore")

from PySide6.QtCore import QCoreApplication, QEvent, QEventLoop, QTimer, QUrl
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings, QWebEngineUrlRequestInfo
from PySide6.QtWidgets import QApplication
from shiboken6 import delete

from webengine import LocalDocumentRequests, create_local_web_view


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_request_allowlist(app, tmp_path):
    page_url = QUrl.fromLocalFile(str(tmp_path / "chart.html"))
    interceptor = LocalDocumentRequests(page_url)
    kind = QWebEngineUrlRequestInfo.ResourceType

    class Request:
        def __init__(self, url, resource_type):
            self.url = url
            self.kind = resource_type
            self.blocked = False

        def requestUrl(self):
            return self.url

        def resourceType(self):
            return self.kind

        def block(self, blocked):
            self.blocked = blocked

    cases = [
        (page_url, kind.ResourceTypeMainFrame, False),
        (QUrl(page_url.toString() + "#chart"), kind.ResourceTypeMainFrame, False),
        (page_url, kind.ResourceTypeSubFrame, True),
        (page_url, kind.ResourceTypeScript, True),
        (QUrl.fromLocalFile(str(tmp_path / "other.html")), kind.ResourceTypeMainFrame, True),
        (QUrl.fromLocalFile(str(tmp_path / "other.js")), kind.ResourceTypeScript, True),
        (QUrl("https://example.invalid/"), kind.ResourceTypeMainFrame, True),
        (QUrl("https://example.invalid/image.png"), kind.ResourceTypeImage, True),
        (QUrl("http://127.0.0.1:8080/"), kind.ResourceTypeXhr, True),
        (QUrl("wss://example.invalid/"), kind.ResourceTypeUnknown, True),
        (QUrl("mailto:example@example.invalid"), kind.ResourceTypeMainFrame, True),
        (QUrl("data:image/png;base64,AA=="), kind.ResourceTypeImage, False),
        (QUrl("blob:null/test"), kind.ResourceTypeWorker, False),
        (QUrl("data:text/html,<p>frame"), kind.ResourceTypeSubFrame, True),
        (QUrl("data:text/html,<p>page"), kind.ResourceTypeMainFrame, True),
    ]
    for url, resource_type, expected in cases:
        request = Request(url, resource_type)
        interceptor.interceptRequest(request)
        assert request.blocked is expected, (url.toString(), resource_type)


def _wait_for_result(connect, start, disconnect=None):
    loop = QEventLoop()
    timer = QTimer()
    timer.setSingleShot(True)
    result = []

    def complete(value):
        result.append(value)
        loop.quit()

    timer.timeout.connect(loop.quit)
    connect(complete)
    timer.start(15000)
    try:
        start()
        if not result:
            loop.exec()
        assert result, "Timed out waiting for Qt WebEngine"
        return result[0]
    finally:
        timer.stop()
        if disconnect:
            disconnect(complete)


def _load(view, url):
    return _wait_for_result(
        view.loadFinished.connect,
        lambda: view.setUrl(url),
        view.loadFinished.disconnect,
    )


def _js(view, source):
    return _wait_for_result(
        lambda callback: view.page().runJavaScript(source, callback),
        lambda: None,
    )


def _dispose(view):
    delete(view)
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def test_real_view_isolation_and_rendering(app, tmp_path):
    doc = tmp_path / "chart.html"
    other = tmp_path / "other.js"
    other.write_text("document.body.dataset.unexpected = 'yes';", encoding="utf-8")
    doc.write_text(
        '<html><body><script>document.body.dataset.ready = "yes";document.body.append("script-ran");</script>'
        f'<script src="{QUrl.fromLocalFile(str(other)).toString()}"></script>'
        '</body></html>', encoding="utf-8",
    )
    chart = create_local_web_view(doc, webgl=True)
    report = create_local_web_view(doc, javascript=False)
    try:
        attr = QWebEngineSettings.WebAttribute
        for view in (chart, report):
            page = view.page()
            assert page.profile().isOffTheRecord()
            for permission in (
                attr.LocalContentCanAccessFileUrls, attr.LocalContentCanAccessRemoteUrls,
                attr.JavascriptCanOpenWindows, attr.JavascriptCanAccessClipboard,
                attr.JavascriptCanPaste, attr.LocalStorageEnabled,
                attr.ScreenCaptureEnabled, attr.DnsPrefetchEnabled,
            ):
                assert not page.settings().testAttribute(permission)
            assert page.settings().unknownUrlSchemePolicy() == (
                QWebEngineSettings.UnknownUrlSchemePolicy.DisallowUnknownUrlSchemes
            )
            nav = QWebEnginePage.NavigationType.NavigationTypeLinkClicked
            expected = QUrl.fromLocalFile(str(doc))
            assert page.acceptNavigationRequest(expected, nav, True)
            assert not page.acceptNavigationRequest(expected, nav, False)
            assert not page.acceptNavigationRequest(QUrl("https://example.invalid"), nav, True)
            assert not page.acceptNavigationRequest(QUrl.fromLocalFile(str(other)), nav, True)
            assert page.createWindow(QWebEnginePage.WebWindowType.WebBrowserWindow) is None
            assert page.chooseFiles(QWebEnginePage.FileSelectionMode.FileSelectOpen, [], []) == []

        assert chart.page().profile() is not report.page().profile()
        assert chart.settings().testAttribute(attr.JavascriptEnabled)
        assert chart.settings().testAttribute(attr.WebGLEnabled)
        assert not report.settings().testAttribute(attr.JavascriptEnabled)
        assert not report.settings().testAttribute(attr.WebGLEnabled)
        assert _load(chart, QUrl.fromLocalFile(str(doc)))
        assert _js(chart, "document.body.dataset.ready") == "yes"
        assert _js(chart, "document.body.dataset.unexpected || 'blocked'") == "blocked"
        assert _load(report, QUrl.fromLocalFile(str(doc)))
        assert "script-ran" not in _wait_for_result(
            lambda callback: report.page().toPlainText(callback), lambda: None,
        )
        # The native, user-selected export path still works without page JavaScript.
        output = tmp_path / "report.pdf"
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        result = []
        def printed(_path, ok):
            result.append(ok)
            loop.quit()
        report.page().pdfPrintingFinished.connect(printed)
        try:
            timer.start(15000)
            report.page().printToPdf(str(output))
            if not result:
                loop.exec()
            assert result == [True]
            assert output.read_bytes().startswith(b"%PDF-")
        finally:
            timer.stop()
            report.page().pdfPrintingFinished.disconnect(printed)
    finally:
        _dispose(chart)
        _dispose(report)
