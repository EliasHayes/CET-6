"""OCR scanned CET-6 PDFs (papers and answer books) into data/raw/.

Reuses WorkBuddy's cached OCR text where usable; for the rest runs RapidOCR over
PDF pages rendered with PyMuPDF. Sequential single-process (one RapidOCR instance)
so it is safe to run in the background.

Outputs:
  data/raw/<key>_paper.txt   question paper text (text layer or OCR)
  data/raw/<key>_ans.txt     answer book OCR text
<key> is <paper_id>, or <year>-<month>-2-3 for merged PDFs.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
META = os.path.join(ROOT, "data", "meta", "sets.json")


def page_marker(i: int) -> str:
    return f"\n===== PAGE {i} =====\n"


def text_layer_pdf(pdf: str) -> str:
    import pymupdf

    doc = pymupdf.open(pdf)
    out = []
    for i, pg in enumerate(doc, 1):
        out.append(page_marker(i) + pg.get_text())
    doc.close()
    return "".join(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(RAW, exist_ok=True)
    sets = json.load(open(META, encoding="utf-8"))
    tasks = []
    seen = set()
    for s in sets:
        key = f"{s['year']}-{s['month']:02d}-2-3" if s["merged"] else s["paper_id"]
        if key in seen:
            continue
        seen.add(key)
        out_paper = os.path.join(RAW, key + "_paper.txt")
        if not os.path.exists(out_paper):
            if s["paper_text_chars"] >= 10000:
                with open(out_paper, "w", encoding="utf-8") as f:
                    f.write(text_layer_pdf(s["paper_pdf"]))
                print("text-layer", key)
            elif s["wb_ocr_paper"]:
                shutil.copyfile(s["wb_ocr_paper"], out_paper)
                print("copy-wb-paper", key)
            elif s["paper_pdf"]:
                tasks.append((s["paper_pdf"], out_paper, key + " paper"))
        out_ans = os.path.join(RAW, key + "_ans.txt")
        if not os.path.exists(out_ans):
            if s["wb_ocr_ans"]:
                shutil.copyfile(s["wb_ocr_ans"], out_ans)
                print("copy-wb-ans", key)
            elif s["ans_pdf"]:
                tasks.append((s["ans_pdf"], out_ans, key + " ans"))

    print("OCR tasks:", len(tasks), flush=True)
    if not tasks:
        return
    import numpy as np
    import pymupdf
    from rapidocr_onnxruntime import RapidOCR

    ocr = RapidOCR()
    for pdf, out_path, label in tasks:
        t0 = time.time()
        doc = pymupdf.open(pdf)
        parts = []
        for i, pg in enumerate(doc, 1):
            txt = (pg.get_text() or "").strip()
            if len(txt) >= 400:
                body = txt
            else:
                pix = pg.get_pixmap(dpi=200)
                img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                if pix.n == 4:
                    img = img[:, :, :3]
                res, _ = ocr(img)
                body = "\n".join(r[1] for r in (res or []))
            parts.append(page_marker(i) + body)
        doc.close()
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("".join(parts))
        print("done", label, round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()
