// "lantern-box", the tune of the lantern box (design 157). Written note by note, unlike the generated
// slots in tracks.mjs, and played on the sampled harp and glockenspiel of the effects (note 107): the
// melody and a broken chord on harp, a few glockenspiel notes on top and a soft wooden click for the
// clockwork. 40 bars of 4/4 at 120 beats a minute, so 80 seconds. D major. Notes are
// `name:length in eighths`, `r` is a rest.
import {
  SR,
  rngOf,
  secs,
  zeros,
  addInto,
  reverb,
  dcBlock,
  lp,
} from "../lib/dsp.mjs";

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
// The quiet part: no tick, the accompaniment thins out.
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

/** How long each voice rings, in seconds, before its natural decay is faded away. */
const RING = { melody: 2.4, chord: 1.8, bass: 2.2, glock: 1.6 };

/** Every note of the tune: [instrument, midi, start in seconds, gain, pan, ring]. */
export function score() {
  const rng = rngOf(157);
  const eighth = 60 / BPM / 2;
  // A hair of unevenness in time and weight, as from a wound spring.
  const loose = () => (rng() - 0.5) * 0.012 + 0.006;
  const weight = () => 0.88 + rng() * 0.24;
  const out = [];
  const clicks = [];
  let bar = 0;
  const put = (inst, midi, t, g, pan, ring) =>
    out.push([inst, midi, t + loose(), g * weight(), pan, ring]);
  for (const s of SECTIONS) {
    for (const [chord, melody] of s.bars) {
      const t0 = bar * 8 * eighth;
      const tones = CHORDS[chord];
      for (const n of parseBar(melody)) {
        const t = t0 + n.at * eighth;
        // The harp sings an octave under the written line, so it stays warm.
        put(
          "harp",
          n.midi - 12,
          t,
          n.at % 4 === 0 ? 0.3 : 0.25,
          0.15,
          RING.melody,
        );
        // The glockenspiel only touches the first note of each half bar, far back.
        if (s.tick && n.at % 4 === 0 && n.midi >= 81)
          put("glock", n.midi, t, 0.035, 0.35, RING.glock);
      }
      for (const [at, c] of COMP[s.comp])
        put(
          "harp",
          tones[c],
          t0 + at * eighth,
          at === 0 ? 0.13 : at % 2 ? 0.08 : 0.1,
          -0.3,
          RING.chord,
        );
      const low = tones[0] >= 52 ? tones[0] - 12 : tones[0];
      put("harp", low, t0, 0.16, 0, RING.bass);
      if (s.comp !== "sparse")
        put("harp", low + 7, t0 + 4 * eighth, 0.09, 0, RING.bass);
      if (s.tick)
        for (let beat = 0; beat < 4; beat++)
          clicks.push([t0 + beat * 2 * eighth, 0.022 * s.tick, beat % 2]);
      bar++;
    }
  }
  return { notes: out, clicks, seconds: bar * 8 * eighth };
}

/** The sample ids the tune is read from (nearest key to each note), for the licence ledger. */
export function SOURCES(instruments) {
  const used = new Set();
  for (const [inst, midi] of score().notes) {
    const keys = Object.keys(instruments[inst]).map(Number);
    const near = keys.reduce((a, k) =>
      Math.abs(k - midi) < Math.abs(a - midi) ? k : a,
    );
    used.add(instruments[inst][near]);
  }
  used.add(406270);
  return used;
}

/**
 * Render the loop as [left, right] from `note(inst, midi, seconds)` and a wooden `click`, both at peak 1.
 * Tails wrap to the start and the reverb runs twice: no seam.
 */
export function renderLantern({ note, click }) {
  const { notes, clicks, seconds } = score();
  const bus = [zeros(secs(seconds)), zeros(secs(seconds))];
  /** pan: -1 left to 1 right. */
  const put = (buf, t, g, pan) => {
    addInto(bus[0], buf, secs(t), g * Math.min(1, 1 - pan), true);
    addInto(bus[1], buf, secs(t), g * Math.min(1, 1 + pan), true);
  };
  for (const [inst, midi, t, g, pan, ring] of notes)
    put(note(inst, midi, ring), t, g, pan);
  // The tick is higher than the tock only by where it sits.
  for (const [t, g, tock] of clicks)
    put(click, t + 0.001, tock ? g * 0.8 : g, tock ? 0.4 : -0.4);
  return bus.map((x) => {
    // A small room. The low pass is run over the loop twice, keeping the second pass, so it has no seam.
    const wet = reverb(x, { wet: 0.22, room: 0.78, damp: 0.5, loop: true });
    const twice = new Float32Array(wet.length * 2);
    twice.set(wet, 0);
    twice.set(wet, wet.length);
    return dcBlock(lp(twice, 6500, 0.7).slice(wet.length));
  });
}
