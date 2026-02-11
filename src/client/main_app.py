from tkinter.ttk import Notebook
from tkinter import Tk, Entry, StringVar, messagebox

from client.torrent_view import TorrentView
from client.iknow_view import IknowView
from client.whois_location_view import WhoisLocationView
from service.feature_flag_service import get_client_id, is_app_enabled

# Try to use ttkthemes if available; otherwise fall back to plain Tk
try:
    from ttkthemes import ThemedTk as _BaseTk  # type: ignore[import]
except Exception:
    _BaseTk = Tk


class MainApplication(_BaseTk):
    def __init__(self) -> None:
        super().__init__()
        self.notebook = Notebook(self)
        self.notebook.pack(expand=True, fill="both")

        self.torrentFrame = TorrentView(self.notebook)
        self.notebook.add(self.torrentFrame, text="Torrent", padding=10)

        self.iknowFrame = IknowView(self.notebook)
        self.notebook.add(self.iknowFrame, text="Iknow", padding=10)

        self.whoisLocationFrame = WhoisLocationView(self.notebook)
        self.notebook.add(self.whoisLocationFrame, text="Whois Location", padding=10)

        appid = get_client_id() or "none"
        self.appid_var = StringVar(self)
        self.appid_var.set(appid)
        self.appid_label = Entry(self, textvariable=self.appid_var)
        self.notebook.add(self.appid_label, text="appid", padding=10)

    def clear_views(self):
        self.iknowFrame.controller.clear()


def run_main_application() -> None:
    """Create and run the main themed Tk application."""
    app = MainApplication()
    app.protocol("WM_DELETE_WINDOW", lambda: (app.clear_views(), app.destroy()))
    if is_app_enabled():
        app.mainloop()
    else:
        app.withdraw()
        messagebox.showwarning(
            "Access denied",
            "Something went wrong. Please contact: devremypark0606@gmail.com \n appid: " + app.appid_var.get(),
        )
