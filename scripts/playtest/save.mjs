// Save split browser check (note 52): night and resume records, Continue,
// Restart this day, the Saves screen (copy, save to file, load), the two-tab guard and persist().
// Needs `npm run dev`. About 1 minute.
import fs from "node:fs";
import {
  GAME_URL,
  OUT,
  launch,
  Bot,
  log,
  sleepMs,
  finding,
  findings,
  waitTitle,
  clickText,
} from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);
// Listen from the start: the first file chooser is missed when the listener is added right before the click.
p.on("filechooser", () => {});
const keys = () =>
  p.evaluate(() =>
    Object.keys(localStorage)
      .filter((k) => k.startsWith("elderglen-"))
      .sort(),
  );
const st = () =>
  p.evaluate(() => {
    const s = window.__game.registry.get("state");
    return {
      money: s.money,
      minutes: s.day.clock.minutes,
      day: s.day.clock.day,
      parsnip: s.inventory
        .save()
        .reduce((n, x) => (x && x.id === "parsnip" ? n + x.count : n), 0),
    };
  });
const scenes = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((x) => x.scene.key));

// 1. A night record after the first sleep. The day's own record follows with the first change: until then it would say
// the same, and the Continue check below reads it.
await bot.key("z", 600);
await bot.key("Enter", 400);
await bot.key("Enter", 400);
let k = await keys();
if (!k.includes("elderglen-save-slot-1"))
  finding(`no night record after the first night: ${k}`);
const morning = await st();
log("morning", JSON.stringify(morning));

// 2. Play on, then reload as a player closing the tab would.
await p.evaluate(() => window.farmGive("parsnip", 7));
// The farmer wakes in the house since the bed is a piece of furniture (note 134).
await p.evaluate(() =>
  window.__game.scene.getScene("farm").travel("farm", "from_house"),
);
await sleepMs(2500);
await bot.dismissModals();
await bot.walkTo(66, 16);
await sleepMs(3000);
const mid = await st();
const spot = await bot.dbg();
await p.reload();
await waitTitle(p);
let sc = await scenes();
log("after reload scenes", sc);
await bot.shot("save-title");
if (!sc.includes("title")) finding(`reload did not reach the title: ${sc}`);

// 3. Continue loads the day in progress, not the morning.
await clickText(p, "Continue");
await sleepMs(1500);
const cont = await st();
k = await keys();
if (!k.includes("elderglen-resume-slot-1"))
  finding(`no record of the day in progress: ${k}`);
log("continue", JSON.stringify(cont), "mid", JSON.stringify(mid));
if (cont.parsnip !== mid.parsnip)
  finding(
    `Continue lost the day in progress: parsnip ${cont.parsnip}, was ${mid.parsnip}`,
  );
if (cont.minutes < mid.minutes - 10)
  finding(`Continue went back in time: ${cont.minutes}, was ${mid.minutes}`);
const spotAfter = (await bot.dbg()).tile;
log("tile", JSON.stringify(spot.tile), "->", JSON.stringify(spotAfter));
if (spot.tile.x !== spotAfter.x || spot.tile.y !== spotAfter.y)
  finding(
    `Continue put the player at ${JSON.stringify(spotAfter)}, was ${JSON.stringify(spot.tile)}`,
  );

// 4. Restart this day returns to the morning record.
await p.reload();
await waitTitle(p);
await clickText(p, "Load");
await sleepMs(500);
await clickText(p, "Restart this day");
await sleepMs(300);
await clickText(p, "Sure?");
await sleepMs(1500);
const rest = await st();
log("restart", JSON.stringify(rest));
if (rest.parsnip !== morning.parsnip || rest.minutes !== morning.minutes)
  finding(
    `Restart this day is not the morning: ${JSON.stringify(rest)} vs ${JSON.stringify(morning)}`,
  );

// 5. Persist: ask for durable storage (headless Chromium may refuse).
log(
  "persisted",
  await p.evaluate(() => navigator.storage?.persisted?.()),
  "persist API",
  await p.evaluate(() => typeof navigator.storage?.persist),
);

// 6. The Saves screen: copy, save to a file, load that file into a free slot, refuse bad files.
await p.reload();
await waitTitle(p);
await clickText(p, "Load");
await sleepMs(500);
await clickText(p, "Manage saves");
await sleepMs(800);
await bot.shot("save-manager");
const texts = () =>
  p.evaluate(() =>
    window.__game.scene
      .getScenes(true)
      .flatMap((x) => x.children.list)
      .filter((o) => o.type === "Text")
      .map((o) => o.text),
  );
const hasSlot = async (n) => {
  const k = await keys();
  return (
    k.includes(`elderglen-save-slot-${n}`) &&
    k.includes(`elderglen-resume-slot-${n}`)
  );
};
const record = (n) =>
  p.evaluate((n) => localStorage[`elderglen-save-slot-${n}`], n);
