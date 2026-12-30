"""Refine each cue's end time (`e`) so it covers the real tail of the last word.

Whisper word timestamps stop 0.2-0.6 s before the acoustic end of a sentence
(the decay of the final syllable is not covered).  The player jumps back to the
sentence start at `e`, which audibly cuts off the last word in loop / auto-pause
mode.  This script measures the RMS envelope of the audio and moves `e` to the
start of the first real pause (>= 0.18 s of silence) after the ASR end.

Idempotent: a cue whose `e` already sits at a pause is left unchanged.

Usage:
    python tools/fix_ends.py                 # all data/*.json
    python tools/fix_ends.py --id 2023-06-1  # one set
    python tools/fix_ends.py --dry           # report only, do not write
"""

from __future__ import annotations

import argparse
import json
import pathlib
import statistics
import sys

import av
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

HOP = 0.01          # envelope step (s)
WIN = 0.02          # envelope window (s)
MIN_SIL = 0.18      # a pause must last at least this long to count as sentence end
MAX_EXT = 0.80      # never push a cue end further than this past the ASR end
TAIL_PAD = 0.03     # small margin after the last active frame (decay / release)


def decode_mono(path: pathlib.Path) -> tuple[np.ndarray, int]:
    """Decode any audio file to mono float32 in [-1, 1]."""
    container = av.open(str(path))
    stream = container.streams.audio[0]
    sr = stream.rate
    parts = []
    for frame in container.decode(audio=0):
        fmt = frame.format.name or ""
        arr = frame.to_ndarray()
        if arr.ndim > 1:
            arr = arr.mean(axis=0)
        arr = arr.astype(np.float32)
        if "flt" not in fmt:
            arr = arr / 32768.0
        parts.append(arr)
    container.close()
    return np.concatenate(parts), sr


def rms_envelope(x: np.ndarray, sr: int) -> np.ndarray:
    hop = max(1, int(round(sr * HOP)))
    win = max(hop, int(round(sr * WIN)))
    n = 1 + max(0, (len(x) - win) // hop)
    cs = np.concatenate(([0.0], np.cumsum(x.astype(np.float64) ** 2)))
    starts = np.arange(n) * hop
    ss = cs[starts + win] - cs[starts]
    return np.sqrt(np.maximum(ss, 0.0) / win)


def noise_floor(env: np.ndarray) -> float:
    """Median of the quiet half of the envelope (robust to digital-silence gaps)."""
    p50 = float(np.percentile(env, 50))
    low = env[env < p50]
    if low.size:
        return float(np.median(low))
    return float(np.percentile(env, 10))


def seg_thresholds(env: np.ndarray, s: float, e: float, noise: float) -> tuple[float, float]:
    """Per-cue (pause_thr, audible_thr): background noise + that cue's own speech level."""
    k0 = max(0, int(s / HOP))
    k1 = min(len(env), int(e / HOP))
    level = float(np.percentile(env[k0:k1], 75)) if k1 > k0 else float(np.percentile(env, 75))
    pause_thr = max(0.006, noise * 2.6, 0.10 * level)
    audible_thr = max(0.015, noise * 3.5, 0.16 * level)
    pause_thr = min(pause_thr, 0.35 * level + 0.004)
    audible_thr = min(audible_thr, 0.50 * level + 0.004)
    return pause_thr, max(audible_thr, pause_thr * 1.3)


def refine_end(
    env: np.ndarray,
    sil_thr: float,
    aud_thr: float,
    e: float,
    nxt_s: float | None,
    dur: float,
    nxt_e: float | None = None,
) -> tuple[float, str]:
    """Return (new_end, reason).  Only ever extends `e`, never shortens it."""
    cap = min(dur, e + MAX_EXT)
    if nxt_s is not None and nxt_s > e + 0.05:
        cap = min(cap, nxt_s - 0.02)
    if cap <= e:
        return e, "no_room"

    mask = env < sil_thr
    k0 = max(0, int(round((e - 0.05) / HOP)))
    kcap = min(len(mask), int(round(cap / HOP)))
    k = k0
    pause_k = -1
    while k < kcap:
        if not mask[k]:
            k += 1
            continue
        j = k
        while j < len(mask) and mask[j]:
            j += 1
        if (j - k) * HOP >= MIN_SIL:
            pause_k = k
            break
        k = j
    if pause_k < 0:
        return e, "no_pause"
    if pause_k * HOP <= e:
        return e, "already_silent"
    # contiguous cues: if the pause only comes after the next cue's own ASR end,
    # the speech right after `e` is the next cue itself -> do not swallow it
    if nxt_s is not None and nxt_e is not None and nxt_s <= e + 0.05 and pause_k * HOP >= nxt_e - 0.10:
        return e, "next_seg"

    # walk back from the pause to the last clearly audible frame
    last = -1
    for k in range(pause_k - 1, k0 - 1, -1):
        if env[k] >= aud_thr:
            last = k
            break
    if last < 0:
        return e, "quiet_tail"
    new_e = max(e, min(pause_k * HOP, last * HOP + WIN + TAIL_PAD))
    return min(new_e, cap, dur), "extended"


def process(path: pathlib.Path, dry: bool, verbose: bool) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    segs = d.get("segments") or []
    if not segs:
        return {"id": path.stem, "cues": 0}
    x, sr = decode_mono(ROOT / d.get("audio", f"audio/{path.stem}.mp3"))
    env = rms_envelope(x, sr)
    dur = len(x) / sr
    noise = noise_floor(env)
    ext, reasons = [], {}
    changed = 0
    for i, seg in enumerate(segs):
        e = float(seg["e"])
        nxt = float(segs[i + 1]["s"]) if i + 1 < len(segs) else None
        nxt_e = float(segs[i + 1]["e"]) if i + 1 < len(segs) else None
        sil_thr, aud_thr = seg_thresholds(env, float(seg["s"]), e, noise)
        new_e, why = refine_end(env, sil_thr, aud_thr, e, nxt, dur, nxt_e)
        reasons[why] = reasons.get(why, 0) + 1
        if new_e > e + 0.005:
            ext.append(new_e - e)
            changed += 1
            if verbose:
                print(f"  {i:3d} {e:8.2f} -> {new_e:8.2f} (+{new_e - e:.2f})  {seg.get('en', '')[-42:]}")
        seg["e"] = round(new_e, 2)
    if not dry and changed:
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return {
        "id": d.get("id", path.stem),
        "cues": len(segs),
        "changed": changed,
        "reasons": reasons,
        "median": statistics.median(ext) if ext else 0.0,
        "p95": sorted(ext)[int(len(ext) * 0.95)] if ext else 0.0,
        "max": max(ext) if ext else 0.0,
        "noise": noise,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", action="append", help="only this set (repeatable)")
    ap.add_argument("--dry", action="store_true", help="report only")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    files = sorted(DATA.glob("*.json"))
    if args.id:
        want = set(args.id)
        files = [f for f in files if f.stem in want]
    files = [f for f in files if f.stem != "bundle"]

    total_changed = total_cues = 0
    for f in files:
        r = process(f, args.dry, args.verbose)
        if not r["cues"]:
            continue
        total_changed += r.get("changed", 0)
        total_cues += r["cues"]
        print(
            f"{r['id']:<12} cues {r['cues']:>4}  extended {r['changed']:>4}  "
            f"median +{r['median']:.2f}s  p95 +{r['p95']:.2f}s  max +{r['max']:.2f}s  "
            f"noise {r['noise']:.3f}  {r['reasons']}"
        )
    print(f"\n[{'dry' if args.dry else 'ok'}] {total_changed}/{total_cues} cues refined in {len(files)} sets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
