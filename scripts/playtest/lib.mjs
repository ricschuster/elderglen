import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
/** Screenshots, saves and logs go here. It is git-ignored. */
export const OUT = `${ROOT}playtest-out`;
fs.mkdirSync(`${OUT}/shots`, { recursive: true });
/** The dev server to play against. It must be `npm run dev`: the scripts use `window.farmDebug`. */
export const GAME_URL = process.env.BASE_URL ?? "http://localhost:5173/";
/** Every map by id, so the bot can path on whichever map it is standing in. */
const MAPS = Object.fromEntries(
  [
    "farm",
    "house",
    "sawmill",
    "hall",
    "cellar",
    "green",
    "hedge",
    "mine",
    "farm-cave",
    "forest",
    "delta",
    "mountain",
    "fisher-hut",
    "fisher-loft",
    "beach-elf-house",
    "forge",
    "forest-farmstead",
    "hermit-tower",
    "quarry",
    "cove",
    "hearthwell",
    "general-store",
    "secret-woods",
  ].map((id) => {
    const map = JSON.parse(
      fs.readFileSync(`${ROOT}src/content/maps/${id}.json`, "utf8"),
    );
    const exits = new Set();
    for (const layer of map.layers)
      for (const o of layer.objects ?? [])
        if ((o.class ?? o.type) === "exit")
          for (let y = 0; y < Math.max(1, o.height / 16); y++)
            for (let x = 0; x < Math.max(1, o.width / 16); x++)
              exits.add(
                `${Math.floor(o.x / 16) + x},${Math.floor(o.y / 16) + y}`,
              );
    // Trees stand in the way (stage 2 and up) until the player fells them.
    const trees = new Set();
    for (const layer of map.layers)
      for (const o of layer.objects ?? [])
        if (
          (o.class ?? o.type) === "tree" &&
          (o.properties?.find((p) => p.name === "stage")?.value ?? 5) > 1
        )
          trees.add(`${Math.floor(o.x / 16)},${Math.floor(o.y / 16)}`);
        // A large stump stands on a 2 by 2 block from its marker's tile (note 119 step 10.7).
        else if ((o.class ?? o.type) === "stump")
          for (const [dx, dy] of [
            [0, 0],
            [1, 0],
            [0, 1],
            [1, 1],
          ])
            trees.add(
              `${Math.floor(o.x / 16) + dx},${Math.floor(o.y / 16) + dy}`,
            );
    // The bot plays at tier 0. On a map that grows (a layer named `-tN`), a
    // cell with no tier 0 ground is black void, so it counts as blocked.
    const col = [...map.layers.find((l) => l.name === "collision").data];
    if (map.layers.some((l) => /-t\d+$/.test(l.name))) {
      const ground = map.layers.find((l) => l.name === "ground").data;
      ground.forEach((g, i) => {
        if (g === 0) col[i] = 1;
      });
    }
    return [
      id,
      {
        W: map.width,
        H: map.height,
        col,
        exits,
        trees,
      },
    ];
  }),
);
/** The map the bot is on. `walkTo` sets it from the game before it plans. */
let here = "farm";
export const setMap = (id) => {
  here = id;
};
/** Tiles the game says are blocked now (rocks, machines, felled trees...). */
let live = new Set();
let liveRead = false;
const blockedT = (x, y) => {
  const { W, H, col, trees } = MAPS[here];
  return (
    live.has(`${x},${y}`) ||
    x < 0 ||
    y < 0 ||
    x >= W ||
    y >= H ||
    col[y * W + x] !== 0 ||
    (!liveRead && trees.has(`${x},${y}`))
  );
};
/** A tile the game blocks only because something stands on it (a tree, a rock). */
const clearable = (x, y) => {
  const { W, H, col, exits } = MAPS[here];
  return (
    live.has(`${x},${y}`) &&
    x >= 0 &&
    y >= 0 &&
    x < W &&
    y < H &&
    col[y * W + x] === 0 &&
    !exits.has(`${x},${y}`)
  );
};
export const isWalk = (x, y) =>
  !blockedT(x, y) && !MAPS[here].exits.has(`${x},${y}`);
