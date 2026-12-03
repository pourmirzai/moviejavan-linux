"""GTK/WebKit shell for the real MovieJavan web application."""

from __future__ import annotations

import os
import shutil
import sys
import threading
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import GLib, Gtk, WebKit2  # noqa: E402

from . import __version__
from .dlink import Dlink, parse_dlink
from .downloads import DownloadError, download_file, prepare_destination
from .player import launch, player_command

HOME_URL = "https://windowsapps.website/playstore/"
USER_AGENT = "chrome88.0.0-mjagent"
APP_ID = "ir.moviejavan.MovieJavan"
APP_NAME = "moviejavan"
LEGACY_APP_NAME = "moviejavan-linux"


def _base_dir(environment: str, fallback: Path) -> Path:
    return Path(os.environ.get(environment) or fallback)


def _migrate(new: Path, old: Path) -> None:
    if not new.exists() and old.exists():
        try:
            shutil.copytree(old, new)
        except OSError:
            pass


def data_home() -> Path:
    base = _base_dir("XDG_DATA_HOME", Path.home() / ".local" / "share")
    new = base / APP_NAME / "webkit"
    old = base / LEGACY_APP_NAME / "webkit"
    _migrate(new, old)
    return new


def cache_home() -> Path:
    base = _base_dir("XDG_CACHE_HOME", Path.home() / ".cache")
    new = base / APP_NAME / "webkit"
    old = base / LEGACY_APP_NAME / "webkit"
    _migrate(new, old)
    return new


def log(event: str) -> None:
    print(f"INFO moviejavan: {event}", file=sys.stderr, flush=True)


