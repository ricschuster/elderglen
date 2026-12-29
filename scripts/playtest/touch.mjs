// The touch persona: a tablet player who only uses the screen. Everything is
// done with touch events in a tablet-sized, touch-enabled browser: no keys.
import { readFileSync } from "node:fs";
import {
  launch,
  Bot,
  TABLET,
  log,
  sleepMs,
  finding,
  findings,
  isWalk,
  setMap,
  waitHooks,
} from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  context: TABLET,
  profile: "touch",
});
const bot = new Bot(p, errs);
const cdp = await p.context().newCDPSession(p);

/** Smallest comfortable touch target, in CSS pixels (about 8 mm on the T500). */
const MIN_TARGET = 40;

// ---- touch input ----------------------------------------------------------

const rect = () =>
  p.evaluate(() => {
    const r = document.querySelector("canvas").getBoundingClientRect();
    return { left: r.left, top: r.top, width: r.width, height: r.height };
  });
/**
 * Canvas coordinates (CSS pixels from the canvas corner, as `targets` gives
 * them) to page coordinates. The canvas is the window (note 64), so there is
 * no fixed game size to scale by.
 */
async function toPage(cx, cy) {
  const r = await rect();
  return { x: r.left + cx, y: r.top + cy };
}
const point = (id, x, y) => ({ id, x, y, radiusX: 8, radiusY: 8, force: 1 });
const touch = (type, pts) =>
  cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts });

async function tap(gx, gy, wait = 120) {
  const { x, y } = await toPage(gx, gy);
  await touch("touchStart", [point(1, x, y)]);
  await sleepMs(40);
  await touch("touchEnd", []);
  await sleepMs(wait);
}

/** The floating stick starts here: the left half, clear of the toolbar. */
const STICK = { fx: 0.15, fy: 0.45 };
const dirs = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] };
let stick = null;
async function stickDown() {
  const r = await rect();
  const a = await toPage(STICK.fx * r.width, STICK.fy * r.height);
  stick = a;
  await touch("touchStart", [point(0, a.x, a.y)]);
}
async function stickPush(dir, reach = 45) {
  const [dx, dy] = dirs[dir];
  await touch("touchMove", [
    point(0, stick.x + dx * reach, stick.y + dy * reach),
  ]);
}
async function stickUp() {
  await touch("touchEnd", []);
  stick = null;
}

/**
 * All interactive objects of a scene, as boxes in canvas CSS pixels (through
 * the scene's camera, which the menus and the farm HUD use to centre and scale)
 * with any label near them.
 */
function targets(key) {
  return p.evaluate((key) => {
    const sc = window.__game.scene.getScene(key);
    // The farm draws its HUD with a second, unzoomed camera.
    const cam = sc.cameras.cameras[sc.cameras.cameras.length - 1];
    const gs = window.__game.scale;
    const css =
      document.querySelector("canvas").getBoundingClientRect().width / gs.width;
    const sx = (x) =>
      (cam.x + cam.width / 2 + (x - cam.scrollX - cam.width / 2) * cam.zoom) *
      css;
    const sy = (y) =>
      (cam.y + cam.height / 2 + (y - cam.scrollY - cam.height / 2) * cam.zoom) *
      css;
    const sz = cam.zoom * css;
    const objs = sc.children.list;
    const texts = objs.filter((o) => o.type === "Text" && o.text);
    return objs
      .filter((o) => o.input && o.input.enabled && o.displayWidth < 900)
      .map((o) => {
        const x0 = o.x - o.displayWidth * o.originX;
        const y0 = o.y - o.displayHeight * o.originY;
        const t = texts.find(
          (t) =>
            t.x >= x0 - 2 &&
            t.x <= x0 + o.displayWidth + 2 &&
            t.y >= y0 - 2 &&
            t.y <= y0 + o.displayHeight + 2,
        );
        return {
          cx: sx(x0 + o.displayWidth / 2),
          cy: sy(y0 + o.displayHeight / 2),
          w: o.displayWidth * sz,
          h: o.displayHeight * sz,
          label: t ? t.text.replace(/\n/g, " ") : "",
          tip: o.name === "tip",
        };
      });
  }, key);
}

async function tapLabel(scene, label, nth = 0) {
  const all = (await targets(scene)).filter((t) => t.label === label);
  if (!all[nth]) throw new Error(`no touch target "${label}" in ${scene}`);
  await tap(all[nth].cx, all[nth].cy, 200);
}

