# -*- coding: utf-8 -*-
"""Qt WebEngine browser hosted inside the GemachStation Tk viewport.

The browser runs in a child process so Qt's GUI event loop never competes
with Tk's event loop. The native Qt window is parented to the Tk frame HWND.
"""
import os
import sys
import time
import ctypes
import tempfile
from ctypes import wintypes
from urllib.parse import quote_plus

from PySide6.QtCore import Qt, QUrl, QTimer
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QToolButton, QLineEdit, QSizePolicy, QFrame
)
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView


LOG_PATH = os.path.join(tempfile.gettempdir(), "gemach_browser_embed.log")


def _log(message):
    try:
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_PATH, "a", encoding="utf-8") as handle:
            handle.write(f"[{stamp}] [QtWebEngine] {message}\n")
    except Exception:
        pass


def _show_error(message):
    try:
        ctypes.windll.user32.MessageBoxW(
            None, str(message), "GemachStation – דפדפן",
            0x00000010 | 0x00040000
        )
    except Exception:
        pass


def _match_parent_dpi(user32, parent_hwnd):
    """Set this child process to the exact DPI awareness context of the Tk host."""
    try:
        get_context = user32.GetWindowDpiAwarenessContext
        get_context.argtypes = [wintypes.HWND]
        get_context.restype = ctypes.c_void_p
        context = get_context(wintypes.HWND(parent_hwnd))
        if context:
            setter = user32.SetProcessDpiAwarenessContext
            setter.argtypes = [ctypes.c_void_p]
            setter.restype = wintypes.BOOL
            setter(context)
            _log(f"DPI context matched from host HWND={parent_hwnd}")
    except Exception as exc:
        _log("DPI context could not be matched: " + repr(exc))


class _GemachPage(QWebEnginePage):
    """Keep links and popups in the embedded browser; reject non-web schemes."""

    def __init__(self, profile, browser):
        super().__init__(profile, browser)
        self._browser = browser
        self.newWindowRequested.connect(self._open_in_same_view)
        self.featurePermissionRequested.connect(self._deny_feature)

    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        scheme = url.scheme().lower()
        if scheme in ("http", "https", "about", "data", "blob"):
            return True
        _log(f"Blocked navigation scheme: {scheme}")
        return False

    def _open_in_same_view(self, request):
        try:
            url = request.requestedUrl()
            if url.scheme().lower() in ("http", "https"):
                # Qt WebEngine requires openIn() to accept a new-window request.
                # Reuse the existing page so links do not create a detached window.
                request.openIn(self._browser.page)
        except Exception as exc:
            _log("Popup navigation failed: " + repr(exc))

    def _deny_feature(self, origin, feature):
        try:
            self.setFeaturePermission(
                origin, feature,
                QWebEnginePage.PermissionPolicy.PermissionDeniedByUser
            )
        except Exception as exc:
            _log("Permission denial failed: " + repr(exc))


