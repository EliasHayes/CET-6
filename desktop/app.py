"""Windows desktop shell for 六级精听台 (CET-6 intensive listening).

Wraps the same offline player (index.html) in a native WebView2 window so it
behaves like a desktop app: own icon, own taskbar entry, no address bar,
no browser tabs. All assets (audio, PDFs, data) stay next to the executable.
"""
from __future__ import annotations

import pathlib
import sys

import webview

APP_TITLE = "六级精听台 · CET-6 听力精听"


def base_dir() -> pathlib.Path:
    """Directory that holds index.html: next to the exe (frozen) or repo root."""
    if getattr(sys, "frozen", False):
        return pathlib.Path(sys.executable).resolve().parent
    return pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    root = base_dir()
    index = root / "index.html"
    if not index.exists():
        bundle = pathlib.Path(getattr(sys, "_MEIPASS", root))
        index = bundle / "index.html"

    kwargs = dict(
        width=1280,
        height=880,
        min_size=(960, 620),
        background_color="#0f1216",
    )
    try:
        webview.create_window(APP_TITLE, url=index.as_uri(), **kwargs)
    except TypeError:  # older pywebview without background_color
        kwargs.pop("background_color", None)
        webview.create_window(APP_TITLE, url=index.as_uri(), **kwargs)

    webview.start(debug=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
