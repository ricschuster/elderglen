// The farm animals in game (note 140 A4a, A4b): the coop and the barn by day and at night, and the
// animals walking and grazing out on the farm, with the player beside them. Fills the buildings
// with a mixed herd through the game state BEFORE entering the map (the tiers decide the room).
//   node scripts/playtest/animals-look.mjs <out dir>
// Writes <building>-<day|night>.png, farm-*.png, walk/barn frames (as <dir>/frames-*) and a JSON line
// per step. ONLY=<parts> (a comma list of rooms, pictures, run) runs only those; ONLY=run is the herd check
// alone, ONLY=farm is pictures and run. Use it while fixing, the full run once at the end. Then, with ffmpeg: a4b-walk.gif and a4b-barn.gif; the long run result prints last.
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "playtest-out";
fs.mkdirSync(out, { recursive: true });
const PARTS = (process.env.ONLY ?? "rooms,pictures,run")
  .replace("farm", "pictures,run")
  .split(",");
const on = (part) => PARTS.includes(part);
const HERDS = {
  coop: [
    ["chicken", 0, 9],
    ["chicken", 1, 9],
    ["chicken", 0, 0],
    ["duck", 0, 9],
    ["duck", 0, 1],
    ["rabbit", 0, 9],
    ["rabbit", 0, 1],
    ["chicken", 1, 1],
    ["chicken", 1, 9],
    ["duck", 0, 9],
    ["rabbit", 0, 9],
    ["chicken", 0, 9],
  ],
  barn: [
    ["cow", 0, 9],
    ["cow", 1, 9],
    ["cow", 1, 1],
    ["goat", 0, 9],
    ["sheep", 0, 9],
    ["sheep", 0, 9, true],
    ["sheep", 0, 1],
    ["pig", 0, 9],
    ["pig", 0, 1],
    ["goat", 0, 1],
    ["cow", 0, 1],
    ["pig", 0, 9],
  ],
};
const { p } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
});
for (let i = 0; i < 40; i++) {
  if (
    await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    )
  )
    break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await sleepMs(800);

/** Fill the state: tiers and herds, all at home unless `outside`. */
const fill = (outside) =>
  p.evaluate(
    ({ HERDS, outside }) => {
      const s = window.__game.scene.getScene("farm");
      const a = s.state.animals;
      a.tier = 3;
      a.barnTier = 3;
      a.coopBuilt = true;
      a.barnBuilt = true;
      a.gates.coop = outside === "all";
      a.gates.barn = outside === "all";
      let id = 1;
      a.animals = [];
      for (const b of ["coop", "barn"])
        for (const [species, coat, age, shorn] of HERDS[b])
          a.animals.push({
            id: id++,
            species,
            name: `A${id}`,
            age,
            friendship: 0,
            mood: 100,
            fed: true,
            petted: false,
            outside:
              outside === "all"
                ? true
                : outside === "last" && b === "barn" && id === 25,
            coat,
            fresh: false,
            lay: 0,
            grazed: false,
            shorn: shorn ? true : undefined,
          });
    },
    { HERDS, outside },
  );

const frames = async (dir, n, every, clip) => {
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  for (let i = 0; i < n; i++) {
    const t = Date.now();
    await p.screenshot({
      path: `${dir}/f${String(i).padStart(4, "0")}.png`,
      clip,
    });
    await sleepMs(Math.max(0, every - (Date.now() - t)));
  }
};
const gif = (dir, name, fps, n) => {
  try {
    execFileSync("ffmpeg", [
      "-y",
      "-loglevel",
      "error",
      "-framerate",
      String(fps),
      "-i",
      `${dir}/f%04d.png`,
      "-vf",
      "split[a][b];[a]palettegen[p];[b][p]paletteuse",
      `${out}/${name}`,
    ]);
  } catch (e) {
    console.log("gif failed", name, String(e).slice(0, 200));
  }
};

