// The four outlying shops by state (note 138 O6 P2, note 139): each shop is shot closed, door
// open and open, summer and winter, with the door overlay and the put-out props. The clock is set
// to a time in each state (minutes in tens), the place labels are hidden for the crop, and one
// live check moves the clock in the scene without a restart.
//   node scripts/playtest/shop-doors-ingame.mjs <out dir> [summer|winter|both]
// Writes <shop>-<state>-<season>.png and prints one JSON line per shot: the overlay and prop
// pictures found in the scene.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const which = process.argv[3] ?? "both";
const seasons = which === "both" ? ["summer", "winter"] : [which];
// id: [map, entry, door tile x, door tile y, minutes of closed, door only (null: none), open]
// Fisher: doorClose equals close, so it has no door-only window.
const SHOPS = {
  "fisher-hut": ["delta", "from_fisher", 44, 40, 420, null, 720],
  farmstead: ["forest", "from_farmstead", 90, 22, 420, 1000, 720],
  "beach-elf-house": ["delta", "from_elf", 80, 27, 420, 1090, 720],
  "forge-hut": ["mountain", "from_forge", 18, 46, 420, 1150, 720],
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
      for (const o of s.children.list)
        if (o.type === "Text") o.setVisible(false).setAlpha(0);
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

const count = (id, season) =>
  p.evaluate(
    ({ id, season }) => {
      const s = window.__game.scene.getScene("farm");
      const n = (k) =>
        s.children.list.filter(
          (o) => o.type === "Image" && o.texture.key === k && o.visible,
        ).length;
      return {
        shut: n(`${id}-door-shut-${season}`),
        open: n(`${id}-door-open-${season}`),
        props: [0, 1, 2, 3].reduce(
          (a, i) => a + n(`${id}-prop-${i}-${season}`),
          0,
        ),
      };
    },
    { id, season },
  );

for (const season of seasons) {
  for (const [id, [map, entry, dx, dy, closed, door, open]] of Object.entries(
    SHOPS,
  )) {
    const states = [
      ["closed", closed],
      ["door", door],
      ["open", open],
    ];
    for (const [state, minutes] of states) {
      if (minutes === null) {
        console.log(
          JSON.stringify({
            shop: id,
            state,
            season,
            skipped: "no door-only window",
          }),
        );
        continue;
      }
      await p.evaluate(
        ({ map, entry, season, minutes }) => {
          window.__game.registry.set("worldZoom", 70);
          window.farmState({ map, entry, minutes, season, dayOfSeason: 3 });
        },
        { map, entry, season, minutes },
      );
      await sleepMs(4500);
      const info = await p.evaluate(
        ({ id, season, dx, dy }) => {
          const s = window.__game.scene.getScene("farm");
          const blocked = new Set(window.farmBlocked());
          for (const [ox, oy] of [
            [4, 2],
            [-4, 2],
            [3, 2],
            [-3, 2],
            [0, 2],
          ])
            if (!blocked.has(`${dx + ox},${dy + oy}`)) {
              s.pos = { x: (dx + ox + 0.5) * 16, y: (dy + oy + 1) * 16 - 2 };
              break;
            }
          const img = s.children.list.find(
            (o) => o.type === "Image" && o.texture.key === `${id}-${season}`,
          );
          return img
            ? { x: img.x, y: img.y, w: img.width, h: img.height }
            : null;
        },
        { id, season, dx, dy },
      );
      await sleepMs(600);
      const line = {
        shop: id,
        state,
        season,
        drawn: !!info,
        ...(await count(id, season)),
      };
      if (info) await shot(`${id}-${state}-${season}`, info, 28);
      console.log(JSON.stringify(line));
    }
  }
}

// Live change: the forge opens at 9:00 with the scene running (no restart).
await p.evaluate(() => {
  window.__game.registry.set("worldZoom", 70);
  window.farmState({
    map: "mountain",
    entry: "from_forge",
    minutes: 530,
    season: "summer",
    dayOfSeason: 3,
  });
});
await sleepMs(4500);
const before = await count("forge-hut", "summer");
await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  s.state.day.clock.minutes = 540;
});
await sleepMs(1500);
const after = await count("forge-hut", "summer");
console.log(
  JSON.stringify({ live: "forge 8:50 to 9:00 (open)", before, after }),
);
await b.close();