/** Tap the button called `button` on the same row as the target `rowLabel`. */
async function tapRowButton(scene, rowLabel, button) {
  const all = await targets(scene);
  const row = all.find((t) => t.label.startsWith(rowLabel));
  if (!row) throw new Error(`no row "${rowLabel}" in ${scene}`);
  const b = all.find(
    (t) => t.label === button && Math.abs(t.cy - row.cy) < row.h / 2,
  );
  if (!b) throw new Error(`no "${button}" button on row "${rowLabel}"`);
  await tap(b.cx, b.cy, 200);
}

/** Check target sizes of a screen against the comfortable minimum. */
async function checkSizes(scene) {
  const small = (await targets(scene))
    // The E and H bars are readouts: their narrow hit zones only pin a tooltip.
    .filter((t) => !(scene === "farm" && (t.label === "E" || t.label === "H")))
    // So do the clock's small pictures (note 148).
    .filter((t) => !t.tip)
    .filter((t) => Math.min(t.w, t.h) < MIN_TARGET)
    .map((t) => `${t.label || "?"} ${t.w.toFixed(0)}x${t.h.toFixed(0)}`);
  if (small.length)
    finding(
      `${scene}: touch targets under ${MIN_TARGET} CSS px: ${[...new Set(small)].slice(0, 6).join(", ")}${small.length > 6 ? ` (+${small.length - 6} more)` : ""}`,
    );
  else log(`${scene}: all touch targets are ${MIN_TARGET} px or more`);
}

// ---- walking with the stick ----------------------------------------------

const cx = (tx) => tx * 16 + 8;
const cy = (ty) => ty * 16 + 11;

async function holdAxis(axis, target) {
  // The headless browser draws in software and can run well under 60 frames a second, and the
  // game slows its clock then (a frame counts at most 50 ms), so a walk may take several times
  // its wall time. Keep pushing while the player makes progress; give up after 3 pushes with none.
  let stalled = 0;
  for (let i = 0; i < 40 && stalled < 3; i++) {
    const d = await bot.dbg();
    const diff = target - d.pos[axis];
    if (Math.abs(diff) <= 4) return;
    const startAt = d.pos[axis];
    const dir =
      axis === "x" ? (diff > 0 ? "right" : "left") : diff > 0 ? "down" : "up";
    await stickDown();
    // Crawl for a short last step: on a real device the position poll lags a
    // few frames, which at full speed overshoots by more than the tolerance.
    await stickPush(dir, Math.abs(diff) < 14 ? 9 : 45);
    const limit = Date.now() + (Math.abs(diff) / 80) * 1000 + 1500;
    for (;;) {
      const c = (await bot.dbg()).pos[axis];
      if ((diff > 0 && c >= target - 0.7) || (diff < 0 && c <= target + 0.7))
        break;
      if (Date.now() > limit) break;
    }
    await stickUp();
    await sleepMs(40);
    const now = (await bot.dbg()).pos[axis];
    if (Math.abs(now - startAt) < 1) stalled++;
    else stalled = 0;
  }
}

async function walkTo(tx, ty) {
  const startMap = (await bot.dbg()).map;
  for (let attempt = 0; attempt < 4; attempt++) {
    const d = await bot.dbg();
    // The last try took an exit, and the fade was still on when it was checked.
    if (d.map !== startMap) return;
    // The live blocked tiles (trees, rocks, machines) change per game: plan around them.
    await bot.refreshMap();
    const path = bot.bfs(d.tile, { x: tx, y: ty });
    if (!path) {
      // A long way the script's planner loses (litter, edges): take the game's own route, as a tap would.
      if (!(await p.evaluate(([x, y]) => window.farmWalk(x, y), [tx, ty])))
        throw new Error(
          `no path to ${tx},${ty} from ${JSON.stringify((await bot.dbg()).tile)} on ${(await bot.dbg()).map}, scenes ${await sceneNow()}`,
        );
      // Bounded: a route the farmer is stuck on must end in an error, not a hang.
      for (let n = 0; n < 900 && (await bot.dbg()).walking; n++)
        await sleepMs(100);
      const now = await bot.dbg();
      // An exit on the way takes the farmer to the next map: that walk is over.
      if (now.map !== startMap || (now.tile.x === tx && now.tile.y === ty))
        return;
      await sleepMs(900);
      continue;
    }
    let i = 0;
    while (i < path.length - 1) {
      const a = path[i];
      const dx = path[i + 1].x - a.x;
      const dy = path[i + 1].y - a.y;
      let j = i + 1;
      while (
        j + 1 < path.length &&
        path[j + 1].x - path[j].x === dx &&
        path[j + 1].y - path[j].y === dy
      )
        j++;
      if (dx !== 0) await holdAxis("x", cx(path[j].x));
      else await holdAxis("y", cy(path[j].y));
      i = j;
    }
    await holdAxis("x", cx(tx));
    await holdAxis("y", cy(ty));
    const e = await bot.dbg();
    if (e.tile.x === tx && e.tile.y === ty) return;
  }
  throw new Error(`could not reach ${tx},${ty}`);
}

