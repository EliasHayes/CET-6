"""Check that data/_zh_out/<id>.txt lines up with data/<id>.json before applying.

The ASR sometimes splits one spoken sentence into two cues, which makes it easy to
merge two translations into one line and shift everything after it. apply_zh.py only
checks index coverage, so a shifted-but-complete file passes silently. This script
catches the shift by anchoring on the question-number markers, which appear in both
the English cue and the Chinese line.

Usage:
    python tools/check_zh.py              # every set that has a _zh_out file
    python tools/check_zh.py --id 2023-03-1
    python tools/check_zh.py --verbose    # also print the anchor table
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "_zh_out"

EN_RANGE = re.compile(r"Questions?\s+(\d+)\s*(?:to|-)\s*(\d+)", re.I)
EN_ONE = re.compile(r"Questions?\s+(\d+)", re.I)
ZH_RANGE = re.compile(r"^第\s*(\d+)\s*至\s*(?:第\s*)?(\d+)\s*题")
ZH_ONE = re.compile(r"^第\s*(\d+)\s*题")

# Whisper sometimes spells the number out ("Question one.") or drops it entirely
# ("Question."), so only compare when both sides actually carry a number.
WORD_NUM = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20,
}
EN_WORD_RANGE = re.compile(r"Questions?\s+(\w+)\s*(?:to|-)\s*(\w+)", re.I)
EN_WORD_ONE = re.compile(r"Questions?\s+(\w+)", re.I)


def _num(tok: str):
    tok = tok.lower()
    if tok.isdigit():
        return int(tok)
    return WORD_NUM.get(tok)


def anchor_en(text: str):
    m = EN_RANGE.search(text)
    if m:
        return ("range", int(m.group(1)), int(m.group(2)))
    m = EN_ONE.search(text)
    if m:
        return ("one", int(m.group(1)))
    # "Questions nine to 11" / "Question one." — number may be spelled out
    m = EN_WORD_RANGE.search(text)
    if m:
        a, b = _num(m.group(1)), _num(m.group(2))
        if a and b:
            return ("range", a, b)
    m = EN_WORD_ONE.search(text)
    if m:
        a = _num(m.group(1))
        if a:
            return ("one", a)
    return None


def anchor_zh(text: str):
    m = ZH_RANGE.match(text)
    if m:
        return ("range", int(m.group(1)), int(m.group(2)))
    m = ZH_ONE.match(text)
    if m:
        return ("one", int(m.group(1)))
    return None


def check(sid: str, verbose: bool) -> list[str]:
    problems: list[str] = []
    dj = DATA / f"{sid}.json"
    tf = OUT / f"{sid}.txt"
    if not dj.exists() or not tf.exists():
        return [f"missing {dj.name if not dj.exists() else tf.name}"]

    segs = json.loads(dj.read_text(encoding="utf-8"))["segments"]
    lines = [ln for ln in tf.read_text(encoding="utf-8").splitlines() if ln.strip()]
    zh: dict[int, str] = {}
    for ln in lines:
        if "|" not in ln:
            problems.append(f"malformed line: {ln[:40]!r}")
            continue
        k, v = ln.split("|", 1)
        try:
            zh[int(k)] = v.strip()
        except ValueError:
            problems.append(f"bad index: {ln[:40]!r}")

    if len(zh) != len(segs):
        problems.append(f"count mismatch: {len(zh)} translations vs {len(segs)} cues")
    missing = [i for i in range(len(segs)) if not zh.get(i)]
    if missing:
        problems.append(f"empty/missing translations at {missing[:12]} ({len(missing)} total)")

    # adjacent duplicates are the signature of a merge-then-shift mistake
    dups = [i for i in range(1, len(segs)) if zh.get(i) and zh.get(i) == zh.get(i - 1)]
    if dups:
        problems.append(f"adjacent duplicate translations at {dups[:12]} ({len(dups)} total)")

    # question-number anchors must agree when both sides carry a number
    rows = []
    for i, s in enumerate(segs):
        ae, az = anchor_en(s["en"]), anchor_zh(zh.get(i, ""))
        if ae or az:
            rows.append((i, ae, az))
            if ae and az and ae != az:
                problems.append(
                    f"anchor mismatch at {i}: EN {ae} vs ZH {az} "
                    f"({s['en'][:40]!r} / {zh.get(i, '')[:24]!r})"
                )
    if verbose:
        for i, ae, az in rows:
            print(f"    {i:4} EN={ae} ZH={az}")

    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", nargs="*")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    ids = args.id or sorted(p.stem for p in OUT.glob("*.txt"))
    bad = 0
    for sid in ids:
        if args.verbose:
            print(f"[{sid}]")
        problems = check(sid, args.verbose)
        if problems:
            bad += 1
            print(f"[x] {sid}")
            for p in problems:
                print(f"      {p}")
        else:
            print(f"[ok] {sid}")
    print(f"\n{len(ids) - bad}/{len(ids)} set(s) aligned")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