class MovieJavanWindow(Gtk.ApplicationWindow):
    def __init__(self, application: Gtk.Application) -> None:
        super().__init__(application=application, title="مووی جوان")
        # Match StartupWMClass in the desktop entry so GNOME Shell (dock/taskbar)
        # associates this window with the installed "moviejavan" icon instead of
        # a generic one.
        self.set_wmclass(APP_NAME, APP_NAME)
        self.set_default_size(1366, 800)
        self.set_size_request(900, 600)
        self._warned_vlc = False

        header = Gtk.HeaderBar()
        header.set_show_close_button(True)
        header.set_title("مووی جوان")
        header.set_subtitle(f"نسخهٔ {__version__}")
        self.header = header
        self.set_titlebar(header)

        self.back = self._button("go-previous-symbolic", "بازگشت", self._go_back)
        self.forward = self._button("go-next-symbolic", "جلو", self._go_forward)
        self.reload = self._button("view-refresh-symbolic", "بارگذاری دوباره", self._reload)
        self.home = self._button("go-home-symbolic", "خانهٔ MovieJavan", self._go_home)
        for button in (self.back, self.forward, self.reload, self.home):
            header.pack_start(button)

        self.view = self._make_view()
        self.add(self.view)

    def _button(self, icon: str, tooltip: str, callback) -> Gtk.Button:
        button = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
        button.set_tooltip_text(tooltip)
        button.connect("clicked", lambda _button: callback())
        return button

    def _make_view(self) -> WebKit2.WebView:
        data = data_home()
        cache = cache_home()
        data.mkdir(parents=True, exist_ok=True)
        cache.mkdir(parents=True, exist_ok=True)
        manager = WebKit2.WebsiteDataManager(
            base_data_directory=str(data), base_cache_directory=str(cache)
        )
        context = WebKit2.WebContext.new_with_website_data_manager(manager)
        view = WebKit2.WebView.new_with_context(context)

        settings = view.get_settings()
        settings.set_user_agent(USER_AGENT)
        settings.set_enable_javascript(True)
        settings.set_enable_webgl(True)
        settings.set_enable_media(True)
        settings.set_enable_mediasource(True)
        settings.set_enable_media_stream(True)
        settings.set_enable_smooth_scrolling(True)
        settings.set_enable_page_cache(True)
        settings.set_javascript_can_open_windows_automatically(False)

        view.connect("decide-policy", self._on_decide_policy)
        view.connect("create", self._on_create)
        view.connect("load-changed", self._on_load_changed)
        view.connect("notify::title", self._on_title_changed)
        view.connect("permission-request", self._on_permission_request)
        view.load_uri(HOME_URL)
        return view

    # -- navigation ---------------------------------------------------------

    def _go_back(self) -> None:
        if self.view.can_go_back():
            self.view.go_back()

    def _go_forward(self) -> None:
        if self.view.can_go_forward():
            self.view.go_forward()

    def _reload(self) -> None:
        self.view.reload()

    def _go_home(self) -> None:
        self.view.load_uri(HOME_URL)

    def _on_load_changed(self, _view, event) -> None:
        if event == WebKit2.LoadEvent.COMMITTED:
            self.back.set_sensitive(self.view.can_go_back())
            self.forward.set_sensitive(self.view.can_go_forward())

    def _on_title_changed(self, view, _parameter) -> None:
        title = view.get_title()
        if title:
            self.set_title(f"{title} — مووی جوان")

    def _on_permission_request(self, _view, request) -> bool:
        try:
            request.deny()
        except Exception:
            return False
        return True

    # -- dlink handoff ------------------------------------------------------

    def _on_decide_policy(self, _view, decision, decision_type) -> bool:
        if decision_type != WebKit2.PolicyDecisionType.NAVIGATION_ACTION:
            return False
        navigation = decision.get_navigation_action()
        request = navigation.get_request() if navigation else None
        uri = request.get_uri() if request else None
        target = parse_dlink(uri) if uri else None
        if target is None:
            return False
        decision.ignore()
        self._dispatch(target)
        return True

    def _on_create(self, _view, navigation_action) -> WebKit2.WebView | None:
        request = navigation_action.get_request()
        uri = request.get_uri() if request else None
        if not uri:
            return None
        target = parse_dlink(uri)
        if target is not None:
            self._dispatch(target)
            return None
        self.view.load_uri(uri)
        return None

    def _dispatch(self, target: Dlink) -> None:
        if target.kind == "vlc":
            self._play(target)
        else:
            self._download(target)

    # -- playback -----------------------------------------------------------

    def _play(self, target: Dlink) -> None:
        choice = player_command(target.media_url, target.title)
        if choice is None:
            log("player-missing")
            self._alert(
                "پخش‌کننده پیدا نشد. برای تجربهٔ کامل، VLC را نصب کن:\n"
                "sudo apt install vlc"
            )
            return
        if choice.kind == "gst-play" and not self._warned_vlc:
            self._warned_vlc = True
            log("vlc-missing")
            self._alert(
                "VLC نصب نیست؛ فعلاً با gst-play پخش می‌شود.\n"
                "برای رفتار دقیقاً مثل نسخهٔ ویندوز: sudo apt install vlc"
            )
        if launch(choice):
            log(f"player-started:{choice.kind}")
        else:
            log("player-failed")
            self._alert("پخش‌کننده اجرا نشد.")

    # -- downloads ----------------------------------------------------------

    def _download(self, target: Dlink) -> None:
        try:
            destination = prepare_destination(target.title, target.media_url)
        except OSError:
            log("download-destination-failed")
            self._alert("مسیر دانلود آماده نشد.")
            return
        self.header.set_subtitle(f"در حال دانلود {destination.name}...")
        log("download-started")

        def worker() -> None:
            try:
                download_file(target.media_url, destination, USER_AGENT)
            except DownloadError:
                GLib.idle_add(self._download_failed)
            else:
                GLib.idle_add(self._download_done, destination.name)

        threading.Thread(target=worker, daemon=True).start()

    def _download_done(self, name: str) -> None:
        self.header.set_subtitle(f"نسخهٔ {__version__}")
        log("download-completed")
        self._alert(f"دانلود کامل شد: {name}")

    def _download_failed(self) -> None:
        self.header.set_subtitle(f"نسخهٔ {__version__}")
        log("download-failed")
        self._alert("دانلود ناموفق بود.")

    # -- ui -----------------------------------------------------------------

    def _alert(self, message: str) -> None:
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=message,
        )
        dialog.connect("response", lambda dialog, _response: dialog.destroy())
        dialog.show()


class MovieJavanApplication(Gtk.Application):
    def __init__(self) -> None:
        super().__init__(application_id=APP_ID)
        self.window: MovieJavanWindow | None = None

    def do_activate(self) -> None:
        if self.window is None:
            self.window = MovieJavanWindow(self)
        self.window.show_all()
        self.window.present()


def main() -> int:
    try:
        settings = Gtk.Settings.get_default()
        if settings is not None:
            settings.set_property("gtk-application-prefer-dark-theme", True)
        Gtk.Window.set_default_icon_name(APP_NAME)
    except Exception:
        pass
    log("starting")
    return MovieJavanApplication().run(sys.argv)
