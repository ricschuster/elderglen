// "lantern-box", the tune of the lantern box (design 157). Written note by note, unlike the generated
// slots in tracks.mjs: a music box melody over a dulcimer, a soft bass and a clockwork tick. 40 bars of
// 4/4 at 120 beats a minute, so 80 seconds. D major. Notes are `name:length in eighths`, `r` is a rest.
import {
  SR,
  rngOf,
  secs,
  zeros,
  addInto,
  reverb,
  dcBlock,
} from "../lib/dsp.mjs";
import { tine, dulcimer } from "../lib/lantern-voices.mjs";
import { bass } from "../lib/voices.mjs";

export const BPM = 120;

/** Chord tones for the accompaniment: root, fifth, third above the octave. */
export const CHORDS = {
  D: [50, 57, 66],
  A: [45, 52, 61],
  Bm: [47, 54, 62],
  G: [43, 50, 59],
  Em: [52, 59, 67],
  "F#m": [54, 61, 69],
};

// [chord, melody] per bar.
const A = [
  ["D", "F#5:2 A5:1 D6:1 A5:2 F#5:2"],
  ["A", "E5:2 A5:1 C#6:1 A5:4"],
  ["Bm", "D6:2 B5:1 F#5:1 B5:2 D6:2"],
  ["G", "B5:3 A5:1 G5:4"],
  ["D", "A5:2 F#5:1 A5:1 D6:2 E6:2"],
  ["G", "D6:2 B5:1 G5:1 B5:2 D6:2"],
  ["A", "C#6:1 B5:1 A5:2 E5:2 G5:2"],
  ["D", "F#5:4 D5:2 r:2"],
];
const A2 = [
  ["D", "F#5:1 G5:1 A5:1 D6:1 A5:2 F#5:2"],
  ["A", "E5:1 F#5:1 A5:1 C#6:1 E6:2 C#6:2"],
  ["Bm", "D6:2 B5:1 F#5:1 B5:1 C#6:1 D6:2"],
  ["G", "B5:2 D6:1 B5:1 G5:4"],
  ["Em", "G5:2 B5:1 E6:1 D6:2 B5:2"],
  ["A", "C#6:2 A5:1 E5:1 A5:2 C#6:2"],
  ["A", "E6:2 C#6:1 A5:1 B5:2 C#6:2"],
  ["D", "D6:6 r:2"],
];
const B = [
  ["G", "D6:3 B5:1 G5:2 B5:2"],
  ["D", "A5:6 F#5:2"],
  ["Em", "G5:3 B5:1 E6:2 D6:2"],
  ["Bm", "D6:2 B5:6"],
  ["G", "B5:2 D6:2 G6:3 E6:1"],
  ["D", "F#6:2 D6:2 A5:4"],
  ["Em", "G5:2 B5:2 E6:2 G5:2"],
  ["A", "A5:4 C#6:2 E6:2"],
];
// The quiet part: no tick, the dulcimer thins out.
const C = [
  ["Bm", "F#5:4 B4:4"],
  ["F#m", "A5:4 C#5:4"],
  ["G", "B5:4 D5:4"],
  ["D", "A5:8"],
  ["Bm", "D6:2 B5:2 F#5:4"],
  ["F#m", "C#6:2 A5:2 F#5:4"],
  ["Em", "B5:2 G5:2 E5:2 G5:2"],
  ["A", "A5:2 B5:2 C#6:2 E6:2"],
];
const END = [
  ...A.slice(0, 6),
  ["A", "C#6:1 B5:1 A5:2 C#6:2 E6:2"],
  ["D", "D6:2 A5:2 F#5:2 A5:1 E5:1"],
];

export const SECTIONS = [
  { bars: A, comp: "run", tick: 1 },
  { bars: A2, comp: "run", tick: 1 },
  { bars: B, comp: "walk", tick: 0.7 },
  { bars: C, comp: "sparse", tick: 0 },
  { bars: END, comp: "run", tick: 1 },
];

/** Accompaniment: [eighth, chord tone]. */
export const COMP = {
  run: [0, 1, 2, 1, 0, 1, 2, 1].map((c, i) => [i, c]),
  walk: [
    [0, 0],
    [2, 1],
    [4, 2],
    [6, 1],
  ],
  sparse: [
    [0, 0],
    [3, 1],
    [4, 2],
  ],
};

const SEMI = { C: 0, "C#": 1, D: 2, E: 4, "F#": 6, G: 7, A: 9, B: 11 };
export function parseBar(text) {
  let at = 0;
  const out = [];
  for (const tok of text.split(" ")) {
    const [name, len] = tok.split(":");
    if (name !== "r") {
      const m = /^([A-G]#?)(\d)$/.exec(name);
      out.push({ at, len: +len, midi: 12 * (+m[2] + 1) + SEMI[m[1]] });
    }
    at += +len;
  }
  if (at !== 8) throw new Error(`bar of ${at} eighths: ${text}`);
  return out;
}

/** A clockwork tick: a tiny dull wood click, lower on the "tock". */
function tick(f) {
  const x = zeros(secs(0.04));
  for (let i = 0; i < x.length; i++)
    x[i] =
      Math.min(1, i / 40) *
      Math.exp(-i / (0.005 * SR)) *
      Math.sin((2 * Math.PI * f * i) / SR);
  return x;
}

/** Render the loop as [left, right]. Tails wrap to the start and the reverb runs twice: no seam. */
export function renderLantern() {
  const rng = rngOf(157);
  const eighth = 60 / BPM / 2;
  const bars = SECTIONS.reduce((a, s) => a + s.bars.length, 0);
  const len = secs(bars * 8 * eighth);
  const bus = [zeros(len), zeros(len)];
  /** pan: -1 left to 1 right. */
  const put = (buf, t, g, pan = 0) => {
    const at = secs(t);
    addInto(bus[0], buf, at, g * Math.min(1, 1 - pan), true);
    addInto(bus[1], buf, at, g * Math.min(1, 1 + pan), true);
  };
  let bar = 0;
  for (const s of SECTIONS) {
    for (const [chord, melody] of s.bars) {
      const t0 = bar * 8 * eighth;
      const tones = CHORDS[chord];
      // A hair of unevenness, as from a wound spring.
      const loose = () => (rng() - 0.5) * 0.006 + 0.003;
      for (const n of parseBar(melody))
        put(
          tine(n.midi, Math.min(1.8, n.len * eighth + 0.7), rng),
          t0 + n.at * eighth + loose(),
          0.34 * (n.at % 4 === 0 ? 1 : 0.86),
          0.18,
        );
      for (const [at, c] of COMP[s.comp])
        put(
          dulcimer(tones[c], 0.9, rng),
          t0 + at * eighth + loose(),
          0.14 * (at === 0 ? 1.2 : at % 2 ? 0.75 : 1),
          -0.25,
        );
      const low = tones[0] >= 50 ? tones[0] - 12 : tones[0];
      put(bass(low, 0.7, rng), t0, 0.2);
      if (s.comp !== "sparse")
        put(bass(low + 7, 0.45, rng), t0 + 4 * eighth, 0.12);
      if (s.tick)
        for (let beat = 0; beat < 4; beat++)
          put(
            tick(beat % 2 ? 1250 : 1650),
            t0 + beat * 2 * eighth,
            0.05 * s.tick,
            beat % 2 ? 0.35 : -0.35,
          );
      bar++;
    }
  }
  return bus.map((x) =>
    dcBlock(reverb(x, { wet: 0.2, room: 0.78, damp: 0.5, loop: true })),
  );
}
