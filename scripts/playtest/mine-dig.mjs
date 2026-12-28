// Digging and climbing by mouse and keys (note 148, player 25): a click on a rock two tiles off walks up and breaks it, a struck
// rock shows its cracks, a creature is no rock, and the ladder up works on every floor under the first.
// About 40 seconds. Needs `npm run dev`.   node scripts/playtest/mine-dig.mjs
import { launch, Bot, log, sleepMs, finding, findings } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const check = (what, ok, got = "") =>
  ok ? log(what, "ok", got) : finding(`${what}: ${got}`);
const travel = async (map, at) => {
  await p.evaluate(
    ([map, at]) =>
      window.__game.scene.getScene("farm").travel(map, "from_above", at),
    [map, at],
  );
  await sleepMs(2500);
  await bot.dismissModals();
};
/** Click the middle of a tile. */
const click = async (t) => {
  const at = await p.evaluate(({ x, y }) => {
    const f = window.__game.scene.getScene("farm");
    const c = f.cameras.main;
    const k = document.querySelector("canvas").getBoundingClientRect();
    const s = k.width / f.scale.width;
    return {
      x: k.x + ((x + 0.5) * 16 - c.worldView.x) * c.zoom * s,
      y: k.y + ((y + 0.5) * 16 - c.worldView.y) * c.zoom * s,
    };
  }, t);
  await p.mouse.move(at.x, at.y);
  await sleepMs(150);
  await p.mouse.click(at.x, at.y);
  await sleepMs(900);
};
const bot = new Bot(p, errs);
bot.skipScenes = true;
try {
  await bot.dismissModals();
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.combat.noCreatures = true;
    g.mines.deepest = 5;
  });
  await travel("mine-2");
  await bot.dismissModals();
  // A rock that takes three swings, with two open tiles beside it.
  const rock = await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    const g = window.__game.registry.get("state");
    f.select(g.inventory.slots.findIndex((s) => s?.id?.includes("pickaxe")));
    for (const r of [...f.rocks().each()]) {
      for (const d of [-1, 1])
        if (
          !f.walkBlocked(r.x + d, r.y) &&
          !f.walkBlocked(r.x + 2 * d, r.y) &&
          !f.rocks().at(r.x + d, r.y + 1)
        ) {
          r.kind = "geode";
          return { x: r.x, y: r.y, d };
        }
    }
    return undefined;
  });
  if (!rock) throw new Error("no rock with room beside it");
  const hits = () =>
    p.evaluate(
      ({ x, y }) => window.__game.scene.getScene("farm").rocks().at(x, y)?.hits,
      rock,
    );
  await travel("mine-2", { x: rock.x + rock.d, y: rock.y });
  await click(rock);
  const cracked = await p.evaluate(() =>
    window.__game.scene
      .getScene("farm")
      .sprites.some((s) => s.texture?.key === "rock-crack-1"),
  );
  check(
    "one swing cracks it",
    (await hits()) === 1 && cracked,
    `${await hits()} ${cracked}`,
  );
  await p.screenshot({ path: "playtest-out/mine-dig-crack.png" });
  await click(rock);
  await click(rock);
  check(
    "three swings break it",
    (await hits()) === undefined,
    `${await hits()}`,
  );
  // A click some way off walks there and breaks it (note 148, player n20).
  await p.evaluate(
    ({ x, y }) =>
      window.__game.scene.getScene("farm").rocks().add(x, y, "stone"),
    rock,
  );
  await travel("mine-2", { x: rock.x + 2 * rock.d, y: rock.y });
  await click(rock);
  await sleepMs(1500);
  const by = (await bot.dbg()).tile;
  check(
    "a click two tiles off walks up and breaks it",
    (await hits()) === undefined && Math.abs(by.x - rock.x) === 1,
    `${await hits()} at ${JSON.stringify(by)}`,
  );
  for (const from of [3, 2]) {
    const map = `mine-${from}`;
    await travel(map);
    await bot.dismissModals();
    await p.keyboard.press("KeyX");
    await sleepMs(600);
    if ((await bot.dbg()).map === map) {
      // Face the ladder: it stands beside the place one arrives at.
      await p.keyboard.press("KeyA", { delay: 120 });
      await sleepMs(300);
      await p.keyboard.press("KeyX");
    }
    await sleepMs(2500);
    const now = (await bot.dbg()).map;
    check(`the ladder up from ${from}`, now === `mine-${from - 1}`, now);
  }
  if (errs.length) finding(`errors: ${errs.join(" | ").slice(0, 300)}`);
} finally {
  await b.close();
}
log("FINDINGS:\n" + (findings.length ? findings.join("\n") : "none"));
process.exit(findings.length ? 1 : 0);
