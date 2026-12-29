"""Apply human/LLM-reviewed Chinese translations from data/_zh_out/<id>.txt into data/<id>.json.

File format: one line per cue  "index|中文译文"  (index = 0-based position in segments).
Validates coverage before writing; refuses to write a set with missing/extra indices.

Usage: python tools/apply_zh.py [--id 2026-06-2 ...]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "_zh_out"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--id", nargs="*")
    args = ap.parse_args()
    files = [OUT / f"{sid}.txt" for sid in args.id] if args.id else sorted(OUT.glob("*.txt"))
    rc = 0
    for tf in files:
        sid = tf.stem
        dj = DATA / f"{sid}.json"
        if not dj.exists():
            print(f"[!] {sid}: missing {dj.name}")
            continue
        data = json.loads(dj.read_text(encoding="utf-8"))
        segs = data["segments"]
        trans: dict[int, str] = {}
        bad = 0
        for ln in tf.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            if "|" not in ln:
                bad += 1
                continue
            k, v = ln.split("|", 1)
            try:
                trans[int(k)] = v.strip()
            except ValueError:
                bad += 1
        missing = [i for i in range(len(segs)) if not trans.get(i)]
        extra = [i for i in trans if not (0 <= i < len(segs))]
        if missing or extra or bad:
            print(f"[x] {sid}: malformed={bad} missing={missing[:10]}({len(missing)}) extra={extra[:5]}")
            rc = 1
            continue
        for i, s in enumerate(segs):
            s["zh"] = trans[i]
        data["zhSource"] = "llm-reviewed"
        dj.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[ok] {sid}: applied {len(segs)} translations")
    return rc


if __name__ == "__main__":
    sys.exit(main())