const cx = (tx) => tx * 16 + 8;
const cy = (ty) => ty * 16 + 11;

/** The world speed asked of the dev build (`SPEED=N`), 1 by default. */
export const SPEED = Math.max(1, Number(process.env.SPEED) || 1);
/**
 * The game moves whole frames, so at SPEED=N the smallest step is about 1.3 * N
 * pixels. The bot must stop within a tolerance of that size, and release a
 * little early to allow for the key-up delay.
 */
const TOL = Math.max(2, 1.4 * SPEED);
const LEAD = 0.7 * SPEED;
export const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
export const findings = [];
export function finding(msg) {
  findings.push(msg);
  log("FINDING: " + msg);
}
const t0 = Date.now();
export function log(...a) {
  const s = ((Date.now() - t0) / 1000).toFixed(0).padStart(5);
  console.log(`[${s}s]`, ...a);
}

/** A Galaxy Tab A 10.4 (SM-T500) in landscape: 1200x700 CSS pixels with browser bars. */
export const TABLET = {
  viewport: { width: 1200, height: 700 },
  deviceScaleFactor: 1.67,
  hasTouch: true,
  isMobile: true,
};

/** The stage asked for with `--stage <name>` or the STAGE variable, if any. */
export function stageArg() {
  const i = process.argv.indexOf("--stage");
  return (i > 0 ? process.argv[i + 1] : process.env.STAGE) || undefined;
}

/** Put the game at a named stage (`window.farmStage`, dev build) and wait for the scene to restart. */
export async function toStage(p, name) {
  const r = await p.evaluate((n) => window.farmStage?.(n), name);
  if (!r) throw new Error(`no farmStage hook (dev build, farm scene up?)`);
  if (r.problems.length)
    throw new Error(`stage ${name}: ${r.problems.join("; ")}`);
  await sleepMs(800);
  return r;
}

/** Wait for the title after a reload: loading takes longer as the art grows. */
export async function waitTitle(p) {
  await p
    .waitForFunction(
      () => window.__game?.scene?.isActive("title") === true,
      null,
      { timeout: 60000 },
    )
    .catch(() => {});
  await sleepMs(500);
}

/** Click a button by its words (the nth from the top), wherever the screen has put it now. */
export async function clickText(p, words, nth = 0) {
  const at = await p.evaluate(
    ([words, nth]) => {
      const hits = window.__game.scene.getScenes(true).flatMap((sc) => {
        const c = sc.cameras.main;
        return sc.children.list
          .filter((o) => o.type === "Text" && o.visible && o.text === words)
          .map((o) => {
            const m = o.getCenter();
            return {
              x: c.x + c.width / 2 + (m.x - c.scrollX - c.width / 2) * c.zoom,
              y: c.y + c.height / 2 + (m.y - c.scrollY - c.height / 2) * c.zoom,
            };
          });
      });
      return hits.sort((a, b) => a.y - b.y)[nth];
    },
    [words, nth],
  );
  if (!at) throw new Error(`no "${words}" on the screen`);
  await p.mouse.click(at.x, at.y);
}

/**
 * Wait for the dev hooks and the farm scene: a cold load (the first page of a new server, a reload, a restart
 * from the title) takes far longer than any fixed sleep.
 */
export async function waitHooks(p) {
  await p.waitForFunction(
    () =>
      typeof window.farmDebug === "function" &&
      window.__game?.scene.isActive("farm"),
    null,
    { timeout: 90000 },
  );
  await sleepMs(500);
}

