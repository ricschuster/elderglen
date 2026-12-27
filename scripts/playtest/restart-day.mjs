// Restart this day puts the player beside the bed they slept in (note 128 comments 1 and 2).
// Needs `npm run dev`. About 30 seconds.
import {
  launch,
  Bot,
  log,
  sleepMs,
  finding,
  findings,
  waitHooks,
  clickText,
} from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);

// Sleep in the farmhouse bed (a furniture piece, note 134: walk onto its foot tile from below), close the report.
await p.evaluate(() => {
  window.__game.scene
    .getScene("farm")
    .scene.restart({ map: "house", entry: "door" });
});
await sleepMs(2000);
const foot = await p.evaluate(() => {
  const f = window.__game.registry.get("state").furniture;
  const piece = [...f.each("house")].find((x) => x.id.includes("bed"));
  return piece ? { x: piece.x, y: piece.y + 1 } : null;
});
if (!foot) finding("no bed piece in the house furniture");
await bot.walkTo(foot.x, foot.y + 1);
if (!(await bot.stepInto(foot.x, foot.y, "bed")))
  finding("stepping into the bed did not ask");
// Yes, then the morning's screens, until only the farm is left.
for (let i = 0; i < 8; i++) {
  await bot.key("Enter", 500);
  const up = (await bot.snap()).scenes;
  if (up.length === 1 && up[0] === "farm") break;
}
// The wake fade holds the farmer in bed for a moment.
await sleepMs(2000);
const morning = await bot.dbg();
log("morning", morning.map, JSON.stringify(morning.tile));

// Walk off to Hearthwell and let the resume record write.
await p.evaluate(() => {
  window.__game.scene
    .getScene("farm")
    .scene.restart({ map: "hearthwell", entry: "from_farm" });
});
await sleepMs(2500);
const away = await bot.dbg();
log("away", away.map, JSON.stringify(away.tile));
if (away.map === morning.map) finding("never left the morning map");

// Back to the title and restart the day (two presses: it asks twice).
await p.reload();
await p.waitForFunction(() => window.__game?.scene.isActive("title"), null, {
  timeout: 90000,
});
await sleepMs(1000);
await clickText(p, "Load");
await sleepMs(500);
await clickText(p, "Restart this day");
await sleepMs(300);
await clickText(p, "Sure?");
await waitHooks(p);
const rest = await bot.dbg();
log("restart", rest.map, JSON.stringify(rest.tile));
if (rest.map !== morning.map)
  finding(`restart landed on ${rest.map}, the morning was on ${morning.map}`);
if (morning.map !== "house")
  finding(`slept but the morning is on ${morning.map}`);
const dx = Math.abs(rest.tile.x - morning.tile.x);
const dy = Math.abs(rest.tile.y - morning.tile.y);
if (dx > 1 || dy > 1)
  finding(
    `restart tile ${JSON.stringify(rest.tile)} is not beside the morning tile ${JSON.stringify(morning.tile)}`,
  );
await b.close();
if (errs.length) finding(`page errors: ${errs.slice(0, 3).join(" | ")}`);
log(findings.length ? `FINDINGS ${findings.length}` : "PASS");
process.exit(findings.length ? 1 : 0);
