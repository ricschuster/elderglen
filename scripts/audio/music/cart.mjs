// "runaway-cart", the tune of The Runaway Cart (design 171): a goat in a mine cart that does not mind.
// Our own notes, written bar by bar, on the sampled alto recorder and marimba and recorded wood
// (note 107). A jig in G major: 6/8 at 138 beats (dotted quarters) a minute. Form A A' B A C B' A, 16
// bars each, so 112 bars. Notes are `name:length in eighths`, `r` is a rest; a bar that starts with `m:`
// is the marimba's, otherwise the recorder's.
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

export const BPM = 138;
const EIGHTH = 60 / BPM / 3;

// prettier-ignore
/** Per chord: bass on the first beat, bass on the second, the two "pah" notes, its pitch classes. */
export const CHORDS = {
  G:  { low: 55, alt: 50, pah: [59, 62], pcs: [7, 11, 2] },
  C:  { low: 48, alt: 55, pah: [60, 64], pcs: [0, 4, 7] },
  D:  { low: 50, alt: 57, pah: [62, 66], pcs: [2, 6, 9] },
  D7: { low: 50, alt: 57, pah: [60, 66], pcs: [2, 6, 9, 0] },
  Em: { low: 52, alt: 47, pah: [59, 64], pcs: [4, 7, 11] },
  Am: { low: 57, alt: 52, pah: [60, 64], pcs: [9, 0, 4] },
  B7: { low: 47, alt: 54, pah: [57, 63], pcs: [11, 3, 6, 9] },
};

