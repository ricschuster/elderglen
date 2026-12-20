// Farm animals and the pet block the player (note 140 A4c): one JSON line per case with pass true/false.
//   node scripts/playtest/animals-block.mjs <out dir>
// a) a cow outside, b) a boxed cow, c) the barn by day and a sleeper at night, d) the pet outside and
// in the house, e) 10 taps among 24 animals, f) 2 simulated minutes of random walking (outside, barn).
// Time is driven with g.step(t, 50) inside one evaluate, so every case is deterministic. Ends with
// a4c-push.gif (real time, a player walking into a cow that steps aside).
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "playtest-out";
fs.mkdirSync(out, { recursive: true });
const SPECIES = [
  ["chicken", 9],
  ["chicken", 9],
  ["duck", 9],
  ["rabbit", 9],
  ["chicken", 9],
  ["duck", 9],
  ["rabbit", 9],
  ["chicken", 9],
  ["duck", 9],
  ["rabbit", 9],
  ["chicken", 9],
  ["cow", 9],
  ["cow", 9],
  ["goat", 9],
  ["sheep", 9],
  ["sheep", 9],
  ["pig", 9],
  ["pig", 9],
  ["goat", 9],
  ["cow", 9],
  ["pig", 9],
  ["sheep", 9],
  ["goat", 9],
  ["cow", 9],
];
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
const log = (o) => console.log(JSON.stringify(o));

/** Fill the state: both buildings built, 24 animals; `outside` = "all" | "none" | an id. */
const fill = (outside) =>
  p.evaluate(
    ({ SPECIES, outside }) => {
      const s = window.__game.scene.getScene("farm");
      const a = s.state.animals;
      a.tier = 3;
      a.barnTier = 3;
      a.coopBuilt = true;
      a.barnBuilt = true;
      a.gates.coop = outside === "all";
      a.gates.barn = outside === "all";
      a.animals = SPECIES.map(([species, age], i) => ({
        id: i + 1,
        species,
        name: `A${i + 1}`,
        age,
        friendship: 0,
        mood: 100,
        fed: true,
        petted: false,
        outside: outside === "all" || outside === i + 1,
        coat: 0,
        fresh: false,
        lay: 0,
        grazed: false,
      }));
      s.state.pet.arrived = true;
    },
    { SPECIES, outside },
  );

// Helpers inside the page.
const HELP = () => {
  const T = (window.__t = {});
  const S = () => window.__game.scene.getScene("farm");
  T.S = S;
  T.stepper = () => {
    const g = window.__game;
    let t = S().time.now;
    return (n) => {
      for (let i = 0; i < n; i++) {
        t += 50;
        g.step(t, 50);
      }
    };
  };
  const tile = (x, y) => ({
    x: Math.floor(x / 16),
    y: Math.floor((y - 1) / 16),
  });
  T.tileOfActor = (a) => tile(a.x, a.y);
  T.creatureTiles = () => {
    const s = S();
    const o = [];
    for (const a of s.animalHerd?.actors.values() ?? [])
      o.push({ id: a.id, ...tile(a.x, a.y) });
    if (s.petActor) o.push({ id: -1, ...tile(s.petActor.x, s.petActor.y) });
    return o;
  };
  T.free = (x, y) => {
    const s = S();
    return (
      x >= 0 &&
      y >= 0 &&
      x < s.map.width &&
      y < s.map.height &&
      !s.tileBlocked(x, y) &&
      !s.map.exitAt(x, y) &&
      !s.store.soil.plotAt(x, y)?.crop
    );
  };
  /** A direction with `n` free, creature-free tiles behind the creature tile (the lane the player comes by). */
  T.lane = (cx, cy, n) => {
    const others = T.creatureTiles();
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ]) {
      let ok = true;
      for (let i = 1; i <= n; i++) {
        const x = cx - dx * i;
        const y = cy - dy * i;
        if (!T.free(x, y) || others.some((o) => o.x === x && o.y === y))
          ok = false;
      }
      if (ok) return { dx, dy };
    }
    return undefined;
  };
  T.place = (tx, ty) => {
    const s = S();
    s.pos = { x: (tx + 0.5) * 16, y: (ty + 0.5) * 16 + 3 };
  };
  T.put = (a, x, y) => {
    a.x = (x + 0.5) * 16;
    a.y = (y + 1) * 16 - 1;
    a.route = [];
    a.committed = false;
    a.mode = "rest";
    a.purpose = "wander";
    a.aside = false;
    a.until = S().animalHerd.t + 1e9;
  };
  /** Push along d for up to n steps from the player's place; report the stop, the creature and the pass. */
  T.push = (id, d, n) => {
    const s = S();
    const st = T.stepper();
    const get = () => (id === -1 ? s.petActor : s.animalHerd.actors.get(id));
    const c0 = T.tileOfActor(get());
    const center = { x: (c0.x + 0.5) * 16, y: (c0.y + 0.5) * 16 };
    s.controls.vector = () => d;
    let run = 0;
    let longest = 0;
    let moved0 = false;
    let creatureMoved = false;
    let passedAt = -1;
    let last = { ...s.pos };
    for (let i = 0; i < n; i++) {
      st(1);
      const mv = Math.hypot(s.pos.x - last.x, s.pos.y - last.y) > 0.05;
      if (mv) {
        moved0 = true;
        run = 0;
      } else if (moved0 && passedAt < 0) {
        run++;
        longest = Math.max(longest, run);
      }
      last = { ...s.pos };
      const a = get();
      const t = a && T.tileOfActor(a);
      if (t && (t.x !== c0.x || t.y !== c0.y)) creatureMoved = true;
      const along = (s.pos.x - center.x) * d.x + (s.pos.y - 3 - center.y) * d.y;
      if (passedAt < 0 && along > 1) passedAt = i;
    }
    s.controls.vector = () => ({ x: 0, y: 0 });
    return {
      stoppedMs: longest * 50,
      creatureMoved,
      passed: passedAt >= 0,
      passedAtMs: passedAt * 50,
    };
  };
};
await p.evaluate(HELP);

