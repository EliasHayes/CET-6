"""Batch-process every audio file in audio/ that has no data JSON yet.

- File name convention:  YYYY-MM-N.mp3  ->  "YYYY年M月 六级听力 第N套"
- If transcripts/<stem>.txt exists it is used for alignment (wording + translation),
  otherwise pure ASR is used.
- Already converted sets are skipped unless --force.

Usage:
    python tools/batch.py                     # convert all new audio files, then build
    python tools/batch.py --jobs 3            # run 3 transcriptions in parallel (CPU heavy)
    python tools/batch.py --force             # redo everything
    python tools/batch.py --model small.en    # use a stronger model
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
LOGS = ROOT / "logs"
AUDIO_EXT = {".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg"}


def make_title(stem: str) -> str:
    m = re.match(r"^(\d{4})[-_](\d{1,2})[-_](?:set)?(\d+)$", stem, re.I)
    if m:
        y, mo, n = m.groups()
        return f"{y}年{int(mo)}月 六级听力 第{int(n)}套"
    return stem


def run_one(task: tuple[str, list[str]]) -> tuple[str, int, float, str]:
    sid, cmd = task
    LOGS.mkdir(exist_ok=True)
    log_path = LOGS / f"{sid}.log"
    t0 = time.time()
    with open(log_path, "w", encoding="utf-8") as log:
        rc = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
    elapsed = time.time() - t0
    tail = ""
    try:
        lines = [ln for ln in log_path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
        tail = lines[-1] if lines else ""
        if rc != 0:
            tail = " | ".join(lines[-3:])
    except OSError:
        pass
    return sid, rc, elapsed, tail


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="audio", help="audio directory relative to project root")
    ap.add_argument("--text-dir", default="transcripts", help="transcript directory (transcripts/<id>.txt)")
    ap.add_argument("--model", default="base.en")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--jobs", type=int, default=1, help="parallel transcriptions (each spawns a python process)")
    ap.add_argument("--threads", type=int, default=0, help="CPU threads per job (0 = auto)")
    ap.add_argument("--force", action="store_true", help="re-convert sets that already have data/<id>.json")
    ap.add_argument("--no-build", action="store_true", help="skip tools/build.py at the end")
    args = ap.parse_args()

    adir = (ROOT / args.dir) if not pathlib.Path(args.dir).is_absolute() else pathlib.Path(args.dir)
    if not adir.exists():
        print(f"[x] audio dir not found: {adir}", file=sys.stderr)
        return 1

    files = sorted(p for p in adir.iterdir() if p.suffix.lower() in AUDIO_EXT and not p.stem.lower().startswith(("demo", "sample")))
    if not files:
        print(f"[!] no audio files in {adir} (demo/sample files are ignored)")
        return 0

    tasks: list[tuple[str, list[str]]] = []
    skipped = 0
    for f in files:
        sid = f.stem
        out_json = ROOT / "data" / f"{sid}.json"
        if out_json.exists() and not args.force:
            print(f"[=] skip {sid} (already converted; use --force to redo)")
            skipped += 1
            continue
        cmd = [sys.executable, str(TOOLS / "transcribe.py"), str(f), "--id", sid, "--title", make_title(sid),
               "--model", args.model, "--device", args.device]
        if args.threads:
            cmd += ["--threads", str(args.threads)]
        tpath = ROOT / args.text_dir / f"{sid}.txt"
        if tpath.exists():
            cmd += ["--text", str(tpath)]
        tag = "[原文对齐]" if tpath.exists() else "[AI 转写]"
        print(f"[*] queued {sid}  {make_title(sid)}  {tag}  audio={f.stat().st_size / 1048576:.1f} MB", flush=True)
        tasks.append((sid, cmd))

    if not tasks:
        print("nothing to do")
        if not args.no_build:
            subprocess.call([sys.executable, str(TOOLS / "build.py")])
        return 0

    jobs = max(1, min(args.jobs, len(tasks)))
    done = failed = 0
    t_all = time.time()
    print(f"[*] running {len(tasks)} transcription(s) with jobs={jobs}, model={args.model} ...", flush=True)
    if jobs == 1:
        for sid, cmd in tasks:
            sid, rc, el, tail = run_one((sid, cmd))
            if rc == 0:
                done += 1
                print(f"[ok] {sid}  {el / 60:.1f} min  {tail}", flush=True)
            else:
                failed += 1
                print(f"[x] {sid} failed (exit {rc}): {tail}", flush=True)
    else:
        with cf.ThreadPoolExecutor(max_workers=jobs) as ex:
            for sid, rc, el, tail in ex.map(lambda t: run_one(t), tasks):
                if rc == 0:
                    done += 1
                    print(f"[ok] {sid}  {el / 60:.1f} min  {tail}", flush=True)
                else:
                    failed += 1
                    print(f"[x] {sid} failed (exit {rc}): {tail}", flush=True)

    print(f"\n=== finished in {(time.time() - t_all) / 60:.1f} min: {done} converted, {failed} failed, {skipped} skipped")
    print(f"    per-set logs: {LOGS.relative_to(ROOT)}/<id>.log")
    if failed:
        print("[!] some sets failed - check the logs above; the rest are still usable")
    if not args.no_build:
        print()
        subprocess.call([sys.executable, str(TOOLS / "build.py")])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
