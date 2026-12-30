# -*- coding: utf-8 -*-
"""把 data/papers/*.json + data/demo_extras.json 合并生成 demo/data/papers.js。

用法: python tools/build_demo_data.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, "data", "papers")
EXTRAS = os.path.join(ROOT, "data", "demo_extras.json")
OUT = os.path.join(ROOT, "demo", "data", "papers.js")

AUDIO = {
    "2024-06-1": "audio/cet6_2024_06_1.mp3",
    "2024-12-1": "audio/cet6_2024_12_1.mp3",
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    extras = json.load(open(EXTRAS, encoding="utf-8"))
    out = []
    for fn in sorted(os.listdir(PAPERS)):
        if not fn.endswith(".json"):
            continue
        p = json.load(open(os.path.join(PAPERS, fn), encoding="utf-8"))
        pid = p["paper_id"]
        ex = extras.get(pid, {})
        p["translation"]["reference_en"] = ex.get("translation", {}).get("reference_en", "")
        p["writing"]["sample_essay"] = ex.get("writing", {}).get("sample_essay", "")
        p["writing"]["outline_points"] = ex.get("writing", {}).get("outline_points", [])
        p["listening"]["audio"] = AUDIO.get(pid, "")
        p["listening"]["has_audio"] = bool(AUDIO.get(pid))
        out.append(p)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("/* 自动生成：python tools/build_demo_data.py，请勿手改 */\n")
        f.write("window.CET6_PAPERS = ")
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes), papers={[p['paper_id'] for p in out]}")


if __name__ == "__main__":
    main()