const enter = (map, minutes) =>
  p.evaluate(
    ({ map, minutes }) => {
      window.__game.registry.set("worldZoom", 220);
      window.farmState({ map, entry: "door", minutes });
    },
    { map, minutes },
  );

const only = process.env.ONLY ?? "abcdefg";
const on = (c) => only.includes(c);
// a) a cow outside.
await fill(12);
await enter("farm", 600);
await sleepMs(2500);
await p.evaluate(HELP);
const outsideSpot = () =>
  p.evaluate(() => {
    // Open ground near the player with a three tile lane and room beside the cow.
    const s = window.__t.S();
    const me = s.hereTile();
    for (let r = 4; r < 20; r++)
      for (let dy = -r; dy <= r; dy++)
        for (let dx = -r; dx <= r; dx++) {
          const x = me.x + dx;
          const y = me.y + dy;
          const ok = [
            [0, 0],
            [1, 0],
            [-1, 0],
            [0, 1],
            [0, -1],
            [2, 0],
            [-2, 0],
            [0, 2],
            [0, -2],
          ].every(([a, b]) => window.__t.free(x + a, y + b));
          if (ok && window.__t.lane(x, y, 3)) return { x, y };
        }
    return undefined;
  });
if (on("a")) {
  const spot = await outsideSpot();
  const r = await p.evaluate((spot) => {
    const T = window.__t;
    const s = T.S();
    const a = s.animalHerd.actors.get(12);
    T.put(a, spot.x, spot.y);
    const d = T.lane(spot.x, spot.y, 3);
    T.place(spot.x - d.dx * 3, spot.y - d.dy * 3);
    return { ...T.push(12, { x: d.dx, y: d.dy }, 100), spot };
  }, spot);
  log({
    case: "a-cow-outside",
    ...r,
    pass:
      r.stoppedMs >= 250 && r.stoppedMs <= 1100 && r.creatureMoved && r.passed,
  });
}

// b) a boxed cow: a dead end lane, neighbours blocked.
if (on("b")) {
  const spot = await outsideSpot();
  const r = await p.evaluate((spot) => {
    const T = window.__t;
    const s = T.S();
    const a = s.animalHerd.actors.get(12);
    T.put(a, spot.x, spot.y);
    const d = T.lane(spot.x, spot.y, 3);
    const wall = new Set(
      [
        [d.dx, d.dy],
        [-d.dy, d.dx],
        [d.dy, -d.dx],
      ].map(([x, y]) => `${spot.x + x},${spot.y + y}`),
    );
    const orig = s.tileBlocked.bind(s);
    s.tileBlocked = (x, y) => wall.has(`${x},${y}`) || orig(x, y);
    T.place(spot.x - d.dx * 3, spot.y - d.dy * 3);
    const start = { ...s.pos };
    const res = T.push(12, { x: d.dx, y: d.dy }, 100);
    // And back out again: never trapped.
    const st = T.stepper();
    s.controls.vector = () => ({ x: -d.dx, y: -d.dy });
    st(80);
    s.controls.vector = () => ({ x: 0, y: 0 });
    const back = Math.hypot(s.pos.x - start.x, s.pos.y - start.y);
    s.tileBlocked = orig;
    return { ...res, backToStartPx: Math.round(back) };
  }, spot);
  log({
    case: "b-boxed-cow",
    ...r,
    pass:
      r.stoppedMs >= 250 &&
      r.stoppedMs <= 1100 &&
      !r.creatureMoved &&
      r.passed &&
      r.backToStartPx <= 20,
  });
}

