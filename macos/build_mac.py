"""Build the macOS app bundle (CET6精听台.app) and zip it — runnable from Windows/Linux.

The bundle is a thin launcher: Contents/Resources/www holds the same offline
player (index.html + data + audio + papers), and Contents/MacOS/launcher opens
it in Chrome/Edge's chromeless --app mode (falls back to the default browser).

Usage:  python macos/build_mac.py [--out ../CET6-Listening-Mac.zip]
"""
from __future__ import annotations

import argparse
import io
import pathlib
import shutil
import struct
import zipfile

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
APP_NAME = "CET6精听台.app"
VERSION = "1.0.4"

# files copied into Contents/Resources/www
ASSETS = ["index.html", "data", "audio", "papers"]


def make_icon_png(size: int) -> bytes:
    """Re-draw the app icon at a given size (same artwork as desktop/icon.ico)."""
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=(31, 111, 235, 255))
    w = int(S * 0.09)
    dr.arc([int(S * 0.24), int(S * 0.22), int(S * 0.76), int(S * 0.74)], start=180, end=360,
           fill=(255, 255, 255, 255), width=w)
    dr.rounded_rectangle([int(S * 0.20), int(S * 0.44), int(S * 0.33), int(S * 0.68)],
                         radius=int(S * 0.05), fill=(255, 255, 255, 255))
    dr.rounded_rectangle([int(S * 0.67), int(S * 0.44), int(S * 0.80), int(S * 0.68)],
                         radius=int(S * 0.05), fill=(255, 255, 255, 255))
    try:
        f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(S * 0.30))
    except Exception:
        try:
            f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", int(S * 0.30))
        except Exception:
            f = ImageFont.load_default()
    t = "6"
    bb = dr.textbbox((0, 0), t, font=f)
    dr.text(((S - (bb[2] - bb[0])) / 2 - bb[0], int(S * 0.55) - bb[1]), t, font=f,
            fill=(255, 255, 255, 255))
    img = img.resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def make_icns() -> bytes:
    """Minimal ICNS: PNG chunks for 128 / 256 / 512 px (ic07 / ic08 / ic09)."""
    chunks = []
    for tag, size in ((b"ic07", 128), (b"ic08", 256), (b"ic09", 512)):
        data = make_icon_png(size)
        chunks.append(tag + struct.pack(">I", len(data) + 8) + data)
    body = b"".join(chunks)
    return b"icns" + struct.pack(">I", len(body) + 8) + body


def build_zip(out_path: pathlib.Path) -> None:
    if out_path.exists():
        out_path.unlink()
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        def add_bytes(name: str, data: bytes, mode: int = 0o644) -> None:
            zi = zipfile.ZipInfo(name, date_time=(2026, 12, 29, 0, 0, 0))
            zi.external_attr = (0o100000 | mode) << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)

        def add_dir(name: str) -> None:
            zi = zipfile.ZipInfo(name.rstrip("/") + "/", date_time=(2026, 12, 29, 0, 0, 0))
            zi.external_attr = ((0o040000 | 0o755) << 16) | 0x10
            z.writestr(zi, b"")

        base = APP_NAME
        for d in ["Contents", "Contents/MacOS", "Contents/Resources", "Contents/Resources/www"]:
            add_dir(f"{base}/{d}")

        add_bytes(f"{base}/Contents/Info.plist", (HERE / "Info.plist").read_bytes())
        add_bytes(f"{base}/Contents/MacOS/launcher", (HERE / "launcher.sh").read_bytes(), mode=0o755)
        add_bytes(f"{base}/Contents/Resources/icon.icns", make_icns())

        stored = {".mp3", ".pdf", ".png", ".jpg", ".ico"}
        for item in ASSETS:
            src = ROOT / item
            if src.is_file():
                _add_file(z, src, f"{base}/Contents/Resources/www/{item}", stored)
                continue
            for p in sorted(src.rglob("*")):
                rel = p.relative_to(ROOT).as_posix()
                if p.is_dir():
                    add_dir(f"{base}/Contents/Resources/www/{rel}")
                    continue
                if "__pycache__" in p.parts:
                    continue
                _add_file(z, p, f"{base}/Contents/Resources/www/{rel}", stored)


def _add_file(z: zipfile.ZipFile, path: pathlib.Path, arc: str, stored: set[str]) -> None:
    zi = zipfile.ZipInfo(arc, date_time=(2026, 12, 29, 0, 0, 0))
    zi.external_attr = (0o100000 | 0o644) << 16
    zi.compress_type = (zipfile.ZIP_STORED if path.suffix.lower() in stored
                        else zipfile.ZIP_DEFLATED)
    with path.open("rb") as fh:
        z.writestr(zi, fh.read())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT.parent / "CET6-Listening-Mac.zip"))
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    build_zip(out)
    z = zipfile.ZipFile(out)
    names = z.namelist()
    print(f"files={len(names)}  size={out.stat().st_size / 1048576:.1f} MB  testzip={z.testzip()}")
    print("launcher perm:", oct((z.getinfo(f"{APP_NAME}/Contents/MacOS/launcher").external_attr >> 16) & 0o777))
    print("has icon:", any(n.endswith("icon.icns") for n in names),
          "| has index.html:", any(n.endswith("/www/index.html") for n in names))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