class _GemachBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("גלישה באינטרנט – עמדת השירות")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_NativeWindow, True)
        self.setMinimumSize(320, 240)

        central = QWidget(self)
        central.setObjectName("browserRoot")
        central.setStyleSheet("#browserRoot { background: white; }")
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        toolbar = QFrame(central)
        toolbar.setObjectName("browserToolbar")
        toolbar.setFixedHeight(52)
        toolbar.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        toolbar.setStyleSheet(
            "#browserToolbar { background: #17283f; border: 0; }"
            "QToolButton { color: white; background: #344b67; border: 0;"
            "border-radius: 7px; min-width: 36px; min-height: 34px;"
            "padding: 0 9px; font: 10pt Arial; }"
            "QToolButton:hover { background: #456487; }"
            "QToolButton:pressed { background: #2678bd; }"
            "QLineEdit { color: #17283f; background: white; border: 1px solid #9aaabd;"
            "border-radius: 7px; padding: 6px 10px; font: 10pt Arial; }"
            "QLineEdit:focus { border: 2px solid #68b4f3; }"
        )
        bar = QHBoxLayout(toolbar)
        bar.setContentsMargins(9, 7, 9, 7)
        bar.setSpacing(6)

        def add_button(label, tooltip, callback):
            button = QToolButton(toolbar)
            button.setText(label)
            button.setToolTip(tooltip)
            button.clicked.connect(callback)
            bar.addWidget(button)
            return button

        add_button("‹", "חזרה", self._back)
        add_button("›", "קדימה", self._forward)
        add_button("↻", "רענון", self._reload)
        add_button("עצור", "עצירת טעינה", self._stop)

        self.address = QLineEdit(toolbar)
        self.address.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.address.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.address.setPlaceholderText("כתובת אתר או מילת חיפוש")
        self.address.returnPressed.connect(self._navigate)
        self.address.setClearButtonEnabled(True)
        self.address.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(self.address, 1)

        add_button("מעבר", "פתיחת כתובת או חיפוש", self._navigate)
        add_button("⌂", "דף הבית", self._home)

        layout.addWidget(toolbar)

        # An unnamed QWebEngineProfile is off-the-record: no persistent cookies,
        # cache, or local storage survive when the browser process exits.
        self.profile = QWebEngineProfile(self)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies
        )
        self.profile.downloadRequested.connect(self._cancel_download)

        self.view = QWebEngineView(central)
        self.page = _GemachPage(self.profile, self)
        self.view.setPage(self.page)
        self.view.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        settings = self.view.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, True)
        layout.addWidget(self.view, 1)
        self.setCentralWidget(central)

        self.view.urlChanged.connect(self._sync_address)
        self.view.titleChanged.connect(self._sync_title)
        self.view.loadStarted.connect(lambda: self.statusBar().showMessage("טוען את האתר..."))
        self.view.loadFinished.connect(self._load_finished)

        self.view.setHtml(
            "<!doctype html><html lang='he' dir='rtl'><meta charset='utf-8'>"
            "<body style='margin:0;background:#f4f7fb;font-family:Arial;display:grid;"
            "place-items:center;height:100vh;color:#1d2c40'>"
            "<div style='background:white;border:1px solid #dfe7f0;border-radius:18px;"
            "padding:38px;text-align:center;max-width:620px'>"
            "<h2>שלום, לאן תרצו לגלוש?</h2>"
            "<p style='color:#687a8f;line-height:1.7'>הקלידו כתובת אתר או מילת חיפוש "
            "בשורת הכתובת שמעל אזור הגלישה.</p></div></body></html>"
        )

    def _navigate(self):
        raw = self.address.text().strip()
        if not raw:
            return
        lowered = raw.lower()
        if lowered.startswith(("http://", "https://")):
            target = raw
        elif " " in raw or ("." not in raw and raw.lower() not in ("localhost",)):
            target = "https://www.google.com/search?q=" + quote_plus(raw)
        else:
            target = "https://" + raw
        url = QUrl(target)
        if url.scheme().lower() not in ("http", "https") or not url.isValid():
            self.statusBar().showMessage("יש להזין כתובת אתר או מילות חיפוש", 4000)
            return
        self.view.setUrl(url)

    def _home(self):
        self.view.setUrl(QUrl("https://www.google.com/"))

    def _back(self):
        if self.view.history().canGoBack():
            self.view.back()

    def _forward(self):
        if self.view.history().canGoForward():
            self.view.forward()

    def _reload(self):
        self.view.reload()

    def _stop(self):
        self.view.stop()

    def _sync_address(self, url):
        if url.scheme() in ("http", "https"):
            self.address.setText(url.toString())
        else:
            self.address.clear()

    def _sync_title(self, title):
        self.setWindowTitle((title or "גלישה באינטרנט") + " – עמדת השירות")

    def _load_finished(self, ok):
        self.statusBar().showMessage("האתר נטען" if ok else "לא ניתן לטעון את האתר", 2500)

    def _cancel_download(self, download):
        try:
            download.cancel()
            self.statusBar().showMessage("הורדת קבצים אינה זמינה בעמדת השירות", 5000)
        except Exception as exc:
            _log("Download cancellation failed: " + repr(exc))