/** A short flick turns the player without leaving the tile. */
async function faceTo(dir) {
  await stickDown();
  // Just past the dead zone: turns the player at a crawl, so the tile holds.
  await stickPush(dir, 8);
  await sleepMs(80);
  await stickUp();
  await sleepMs(40);
}

async function useTool() {
  const t = (await targets("farm")).find((t) => t.label === "Use");
  if (!t) throw new Error("no Use button");
  await tap(t.cx, t.cy, 150);
}

/** Tap the Action button (it opens things, picks and harvests, and eats). */
async function actTool() {
  const t = (await targets("farm")).find((t) => t.label === "Action");
  if (!t) throw new Error("no Action button");
  await tap(t.cx, t.cy, 150);
}

async function selectSlot(i) {
  const vpH = (await rect()).height; // slots scrolled out of the column keep their input
  // The toolbar is a column of square slots down the left edge (it was a bottom row).
  const slots = (await targets("farm"))
    .filter((t) => t.cx < 80 && t.w < 70 && t.h < 70 && t.cy < vpH)
    .sort((a, c) => a.cy - c.cy);
  await tap(slots[i].cx, slots[i].cy, 100);
  const s = await bot.snap();
  if (s.selected !== i)
    finding(`tapping toolbar slot ${i} selected ${s.selected}`);
}

const sceneNow = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((x) => x.scene.key));

// ---- the run --------------------------------------------------------------

const vp = await rect();
log(
  `canvas ${vp.width.toFixed(0)}x${vp.height.toFixed(0)} CSS px at ${vp.left.toFixed(0)},${vp.top.toFixed(0)} in a 1200x700 page`,
);
if (vp.width > 1200.5 || vp.height > 700.5)
  finding("the game canvas is larger than the tablet viewport");
const scrolls = await p.evaluate(
  () =>
    document.documentElement.scrollWidth > innerWidth ||
    document.documentElement.scrollHeight > innerHeight,
);
if (scrolls) finding("the page scrolls on the tablet viewport");
await checkSizes("farm");

// 1. The stick moves the player and stops when released.
const t0 = await bot.dbg();
await stickDown();
await stickPush("right");
await sleepMs(500);
const t1 = await bot.dbg();
await stickUp();
await sleepMs(200);
const t2 = await bot.dbg();
const t3 = await bot.dbg();
if (t1.pos.x <= t0.pos.x + 4)
  finding("dragging the stick right did not move the player");
if (Math.abs(t3.pos.x - t2.pos.x) > 0.01)
  finding("the player kept moving after the finger lifted");
log(`stick: moved ${(t1.pos.x - t0.pos.x).toFixed(0)}px in 0.5s`);

// 2. Farming loop by touch. The toolbar is hoe, can, axe, pickaxe, then the bag.
// The first column from 16 whose tiles at rows 11 and 12 hold no starting litter
// (note 125 step 5a moved the litter into clumps, one on 16,12).
const PX = await p.evaluate(() => {
  const st = window.__game.registry.get("state");
  const free = (x, y) =>
    !st.twigs.at(x, y) &&
    !st.weeds.at(x, y) &&
    !st.rocks.at(x, y) &&
    !st.trees.at(x, y);
  for (let x = 16; x < 40; x++) if (free(x, 11) && free(x, 12)) return x;
  return 16;
});
log("farming column", PX);
await walkTo(PX, 12);
await faceTo("up");
const front = (await bot.dbg()).target;
log("facing", JSON.stringify(front));
await selectSlot(0); // hoe
await useTool();
let s = await bot.snap();
if (!s.plots.some((q) => q.x === front.x && q.y === front.y && q.tilled))
  finding("Use with the hoe did not till the tile in front");