// c) the barn by day, and a sleeper at night.
for (const [when, minutes] of !on("c")
  ? []
  : [
      ["day", 600],
      ["night", 1320],
    ]) {
  await fill("none");
  await enter("barn", minutes);
  await sleepMs(2500);
  await p.evaluate(HELP);
  const r = await p.evaluate((when) => {
    const T = window.__t;
    const s = T.S();
    const st = T.stepper();
    st(40);
    const h = s.animalHerd;
    const want = when === "night" ? "sleep" : "rest";
    const tries = [];
    for (let k = 0; k < 10 && !tries.length; k++) {
      if (k) st(40);
      for (const a of h.actors.values()) {
        if (a.mode !== want || a.committed) continue;
        const t = T.tileOfActor(a);
        const d = T.lane(t.x, t.y, 2);
        if (d) tries.push({ a, t, d });
      }
    }
    if (!tries.length) return { error: "no lane", n: h.actors.size };
    const { a, t, d } = tries[0];
    a.until = h.t + 1e9;
    const slotStart = { ...t };
    T.place(t.x - d.dx * 2, t.y - d.dy * 2);
    const res = T.push(a.id, { x: d.dx, y: d.dy }, 100);
    // After: the player stands and the animal may go back to its slot (night). Count tile changes.
    st(1);
    const me = s.hereTile();
    let entered = 0;
    let changes = 0;
    let prev = T.tileOfActor(a);
    for (let i = 0; i < 400; i++) {
      st(1);
      const q = T.tileOfActor(a);
      if (q.x !== prev.x || q.y !== prev.y) {
        changes++;
        if (q.x === s.hereTile().x && q.y === s.hereTile().y) entered++;
        prev = q;
      }
    }
    return {
      ...res,
      mode: a.mode,
      enteredPlayerTile: entered,
      tileChanges20s: changes,
      slotStart,
      now: prev,
    };
  }, when);
  log({
    case: `c-barn-${when}`,
    ...r,
    pass:
      !r.error &&
      r.stoppedMs >= 250 &&
      r.stoppedMs <= 1100 &&
      r.passed &&
      r.enteredPlayerTile === 0,
  });
}

// d) the pet outside and in the house.
for (const [where, map, minutes] of !on("d")
  ? []
  : [
      ["farm", "farm", 600],
      ["house", "house", 1320],
    ]) {
  await fill("none");
  await enter(map, minutes);
  await sleepMs(2500);
  await p.evaluate(HELP);
  const r = await p.evaluate((where) => {
    const T = window.__t;
    const s = T.S();
    const st = T.stepper();
    st(40);
    if (!s.petActor) return { error: "no pet" };
    const me = s.hereTile();
    let spot;
    for (let r = 3; r < 14 && !spot; r++)
      for (let dy = -r; dy <= r && !spot; dy++)
        for (let dx = -r; dx <= r && !spot; dx++) {
          const x = me.x + dx;
          const y = me.y + dy;
          const ok = [
            [0, 0],
            [1, 0],
            [-1, 0],
            [0, 1],
            [0, -1],
            [-2, 0],
            [2, 0],
          ].every(([a, b]) => {
            const px = x + a;
            const py = y + b;
            return (
              px >= 0 &&
              py >= 0 &&
              px < s.map.width &&
              py < s.map.height &&
              !s.tileBlocked(px, py) &&
              !s.map.isPath(px, py) &&
              !s.map.exitAt(px, py)
            );
          });
          if (ok && T.lane(x, y, 3)) spot = { x, y };
        }
    if (!spot) return { error: "no spot" };
    const a = s.petActor;
    a.x = (spot.x + 0.5) * 16;
    a.y = (spot.y + 1) * 16 - 1;
    a.route = [];
    a.until = s.time.now + 1e9;
    const d = T.lane(spot.x, spot.y, 3);
    T.place(spot.x - d.dx * 3, spot.y - d.dy * 3);
    return { ...T.push(-1, { x: d.dx, y: d.dy }, 100), spot, house: a.inHouse };
  }, where);
  log({
    case: `d-pet-${where}`,
    ...r,
    pass:
      !r.error &&
      r.stoppedMs >= 250 &&
      r.stoppedMs <= 1100 &&
      r.passed &&
      r.creatureMoved,
  });
}

