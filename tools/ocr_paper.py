"""OCR-based listening-question parser for scanned question papers.

Most 2019-2023 papers are image-only PDFs, so tools/parse_paper.py (which reads the
text layer) cannot see them. This script OCRs each page with RapidOCR, caches the raw
text under logs/ocr_paper/<id>.txt, then feeds it through the same slicing logic as
parse_paper.py.

Usage:
    python tools/ocr_paper.py                    # every paper that has no text layer
    python tools/ocr_paper.py --id 2019-06-1     # one set (force redo)
    python tools/ocr_paper.py --jobs 3           # parallel sets
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import json
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPERS = ROOT / "papers"
OUT = ROOT / "data" / "papers"
LOGS = ROOT / "logs" / "ocr_paper"

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from parse_paper import parse_options  # noqa: E402

# OCR of a scanned page loses the spaces after "1." and before "A)", and reads
# full-width punctuation; normalise before slicing.
OPT_FIX = re.compile(r"(?<![A-Za-z])([A-D])\s*[)）]\s*")
NUM_FIX = re.compile(r"(?<![\d.])(\d{1,2})\s*[.．]\s*(?=[A-Za-z\u2018\u201c\"])")
OCR_DIGIT_MAP = str.maketrans({"l": "1", "I": "1", "o": "0", "O": "0", "S": "5", "B": "8"})

# Some printings mark options "A." instead of "A)", and OCR turns that dot into a comma
# or drops the space after it ("A.Active consumption.").
OPT_DOT = re.compile(r"(?<![A-Za-z.])([A-D])\s*[.,]\s*(?=[A-Z])")
# OCR reads "11." as "1l." / "ll." and doubles the dot as "3..".
NUM_LETTER = re.compile(r"(?<![\dA-Za-z])([0-9lIoO]{1,2})\s*\.+\s*(?=[A-D]\s*[.),])")
NUM_DOTDOT = re.compile(r"(?<![\d.])(\d{1,2})\s*\.{2,}\s*")


def _fix_qnum(m: re.Match) -> str:
    raw = m.group(1).translate(OCR_DIGIT_MAP)
    return f"{raw}. " if raw.isdigit() else m.group(0)


def normalise(text: str) -> str:
    text = text.replace("\u3000", " ")
    # question numbers first: "1l." -> "11.", "3.." -> "3."
    text = NUM_DOTDOT.sub(lambda m: f"{m.group(1)}. ", text)
    text = NUM_LETTER.sub(_fix_qnum, text)
    # option markers: "A)" / "A）" / "A." -> "A) "
    text = OPT_FIX.sub(lambda m: f"{m.group(1)}) ", text)
    text = OPT_DOT.sub(lambda m: f"{m.group(1)}) ", text)
    text = NUM_FIX.sub(lambda m: f"{m.group(1)}. ", text)
    # OCR glues "8.A)" / "1.What" together; restore the missing space
    text = re.sub(r"(\d)([A-D]\))", r"\1 \2", text)
    text = re.sub(r"([A-D]\))([A-Za-z])", r"\1 \2", text)
    return text

LISTENING = re.compile(r"Listening\s*Comprehension", re.I)
READING = re.compile(r"Reading\s*Comprehension", re.I)
PART_MARK = re.compile(r"Part\s*[I1lVv]+", re.I)


def slice_listening_ocr(text: str) -> str:
    """Return the listening section of an OCR'd paper.

    parse_paper.slice_listening expects "Part II" and "Listening" on one line, which
    OCR frequently breaks (and it often misreads "Part II" as "Part I"). Worse, many
    of these PDFs append a full answer key that repeats Part I-IV, so a naive
    "Part II" search lands in the key instead of the paper. Anchor on the first
    "Listening Comprehension" heading and stop at the following reading section.
    """
    start = None
    for m in LISTENING.finditer(text):
        start = m.start()
        break
    if start is None:
        raise ValueError("Listening Comprehension heading not found")
    # include the "Part ..." line just above the heading, when present
    head = text.rfind("\n", 0, start)
    window = text[max(0, start - 60):start]
    pm = None
    for m in PART_MARK.finditer(window):
        pm = m
    if pm:
        start = max(0, start - 60) + pm.start()

    end = len(text)
    m = READING.search(text, start + 20)
    if m:
        end = m.start()
    else:
        m = re.compile(r"Part\s*(?:III|IV|IlI|1II)\b", re.I).search(text, start + 20)
        if m:
            end = m.start()
    return text[start:end]


def ocr_pdf(pdf: pathlib.Path, cache: pathlib.Path, force: bool) -> str:
    if cache.exists() and not force:
        return cache.read_text(encoding="utf-8")
    from pypdf import PdfReader
    from rapidocr_onnxruntime import RapidOCR
    from PIL import Image
    import numpy as np

    reader = PdfReader(str(pdf))
    ocr = RapidOCR()
    chunks = []
    for pi, page in enumerate(reader.pages):
        parts = []
        for im in page.images:
            try:
                img = Image.open(io.BytesIO(im.data)).convert("RGB")
                res, _ = ocr(np.array(img))
                if res:
                    parts.append("\n".join(x[1] for x in res))
            except Exception:  # noqa: BLE001
                continue
        chunks.append(f"\n<<<PAGE {pi + 1}>>>\n" + "\n".join(parts))
    text = "".join(chunks)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(text, encoding="utf-8")
    return text


def parse_ocr_text(text: str, sid: str) -> dict:
    text = normalise(text)
    seg = re.sub(r"\s+", " ", slice_listening_ocr(text))
    sec_marks = [(m.start(), m.group(1)) for m in re.finditer(r"Section\s+([ABC])\b", seg)]

    starts: dict[int, int] = {}
    cursor = 0
    for n in range(1, 26):
        m = re.compile(rf"(?<![\d.]){n}\.\s+(?=[A-D]\)|[A-Za-z\u2018\u201c\"])").search(seg, cursor)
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
        cut = re.search(r"\s(?:Section\s+[ABC]\b|Directions\s*:|Questions?\s+\d+\s+to\s+\d+\b)", block)
        if cut:
            block = block[: cut.start()]
        stem, opts, ok = parse_options(block)
        opts = {k: re.sub(r"\s+Questions?\s+\d+\s+to\s+\d+.*$", "", v).strip() for k, v in opts.items()}
        if not ok:
            bad.append(n)
        section = "A"
        for pos, letter in sec_marks:
            if pos <= s:
                section = letter
        questions.append({"n": n, "section": section, "stem": stem,
                          "options": {k: opts.get(k, "") for k in "ABCD"}})
    return {"id": sid, "pdf": f"papers/{sid}.pdf", "questions": questions, "bad": bad,
            "parsedFrom": "ocr"}


def has_text_layer(pdf: pathlib.Path) -> bool:
    from pypdf import PdfReader
    try:
        r = PdfReader(str(pdf))
        return sum(len(p.extract_text() or "") for p in r.pages[:4]) > 200
    except Exception:  # noqa: BLE001
        return False


def run_one(task: tuple[str, bool]) -> tuple[str, str]:
    sid, force = task
    pdf = PAPERS / f"{sid}.pdf"
    if not pdf.exists():
        return sid, "missing pdf"
    t0 = time.time()
    try:
        text = ocr_pdf(pdf, LOGS / f"{sid}.txt", force)
        data = parse_ocr_text(text, sid)
    except Exception as exc:  # noqa: BLE001
        return sid, f"FAILED: {exc}"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{sid}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    secs: dict[str, int] = {}
    for q in data["questions"]:
        secs[q["section"]] = secs.get(q["section"], 0) + 1
    status = "ok" if not data["bad"] else f"CHECK options of Q{data['bad']}"
    return sid, f"25 questions  sections={secs}  {status}  ({time.time() - t0:.0f}s)"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", nargs="*", help="set ids (default: every paper without a text layer)")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--force", action="store_true", help="re-OCR even if a cache exists")
    args = ap.parse_args()

    if args.id:
        ids = args.id
    else:
        ids = []
        for p in sorted(PAPERS.glob("*.pdf")):
            if p.stem.endswith("-ans"):
                continue
            if not has_text_layer(p):
                ids.append(p.stem)
    if not ids:
        print("nothing to do (every paper has a text layer)")
        return 0

    print(f"[*] OCR-parsing {len(ids)} scanned paper(s): {', '.join(ids)}", flush=True)
    tasks = [(sid, args.force or bool(args.id)) for sid in ids]
    failed = 0
    if args.jobs <= 1:
        results = map(run_one, tasks)
    else:
        ex = cf.ThreadPoolExecutor(max_workers=args.jobs)
        results = ex.map(run_one, tasks)
    for sid, msg in results:
        if msg.startswith("FAILED") or msg == "missing pdf":
            failed += 1
            print(f"[x] {sid}: {msg}", flush=True)
        else:
            print(f"[ok] {sid}: {msg}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
