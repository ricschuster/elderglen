"""Cut The Twelfth Lamp together: pictures, voice, music and effects (note 151).

python3 art-source/film/cut.py stills    a sheet with three moments of every shot
python3 art-source/film/cut.py draft     the film at half the frame rate, for checks (twelfth-lamp-draft.mp4)
python3 art-source/film/cut.py           the film, art-source/build/film/twelfth-lamp.mp4

Four workers at most: this machine freezes under heavy load.
"""

import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image
from shots import MUSIC, SHOTS
from sketch import H, W, draw, step

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "art-source" / "build" / "film"
AUDIO = ROOT / "public" / "audio"
VOICE = OUT / "voice" / "bm_george"
RATE, WORKERS = 48000, 4
DRAFT = "draft" in sys.argv[1:]
FPS = 12 if DRAFT else 24
# (shot, seconds in, file, level). The times follow what the picture does in sketch.py.
EFFECTS = [
    ("doorsill", 1.4, "sfx/world.place_1", 0.35),
    ("extra-plate", 2.2, "sfx/world.place_2", 0.4),
    *(("back-door", at, f"sfx/craft.tap_{1 + i % 2}", 0.7) for i, at in enumerate((0.64, 0.93, 1.21, 1.94, 2.23, 2.51))),
    ("back-door", 4.2, "sfx/door.open_1", 0.6),
    ("back-door", 7.0, "sfx/tool.water_1", 0.2),
    *(("back-door", 6.5 + 0.9 * i, f"sfx/world.place_{1 + i % 3}", 0.25) for i in range(1, 4)),
    *(("bridge-down", 0.9 + 1.3 * i, f"sfx/mine.rock_{1 + i % 3}", 0.3) for i in range(4)),
    ("notches", 9.2, "sfx/tool.axe_1", 0.12),
    ("arrival", 0.4, "sfx/animal.horse_1", 0.25),
    *(("hall-mended", 0.7 + 0.45 * i, f"sfx/craft.tap_{1 + i % 3}", 0.35) for i in range(6)),
    *(("bridge-back", 0.6 + 0.8 * i, f"sfx/mine.rock_{1 + i % 3}", 0.3) for i in range(8)),
    ("bridge-back", 6.7, "sfx/festival.cheer_1", 0.3),
    *(("evenglade", at, f"sfx/door.close_{1 + i % 2}", 0.3 - 0.05 * i) for i, at in enumerate((2.6, 5.0, 7.2))),
    ("supper", 1.1, "sfx/world.place_2", 0.35),
    ("three-shares", 0.6, "sfx/tool.fill", 0.3),
    ("three-shares", 8.6, "sfx/animal.horse_2", 0.25),
    ("crossroads", 2.8, "sfx/festival.cheer_1", 0.25),
    ("gates", 0.2, "sfx/door.open_2", 0.6),
    ("gates", 1.0, "sfx/wedding.bells", 0.3),
]
# (first shot, the shot that ends it, file, level)
AMBIENT = [
    ("doorsill", "kitchen", "ambient/crickets", 0.3),
    ("kitchen", "lamps-west", "ambient/hearth", 0.35),
    ("four-shares", "first-out", "ambient/hearth", 0.3),
    ("first-out", "notches", "ambient/wind", 0.35),
    ("notches", "hall-mended", "ambient/birds", 0.3),
    ("supper", "three-shares", "ambient/hearth", 0.4),
    ("three-shares", "crossroads", "ambient/birds", 0.2),
    ("the-war", "lamps-return", "ambient/wind", 0.3),
    ("road-lit", "title", "ambient/crickets", 0.2),
]


