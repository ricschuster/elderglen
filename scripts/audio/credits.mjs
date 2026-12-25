// Rebuilds src/content/audio-credits.json (shown in Options): one entry per music track of the ledger, one
// per CC-BY recording (its licence asks for title, author, licence, link and a note of the change), and
// one thank you for all CC0 recordings together.
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const rows = readFileSync(join(root, "docs", "audio", "LICENCES.md"), "utf8")
  .split("\n")
  .filter((l) => l.startsWith("| music/"))
  .map((l) =>
    l
      .trim()
      .replace(/^\||\|$/g, "")
      .split("|")
      .map((c) => c.trim()),
  )
  .map(([file, title, author, licence, url]) => ({
    file,
    title,
    author,
    licence,
    url: url.replace(/^<|>$/g, ""),
  }));
const { sources } = JSON.parse(
  readFileSync(join(root, "scripts/audio/recorded-sources.json"), "utf8"),
);
const all = Object.values(sources);
for (const s of all.filter((s) => s.licence !== "CC0"))
  rows.push({
    file: "sfx",
    title: s.title.replace(/\.(wav|mp3|aiff?|ogg)$/i, ""),
    author: s.author,
    licence: `${s.licence}, edited, ${s.url.replace(/^https:\/\/|\/$/g, "")}`,
    url: s.url,
  });
const free = all.filter((s) => s.licence === "CC0");
rows.push({
  file: "sfx",
  title: `${free.length} more sounds`,
  author: `${new Set(free.map((s) => s.author)).size} people on Freesound, from the FSD50K collection`,
  licence: "CC0",
  url: "https://zenodo.org/records/4060432",
});
const out = {
  _note:
    "Shown by Options > Sound credits. Generated from docs/audio/LICENCES.md and scripts/audio/recorded-sources.json by scripts/audio/credits.mjs. CC-BY files must be listed; CC0 ones are thanked.",
  credits: rows,
};
writeFileSync(
  join(root, "src", "content", "audio-credits.json"),
  JSON.stringify(out, null, 2) + "\n",
);
console.log(`${rows.length} credits`);
