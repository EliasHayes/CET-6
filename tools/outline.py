"""Derive the per-set listening outline (Section A/B/C -> passage -> first cue index).

CET-6 listening always has the same shape:
    Section A  2 conversations (Q1-4, Q5-8)
    Section B  2 passages      (Q9-11, Q12-15)
    Section C  3 recordings    (Q16-18, Q19-21, Q22-25)

The ASR transcript is noisy: "Conversation one." may be missing, merged into the
next sentence, or split across cues, and question numbers are sometimes spelled
out or dropped.  So the outline is derived structurally:

1. Question blocks are runs of cues starting with "Question(s)" (gaps <= 3 cues
   are merged, because a question is sometimes split over two cues).  Every set
   in the corpus yields exactly 7 runs.
2. A block ends after its expected number of question items (4/4/3/4/3/3/4),
   stopping early at the next marker / directions / "Questions" announcement.
3. A passage starts at the first passage marker (Conversation/Passage/Recording)
   after the previous block, else right after the section directions, else at
   the first cue that is not a leftover question fragment.

Usage (from tools/build.py):  from outline import build_outline
"""
from __future__ import annotations

import re

QSTART = re.compile(r"^questions?\b", re.I)
Q_ITEM = re.compile(r"(question\s*(?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten)\b|^\d{1,2}\b)", re.I)
MARK = re.compile(r"^(conversation|passage|recording|lecture|talk)\b", re.I)
DIR = re.compile(
    r"^(college\b|part\s+(2|two|ii)\b|section\b|in this section\b|this section\b|directions\b"
    r"|the recordings? will be played\b|after you hear a question\b|then mark the corresponding\b)",
    re.I,
)
FRAG = re.compile(
    r"^(one|two|three|four|five|six|seven|eight|nine|ten|record|recording|conversation|passage"
    r"|lecture|talk|section|directions)[\.,]?$",
    re.I,
)
FRAG_MARK = re.compile(r"^(recordings?|conversations?|passages?)\s+(too|two|one|three)\b", re.I)

SECTIONS = {"A": "Section A · 长对话", "B": "Section B · 短文", "C": "Section C · 讲座/讲话"}
SPEC = [
    ("A", 1, 1, 4, "对话 1"), ("A", 2, 5, 8, "对话 2"),
    ("B", 1, 9, 11, "短文 1"), ("B", 2, 12, 15, "短文 2"),
    ("C", 1, 16, 18, "讲座 1"), ("C", 2, 19, 21, "讲座 2"), ("C", 3, 22, 25, "讲座 3"),
]


def _clean(t: str) -> str:
    return re.sub(r"^[\s•·\-–—*\.]+", "", t).strip()


def _is_dir(t: str) -> bool:
    return bool(DIR.match(_clean(t)))


def _is_marker(t: str) -> bool:
    return bool(MARK.match(_clean(t)))


def _is_frag(t: str) -> bool:
    t = t.strip()
    return bool(FRAG.match(t)) or bool(FRAG_MARK.match(t))


ANNOUNCE = re.compile(
    r"^questions?\s+(?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten)"
    r"\s*(?:to|-|–|—)\s*(?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten)\b",
    re.I,
)


def _item_like(t: str) -> bool:
    t = t.strip()
    if ANNOUNCE.match(t):
        # "Questions 19 to 21 are based on ..." is the announcement, not a question,
        # unless the same cue also carries the spoken question ("... question 19 what ...")
        rest = ANNOUNCE.sub("", t, count=1)
        return bool(re.search(r"question\s*\d", rest, re.I))
    if QSTART.match(t):
        return bool(re.search(r"question\s*\d", t, re.I)) or t.rstrip().endswith("?")
    if Q_ITEM.search(t):
        return True
    return t.rstrip().endswith("?")


def build_outline(segments: list[dict]) -> list[dict] | None:
    """Return [{"sec": "A", "title": "Section A · 长对话", "start": int,
    "items": [{"label": "对话 1", "q": [1, 4], "seg": int}]}, ...] or None."""
    texts = [str(s.get("en") or "") for s in segments]
    starts = [i for i, t in enumerate(texts) if QSTART.match(t.strip())]
    runs: list[list[int]] = []
    for i in starts:
        if runs and i - runs[-1][-1] <= 3:
            runs[-1].append(i)
        else:
            runs.append([i])
    if len(runs) != 7:
        return None

    block_end: list[int] = []
    for k, (_sec, _n, qa, qb, _label) in enumerate(SPEC):
        need = qb - qa + 1
        got = 0
        end = runs[k][-1]
        i = runs[k][0]
        while i < len(texts) and got < need:
            t = texts[i].strip()
            if i > runs[k][0] and (QSTART.match(t) or _is_marker(t) or _is_dir(t)):
                break
            if _item_like(t):
                got += 1
                end = i
            i += 1
        block_end.append(end)

    passages: list[dict] = []
    prev_end = -1
    for k, (sec, _n, qa, qb, label) in enumerate(SPEC):
        ws, we = prev_end + 1, runs[k][0] - 1
        dirs = [i for i in range(ws, we + 1) if _is_dir(texts[i])]
        markers = [i for i in range(ws, we + 1) if _is_marker(texts[i])]
        start = None
        if markers:
            start = markers[0]
        elif dirs:
            start = min(dirs[-1] + 1, we + 1)
        else:
            for i in range(ws, we + 1):
                t = texts[i].strip()
                if not t or _is_frag(t) or Q_ITEM.search(t):
                    continue
                start = i
                break
            if start is None:
                start = min(ws, we + 1)
        passages.append({
            "sec": sec, "label": label, "q": [qa, qb], "seg": start,
            "sec_seg": dirs[0] if dirs else None,
        })
        prev_end = block_end[k]

    # group into sections (A/B/C) preserving order
    out: list[dict] = []
    for p in passages:
        if not out or out[-1]["sec"] != p["sec"]:
            out.append({
                "sec": p["sec"], "title": SECTIONS[p["sec"]],
                "start": p["sec_seg"] if p["sec_seg"] is not None else p["seg"],
                "items": [],
            })
        out[-1]["items"].append({"label": p["label"], "q": p["q"], "seg": p["seg"]})
    # fill missing section start with first passage start
    for sec in out:
        if sec["start"] is None:
            sec["start"] = sec["items"][0]["seg"]
    return out


if __name__ == "__main__":
    import json
    import pathlib
    import sys

    root = pathlib.Path(__file__).resolve().parent.parent
    ok = bad = 0
    for p in sorted((root / "data").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        segs = d.get("segments") or []
        ol = build_outline(segs)
        if not ol:
            bad += 1
            print(f"[FAIL] {p.stem}: 7 question blocks not found")
            continue
        ok += 1
        parts = []
        for sec in ol:
            for it in sec["items"]:
                t = segs[it["seg"]]["en"].strip().replace("\n", " ")[:26] if it["seg"] < len(segs) else ""
                parts.append(f"{sec['sec']}{it['label'][-1]}@{it['seg']}:{t}")
        print(f"{p.stem} | " + " ; ".join(parts))
    print(f"\nok={ok} bad={bad}")
    sys.exit(0 if bad == 0 else 1)
