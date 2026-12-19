// The seven outlying building pictures in game (note 138 O6 P1): the player stands beside each
// door and a crop of the building is saved; the tower and the farmstead also get a walker
// behind them to read the picture's fade.
//   node scripts/playtest/outlying-ingame.mjs <out dir> [summer|winter|both]
// Writes <building>-<season>.png (and <building>-<season>-behind.png) and prints one JSON line
// per building: whether the picture is drawn, its key, and the alpha with a walker behind it.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const which = process.argv[3] ?? "both";
const seasons = which === "both" ? ["summer", "winter"] : [which];
// id: [map, entry, door tile x, door tile y, picture id, walker behind]
const BUILDINGS = {
  "fisher-hut": ["delta", "from_fisher", 44, 40, true, false],
  farmstead: ["forest", "from_farmstead", 90, 22, true, true],
  "beach-elf-house": ["delta", "from_elf", 80, 27, true, false],
  "forge-hut": ["mountain", "from_forge", 18, 46, true, false],
  "hermit-tower": ["forest", "from_hermit", 22, 92, true, true],
  "mine-mouth": ["mountain", "from_forge", 68, 10, true, false],
  "quarry-tent": ["quarry", "from_tent", 11, 9, true, false],
};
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

async function shot(name, img, margin) {
  const box = await p.evaluate(
    ({ img, margin }) => {
      const s = window.__game.scene.getScene("farm");
      const cam = s.cameras.main;
      cam.stopFollow();
      cam.centerOn(img.x, img.y - img.h / 2);
      return new Promise((res) =>
        setTimeout(() => {
          const rect = document.querySelector("canvas").getBoundingClientRect();
          const z = cam.zoom * (rect.width / cam.width);
          res({
            x: rect.left + (img.x - img.w / 2 - margin - cam.worldView.x) * z,
            y: rect.top + (img.y - img.h - margin - cam.worldView.y) * z,
            w: (img.w + margin * 2) * z,
            h: (img.h + margin * 2 + 16) * z,
          });
        }, 500),
      );
    },
    { img, margin },
  );
  const x = Math.max(0, box.x);
  const y = Math.max(0, box.y);
  await p.screenshot({
    path: `${out}/${name}.png`,
    clip: {
      x,
      y,
      width: Math.max(10, Math.min(box.w, 1600 - x)),
      height: Math.max(10, Math.min(box.h, 1000 - y)),
    },
  });
}

for (const season of seasons) {
  for (const [id, [map, entry, dx, dy, , behind]] of Object.entries(
    BUILDINGS,
  )) {
    await p.evaluate(
      ({ map, entry, season }) => {
        window.__game.registry.set("worldZoom", 70);
        window.farmState({ map, entry, minutes: 600, season });
      },
      { map, entry, season },
    );
    await sleepMs(4500);
    // Stand beside the door (two tiles to the right, one down), in the picture's frame.
    const info = await p.evaluate(
      ({ id, season, dx, dy }) => {
        const s = window.__game.scene.getScene("farm");
        const blocked = new Set(window.farmBlocked());
        let at = null;
        for (const [ox, oy] of [
          [2, 1],
          [-2, 1],
          [3, 1],
          [-3, 1],
          [0, 1],
        ])
          if (!blocked.has(`${dx + ox},${dy + oy}`)) {
            at = [dx + ox, dy + oy];
            break;
          }
        if (at) s.pos = { x: (at[0] + 0.5) * 16, y: (at[1] + 1) * 16 - 2 };
        const key = `${id}-${season}`;
        const img = s.children.list.find(
          (o) => o.type === "Image" && o.texture.key === key,
        );
        return {
          at,
          drawn: !!img,
          key,
          img: img
            ? { x: img.x, y: img.y, w: img.width, h: img.height, a: img.alpha }
            : null,
        };
      },
      { id, season, dx, dy },
    );
    await sleepMs(600);
    const line = { building: id, season, drawn: info.drawn, key: info.key };
    if (info.img) {
      await shot(`${id}-${season}`, info.img, 12);
      if (behind) {
        // A walker on the first free tile behind the picture, inside its box.
        const r = await p.evaluate(
          ({ key, img }) => {
            const s = window.__game.scene.getScene("farm");
            const blocked = new Set(window.farmBlocked());
            const left = img.x - img.w / 2;
            const top = img.y - img.h;
            const bottom = img.y - 4;
            let best = null;
            for (let ty = 0; ty < 130; ty++)
              for (let tx = 0; tx < 130; tx++) {
                const fx = (tx + 0.5) * 16;
                const fy = (ty + 1) * 16 - 2;
                if (blocked.has(`${tx},${ty}`)) continue;
                if (fx - 6 < left || fx + 6 > left + img.w) continue;
                if (fy < top || fy >= bottom) continue;
                const d = Math.abs(fx - img.x) + (bottom - fy) * 0.1;
                if (!best || d < best.d) best = { tx, ty, fx, fy, d };
              }
            if (!best) return { error: "no walkable tile behind" };
            s.pos = { x: best.fx, y: best.fy };
            return new Promise((res) =>
              setTimeout(() => {
                const pic = s.children.list.find(
                  (o) => o.type === "Image" && o.texture.key === key,
                );
                res({ tile: [best.tx, best.ty], alpha: pic?.alpha });
              }, 600),
            );
          },
          { key: info.key, img: info.img },
        );
        line.behind = r;
        if (!r.error) await shot(`${id}-${season}-behind`, info.img, 12);
      }
    }
    console.log(JSON.stringify(line));
  }
}
await b.close();
