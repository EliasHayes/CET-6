"""Align a clean written transcript to ASR word timestamps.

The ASR provides a word-level timeline of *what was heard*; the transcript
provides the *authoritative* text (punctuation, wording, translation).
We align the two token streams with difflib and interpolate timestamps for
tokens the ASR misheard or dropped.

Public API:
    align_transcript(asr_words, transcript_text, split="auto") -> list[dict]
    asr_words: [{"s": float, "e": float, "w": str}, ...]
"""
from __future__ import annotations

import difflib
import re

ABBREV = {
    "mr.", "mrs.", "ms.", "dr.", "prof.", "st.", "jr.", "sr.", "vs.",
    "etc.", "e.g.", "i.e.", "a.m.", "p.m.", "u.s.", "u.k.", "no.",
}
SENT_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'\u2018\u201c])")
# speaker prefix: "[W] text", "[Man] text", "W: text", "M：text"  -> badge only, never spoken
SPK_PREFIX = re.compile(r"^\s*(?:\[([A-Za-z]{1,9})\]|([A-Za-z]|Man|Woman)\s*[:：])\s*")


def norm_token(tok: str) -> str:
    return re.sub(r"[^a-z0-9']", "", tok.lower())


def tokenize(text: str) -> list[str]:
    return [t for t in (norm_token(w) for w in text.split()) if t]


def split_sentences(text: str) -> list[str]:
    """One sentence per line; fall back to punctuation splitting for prose."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) >= 3:
        out: list[str] = []
        for ln in lines:
            # some transcripts wrap a long sentence onto several lines
            if out and not re.search(r"[.!?:\u201d\"]$", out[-1]) and ln[:1].islower():
                out[-1] = out[-1] + " " + ln
            else:
                out.append(ln)
        return out
    return [s.strip() for s in SENT_END.split(re.sub(r"\s+", " ", text.strip())) if s.strip()]


def parse_transcript(text: str) -> list[dict]:
    """Lines may carry a speaker prefix ([W] / W:) and a translation (TAB or ' || ')."""
    segs = []
    for sent in split_sentences(text):
        en, zh = sent, ""
        for sep in ("\t", " || ", "||"):
            if sep in sent:
                en, zh = sent.split(sep, 1)
                break
        en, zh = en.strip(), zh.strip()
        spk = ""
        m = SPK_PREFIX.match(en)
        if m:
            spk = (m.group(1) or m.group(2) or "").strip()
            en = en[m.end():].strip()
        if en:
            segs.append({"en": en, "zh": zh, "spk": spk})
    return segs


def align_transcript(asr_words: list[dict], transcript_text: str) -> list[dict]:
    sentences = parse_transcript(transcript_text)
    if not sentences:
        raise ValueError("transcript is empty")

    # flattened transcript tokens -> owning sentence index
    t_tokens: list[str] = []
    t_owner: list[int] = []
    for si, seg in enumerate(sentences):
        toks = tokenize(seg["en"])
        if not toks:  # sentence without latin words (e.g. pure Chinese) -> keep time-less
            continue
        t_tokens.extend(toks)
        t_owner.extend([si] * len(toks))

    a_tokens = [norm_token(w["w"]) for w in asr_words]
    pairs = [(i, t) for i, t in enumerate(a_tokens) if t]
    a_tokens = [t for _, t in pairs]
    a_words = [asr_words[i] for i, _ in pairs]

    mapping: list[tuple[float, float] | None] = [None] * len(t_tokens)
    sm = difflib.SequenceMatcher(None, t_tokens, a_tokens, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                w = a_words[j1 + k]
                mapping[i1 + k] = (w["s"], w["e"])
        elif tag == "replace" and j2 > j1:
            t0, t1 = a_words[j1]["s"], a_words[j2 - 1]["e"]
            n = max(i2 - i1, 1)
            span = max(t1 - t0, 0.05)
            for k in range(i2 - i1):
                mapping[i1 + k] = (t0 + span * k / n, t0 + span * (k + 1) / n)
        # 'delete' (transcript token absent from ASR) stays None; 'insert' ignored

    # fill None runs by interpolating between neighbouring anchors
    total = len(mapping)
    i = 0
    while i < total:
        if mapping[i] is not None:
            i += 1
            continue
        j = i
        while j < total and mapping[j] is None:
            j += 1
        left = mapping[i - 1][1] if i > 0 else None
        right = mapping[j][0] if j < total else None
        n = j - i
        if left is None and right is None:
            lo, hi = 0.0, 0.4 * n
        elif left is None:
            lo, hi = max(0.0, right - 0.4 * n), right
        elif right is None:
            lo, hi = left, left + 0.4 * n
        else:
            lo, hi = left, max(right, left + 0.05 * n)
        span = max(hi - lo, 0.05)
        for k in range(n):
            mapping[i + k] = (lo + span * k / n, lo + span * (k + 1) / n)
        i = j

    # fold token times back onto sentences
    bounds: dict[int, list[float]] = {}
    for idx, si in enumerate(t_owner):
        st, en = mapping[idx]
        if si in bounds:
            bounds[si][0] = min(bounds[si][0], st)
            bounds[si][1] = max(bounds[si][1], en)
        else:
            bounds[si] = [st, en]

    # sentences that produced no tokens: fit between neighbours
    out: list[dict] = []
    for si, seg in enumerate(sentences):
        if si in bounds:
            s, e = bounds[si]
        else:
            prev_e = out[-1]["e"] if out else 0.0
            s, e = prev_e, prev_e + 2.0
        out.append({"s": round(s, 2), "e": round(e, 2), "en": seg["en"], "zh": seg["zh"], "spk": seg.get("spk", "")})


    # enforce monotonic, non-overlapping bounds
    for i in range(len(out)):
        if i > 0 and out[i]["s"] < out[i - 1]["e"]:
            mid = (out[i]["s"] + out[i - 1]["e"]) / 2
            out[i - 1]["e"] = round(mid, 2)
            out[i]["s"] = round(mid, 2)
        if out[i]["e"] <= out[i]["s"]:
            out[i]["e"] = round(out[i]["s"] + 0.2, 2)
    return out
