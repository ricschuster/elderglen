"""Speak the narrator's lines of shots.py with Kokoro (note 151), on four threads.

Usage: venv/bin/python art-source/film/voice.py MODEL_DIR [voice] [speed]
MODEL_DIR holds kokoro-v1.0.onnx and voices-v1.0.bin. Writes one wav a shot to
art-source/build/film/voice/<voice>/. Skips a line whose words have not changed.
"""

import sys
from pathlib import Path

import onnxruntime as ort
import soundfile as sf
from kokoro_onnx import Kokoro
from shots import SHOTS

models = Path(sys.argv[1])
voice = sys.argv[2] if len(sys.argv) > 2 else "bm_george"
speed = float(sys.argv[3]) if len(sys.argv) > 3 else 0.88
out = Path(__file__).resolve().parents[1] / "build" / "film" / "voice" / voice
out.mkdir(parents=True, exist_ok=True)

options = ort.SessionOptions()
options.intra_op_num_threads = 4
options.inter_op_num_threads = 1
session = ort.InferenceSession(
    str(models / "kokoro-v1.0.onnx"), options, providers=["CPUExecutionProvider"]
)
speaker = Kokoro.from_session(session, str(models / "voices-v1.0.bin"))

total = 0.0
for name, _, _, _, words, _ in SHOTS:
    if not words:
        continue
    wav, note = out / f"{name}.wav", out / f"{name}.txt"
    said = f"{speed} {words}"
    if not (wav.exists() and note.exists() and note.read_text() == said):
        samples, rate = speaker.create(words, voice=voice, speed=speed, lang="en-gb")
        sf.write(wav, samples, rate)
        note.write_text(said)
    seconds = sf.info(wav).duration
    total += seconds
    print(f"{name} {seconds:.1f}")
print(f"voice {total:.1f} s")
