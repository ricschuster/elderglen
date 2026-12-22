// The creature pictures in game (note 141 C5): the mine stages 30, 60 and 100 and the Secret Woods,
// reported as text (kinds met, texture frames drawn, console errors), with a screenshot around the
// player at the game's zoom in art-source/build/review/c5-<place>.png, then every kind placed by hand
// around the player in c5-all.png. One browser. Needs `npm run dev`.
//   node scripts/playtest/creature-look.mjs
import fs from "node:fs";
import { launch, log, sleepMs, finding, findings } from "./lib.mjs";

const OUT = "art-source/build/review";
fs.mkdirSync(OUT, { recursive: true });
const KINDS = JSON.parse(
  fs.readFileSync("src/content/creatures.json", "utf8"),
).map((c) => c.id);
const drawn = new Set();

const { b, p, errs } = await launch({ fresh: true });

/** The creatures on screen and the textures they wear. */
const look = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScenes(true)[0];
    const list =
      s.floorState?.creatures ?? s.state.areas[s.mapId]?.creatures ?? [];
    return {
      map: s.mapId,
      shadows: s.creatureLooks.size,
      rows: list.map((c) => ({
        kind: c.kind,
        key: s.creatureSprites.get(c.uid)?.texture.key,
      })),
    };
  });

async function watch(place, ms) {
  const kinds = new Set();
  const frames = new Set();
  let map = "";
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const d = await look();
    map = d.map;
    if (d.shadows !== d.rows.length)
      finding(`${place}: ${d.shadows} shadows for ${d.rows.length} creatures`);
    for (const r of d.rows) {
      kinds.add(r.kind);
      if (!r.key) continue;
      frames.add(r.key.replace("creature-", ""));
      if (r.key === `creature-generic`)
        finding(`${place}: ${r.kind} shows the generic blob`);
      else drawn.add(r.kind);
    }
    await sleepMs(70);
  }
  log(place, `map=${map} kinds=${[...kinds].join(",")}`);
  log(place, `frames=${[...frames].sort().join(" ")}`);
}

/** A crop of `w` by `h` world pixels around the player, at the game's zoom. */
async function shot(name, w = 200, h = 120) {
  const clip = await p.evaluate(
    ([w, h]) => {
      const s = window.__game.scene.getScenes(true)[0];
      const cam = s.cameras.main;
      const canvas = window.__game.canvas;
      const r = canvas.getBoundingClientRect();
      const k = (cam.zoom * r.width) / canvas.width;
      const x = r.left + (s.pos.x - cam.worldView.x - w / 2) * k;
      const y = r.top + (s.pos.y - cam.worldView.y - h / 2 - 12) * k;
      const cx = Math.max(0, Math.min(x, r.right - w * k));
      const cy = Math.max(0, Math.min(y, r.bottom - h * k));
      return {
        x: cx,
        y: cy,
        width: Math.min(w * k, r.width),
        height: Math.min(h * k, r.height),
      };
    },
    [w, h],
  );
  // The interface is left out of the picture.
  const ui = (on) =>
    p.evaluate((v) => {
      window.__game.scene.getScenes(true)[0].uiCamera.setVisible(v);
    }, on);
  await ui(false);
  await sleepMs(60);
  await p.screenshot({ path: `${OUT}/c5-${name}.png`, clip });
  await ui(true);
}

for (const id of ["mines-30", "mines-60", "mines-100"]) {
  const r = await p.evaluate((n) => JSON.stringify(window.farmStage(n)), id);
  if (!r.includes('"problems":[]')) finding(`${id}: stage problems ${r}`);
  await sleepMs(1500);
  await watch(id, 3000);
  // Bring the floor's creatures near the player for the picture.
  await p.evaluate(() => {
    const s = window.__game.scene.getScenes(true)[0];
    s.floorState.creatures.forEach((c, i) => {
      c.x = s.pos.x + (i % 2 ? 1 : -1) * (36 + 10 * (i >> 1));
      c.y = s.pos.y + ((i % 4) - 1.5) * 16;
    });
  });
  await sleepMs(350);
  await shot(id);
}

await p.evaluate(() => {
  window.__game.scene
    .getScenes(true)[0]
    .scene.restart({ map: "secret-woods", entry: "from_forest" });
});
await sleepMs(1500);
await watch("secret-woods", 2000);
await p.evaluate(() => {
  const s = window.__game.scene.getScenes(true)[0];
  (s.state.areas[s.mapId]?.creatures ?? []).forEach((c, i) => {
    c.x = s.pos.x + (i % 2 ? 1 : -1) * (22 + 12 * (i >> 1));
    c.y = s.pos.y + (i % 4 < 2 ? 6 : 26);
  });
});
await sleepMs(350);
await shot("secret-woods");

// Every kind at once, the Old Digger beside the player.
await p.evaluate((n) => JSON.stringify(window.farmStage(n)), "mines-30");
await sleepMs(1500);
await p.evaluate((kinds) => {
  const s = window.__game.scene.getScenes(true)[0];
  const rest = kinds.filter((k) => k !== "old-digger");
  const make = (kind, i, x, y) => ({
    uid: 900 + i,
    kind,
    x,
    y,
    hp: 500,
    state: "wander",
    t: 9,
    angle: 0,
    away: 0,
    face: Math.PI / 2,
    struck: false,
  });
  const list = rest.map((k, i) =>
    make(
      k,
      i,
      s.pos.x + ((i % 6) - 1) * 26,
      s.pos.y + [26, 48, 70][Math.floor(i / 6)],
    ),
  );
  list.push(make("old-digger", 17, s.pos.x + 18, s.pos.y));
  s.floorState.creatures.splice(0, s.floorState.creatures.length, ...list);
}, KINDS);
await sleepMs(250);
await shot("all", 280, 180);
await watch("all", 1500);

const missing = KINDS.filter((k) => !drawn.has(k));
log(
  `drawn ${drawn.size} of ${KINDS.length}; missing: ${missing.join(",") || "none"}`,
);
if (missing.length) finding(`never drawn: ${missing.join(",")}`);
if (errs.length)
  finding(`console errors ${JSON.stringify(errs).slice(0, 500)}`);
await b.close();
log("FINDINGS:\n" + (findings.length ? findings.join("\n") : "none"));
process.exit(findings.length ? 1 : 0);
