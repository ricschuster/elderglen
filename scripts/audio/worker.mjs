// One render task, run in a worker thread by build.mjs.
import { parentPort } from "node:worker_threads";
import { join } from "node:path";
import { writeFileSync } from "node:fs";
import {
  rngOf,
  normalisePeak,
  declick,
  dcBlock,
  scale,
  dbToGain,
  padLoop,
  LOOP_PAD,
  SR,
} from "./lib/dsp.mjs";
import { encodeOgg, measureLufs } from "./lib/encode.mjs";
import { DEFS_A } from "./sfx/defs-a.mjs";
import { DEFS_B } from "./sfx/defs-b.mjs";
import { AMBIENT, loopify } from "./sfx/ambient.mjs";
import { renderTrack } from "./music/compose.mjs";
import { TRACKS } from "./music/tracks.mjs";
import { LANTERN_SFX } from "./sfx/lantern.mjs";
import { renderLantern } from "./music/lantern.mjs";
import { LEVEL_DB, PEAK_DB, level, peakAbs } from "./lib/level.mjs";

const hash = (s) =>
  [...s].reduce((a, c) => (Math.imul(a, 31) + c.charCodeAt(0)) >>> 0, 7);

/** A little under the other tracks (-18), so the soft jump stays clear of the bright tune. */
const LANTERN_LUFS = -19;

parentPort.on("message", ({ kind, id, outDir }) => {
  try {
    const result = run(kind, id, outDir);
    parentPort.postMessage({ ok: true, kind, id, ...result });
  } catch (e) {
    parentPort.postMessage({
      ok: false,
      kind,
      id,
      error: String(e.stack ?? e),
    });
  }
});

function run(kind, id, outDir) {
  if (kind === "sfx") {
    const def = [...DEFS_A, ...DEFS_B].find((d) => d.id === id);
    const files = [];
    for (let v = 0; v < def.variants; v++) {
      const rng = rngOf(hash(id) + v * 7919);
      let x = def.render({ rng, v });
      dcBlock(x);
      declick(x, 1, 6);
      normalisePeak(x, def.peakDb);
      const name = def.variants > 1 ? `${id}_${v + 1}.ogg` : `${id}.ogg`;
      encodeOgg(x, join(outDir, "sfx", name), { q: 4 });
      files.push(`sfx/${name}`);
    }
    return { files };
  }
  if (kind === "lantern-sfx") {
    const def = LANTERN_SFX.find((d) => d.id === id);
    const takes = Array.from({ length: def.variants }, (_, v) => {
      const x = def.render({ rng: rngOf(hash(id) + v * 7919), v });
      dcBlock(x);
      // As the recorded effects: start where the sound reaches a twentieth of its peak.
      const thr = peakAbs(x) * 0.05;
      const on = x.findIndex((s) => Math.abs(s) > thr);
      const cut = x.slice(Math.max(0, on - Math.round(0.004 * SR)));
      declick(cut, 3, 8);
      return cut;
    });
    // Levelled like the recorded effects: one file level for all takes, `gain` brings it to `db`.
    const db = Math.min(
      LEVEL_DB,
      ...takes.map((x) => level(x) + PEAK_DB - 20 * Math.log10(peakAbs(x))),
    );
    const files = takes.map((x, v) => {
      const f = `sfx/${id}${def.variants > 1 ? `_${v + 1}` : ""}.ogg`;
      encodeOgg(x, join(outDir, f), { q: 4, gainDb: db - level(x) });
      return f;
    });
    return { files, gain: +Math.min(1, 10 ** ((def.db - db) / 20)).toFixed(2) };
  }
  if (kind === "lantern-music") {
    const [left, right] = renderLantern();
    const pad = [padLoop(left), padLoop(right)];
    const both = new Float32Array(pad[0].length * 2);
    for (let i = 0; i < pad[0].length; i++) {
      both[i * 2] = pad[0][i];
      both[i * 2 + 1] = pad[1][i];
    }
    const { lufs } = measureLufs(both, 2);
    encodeOgg(both, join(outDir, "music", `${id}.ogg`), {
      ch: 2,
      q: 4,
      gainDb: LANTERN_LUFS - lufs,
    });
    return {
      files: [`music/${id}.ogg`],
      loopStart: LOOP_PAD,
      loopEnd: LOOP_PAD + left.length / SR,
    };
  }
  if (kind === "ambient") {
    const def = AMBIENT.find((d) => d.id === id);
    const rng = rngOf(hash(id));
    const bed = def.render(rng);
    const xf = Math.round(2.0 * 44100);
    let x = loopify(
      bed.length > def.seconds * 44100
        ? bed.slice(0, Math.round(def.seconds * 44100) + xf)
        : bed,
      xf,
    );
    dcBlock(x);
    const { lufs } = measureLufs(x);
    encodeOgg(padLoop(x), join(outDir, "ambient", `${id}.ogg`), {
      q: 3,
      gainDb: def.level - lufs,
    });
    return {
      files: [`ambient/${id}.ogg`],
      loopStart: LOOP_PAD,
      loopEnd: LOOP_PAD + x.length / SR,
    };
  }
  if (kind === "music") {
    const t = TRACKS.find((d) => d.id === id);
    let x = renderTrack(t);
    dcBlock(x);
    const { lufs } = measureLufs(x);
    const isLoop = t.loop !== false;
    encodeOgg(isLoop ? padLoop(x) : x, join(outDir, "music", `${id}.ogg`), {
      q: 4,
      gainDb: (t.lufs ?? -18) - lufs,
    });
    return isLoop
      ? {
          files: [`music/${id}.ogg`],
          loopStart: LOOP_PAD,
          loopEnd: LOOP_PAD + x.length / SR,
        }
      : { files: [`music/${id}.ogg`] };
  }
  throw new Error(`unknown kind ${kind}`);
}
export { writeFileSync, scale, dbToGain };