// e) 10 taps among 24 animals outside.
await fill("all");
await enter("farm", 600);
await sleepMs(2500);
await p.evaluate(HELP);
if (on("e")) {
  const r = await p.evaluate(async () => {
    const tapMod = await import("/src/scenes/farm-tap.ts");
    const T = window.__t;
    const s = T.S();
    const st = T.stepper();
    st(300);
    let empty = -1;
    for (let i = 0; i < 12; i++)
      if (!s.state.inventory.slot(i)) {
        empty = i;
        break;
      }
    if (empty >= 0) s.selected = empty;
    const cam = s.cameras.main;
    const results = [];
    let rnd = 7;
    const rand = () =>
      (rnd = (rnd * 1103515245 + 12345) % 2147483648) / 2147483648;
    for (let k = 0; k < 10; k++) {
      let tap;
      for (let tries = 0; tries < 200 && !tap; tries++) {
        const me = s.hereTile();
        const x = me.x + Math.round((rand() * 2 - 1) * 12);
        const y = me.y + Math.round((rand() * 2 - 1) * 8);
        if (!T.free(x, y)) continue;
        if (!cam.worldView.contains((x + 0.5) * 16, (y + 0.5) * 16)) continue;
        tap = { x, y };
      }
      if (!tap) {
        results.push({ k, error: "no target" });
        continue;
      }
      const plan = tapMod.planAt(s, tap);
      if (plan) tapMod.startRoute(s, plan, tap, true);
      const planned = plan ? plan.path.length : 0;
      let steps = 0;
      while (s.tapPath.length > 0 && s.tapMark && steps < 800) {
        st(1);
        steps++;
      }
      const me = s.hereTile();
      const dist = Math.abs(me.x - tap.x) + Math.abs(me.y - tap.y);
      results.push({
        k,
        tap,
        planned,
        seconds: steps / 20,
        dist,
        ok: planned > 0 && s.tapPath.length === 0 && dist <= 1,
      });
    }
    return { held: s.selected, results };
  });
  log({
    case: "e-taps",
    arrived: r.results.filter((o) => o.ok).length,
    results: r.results.map((o) =>
      o.ok ? `ok ${o.seconds}s` : JSON.stringify(o),
    ),
    pass: r.results.length === 10 && r.results.every((o) => o.ok),
  });
}