// The coop and the barn, by day and by night.
await fill("last");
for (const building of on("rooms") ? ["coop", "barn"] : []) {
  for (const [when, minutes] of [
    ["day", 600],
    ["night", 1320],
  ]) {
    await p.evaluate(
      ({ building, minutes }) => {
        window.__game.registry.set(
          "worldZoom",
          building === "coop" ? 300 : 130,
        );
        window.farmState({ map: building, entry: "door", minutes });
      },
      { building, minutes },
    );
    await sleepMs(2500);
    const expected = HERDS[building].length;
    const info = await p.evaluate(
      ({ building, expected }) => {
        const s = window.__game.scene.getScene("farm");
        const h = s.animalHerd;
        const cam = s.cameras.main;
        cam.stopFollow();
        const list = [...h.actors.values()];
        cam.centerOn(
          list.reduce((t, o) => t + o.x, 0) / list.length,
          list.reduce((t, o) => t + o.y, 0) / list.length,
        );
        return {
          actors: list.length,
          expected,
          modes: [...new Set(list.map((o) => o.mode))],
        };
      },
      { building, expected },
    );
    await sleepMs(700);
    await p.screenshot({ path: `${out}/${building}-${when}.png` });
    console.log(JSON.stringify({ building, when, ...info }));
    if (building === "barn" && when === "day") {
      // ~10 s of the barn in real motion.
      await frames(`${out}/frames-barn`, 60, 160);
      gif(`${out}/frames-barn`, "a4b-barn.gif", 6, 60);
    }
  }
}

// The farm by day: everyone out, a crop field beside the buildings, the player for scale.
await fill("all");
await p.evaluate(() => {
  window.__game.registry.set("worldZoom", 220);
  window.farmState({ map: "farm", entry: "door", minutes: 600 });
});
await sleepMs(2500);
const setup = await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  const soil = s.store.soil;
  // A crop field south of the barn and coop.
  let planted = 0;
  const field = [];
  for (let y = 25; y < 30; y++)
    for (let x = 52; x < 62; x++) {
      if (!s.map.isTillable(x, y) || s.tileBlocked(x, y)) continue;
      if (soil.till(x, y) && soil.plant(x, y, "parsnip", "spring")) {
        planted++;
        field.push([x, y]);
      }
    }
  s.render();
  s.pos = { x: 57 * 16 + 8, y: 24 * 16 };
  s.cameras.main.stopFollow();
  s.cameras.main.centerOn(57 * 16, 22 * 16);
  return { planted, actors: s.animalHerd?.actors.size ?? 0 };
});
console.log(JSON.stringify({ step: "farm", ...setup }));
if (on("pictures")) await pictures();
if (on("run")) await longRun();
process.exit(0);

async function pictures() {
  await sleepMs(8000);
  await p.screenshot({ path: `${out}/farm-full.png` });
  const view = await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const cam = s.cameras.main;
    return { zoom: cam.zoom, w: cam.worldView.width, h: cam.worldView.height };
  });
  console.log(JSON.stringify({ step: "view", ...view }));
  const clip = { x: 200, y: 150, width: 1200, height: 700 };
  await frames(`${out}/frames-walk`, 80, 125, clip);
  gif(`${out}/frames-walk`, "a4b-walk.gif", 8, 80);
  // Real in-game crops of single animals walking or grazing, for the still review image.
  const picks = await p.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const cam = s.cameras.main;
    const out = [];
    for (const a of s.animalHerd.actors.values()) {
      const sx = (a.x - cam.worldView.x) * cam.zoom;
      const sy = (a.y - cam.worldView.y) * cam.zoom;
      out.push({ id: a.id, mode: a.mode, graze: a.graze, sx, sy });
    }
    return out;
  });
  const stills = [];
  for (const want of ["walk", "graze", "walk", "graze", "walk", "graze"]) {
    const c =
      picks.find(
        (o) =>
          !stills.includes(o.id) &&
          (want === "walk"
            ? o.mode === "walk"
            : o.mode === "rest" && o.graze) &&
          o.sx > 140 &&
          o.sx < 1460 &&
          o.sy > 100 &&
          o.sy < 880,
      ) ?? null;
    if (!c) continue;
    stills.push(c.id);
    await p.screenshot({
      path: `${out}/still-${stills.length}-${want}.png`,
      clip: {
        x: Math.round(c.sx - 100),
        y: Math.round(c.sy - 110),
        width: 200,
        height: 160,
      },
    });
  }
  console.log(JSON.stringify({ step: "stills", n: stills.length }));
  // The player and a crop in one shot.
  await p.screenshot({
    path: `${out}/farm-player.png`,
    clip: { x: 500, y: 500, width: 600, height: 350 },
  });
}