// [chord, melody] per bar.
// prettier-ignore
const A = [
  ["G", "D5:1 G5:1 G5:1 B5:2 G5:1"],
  ["C", "A5:1 G5:1 E5:1 G5:2 E5:1"],
  ["D7", "m:F#5:1 A5:1 A5:1 C6:2 A5:1"],
  ["G", "m:B5:1 A#5:1 B5:1 G5:2 r:1"],
  ["G", "D5:1 G5:1 G5:1 B5:2 G5:1"],
  ["Em", "B5:1 A5:1 G5:1 E5:2 G5:1"],
  ["Am", "m:A5:1 C6:1 B5:1 A5:1 G5:1 E5:1"],
  ["D", "m:F#5:1 E5:1 F#5:1 D5:2 r:1"],
  ["G", "D5:1 G5:1 G5:1 B5:2 G5:1"],
  ["C", "A5:1 G5:1 E5:1 G5:2 E5:1"],
  ["D7", "m:F#5:1 A5:1 A5:1 C6:2 A5:1"],
  ["G", "m:B5:1 A#5:1 B5:1 G5:2 r:1"],
  ["C", "E5:1 G5:1 C6:1 A5:1 G5:1 E5:1"],
  ["G", "D5:1 G5:1 B5:1 D6:2 B5:1"],
  ["D7", "m:C6:1 A5:1 F#5:1 D5:1 E5:1 F#5:1"],
  ["G", "G5:2 D5:1 G5:2 r:1"],
];
// A': the two have changed places, and the goat ornaments.
// prettier-ignore
const A2 = [
  ["G", "m:D5:1 G5:1 G5:1 B5:1 C6:1 B5:1"],
  ["C", "m:A5:1 G5:1 E5:1 G5:2 E5:1"],
  ["D7", "F#5:1 A5:1 A5:1 C6:2 A5:1"],
  ["G", "B5:1 A#5:1 B5:1 G5:2 D5:1"],
  ["G", "m:D5:1 G5:1 G5:1 B5:2 G5:1"],
  ["Em", "m:B5:1 A5:1 G5:1 E5:1 F#5:1 G5:1"],
  ["Am", "A5:2 C6:1 A5:2 E5:1"],
  ["D", "F#5:1 E5:1 F#5:1 D5:1 E5:1 F#5:1"],
  ["G", "m:G5:1 D5:1 G5:1 B5:2 G5:1"],
  ["C", "m:A5:1 G5:1 E5:1 C6:2 G5:1"],
  ["D7", "F#5:1 A5:1 A5:1 C6:1 B5:1 A5:1"],
  ["G", "B5:1 A#5:1 B5:1 G5:2 r:1"],
  ["C", "m:E5:1 G5:1 C6:1 A5:1 G5:1 E5:1"],
  ["G", "m:D5:1 G5:1 B5:1 D6:2 B5:1"],
  ["D7", "C6:1 A5:1 F#5:1 D5:1 E5:1 F#5:1"],
  ["G", "G5:4 r:2"],
];
// The second time home: the goat has learnt the tune and decorates it.
// prettier-ignore
const A3 = [
  ["G", "D5:1 G5:1 G5:1 B5:1 A5:1 G5:1"],
  ["C", "A5:1 G5:1 E5:1 G5:1 F#5:1 E5:1"],
  A[2],
  ["G", "m:B5:1 A#5:1 B5:1 G5:1 r:1 D5:1"],
  A[4],
  ["Em", "B5:2 G5:1 E5:2 G5:1"],
  ["Am", "m:A5:1 B5:1 C6:1 A5:1 G5:1 E5:1"],
  ["D", "m:F#5:1 D5:1 F#5:1 A5:2 r:1"],
  ["G", "m:D5:1 G5:1 G5:1 B5:2 G5:1"],
  ["C", "m:A5:1 G5:1 E5:1 G5:2 E5:1"],
  ["D7", "F#5:1 A5:1 A5:1 C6:2 A5:1"],
  ["G", "B5:1 A#5:1 B5:1 G5:2 r:1"],
  A[12],
  A[13],
  ["D7", "m:C6:1 A5:1 F#5:1 A5:1 F#5:1 D5:1"],
  ["G", "G5:2 B5:1 G5:2 r:1"],
];
// B: the track rolls on. Longer recorder lines over a broken chord.
// prettier-ignore
const B = [
  ["Em", "E5:2 F#5:1 G5:2 B5:1"],
  ["C", "C6:3 G5:2 r:1"],
  ["G", "D5:2 E5:1 G5:2 B5:1"],
  ["D", "A5:3 F#5:2 r:1"],
  ["Em", "E5:2 F#5:1 G5:2 B5:1"],
  ["C", "C6:2 B5:1 A5:2 G5:1"],
  ["D", "F#5:1 G5:1 A5:1 B5:1 A5:1 G5:1"],
  ["D", "A5:4 r:2"],
  ["Em", "m:B5:2 A5:1 G5:2 E5:1"],
  ["C", "m:G5:1 E5:1 G5:1 C6:2 r:1"],
  ["G", "D5:2 E5:1 G5:2 B5:1"],
  ["D", "A5:3 D5:2 r:1"],
  ["C", "E5:1 G5:1 E5:1 C6:2 G5:1"],
  ["G", "D5:1 G5:1 D5:1 B5:2 G5:1"],
  ["D7", "m:C6:1 B5:1 A5:1 F#5:1 E5:1 D5:1"],
  ["G", "m:G5:2 r:1 D5:1 E5:1 F#5:1"],
];
// C: the caverns. The hook in E minor, low and far off, then a slow recorder line.
// prettier-ignore
const C = [
  ["Em", "m:B4:1 E5:1 E5:1 G5:2 E5:1"],
  ["C", "m:G5:1 E5:1 C5:1 E5:2 C5:1"],
  ["B7", "m:D#5:1 F#5:1 F#5:1 A5:2 F#5:1"],
  ["Em", "m:G5:1 F#5:1 G5:1 E5:2 r:1"],
  ["Em", "m:B4:1 E5:1 E5:1 G5:2 E5:1"],
  ["Am", "m:A5:1 G5:1 E5:1 C5:2 E5:1"],
  ["B7", "m:D#5:1 F#5:1 A5:1 B5:2 A5:1"],
  ["Em", "m:G5:1 F#5:1 D#5:1 E5:2 r:1"],
  ["Am", "E5:3 C5:3"],
  ["Em", "B4:3 G5:3"],
  ["Am", "A5:3 E5:3"],
  ["B7", "F#5:5 r:1"],
  ["C", "G5:3 E5:3"],
  ["Am", "A5:3 C6:3"],
  ["D", "A5:3 F#5:3"],
  ["D7", "m:D5:1 E5:1 F#5:1 A5:1 F#5:1 E5:1"],
];
// B': the big hills. The broadest part.
// prettier-ignore
const B2 = [
  ["G", "D5:3 B5:3"],
  ["C", "A5:2 G5:1 E5:3"],
  ["G", "D5:3 G5:3"],
  ["D", "A5:5 r:1"],
  ["Em", "B5:3 G5:3"],
  ["C", "C6:2 B5:1 G5:3"],
  ["D", "F#5:3 A5:3"],
  ["D7", "C6:2 A5:1 F#5:2 D5:1"],
  ["G", "D5:3 B5:3"],
  ["C", "C6:3 G5:3"],
  ["G", "D6:2 B5:1 G5:3"],
  ["D", "A5:5 r:1"],
  ["C", "E5:3 G5:3"],
  ["G", "B5:3 D5:3"],
  ["D7", "F#5:2 G5:1 A5:2 C6:1"],
  ["G", "B5:3 G5:2 r:1"],
];
// Home: A again, with the marimba joining under the recorder and a last stamp that leads round.
// prettier-ignore
const HOME = [
  ...A.slice(0, 12),
  ["C", "E5:1 G5:1 C6:1 A5:1 G5:1 E5:1"],
  ["G", "D5:1 G5:1 B5:1 D6:2 B5:1"],
  ["D7", "C6:1 B5:1 A5:1 F#5:1 A5:1 F#5:1"],
  ["G", "G5:2 D5:1 G5:1 r:2"],
];