// The toolbar is the first twelve backpack slots, tools included (note 102).
const seedSlot = s.inv.findIndex((x) => x && x.id === "parsnip-seed");
await selectSlot(seedSlot);
await useTool();
s = await bot.snap();
if (!s.plots.some((q) => q.x === front.x && q.y === front.y && q.crop))
  finding("Use with seeds did not plant");
await selectSlot(1); // can
await useTool();
s = await bot.snap();
if (!s.plots.some((q) => q.x === front.x && q.y === front.y && q.wateredToday))
  finding("Use with the can did not water");
log("till, plant, water by touch: done");
// Skip the growing days with the debug state, then harvest by touch.
await p.evaluate(
  ([x, y]) => {
    const st = window.__game.registry.get("state");
    st.farm.plotAt(x, y).crop.daysGrown = 99;
  },
  [front.x, front.y],
);
await selectSlot(0); // any tool: Action does the harvesting
const before = (await bot.snap()).inv;
await actTool();
s = await bot.snap();
if (bot.countBase(s, "parsnip") < 1)
  finding("Action did not harvest the ripe crop");
else log("harvest by touch: done");
void before;

// 2b. Hold Use to chop: a finger held on the Use button fells a tree and then
// its stump, and goods that do not fit in a full bag are picked up on the way.
async function holdUse(until, limit = 25000) {
  const t = (await targets("farm")).find((t) => t.label === "Use");
  const a = await toPage(t.cx, t.cy);
  await touch("touchStart", [point(1, a.x, a.y)]);
  const t0 = Date.now();
  while (!(await until()) && Date.now() - t0 < limit) await sleepMs(100);
  await touch("touchEnd", []);
  await sleepMs(200);
  return Date.now() - t0;
}
const treeHere = (x, y) =>
  p.evaluate(
    ([x, y]) => window.__game.registry.get("state").trees.at(x, y)?.stage ?? 0,
    [x, y],
  );
/**
 * Find a mature, standing, choppable tree on the current map from the game
 * state, with a free tile beside it to stand on. `skip` lists "x,y" keys of
 * trees to ignore. Returns { tree, stand, face } (face is the way to look).
 */
async function findTree(skip = []) {
  await bot.refreshMap();
  const from = (await bot.dbg()).tile;
  const found = await p.evaluate(
    ([skip, from]) => {
      const st = window.__game.registry.get("state");
      const blocked = new Set(window.farmBlocked());
      const sides = [
        ["down", 0, -1],
        ["up", 0, 1],
        ["right", -1, 0],
        ["left", 1, 0],
      ];
      const out = [];
      for (const t of st.trees.each()) {
        if (t.stump || t.cosmetic || t.large || t.tap || t.stage < 5) continue;
        if (skip.includes(`${t.x},${t.y}`)) continue;
        for (const [face, dx, dy] of sides) {
          const sx = t.x + dx;
          const sy = t.y + dy;
          if (blocked.has(`${sx},${sy}`)) continue;
          out.push({
            tree: { x: t.x, y: t.y },
            stand: { x: sx, y: sy },
            face,
            d: Math.abs(sx - from.x) + Math.abs(sy - from.y),
          });
        }
      }
      return out.sort((a, b) => a.d - b.d);
    },
    [skip, from],
  );
  for (const c of found) {
    if (bot.bfs(from, c.stand)) return c;
  }
  return null;
}
const c1 = await findTree();
if (!c1) throw new Error("no choppable tree reachable on the farm");
await walkTo(c1.stand.x, c1.stand.y);
await faceTo(c1.face);
const tr = (await bot.dbg()).target;
if (tr.x !== c1.tree.x || tr.y !== c1.tree.y)
  finding(
    `facing ${tr.x},${tr.y}, wanted the tree at ${c1.tree.x},${c1.tree.y}`,
  );
const stage = await treeHere(tr.x, tr.y);
log(`tree at ${tr.x},${tr.y}, stage ${stage}`);
await selectSlot(2); // axe
const wood0 = (await bot.dbg()).wood;
const e0 = (await bot.dbg()).energy;
// A single tap swings once and must not fell it.
await useTool();
if ((await treeHere(tr.x, tr.y)) === 0)
  finding("one tap on Use felled a mature tree");