export async function launch({
  fresh,
  context,
  profile = "desktop",
  bindings,
  scheme = "stick",
  lean = false,
  // gpu: draw on the graphics card, so frame times are real (perf.mjs).
  gpu = false,
}) {
  // DEVICE_CDP: drive Chrome on a real device (adb forward tcp:9222
  // localabstract:chrome_devtools_remote) instead of a headless browser.
  const device = process.env.DEVICE_CDP;
  const b = device
    ? await chromium.connectOverCDP(device)
    : await chromium.launch({
        executablePath: process.env.CHROMIUM_PATH || undefined,
        channel: gpu ? "chromium" : undefined,
        // lean: fewer threads and no GPU work, for the many-worker sweep.
        args: lean
          ? [
              "--renderer-process-limit=1",
              "--disable-gpu",
              "--num-raster-threads=1",
              "--disable-dev-shm-usage",
              "--disable-gpu-compositing",
            ]
          : gpu
            ? [
                "--use-gl=angle",
                "--use-angle=gl",
                "--enable-gpu",
                "--ignore-gpu-blocklist",
                "--enable-precise-memory-info",
              ]
            : [],
      });
  const p = device
    ? b
        .contexts()[0]
        .pages()
        .find((q) => q.url().startsWith(GAME_URL.slice(0, 22)))
    : await b.newPage(context ?? { viewport: { width: 960, height: 540 } });
  if (device) await p.bringToFront();
  // Set the profile explicitly, so a run never depends on the machine's
  // pointer type (note 45). The bindings stay at their defaults unless given.
  await p.addInitScript(
    ({ profile, bindings, scheme }) => {
      localStorage.setItem(
        "elderglen-settings",
        JSON.stringify({ version: 1, profile, touchScheme: scheme, bindings }),
      );
    },
    { profile, bindings, scheme },
  );
  // window.simStep(game, time, dt): one whole game step without the drawing. Scenes, events and cameras
  // run as usual. Headless Chromium draws in software (60 to 80 ms a frame on the farm), so a script that
  // runs the clock on steps with this. Pictures still work: the next real frame draws. DRAW=1 draws every step.
  await p.addInitScript((draw) => {
    const skip = () => {};
    window.simStep = (g, t, dt) => {
      if (draw) return g.step(t, dt);
      const r = g.renderer;
      r.preRender = r.render = r.postRender = skip;
      try {
        g.step(t, dt);
      } finally {
        // The skips sit on the instance: deleting them brings the class's own methods back.
        delete r.preRender;
        delete r.render;
        delete r.postRender;
      }
    };
  }, process.env.DRAW === "1");
  // STILL=1: the page never hears of a changed source file, so an edit elsewhere cannot reload it mid-run.
  if (process.env.STILL)
    await p.addInitScript(() => {
      const Real = window.WebSocket;
      window.WebSocket = class extends Real {
        constructor(url, protocols) {
          if (/^vite/.test(String(protocols)))
            return Object.assign(new EventTarget(), { send() {} });
          super(url, protocols);
        }
      };
    });
  // SEED makes Math.random repeatable, so two builds can be compared on the
  // same weather, forage and trees.
  if (process.env.SEED)
    await p.addInitScript((seed) => {
      let a = Number(seed) >>> 0;
      Math.random = () => {
        a = (a + 0x6d2b79f5) >>> 0;
        let t = a;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }, process.env.SEED);
  const errs = [];
  p.on("pageerror", (e) => {
    errs.push(e.message);
    console.log((e.stack ?? "").split("\n").slice(0, 6).join("\n"));
  });
  p.on("console", (m) => {
    if (m.type() === "error" || m.type() === "warning") {
      const t = m.text();
      // Browser performance notes, not game errors. Chrome's willReadFrequently
      // hint fires once a page for Phaser's canvas textures read back on load.
      if (!/GL Driver Message|GPU stall|willReadFrequently/.test(t))
        errs.push(`${m.type()}: ${t}`);
    }
  });
  await p.route(/\/src\/main\.ts/, async (route) => {
    const res = await route.fetch();
    let t = await res.text();
    t = t.replace(
      /new Phaser\.Game\(|new [\w$]+\.Game\(/,
      (m) => "window.__game = " + m,
    );
    await route.fulfill({ response: res, body: t });
  });
  // SPEED=N asks the dev build to run the world N times faster (FarmScene).
  const q = [
    fresh ? "new" : "",
    process.env.SPEED ? `speed=${process.env.SPEED}` : "",
  ]
    .filter(Boolean)
    .join("&");
  await p.goto(GAME_URL + (q ? `?${q}` : ""));
  await sleepMs(1500);
  // The dev hooks install when the farm scene is up, which takes several
  // seconds on a cold load; wait for them instead of a fixed sleep.
  await p
    .waitForFunction(() => typeof window.farmDebug === "function", null, {
      timeout: 60000,
    })
    .catch(() => {});
  // `--stage <name>` or STAGE=<name>: start at a named stage (docs/design/42_debug_menu.md).
  const stage = stageArg();
  if (stage) await toStage(p, stage);
  return { b, p, errs };
}

/**
 * The farm's last line (news or box, note 146 G7). Closes the dialogue box if it is up, so the
 * script can walk on.
 */
export async function said(p) {
  await sleepMs(200);
  const line = await p.evaluate(
    () => window.__game.scene.getScene("farm").message ?? "",
  );
  if (await p.evaluate(() => window.__game.scene.isActive("dialogue"))) {
    await p.keyboard.press("Escape");
    await sleepMs(300);
  }
  return line;
}

export class Bot {
  constructor(p, errs) {
    this.p = p;
    this.errs = errs;
  }
  dbg() {
    return this.p.evaluate(() => window.farmDebug());
  }
  /** Read the map and the game's own blocked tiles, so planning matches the game. */
  async refreshMap() {
    const r = await this.p.evaluate(() => ({
      map: window.farmDebug().map,
      blocked: window.farmBlocked ? window.farmBlocked() : [],
    }));
    here = r.map;
    live = new Set(r.blocked);
    liveRead = r.blocked.length > 0;
    return r.map;
  }
  /** Live read of the game state. Used only to observe and verify. */
  snap() {
    return this.p.evaluate(() => {
      const g = window.__game;
      const s = g.registry.get("state");
      const scenes = g.scene.getScenes(true).map((x) => x.scene.key);
      return {
        scenes,
        day: s.day.clock.day,
        minutes: s.day.clock.minutes,
        energy: s.day.energy.current,
        over: s.day.over,
        money: s.money,
        weather: s.weather,
        endSeen: s.endSeen,
        inv: s.inventory.save(),
        plots: [...s.farm.each()].map(({ x, y, plot }) => ({
          x,
          y,
          ...plot,
          ripe: s.farm.isRipe(x, y),
        })),
        forage: [...s.forage.each()],
        hall: s.hall.save(),
        skills: s.skills.save(),
        selected: g.registry.get("selected") ?? 0,
      };
    });
  }
  count(snap, id) {
    return snap.inv.reduce((n, s) => (s && s.id === id ? n + s.count : n), 0);
  }
  /** Count of a good at any quality (`parsnip`, `parsnip@gold`, ...). */
  countBase(snap, id) {
    return snap.inv.reduce(
      (n, s) => (s && s.id.split("@")[0] === id ? n + s.count : n),
      0,
    );
  }
  async key(k, wait = 60) {
    await this.p.keyboard.press(k);
    await sleepMs(wait);
    // A level 5 skill opens the profession scene after the action that earned
    // it, and the farm stays paused until one is chosen.
    if (k === "KeyC" || k === "KeyX") await this.pickProfession();
    // Z asks before it ends the day (note 148): the answer here is Yes.
    if (
      k === "z" &&
      (await this.p.evaluate(() => window.__game.scene.isActive("bed")))
    ) {
      await this.p.keyboard.press("Enter");
      await sleepMs(wait);
    }
  }
  /** Answer the profession scene if it is open: key 1, or 2 with PROFESSION=2. */
  async pickProfession() {
    const open = await this.p.evaluate(() =>
      window.__game.scene.isActive("profession"),
    );
    if (!open) return;
    const pick = process.env.PROFESSION === "2" ? "2" : "1";
    const before = await this.snap();
    await this.p.keyboard.press(pick);
    await sleepMs(150);
    const after = await this.snap();
    if (after.scenes.includes("profession"))
      finding(`profession scene stayed open after key ${pick}`);
    else
      log(
        `profession chosen with key ${pick}:`,
        JSON.stringify(after.skills),
        "was",
        JSON.stringify(before.skills),
      );
  }
  async shot(name) {
    await this.p.screenshot({
      path: `${OUT}/shots/${process.env.PERSONA ?? "expert"}-${name}.png`,
    });
  }

  async holdAxis(axis, target) {
    for (let i = 0; i < 3; i++) {
      const d = await this.dbg();
      const diff = target - d.pos[axis];
      if (Math.abs(diff) <= TOL) return;
      const k =
        axis === "x"
          ? diff > 0
            ? "ArrowRight"
            : "ArrowLeft"
          : diff > 0
            ? "ArrowDown"
            : "ArrowUp";
      await this.p.keyboard.down(k);
      const limit = Date.now() + (Math.abs(diff) / 80) * 1000 + 1500;
      for (;;) {
        const c = (await this.dbg()).pos[axis];
        if (
          (diff > 0 && c >= target - LEAD) ||
          (diff < 0 && c <= target + LEAD)
        )
          break;
        if (Date.now() > limit) break;
      }
      await this.p.keyboard.up(k);
      await sleepMs(30);
    }
  }

  bfs(from, to) {
    const key = (x, y) => `${x},${y}`;
    const prev = new Map([[key(from.x, from.y), null]]);
    const q = [from];
    for (let i = 0; i < q.length; i++) {
      const c = q[i];
      if (c.x === to.x && c.y === to.y) break;
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ]) {
        const nx = c.x + dx,
          ny = c.y + dy,
          k = key(nx, ny);
        if (prev.has(k) || !isWalk(nx, ny)) continue;
        prev.set(k, c);
        q.push({ x: nx, y: ny });
      }
    }
    if (!prev.has(key(to.x, to.y))) return null;
    const path = [];
    for (let c = to; c; c = prev.get(key(c.x, c.y))) path.push(c);
    return path.reverse();
  }
  /**
   * Boxed in (trees spread and regrow on the farm): find the shortest route to
   * the target that may pass through blocked tiles, and cut the first one with
   * the axe, then the pickaxe. A player can do the same, so being walled in is
   * a bot limit, not a game bug. Returns true when a tile was cleared.
   */
  async clearWay(from, to) {
    const key = (x, y) => `${x},${y}`;
    const prev = new Map([[key(from.x, from.y), null]]);
    const q = [from];
    for (let i = 0; i < q.length; i++) {
      const c = q[i];
      if (c.x === to.x && c.y === to.y) break;
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ]) {
        const nx = c.x + dx,
          ny = c.y + dy,
          k = key(nx, ny);
        if (prev.has(k) || !(isWalk(nx, ny) || clearable(nx, ny))) continue;
        prev.set(k, c);
        q.push({ x: nx, y: ny });
      }
    }
    if (!prev.has(key(to.x, to.y))) return false;
    const path = [];
    for (let c = to; c; c = prev.get(key(c.x, c.y))) path.push(c);
    path.reverse();
    const bi = path.findIndex((c) => !isWalk(c.x, c.y));
    if (bi < 1) return false;
    const stand = path[bi - 1],
      blk = path[bi];
    log(`boxed in: clearing ${blk.x},${blk.y} from ${stand.x},${stand.y}`);
    if (stand.x !== from.x || stand.y !== from.y)
      await this.walkTo(stand.x, stand.y);
    const dir =
      blk.x > stand.x
        ? "right"
        : blk.x < stand.x
          ? "left"
          : blk.y > stand.y
            ? "down"
            : "up";
    for (const slot of [2, 3]) {
      await this.select(slot);
      await this.face(dir);
      // Hold Use, as a player chops. A felled tree leaves a stump that blocks
      // too, so keep holding until the tile is free (or 25 s have passed).
      const t0 = Date.now();
      await this.p.keyboard.down("KeyC");
      while (Date.now() - t0 < 25000) {
        await sleepMs(200);
        await this.refreshMap();
        if (isWalk(blk.x, blk.y)) break;
      }
      await this.p.keyboard.up("KeyC");
      await sleepMs(100);
      if (isWalk(blk.x, blk.y)) return true;
    }
    return false;
  }
  dist(from, to) {
    const p = this.bfs(from, to);
    return p ? p.length : Infinity;
  }

  /**
   * Walk by the game's own tap route (the dev hook `farmWalk`), so no key hold
   * is timed from outside. True on arrival. False when the hook is missing or
   * there is no route, and the caller falls back to key holds.
   */
  async hookWalk(tx, ty) {
    const ok = await this.p.evaluate(
      ([x, y]) => (window.farmWalk ? window.farmWalk(x, y) : false),
      [tx, ty],
    );
    if (!ok) {
      log(`hookWalk: no route to ${tx},${ty}`);
      return false;
    }
    // Long routes take a while on a busy machine, so give up only when the
    // player has made no progress for a while (or after two minutes in all).
    const hardLimit = Date.now() + 120000;
    let lastKey = "";
    let lastMove = Date.now();
    let checked = Date.now();
    for (;;) {
      await sleepMs(25);
      const d = await this.dbg();
      // A story screen that opens on the way pauses the farm: close it, and the walk goes on.
      if (Date.now() - lastMove > 1500 && Date.now() - checked > 1500) {
        checked = Date.now();
        await this.dismissModals();
      }
      if (!d.walking) return d.tile.x === tx && d.tile.y === ty;
      const k = `${d.tile.x},${d.tile.y}`;
      if (k !== lastKey) {
        lastKey = k;
        lastMove = Date.now();
      }
      if (Date.now() - lastMove > 8000 || Date.now() > hardLimit) {
        const sn = await this.snap();
        log(
          `hookWalk timed out: tile ${JSON.stringify(d.tile)} map ${d.map} scenes ${sn.scenes} target ${tx},${ty}`,
        );
        return false;
      }
    }
  }

  /** Set to true in a script that is not about the story: scenes that start by themselves are skipped. */
  skipScenes = false;

  /** Skip the heart event, song or story scene on screen, and any that follows it at once. */
  async skipScene() {
    const on = () =>
      this.p.evaluate(() => window.__game.scene.isActive("heart-event"));
    for (let i = 0; i < 40 && (await on()); i++) {
      if (i === 0) log("skipping a scene (started by the game)");
      await this.p.keyboard.press("Escape");
      await sleepMs(500);
    }
    if (await on()) finding("a story scene could not be skipped");
  }

  /** The words in the dialogue box on screen. */
  boxWords() {
    return this.p.evaluate(() =>
      window.__game.scene
        .getScene("dialogue")
        .children.list.filter((o) => o.type === "Text" && o.visible)
        .map((o) => o.text)
        .join(" | "),
    );
  }

  /**
   * Close a story screen the game opens by itself in the morning (the Greencoat
   * when the mines open, the cave choice, the orders board intro). It pauses the
   * farm, so no walk or key press reaches the player until it is closed. Without
   * this a persona run stalled for minutes at the first of them (day 5).
   */
  async dismissModals() {
    if (this.skipScenes) await this.skipScene();
    for (let i = 0; i < 3; i++) {
      const open = await this.p.evaluate(() =>
        ["greencoat", "cave-choice", "orders", "name-horse", "dialogue"].filter(
          (k) => window.__game.scene.isActive(k),
        ),
      );
      if (open.length === 0) return;
      const words = open.includes("dialogue") ? await this.boxWords() : "";
      log(`closing ${open} (opened by the game) ${words}`);
      await this.p.keyboard.press("Escape");
      await sleepMs(500);
    }
  }

  /**
   * Walk onto a tile that opens a screen as soon as it is stepped on (a bed, note 134), which `walkTo` cannot:
   * the walk never arrives. True once `scene` is up.
   */
  async stepInto(tx, ty, scene) {
    await this.p.evaluate(([x, y]) => window.farmWalk(x, y), [tx, ty]);
    for (let i = 0; i < 100; i++) {
      if ((await this.snap()).scenes.includes(scene)) return true;
      await sleepMs(100);
    }
    return false;
  }

  async walkTo(tx, ty) {
    for (let attempt = 0; attempt < 4; attempt++) {
      await this.dismissModals();
      await this.refreshMap();
      const d = await this.dbg();
      if (await this.hookWalk(tx, ty)) {
        await sleepMs(20);
        return;
      }
      const path = this.bfs(d.tile, { x: tx, y: ty });
      if (!path) {
        if (await this.clearWay(d.tile, { x: tx, y: ty })) continue;
        throw new Error(`no path ${JSON.stringify(d.tile)} -> ${tx},${ty}`);
      }
      // split into straight runs
      let i = 0;
      while (i < path.length - 1) {
        const a = path[i];
        const dx = path[i + 1].x - a.x,
          dy = path[i + 1].y - a.y;
        let j = i + 1;
        while (
          j + 1 < path.length &&
          path[j + 1].x - path[j].x === dx &&
          path[j + 1].y - path[j].y === dy
        )
          j++;
        if (dx !== 0) await this.holdAxis("x", cx(path[j].x));
        else await this.holdAxis("y", cy(path[j].y));
        i = j;
      }
      await this.holdAxis("x", cx(tx));
      await this.holdAxis("y", cy(ty));
      const e = await this.dbg();
      if (e.tile.x === tx && e.tile.y === ty) return;
      log(`walkTo retry: at ${JSON.stringify(e.tile)} wanted ${tx},${ty}`);
    }
    throw new Error(`could not reach ${tx},${ty}`);
  }

  async face(dir, holdMs = 45) {
    // Above normal speed one slow frame of a key hold can cross a tile, so turn by the dev hook. At normal
    // speed the real key is pressed, so the input path stays tested.
    if (SPEED > 1) {
      await this.p.evaluate((d) => window.farmFace(d), dir);
      await sleepMs(60);
      return;
    }
    const k = {
      up: "ArrowUp",
      down: "ArrowDown",
      left: "ArrowLeft",
      right: "ArrowRight",
    }[dir];
    await this.p.keyboard.down(k);
    await sleepMs(holdMs);
    await this.p.keyboard.up(k);
    await sleepMs(30);
  }

  async select(i) {
    // Tab turns the pack row; the number keys pick a slot in it.
    for (let n = 0; n < 4; n++) {
      if (Math.floor((await this.snap()).selected / 12) === Math.floor(i / 12))
        break;
      await this.key("Tab");
    }
    await this.key("1234567890-="[i % 12]);
    const s = (await this.snap()).selected;
    if (s !== i) throw new Error(`select ${i} got ${s}`);
  }

  /** Face a neighbour tile and use the held tool once. */
  async useToward(dir) {
    await this.face(dir);
    const before = await this.dbg();
    await this.key("KeyC", 90);
    return before;
  }

  /** Walk next to a target tile and press `key` on it (Use by default). */
  async useAt(tx, ty, prefer, key = "KeyC") {
    // The bot may have left a door since the last walk, so read the map first.
    await this.refreshMap();
    const cands = [
      { x: tx, y: ty + 1, dir: "up" },
      { x: tx, y: ty - 1, dir: "down" },
      { x: tx - 1, y: ty, dir: "right" },
      { x: tx + 1, y: ty, dir: "left" },
    ].filter((c) => isWalk(c.x, c.y));
    const d = await this.dbg();
    // Prefer a stand tile with a free tile behind it: walking in from there sets the facing without a turn tap.
    const back = { up: [0, 1], down: [0, -1], left: [1, 0], right: [-1, 0] };
    const runUp = (c) => isWalk(c.x + back[c.dir][0], c.y + back[c.dir][1]);
    let best = null,
      bd = Infinity;
    for (const c of cands) {
      const dd =
        prefer && prefer.x === c.x && prefer.y === c.y
          ? -1
          : this.dist(d.tile, c) + (runUp(c) ? 0 : 20);
      if (dd < bd) {
        bd = dd;
        best = c;
      }
    }
    if (!best) throw new Error(`no stand tile for ${tx},${ty}`);
    // The turn is a short key hold that nudges the player a few pixels. On a
    // slow frame (a loaded machine runs under 20 fps, and each frame moves up
    // to 4 px) the nudge can cross into the next tile and the game then faces a
    // tile too far. That is the playtest's timing, not a game bug (the farmer
    // is 8 px from a tile edge when centred), so re-centre and turn again.
    for (let attempt = 0; attempt < 4; attempt++) {
      await this.walkTo(best.x, best.y);
      // Face by arriving: step back from the stand tile and walk the last tile
      // toward the target. The walk itself sets the facing, so there is no turn
      // tap that a slow frame can stretch into a tile (the game turns by
      // moving, and a tap held over 2 or 3 frames travels 8 to 12 px).
      const step = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }[
        best.dir
      ];
      const bx = best.x - step[0],
        by = best.y - step[1];
      if (isWalk(bx, by)) {
        await this.walkTo(bx, by);
        await this.walkTo(best.x, best.y);
        const a = await this.dbg();
        if (
          a.facing === best.dir &&
          a.tile.x === best.x &&
          a.tile.y === best.y &&
          a.target.x === tx &&
          a.target.y === ty
        )
          break;
      } else if (SPEED === 1) {
        // The tile behind is blocked (a plot row beside the aisle), so a turn
        // tap is needed. A slow frame can stretch it to 9 to 13 px, more than
        // the 8 px from the centre to the tile edge, so stand a few px back
        // from the target first (the body keeps clear of the wall behind).
        const back = 4;
        if (step[0] !== 0)
          await this.holdAxis("x", cx(best.x) - step[0] * (back - 1));
        else await this.holdAxis("y", cy(best.y) - step[1] * back);
      }
      // Each retry holds the key shorter, so a slow frame cannot carry the
      // nudge into the target tile again (the expert run, note 125 step 6).
      await this.face(best.dir, [45, 24, 12, 6][attempt]);
      const f = await this.dbg();
      if (f.target.x === tx && f.target.y === ty) break;
      log(
        `facing mismatch: target ${JSON.stringify(f.target)} wanted ${tx},${ty}; stood for ${best.x},${best.y} facing ${best.dir}, game has tile ${JSON.stringify(f.tile)} pos ${JSON.stringify(f.pos)} facing ${f.facing}`,
      );
      if (attempt === 3) finding(`could not face ${tx},${ty} after 4 turns`);
    }
    await this.key(key, 90);
    return best;
  }

  /** Walk next to a target tile and press Action on it (open, pick, harvest). */
  async actAt(tx, ty, prefer) {
    return this.useAt(tx, ty, prefer, "KeyX");
  }
}

/** Waits out a map change: the screen stays dark until the next map is painted (note 147 W3b). */
export async function arrived(p) {
  await sleepMs(300);
  await p.waitForFunction(
    () => {
      const farm = window.__game.scene.getScene("farm");
      return window.__game.scene.isActive("farm") && !farm.goingTo;
    },
    null,
    { timeout: 10000 },
  );
  await sleepMs(900);
}
