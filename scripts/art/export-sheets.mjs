// Seed the 16 by 16 art sheets from the code painters (note 115 step 2, decision 5).
//
//   npm run art:seed              write the sheets and name files under art/
//   npm run art:seed -- --force   overwrite sheets that already exist
//   npm run art:seed -- --list    print what would be written, write nothing
//   npm run art:seed -- --verify  prove the sheets look the same as the painters
//
// One time only: after seeding, the sheets are the source and this script is not run again
// over them (as with the map generators, ADR 0014). It runs the game in a headless browser,
// with the seeded folders' PNGs blocked so the painters make every picture, reads each painted
// canvas texture and writes it into a sheet. It needs the dev server on port 5173 (it reuses
// a running one, or starts one and stops it after).
import { spawn } from "node:child_process";
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { launch, log, GAME_URL } from "../playtest/lib.mjs";

const root = fileURLToPath(new URL("../../", import.meta.url));
const args = new Set(process.argv.slice(2));
const FOLDERS = ["items", "crops", "placed", "nature", "creatures"];
const BLOCK = new RegExp(`/art/(${FOLDERS.join("|")})/[^?]*\\.png$`);
const CELL = [16, 16];

/** The item kind of an icon key: the game's lookup first, then the key's own name for the rest. */
function kindOf(key, found) {
  if (found && found !== "misc") return found;
  const ladder = [
    [/^icon-(axe|can|hoe|pickaxe|scythe|tapper|heavy-tapper)(-|$)/, "tools"],
    [
      /^icon-good-.*-(rod|pole|bait|lure|hook|float|line|rolling-pin|sling|switch)$/,
      "tools",
    ],
    [/^icon-forge-.*(ring|band)/, "wear"],
    [/^icon-forge-(life-elixir|oil-of-garlic)$/, "dishes"],
    [/^icon-(basic|quality|speed)-(fertilizer|retaining-soil)$/, "materials"],
    [
      /^icon-good-(hay|wax|wool|moonwool|moss|oak-resin|pine-tar|driftwood|feather|glass-bead|brass-button|bat-wing|bug-meat|moth-dust|ice-shard)$/,
      "materials",
    ],
    [/^icon-sapling-/, "seeds"],
    [/^icon-good-tea-sapling$/, "seeds"],
    [/^icon-shell-/, "fish"],
    [
      /^icon-good-(frostfin|midnight-gar|lamp-minnow|tide-jelly|brook-jelly|gilded-jelly|gloop-jelly|glow-jelly|pearl|shell)$/,
      "fish",
    ],
    [
      /^icon-good-(milk|goat-milk|maple-syrup|truffle|elderfruit|pondweed|pale-lichen)$/,
      "forage",
    ],
  ];
  for (const [re, kind] of ladder) if (re.test(key)) return kind;
  return "misc";
}

/** Which sheet a texture key belongs in, or undefined to leave it on its painter. */
function sheetOf(key, kinds) {
  const rules = [
    [/^crop-/, "crops/crops-stages"],
    [
      /^(machine|tapper|sprinkler|garden-pot|shellfish)-/,
      "placed/placed-machines",
    ],
    [/^furniture-/, "placed/placed-furniture"],
    [
      /^(decor|farmdecor|light|chest|fert|artifact|mine)-/,
      "placed/placed-decor",
    ],
    [/^fish-pond/, "placed/placed-ponds"],
    [/^forage-/, "nature/nature-forage"],
    [/^(rock|stone|ore|boulder)-/, "nature/nature-rocks"],
    [/^(tree|fruit|stump|log|weed|grass|twig)(-|$)/, "nature/nature-plants"],
    [/^creature-/, "creatures/creatures"],
  ];
  for (const [re, sheet] of rules) if (re.test(key)) return sheet;
  if (key.startsWith("icon-")) return `items/items-${kindOf(key, kinds[key])}`;
  return undefined;
}

async function devServer() {
  const up = async () => {
    try {
      return (await fetch(GAME_URL)).ok;
    } catch {
      return false;
    }
  };
  if (await up()) return () => {};
  const child = spawn("npx", ["vite", "--port", "5173", "--strictPort"], {
    cwd: root,
    stdio: "ignore",
  });
  for (let i = 0; i < 60 && !(await up()); i++)
    await new Promise((r) => setTimeout(r, 500));
  return () => child.kill();
}

