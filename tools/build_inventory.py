"""Build the master set list (52 sets) with source file paths and data availability.

Output: data/meta/sets.json
"""
from __future__ import annotations

import json
import os
import re
import sys

import pymupdf

SRC = r"C:\Users\huang\Desktop\Folder\英语六级"
WB = r"C:\Users\huang\WorkBuddy\2026-12-29-14-15-24\CET6-Listening"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "meta", "sets.json")

sys.stdout.reconfigure(encoding="utf-8")


def text_layer_len(pdf: str) -> int:
    try:
        doc = pymupdf.open(pdf)
        n = sum(len(pg.get_text().strip()) for pg in doc)
        doc.close()
        return n
    except Exception:
        return -1


def main() -> None:
    sets = []
    for year_dir in sorted(os.listdir(SRC)):
        ydir = os.path.join(SRC, year_dir)
        if not os.path.isdir(ydir):
            continue
        names = sorted({re.sub(r"(_ans)?\.(pdf|mp3)$", "", f) for f in os.listdir(ydir)})
        for n in names:
            m = re.match(r"cet6_(\d{4})_(\d{2})_(\d+)(?:-(\d+))?$", n)
            if not m:
                continue
            year, month, s1, s2 = m.groups()
            for s in ([s1, s2] if s2 else [s1]):
                pid = f"{year}-{month}-{s}"
                paper_pdf = os.path.join(ydir, n + ".pdf")
                ans_pdf = os.path.join(ydir, n + "_ans.pdf")
                mp3 = os.path.join(ydir, n + ".mp3")
                wb_ocr_paper = os.path.join(WB, "logs", "ocr_paper", pid + ".txt")
                wb_ocr_ans = os.path.join(WB, "logs", "ocr", pid + ".txt")
                wb_jt = os.path.join(WB, "data", pid + ".json")
                wb_paper = os.path.join(WB, "data", "papers", pid + ".json")
                sets.append(
                    {
                        "paper_id": pid,
                        "year": int(year),
                        "month": int(month),
                        "set": int(s),
                        "src_name": n,
                        "merged": bool(s2),
                        "paper_pdf": paper_pdf if os.path.exists(paper_pdf) else "",
                        "ans_pdf": ans_pdf if os.path.exists(ans_pdf) else "",
                        "mp3": mp3 if os.path.exists(mp3) else "",
                        "paper_text_chars": text_layer_len(paper_pdf) if os.path.exists(paper_pdf) else 0,
                        "wb_ocr_paper": wb_ocr_paper if os.path.exists(wb_ocr_paper) and os.path.getsize(wb_ocr_paper) > 3000 else "",
                        "wb_ocr_ans": wb_ocr_ans if os.path.exists(wb_ocr_ans) else "",
                        "wb_jingting": os.path.exists(wb_jt),
                        "wb_paper": os.path.exists(wb_paper),
                    }
                )
    sets.sort(key=lambda x: (x["year"], x["month"], x["set"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(sets, f, ensure_ascii=False, indent=1)
    print("sets:", len(sets))
    for s in sets:
        print(
            s["paper_id"],
            "text", s["paper_text_chars"],
            "ocrPap", bool(s["wb_ocr_paper"]),
            "ocrAns", bool(s["wb_ocr_ans"]),
            "jt", s["wb_jingting"],
            "mp3", bool(s["mp3"]),
        )


if __name__ == "__main__":
    main()
