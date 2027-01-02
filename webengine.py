"""Least-privilege Qt WebEngine views for Pitwall's generated local documents."""
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineProfile, QWebEngineSettings,
    QWebEngineUrlRequestInfo, QWebEngineUrlRequestInterceptor,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication


def _same_document(url, document_url):
    return bytes(url.toEncoded()).partition(b"#")[0] == bytes(document_url.toEncoded())


class LocalDocumentRequests(QWebEngineUrlRequestInterceptor):
    """Allow only the assigned document and in-memory rendering resources."""

    def __init__(self, document_url, parent=None):
        super().__init__(parent)
        self.document_url = QUrl(document_url)

    def interceptRequest(self, info):
        url = info.requestUrl()
        kind = info.resourceType()
        resource = QWebEngineUrlRequestInfo.ResourceType
        if kind == resource.ResourceTypeMainFrame:
            allowed = _same_document(url, self.document_url)
        elif kind == resource.ResourceTypeSubFrame:
            allowed = False
        else:
            # Plotly and Three.js can use generated images or blob resources.
            # No external HTTP(S), other local files, or custom protocols.
            allowed = url.scheme() in ("data", "blob")
        if not allowed:
            info.block(True)


class LocalDocumentPage(QWebEnginePage):
    def __init__(self, profile, document_url, parent=None):
        super().__init__(profile, parent)
        self.document_url = QUrl(document_url)
        # permissionRequested was introduced in Qt 6.8; support Qt 6.7 too.
        if hasattr(self, "permissionRequested"):
            self.permissionRequested.connect(lambda permission: permission.deny())
        else:
            self.featurePermissionRequested.connect(self._deny_feature)
        self.fileSystemAccessRequested.connect(lambda request: request.reject())
        self.registerProtocolHandlerRequested.connect(lambda request: request.reject())
        if hasattr(self, "desktopMediaRequested"):
            self.desktopMediaRequested.connect(lambda request: request.cancel())

    def _deny_feature(self, origin, feature):
        self.setFeaturePermission(
            origin, feature, QWebEnginePage.PermissionPolicy.PermissionDeniedByUser
        )

    def acceptNavigationRequest(self, url, _navigation_type, is_main_frame):
        return is_main_frame and _same_document(url, self.document_url)

    def createWindow(self, _window_type):
        return None

    def chooseFiles(self, _mode, _old_files, _accepted_mime_types):
        return []


def create_local_web_view(document_path, *, javascript=True, webgl=False):
    """Create an isolated view restricted to one app-generated HTML file."""
    document_url = QUrl.fromLocalFile(str(Path(document_path).resolve()))
    view = QWebEngineView()
    # The profile must outlive the page. Parent it to the application, then
    # schedule cleanup after the view (and its child page) is destroyed.
    profile = QWebEngineProfile(QApplication.instance())
    view.destroyed.connect(profile.deleteLater)
    profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
    profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
    if hasattr(profile, "setPersistentPermissionsPolicy"):
        profile.setPersistentPermissionsPolicy(
            QWebEngineProfile.PersistentPermissionsPolicy.AskEveryTime
        )
    profile.downloadRequested.connect(lambda request: request.cancel())
    interceptor = LocalDocumentRequests(document_url, profile)
    profile.setUrlRequestInterceptor(interceptor)
    # Retain Python wrappers for the subclassed interceptor and page.
    view._request_filter = interceptor
    page = LocalDocumentPage(profile, document_url, view)
    view.setPage(page)
    view._local_page = page

    settings = page.settings()
    attr = QWebEngineSettings.WebAttribute
    for name in (
        "LocalContentCanAccessFileUrls", "LocalContentCanAccessRemoteUrls",
        "JavascriptCanOpenWindows", "JavascriptCanAccessClipboard",
        "JavascriptCanPaste", "LocalStorageEnabled", "PluginsEnabled",
        "ScreenCaptureEnabled", "FullScreenSupportEnabled", "PdfViewerEnabled",
        "DnsPrefetchEnabled", "HyperlinkAuditingEnabled", "AutoLoadIconsForPage",
        "TouchIconsEnabled", "AllowRunningInsecureContent",
        "AllowGeolocationOnInsecureOrigins", "NavigateOnDropEnabled",
    ):
        # Some optional settings vary across the supported Qt versions.
        attribute = getattr(attr, name, None)
        if attribute is not None:
            settings.setAttribute(attribute, False)
    settings.setAttribute(attr.JavascriptEnabled, javascript)
    settings.setAttribute(attr.WebGLEnabled, webgl)
    settings.setUnknownUrlSchemePolicy(
        QWebEngineSettings.UnknownUrlSchemePolicy.DisallowUnknownUrlSchemes
    )
    return view
