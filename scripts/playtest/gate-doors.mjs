// The doors of the gated rooms (note 146 G6), every one of them shut and open, with the farmer beside it:
// bumped while shut, walked through once the hearts are there.
//   node scripts/playtest/gate-doors.mjs <out dir> [map,map] [shut|open|both]
// Writes <map>-<gate>-<shut|open>.png, 9 by 8 tiles at 3 screen px a game px, and one JSON line a picture.
import { readFileSync, readdirSync } from "node:fs";
import { launch, said, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "art-source/build/review/g6";
const only = process.argv[3]?.split(",").filter(Boolean) ?? [];
const which = process.argv[4] ?? "both";
const dir = "src/content/maps";
const gates = readdirSync(dir)
  .filter((f) => f.endsWith(".json"))
  .flatMap((f) => {
    const m = JSON.parse(readFileSync(`${dir}/${f}`, "utf8"));
    return (m.layers ?? [])
      .flatMap((l) => l.objects ?? [])
      .filter((o) => o.properties?.some((q) => q.name === "gate"))
      .map((o) => ({
        map: f.replace(".json", ""),
        name: o.name.replace("door-gated-", ""),
        x: o.x / 16,
        y: o.y / 16,
        w: o.width / 16,
        h: o.height / 16,
      }));
  })
  .filter((g) => !only.length || only.includes(g.map));
const owners = JSON.parse(readFileSync("src/content/gates.json", "utf8"));

const { b, p, errs } = await launch({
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

/** True when the room behind a side door lies east of it, so the farmer comes from the west. */
const freeWest = async (g) =>
  JSON.parse(readFileSync("src/content/gate-doors.json", "utf8"))[g.map][g.name]
    .swing === "east";

async function shot(path, [tx, ty, tw, th]) {
  const clip = await p.evaluate(
    async ([tx, ty, tw, th]) => {
      const g = window.__game;
      for (const s of g.scene.getScenes(true))
        if (s.scene.key !== "farm") s.scene.setVisible(false);
      const farm = g.scene.getScene("farm");
      const cam = farm.cameras.main;
      const rect = document.querySelector("canvas").getBoundingClientRect();
      const css = rect.width / cam.width;
      cam.stopFollow();
      cam.removeBounds();
      cam.setZoom(3 / css);
      cam.centerOn((tx + tw / 2) * 16, (ty + th / 2) * 16);
      await new Promise((r) => setTimeout(r, 500));
      return {
        x: rect.left + (tx * 16 - cam.worldView.x) * 3,
        y: rect.top + (ty * 16 - cam.worldView.y) * 3,
        width: tw * 48,
        height: th * 48,
      };
    },
    [tx, ty, tw, th],
  );
  await p.screenshot({ path, clip });
}

const farmAt = () =>
  p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    return { ...f.pos, frame: f.gateDoors?.doors.map((d) => d.frame) };
  });
const push = (key, on) => (on ? p.keyboard.down(key) : p.keyboard.up(key));

for (const look of which === "both" ? ["shut", "open"] : [which])
  for (const g of gates) {
    await p.waitForFunction(() => typeof window.farmState === "function");
    await p.evaluate(
      ([map, ids, on]) => {
        const f = window.__game.scene.getScene("farm").state.friendship;
        if (on) for (const id of ids) f.award(id, 600);
        window.farmState({ map });
      },
      [g.map, owners[g.map][g.name], look === "open"],
    );
    await sleepMs(1800);
    await p.waitForFunction(() => typeof window.farmDebug === "function");
    const side = g.h === 2;
    // beside a side door on its free side, in front of a front one
    const west = side && (await freeWest(g));
    const from = side
      ? [(g.x + (west ? -0.6 : 1.6)) * 16, (g.y + 1.6) * 16]
      : [(g.x + 1) * 16, (g.y + 1.9) * 16];
    await p.evaluate(([x, y]) => {
      window.__game.scene.getScene("farm").pos = { x, y };
    }, from);
    await sleepMs(300);
    const box = [g.x - 4, g.y - 4, 9, 8];
    const key = side ? (west ? "ArrowRight" : "ArrowLeft") : "ArrowUp";
    const res = { map: g.map, name: g.name, look };
    if (look === "shut") {
      await shot(`${out}/${g.map}-${g.name}-shut.png`, box);
      await push(key, true);
      await sleepMs(500);
      await push(key, false);
      const at = await farmAt();
      const inside = side
        ? at.x > g.x * 16 && at.x < (g.x + 1) * 16
        : at.y < (g.y + 1) * 16;
      res.blocked = !inside;
      res.said = await said(p);
    } else {
      await push(key, true);
      const mid = side ? (g.x + 0.5) * 16 : (g.y + 0.6) * 16;
      const axis = side ? "x" : "y";
      const sign = key === "ArrowRight" ? 1 : -1;
      await p
        .waitForFunction(
          ([mid, axis, sign]) => {
            const f = window.__game?.scene.getScene("farm");
            if (!f?.pos || (f.pos[axis] - mid) * sign < 0) return false;
            f.scene.pause();
            return true;
          },
          [mid, axis, sign],
          { timeout: 3000, polling: "raf" },
        )
        .then(
          async () => {
            res.mid = await farmAt();
            await shot(`${out}/${g.map}-${g.name}-open.png`, box);
            await p.evaluate(() => {
              window.__game.scene.getScene("farm").scene.resume();
            });
            // the pause lets go of the keys: press again and walk on in
            await push(key, false);
            await push(key, true);
            await sleepMs(500);
            res.after = await farmAt();
          },
          // the fisher's ladder is an exit, not a way through
          async () => {
            // it is climbed with Action, with the hatch drawn back
            await push(key, false);
            res.at = await farmAt();
            await shot(`${out}/${g.map}-${g.name}-open.png`, box);
            await p.keyboard.press("KeyX");
            await sleepMs(1500);
            res.now = await p.evaluate(() => window.farmDebug().map);
          },
        );
      await push(key, false);
    }
    console.log(JSON.stringify(res));
  }
if (errs.length) console.log(JSON.stringify({ errs: errs.slice(0, 5) }));
await b.close();
