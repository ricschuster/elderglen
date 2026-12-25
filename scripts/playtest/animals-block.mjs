// Farm animals and the pet block the player (note 140 A4c): one JSON line per case with pass true/false.
//   node scripts/playtest/animals-block.mjs <out dir>
// a) a cow outside, b) a boxed cow, c) the barn by day and a sleeper at night, d) the pet outside and
// in the house, e) 10 taps among 24 animals, f) 2 simulated minutes of random walking (outside, barn),
// g) the GIF, h) real finger taps on a tablet, walking and on the pet.
// ONLY=<letters> runs only those cases (ONLY=ci): use it while fixing, the full run once at the end.
// Time is driven with simStep (lib.mjs, no drawing) inside one evaluate, so every case is deterministic. Ends with
// a4c-push.gif (real time, a player walking into a cow that steps aside).
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { launch, sleepMs, TABLET } from "./lib.mjs";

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
const fill = (outside, page = p) =>
  page.evaluate(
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
        window.simStep(g, t, 50);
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
    let sideways = false;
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
      if (t && !creatureMoved && (t.x !== c0.x || t.y !== c0.y)) {
        creatureMoved = true;
        sideways = (t.x - c0.x) * d.x + (t.y - c0.y) * d.y === 0;
      }
      const along = (s.pos.x - center.x) * d.x + (s.pos.y - 3 - center.y) * d.y;
      if (passedAt < 0 && along > 1) passedAt = i;
    }
    s.controls.vector = () => ({ x: 0, y: 0 });
    return {
      stoppedMs: longest * 50,
      creatureMoved,
      sideways,
      passed: passedAt >= 0,
      passedAtMs: passedAt * 50,
    };
  };
};
await p.evaluate(HELP);

/** Enter a map. Walking over the bed opens the sleep window: close it, or later cases run behind it. */
const enter = async (map, minutes, page = p) => {
  await page.evaluate(
    ({ map, minutes }) => {
      const s = window.__game.scene.getScene("farm");
      s.controls.vector = () => ({ x: 0, y: 0 });
      for (const o of window.__game.scene.getScenes(true))
        if (o.scene.key !== "farm") o.scene.stop();
      if (s.scene.isPaused()) s.scene.resume();
      window.__game.registry.set("worldZoom", 220);
      window.farmState({ map, entry: "door", minutes });
    },
    { map, minutes },
  );
  await sleepMs(1200);
  const open = () =>
    page.evaluate(() =>
      window.__game.scene
        .getScenes(true)
        .map((s) => s.scene.key)
        .filter((k) => k !== "farm"),
    );
  const after = await open();
  if (after.length) log({ warn: "a window is open", map, after });
};

const only = process.env.ONLY ?? "abcdefghijk";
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
    pass: r.stoppedMs >= 250 && r.stoppedMs <= 1100 && r.sideways && r.passed,
  });
}

