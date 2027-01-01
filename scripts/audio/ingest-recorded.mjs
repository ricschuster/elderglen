// Renders the recorded effects and ambient loops (recorded.mjs) from the source recordings.
// Usage: node scripts/audio/ingest-recorded.mjs <folder with <freesound id>.wav> [--only id,id]
// The folder is not in the repo: `recorded-sources.json` says where each source comes from.
// Per effect: cut, filter, mix, trim the head so the sound lands on the action, fade, set every file to
// one loudness (so `gain` in the recipe is the level in the game), encode. Per loop: cut, filter, cross
// fade the tail into the head, set to the target LUFS. Records the slots in external.json, which
// build.mjs reads, so a build never renders over them. Run build.mjs afterwards (it writes the manifest).
// The two small games' tunes (music/lantern.mjs, music/cart.mjs) are our own notes on the sampled
// instruments, made here too.
import { readFileSync, writeFileSync, existsSync, rmSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { SR, LOOP_PAD, dcBlock, padLoop } from "./lib/dsp.mjs";
import { decodeFile, encodeOgg, measureLufs } from "./lib/encode.mjs";
import { SFX, AMBIENT, INSTRUMENTS } from "./recorded.mjs";
import { renderLantern } from "./music/lantern.mjs";
import { renderCart } from "./music/cart.mjs";
import { DEFS_A } from "./sfx/defs-a.mjs";
import { DEFS_B } from "./sfx/defs-b.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, "..", "..", "public", "audio");
const [dir] = process.argv.slice(2);
const oi = process.argv.indexOf("--only");
const only = oi > 0 ? process.argv[oi + 1].split(",") : null;
if (!dir) {
  console.error("usage: ingest-recorded.mjs <source folder> [--only id,id]");
  process.exit(2);
}
/** Loudest 100 ms of every effect file, and the peak that may cost (encodeOgg rounds off above -3.6). */
const LEVEL_DB = -17;
const PEAK_DB = -1;

const cache = new Map();
const source = (id) => {
  if (!cache.has(id)) cache.set(id, decodeFile(join(dir, `${id}.wav`), 1, SR));
  return cache.get(id);
};
const peakOf = (x) => x.reduce((a, v) => Math.max(a, Math.abs(v)), 1e-9);
/** Second order Butterworth low or high pass (stable up to half the sample rate). */
function biquad(x, fc, mode) {
  const w = (2 * Math.PI * fc) / SR;
  const c = Math.cos(w);
  const al = Math.sin(w) / Math.SQRT2;
  const k = mode === "lp" ? 1 - c : 1 + c;
  const b0 = k / 2 / (1 + al);
  const b1 = (mode === "lp" ? k : -k) / (1 + al);
  const a1 = (-2 * c) / (1 + al);
  const a2 = (1 - al) / (1 + al);
  const y = new Float32Array(x.length);
  let z1 = 0;
  let z2 = 0;
  for (let i = 0; i < x.length; i++) {
    y[i] = b0 * x[i] + z1;
    z1 = b1 * x[i] - a1 * y[i] + z2;
    z2 = b0 * x[i] - a2 * y[i];
  }
  return y;
}
/** Two passes each, 24 dB per octave, so rumble and hiss are gone, not only lower. */
function filter(x, { hp, lp }) {
  if (hp) x = biquad(biquad(x, hp, "hp"), hp, "hp");
  if (lp) x = biquad(biquad(x, lp, "lp"), lp, "lp");
  return x;
}
/** Read a stretch at a playback rate, by linear interpolation. */
function cut(src, at, len, r = 1) {
  const n = Math.min(
    Math.round((len / r) * SR),
    Math.floor((src.length - at * SR) / r) - 1,
  );
  const y = new Float32Array(Math.max(0, n));
  for (let i = 0; i < n; i++) {
    const p = at * SR + i * r;
    const k = Math.floor(p);
    y[i] = src[k] + (src[k + 1] - src[k]) * (p - k);
  }
  return y;
}
function fade(x, fiMs, foMs) {
  const a = Math.min(x.length >> 1, Math.round((fiMs / 1000) * SR));
  const b = Math.min(x.length >> 1, Math.round((foMs / 1000) * SR));
  for (let i = 0; i < a; i++) x[i] *= i / a;
  for (let i = 0; i < b; i++)
    x[x.length - 1 - i] *= Math.sin(((i / b) * Math.PI) / 2) ** 2;
  return x;
}
function layer(l) {
  let x, o;
  if (l[0] === "note") {
    const [, inst, midi, opt] = l;
    o = opt;
    const keys = Object.keys(INSTRUMENTS[inst]).map(Number);
    const near = keys.reduce((a, k) =>
      Math.abs(k - midi) < Math.abs(a - midi) ? k : a,
    );
    const src = source(INSTRUMENTS[inst][near]);
    const thr = peakOf(src) * 0.05;
    const on = Math.max(
      0,
      src.findIndex((v) => Math.abs(v) > thr) / SR - 0.004,
    );
    const r = 2 ** ((midi - near) / 12);
    x = fade(cut(src, on, o.d * r, r), 2, o.d * 550);
  } else {
    const [src, at, len, opt] = l;
    o = opt;
    x = cut(source(src), at, len, o.r ?? 1);
    x = fade(filter(x, o), o.fi ?? 3, o.fo ?? Math.min(80, len * 400));
  }
  const g = 10 ** ((o.g ?? 0) / 20) / peakOf(x);
  return { x: x.map((v) => v * g), at: Math.round((o.t ?? 0) * SR) };
}
/** Loudest 100 ms in dB, with the low end taken down roughly as the ear does (A curve). */
function level(x) {
  const y = biquad(x, 400, "hp");
  const w = Math.round(0.1 * SR);
  let s = 0;
  let best = 0;
  for (let i = 0; i < y.length; i++) {
    s += y[i] ** 2 - (i >= w ? y[i - w] ** 2 : 0);
    best = Math.max(best, s);
  }
  return 10 * Math.log10(best / w + 1e-12);
}
function mix(layers) {
  const ls = layers.map(layer);
  const y = new Float32Array(Math.max(...ls.map((l) => l.at + l.x.length)));
  for (const { x, at } of ls)
    for (let i = 0; i < x.length; i++) y[at + i] += x[i];
  dcBlock(y);
  // Head trim: start 4 ms before the sound first reaches a twentieth of its peak.
  const thr = peakOf(y) * 0.05;
  const on = y.findIndex((v) => Math.abs(v) > thr);
  let end = y.length;
  while (end > on && Math.abs(y[end - 1]) < thr * 0.04) end--;
  return fade(y.slice(Math.max(0, on - Math.round(0.004 * SR)), end), 2, 8);
}

const extPath = join(here, "external.json");
const ext = JSON.parse(readFileSync(extPath, "utf8"));
ext.sfx ??= {};
ext.ambient ??= {};
const defs = new Map([...DEFS_A, ...DEFS_B].map((d) => [d.id, d]));
for (const id of defs.keys())
  if (!SFX[id]) throw new Error(`no recorded recipe for ${id}`);
for (const [id, d] of Object.entries(SFX)) {
  if (only && !only.includes(id)) continue;
  // An id with no synthesised fallback names its own cooldown.
  const cooldownMs = d.cooldownMs ?? defs.get(id)?.cooldownMs;
  if (!cooldownMs) throw new Error(`unknown effect id ${id}`);
  for (const f of [
    `${id}.ogg`,
    ...[1, 2, 3, 4, 5].map((v) => `${id}_${v}.ogg`),
  ])
    if (existsSync(join(out, "sfx", f))) rmSync(join(out, "sfx", f));
  const takes = d.v.map(mix);
  // One level for all takes of an id: the loudest every take can reach.
  const db = Math.min(
    LEVEL_DB,
    ...takes.map((x) => level(x) + PEAK_DB - 20 * Math.log10(peakOf(x))),
  );
  const files = takes.map((x, i) => {
    const f = `sfx/${id}${takes.length > 1 ? `_${i + 1}` : ""}.ogg`;
    encodeOgg(x, join(out, f), { q: 4, gainDb: db - level(x) });
    return f;
  });
  ext.sfx[id] = {
    files,
    gain: +Math.min(1, 10 ** ((d.db - db) / 20)).toFixed(2),
    pitch: d.pitch ?? 0,
    gainJitter: d.gainJitter ?? 0,
    cooldownMs,
  };
}
for (const [id, a] of Object.entries(AMBIENT)) {
  if (only && !only.includes(id)) continue;
  const x = filter(cut(source(a.src), a.at, a.len), a);
  const xf = Math.round(2 * SR);
  const L = x.length - xf;
  const y = x.slice(xf);
  for (let i = 0; i < xf; i++) {
    const t = ((i / xf) * Math.PI) / 2;
    y[L - xf + i] = x[L + i] * Math.cos(t) + x[i] * Math.sin(t);
  }
  dcBlock(y);
  if (a.tame) {
    // Round off the sharpest snaps so a loop never clicks at the player.
    const k = 7 * Math.sqrt(y.reduce((s, v) => s + v * v, 0) / y.length);
    for (let i = 0; i < y.length; i++) y[i] = k * Math.tanh(y[i] / k);
  }
  const { lufs } = measureLufs(y);
  encodeOgg(padLoop(y), join(out, "ambient", `${id}.ogg`), {
    q: 3,
    gainDb: a.level - lufs,
  });
  ext.ambient[id] = {
    file: `ambient/${id}.ogg`,
    gain: a.gain,
    loopStart: LOOP_PAD,
    loopEnd: +(LOOP_PAD + y.length / SR).toFixed(4),
  };
}
/** A small game's own tune: a seamless stereo loop with its entry in external.json. */
function writeTune(id, channels) {
  const [left, right] = channels.map((x) => padLoop(x));
  const both = new Float32Array(left.length * 2);
  for (let i = 0; i < left.length; i++) {
    both[i * 2] = left[i];
    both[i * 2 + 1] = right[i];
  }
  const { lufs } = measureLufs(both, 2);
  // A little under the other tracks (-18), so the soft effects stay clear of the tune.
  encodeOgg(both, join(out, "music", `${id}.ogg`), {
    ch: 2,
    q: 4,
    gainDb: -19 - lufs,
  });
  ext.music[id] = {
    file: `music/${id}.ogg`,
    gain: 1,
    loop: true,
    loopStart: LOOP_PAD,
    loopEnd: +(left.length / SR - LOOP_PAD).toFixed(4),
    source: "sampled",
  };
}
if (!only || only.includes("lantern-box")) {
  // A note is levelled to the same peak whatever its sample, cached: the tune repeats itself.
  const notes = new Map();
  const note = (inst, midi, d) => {
    const key = `${inst} ${midi} ${d}`;
    if (!notes.has(key)) notes.set(key, layer(["note", inst, midi, { d }]).x);
    return notes.get(key);
  };
  writeTune(
    "lantern-box",
    renderLantern({
      note,
      click: layer([406270, 0, 0.08, { hp: 200, lp: 2500 }]).x,
    }),
  );
}
if (!only || only.includes("runaway-cart"))
  writeTune("runaway-cart", renderCart({ source, instruments: INSTRUMENTS }));
writeFileSync(extPath, JSON.stringify(ext, null, 2) + "\n");
console.log(
  `${Object.keys(ext.sfx).length} effects, ${Object.keys(ext.ambient).length} loops recorded`,
);
