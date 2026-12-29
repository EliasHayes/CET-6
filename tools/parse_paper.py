"""Parse the listening section (questions 1-25) out of a question paper PDF.

Input : papers/<id>.pdf
Output: data/papers/<id>.json  {id, questions:[{n, section, stem, options{A-D}}]}

The printed paper lays options out in two columns, so naive reading order is
A, C, B, D; we slice each option by its "A)" / "B)" / "C)" / "D)" marker and
then sort by letter, which is layout independent.

Usage: python tools/parse_paper.py [--id 2025-06-1 ...]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPERS = ROOT / "papers"
OUT = ROOT / "data" / "papers"

OPT_LABEL = re.compile(r"(?<![A-Za-z])([A-D])\)\s*")
TAIL_CUT = re.compile(r"\s(?:Section\s+[ABC]\b.*|Directions\s*:.*|Questions?\s+\d+\s+to\s+\d+\b.*|Part\s+III\b.*)$")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def slice_listening(text: str) -> str:
    m1 = re.search(r"Part\s*II\b[^\n]*Listening", text) or re.search(r"Part\s*II\b", text)
    if not m1:
        raise ValueError("Part II not found")
    m2 = re.search(r"Part\s*III\b", text[m1.end():])
    seg = text[m1.start(): m1.end() + m2.start()] if m2 else text[m1.start():]
    return seg


def parse_options(block: str) -> tuple[str, dict[str, str], bool]:
    labels = list(OPT_LABEL.finditer(block))
    stem = norm(block[: labels[0].start()]) if labels else norm(block)
    opts: dict[str, str] = {}
    ok = True
    for k, m in enumerate(labels):
        end = labels[k + 1].start() if k + 1 < len(labels) else len(block)
        letter = m.group(1)
        txt = TAIL_CUT.sub("", norm(block[m.end(): end])).strip(" ;,")
        if letter in opts:          # duplicated marker (e.g. stray reference) -> keep the longer text
            if len(txt) > len(opts[letter]):
                opts[letter] = txt
            continue
        opts[letter] = txt
    if set(opts) != {"A", "B", "C", "D"} or any(not opts[x] for x in "ABCD"):
        ok = False
    return stem, opts, ok


def parse_paper(pdf_path: pathlib.Path, sid: str) -> dict:
    from pypdf import PdfReader

    text = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(pdf_path)).pages)
    seg = re.sub(r"\s+", " ", slice_listening(text))

    sec_marks = [(m.start(), m.group(1)) for m in re.finditer(r"Section\s+([ABC])\b", seg)]

    # start positions of "N." for N = 1..25, searched strictly in order
    starts: dict[int, int] = {}
    cursor = 0
    for n in range(1, 26):
        m = re.compile(rf"(?<![\d.]){n}\.\s+(?=[A-D]\)|[A-Z\u2018\u201c\"])").search(seg, cursor)
        if not m:
            raise ValueError(f"question {n} marker not found")
        starts[n] = m.start()
        cursor = m.end()

    questions, bad = [], []
    for n in range(1, 26):
        s = starts[n]
        e = starts[n + 1] if n < 25 else len(seg)
        block = seg[s:e]
        block = re.sub(rf"^\s*{n}\.\s+", "", block)
        # cut the trailing next-section directions ("Section B Directions: ... marked A), B), C), and D) ...")
        # before looking for option markers, otherwise that "D)" is mistaken for an option label
        cut = re.search(r"\s(?:Section\s+[ABC]\b|Directions\s*:|Questions?\s+\d+\s+to\s+\d+\b)", block)
        if cut:
            block = block[: cut.start()]
        stem, opts, ok = parse_options(block)
        # a stray "Questions X to Y are based on ..." sentence may precede the next marker
        opts = {k: re.sub(r"\s+Questions?\s+\d+\s+to\s+\d+.*$", "", v).strip() for k, v in opts.items()}
        if not ok:
            bad.append(n)
        section = "A"
        for pos, letter in sec_marks:
            if pos <= s:
                section = letter
        questions.append({"n": n, "section": section, "stem": stem, "options": {k: opts.get(k, "") for k in "ABCD"}})
    return {"id": sid, "pdf": f"papers/{sid}.pdf", "questions": questions, "bad": bad}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", nargs="*", help="set ids (default: every papers/*.pdf without -ans)")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    ids = args.id or sorted(p.stem for p in PAPERS.glob("*.pdf") if not p.stem.endswith("-ans"))
    failed = 0
    for sid in ids:
        pdf = PAPERS / f"{sid}.pdf"
        if not pdf.exists():
            print(f"[!] {sid}: missing {pdf.name}")
            continue
        try:
            data = parse_paper(pdf, sid)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"[x] {sid}: {exc}")
            continue
        (OUT / f"{sid}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        secs: dict[str, int] = {}
        for q in data["questions"]:
            secs[q["section"]] = secs.get(q["section"], 0) + 1
        status = "ok" if not data["bad"] else f"CHECK options of Q{data['bad']}"
        print(f"[ok] {sid}: 25 questions  sections={secs}  {status}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