await clickText(p, "Copy");
await sleepMs(500);
if (!(await hasSlot(2))) finding("Copy did not fill slot 2 with both records");
if ((await record(2)) !== (await record(1)))
  finding("the copy in slot 2 is not the night of slot 1");
const dl = p.waitForEvent("download", { timeout: 5000 }).catch(() => null);
await clickText(p, "Save to file");
const d = await dl;
if (!d) finding("Save to file gave no download");
else {
  const path = `${OUT}/${d.suggestedFilename()}`;
  await d.saveAs(path);
  const j = JSON.parse(fs.readFileSync(path, "utf8"));
  log("file", d.suggestedFilename(), fs.statSync(path).size, "bytes");
  if (j.format !== "elderglen-export" || !j.night)
    finding("export file shape wrong");
  if (!j.resume) finding("export has no resume record");
  const load = async (file) => {
    const fc = p.waitForEvent("filechooser", { timeout: 5000 });
    await clickText(p, "Load from file");
    await (await fc).setFiles(file);
    await sleepMs(800);
  };
  await load(path);
  await bot.shot("save-load-file");
  await clickText(p, "Put in free slot 3");
  await sleepMs(500);
  if (!(await hasSlot(3))) finding("the file did not fill slot 3");
  // Bad files say so and change nothing.
  const before = (await keys()).join();
  for (const [name, body] of [
    ["junk.json", "not json"],
    ["wrong.json", JSON.stringify({ format: "other" })],
    ["newer.json", JSON.stringify({ ...j, exportVersion: 99 })],
  ]) {
    await load({
      name,
      mimeType: "application/json",
      buffer: Buffer.from(body),
    });
    const now = await texts();
    if (now.some((t) => t.startsWith("Put in free slot")))
      finding(`${name} was taken as a save`);
    log(name, JSON.stringify(now.filter((t) => /file|newer/i.test(t))));
  }
  if ((await keys()).join() !== before) finding("a bad file changed the saves");
}

// 7. Two-tab guard: a second tab in the same browser context is covered.
await b.close();
{
  const { chromium } = await import("playwright");
  const br = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || undefined,
  });
  const ctx = await br.newContext({ viewport: { width: 960, height: 540 } });
  await ctx.addInitScript(() => {
    if (!localStorage.getItem("elderglen-settings"))
      localStorage.setItem(
        "elderglen-settings",
        JSON.stringify({
          version: 1,
          profile: "desktop",
          touchScheme: "stick",
        }),
      );
  });
  const covers = (pg) =>
    pg.evaluate(() =>
      [...document.querySelectorAll("button")].some((x) =>
        /Play here/.test(x.textContent),
      ),
    );
  const a1 = await ctx.newPage();
  await a1.goto(GAME_URL + "?new");
  await sleepMs(2500);
  const a2 = await ctx.newPage();
  await a2.goto(GAME_URL);
  await sleepMs(2500);
  const second = await covers(a2);
  if (!second) finding("a second tab was not covered by the guard");
  await a2.screenshot({ path: `${OUT}/shots/save-second-tab.png` });
  if (await covers(a1)) finding("the first tab was covered by the second one");
  await a2.click("text=Play here instead");
  await sleepMs(4500);
  const first = await covers(a1);
  if (!first) finding("the first tab did not pause after the second took over");
  log(
    "tab guard: second covered",
    second,
    "first paused after takeover",
    first,
  );
  // A reload of the owning tab reclaims its own lock.
  await a2.reload();
  await sleepMs(2500);
  if (await covers(a2)) finding("a reloaded tab locked itself out");
  await br.close();
}

// 8. Late-game size: a late stage, slept, with every record measured.
{
  const l = await launch({ fresh: true });
  const lb = new Bot(l.p, l.errs);
  const names = await l.p.evaluate(() => window.farmStages());
  log("stages", names.length, names.slice(-6).join(", "));
  const pick = process.env.LATE_STAGE ?? names[names.length - 1];
  const { toStage } = await import("./lib.mjs");
  await toStage(l.p, pick);
  await lb.key("z", 800);
  await lb.key("Enter", 400);
  await lb.key("Enter", 400);
  await sleepMs(500);
  const sizes = await l.p.evaluate(() =>
    Object.fromEntries(
      Object.keys(localStorage)
        .filter((k) => k.startsWith("elderglen-"))
        .map((k) => [k, localStorage[k].length]),
    ),
  );
  log(`late stage ${pick} sizes`, JSON.stringify(sizes));
  const total = Object.values(sizes).reduce((a, c) => a + c, 0);
  log(
    "total chars",
    total,
    "x5 slots, 3 records:",
    Math.round((total * 5) / 1024),
    "KB (chars, x2 bytes in UTF-16 quota)",
  );
  if (total * 5 * 2 > 5 * 1024 * 1024)
    finding(`five late-game slots would pass 5 MB: ${total * 10} bytes`);
  log("late errors", JSON.stringify(l.errs));
  await l.b.close();
}
log("FINDINGS:\n" + (findings.length ? findings.join("\n") : "none"));
process.exit(findings.length ? 1 : 0);