// f) 2 simulated minutes of random walking, outside among 24 and in the barn among 11.
for (const [where, map, outside] of !on("f")
  ? []
  : [
      ["outside", "farm", "all"],
      ["barn", "barn", "none"],
    ]) {
  await fill(outside);
  await enter(map, 600);
  await sleepMs(2500);
  await p.evaluate(HELP);
  const r = await p.evaluate((where) => {
    const T = window.__t;
    const s = T.S();
    const st = T.stepper();
    st(200);
    const mapId = s.mapId;
    if (where === "barn") {
      const l = [...s.animalHerd.actors.values()];
      const cx = Math.floor(l.reduce((t, o) => t + o.x, 0) / l.length / 16);
      const cy = Math.floor(l.reduce((t, o) => t + o.y, 0) / l.length / 16);
      T.place(cx, cy);
      st(5);
    }
    const start = s.hereTile();
    const lim = where === "barn" ? 2 : 8;
    let rnd = 99;
    const rand = () =>
      (rnd = (rnd * 1103515245 + 12345) % 2147483648) / 2147483648;
    const dirs = [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
      [1, 1],
      [-1, -1],
      [1, -1],
      [-1, 1],
    ];
    let d = dirs[0];
    let hold = 0;
    let stall = 0;
    let worst = 0;
    let entered = 0;
    let pushes = 0;
    let prevTiles = new Map();
    let lost = 0;
    for (let i = 0; i < 2400; i++) {
      if (s.mapId !== mapId) {
        lost++;
        break;
      }
      const me = s.hereTile();
      if (--hold <= 0) {
        d = dirs[Math.floor(rand() * 8)];
        hold = 10 + Math.floor(rand() * 30);
      }
      const ax = me.x + d[0] * 2;
      const ay = me.y + d[1] * 2;
      if (
        Math.abs(me.x - start.x) > lim ||
        Math.abs(me.y - start.y) > lim ||
        s.map.exitAt(ax, ay) ||
        s.map.exitAt(me.x + d[0], me.y + d[1])
      ) {
        d = [
          Math.sign(start.x - me.x) || d[0],
          Math.sign(start.y - me.y) || d[1],
        ];
        hold = 15;
      }
      const v = { x: d[0] * 0.7071, y: d[1] * 0.7071 };
      s.controls.vector = () => v;
      const before = { ...s.pos };
      st(1);
      const mv = Math.hypot(s.pos.x - before.x, s.pos.y - before.y);
      // Stalled only when a creature is the reason: open ground ahead on the dominant axis and a creature close.
      const me2 = s.hereTile();
      const ahead = (dx, dy) =>
        T.free(me2.x + dx, me2.y + dy) ||
        (s.map.exitAt(me2.x + dx, me2.y + dy) && false);
      const near = T.creatureTiles().some(
        (c) => Math.abs(c.x - me2.x) <= 1 && Math.abs(c.y - me2.y) <= 1,
      );
      const openAhead =
        (d[0] === 0 || ahead(d[0], 0)) && (d[1] === 0 || ahead(0, d[1]));
      if (mv < 0.2 * 80 * 0.05 && near && openAhead) {
        stall += 50;
        worst = Math.max(worst, stall);
      } else stall = 0;
      if (mv < 0.2 * 80 * 0.05 && near) pushes++;
      const now = new Map();
      for (const c of T.creatureTiles()) {
        now.set(c.id, c);
        const pr = prevTiles.get(c.id);
        if (
          pr &&
          (pr.x !== c.x || pr.y !== c.y) &&
          c.x === me2.x &&
          c.y === me2.y
        )
          entered++;
      }
      prevTiles = now;
    }
    s.controls.vector = () => ({ x: 0, y: 0 });
    return {
      worstStallMs: worst,
      animalEnteredPlayerTile: entered,
      pushFrames: pushes,
      mapChanged: lost,
      creatures: T.creatureTiles().length,
    };
  }, where);
  log({
    case: `f-random-${where}`,
    ...r,
    pass:
      r.worstStallMs <= 1500 &&
      r.animalEnteredPlayerTile === 0 &&
      !r.mapChanged,
  });
}

// The GIF: real time, the player walks into a cow that steps aside.
if (on("g")) {
  await fill(12);
  await enter("farm", 600);
  await sleepMs(2500);
  await p.evaluate(HELP);
  {
    const spot = await outsideSpot();
    await p.evaluate((spot) => {
      const T = window.__t;
      const s = T.S();
      const a = s.animalHerd.actors.get(12);
      T.put(a, spot.x, spot.y);
      const d = T.lane(spot.x, spot.y, 3);
      window.__lane = d;
      T.place(spot.x - d.dx * 3, spot.y - d.dy * 3);
      s.cameras.main.stopFollow();
      s.cameras.main.centerOn((spot.x + 0.5) * 16, (spot.y + 0.5) * 16);
      window.__game.registry.set("worldZoom", 300);
    }, spot);
    await sleepMs(600);
    const d = await p.evaluate(() => window.__lane);
    const key =
      d.dx > 0
        ? "ArrowRight"
        : d.dx < 0
          ? "ArrowLeft"
          : d.dy > 0
            ? "ArrowDown"
            : "ArrowUp";
    const dir = `${out}/frames-push`;
    fs.rmSync(dir, { recursive: true, force: true });
    fs.mkdirSync(dir, { recursive: true });
    await p.evaluate(() => {
      const s = window.__t.S();
      s.cameras.main.centerOn(
        s.pos.x + window.__lane.dx * 24,
        s.pos.y + window.__lane.dy * 24,
      );
    });
    const clip = { x: 300, y: 150, width: 1000, height: 700 };
    await p.keyboard.down(key);
    for (let i = 0; i < 48; i++) {
      const t = Date.now();
      await p.screenshot({
        path: `${dir}/f${String(i).padStart(4, "0")}.png`,
        clip,
      });
      if (i === 30) await p.keyboard.up(key);
      await sleepMs(Math.max(0, 125 - (Date.now() - t)));
    }
    await p.keyboard.up(key);
    try {
      execFileSync("ffmpeg", [
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        "8",
        "-i",
        `${dir}/f%04d.png`,
        "-vf",
        "split[a][b];[a]palettegen[p];[b][p]paletteuse",
        `${out}/a4c-push.gif`,
      ]);
    } catch (e) {
      log({ gif: "failed", e: String(e).slice(0, 200) });
    }
    log({ gif: `${out}/a4c-push.gif` });
  }
}
process.exit(0);