// b) a boxed cow: a dead end lane, neighbours blocked.
if (on("b")) {
  // The player walked on after a), perhaps off the map.
  await enter("farm", 600);
  await sleepMs(1500);
  await p.evaluate(HELP);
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
    // And back out again: never trapped. Stop level with the start: walking on
    // would end wherever the ground behind it leads, even onto another map.
    const st = T.stepper();
    s.controls.vector = () => ({ x: -d.dx, y: -d.dy });
    const ahead = () => (s.pos.x - start.x) * d.dx + (s.pos.y - start.y) * d.dy;
    for (let i = 0; i < 80 && ahead() > 0; i++) st(1);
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
      r.sideways,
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
    let lost = 0;
    // The tiles the player's feet box (PLAYER, half width 5, height 6) touches at a point.
    const boxTiles = (px, py) => {
      const o = [];
      for (
        let x = Math.floor((px - 5) / 16);
        x <= Math.floor((px + 4.999) / 16);
        x++
      )
        for (
          let y = Math.floor((py - 6) / 16);
          y <= Math.floor((py - 0.001) / 16);
          y++
        )
          o.push({ x, y });
      return o;
    };
    // Each animal's committed step, so a step is judged once, on the frame it starts.
    const stepOf = new Map();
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
      // Stalled only when a creature is the reason: the tiles the feet box would enter next are all open
      // ground, and a creature holds one of them (where it stands, or the tile it is stepping to).
      const me2 = s.hereTile();
      const held = new Set();
      for (const a of s.animalHerd.actors.values()) {
        held.add(`${Math.floor(a.x / 16)},${Math.floor((a.y - 0.001) / 16)}`);
        const n = a.committed && a.route[0];
        if (n)
          held.add(`${Math.floor(n.x / 16)},${Math.floor((n.y - 0.001) / 16)}`);
      }
      if (s.petActor)
        held.add(
          `${Math.floor(s.petActor.x / 16)},${Math.floor((s.petActor.y - 0.001) / 16)}`,
        );
      const nowIn = new Set(
        boxTiles(s.pos.x, s.pos.y).map((o) => `${o.x},${o.y}`),
      );
      const next = boxTiles(s.pos.x + d[0] * 2, s.pos.y + d[1] * 2).filter(
        (o) => !nowIn.has(`${o.x},${o.y}`),
      );
      const near = next.some((o) => held.has(`${o.x},${o.y}`));
      const openAhead = next.every((o) => T.free(o.x, o.y));
      if (mv < 0.2 * 80 * 0.05 && near && openAhead) {
        stall += 50;
        worst = Math.max(worst, stall);
      } else stall = 0;
      if (mv < 0.2 * 80 * 0.05 && near) pushes++;
      // An animal steps onto the player only if it starts a step onto a tile the feet box touches. A player
      // let through an animal (ruling 11) may follow it onto the tile it is stepping to: that is not counted.
      for (const a of s.animalHerd.actors.values()) {
        const n = a.committed && a.route[0];
        const k = n ? `${n.x},${n.y}` : undefined;
        if (k && stepOf.get(a.id) !== k) {
          const tx = Math.floor(n.x / 16);
          const ty = Math.floor((n.y - 0.001) / 16);
          if (
            [before, s.pos].every((q) =>
              boxTiles(q.x, q.y).some((o) => o.x === tx && o.y === ty),
            )
          )
            entered++;
        }
        stepOf.set(a.id, k);
      }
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

// g) The GIF: the player walks into a cow that steps aside, stepped so a busy machine cannot spoil it.
if (on("g")) {
  await fill(12);
  await enter("farm", 600);
  await sleepMs(2000);
  await p.evaluate(HELP);
  const spot = await outsideSpot();
  const dir = `${out}/frames-push`;
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  await p.evaluate((spot) => {
    const T = window.__t;
    const s = T.S();
    T.put(s.animalHerd.actors.get(12), spot.x, spot.y);
    const d = T.lane(spot.x, spot.y, 3);
    T.place(spot.x - d.dx * 3, spot.y - d.dy * 3);
    window.__game.loop.stop();
    s.cameras.main.stopFollow();
    s.cameras.main.setZoom(4);
    s.cameras.main.centerOn((spot.x + 0.5) * 16, (spot.y + 0.5) * 16);
    T.d = { x: d.dx, y: d.dy };
    T.st = T.stepper();
  }, spot);
  for (let i = 0; i < 60; i++) {
    const url = await p.evaluate((i) => {
      const T = window.__t;
      T.S().controls.vector = () => (i > 8 && i < 38 ? T.d : { x: 0, y: 0 });
      T.st(2);
      return window.__game.canvas.toDataURL("image/png");
    }, i);
    fs.writeFileSync(
      `${dir}/f${String(i).padStart(4, "0")}.png`,
      Buffer.from(url.split(",")[1], "base64"),
    );
  }
  execFileSync("ffmpeg", [
    "-y",
    "-loglevel",
    "error",
    "-framerate",
    "10",
    "-i",
    `${dir}/f%04d.png`,
    "-vf",
    "crop=1000:640:300:180,split[a][b];[a]palettegen[p];[b][p]paletteuse",
    `${out}/a4c-push.gif`,
  ]);
  log({ gif: `${out}/a4c-push.gif` });
}

// h) Real finger taps on a tablet: walk among 24 animals, then tap the pet.
if (on("h")) {
  const { p: q } = await launch({
    fresh: true,
    profile: "touch",
    scheme: "tapAuto",
    context: TABLET,
  });
  for (let i = 0; i < 40; i++) {
    if (await q.evaluate(() => !!window.farmState)) break;
    await q.keyboard.press("Enter");
    await sleepMs(300);
  }
  await sleepMs(800);
  await fill("all", q);
  await enter("farm", 600, q);
  await sleepMs(2000);
  await q.evaluate(HELP);
  const point = (t) =>
    q.evaluate((t) => {
      const s = window.__t.S();
      const c = s.cameras.main;
      const r = window.__game.canvas.getBoundingClientRect();
      const k = r.width / window.__game.canvas.width;
      return {
        x: r.left + (c.x + (t.x * 16 + 8 - c.worldView.x) * c.zoom) * k,
        y: r.top + (c.y + (t.y * 16 + 8 - c.worldView.y) * c.zoom) * k,
      };
    }, t);
  const results = [];
  for (const [dx, dy] of [
    [4, 2],
    [-5, 1],
    [3, -2],
    [-3, 3],
    [5, 0],
    [0, 3],
  ]) {
    const tap = await q.evaluate(
      ([dx, dy]) => {
        const s = window.__t.S();
        s.selected = 11;
        const me = s.hereTile();
        for (let r = 0; r < 4; r++)
          for (let a = -r; a <= r; a++)
            for (let b = -r; b <= r; b++) {
              const t = { x: me.x + dx + a, y: me.y + dy + b };
              // Not on an animal's body: that tap pets it (A4d).
              const body = [...s.animalHerd.actors.values()].some(
                (o) =>
                  Math.abs(t.x * 16 + 8 - o.x) < o.cell / 2 + 16 &&
                  Math.abs(t.y * 16 + 8 - (o.y - o.cell / 2)) < o.cell / 2 + 16,
              );
              if (!body && window.__t.free(t.x, t.y)) return t;
            }
        return undefined;
      },
      [dx, dy],
    );
    const at = await point(tap);
    await q.touchscreen.tap(at.x, at.y);
    await sleepMs(250);
    const started = await q.evaluate(() => window.__t.S().tapPath.length);
    for (let i = 0; i < 60; i++) {
      await sleepMs(200);
      if (await q.evaluate(() => window.__t.S().tapPath.length === 0)) break;
    }
    results.push(
      await q.evaluate(
        ({ tap, started }) => {
          const me = window.__t.S().hereTile();
          return {
            started,
            dist: Math.abs(me.x - tap.x) + Math.abs(me.y - tap.y),
            message: window.__t.S().message,
          };
        },
        { tap, started },
      ),
    );
  }
  log({
    case: "h-finger-taps",
    results,
    pass: results.every((o) => o.started > 0 && o.dist === 0),
  });
  // The pet a few tiles off, eight times: a tap walks beside it and pets it.
  const pets = [];
  for (let n = 0; n < 8; n++) {
    const petAt = await q.evaluate((n) => {
      const s = window.__t.S();
      const a = s.petActor;
      if (!a) return undefined;
      s.state.pet.pettedToday = false;
      const me = s.hereTile();
      const at = [
        [3, 0],
        [-3, 0],
        [0, 3],
        [0, -3],
        [2, 2],
        [-2, 2],
      ];
      for (let k = 0; k < at.length; k++) {
        const [dx, dy] = at[(k + n) % at.length];
        const t = { x: me.x + dx, y: me.y + dy };
        if (!window.__t.free(t.x, t.y) || s.map.isPath(t.x, t.y)) continue;
        a.x = (t.x + 0.5) * 16;
        a.y = (t.y + 1) * 16 - 1;
        a.route = [];
        a.until = s.time.now + 1e9;
        s.message = "";
        return t;
      }
      return undefined;
    }, n);
    if (!petAt) {
      pets.push({ skipped: true });
      continue;
    }
    const at = await point(petAt);
    await q.touchscreen.tap(at.x, at.y);
    await sleepMs(150);
    const started = await q.evaluate(() => window.__t.S().tapPath.length);
    await sleepMs(4000);
    pets.push(
      await q.evaluate(
        ({ petAt, started }) => {
          const s = window.__t.S();
          return {
            petted: s.state.pet.pettedToday,
            petAt,
            started,
            me: s.hereTile(),
            petNow: window.__t.tileOfActor(s.petActor),
            near: window.__t
              .creatureTiles()
              .filter(
                (c) =>
                  Math.abs(c.x - petAt.x) < 3 && Math.abs(c.y - petAt.y) < 3,
              ),
            message: s.message,
            windows: window.__game.scene
              .getScenes(true)
              .map((o) => o.scene.key),
          };
        },
        { petAt, started },
      ),
    );
    // Petting speaks a line, and the farm waits for a tap to close it.
    if (await q.evaluate(() => window.__game.scene.isActive("dialogue"))) {
      for (let k = 0; k < 4; k++) {
        await q.touchscreen.tap(at.x, at.y);
        await sleepMs(400);
        if (!(await q.evaluate(() => window.__game.scene.isActive("dialogue"))))
          break;
      }
    }
  }
  const tried = pets.filter((o) => !o.skipped);
  for (const o of tried) if (!o.petted) log({ petMiss: o });
  log({
    case: "h-finger-pet",
    petted: tried.filter((o) => o.petted).length,
    tried: tried.length,
    pass: tried.length > 3 && tried.every((o) => o.petted),
  });
}

// A4d petting where it stands. i) Action facing an out cow, twice; j) finger taps on 8 animals out on the
// farm; k) a tap in the barn by day and on a sleeper at night.
if (on("i")) {
  await fill(12);
  await enter("farm", 600);
  await sleepMs(2000);
  await p.evaluate(HELP);
  const spot = await outsideSpot();
  await p.evaluate(() => {
    window.__t.S().cameras.main.setZoom(4);
  });
  await sleepMs(600);
  await p.evaluate((spot) => {
    const T = window.__t;
    const s = T.S();
    T.put(s.animalHerd.actors.get(12), spot.x, spot.y);
    T.place(spot.x - 1, spot.y);
    s.facing = "right";
    s.message = "";
  }, spot);
  await sleepMs(300);
  const at = await p.evaluate((spot) => {
    const s = window.__t.S();
    const c = s.cameras.main;
    const r = window.__game.canvas.getBoundingClientRect();
    const k = r.width / window.__game.canvas.width;
    return {
      x: r.left + (c.x + (spot.x * 16 + 8 - c.worldView.x) * c.zoom) * k,
      y: r.top + (c.y + (spot.y * 16 - c.worldView.y) * c.zoom) * k,
    };
  }, spot);
  const first = await p.evaluate(() => {
    const s = window.__t.S();
    s.action();
    const an = s.state.animals.animals.find((x) => x.id === 12);
    const a = s.animalHerd.actors.get(12);
    return {
      message: s.message,
      petted: an.petted,
      friendship: an.friendship,
      mode: a.mode,
      restMs: Math.round(a.until - s.animalHerd.t),
      face: a.face,
      windows: window.__game.scene.getScenes(true).map((o) => o.scene.key),
    };
  });
  // The heart lives 1.1 s and a screenshot is slower than that: hold the tweens while it is taken.
  await p.evaluate(() => {
    window.__t.S().tweens.pauseAll();
  });
  await p.screenshot({
    path: `${out}/a4d-pet.png`,
    clip: {
      x: Math.max(0, at.x - 320),
      y: Math.max(0, at.y - 280),
      width: 640,
      height: 480,
    },
  });
  await p.evaluate(() => {
    window.__t.S().tweens.resumeAll();
  });
  const second = await p.evaluate(() => {
    const s = window.__t.S();
    const an = s.state.animals.animals.find((x) => x.id === 12);
    const f = an.friendship;
    s.message = "";
    s.action();
    return { message: s.message, friendshipSame: an.friendship === f };
  });
  log({
    case: "i-action-pet-out-cow",
    first,
    second,
    pass:
      first.petted &&
      /pet/i.test(first.message) &&
      first.mode === "rest" &&
      first.restMs > 2500 &&
      !first.windows.includes("dialogue") &&
      second.message !== first.message &&
      second.friendshipSame,
  });
}
if (on("j") || on("k")) {
  const { p: q } = await launch({
    fresh: true,
    profile: "touch",
    scheme: "tapAuto",
    context: TABLET,
  });
  for (let i = 0; i < 40; i++) {
    if (await q.evaluate(() => !!window.farmState)) break;
    await q.keyboard.press("Enter");
    await sleepMs(300);
  }
  await sleepMs(800);
  await q.evaluate(HELP);
  await q.evaluate(() => {
    // What a tap on an animal must leave alone: soil, trees and energy.
    window.SNAP_FN = () => {
      const s = window.__t.S();
      return JSON.stringify([
        s.state.farm.save(),
        s.state.trees.save(),
        (s.state.day?.energy ?? s.state.energy).current,
      ]);
    };
  });
  const point = (t) =>
    q.evaluate((t) => {
      const s = window.__t.S();
      const c = s.cameras.main;
      const r = window.__game.canvas.getBoundingClientRect();
      const k = r.width / window.__game.canvas.width;
      return {
        x: r.left + (c.x + (t.x * 16 + 8 - c.worldView.x) * c.zoom) * k,
        y: r.top + (c.y + (t.y * 16 + 8 - c.worldView.y) * c.zoom) * k,
      };
    }, t);
  /** Tap the nth visible animal (not the very nearest), wait for the walk to end, report what happened. */
  const used = new Set();
  const tapOne = async (n, want) => {
    const pick = await q.evaluate(
      ({ n, want, used }) => {
        const T = window.__t;
        const s = T.S();
        const me = s.hereTile();
        const view = s.cameras.main.worldView;
        // A tap on a button or the toolbar never reaches the farm.
        const underUi = (t) => {
          const c = s.cameras.main;
          const x = c.x + (t.x * 16 + 8 - c.worldView.x) * c.zoom;
          const y = c.y + (t.y * 16 + 8 - c.worldView.y) * c.zoom;
          return (
            s.hud.covers(x, y) ||
            s.children.list.some(
              (o) =>
                o.input?.enabled && o.visible && o.getBounds?.().contains(x, y),
            )
          );
        };
        const list = [...s.animalHerd.actors.values()]
          .filter(
            (a) =>
              a.fade === 0 &&
              !used.includes(a.id) &&
              (!want || a.mode === want) &&
              view.contains(a.x, a.y - 8) &&
              !underUi(T.tileOfActor(a)) &&
              Math.abs(T.tileOfActor(a).x - me.x) +
                Math.abs(T.tileOfActor(a).y - me.y) >=
                2,
          )
          .sort((a, b) => a.id - b.id);
        const a = list[(n * 3) % Math.max(1, list.length)];
        if (!a) return undefined;
        s.message = "";
        return {
          id: a.id,
          tile: T.tileOfActor(a),
          // A finger aims at the body.
          at: { x: a.x / 16 - 0.5, y: (a.y - 6) / 16 - 0.5 },
          from: me,
          service: s.map.serviceAt(T.tileOfActor(a).x, T.tileOfActor(a).y)
            ?.kind,
          walking: a.mode === "walk",
          before: window.SNAP_FN(),
        };
      },
      { n, want, used: [...used] },
    );
    if (!pick) return { skipped: true };
    used.add(pick.id);
    const at = await point(pick.at);
    await q.touchscreen.tap(at.x, at.y);
    await sleepMs(300);
    for (let i = 0; i < 60; i++) {
      if (await q.evaluate(() => window.__t.S().tapPath.length === 0)) break;
      await sleepMs(200);
    }
    await sleepMs(400);
    return q.evaluate(
      ({ pick }) => {
        const T = window.__t;
        const s = T.S();
        const an = s.state.animals.animals.find((x) => x.id === pick.id);
        const a = s.animalHerd.actors.get(pick.id);
        return {
          id: pick.id,
          species: an.species,
          walking: pick.walking,
          tapped: pick.tile,
          from: pick.from,
          service: pick.service,
          end: s.hereTile(),
          petted: an.petted,
          mode: a?.mode,
          nothingElse: window.SNAP_FN() === pick.before,
          message: s.message,
          windows: window.__game.scene
            .getScenes(true)
            .map((o) => o.scene.key)
            .filter((k) => k !== "farm"),
        };
      },
      { pick },
    );
  };
  if (on("j")) {
    await fill("all", q);
    await enter("farm", 600, q);
    await sleepMs(2500);
    await q.evaluate(HELP);
    // They walk out over the first hour: let a few minutes pass so many are about the farm.
    await q.evaluate(() => {
      window.__t.stepper()(2400);
      // A wider view, so 8 different animals are in sight.
      window.__t.S().cameras.main.setZoom(1.6);
    });
    const rs = [];
    // Every other tap waits for an animal that is walking: it must stop and wait for the player.
    for (let n = 0; n < 8; n++) {
      let r = { skipped: true };
      for (let i = 0; i < 40 && r.skipped; i++) {
        r = await tapOne(n, n % 2 ? "walk" : undefined);
        if (r.skipped) await sleepMs(300);
      }
      rs.push(r);
    }
    const tried = rs.filter((r) => !r.skipped);
    const petted = tried.filter((r) => r.petted).length;
    log({
      case: "j-finger-taps-farm",
      tried: tried.length,
      petted,
      gotAway: tried.length - petted,
      walkingWhenTapped: tried.filter((r) => r.walking).length,
      walkingAndPetted: tried.filter((r) => r.walking && r.petted).length,
      results: tried,
      pass:
        tried.length === 8 &&
        tried.every((r) => r.nothingElse && !r.windows.length) &&
        petted === tried.length,
    });
  }
  if (on("k")) {
    for (const [when, minutes, want] of [
      ["day", 600, undefined],
      ["night", 1320, "sleep"],
    ]) {
      await fill("none", q);
      await enter("barn", minutes, q);
      await sleepMs(2500);
      await q.evaluate(HELP);
      await q.evaluate(() => {
        window.__t.stepper()(40);
      });
      const r = await tapOne(0, want);
      log({
        case: `k-barn-tap-${when}`,
        ...r,
        pass:
          !r.skipped &&
          r.petted &&
          r.nothingElse &&
          (when === "day" || r.mode === "sleep"),
      });
    }
  }
}
process.exit(0);
