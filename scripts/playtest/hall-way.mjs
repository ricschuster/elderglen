// What the eighteenth fresh player met (note 148): a dandelion in hand, the Water room in the way, and no word of which
// scroll takes it. The prompt names the room, the goal line names it inside the hall, and a trail leads there.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/hall-way.mjs
import { Bot, launch, finding, findings, log, sleepMs, OUT } from "./lib.mjs";
const { b, p, errs } = await launch({ fresh: true });
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.pet.arrived = true;
    g.goals.beginner = false;
    g.guide.visitMap?.("hall");
    g.inventory.add("dandelion");
    window.__game.scene
      .getScene("farm")
      .scene.restart({ map: "hall", entry: "door" });
  });
  await sleepMs(2500);
  await bot.dismissModals();
  await sleepMs(1500);
  const now = () =>
    p.evaluate(() => {
      const s = window.__game.scene.getScene("farm");
      return {
        map: s.mapId,
        goal: s.goalWords,
        offer: s.actionPrompt()?.words ?? "",
        room: window.__game.scene.isActive("hall"),
      };
    });
  await p.screenshot({ path: `${OUT}/shots/hall-way-in.png` });
  const inside = await now();
  check("in the hall", inside.map === "hall", inside.map);
  check(
    "the goal names the room",
    inside.goal.includes("Foragers' Shelf"),
    inside.goal,
  );
  await bot.refreshMap();
  await bot.walkTo(22, 22);
  await bot.face("left");
  await sleepMs(500);
  const water = (await now()).offer;
  check("the closed room says so", water.includes("not ready yet"), water);
  await p.screenshot({ path: `${OUT}/shots/hall-way-water.png` });
  await bot.walkTo(14, 21);
  await bot.face("up");
  await sleepMs(500);
  const shelf = (await now()).offer;
  check("the shelf asks for it", shelf.startsWith("Hand in at"), shelf);
  await p.screenshot({ path: `${OUT}/shots/hall-way-shelf.png` });
  await p.keyboard.press("KeyX");
  await sleepMs(800);
  check("it opens", (await now()).room);
  // From ten at night the box sends the farmer to bed until they are in it: at the house door it went back to the mines.
  await p.keyboard.press("Escape");
  await sleepMs(500);
  await bot.dismissModals();
  await p.evaluate(() => {
    window.__game.registry.get("state").day.clock.minutes = 21 * 60 + 50;
  });
  await sleepMs(600);
  check("not yet at ten to ten", !/late/.test((await now()).goal));
  // The clock comes to ten by itself.
  await p.waitForFunction(
    () => window.__game.registry.get("state").day.clock.minutes >= 22 * 60,
    null,
    { timeout: 20000 },
  );
  await sleepMs(400);
  for (const [map, x, y, want] of [
    ["", 0, 0, "It is late. Go home to bed"],
    ["hearthwell", 30, 58, "It is late. Go home to bed ("],
    ["farm", 62, 12, "It is late. Go in to bed"],
    ["house", 40, 37, "It is late. Time for bed"],
  ]) {
    if (map) {
      await p.evaluate(
        ([map, x, y]) =>
          window.__game.scene.getScene("farm").travel(map, "door", { x, y }),
        [map, x, y],
      );
      await sleepMs(2500);
    }
    const { goal } = await now();
    check(`late, ${map || "in the hall"}`, goal.startsWith(want), goal);
  }
} catch (e) {
  finding(`crashed: ${e.message}`);
} finally {
  await b.close();
}
if (errs.length) finding(`page errors: ${errs.join(" | ")}`);
log(findings.length ? `FINDINGS: ${findings.length}` : "FINDINGS: none");
process.exit(findings.length ? 1 : 0);