const ms = await holdUse(async () => (await treeHere(tr.x, tr.y)) === 0);
const d2 = await bot.dbg();
if ((await treeHere(tr.x, tr.y)) !== 0)
  finding("holding Use on the button did not clear the tree and its stump");
else
  log(
    `hold to chop by touch: tree and stump gone in ${(ms / 1000).toFixed(1)}s, wood +${d2.wood - wood0} in the pack, energy -${(e0 - d2.energy).toFixed(0)}`,
  );
// Outdoors the goods land on the ground and are picked up by walking over them.
const woodOnGround = await p.evaluate(() =>
  window.__game.registry
    .get("state")
    .ground.each()
    .filter((q) => q.id === "wood")
    .reduce((n, q) => n + q.count, 0),
);
if (d2.wood + woodOnGround <= wood0) finding("chopping by touch gave no wood");
// Ground pickup: fill the bag, chop another tree, then walk onto the drops.
await p.evaluate(() => {
  const inv = window.__game.registry.get("state").inventory;
  while (inv.add("sap", 1));
  while (inv.add("wood", 1));
});
const c2 = await findTree([`${tr.x},${tr.y}`]);
const tr2 = c2 ? c2.tree : { x: -1, y: -1 };
if (c2) {
  await walkTo(c2.stand.x, c2.stand.y);
  await faceTo(c2.face);
}
if (c2 && (await treeHere(tr2.x, tr2.y))) {
  await holdUse(async () => (await treeHere(tr2.x, tr2.y)) === 0);
  const dropped = await p.evaluate(
    () => window.__game.registry.get("state").ground.each().length,
  );
  log(`full bag: ${dropped} pile(s) on the ground after the chop`);
  if (dropped === 0)
    log("no ground piles (the bag had room); the pickup check is skipped");
  else {
    await p.evaluate(() => {
      const st = window.__game.registry.get("state");
      st.inventory.remove("sap", st.inventory.count("sap"));
      st.inventory.remove("wood", st.inventory.count("wood"));
    });
    const away = (await bot.dbg()).tile;
    // Step away to a free tile: litter, stones and trees block (note 146 G20).
    await bot.refreshMap();
    const blocked = new Set(await p.evaluate(() => window.farmBlocked()));
    const spot = [
      [0, 2],
      [0, -2],
      [2, 0],
      [-2, 0],
      [0, 3],
      [3, 0],
      [-3, 0],
      [0, -3],
    ]
      .map(([dx, dy]) => ({ x: away.x + dx, y: away.y + dy }))
      .find((t) => !blocked.has(`${t.x},${t.y}`) && bot.bfs(away, t));
    log(
      `pickup walk from ${away.x},${away.y} by ${JSON.stringify(spot)}; two below is ${blocked.has(`${away.x},${away.y + 2}`) ? "blocked" : "free"}`,
    );
    if (!spot) throw new Error(`no free tile near ${away.x},${away.y}`);
    await walkTo(spot.x, spot.y);
    await sleepMs(1500);
    await walkTo(away.x, away.y);
    await sleepMs(1500);
    // Only the piles of this chop: the first chop's drops can lie off the farmer's path.
    const left = await p.evaluate(
      ([tx, ty]) =>
        window.__game.registry
          .get("state")
          .ground.each()
          .filter((q) => Math.abs(q.x - tx) <= 3 && Math.abs(q.y - ty) <= 3)
          .length,
      [tr2.x, tr2.y],
    );
    if (left > 0)
      finding(`walking by with the stick left ${left} pile(s) on the ground`);
    else log("ground pickup by walking with the stick: done");
  }
} else log(`no tree at ${tr2.x},${tr2.y}; the pickup check is skipped`);
await selectSlot(0);

// 3. Two fingers: keep the stick down and tap Use with the other.
await selectSlot(0);
await stickDown();
await stickPush("down");
const use = (await targets("farm")).find((t) => t.label === "Use");
const up = await toPage(use.cx, use.cy);
const m0 = (await bot.dbg()).pos.y;
await touch("touchStart", [
  point(0, stick.x, stick.y + 45),
  point(1, up.x, up.y),
]);
await sleepMs(60);
await touch("touchEnd", [point(0, stick.x, stick.y + 45)]);
await sleepMs(300);
const m1 = (await bot.dbg()).pos.y;
await stickUp();
if (m1 <= m0)
  finding("the stick stopped working while a second finger tapped Use");
