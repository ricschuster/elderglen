// Writes the "Recordings" table of docs/audio/LICENCES.md from recorded.mjs and recorded-sources.json,
// so the ledger always names the files each source is really in. Fails on a source with no entry, on an
// entry nothing uses, and on any licence but CC0 and CC-BY. Usage: node scripts/audio/ledger.mjs
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { SFX, AMBIENT, INSTRUMENTS } from "./recorded.mjs";
import { SOURCES as LANTERN } from "./music/lantern.mjs";
import { SOURCES as CART } from "./music/cart.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const { sources } = JSON.parse(
  readFileSync(join(here, "recorded-sources.json"), "utf8"),
);
const uses = new Map();
const add = (src, file) =>
  uses.set(src, (uses.get(src) ?? new Set()).add(file));
for (const [id, d] of Object.entries(SFX))
  d.v.forEach((layers, i) => {
    const file = `sfx/${id}${d.v.length > 1 ? `_${i + 1}` : ""}.ogg`;
    for (const [kind, inst, midi] of layers) {
      if (kind !== "note") {
        add(kind, file);
        continue;
      }
      const keys = Object.keys(INSTRUMENTS[inst]).map(Number);
      const near = keys.reduce((a, k) =>
        Math.abs(k - midi) < Math.abs(a - midi) ? k : a,
      );
      add(INSTRUMENTS[inst][near], file);
    }
  });
for (const [id, a] of Object.entries(AMBIENT)) add(a.src, `ambient/${id}.ogg`);
// The lantern box tune: which samples its notes are read from.
for (const src of LANTERN(INSTRUMENTS)) add(src, "music/lantern-box.ogg");
for (const src of CART(INSTRUMENTS)) add(src, "music/runaway-cart.ogg");

const cell = (s) => s.replace(/\|/g, "/").replace(/([*_[\]<>])/g, "\\$1");
const rows = [...uses]
  .sort(([a], [b]) => a - b)
  .map(([src, files]) => {
    const s = sources[src];
    if (!s) throw new Error(`source ${src} is not in recorded-sources.json`);
    if (!/^(CC0|CC-BY [\d.]+)$/.test(s.licence))
      throw new Error(`source ${src}: licence ${s.licence} is not allowed`);
    return `| ${[...files].join(", ").replace(/_/g, "\\_")} | ${cell(s.title)} | ${cell(s.author)} | ${s.licence} | <${s.url}> |`;
  });
for (const id of Object.keys(sources))
  if (!uses.has(Number(id))) throw new Error(`source ${id} is not used`);

const path = join(here, "..", "..", "docs", "audio", "LICENCES.md");
const START = "<!-- recordings: written by scripts/audio/ledger.mjs -->";
const END = "<!-- recordings end -->";
const text = readFileSync(path, "utf8");
const a = text.indexOf(START);
const b = text.indexOf(END);
if (a < 0 || b < a) throw new Error("LICENCES.md has no recordings block");
writeFileSync(
  path,
  `${text.slice(0, a)}${START}\n\n| Files | Title | Author | Licence | Source URL |\n| --- | --- | --- | --- | --- |\n${rows.join("\n")}\n\n${text.slice(b)}`,
);
console.log(`${rows.length} recordings in the ledger`);
