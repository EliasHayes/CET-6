"""Extract the 25 listening answer letters from the scanned answer PDF via OCR.

papers/<id>-ans.pdf is mostly scanned (image-only); we OCR each page with
RapidOCR, cache the raw text under logs/ocr/<id>.txt, then read each
explanation block ("...由此可知，B项与对话内容相符。") to recover the key
for questions 1-25 and merge it into data/papers/<id>.json.

Usage:
    python tools/ocr_answers.py                 # all sets that need answers
    python tools/ocr_answers.py --id 2025-06-1  # one set (force redo)
    python tools/ocr_answers.py --jobs 3        # parallel sets
"""
from __future__ import annotations

import argparse
import io
import json
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPERS = ROOT / "papers"
DATA_PAPERS = ROOT / "data" / "papers"
LOGS = ROOT / "logs" / "ocr"

BLOCK_START = re.compile(r"(?m)^\s*(\d{1,2})\.\s*(?=[A-Z\u2018\u201c\"])")
ANS_PATTERNS = [
    re.compile(r"故\s*([A-D])\s*项(?:与[^。\n]{0,18}(?:相符|一致)|正确|为正确)"),
    re.compile(r"([A-D])\s*项[^。\n]{0,12}(?:相符|一致|吻合|为正确答案|是正确答案|正确)"),
    re.compile(r"选项\s*([A-D])[^。]{0,100}?(?:故为正确选项|为正确答案|是正确答案|正确选项)"),
    re.compile(r"选项\s*([A-D])\s*(?:是)?正确(?![选项])"),
    re.compile(r"(?:故选|应选|故本题选|正确答案|答案)\s*[为是选]?\s*[:：]?\s*([A-D])\b"),
    re.compile(r"[【\[（(]?\s*答案\s*[】\]）)]?\s*[:：]?\s*([A-D])\b"),
]
# OCR often reads a leading "10." as "1o." / "l0." and "11." as "ll." / "l1."
NUM_FIX = re.compile(r"(?m)^(\s*)([0-9lIoO]{1,2})\.(?=\s*[A-Z\u2018\u201c\"])")
DIGIT_MAP = str.maketrans({"l": "1", "I": "1", "o": "0", "O": "0"})


def fix_numbering(text: str) -> str:
    def repl(m: re.Match) -> str:
        fixed = m.group(2).translate(DIGIT_MAP)
        return f"{m.group(1)}{fixed}." if fixed.isdigit() else m.group(0)
    return NUM_FIX.sub(repl, text)


def ocr_page(ocr, page) -> str:
    from PIL import Image
    import numpy as np

    txt = (page.extract_text() or "").strip()
    if len(txt) >= 60:
        return txt
    parts = []
    try:
        for im in page.images:
            img = Image.open(io.BytesIO(im.data)).convert("RGB")
            res, _ = ocr(np.array(img))
            if res:
                parts.append("\n".join(x[1] for x in res))
    except Exception:  # noqa: BLE001
        pass
    return "\n".join(parts)


def ocr_pdf(pdf: pathlib.Path, cache: pathlib.Path, force: bool) -> str:
    if cache.exists() and not force:
        return cache.read_text(encoding="utf-8")
    from pypdf import PdfReader
    from rapidocr_onnxruntime import RapidOCR

    reader = PdfReader(str(pdf))
    ocr = RapidOCR()
    out = []
    for pi, page in enumerate(reader.pages):
        out.append(f"\n<<<PAGE {pi + 1}>>>\n" + ocr_page(ocr, page))
    text = "".join(out)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(text, encoding="utf-8")
    return text


def parse_answers(text: str) -> dict[int, str]:
    # keep only the listening part: from "Part II" to "Part III" (if findable)
    text = fix_numbering(text)
    m1 = re.search(r"Part\s*II\b(?!I)", text)
    start = m1.start() if m1 else 0
    m2 = re.search(r"Part\s*III\b", text[start + 10:])
    end = start + 10 + m2.start() if m2 else len(text)
    body = text[start:end]
    marks = [(m.start(), int(m.group(1))) for m in BLOCK_START.finditer(body)]
    answers = collect_answers(body, marks)
    if len(answers) < 20:
        # some book layouts place the listening part outside "Part II ... Part III"
        full = collect_answers(text, [(m.start(), int(m.group(1))) for m in BLOCK_START.finditer(text)])
        if len(full) > len(answers):
            answers = full
    return dict(sorted(answers.items()))


def collect_answers(body: str, marks: list[tuple[int, int]]) -> dict[int, str]:
    answers: dict[int, str] = {}
    for idx, (pos, num) in enumerate(marks):
        if not 1 <= num <= 25 or num in answers:
            continue
        # block ends at the next larger question number (skipping stray list items)
        nxt = len(body)
        for p2, n2 in marks[idx + 1:]:
            if n2 > num:
                nxt = p2
                break
        block = body[pos:nxt]
        for pat in ANS_PATTERNS:
            m = pat.search(block)
            if m:
                answers[num] = m.group(1)
                break
    return answers


def run_set(sid: str, force: bool) -> tuple[str, str]:
    pdf = PAPERS / f"{sid}-ans.pdf"
    if not pdf.exists():
        return sid, "no answer pdf"
    t0 = time.time()
    cache = LOGS / f"{sid}.txt"
    text = ocr_pdf(pdf, cache, force)
    ans = parse_answers(text)
    target = DATA_PAPERS / f"{sid}.json"
    if target.exists():
        data = json.loads(target.read_text(encoding="utf-8"))
    else:
        data = {"id": sid, "questions": []}
    data["answers"] = {str(k): v for k, v in ans.items()}
    data["answersFrom"] = "ocr-ans-pdf"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    missing = [n for n in range(1, 26) if n not in ans]
    key = " ".join(f"{n}{ans[n]}" for n in sorted(ans))
    msg = f"{len(ans)}/25 in {time.time() - t0:.0f}s  missing={missing}  key: {key}"
    return sid, msg


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", nargs="*", help="set ids (default: all papers/*-ans.pdf)")
    ap.add_argument("--force", action="store_true", help="ignore cached OCR text")
    ap.add_argument("--jobs", type=int, default=1)
    args = ap.parse_args()

    ids = args.id or sorted(p.name[:-8] for p in PAPERS.glob("*-ans.pdf"))
    if args.jobs <= 1:
        for sid in ids:
            sid, msg = run_set(sid, args.force)
            print(f"[{sid}] {msg}", flush=True)
    else:
        import concurrent.futures as cf
        with cf.ProcessPoolExecutor(max_workers=args.jobs) as ex:
            futs = {ex.submit(run_set, sid, args.force): sid for sid in ids}
            for fut in cf.as_completed(futs):
                sid, msg = fut.result()
                print(f"[{sid}] {msg}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