else log("stick plus Use at once: the stick kept moving");

// 4. Shop by touch, in Hearthwell's general store (the farm has no counters).
// Interior sizes change: read the standing tiles at the door and below the counter from the map file.
function interior(id) {
  const url = new URL(`../../src/content/maps/${id}.json`, import.meta.url);
  const map = JSON.parse(readFileSync(url, "utf8"));
  const objs = map.layers.find((l) => l.name === "markers").objects;
  const at = (o) => [Math.floor(o.x / 16), Math.floor(o.y / 16)];
  const entry = objs.find((o) => o.name === "door" && o.class === "entry");
  const counter = objs.find(
    (o) => o.class === "service" || o.name.startsWith("counter"),
  );
  return { exit: at(entry), counter: [at(counter)[0], at(counter)[1] + 1] };
}

async function shopByTouch() {
  const store = interior("general-store");
  await walkTo(50, 60);
  await faceTo("up");
  await actTool();
  await sleepMs(900);
  if ((await bot.dbg()).map !== "general-store")
    finding("Action on the general store door did not enter the store");
  await walkTo(...store.counter);
  await faceTo("up");
  await actTool();
  await sleepMs(300);
  if (!(await sceneNow()).includes("shop"))
    finding("Action facing the store counter did not open the shop");
  else {
    await checkSizes("shop");
    const m = (await bot.snap()).money;
    // One shop screen (note 153): a tap on a row buys one, x5 five; a tapped slot shows its two sell buttons.
    const parsnips = async () => bot.countBase(await bot.snap(), "parsnip");
    await tapLabel("shop", "Parsnip seeds");
    const m2 = (await bot.snap()).money;
    if (m2 >= m) finding("tapping a row did not buy one");
    await tapLabel("shop", "x5");
    const m3 = (await bot.snap()).money;
    if (m3 >= m2) finding("tapping x5 did not spend money");
    const have = await parsnips();
    if (have > 0) {
      // The slots are the only square targets of 48 units, in the pack's own order.
      const at = await p.evaluate(() =>
        window.__game.registry
          .get("state")
          .inventory.save()
          .findIndex((x) => x && /^parsnip(@|$)/.test(x.id)),
      );
      const all = (await targets("shop")).filter(
        (t) => Math.abs(t.w - t.h) < 1 && t.w > 0,
      );
      const size = Math.max(...all.map((t) => t.w));
      const slot = all.filter((t) => Math.abs(t.w - size) < 1)[at];
      await tap(slot.cx, slot.cy, 200);
      await tapLabel("shop", "Sell 1");
      const m4 = (await bot.snap()).money;
      if (m4 <= m3) finding("tapping Sell 1 did not sell one");
      if ((await targets("shop")).some((t) => t.label === "Sell all"))
        await tapLabel("shop", "Sell all");
    }
    await tapLabel("shop", "Close");
    await sleepMs(300);
    const sc = await sceneNow();
    if (sc.includes("shop") || !sc.includes("farm"))
      finding("tapping Close did not return to the farm");
    else log("shop by touch: buy, sell, close done");
  }
  await walkTo(...store.exit);
  await faceTo("down");
  await actTool();
  await sleepMs(900);
  if ((await bot.dbg()).map !== "hearthwell")
    finding("Action on the store door did not return to Hearthwell");
}

// 5. Hall by touch: in by the door, to a scroll, and back out. The shop test
// above runs on the way, since the store is in Hearthwell too.
// Doors open on Action, not on a walk through.
await walkTo(78, 14);
await faceTo("right");
await actTool();
await sleepMs(900);
if ((await bot.dbg()).map !== "hearthwell")
  finding("Action on the farm's east exit did not reach Hearthwell");
await shopByTouch();
await walkTo(87, 16);
await faceTo("up");
await actTool();
await sleepMs(900);
const inHall = await bot.dbg();
if (inHall.map !== "hall")
  finding(`Action on the hall door did not enter the hall (map ${inHall.map})`);
