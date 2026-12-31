// Look shots and checks for the fruit tree fade: a new game on Spring 1 at 10:00, a grown
// cherry with fruit and a stage 3 one on the farm and in the greenhouse. The farmer stands
// in front, beside, behind and away; each state is checked as text. Needs `npm run dev`.
// Output: playtest-out/shots/fruit-fade-*.png (world pixels at 3x).
//   node scripts/playtest/fruit-fade-look.mjs
import { launch, log, sleepMs, OUT } from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1.5 },
});
let failed = 0;
const check = (name, ok, got) => {
  if (!ok) failed++;
  log(`${ok ? "ok  " : "FAIL"} ${name}${ok ? "" : ` ${JSON.stringify(got)}`}`);
};
try {
  const farm = (fn, arg) =>
    p.evaluate(
      ([src, arg]) => {
        const f = window.__game.scene.getScene("farm");
        const s = window.__game.registry.get("state");
        return new Function("f", "s", "arg", src)(f, s, arg);
      },
      [`return (${fn.toString()})(f, s, arg)`, arg],
    );
  for (let i = 0; i < 40; i++) {
    const ok = await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    );
    if (ok) break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  const enter = async (map) => {
    await farm((f, s, map) => {
      s.day.clock.minutes = 600;
      f.scene.restart({ map });
    }, map);
    await sleepMs(2000);
  };
  // The tree's picture, its fruit and its ground shadow, and whether the fade has them.
  const read = (at) =>
    farm((f, s, { x, y }) => {
      const cx = (x + 0.5) * 16;
      const by = (y + 1) * 16;
      const tree = f.sprites.find(
        (i) => i.x === cx && i.y === by && i.originY === 1 && i.height > 16,
      );
      const fruit = f.sprites.filter(
        (i) =>
          i.originX === 0 &&
          i.originY === 0 &&
          i.depth === tree.depth &&
          Math.abs(i.x + i.width / 2 - cx) <= tree.width / 2,
      );
      const shadow = f.sprites.find(
        (i) =>
          Math.abs(i.x - cx) <= 4 &&
          Math.abs(i.y - by) <= 8 &&
          i.texture.key.includes("shadow"),
      );
      return {
        key: tree.texture.key,
        height: tree.height,
        faded: f.fadeLayer.covering().includes(tree),
        tree: tree.alpha,
        fruit: fruit.map((i) => i.alpha),
        shadow: shadow ? Math.round(shadow.alpha * 100) / 100 : null,
      };
    }, at);
  const stand = async (x, y) => {
    await farm(
      (f, s, a) => {
        f.pos.x = a.x;
        f.pos.y = a.y;
      },
      { x, y },
    );
    await sleepMs(900);
  };
  const opaque = (r) =>
    !r.faded &&
    r.tree === 1 &&
    r.fruit.every((a) => a === 1) &&
    (r.shadow === null || r.shadow === 1);
  const faded = (r) =>
    r.faded &&
    r.tree === 0 &&
    r.fruit.every((a) => a === 0) &&
    r.shadow === 0.55;
  const shot = async (name, at) => {
    const clip = await farm((f, s, { x, y }) => {
      const c = f.cameras.main;
      const sx = (wx) =>
        c.x + c.width / 2 + (wx - c.worldView.centerX) * c.zoom;
      const sy = (wy) =>
        c.y + c.height / 2 + (wy - c.worldView.centerY) * c.zoom;
      const cx = (x + 0.5) * 16;
      const by = (y + 1) * 16;
      return {
        x: sx(cx - 40),
        y: sy(by - 64),
        width: 80 * c.zoom,
        height: 80 * c.zoom,
      };
    }, at);
    await p.screenshot({ path: `${OUT}/shots/fruit-fade-${name}.png`, clip });
  };

  for (const map of ["farm", "greenhouse"]) {
    await enter(map);
    // Two trees with room round them: on the farm, no other fading picture near.
    const trees = await farm((f, s, map) => {
      let spots;
      if (map === "greenhouse")
        spots = [
          { x: 5, y: 10 },
          { x: 11, y: 10 },
        ];
      else {
        const list = [...f.canopies.byTile.values()].flat();
        const free = (x, y) => {
          for (let dy = -4; dy <= 2; dy++)
            for (let dx = -3; dx <= 3; dx++) {
              const tx = x + dx;
              const ty = y + dy;
              if (f.map.isBlocked?.(tx, ty)) return false;
              if (s.trees?.get?.(tx, ty)) return false;
            }
          return !list.some(
            ({ rect: r }) =>
              r.left < (x + 4) * 16 &&
              r.right > (x - 3) * 16 &&
              r.top < (y + 3) * 16 &&
              r.bottom > (y - 4) * 16,
          );
        };
        spots = [];
        for (let y = 8; y < f.map.height - 4 && spots.length < 2; y++)
          for (let x = 8; x < f.map.width - 8 && spots.length < 2; x++)
            if (
              free(x, y) &&
              (!spots.length || x - spots[0].x >= 7 || y > spots[0].y + 6)
            )
              spots.push({ x, y });
      }
      f.store.fruitTrees.add(spots[0].x, spots[0].y, "cherry", 60);
      f.store.fruitTrees.add(spots[1].x, spots[1].y, "cherry", 22);
      for (const t of f.store.fruitTrees.each())
        if (t.x === spots[0].x && t.y === spots[0].y) t.fruit = 3;
      return spots;
    }, map);
    await enter(map);
    for (const [tag, at] of [
      ["grown", trees[0]],
      ["young", trees[1]],
    ]) {
      const name = `${map}-${tag}`;
      const cx = (at.x + 0.5) * 16;
      const by = (at.y + 1) * 16;
      await stand(cx, by + 12);
      let r = await read(at);
      log(
        `${name} at ${at.x},${at.y}: ${r.key} height ${r.height}, fruit ${r.fruit.length}`,
      );
      if (tag === "grown") check(`${name}: fruit hangs`, r.fruit.length > 0, r);
      check(`${name}: opaque in front`, opaque(r), r);
      await shot(`${name}-front`, at);
      await stand(cx + 36, by - 8);
      r = await read(at);
      check(`${name}: opaque beside`, opaque(r), r);
      await stand(cx, by - 14);
      r = await read(at);
      check(`${name}: faded behind, fruit and shadow with it`, faded(r), r);
      await shot(`${name}-behind`, at);
      // A redraw while behind: read in the same tick, so no frame has run in between.
      await farm((f) => f.render());
      r = await read(at);
      check(`${name}: still faded after a redraw`, faded(r), r);
      await stand(cx, by + 40);
      r = await read(at);
      check(`${name}: opaque after leaving`, opaque(r), r);
    }
  }
  // How high above its foot each stage and placeholder is painted, for the record.
  log(
    JSON.stringify(
      await farm((f) =>
        f.textures
          .getTextureKeys()
          .filter((k) =>
            /^(fruit-tree-\d|tree-fruit-cherry-.*-spring)$/.test(k),
          )
          .map((k) => {
            const h = f.textures.get(k).get().height;
            for (let y = 0; y < h; y++)
              for (let x = 0; x < f.textures.get(k).get().width; x++)
                if (f.textures.getPixelAlpha(x, y, k) > 127)
                  return `${k}:${h - y}`;
            return `${k}:0`;
          }),
      ),
    ),
  );
} finally {
  log(
    errs.length
      ? `console errors:\n  ${errs.join("\n  ")}`
      : "console errors: 0",
  );
  log(`failed checks: ${failed}`);
  await b.close();
}
