import http.server
import os
import sys
import threading

import webview

PORT = 48765  # fixed port, so the saved sessions always live at the same address
URL = "http://127.0.0.1:%d/" % PORT
BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "KarasieTracker")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=BASE, **k)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path == "/ping":
            self.send_response(204)
            self.end_headers()
            return
        if self.path in ("/", ""):
            self.path = "/arena-tracker.html"
        super().do_GET()


class Api:
    """Lets the Export button save a real file through the Windows save dialog."""

    def export_json(self, text):
        window = webview.windows[0]
        kind = getattr(getattr(webview, "FileDialog", None), "SAVE", None) or webview.SAVE_DIALOG
        path = window.create_file_dialog(kind, save_filename="karasie-sessions.json")
        if not path:
            return False
        if isinstance(path, (list, tuple)):
            path = path[0]
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return True


def main():
    os.makedirs(DATA, exist_ok=True)
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
    except OSError:
        pass  # another copy is already serving the page on this port
    try:
        webview.settings["ALLOW_DOWNLOADS"] = True
    except Exception:
        pass
    webview.create_window(
        "Karasie jedza guwno", URL, width=980, height=1000, min_size=(420, 600),
        background_color="#0b0b0d", js_api=Api(),
    )
    webview.start(private_mode=False, storage_path=DATA)


if __name__ == "__main__":
    main()