// bass: "two" (oom-pah), "walk", "one". pah: off beat chords. roll: broken chord. knock: wood pattern.
// double: marimba under the recorder.
// prettier-ignore
export const SECTIONS = [
  { name: "A",  bars: A,    bass: "two",  pah: 1,   knock: "lilt", level: 0.92 },
  { name: "A'", bars: A2,   bass: "walk", pah: 1,   knock: "lilt", level: 0.95 },
  { name: "B",  bars: B,    bass: "two",  pah: 0,   roll: 1, knock: "rail", level: 0.9 },
  { name: "A''", bars: A3,  bass: "two",  pah: 1,   knock: "lilt", level: 0.95 },
  { name: "C",  bars: C,    bass: "one",  pah: 0,   knock: "drip", level: 0.75 },
  { name: "B'", bars: B2,   bass: "walk", pah: 0.8, roll: 0.7, knock: "big", double: 0.5, level: 1.05 },
  { name: "A",  bars: HOME, bass: "walk", pah: 1,   knock: "rail", double: 0.35, level: 1 },
];

/** Wood hits: [eighth, which, gain]. */
const KNOCKS = {
  lilt: [
    [3, "tock", 0.7],
    [5, "tick", 0.45],
  ],
  rail: [
    [0, "tock", 0.6],
    [2, "tick", 0.35],
    [3, "tock", 0.45],
    [5, "tick", 0.35],
  ],
  drip: [[4, "drip", 0.5]],
  big: [
    [0, "drum", 0.7],
    [3, "drum", 0.4],
    [5, "tick", 0.4],
  ],
};

