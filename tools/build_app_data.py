# -*- coding: utf-8 -*-
"""生成正式版 app 的数据包：app/data/papers.js / analysis.js / jingting.js。

用法: python tools/build_app_data.py
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, "data", "papers")
EXTRAS = os.path.join(ROOT, "data", "extras")
ANALYSIS = os.path.join(ROOT, "data", "analysis")
JINGTING = os.path.join(ROOT, "data", "jingting")
APP_DATA = os.path.join(ROOT, "app", "data")
APP_AUDIO = os.path.join(ROOT, "app", "audio")

sys.path.insert(0, os.path.join(ROOT, "tools"))
from build_jingting_data import build_sections  # noqa: E402
import build_analysis  # noqa: E402


def short_title(pid, title):
    m = re.match(r"^(\d{4})-(\d{2})-(\d+)$", pid)
    if m:
        return "%s年%d月 第%s套" % (m.group(1), int(m.group(2)), m.group(3))
    return title


def build_papers():
    out = []
    for fn in sorted(os.listdir(PAPERS)):
        if not fn.endswith(".json"):
            continue
        p = json.load(open(os.path.join(PAPERS, fn), encoding="utf-8"))
        pid = p["paper_id"]
        ex_path = os.path.join(EXTRAS, pid + ".json")
        ex = json.load(open(ex_path, encoding="utf-8")) if os.path.exists(ex_path) else {}
        p["translation"]["reference_en"] = ex.get("translation", {}).get("reference_en", "")
        p["writing"]["sample_essay"] = ex.get("writing", {}).get("sample_essay", "")
        p["writing"]["outline_points"] = ex.get("writing", {}).get("outline_points", [])
        if p.get("kind") != "writing_translation":
            has_mp3 = os.path.exists(os.path.join(APP_AUDIO, pid + ".mp3"))
            p["listening"]["audio"] = ("audio/%s.mp3" % pid) if has_mp3 else ""
            p["listening"]["has_audio"] = bool(has_mp3)
        out.append(p)
    dst = os.path.join(APP_DATA, "papers.js")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* 自动生成：python tools/build_app_data.py，请勿手改 */\n")
        f.write("window.CET6_PAPERS = ")
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print("papers:", len(out), os.path.getsize(dst), "bytes")
    return out


def build_jingting():
    sets = []
    for fn in sorted(os.listdir(JINGTING)):
        if not fn.endswith(".json"):
            continue
        pid = fn[:-5]
        if not os.path.exists(os.path.join(APP_AUDIO, pid + ".mp3")):
            continue
        d = json.load(open(os.path.join(JINGTING, fn), encoding="utf-8"))
        segs = [{"s": round(float(s.get("s", 0)), 2), "e": round(float(s.get("e", 0)), 2),
                 "en": (s.get("en") or "").strip(), "zh": (s.get("zh") or "").strip()}
                for s in d.get("segments", [])]
        title = d.get("title") or pid
        sets.append({"id": pid, "year": pid.split("-")[0], "short": short_title(pid, title), "title": title,
                     "audio": "audio/%s.mp3" % pid,
                     "duration": round(float(d.get("duration") or 0), 1),
                     "sections": build_sections(segs), "segments": segs})
    dst = os.path.join(APP_DATA, "jingting.js")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* 自动生成：python tools/build_app_data.py */\n")
        f.write("window.CET6_JINGTING = ")
        json.dump(sets, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print("jingting:", len(sets), "sets,", sum(len(s["segments"]) for s in sets), "segments,", os.path.getsize(dst), "bytes")
    return sets


if __name__ == "__main__":
    os.makedirs(APP_DATA, exist_ok=True)
    build_papers()
    build_jingting()
    problems = []
    out = build_analysis.build(build_analysis.all_pids(), problems)
    dst = os.path.join(APP_DATA, "analysis.js")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* 自动生成：python tools/build_app_data.py */\n")
        f.write("window.CET6_ANALYSIS = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    total = sum(len(v) for v in out.values())
    located = sum(1 for v in out.values() for e in v.values() if "blk" in e)
    print("analysis:", len(out), "papers,", total, "items,", located, "located,", len(problems), "problems")