/** Open the game at the farm; `blocked` stops the seeded sheets loading so painters draw. */
async function open(blocked) {
  const { b, p, errs } = await launch({ fresh: true });
  if (blocked)
    await p.route(BLOCK, (r) => r.fulfill({ status: 404, body: "" }));
  await p.reload();
  for (let i = 0; i < 60; i++) {
    const ok = await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    );
    if (ok) break;
    await p.keyboard.press("Enter");
    await p.waitForTimeout(300);
  }
  await p
    .waitForFunction(() => typeof window.farmArt === "function", null, {
      timeout: 20000,
    })
    .catch((e) => {
      console.log(errs.slice(0, 5), p.url());
      throw e;
    });
  await p.waitForTimeout(1000);
  return { b, p };
}

/** Every painted texture as { key: { w, h, frames, src, png } } (png as a data URL). */
const DUMP = async () => {
  const fromSheet = new Set(window.farmArt().sheetKeys.map((k) => k.key));
  const tm = window.__game.textures;
  const out = {};
  for (const key of tm.getTextureKeys()) {
    const t = tm.get(key);
    const img = t.getSourceImage();
    const c = document.createElement("canvas");
    c.width = img.width;
    c.height = img.height;
    c.getContext("2d").drawImage(img, 0, 0);
    out[key] = {
      w: img.width,
      h: img.height,
      frames: t.getFrameNames().length,
      src: fromSheet.has(key) ? "sheet" : "painter",
      png: c.toDataURL("image/png"),
    };
  }
  return out;
};

/** key -> item kind, from the game's own lookups (iconKey and the content lists). */
const KINDS = async () => {
  const art = await import("/src/scenes/art.ts");
  const table = (await import("/src/content/item-table.json")).default;
  const { toolOfId } = await import("/src/core/toolitems.ts");
  const eq = await import("/src/core/equipment.ts");
  const { GEM_ITEMS } = await import("/src/core/gems.ts");
  const { GEODE_ITEMS } = await import("/src/core/geodes.ts");
  const { ARTIFACTS } = await import("/src/core/artifacts.ts");
  const { categoryOf } = await import("/src/core/artisan.ts");
  const { FISH_LOOKS } = await import("/src/scenes/art-fish.ts");
  const ids = (l) => new Set(l.map((x) => x.id));
  const gems = ids(GEM_ITEMS);
  const geodes = ids(GEODE_ITEMS);
  const arts = ids(ARTIFACTS);
  const out = {};
  for (const item of table) {
    const id = item.id;
    const key = art.iconKey(id);
    if (!key || !key.startsWith("icon-")) continue;
    let kind = "misc";
    if (toolOfId(id)) kind = "tools";
    else if (id.endsWith("-seed") || id === "pine-cone") kind = "seeds";
    else if (arts.has(id)) kind = "artifacts";
    else if (
      gems.has(id) ||
      geodes.has(id) ||
      /(^|-)(ore|bar|coal|geode|gem|quartz|stone|clay)(-|$)/.test(id)
    )
      kind = "minerals";
    else if (
      eq.ringById(id) ||
      eq.comboParts(id) ||
      eq.tailoredParts(id) ||
      eq.BOOTS.some((b) => b.id === id) ||
      /(^|-)(ring|boots|hat|cap|shirt|coat|scarf|cloak)(-|$)/.test(id)
    )
      kind = "wear";
    else if (FISH_LOOKS[id] || /(^|-)(fish|roe)(-|$)/.test(id)) kind = "fish";
    else if (["wood", "hardwood", "sap", "fiber"].includes(id))
      kind = "materials";
    else if (
      categoryOf(id) ||
      /^icon-(jam|pickle|cheese|wine|juice|honey|cloth|oil|mayo)/.test(key)
    )
      kind = "artisan";
    else if (item.energy !== undefined) kind = "dishes";
    out[key] ??= kind;
  }
  return out;
};

/** Compose cells (data URLs of exact size) into one sheet, 16 to a row, as a data URL. */
const COMPOSE = async ({ cell, pngs }) => {
  const cols = 16;
  const rows = Math.ceil(pngs.length / cols);
  const c = document.createElement("canvas");
  c.width = cols * cell[0];
  c.height = rows * cell[1];
  const g = c.getContext("2d");
  for (let i = 0; i < pngs.length; i++) {
    const img = new Image();
    img.src = pngs[i];
    await img.decode();
    g.drawImage(img, (i % cols) * cell[0], Math.floor(i / cols) * cell[1]);
  }
  return c.toDataURL("image/png");
};

function exists(sheet) {
  return fs.existsSync(`${root}art/${sheet}.png`);
}

