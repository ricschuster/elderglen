// Furniture F2 look (note 130): the placeholder blocks in the house, with turns and a held piece's preview.
//   node scripts/playtest/furniture-look.mjs
// Places through the game state: a round table, a writing desk at turn 1, an oak chair at each of the four
// turns, a rag rug with a chair on it, and holds a window bench with its footprint preview showing.
// Writes art-source/build/review/furniture-f2.png and prints one summary line.
import { launch, sleepMs } from "./lib.mjs";

const OUT = "art-source/build/review/furniture-f2.png";
const { b, p } = await launch({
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
await p.evaluate(() =>
  window.farmState({ map: "house", houseTier: 2, minutes: 600 }),
);
await sleepMs(1500);
const r = await p.evaluate(() => {
  const f = window.__game.scene.getScene("farm");
  const m = f.map;
  const used = new Set();
  const free = (x, y) =>
    x >= 0 &&
    y >= 0 &&
    x < m.width &&
    y < m.height &&
    !m.isBlocked(x, y) &&
    !m.exitAt(x, y) &&
    !m.serviceAt(x, y) &&
    !m.entries.some((e) => e.x === x && e.y === y) &&
    !used.has(`${x},${y}`) &&
    !f.state.furniture.recordAt("house", x, y);
  const fitsAt = (x, y, w, d) => {
    for (let j = -1; j <= d; j++)
      for (let i = -1; i <= w; i++) {
        const inside = i >= 0 && i < w && j >= 0 && j < d;
        if (inside ? !free(x + i, y + j) : false) return false;
      }
    return true;
  };
  const claim = (x, y, w, d) => {
    for (let j = -1; j <= d; j++)
      for (let i = -1; i <= w; i++) used.add(`${x + i},${y + j}`);
  };
  const base = (() => {
    for (let y = 0; y < m.height; y++)
      for (let x = 34; x < 48; x++) if (m.isBackWall(x, y)) return { x, y };
    return { x: 34, y: 24 };
  })();
  const spot = (w, d) => {
    for (let y = base.y + 2; y < base.y + 16; y++)
      for (let x = base.x - 1; x < base.x + 12; x++)
        if (fitsAt(x, y, w, d) && free(x, y + d)) {
          claim(x, y, w, d);
          return { x, y };
        }
    return undefined;
  };
  const put = (id, rot, w, d) => {
    const a = spot(w, d);
    if (!a) return undefined;
    f.state.furniture.add("house", a.x, a.y, id, rot);
    return a;
  };
  const got = {};
  // F3: hang the planter on a back wall tile; the table below stands on the first free spot under it.
  got.table = put("round-table", 0, 2, 2);
  if (got.table) {
    for (let y = got.table.y; y >= 0; y--)
      if (m.isBackWall(got.table.x, y)) {
        f.state.furniture.add("house", got.table.x, y, "hanging-planter", 0);
        got.planter = { x: got.table.x, y };
        break;
      }
  }
  got.desk = put("writing-desk", 1, 1, 2);
  for (const rot of [0, 1, 2, 3])
    got[`chair${rot}`] = put("oak-chair", rot, 1, 1);
  const rug = spot(3, 2);
  if (rug) {
    f.state.furniture.add("house", rug.x, rug.y, "rag-rug", 0);
    f.state.furniture.add("house", rug.x + 1, rug.y, "oak-chair", 2);
    got.rug = rug;
  }
  // The player stands before a free 2 by 1 spot, facing it, holding the window bench.
  const bench = spot(2, 1);
  f.state.inventory.add("window-bench");
  if (bench) {
    f.pos.x = (bench.x + 0.5) * 16;
    f.pos.y = bench.y * 16 - 2;
    f.facing = "down";
  }
  for (let i = 0; i < 40; i++) {
    f.select(i);
    if (f.heldPiece?.()?.id === "window-bench") break;
  }
  got.bench = bench;
  got.held = f.heldPiece?.()?.id;
  got.map = f.mapId;
  got.size = `${m.width}x${m.height}`;
  f.scene.settings.data = {};
  return got;
});
// Redraw the placed pieces (the scene reads them on a restart), then hold the bench again.
await p.evaluate(() => {
  const f = window.__game.scene.getScene("farm");
  f.render();
});
await sleepMs(800);
const shot = await p.evaluate(() => {
  const f = window.__game.scene.getScene("farm");
  const cam = f.cameras.main;
  cam.stopFollow();
  cam.removeBounds();
  cam.setZoom(3);
  cam.centerOn(f.pos.x, f.pos.y - 30);
  const rect = document.querySelector("canvas").getBoundingClientRect();
  return { x: rect.left, y: rect.top, w: rect.width, h: rect.height };
});
await sleepMs(600);
await p.screenshot({
  path: OUT,
  clip: {
    x: shot.x + shot.w * 0.2,
    y: shot.y + shot.h * 0.15,
    width: shot.w * 0.6,
    height: shot.h * 0.7,
  },
});
const wallShot = await p.evaluate((pl) => {
  const f = window.__game.scene.getScene("farm");
  const cam = f.cameras.main;
  const ts = f.map.tileSize;
  const t = pl ?? { x: f.pos.x / ts, y: f.pos.y / ts };
  cam.setZoom(2);
  cam.centerOn((t.x + 1) * ts, (t.y + 5) * ts);
  const rect = document.querySelector("canvas").getBoundingClientRect();
  return { x: rect.left, y: rect.top, w: rect.width, h: rect.height };
}, r.planter);
await sleepMs(600);
await p.screenshot({
  path: "art-source/build/review/furniture-f3.png",
  clip: {
    x: wallShot.x + wallShot.w * 0.25,
    y: wallShot.y + wallShot.h * 0.2,
    width: wallShot.w * 0.5,
    height: wallShot.h * 0.6,
  },
});
// F4: a parsnip on the round table, the player sat on the oak chair turned up.
const sit = await p.evaluate((pl) => {
  const f = window.__game.scene.getScene("farm");
  const t = f.state.furniture.pieceAt("house", pl.table.x, pl.table.y);
  if (t) t.item = "parsnip";
  const c = pl.chair2;
  if (c) f.sitDown({ x: c.x, y: c.y, facing: "up" });
  f.render();
  const cam = f.cameras.main;
  const ts = f.map.tileSize;
  cam.setZoom(2.5);
  cam.centerOn(
    (((t?.x ?? 0) + (c?.x ?? 0)) / 2 + 1) * ts,
    (((t?.y ?? 0) + (c?.y ?? 0)) / 2 + 1) * ts,
  );
  const rect = document.querySelector("canvas").getBoundingClientRect();
  return { x: rect.left, y: rect.top, w: rect.width, h: rect.height };
}, r);
await sleepMs(600);
await p.screenshot({
  path: "art-source/build/review/furniture-f4.png",
  clip: {
    x: sit.x + sit.w * 0.25,
    y: sit.y + sit.h * 0.2,
    width: sit.w * 0.5,
    height: sit.h * 0.6,
  },
});
// F5: an oil lamp and a lit hearth screen at 21:00 (minutes in tens).
const lit = await p.evaluate(() => {
  const f = window.__game.scene.getScene("farm");
  f.state.day.clock.minutes = 1260;
  f.stand?.();
  const m = f.map;
  const ok = (x, y) =>
    !m.isBlocked(x, y) &&
    !m.exitAt(x, y) &&
    !m.serviceAt(x, y) &&
    !m.entries.some((e) => e.x === x && e.y === y) &&
    !f.state.furniture.recordAt("house", x, y);
  const px = Math.floor(f.pos.x / 16);
  const py = Math.floor(f.pos.y / 16);
  let found;
  for (let dy = -12; dy <= 12 && !found; dy++)
    for (let dx = -12; dx <= 12 && !found; dx++) {
      const x = px + dx,
        y = py + dy;
      if (
        [0, 1, 2, 3].every((i) => ok(x + i, y)) &&
        ok(x + 3, y + 1) &&
        ok(x + 1, y + 1)
      )
        found = { x, y };
    }
  if (!found) return undefined;
  f.state.furniture.add("house", found.x, found.y, "stone-hearth-screen", 0);
  f.state.furniture.add("house", found.x + 3, found.y, "oil-lamp", 0);
  f.state.furniture.pieceAt("house", found.x, found.y).lit = true;
  f.render();
  const cam = f.cameras.main;
  cam.setZoom(4);
  cam.centerOn((found.x + 2) * 16, (found.y + 1) * 16);
  const rect = document.querySelector("canvas").getBoundingClientRect();
  return {
    x: rect.left,
    y: rect.top,
    w: rect.width,
    h: rect.height,
    at: found,
  };
});
await sleepMs(600);
if (lit)
  await p.screenshot({
    path: "art-source/build/review/furniture-f5.png",
    clip: {
      x: lit.x + lit.w * 0.25,
      y: lit.y + lit.h * 0.25,
      width: lit.w * 0.5,
      height: lit.h * 0.5,
    },
  });
console.log(`furniture-look F5: ${JSON.stringify(lit?.at)}`);
console.log(
  `furniture-look: placed ${Object.keys(r)
    .filter((k) => r[k] && k !== "held" && k !== "map" && k !== "size")
    .join(
      ",",
    )}; held ${r.held}; planter ${JSON.stringify(r.planter)} table ${JSON.stringify(r.table)}; map ${r.map} ${r.size}; ${OUT}`,
);
await b.close();