const SEMI = {
  C: 0,
  "C#": 1,
  D: 2,
  "D#": 3,
  E: 4,
  "F#": 6,
  G: 7,
  A: 9,
  "A#": 10,
  B: 11,
};
export function parseBar(text) {
  const marimba = text.startsWith("m:");
  let at = 0;
  const notes = [];
  for (const tok of text.slice(marimba ? 2 : 0).split(" ")) {
    const [name, len] = tok.split(":");
    if (name !== "r") {
      const m = /^([A-G]#?)(\d)$/.exec(name);
      notes.push({ at, len: +len, name, midi: 12 * (+m[2] + 1) + SEMI[m[1]] });
    }
    at += +len;
  }
  if (at !== 6) throw new Error(`bar of ${at} eighths: ${text}`);
  return { marimba, notes };
}

/** Every event of the tune: { inst, midi, t, len (s), g, pan }. */
export function score() {
  const rng = rngOf(171);
  const out = [];
  // The jig's lilt: the middle eighth of each three comes a hair late. Then a little human unevenness.
  const time = (bar, at) =>
    (bar * 6 + at) * EIGHTH + (at % 3 === 1 ? 0.007 : 0) + rng() * 0.01;
  const ACC = [1.12, 0.8, 0.86, 1, 0.8, 0.9];
  let bar = 0;
  let sectionAt = 0;
  for (const s of SECTIONS) {
    s.bars.forEach(([name, text], i) => {
      const chord = CHORDS[name];
      const next = s.bars[i + 1] ? CHORDS[s.bars[i + 1][0]] : null;
      // Each four bar phrase leans into its middle.
      const swell = s.level * [0.95, 1, 1.05, 0.97][i % 4];
      const put = (inst, midi, at, len, g, pan) =>
        out.push({
          inst,
          midi,
          t: time(bar, at),
          len: len * EIGHTH,
          g: g * swell * (0.9 + rng() * 0.2),
          pan,
        });
      const { marimba, notes } = parseBar(text);
      for (const n of notes) {
        const a = ACC[n.at];
        if (marimba)
          put(
            "marimba",
            n.midi,
            n.at,
            n.len,
            (s.name === "C" ? 0.38 : 0.46) * a,
            -0.22,
          );
        else {
          put("recorder", n.midi, n.at, n.len, 0.52 * a, 0.18);
          // The marimba leans on the recorder's beats, an octave under in the big hills.
          if (s.double && n.at % 3 === 0)
            put("marimba", n.midi - 12, n.at, n.len, 0.34 * s.double, -0.22);
        }
      }
      // Bass.
      put("bass", chord.low, 0, s.bass === "one" ? 6 : 2, 0.2, 0);
      if (s.bass === "two") put("bass", chord.alt, 3, 2, 0.15, 0);
      if (s.bass === "walk") {
        put("bass", chord.alt, 3, 2, 0.15, 0);
        // A step into the next bar's root, every other bar.
        if (next && i % 2 === 1 && next.low !== chord.low)
          put(
            "bass",
            next.low + (next.low > chord.low ? -2 : 2),
            5,
            1,
            0.11,
            0,
          );
      }
      if (s.pah)
        for (const at of [2, 5])
          for (const m of chord.pah)
            put("marimba", m, at, 1, (at === 2 ? 0.12 : 0.1) * s.pah, 0.32);
      if (s.roll) {
        const [a, b] = chord.pah;
        [a, b, a + 12, b].forEach((m, k) =>
          put(
            "marimba",
            m,
            [1, 2, 4, 5][k],
            1,
            0.1 * s.roll,
            k % 2 ? 0.4 : 0.22,
          ),
        );
      }
      for (const [at, which, g] of KNOCKS[s.knock]) {
        // The drips come every other bar; each eighth bar the lilt gets a double knock.
        if (which === "drip" && i % 2 === 0) continue;
        put(
          which,
          0,
          at,
          1,
          g * 0.8,
          which === "tick" ? 0.45 : which === "drum" ? -0.1 : -0.4,
        );
      }
      if (i % 8 === 7 && s.knock !== "drip") {
        put("tick", 0, 4, 1, 0.5, 0.45);
        put("tick", 0, 4.5, 1, 0.4, 0.45);
      }
      bar++;
    });
    sectionAt += s.bars.length;
  }
  return { notes: out, seconds: sectionAt * 6 * EIGHTH };
}

/** Recorded wood, by the names used above: [source, playback rate, longest seconds, low pass Hz]. */
const WOOD = {
  tock: [369710, 1.25, 0.16, 2600],
  tick: [369710, 1.9, 0.09, 3500],
  drum: [375696, 1, 0.35, 1800],
  drip: [369710, 2.5, 0.2, 4000],
};
/** The alto recorder samples sit a little off key: semitones to add so they are in tune. */
const TUNING = { 67: 0.23, 72: 0.13, 83: 0.08, 86: -0.15 };

const nearest = (keys, midi) =>
  keys
    .map(Number)
    .reduce((a, k) => (Math.abs(k - midi) < Math.abs(a - midi) ? k : a));
const keysOf = (instruments, inst) =>
  instruments[inst === "recorder" ? "alto" : "marimba"];

/** The sample ids the tune is read from, for the licence ledger. */
export function SOURCES(instruments) {
  const used = new Set();
  for (const { inst, midi } of score().notes) {
    if (WOOD[inst]) used.add(WOOD[inst][0]);
    else {
      const keys = keysOf(instruments, inst);
      used.add(keys[nearest(Object.keys(keys), midi)]);
    }
  }
  return used;
}

/** Where a sample starts to sound, and where it has reached 70 percent of its level. */
function landmarks(x) {
  const peak = x.reduce((a, v) => Math.max(a, Math.abs(v)), 1e-9);
  const on = x.findIndex((v) => Math.abs(v) > peak * 0.05);
  const w = Math.round(0.01 * SR);
  const env = [];
  for (let i = on; i + w < Math.min(x.length, on + 2 * SR); i += w) {
    let s = 0;
    for (let k = i; k < i + w; k++) s += x[k] * x[k];
    env.push(Math.sqrt(s / w));
  }
  const top = Math.max(...env);
  const full =
    on +
    Math.max(
      0,
      env.findIndex((v) => v > top * 0.7),
    ) *
      w;
  let s = 0;
  for (let k = full; k < full + SR && k < x.length; k++) s += x[k] * x[k];
  return { peak, on, full, rms: Math.sqrt(s / SR) };
}

/**
 * One note. The marimba rings from its strike. The recorder is read from where it already speaks, with
 * its own quick breath, a little scoop up to the pitch and, on longer notes, a wobble.
 */
function voice(x, mark, semis, len, breath) {
  const ring = breath ? len * 0.92 : Math.min(len + 0.45, 1.3);
  const y = new Float32Array(secs(ring));
  const base = 2 ** (semis / 12);
  const attack = secs(breath ? 0.018 : 0.002);
  const release = breath ? secs(Math.min(0.06, ring / 3)) : secs(ring * 0.5);
  let p = breath ? mark.full : Math.max(0, mark.on - secs(0.002));
  const level = breath ? 0.28 / mark.rms : 1 / mark.peak;
  for (let i = 0; i < y.length; i++) {
    const t = i / SR;
    let cents = 0;
    if (breath) {
      cents = -35 * Math.max(0, 1 - t / 0.045);
      if (len > 0.3)
        cents +=
          11 *
          Math.min(1, Math.max(0, t - 0.12) / 0.15) *
          Math.sin(2 * Math.PI * 5.6 * t);
    }
    const k = Math.floor(p);
    if (k + 1 >= x.length) break;
    let v = (x[k] + (x[k + 1] - x[k]) * (p - k)) * level;
    if (i < attack) v *= i / attack;
    const left = y.length - 1 - i;
    if (left < release) v *= Math.sin(((left / release) * Math.PI) / 2) ** 2;
    y[i] = v;
    p += base * 2 ** (cents / 1200);
  }
  return y;
}

/**
 * Render the loop as [left, right] from `source(id)` (mono samples) and the sampled instruments. Tails
 * wrap to the start and the filters run over the loop twice: no seam.
 */
export function renderCart({ source, instruments }) {
  const { notes, seconds } = score();
  const bus = [zeros(secs(seconds)), zeros(secs(seconds))];
  const marks = new Map();
  const mark = (id) => {
    if (!marks.has(id)) marks.set(id, landmarks(source(id)));
    return marks.get(id);
  };
  const cache = new Map();
  const wood = (which) => {
    const [id, r, max, cutoff] = WOOD[which];
    const src = source(id);
    const m = mark(id);
    const y = voice(src, m, 12 * Math.log2(r), max, false).slice(0, secs(max));
    const out = lp(y, cutoff, 0.7);
    for (let i = 0; i < secs(0.02); i++)
      out[out.length - 1 - i] *= i / secs(0.02);
    return out;
  };
  for (const { inst, midi, t, len, g, pan } of notes) {
    const key = `${inst} ${midi} ${len.toFixed(2)}`;
    if (!cache.has(key)) {
      if (WOOD[inst]) cache.set(key, wood(inst));
      else {
        const keys = keysOf(instruments, inst);
        const near = nearest(Object.keys(keys), midi);
        const breath = inst === "recorder";
        const semis = midi - near + (breath ? TUNING[near] : 0);
        cache.set(
          key,
          voice(source(keys[near]), mark(keys[near]), semis, len, breath),
        );
      }
    }
    const buf = cache.get(key);
    addInto(bus[0], buf, secs(t), g * Math.min(1, 1 - pan), true);
    addInto(bus[1], buf, secs(t), g * Math.min(1, 1 + pan), true);
  }
  return bus.map((x) => {
    const wet = reverb(x, { wet: 0.17, room: 0.72, damp: 0.55, loop: true });
    const twice = new Float32Array(wet.length * 2);
    twice.set(wet, 0);
    twice.set(wet, wet.length);
    return dcBlock(lp(twice, 7500, 0.7).slice(wet.length));
  });
}
