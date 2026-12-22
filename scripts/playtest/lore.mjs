// Found library pages and carved inscriptions (note 144): dig a spot, read the
// page that turns up, read it again at the library's shelf, then read carved
// stones on several maps. Places and time are set by state, not walked.
// Run with `npm run dev` going: node scripts/playtest/lore.mjs
// (BASE_URL=http://localhost:5174/ if the dev server picked another port.)
import fs from "node:fs";
import { launch, Bot, log, sleepMs, finding, findings } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);
const stones = JSON.parse(
  fs.readFileSync(
    new URL("../../src/content/inscriptions.json", import.meta.url),
    "utf8",
  ),
).inscriptions;

const patch = async (patchIn) => {
  const r = await p.evaluate((x) => window.farmState(x), patchIn);
  if (r.problems.length) finding(`patch: ${r.problems.join(", ")}`);
  await sleepMs(1500);
};
/** Stand on a tile facing a way. */
const stand = (x, y, facing) =>
  p.evaluate(
    ([tx, ty, f]) => {
      const farm = window.__game.scene.getScene("farm");
      farm.pos = { x: (tx + 0.5) * 16, y: (ty + 1) * 16 - 2 };
      farm.facing = f;
    },
    [x, y, facing],
  );
const press = async (key) => {
  await p.keyboard.press(key);
  await sleepMs(500);
};
const active = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
const texts = () =>
  p.evaluate(() =>
    window.__game.scene
      .getScene("lore")
      .children.list.map((o) => o.text ?? "")
      .join(" "),
  );
/** The words in the talk box, if it is up. */
const boxText = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("dialogue");
    return s.scene.isActive() ? (s.scene.settings.data.text ?? "") : "";
  });

// ---- dig: on day 8 with no page yet, the spot is certain to hold one.
await patch({ day: 8, map: "forest", entry: "from_farm" });
await stand(72, 49, "up");
await p.evaluate(() => window.__game.registry.get("state").spots.add(72, 48));
for (let slot = 1; slot <= 9; slot++) {
  await press(`Digit${slot}`);
  const held = await p.evaluate(() => {
    const farm = window.__game.scene.getScene("farm");
    return farm.state.inventory.slot?.(farm.selected)?.id ?? "";
  });
  if (/hoe/.test(held) || slot === 1) break;
}
await press("KeyC");
await sleepMs(800);
if (!(await active()).includes("lore")) finding("digging opened no page");
else {
  const t = await texts();
  if (!t.includes("A True and Complete History")) finding(`wrong page: ${t}`);
  await bot.shot("lore-found-page");
  await press("Escape");
}
if ((await active()).includes("lore")) finding("Esc did not close the page");

// ---- the shelf in the library's reading nook.
await patch({ map: "library", entry: "door" });
await stand(2, 22, "left");
await press("KeyX");
if (!(await active()).includes("lore")) finding("the shelf did not open");
else {
  await bot.shot("lore-shelf");
  await press("Enter");
  const t = await texts();
  if (!t.includes("hat-maker")) finding("the page did not open again");
  await press("Escape");
}

// ---- carved stones, standing beside each.
const beside = {
  "carve-well": [67, 69, "up"],
  "carve-plaque": [24, 3, "up"],
  "carve-milestone": [72, 46, "up"],
  "carve-deep": [3, 1, "up"],
};
for (const [id, [x, y, facing]] of Object.entries(beside)) {
  const c = stones.find((s) => s.id === id);
  await patch({
    map: c.map,
    entry: c.map === "mine-120" ? "from_above" : "door",
  });
  await stand(x, y, facing);
  await press("KeyX");
  await sleepMs(1500);
  const line = await boxText();
  log(`${id}: ${line}`);
  if (!line.startsWith(c.words)) finding(`${id} said: ${line}`);
  await bot.shot(`lore-${id}`);
  await press("Escape");
}

if (errs.length) finding(`console: ${errs.join(" | ")}`);
log(findings.length ? `${findings.length} findings` : "no findings");
await b.close();
process.exit(findings.length ? 1 : 0);
