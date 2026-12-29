"""Fill the Chinese translation (zh) for every cue that has none, using the offline
Argos Translate en->zh model (no network at translation time once installed).

Setup (one time):
    pip install argostranslate
    python -c "import argostranslate.package as p; p.update_package_index(); \
               pkg=[x for x in p.get_available_packages() if x.from_code=='en' and x.to_code=='zh'][0]; \
               p.install_from_path(pkg.download())"

Usage:
    python tools/translate_zh.py            # all sets, only empty zh fields
    python tools/translate_zh.py --force    # overwrite existing zh too
    python tools/translate_zh.py --id 2025-06-1
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


class RegexSBD:
    """Argos defaults to a stanza sentencizer that tries to download from huggingface;
    we translate cue-by-cue so a trivial regex splitter is enough and fully offline."""

    def split_sentences(self, text: str) -> list[str]:
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def get_translate():
    import argostranslate.translate as tr

    langs = tr.get_installed_languages()
    en = next((l for l in langs if l.code == "en"), None)
    if not en:
        raise RuntimeError("argostranslate en package not installed")
    obj = next((t for t in en.translations_from if t.to_lang.code.startswith("zh")), None)
    if not obj:
        raise RuntimeError("argostranslate en->zh package not installed")
    if hasattr(obj, "underlying"):
        obj.underlying.sentencizer = RegexSBD()
    return obj.translate


def clean_zh(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    # argos sometimes drops the space around commas / inserts one before punctuation
    s = re.sub(r"\s+([，。！？；：、）】」』,.!?])", r"\1", s)
    s = re.sub(r"([（【「『])\s+", r"\1", s)
    s = re.sub(r"\s*,\s*", "，", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", s)
    s = s.replace("?", "？").replace("!", "！")
    s = re.sub(r"\.\s*$", "。", s)
    s = re.sub(r"[。，]{2,}$", "。", s)
    if s and s[-1] not in "。！？…”」』）":
        s += "。"
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", nargs="*", help="set ids (default: all data/*.json)")
    ap.add_argument("--force", action="store_true", help="re-translate cues that already have zh")
    args = ap.parse_args()

    files = [DATA / f"{sid}.json" for sid in args.id] if args.id else sorted(DATA.glob("*.json"))
    files = [f for f in files if f.exists()]
    if not files:
        print("[!] nothing to do")
        return 0

    translate = get_translate()
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        segs = d.get("segments", [])
        todo = [s for s in segs if (args.force or not (s.get("zh") or "").strip()) and s.get("en", "").strip()]
        if not todo:
            print(f"[=] {f.stem}: already translated ({len(segs)} cues)")
            continue
        t0 = time.time()
        done = fail = 0
        for s in todo:
            try:
                s["zh"] = clean_zh(translate(s["en"]))
                done += 1
            except Exception as exc:  # noqa: BLE001
                fail += 1
                if fail <= 3:
                    print(f"    [x] {s['en'][:60]!r}: {exc}")
            if done and done % 40 == 0:
                print(f"    {f.stem}: {done}/{len(todo)} ...", flush=True)
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[ok] {f.stem}: translated {done}/{len(todo)} cues in {time.time() - t0:.0f}s (fail {fail})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