async function seed() {
  const { b, p } = await open(true);
  const first = await p.evaluate(DUMP);
  const kinds = await p.evaluate(KINDS);
  if (args.has("--debug"))
    log(
      Object.keys(first).length,
      Object.values(first)
        .map((t) => t.src)
        .filter((s, i, a) => a.indexOf(s) === i),
      Object.keys(kinds).length,
    );
  // Run-time state: a season change. A key whose picture changes, or that only appears later,
  // is not a fixed picture and stays on its painter.
  await p.evaluate(() => window.farmState({ season: "fall" }));
  await p.waitForTimeout(2500);
  const later = await p.evaluate(DUMP);

  const left = {};
  const note = (why, key) => (left[why] ??= []).push(key);
  const groups = new Map();
  for (const [key, t] of Object.entries(first)) {
    if (t.src !== "painter") continue;
    const sheet = sheetOf(key, kinds);
    if (!sheet) {
      note("not in a seeded family", key);
      continue;
    }
    if (t.frames > 0) note("more than one frame", key);
    else if (!later[key] || later[key].png !== t.png || later[key].w !== t.w)
      note("changes with season or runtime state", key);
    else {
      const name =
        t.w === CELL[0] && t.h === CELL[1] ? sheet : `${sheet}@${t.w}x${t.h}`;
      if (!groups.has(name)) groups.set(name, { cell: [t.w, t.h], keys: [] });
      groups.get(name).keys.push(key);
    }
  }
  for (const k of Object.keys(later))
    if (!first[k] && later[k].src === "painter")
      note("made later at run time", k);

  // A sheet whose keys all share one size keeps its plain name; a mixed one gets a size suffix.
  for (const name of [...groups.keys()].filter((n) => n.includes("@"))) {
    const base = name.split("@")[0];
    if (
      [...groups.keys()].some((n) => n.startsWith(base + "@") && n !== name) ||
      groups.has(base)
    )
      continue;
    groups.set(base, groups.get(name));
    groups.delete(name);
  }
  for (const name of [...groups.keys()].filter((n) => n.includes("@"))) {
    groups.set(name.replace("@", "-"), groups.get(name));
    groups.delete(name);
  }
  // Compose every sheet before writing any file: a new file under art/ makes the dev server
  // reload the page, which would end this browser session.
  const written = [];
  const files = [];
  for (const [name, g] of [...groups].sort()) {
    g.keys.sort((a, b) => a.localeCompare(b, "en", { numeric: true }));
    if (exists(name) && !args.has("--force")) {
      log(`skip ${name}: exists (use --force)`);
      continue;
    }
    written.push([name, g.cell, g.keys.length]);
    if (args.has("--list")) continue;
    const png = await p.evaluate(COMPOSE, {
      cell: g.cell,
      pngs: g.keys.map((k) => first[k].png),
    });
    files.push([name, g, png]);
  }
  for (const [name, g, png] of files) {
    fs.mkdirSync(`${root}art/${name.split("/")[0]}`, { recursive: true });
    fs.writeFileSync(
      `${root}art/${name}.png`,
      Buffer.from(png.split(",")[1], "base64"),
    );
    fs.writeFileSync(
      `${root}art/${name}.json`,
      JSON.stringify({ cell: g.cell, names: g.keys }),
    );
  }
  await b.close();
  for (const [n, c, k] of written) log(`${n}: ${c[0]}x${c[1]}, ${k} keys`);
  for (const [why, keys] of Object.entries(left))
    log(
      `left on painters (${why}): ${keys.length}: ${keys.slice(0, 6).join(" ")}`,
    );
  if (process.env.LEFT_OUT)
    fs.writeFileSync(
      process.env.LEFT_OUT,
      JSON.stringify({
        left,
        groups: Object.fromEntries([...groups].map(([n, g]) => [n, g.keys])),
      }),
    );
}

function seededNames() {
  const out = [];
  for (const f of FOLDERS) {
    if (!fs.existsSync(`${root}art/${f}`)) continue;
    for (const j of fs
      .readdirSync(`${root}art/${f}`)
      .filter((n) => n.endsWith(".json")))
      out.push(
        ...JSON.parse(fs.readFileSync(`${root}art/${f}/${j}`, "utf8")).names,
      );
  }
  return out;
}

async function verify() {
  const keys = seededNames();
  const a = await open(true);
  const painted = await a.p.evaluate(DUMP);
  await a.b.close();
  const s = await open(false);
  const sheeted = await s.p.evaluate(DUMP);
  await s.b.close();
  let differ = 0;
  const bad = [];
  for (const k of keys) {
    const x = painted[k];
    const y = sheeted[k];
    if (
      !x ||
      !y ||
      y.src === "painter" ||
      x.w !== y.w ||
      x.h !== y.h ||
      x.png !== y.png
    ) {
      differ++;
      bad.push(k);
    }
  }
  if (bad.length) log(`differ: ${bad.slice(0, 20).join(" ")}`);
  log(`${keys.length} keys, ${differ} differ`);
  process.exitCode = differ ? 1 : 0;
}

const stop = await devServer();
try {
  await (args.has("--verify") ? verify() : seed());
} finally {
  stop();
}