// The long run: 5 minutes of simulated frames, every animal's tile checked as it goes.
async function longRun() {
  const run = await p.evaluate(async () => {
    const { gateAt } = await import("/src/core/animals.ts");
    const g = window.__game;
    const s = g.scene.getScene("farm");
    const ts = s.map.tileSize;
    const bad = [];
    const seen = new Map();
    let t = performance.now() * 0 + s.time.now;
    const step = (n, drawn = false) => {
      for (let i = 0; i < n; i++) {
        t += 50;
        if (drawn) g.step(t, 50);
        else window.simStep(g, t, 50);
      }
    };
    const check = () => {
      const h = s.animalHerd;
      if (!h) return;
      for (const a of h.actors.values()) {
        const tx = Math.floor(a.x / ts);
        const ty = Math.floor((a.y - 1) / ts);
        const crop = !!s.store.soil.plotAt(tx, ty)?.crop;
        const me = s.hereTile();
        // A gate is inside its building's footprint: an animal passing through is not a bad tile.
        const atGate = gateAt(s.state, s.mapId, tx, ty) !== undefined;
        if (
          !atGate &&
          a.alpha >= 1 &&
          (s.tileBlockedNoHorse(tx, ty) ||
            crop ||
            s.map.exitAt(tx, ty) ||
            (tx === me.x && ty === me.y))
        )
          bad.push({
            id: a.id,
            tx,
            ty,
            crop,
            blocked: s.tileBlockedNoHorse(tx, ty),
            mode: a.mode,
          });
        const r = seen.get(a.id) ?? { tiles: new Set(), far: 0 };
        r.tiles.add(`${tx},${ty}`);
        seen.set(a.id, r);
      }
    };
    // The longest any animal stood still by day: a herd that waits on one stuck animal shows here.
    const still = new Map();
    let longest = 0;
    let longestWho = null;
    const petSleep = () =>
      [...(s.animalHerd?.actors.values() ?? [])].some(
        (a) => a.mode === "sleep",
      );
    const minutes0 = s.state.day.clock.minutes;
    for (let i = 0; i < 6000; i++) {
      step(1);
      // The field was sown under some of them: they get 30 s to walk off it.
      if (i > 600 && i % 5 === 0) check();
      if (petSleep()) continue;
      for (const a of s.animalHerd?.actors.values() ?? []) {
        const r = still.get(a.id);
        if (!r || r.x !== a.x || r.y !== a.y)
          still.set(a.id, { x: a.x, y: a.y, i });
        else if (((i - r.i) * 50) / 1000 > longest) {
          longest = ((i - r.i) * 50) / 1000;
          longestWho = {
            id: a.id,
            x: Math.floor(a.x / ts),
            y: Math.floor((a.y - 1) / ts),
            purpose: a.purpose,
            graze: a.graze,
            minutes: s.state.day.clock.minutes,
          };
        }
      }
    }
    const actorsLeft = s.animalHerd?.actors.size;
    // Frame time last, as it takes the herd away: with the herd out, then with nobody out.
    const time = (n) => {
      const a = performance.now();
      step(n, true);
      // Reading a pixel back waits for the drawing to finish: without it only the queueing is timed.
      const gl = g.renderer.gl;
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
      return (performance.now() - a) / n;
    };
    const withHerd = time(60);
    const animals = s.state.animals.animals;
    for (const a of animals) a.outside = false;
    step(60);
    const noHerd = time(60);
    return {
      withHerdMs: +withHerd.toFixed(2),
      noHerdMs: +noHerd.toFixed(2),
      actors: actorsLeft,
      longestStillS: longest,
      bad: bad.length,
      badTiles: [...new Set(bad.map((b) => `${b.tx},${b.ty}`))],
      longestWho,
      tilesVisited: [...seen.values()].map((r) => r.tiles.size),
      minutes0,
      minutes1: s.state.day.clock.minutes,
    };
  });
  console.log(JSON.stringify({ step: "longrun", ...run }));
}
