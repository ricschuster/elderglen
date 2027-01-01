// The dresser in the farm house (note 169): a new game, the dresser opened by the action and by Use, a hat put
// away, worn from there, taken out, and the refusal to take up a full dresser. A picture of the screen goes to
// playtest-out/dresser-screen.png.
//   node scripts/playtest/dresser.mjs
// Exits 1 on a failed check or a page error.
import { mkdirSync } from "node:fs";
import { launch, Bot, OUT, sleepMs } from "./lib.mjs";

let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};
mkdirSync(OUT, { recursive: true });
const { b, p, errs } = await launch({ fresh: true });
try {
  const bot = new Bot(p, errs);
  await p.evaluate(() => window.farmState({ map: "house" }));
  await sleepMs(1500);
  await bot.refreshMap();
  const at = await p.evaluate(async () => {
    const { homeDresser } = await import("/src/core/dresser.ts");
    const g = window.__game.registry.get("state");
    g.inventory.add("hat:straw-boater");
    g.inventory.add("shirt:field-smock");
    g.inventory.add("defense-ring");
    const d = homeDresser(g, g.players.localId);
    return { x: d.x, y: d.y };
  });
  await bot.walkTo(at.x, at.y + 1);
  await bot.key("w", 300);

  const open = () => p.evaluate(() => window.__game.scene.isActive("dresser"));
  const read = () =>
    p.evaluate(async () => {
      const { homeDresser } = await import("/src/core/dresser.ts");
      const g = window.__game.registry.get("state");
      const s = window.__game.scene.getScene("dresser");
      return {
        held: homeDresser(g, g.players.localId)?.holds ?? [],
        worn: g.wardrobe.worn ?? "",
        cells: s.entries?.map((e) => e.item) ?? [],
        said: s.message?.text ?? "",
        farmSaid: window.__game.scene.getScene("farm").message,
      };
    });
  const press = (k) => bot.key(k, 400);

  await press("KeyX");
  check(await open(), "the action on the dresser opens its screen");
  check((await read()).cells.length === 0, "it starts empty");
  await press("Tab");
  check((await read()).cells.length >= 3, "the other tab lists the pack");
  const has = async (item) => {
    const i = (await read()).cells.indexOf(item);
    await p.evaluate((i) => {
      const grid = window.__game.scene.getScene("dresser").grid;
      grid.cursor = i;
      grid.hover = undefined;
      grid.draw();
    }, i);
  };
  for (const item of [
    "defense-ring",
    "shirt:field-smock",
    "hat:straw-boater",
  ]) {
    await has(item);
    await press("Enter");
  }
  check((await read()).held.length === 3, "Put away stores the three pieces");
  await press("Tab");
  await has("hat:straw-boater");
  await p.screenshot({ path: `${OUT}/dresser-screen.png` });
  await press("Enter");
  check((await read()).worn === "straw-boater", "Wear puts the hat on");
  await press("Tab");
  await has("hat:straw-boater");
  await press("Enter");
  check((await read()).worn === "", "the worn hat can be put away");
  await press("Tab");
  await has("hat:straw-boater");
  await press("KeyT");
  const out = await read();
  check(
    !out.held.includes("hat:straw-boater"),
    "Take out moves it to the pack",
  );
  await press("Escape");
  check(!(await open()), "Esc closes");

  const hold = (tool) =>
    p.evaluate(async (tool) => {
      const { heldAt } = await import("/src/core/toolbar.ts");
      const g = window.__game.registry.get("state");
      for (let i = 0; i < g.inventory.size; i++)
        if (heldAt(g, i).tool === tool)
          window.__game.scene.getScene("farm").select(i);
    }, tool);
  await hold("hoe");
  await press("KeyC");
  check(await open(), "Use with the hoe opens it too");
  await press("Escape");
  await hold("axe");
  await press("KeyC");
  const refused = await read();
  check(
    !(await open()) && /empty the dresser/i.test(refused.farmSaid),
    `the axe refuses a full dresser ("${refused.farmSaid}")`,
  );
  await p.screenshot({ path: `${OUT}/dresser-refused.png` });
  await press("KeyH");
  check(
    await p.evaluate(() => window.__game.scene.isActive("pack")),
    "the H key opens the Pack",
  );
  check(errs.length === 0, `no page errors ${errs.join(" | ")}`);
} finally {
  await b.close();
}
process.exit(bad ? 1 : 0);
