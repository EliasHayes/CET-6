"""Transcribe one exam audio file -> sentence-level JSON for the offline player.

Examples
--------
# 1) pure ASR (English text + timestamps generated locally)
python tools/transcribe.py audio/2025-06-1.mp3 --id 2025-06-1 --title "2025年6月 六级听力 第1套"

# 2) align your own transcript file (better text; optional Chinese after TAB or "||")
python tools/transcribe.py audio/2025-06-1.mp3 --id 2025-06-1 --title "2025年6月 六级听力 第1套" ^
       --text transcripts/2025-06-1.txt

The model is cached under ./models (first run downloads base.en ~145 MB).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "models"

ABBREV = {"mr.", "mrs.", "ms.", "dr.", "prof.", "st.", "jr.", "sr.", "vs.", "etc.", "no.", "a.m.", "p.m."}


LABEL_RE = re.compile(r"(?:[A-Za-z]|Man|Woman|M|W|Q)[.:\uff1a]\s*$", re.I)


def _is_label(tok: str) -> bool:
    t = tok.strip()
    return bool(LABEL_RE.fullmatch(t)) and len(t) <= 7


def _norm(tok: str) -> str:
    return re.sub(r"[^a-z0-9']", "", tok.lower())


def group_words(words: list[dict], max_gap: float, max_dur: float, max_words: int) -> list[dict]:
    """Merge whisper word tokens into sentence-like cues."""
    words = [dict(w) for w in words]
    # whisper may emit a speaker label as two tokens ("W" + ":") -> glue them together
    glued: list[dict] = []
    i = 0
    while i < len(words):
        w = words[i]
        if i + 1 < len(words) and re.fullmatch(r"(?:[A-Za-z]|Man|Woman)", w["w"].strip()) and words[i + 1]["w"].strip() in {":", ".", "\uff1a"}:
            glued.append({"s": w["s"], "e": words[i + 1]["e"], "w": w["w"].strip() + words[i + 1]["w"].strip()})
            i += 2
        else:
            glued.append(w)
            i += 1

    segs: list[dict] = []
    cur: list[dict] = []
    pending_label = ""
    prev_norm = ""

    def flush() -> None:
        nonlocal pending_label, prev_norm
        if not cur:
            return
        parts = [w["w"].strip() for w in cur]
        text = " ".join(parts).strip()
        text = " ".join(text.split())
        if text:
            segs.append({"s": round(cur[0]["s"], 2), "e": round(cur[-1]["e"], 2), "en": text, "zh": "", "spk": pending_label})
        cur.clear()
        pending_label = ""
        prev_norm = ""

    for w in glued:
        tok = w["w"].strip()
        if _is_label(tok):
            flush()
            pending_label = tok.rstrip(".:\uff1a")
            continue
        # whisper sometimes repeats the last word of a cue ("department. department.")
        n = _norm(tok)
        if n and n == prev_norm and cur and cur[-1]["w"].strip().endswith((".", "?", "!")):
            cur[-1]["e"] = w["e"]
            continue
        if cur:
            gap = w["s"] - cur[-1]["e"]
            dur = w["e"] - cur[0]["s"]
            last_raw = cur[-1]["w"].strip()
            last_tok = last_raw.lower()
            hard_stop = last_raw.endswith((".", "?", "!")) and last_tok not in ABBREV and not _is_label(last_raw)
            if gap > max_gap or dur > max_dur or len(cur) >= max_words:
                flush()
            elif hard_stop:
                flush()
        cur.append(w)
        prev_norm = n
    flush()

    # glue tiny fragments onto their neighbour
    merged: list[dict] = []
    for seg in segs:
        if not re.search(r"[A-Za-z]", seg["en"]):
            continue  # pure digits/noise cue (whisper tail hallucination)
        small = (seg["e"] - seg["s"]) < 0.9 or len(seg["en"].split()) < 3
        prev_closed = bool(merged) and merged[-1]["en"].rstrip().endswith((".", "?", "!"))
        if merged and small and not prev_closed and merged[-1]["e"] - merged[-1]["s"] < 18 and (seg["e"] - merged[-1]["s"]) < 22:
            merged[-1]["e"] = seg["e"]
            merged[-1]["en"] = merged[-1]["en"] + " " + seg["en"]
        else:
            merged.append(seg)
    return merged


DIR_START = re.compile(r"(?:\bdirections?\s*[:：])|(?:\bin this section\b)", re.I)
DIR_END = re.compile(r"through the cent(?:re|er)\b", re.I)
DIR_HEADER = re.compile(r"^(?:part\s+(?:ii|2|two)\b.*|listening comprehension.*|section\b.{0,40}$|questions?\s+\d+\s+to\s+\d+\b.*)$", re.I)


def merge_directions(cues: list[dict], max_dur: float = 80.0, max_words: int = 170) -> list[dict]:
    """Exam directions ("Directions: In this section ... through the centre.") arrive as
    one long spoken paragraph, but whisper splits it on punctuation / length limits.
    Merge those fragments back into a single cue (so the card reads as one paragraph),
    and fold a preceding short header ("Section A", "Questions 1 to 4 ...") into it."""
    out: list[dict] = []
    i = 0
    while i < len(cues):
        c = cues[i]
        if not DIR_START.search(c.get("en", "")):
            out.append(c)
            i += 1
            continue
        # absorb short header cues right before the directions (Section A / Part II / ...)
        merged = dict(c)
        while out and len(out[-1]["en"].split()) <= 18 and out[-1]["e"] - out[-1]["s"] <= 7.0 \
                and DIR_HEADER.match(out[-1]["en"].strip()) and merged["e"] - out[-1]["s"] <= max_dur:
            prev = out.pop()
            merged["s"] = prev["s"]
            merged["en"] = (prev["en"].strip() + " " + merged["en"].strip()).strip()
            merged["zh"] = (prev.get("zh", "") + " " + merged.get("zh", "")).strip()
            merged["spk"] = prev.get("spk", "") or merged.get("spk", "")
        # merge following fragments until the directions terminate
        j = i + 1
        while j < len(cues) and not DIR_END.search(merged["en"]):
            nxt = cues[j]
            words = len((merged["en"] + " " + nxt["en"]).split())
            if nxt["e"] - merged["s"] > max_dur or words > max_words:
                break
            merged["e"] = nxt["e"]
            merged["en"] = (merged["en"].strip() + " " + nxt["en"].strip()).strip()
            merged["zh"] = (merged.get("zh", "") + " " + nxt.get("zh", "")).strip()
            j += 1
        out.append(merged)
        i = j
    return out


Q_LABEL = re.compile(
    r"^(?:Question|Questions?|Q)\s*"
    r"(?:\d{0,2}|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|"
    r"nineteen|twenty(?:\s*[- ]?\s*(?:one|two|three|four|five))?)?"
    r"\s*[.:]?$",
    re.I,
)


def merge_question_labels(cues: list[dict]) -> list[dict]:
    """The announcer's "Question 1." prefix often lands in its own cue because of the pause
    after it; glue it back to the spoken question so a question is a single card.
    Whisper sometimes drops the number, leaving a bare "Question" — match that too."""
    out: list[dict] = []
    i = 0
    while i < len(cues):
        c = cues[i]
        t = c.get("en", "").strip()
        if Q_LABEL.match(t) and i + 1 < len(cues):
            nx = cues[i + 1]
            head = t if t.endswith((".", "?", ":", "：")) else t + "."
            merged = dict(nx)
            merged["s"] = c["s"]
            merged["en"] = (head + " " + nx["en"].strip()).strip()
            merged["zh"] = (c.get("zh", "") + " " + nx.get("zh", "")).strip()
            out.append(merged)
            i += 2
            continue
        out.append(c)
        i += 1
    return out


# A cue this short that starts exactly where the previous one ended is a whisper
# word-boundary artefact (e.g. "...more stable." + "table."), not real speech.
ARTIFACT_MAX_DUR = 0.45
ARTIFACT_MAX_GAP = 0.05


def drop_boundary_artifacts(cues: list[dict]) -> tuple[list[dict], int]:
    """Remove zero-gap, sub-0.45s cues that merely repeat the tail of the previous cue.

    Whisper occasionally emits the last syllable of a word as its own cue with a
    near-zero duration, glued to the previous cue's end time. Real short replies
    ("Hi.", "Sure.") always have a gap of 0.2s or more, so they are kept."""
    out: list[dict] = []
    dropped = 0
    for c in cues:
        dur = c["e"] - c["s"]
        gap = c["s"] - out[-1]["e"] if out else 1.0
        if out and dur < ARTIFACT_MAX_DUR and gap < ARTIFACT_MAX_GAP:
            dropped += 1
            continue
        out.append(c)
    return out, dropped


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", help="path to mp3/m4a/wav (relative to project root or absolute)")
    ap.add_argument("--id", dest="id", help="set id (default: audio file stem)")
    ap.add_argument("--title", default="", help="display title")
    ap.add_argument("--text", default="", help="optional transcript file to align instead of using ASR text")
    ap.add_argument("--model", default="base.en", help="whisper model: tiny.en / base.en / small.en / medium.en")
    ap.add_argument("--device", default="cpu", help="cpu or cuda")
    ap.add_argument("--compute", default="", help="int8 / int8_float16 / float16 / float32")
    ap.add_argument("--max-gap", type=float, default=1.8, help="pause (s) that forces a new cue when there is no sentence punctuation")
    ap.add_argument("--max-dur", type=float, default=35.0, help="safety cap: max cue duration (s)")
    ap.add_argument("--max-words", type=int, default=70, help="safety cap: max words per cue (only hit when whisper emits no punctuation)")
    ap.add_argument("--no-vad", action="store_true", help="disable silero VAD filter")
    ap.add_argument("--threads", type=int, default=0, help="CPU threads for whisper (0 = auto)")
    ap.add_argument("--out", default="", help="output json (default data/<id>.json)")
    args = ap.parse_args()

    audio = pathlib.Path(args.audio)
    if not audio.is_absolute():
        audio = (ROOT / audio).resolve() if not audio.exists() else audio.resolve()
    if not audio.exists():
        print(f"[x] audio not found: {audio}", file=sys.stderr)
        return 1

    sid = args.id or audio.stem
    out_path = pathlib.Path(args.out) if args.out else ROOT / "data" / f"{sid}.json"
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("[x] faster-whisper is missing:  python -m pip install faster-whisper", file=sys.stderr)
        return 1

    use_vad = not args.no_vad
    if use_vad:
        import importlib.util
        use_vad = importlib.util.find_spec("onnxruntime") is not None

    compute = args.compute or ("int8_float16" if args.device == "cuda" else "int8")
    print(f"[*] loading model {args.model} ({args.device}/{compute}) ...")
    t0 = time.time()
    model = WhisperModel(args.model, device=args.device, compute_type=compute, download_root=str(MODEL_DIR),
                         cpu_threads=args.threads or 0)
    print(f"    model ready in {time.time() - t0:.1f}s")

    print(f"[*] transcribing {audio.name} ...")
    t0 = time.time()
    segments, info = model.transcribe(
        str(audio),
        language="en",
        beam_size=5,
        vad_filter=use_vad,
        vad_parameters={"min_silence_duration_ms": 400} if use_vad else None,
        condition_on_previous_text=False,
        word_timestamps=True,
    )

    words: list[dict] = []
    for seg in segments:
        for w in seg.words or []:
            if not w.word.strip():
                continue
            words.append({"s": float(w.start), "e": float(w.end), "w": w.word})
    duration = float(getattr(info, "duration", 0.0) or 0.0)
    print(f"    {len(words)} words, audio {duration:.1f}s, elapsed {time.time() - t0:.1f}s")

    if not words:
        print("[x] no speech recognised - is the audio silent or unsupported?", file=sys.stderr)
        return 1

    cues: list[dict]
    source = "asr"
    if args.text:
        tpath = pathlib.Path(args.text)
        if not tpath.is_absolute():
            tpath = (ROOT / tpath) if (ROOT / tpath).exists() else tpath
        if not tpath.exists():
            print(f"[x] transcript not found: {tpath}", file=sys.stderr)
            return 1
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        from align import align_transcript

        cues = align_transcript(words, tpath.read_text(encoding="utf-8-sig"))
        source = "aligned"
        print(f"    aligned {len(cues)} transcript sentences to {len(words)} ASR words")
    else:
        cues = group_words(words, args.max_gap, args.max_dur, args.max_words)
        print(f"    grouped into {len(cues)} cues")

    before = len(cues)
    cues = merge_directions(cues)
    cues = merge_question_labels(cues)
    cues, n_art = drop_boundary_artifacts(cues)
    if len(cues) != before:
        print(f"    merged {before - len(cues) - n_art} fragment(s) (directions / question labels)")
    if n_art:
        print(f"    dropped {n_art} whisper boundary artefact(s)")

    try:
        rel_audio = audio.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        rel_audio = audio.name

    data = {
        "id": sid,
        "title": args.title or sid,
        "audio": rel_audio,
        "duration": round(duration or (cues[-1]["e"] if cues else 0.0), 2),
        "source": source,
        "model": args.model,
        "created": _dt.datetime.now().isoformat(timespec="seconds"),
        "segments": cues,
    }
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[ok] wrote {out_path.relative_to(ROOT) if out_path.is_relative_to(ROOT) else out_path}")
    print("     next:  python tools/build.py   (then open index.html)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
