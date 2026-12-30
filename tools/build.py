"""Bundle data/*.json + audio/* into data/bundle.js so index.html works from file://.

Usage:  python tools/build.py
"""
from __future__ import annotations

import datetime as _dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
AUDIO = ROOT / "audio"

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from outline import build_outline  # noqa: E402


def human(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60:02d}:{sec % 60:02d}"


def main() -> int:
    sets = []
    problems = []
    for path in sorted(DATA.glob("*.json")):
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{path.name}: invalid JSON ({exc})")
            continue
        segs = [s for s in d.get("segments", []) if s.get("en") or s.get("zh")]
        if not segs:
            problems.append(f"{path.name}: no segments")
            continue
        segs.sort(key=lambda s: float(s["s"]))
        sid = d.get("id", path.stem)
        audio_rel = d.get("audio", f"audio/{sid}.mp3")
        audio_abs = ROOT / audio_rel
        if not audio_abs.exists():
            alt = AUDIO / f"{sid}.mp3"
            if alt.exists():
                audio_rel, audio_abs = f"audio/{sid}.mp3", alt
        if not audio_abs.exists():
            problems.append(f"{path.name}: missing audio -> {audio_rel}")
        last_e = max(float(s["e"]) for s in segs)
        duration = max(float(d.get("duration") or 0), last_e, 0.1)

        # optional: parsed listening questions + answer key + paper PDFs
        paper = None
        pj = DATA / "papers" / f"{sid}.json"
        if pj.exists():
            try:
                pd = json.loads(pj.read_text(encoding="utf-8"))
                qs = pd.get("questions") or []
                if qs:
                    paper = {"questions": qs, "answers": pd.get("answers") or {}}
            except Exception as exc:  # noqa: BLE001
                problems.append(f"papers/{pj.name}: invalid JSON ({exc})")
        pdf_rel = f"papers/{sid}.pdf"
        ans_rel = f"papers/{sid}-ans.pdf"

        outline = build_outline(segs)
        if outline is None:
            problems.append(f"{path.name}: outline not found (7 question blocks expected)")

        sets.append(
            {
                "id": d.get("id", path.stem),
                "title": d.get("title") or d.get("id") or path.stem,
                "audio": audio_rel,
                "duration": round(duration, 2),
                "hasAudio": audio_abs.exists(),
                "audioBytes": audio_abs.stat().st_size if audio_abs.exists() else 0,
                "source": d.get("source", "asr"),
                "hasZh": any(s.get("zh") for s in segs),
                "pdf": pdf_rel if (ROOT / pdf_rel).exists() else "",
                "ansPdf": ans_rel if (ROOT / ans_rel).exists() else "",
                "paper": paper,
                "outline": outline or [],
                "segments": [
                    {
                        "s": round(float(s["s"]), 2),
                        "e": round(float(s["e"]), 2),
                        "en": s.get("en", "").strip(),
                        "zh": (s.get("zh") or "").strip(),
                        "spk": (s.get("spk") or "").strip(),
                    }
                    for s in segs
                ],
            }
        )

    # newest exam sets first, demo/sample material last (stable two-pass sort)
    sets.sort(key=lambda i: i["id"], reverse=True)
    sets.sort(key=lambda i: 1 if i["id"].lower().startswith(("demo", "sample")) else 0)

    bundle = {
        "version": 1,
        "generated": _dt.datetime.now().isoformat(timespec="seconds"),
        "sets": sets,
    }
    out = DATA / "bundle.js"
    out.write_text("window.CET6_DATA = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

    print(f"{'id':<14}{'cues':>5}{'zh':>4}{'时长':>10}  {'音频':<8}{'题/答':<7}title")
    for s in sets:
        zh = sum(1 for x in s["segments"] if x["zh"])
        mb = s["audioBytes"] / 1048576
        paper = s.get("paper")
        qa = f"{len(paper['questions'])}/{len(paper['answers'])}" if paper else "-"
        print(f"{s['id']:<14}{len(s['segments']):>5}{zh:>4}{human(s['duration']):>10}  {('%.1f MB' % mb) if s['hasAudio'] else '缺失':<8}{qa:<7}{s['title']}")
    print(f"\n[ok] bundle -> {out.relative_to(ROOT)}  ({out.stat().st_size / 1024:.0f} KB, {len(sets)} 套)")
    for p in problems:
        print(f"[!] {p}")
    if not sets:
        print("[!] data/ 为空：先运行 tools/transcribe.py 生成一套数据")
    return 0


if __name__ == "__main__":
    sys.exit(main())
