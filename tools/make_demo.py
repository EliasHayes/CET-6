"""Generate a short synthetic demo clip (TTS, two voices) used to validate the pipeline.

Speaker labels (W / M) are NOT spoken in the audio - they only live in the
transcript as [W] / [M] prefixes and are rendered as badges by the player.

Usage:  python tools/make_demo.py
Output: audio/demo.mp3
"""
import asyncio
import pathlib
import sys

import av
import edge_tts
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
TMP = ROOT / "audio" / "_tts_tmp"

VOICE = {"W": "en-US-AriaNeural", "M": "en-US-GuyNeural"}
LINES = [
    ("W", "Good morning, Professor Smith."),
    ("W", "I'm here to ask about the internship program."),
    ("M", "Good morning, Linda."),
    ("M", "The program runs for eight weeks, starting in early July."),
    ("W", "That sounds great."),
    ("W", "Do I need to submit a written report at the end of the program?"),
    ("M", "Yes, and you will also be asked to give a short presentation to the whole department."),
]
GAP = 0.32  # seconds of silence inserted between lines (tight, like real exam dialogue)


def decode_mono(path: pathlib.Path):
    with av.open(str(path)) as c:
        st = c.streams.audio[0]
        rate = st.rate
        parts = [f.to_ndarray().reshape(-1) for f in c.decode(st)]
    return np.concatenate(parts).astype(np.float32), rate


def trim_silence(a: np.ndarray, rate: int, thresh: float = 0.012, head: float = 0.02, tail: float = 0.05) -> np.ndarray:
    """Strip the leading/trailing silence edge-tts pads around each clip, so the
    final gaps are exactly GAP instead of GAP + 2x TTS padding."""
    loud = np.where(np.abs(a) > thresh)[0]
    if loud.size == 0:
        return a
    s = max(0, int(loud[0]) - int(head * rate))
    e = min(len(a), int(loud[-1]) + int(tail * rate))
    return a[s:e]


def encode_mp3(samples: np.ndarray, rate: int, out: pathlib.Path) -> None:
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
    with av.open(str(out), "w") as c:
        st = c.add_stream("mp3", rate=rate)
        st.layout = "mono"
        st.bit_rate = 64000
        frame = av.AudioFrame.from_ndarray(pcm.reshape(1, -1), format="s16", layout="mono")
        frame.sample_rate = rate
        frame.pts = 0
        for pkt in st.encode(frame):
            c.mux(pkt)
        for pkt in st.encode(None):
            c.mux(pkt)


async def synth() -> list[pathlib.Path]:
    TMP.mkdir(parents=True, exist_ok=True)
    files = []
    for i, (spk, text) in enumerate(LINES):
        p = TMP / f"{i:02d}.mp3"
        tts = edge_tts.Communicate(text, voice=VOICE[spk])
        await tts.save(str(p))
        files.append(p)
    return files


def main() -> int:
    files = asyncio.run(synth())
    chunks, rate = [], 0
    for i, f in enumerate(files):
        audio, r = decode_mono(f)
        rate = r
        audio = trim_silence(audio, rate)
        if i:
            chunks.append(np.zeros(int(GAP * rate), dtype=np.float32))
        chunks.append(audio)
    out = ROOT / "audio" / "demo.mp3"
    encode_mp3(np.concatenate(chunks), rate, out)
    for f in files:
        f.unlink()
    TMP.rmdir()
    print(f"saved {out} ({out.stat().st_size / 1024:.0f} KB, {sum(len(c) for c in chunks) / rate:.1f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