await walkTo(14, 21);
await faceTo("up");
const bundle = await p.evaluate(() => {
  const st = window.__game.registry.get("state");
  // The scroll at 14,20 is the foragers' shelf: its first bundle is the one shown.
  const b = st.hall.bundlesIn("foragers-shelf")[0];
  window.farmGive(b.items[0].id, 1);
  return { id: b.id, item: b.items[0].id };
});
await actTool();
await sleepMs(300);
if (!(await sceneNow()).includes("hall"))
  finding("Action facing the hall door did not open the hall");
else {
  await checkSizes("hall");
  // A tap on a backpack slot hands the good in. The slot is found by its place on the page.
  const at = await p.evaluate((id) => {
    const sc = window.__game.scene.getScene("hall");
    const slot = sc.state.inventory.save().findIndex((x) => x?.id === id);
    const { x, y } = sc.pack.at(slot);
    const cam = sc.cameras.cameras[sc.cameras.cameras.length - 1];
    const css =
      document.querySelector("canvas").getBoundingClientRect().width /
      window.__game.scale.width;
    const page = (v, start, size, scroll) =>
      (start + size / 2 + (v + 24 - scroll - size / 2) * cam.zoom) * css;
    return {
      x: page(x, cam.x, cam.width, cam.scrollX),
      y: page(y, cam.y, cam.height, cam.scrollY),
    };
  }, bundle.item);
  await tap(at.x, at.y, 200);
  const done = await p.evaluate(
    ([b, i]) => window.__game.registry.get("state").hall.have(b, i) >= 1,
    [bundle.id, bundle.item],
  );
  if (!done) {
    const why = await p.evaluate(
      ([b, i]) => {
        const st = window.__game.registry.get("state");
        const sc = window.__game.scene.getScene("hall");
        return `${st.hall.problem(st.inventory, b, i)} | have ${st.inventory.count(i)} | room ${sc.room} `;
      },
      [bundle.id, bundle.item],
    );
    finding(`tapping the item did not hand it in (${why})`);
  } else log("hall by touch: hand-in done");
  await tapLabel("hall", "Close");
  await sleepMs(300);
}
await walkTo(...interior("hall").exit);
await faceTo("down");
await actTool();
await sleepMs(900);
if ((await bot.dbg()).map !== "hearthwell")
  finding("Action on the hall door did not return to Hearthwell");
await walkTo(1, 61);
await faceTo("left");
await actTool();
await sleepMs(900);
if ((await bot.dbg()).map !== "farm")
  finding("Action on the Hearthwell farm exit did not return to the farm");

// 5b. Shipping bin by touch: tap a row to ship the stack, the prompt for part.
await walkTo(66, 13);
await faceTo("up");
await p.evaluate(() => {
  window.farmGive("parsnip", 6);
  window.farmGive("sap", 4);
});
await actTool();
await sleepMs(300);
if (!(await sceneNow()).includes("bin"))
  finding("Action facing the bin did not open it");
else {
  await checkSizes("bin");
  const binCount = () =>
    p.evaluate(() =>
      window.__game.registry
        .get("state")
        .bin.each()
        .reduce((n, l) => n + l.count, 0),
    );
  // The cell of a kind of goods in the backpack grid, by the scene's own list.
  const packCells = () =>
    p.evaluate(() => {
      const sc = window.__game.scene.getScene("bin");
      const i = sc.entries[0].findIndex((e) => e.item === "sap");
      const parsnip = sc.entries[0].findIndex((e) => e.item === "parsnip");
      return { sap: i, parsnip, count: sc.entries[0][i]?.count };
    });
  // The first cells drawn are the backpack grid, on the left.
  const tapCell = async (index) => {
    const at = await p.evaluate((i) => {
      const sc = window.__game.scene.getScene("bin");
      const m = sc.drawn.filter((c) => c.hit)[i].hit.getCenter();
      const c = sc.cameras.main;
      const css =
        document.querySelector("canvas").getBoundingClientRect().width /
        window.__game.scale.width;
      return {
        x: (c.x + c.width / 2 + (m.x - c.scrollX - c.width / 2) * c.zoom) * css,
        y:
          (c.y + c.height / 2 + (m.y - c.scrollY - c.height / 2) * c.zoom) *
          css,
      };
    }, index);
    await tap(at.x, at.y, 250);
  };
  const { sap, count } = await packCells();
  await tapCell(sap);
  if ((await binCount()) !== count)
    finding(`tapping a stack shipped ${await binCount()}, wanted all ${count}`);
  await tapLabel("bin", "Move: all");
  await tapCell((await packCells()).parsnip);
  await tapLabel("bin", "+");
  await tapLabel("bin", "+");
  await tapLabel("bin", "Ship");
  await sleepMs(200);
  if ((await binCount()) !== count + 3)
    finding(`the prompt by touch left ${await binCount()} in the bin`);
  else log("shipping bin by touch: tap a stack, prompt for part: done");
  await tapLabel("bin", "Close");
  await sleepMs(300);
  if (!(await sceneNow()).includes("farm"))
    finding("tapping Close did not leave the bin");
}

