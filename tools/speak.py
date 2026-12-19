"""Read a listening script aloud with the free Kokoro voice model and save an MP3.

Usage: python3 tools/speak.py script.txt model_dir out.mp3 voice

The podcast voice is set only in tools/publish.py (VOICE), which passes it in.

Lines marked [SECTION] or [STORY] get a longer pause before them. Text is turned into
phonemes by misaki (the phonemizer kokoro-onnx recommends for the v1.0 model), which also
honours the [word](/phonemes/) overrides from pronunciation.json. If misaki cannot load,
the plain-text path is used and the overrides fall back to their written words.
Audio is streamed to a temporary file instead of being held in memory.
"""
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from kokoro_onnx import Kokoro

SR = 24000
OVERRIDE = re.compile(r"\[([^\]]+)\]\(/[^)]*/\)")


def make_g2p():
    try:
        from misaki import en, espeak
        return en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))
    except Exception as error:  # noqa: BLE001 - any failure means use the plain-text path
        print(f"::warning::misaki unavailable ({error}); using plain text, pronunciation overrides skipped",
              flush=True)
        return None


def synth(kokoro, g2p, line, voice):
    if g2p is not None:
        phonemes, _ = g2p(line)
        audio, _ = kokoro.create(phonemes, voice=voice, speed=1.0, is_phonemes=True)
    else:
        audio, _ = kokoro.create(OVERRIDE.sub(r"\1", line), voice=voice, speed=1.0, lang="en-us")
    audio = np.asarray(audio, dtype=np.float32)
    if not audio.size or not np.isfinite(audio).all():
        raise ValueError(f"No valid audio for line: {line[:80]}")
    return audio


def speak(script, model_dir, out_mp3, voice):
    kokoro = Kokoro(os.path.join(model_dir, "kokoro-v1.0.onnx"), os.path.join(model_dir, "voices-v1.0.bin"))
    g2p = make_g2p()
    lines = [l.strip() for l in open(script, encoding="utf-8") if l.strip()]
    if not lines:
        raise ValueError("Script is empty.")
    gap = lambda s: np.zeros(int(SR * s), dtype=np.float32).tobytes()
    with tempfile.NamedTemporaryFile(suffix=".f32", delete=False) as raw:
        try:
            for i, line in enumerate(lines):
                pause_before = 0.0
                if line.startswith("[SECTION] "):
                    line, pause_before = line[10:], 1.6
                elif line.startswith("[STORY] "):
                    line, pause_before = line[8:], 0.9
                if i and pause_before:
                    raw.write(gap(pause_before))
                raw.write(synth(kokoro, g2p, line, voice).astype("<f4").tobytes())
                raw.write(gap(0.45))
                print(f"{i + 1}/{len(lines)}", flush=True)
            raw.write(gap(0.5))
            raw.flush()
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                            "-i", raw.name, "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "-ac", "1",
                            "-codec:a", "libmp3lame", "-b:a", "48k", out_mp3], check=True)
        finally:
            os.unlink(raw.name)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    speak(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