def load(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def timeline():
    """name -> (start, length), lengths on whole frames."""
    at, plan = 0.0, {}
    for name, _, lead, tail, words, _ in SHOTS:
        voice = len(load(VOICE / f"{name}.wav")) / RATE if words else 0
        length = round((lead + voice + tail) * FPS) / FPS
        plan[name] = (at, length)
        at += length
    return plan, at


def shot_video(job):
    """Render one shot to its own file, with a short dip at each end."""
    name, length = job
    path = OUT / "shots" / f"{name}.mp4"
    pipe = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-vf", "scale=1920:1080:flags=neighbor", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast" if DRAFT else "slow",
         "-crf", "20" if DRAFT else "15", "-pix_fmt", "yuv420p", str(path)],
        stdin=subprocess.PIPE,
    )
    count = round(length * FPS)
    for n in range(count):
        s = n / FPS
        c = draw(name, n / count, s)
        c.fade(1 - step(s, -0.01, 0.35))
        c.fade(step(s, length - 0.35, length))
        pipe.stdin.write(c.im.tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise RuntimeError(name)
    return path


def ramp_ends(sound, a, b):
    a, b = min(len(sound), int(a * RATE)), min(len(sound), int(b * RATE))
    sound[:a] *= np.linspace(0, 1, a)[:, None]
    sound[len(sound) - b :] *= np.linspace(1, 0, b)[:, None]
    return sound


def loop(sound, seconds):
    need = int(seconds * RATE)
    return np.tile(sound, (need // len(sound) + 1, 1))[:need].copy()


def level(sound, rms):
    """Set the loudness of the sounding parts; the silence between sentences does not count."""
    heard = sound[np.abs(sound) > 0.005]
    return sound * rms / max(1e-6, float(np.sqrt(np.mean(heard**2))))


def soundtrack(plan, total):
    mix = np.zeros((int(total * RATE) + RATE, 2), np.float32)
    talk = np.zeros(len(mix), np.float32)

    def add(sound, at, bus):
        i = int(at * RATE)
        bus[i : i + len(sound)] += sound[: len(bus) - i]

    said = np.zeros_like(mix)
    for name, _, lead, _, words, _ in SHOTS:
        if words:
            voice = level(load(VOICE / f"{name}.wav"), 0.11)
            at = plan[name][0] + lead
            add(voice, at, said)
            talk[int((at - 0.3) * RATE) : int(at * RATE) + len(voice) + int(0.3 * RATE)] = 1
    smooth = int(0.35 * RATE)
    total_sum = np.cumsum(np.concatenate([np.zeros(smooth), talk]))
    talk = (total_sum[smooth:] - total_sum[:-smooth]) / smooth
    for (name, song, gain), after in zip(MUSIC, [*MUSIC[1:], None]):
        start = plan[name][0]
        end = plan[after[0]][0] + 1.0 if after else total
        song = loop(load(AUDIO / "music" / f"{song}.ogg"), end - start)
        add(ramp_ends(level(song, 0.11 * gain * 1.6), 1.2, 1.5 if after else 5), start, mix)
    for first, after, name, gain in AMBIENT:
        start, end = plan[first][0], plan[after][0]
        add(ramp_ends(level(loop(load(AUDIO / f"{name}.ogg"), end - start), 0.05 * gain), 1.5, 1.5), start, mix)
    mix *= (1 - 0.5 * talk)[:, None]
    for shot, seconds, name, gain in EFFECTS:
        add(load(AUDIO / f"{name}.ogg") * gain * 0.5, plan[shot][0] + seconds, mix)
    mix = (mix + said)[: int(total * RATE)]
    print(f"peak {np.abs(mix).max():.2f}")
    return mix / max(1, np.abs(mix).max() / 0.95)


def clock(s):
    return f"{int(s // 3600):02}:{int(s // 60 % 60):02}:{int(s % 60):02},{int(s * 1000 % 1000):03}"


def film():
    plan, total = timeline()
    (OUT / "shots").mkdir(parents=True, exist_ok=True)
    with Pool(WORKERS) as pool:
        paths = pool.map(shot_video, [(n, plan[n][1]) for n in plan], chunksize=1)
    (OUT / "list.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    soundtrack(plan, total).astype(np.float32).tofile(OUT / "sound.f32")
    lines = [(plan[n][0], plan[n][0] + plan[n][1], w) for n, _, _, _, w, _ in SHOTS if w]
    (OUT / "twelfth-lamp.srt").write_text(
        "".join(f"{i}\n{clock(a)} --> {clock(b)}\n{w}\n\n" for i, (a, b, w) in enumerate(lines, 1))
    )
    target = OUT / ("twelfth-lamp-draft.mp4" if DRAFT else "twelfth-lamp.mp4")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"),
         "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", str(OUT / "sound.f32"), "-i", str(OUT / "twelfth-lamp.srt"),
         "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
         "-movflags", "+faststart", str(target)],
        check=True,
    )
    print(f"{target} {total:.1f} s")


def stills():
    plan, _ = timeline()
    w, h = 320, 180
    for part in range(3):
        names = list(plan)[part * 10 : part * 10 + 10]
        sheet = Image.new("RGB", (w * 6, h * 5))
        for i, name in enumerate(names):
            for j, t in enumerate((0.2, 0.55, 0.9)):
                still = draw(name, t, t * plan[name][1]).im.resize((w, h), Image.LANCZOS)
                sheet.paste(still, ((i % 2 * 3 + j) * w, i // 2 * h))
        sheet.save(OUT / f"stills-{part + 1}.png")
        print(part + 1, names)


if __name__ == "__main__":
    stills() if sys.argv[1:] == ["stills"] else film()