// 6. Sleep by touch: walk into the house, use the bed, answer Yes.
await walkTo(62, 12);
await faceTo("up");
await actTool();
await sleepMs(900);
const atDoor = await bot.dbg();
if (atDoor.map !== "house")
  finding(
    `Action on the house door did not enter the house (map ${atDoor.map}, tile ${atDoor.tile.x},${atDoor.tile.y}, pos ${atDoor.pos.x.toFixed(1)},${atDoor.pos.y.toFixed(1)}, exit ${atDoor.exit})`,
  );
else {
  // The bed is a furniture piece (note 134): read its footprint, walk to the tile below its foot, then step on.
  const bedFoot = await p.evaluate(() => {
    const f = window.__game.registry.get("state").furniture;
    const piece = [...f.each("house")].find((x) => x.id.includes("bed"));
    return piece ? { x: piece.x, y: piece.y + 1 } : null;
  });
  if (!bedFoot) finding("no bed piece in the house furniture");
  await walkTo(bedFoot.x, bedFoot.y + 1);
  const day = (await bot.snap()).day;
  // The last step is a push of the stick: the bed asks as soon as it is touched, so no walk arrives.
  await stickDown();
  await stickPush("up", 45);
  for (let i = 0; i < 60 && !(await sceneNow()).includes("bed"); i++)
    await sleepMs(50);
  await stickUp();
  await sleepMs(400);
  if (!(await sceneNow()).includes("bed"))
    finding("Stepping onto the bed did not ask about sleeping");
  else {
    await checkSizes("bed");
    // No first: the day must go on, then ask again and say Yes.
    await tapLabel("bed", "No");
    await sleepMs(300);
    if ((await sceneNow()).includes("report") || (await bot.snap()).day !== day)
      finding("answering No to the bed ended the day");
    // Staying on the bed does not ask again; Action on it does.
    if ((await sceneNow()).includes("bed"))
      finding("the bed asked again while the player stayed on it");
    await actTool();
    // The screen can take a few frames to open in a slow headless browser.
    for (let i = 0; i < 40 && !(await sceneNow()).includes("bed"); i++)
      await sleepMs(100);
    await tapLabel("bed", "Yes");
    await sleepMs(400);
    // Goods in the bin show the shipping summary before the report.
    if ((await sceneNow()).includes("shipping")) {
      await checkSizes("shipping");
      await tapLabel("shipping", "Continue");
      await sleepMs(400);
    } else finding("sleeping with goods in the bin showed no summary");
    if (!(await sceneNow()).includes("report"))
      finding("answering Yes to the bed did not end the day");
    else {
      await checkSizes("report");
      await tapLabel("report", "Start the day");
      await sleepMs(300);
      const d2 = (await bot.snap()).day;
      if (d2 !== day + 1)
        finding(`sleeping moved the day from ${day} to ${d2}`);
      else log("sleep by touch: bed, Yes, report and next morning done");
    }
  }
}

// 7. Reload: the title screen's Continue by touch.
const saved = await bot.snap();
await p.goto(new URL(".", p.url()).href);
await p.waitForFunction(() => window.__game?.scene.isActive("title"), null, {
  timeout: 90000,
});
await sleepMs(500);
const titleScenes = await sceneNow();
if (!titleScenes.includes("title"))
  finding(`reload did not show the title screen: ${titleScenes}`);
else {
  await checkSizes("title");
  await tapLabel("title", "Continue");
  await waitHooks(p);
  const r = await bot.snap();
  if (
    !r.scenes.includes("farm") ||
    r.day !== saved.day ||
    r.money !== saved.money
  )
    finding("Continue by touch did not restore the saved game");
  else log("title Continue by touch: restored day", r.day);
}

log("errors", JSON.stringify(errs));
log("FINDINGS:\n" + (findings.length ? findings.join("\n") : "none"));
await b.close();
void isWalk;
