// Furniture FW1 look (note 130): placed pieces drawn from `art/placed/furniture-*` sheets.
//   python3 art-source/furniture/export.py   (or with FURNITURE_SRC=<test folder>)
//   BASE_URL=http://localhost:5173/ node scripts/playtest/furniture-fw1-look.mjs
// Places an oak chair at each turn (turn 3 mirrors turn 1), a round table, a rag rug with a chair on it,
// an oil lamp and a hearth screen both lit at 21:00, and the hanging planter, then holds an oak chair so its
// picture preview shows. Pieces without a picture draw their block. Writes art-source/build/review/fw1-wired.png.
import { launch, sleepMs } from "./lib.mjs";

const OUT = "art-source/build/review/fw1-wired.png";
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
  window.farmState({ map: "house", houseTier: 2, minutes: 1260 }),
);
await sleepMs(1500);
const r = await p.evaluate(() => {
  const f = window.__game.scene.getScene("farm");
  const m = f.map;
  const free = (x, y) =>
    x >= 0 &&
    y >= 0 &&
    x < m.width &&
    y < m.height &&
    !m.isBlocked(x, y) &&
    !m.exitAt(x, y) &&
    !m.serviceAt(x, y) &&
    !m.entries.some((e) => e.x === x && e.y === y) &&
    !f.state.furniture.recordAt("house", x, y);
  const px = Math.floor(f.pos.x / 16);
  const py = Math.floor(f.pos.y / 16);
  // A free strip of 12 by 3 tiles near the player, found by scanning.
  let at;
  for (let dy = -10; dy <= 10 && !at; dy++)
    for (let dx = -12; dx <= 12 && !at; dx++) {
      let ok = true;
      for (let j = 0; j < 3 && ok; j++)
        for (let i = 0; i < 12 && ok; i++) ok = free(px + dx + i, py + dy + j);
      if (ok) at = { x: px + dx, y: py + dy };
    }
  if (!at) return { err: "no space" };
  const add = (id, x, y, rot = 0) =>
    f.state.furniture.add("house", at.x + x, at.y + y, id, rot);
  for (const rot of [0, 1, 2, 3]) add("oak-chair", rot * 2, 0, rot);
  add("round-table", 9, 0);
  add("rag-rug", 0, 1);
  add("oak-chair", 1, 1, 0);
  add("oil-lamp", 4, 1);
  add("stone-hearth-screen", 6, 1);
  f.state.furniture.pieceAt("house", at.x + 6, at.y + 1).lit = true;
  f.state.inventory.add("oak-chair");
  f.pos.x = (at.x + 10.5) * 16;
  f.pos.y = (at.y + 3.2) * 16;
  f.facing = "up";
  for (let i = 0; i < 40; i++) {
    f.select(i);
    if (f.heldPiece?.()?.id === "oak-chair") break;
  }
  f.render();
  const cam = f.cameras.main;
  cam.stopFollow();
  cam.removeBounds();
  cam.setZoom(4);
  cam.centerOn((at.x + 6) * 16, (at.y + 1.5) * 16);
  const rect = document.querySelector("canvas").getBoundingClientRect();
  return { at, x: rect.left, y: rect.top, w: rect.width, h: rect.height };
});
await sleepMs(900);
if (r.err) console.log(r.err);
else
  await p.screenshot({
    path: OUT,
    clip: {
      x: r.x + r.w * 0.1,
      y: r.y + r.h * 0.2,
      width: r.w * 0.8,
      height: r.h * 0.6,
    },
  });
console.log(`furniture-fw1-look: ${JSON.stringify(r.at ?? r.err)} ${OUT}`);
await b.close();
