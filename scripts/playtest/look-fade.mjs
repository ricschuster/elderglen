// Look shots for note 119 step 10.1 (canopy fade): a new game on Spring 1 at 10:00 in a
// 1280 by 800 window at zoom 2, the player behind two overlapping grove trees and behind
// one tree on its own, each as built ("after") and with the old fade copied by a dev hook
// ("before": each faded tree at alpha 0.4 on its own, its foot shadow at full strength).
// Needs `npm run dev`. Output: playtest-out/shots/look-fade-*.png (full size; crop them).
//   node scripts/playtest/look-fade.mjs
import { launch, log, sleepMs, OUT } from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 } },
});
const farm = (fn, arg) =>
  p.evaluate(
    ([src, arg]) => {
      const g = window.__game;
      const f = g.scene.getScene("farm");
      return new Function("g", "f", "s", "arg", src)(
        g,
        f,
        g.registry.get("state"),
        arg,
      );
    },
    [`return (${fn.toString()})(g, f, s, arg)`, arg],
  );
for (let i = 0; i < 40; i++) {
  const ok = await p.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
  if (ok) break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await farm((g, f, s) => {
  s.day.clock.minutes = 600;
});
await farm((g, f) => {
  f.scene.restart({ map: "farm" });
});
await sleepMs(1500);
await sleepMs(500);
// Find feet spots: one covered by exactly two grove trees whose areas overlap most,
// one covered by a single tree with no other near. Same rule the game uses.
const spots = await farm((g, f) => {
  const list = [];
  for (const m of f.canopies.byTile.values())
    for (const c of m) if (!list.includes(c) && !c.alone) list.push(c);
  const HW = 5;
  const covers = (r, x, y) =>
    x + HW >= r.left && x - HW < r.right && y >= r.top && y < r.bottom;
  let two;
  let one;
  for (let y = 0; y < f.map.height * 16; y += 4)
    for (let x = 0; x < f.map.width * 16; x += 4) {
      const on = list.filter((c) => covers(c.rect, x, y));
      if (on.length === 2) {
        // Feet deep inside both areas, low in the canopy: the most margin to any side.
        const ov = Math.min(
          ...on.flatMap(({ rect: r }) => [
            x - r.left,
            r.right - x,
            (r.bottom - y) * 3,
            y - r.top,
          ]),
        );
        if (!two || ov > two.ov) two = { x, y, ov };
      }
      if (on.length === 1 && !one) {
        const r = on[0].rect;
        const near = list.some(
          (c) =>
            c !== on[0] &&
            c.rect.left < r.right + 24 &&
            c.rect.right > r.left - 24 &&
            c.rect.top < r.bottom + 24 &&
            c.rect.bottom > r.top - 24,
        );
        if (!near && Math.abs(x - (r.left + r.right) / 2) < 3 && y > r.top + 30)
          one = { x, y };
      }
    }
  return { two, one, trees: list.length };
});
log(
  `trees ${spots.trees}, two ${JSON.stringify(spots.two)}, one ${JSON.stringify(spots.one)}`,
);
const before = () =>
  farm((g, f) => {
    // The old fade: each tree on its own at 0.4, the shadow at full strength.
    const layer = f.fadeLayer;
    layer.rt?.setVisible(false);
    for (const c of layer.shown) {
      c.image.setAlpha(0.4);
      c.shadow?.setAlpha(1);
    }
  });
for (const [tag, at] of [
  ["two", spots.two],
  ["one", spots.one],
]) {
  if (!at) {
    log(`${tag}: no spot found`);
    continue;
  }
  await farm((g, f, s, a) => {
    f.pos.x = a.x;
    f.pos.y = a.y;
  }, at);
  await sleepMs(600);
  await p.screenshot({ path: `${OUT}/shots/look-fade-${tag}-after.png` });
  await before();
  await sleepMs(300);
  await p.screenshot({ path: `${OUT}/shots/look-fade-${tag}-before.png` });
  // Step out from behind, so the next spot starts from no fade.
  await farm((g, f) => {
    f.pos.y += 400;
  });
  await sleepMs(300);
  log(`${tag}: shots`);
}
if (errs.length) log(`console errors:\n  ${errs.join("\n  ")}`);
else log("console errors: 0");
await b.close();