def run_qt_browser_child(parent_hwnd):
    """Create a Qt WebEngine window as a native child of the Tk browser host."""
    try:
        parent_hwnd = int(parent_hwnd or 0)
    except (TypeError, ValueError):
        parent_hwnd = 0
    if os.name != "nt" or not parent_hwnd:
        _show_error("לא התקבל מזהה תקין של אזור הדפדפן ב-Windows.")
        return

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL
    user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetClientRect.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
    user32.SetParent.restype = wintypes.HWND
    user32.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
        ctypes.c_int, ctypes.c_int, wintypes.UINT
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.GetParent.argtypes = [wintypes.HWND]
    user32.GetParent.restype = wintypes.HWND
    try:
        get_long = user32.GetWindowLongPtrW
        set_long = user32.SetWindowLongPtrW
    except AttributeError:
        get_long = user32.GetWindowLongW
        set_long = user32.SetWindowLongW
    get_long.argtypes = [wintypes.HWND, ctypes.c_int]
    get_long.restype = ctypes.c_ssize_t
    set_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
    set_long.restype = ctypes.c_ssize_t

    _match_parent_dpi(user32, parent_hwnd)
    if not user32.IsWindow(parent_hwnd):
        _show_error("אזור הדפדפן נסגר לפני הפעלת מנוע הגלישה.")
        return

    try:
        app = QApplication([sys.argv[0]])
        app.setApplicationName("GemachStation Browser")
        browser = _GemachBrowser()

        rect = wintypes.RECT()
        if not user32.GetClientRect(parent_hwnd, ctypes.byref(rect)):
            raise ctypes.WinError(ctypes.get_last_error())
        width = max(320, int(rect.right - rect.left))
        height = max(240, int(rect.bottom - rect.top))
        browser.resize(width, height)
        browser.show()
        app.processEvents()

        hwnd = int(browser.winId())
        GWL_STYLE = -16
        WS_CHILD = 0x40000000
        WS_POPUP = 0x80000000
        WS_CAPTION = 0x00C00000
        WS_THICKFRAME = 0x00040000
        WS_SYSMENU = 0x00080000
        WS_MINIMIZEBOX = 0x00020000
        WS_MAXIMIZEBOX = 0x00010000
        WS_VISIBLE = 0x10000000
        WS_CLIPSIBLINGS = 0x04000000
        WS_CLIPCHILDREN = 0x02000000
        SWP_NOZORDER = 0x0004
        SWP_FRAMECHANGED = 0x0020
        SWP_SHOWWINDOW = 0x0040
        SWP_NOACTIVATE = 0x0010
        SWP_NOCOPYBITS = 0x0100
        SW_SHOW = 5
        SW_HIDE = 0

        style = int(get_long(hwnd, GWL_STYLE))
        style &= ~(WS_POPUP | WS_CAPTION | WS_THICKFRAME | WS_SYSMENU |
                   WS_MINIMIZEBOX | WS_MAXIMIZEBOX)
        style |= WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS | WS_CLIPCHILDREN
        ctypes.set_last_error(0)
        set_long(hwnd, GWL_STYLE, style)
        style_error = ctypes.get_last_error()
        if style_error:
            raise ctypes.WinError(style_error)

        ctypes.set_last_error(0)
        user32.SetParent(hwnd, parent_hwnd)
        parent_error = ctypes.get_last_error()
        if parent_error:
            raise ctypes.WinError(parent_error)
        actual_parent = int(user32.GetParent(hwnd))
        if actual_parent != parent_hwnd:
            raise RuntimeError(
                f"Windows לא הצמיד את חלון Qt לאזור הדפדפן (הורה בפועל: {actual_parent})."
            )

        last_size = [None]
        last_visible = [None]

        def sync_to_host():
            if not user32.IsWindow(parent_hwnd):
                _log("host window was destroyed; closing Qt browser")
                app.quit()
                return
            visible = bool(user32.IsWindowVisible(parent_hwnd))
            if not visible:
                if last_visible[0] is not False:
                    user32.ShowWindow(hwnd, SW_HIDE)
                    last_visible[0] = False
                return

            client = wintypes.RECT()
            if not user32.GetClientRect(parent_hwnd, ctypes.byref(client)):
                return
            w = max(1, int(client.right - client.left))
            h = max(1, int(client.bottom - client.top))
            if last_size[0] != (w, h):
                browser.setGeometry(0, 0, w, h)
                ok = user32.SetWindowPos(
                    hwnd, 0, 0, 0, w, h,
                    SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED |
                    SWP_SHOWWINDOW | SWP_NOCOPYBITS
                )
                if not ok:
                    _log("SetWindowPos failed: " + repr(ctypes.WinError(ctypes.get_last_error())))
                last_size[0] = (w, h)
                _log(f"host size synchronized: {w}x{h}")
            if last_visible[0] is not True:
                user32.ShowWindow(hwnd, SW_SHOW)
                last_visible[0] = True

        if not user32.SetWindowPos(
            hwnd, 0, 0, 0, width, height,
            SWP_NOZORDER | SWP_FRAMECHANGED | SWP_SHOWWINDOW | SWP_NOCOPYBITS
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        user32.ShowWindow(hwnd, SW_SHOW)
        _log(
            f"Qt browser attached: host={parent_hwnd}, child={hwnd}, "
            f"size={width}x{height}, child_parent={int(user32.GetParent(hwnd))}"
        )

        timer = QTimer()
        timer.setInterval(120)
        timer.timeout.connect(sync_to_host)
        timer.start()
        app.aboutToQuit.connect(timer.stop)
        sync_to_host()
        browser.address.setFocus()
        app.exec()
    except Exception as exc:
        _log("Qt browser startup failed: " + repr(exc))
        _show_error("לא ניתן להפעיל את מנוע הגלישה החדש.\n\n" + str(exc)[:700])
