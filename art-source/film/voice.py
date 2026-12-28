"""Speak the narrator's lines of shots.py with Kokoro (note 151), on four threads.

The owner chose George on 2026-12-28, calm: each sentence spoken whole at a normal pace, with
silence between sentences. Never stretch the words or shift the pitch: it sounds artificial.

Usage: venv/bin/python art-source/film/voice.py MODEL_DIR
MODEL_DIR holds kokoro-v1.0.onnx and voices-v1.0.bin. Writes one wav a shot to
art-source/build/film/voice/bm_george/. Skips a line whose words have not changed.
"""

import re
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
import soundfile as sf
from kokoro_onnx import Kokoro
from shots import SHOTS

models = Path(sys.argv[1])
VOICE, SPEED, REST = "bm_george", 0.95, 0.9
out = Path(__file__).resolve().parents[1] / "build" / "film" / "voice" / VOICE
out.mkdir(parents=True, exist_ok=True)

options = ort.SessionOptions()
options.intra_op_num_threads = 4
options.inter_op_num_threads = 1
session = ort.InferenceSession(
    str(models / "kokoro-v1.0.onnx"), options, providers=["CPUExecutionProvider"]
)
speaker = Kokoro.from_session(session, str(models / "voices-v1.0.bin"))



def sentence(words):
    """One sentence, trimmed to its own sound, with a short fade at the end."""
    sound, rate = speaker.create(words, voice=VOICE, speed=SPEED, lang="en-gb")
    loud = np.flatnonzero(abs(sound) > 0.004)
    sound = sound[max(0, loud[0] - 480) : loud[-1] + 2400].copy()
    sound[-1200:] *= np.linspace(1, 0, 1200)
    return sound, rate


total = 0.0
for name, _, lead, _, words, _ in SHOTS:
    if not words:
        continue
    wav, note = out / f"{name}.wav", out / f"{name}.txt"
    said = f"{SPEED} {REST} {words}"
    if not (wav.exists() and note.exists() and note.read_text().split("\n")[0] == said):
        parts, starts, at = [], [], 0
        for one in re.split(r"(?<=\.) ", words):
            sound, rate = sentence(one)
            starts.append(round(lead + at / rate, 1))
            parts += [sound, np.zeros(int(rate * REST), np.float32)]
            at += len(parts[-2]) + len(parts[-1])
        sf.write(wav, np.concatenate(parts[:-1]), rate)
        note.write_text(f"{said}\n{starts}")
    seconds = sf.info(wav).duration
    total += seconds
    print(f"{name} {seconds:.1f}, sentences start at {note.read_text().split(chr(10))[1]}")
print(f"voice {total:.1f} s")
