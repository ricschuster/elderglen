// The house upgrade's bed (note 134, "The upgrade's bed"): order tier 1, let it land, sleep in the new bed,
// move it, sleep again, then load a save that is past the upgrade and has no bedroom bed. State is set with
// the farmState hook and the core rules; the walk into the bed and the sleep are played with keys. Pictures of
// the bedroom by day, by night, lying in bed and waking go to playtest-out. About a minute and a half.
import {
  launch,
  Bot,
  GAME_URL,
  waitHooks,
  log,
  sleepMs,
  finding,
  findings,
} from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const bot = new Bot(p, errs);

const beds = () =>
  p.evaluate(async () => {
    const h = await import("/src/core/homes.ts");
    const s = window.__game.registry.get("state");
    return h.bedsIn(s, "house").map((x) => ({ id: x.id, x: x.x, y: x.y }));
  });
const scenes = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((x) => x.scene.key));
/** Press Enter until only the farm is left (the night's screens). */
async function toFarm(what) {
  for (let i = 0; i < 25; i++) {
    const s = await scenes();
    if (s.length === 1 && s[0] === "farm") return;
    await bot.key("Enter", 350);
  }
  finding(`${what}: screens did not clear: ${await scenes()}`);
}
const at = async (patch) => {
  await p.evaluate((x) => window.farmState(x), patch);
  await sleepMs(1500);
  // The pictures are of the room: in a window this small the clock panel lies over the new bed.
  // In braces: setVisible returns the camera, which cannot be sent back to the script.
  await p.evaluate(() => {
    window.__game.scene.getScene("farm").uiCamera.setVisible(false);
  });
};

/** A still of the farmer lying in a bed: the game's own fades are too short to catch every time. */
async function lyingShot(bed, what) {
  await bot.walkTo(bed.x, bed.y + 3);
  const stood = await p.evaluate(async (at) => {
    const h = await import("/src/core/homes.ts");
    const s = window.__game.scene.getScene("farm");
    const was = { ...s.pos };
    s.lieIn(
      h.bedsIn(s.state, "house").find((x) => x.x === at.x && x.y === at.y),
    );
    return was;
  }, bed);
  await sleepMs(700);
  await bot.shot(`bed-${what}-inbed`);
  await p.evaluate((was) => {
    window.__game.scene.getScene("farm").riseFromBed(was);
  }, stood);
}

/** Walk into a bed from below and say yes; returns the morning's tile. */
async function sleepIn(bed, what) {
  // By way of the bedroom: a straight route from the door can cross the start bed, which asks.
  await bot.walkTo(47, 31);
  await bot.walkTo(bed.x, bed.y + 2);
  if (!(await bot.stepInto(bed.x, bed.y + 1, "bed")))
    finding(`${what}: stepping into the bed did not ask`);
  const before = (await bot.snap()).day;
  await bot.key("Enter", 250);
  await bot.shot(`bed-${what}-lying`);
  await sleepMs(900);
  await bot.shot(`bed-${what}-report`);
  await toFarm(what);
  await bot.shot(`bed-${what}-waking`);
  await sleepMs(1800);
  if ((await bot.snap()).day !== before + 1) finding(`${what}: no new day`);
  const d = await bot.dbg();
  if (d.tile.x !== bed.x || d.tile.y !== bed.y + 2)
    finding(
      `${what}: woke at ${d.tile.x},${d.tile.y}, not below the foot of the bed`,
    );
  await bot.shot(`bed-${what}-morning`);
}

await waitHooks(p);

// Order the first upgrade and sleep until it lands.
await at({ money: 60000, items: { wood: 500 }, weather: "sunny" });
const ordered = await p.evaluate(async () => {
  const h = await import("/src/core/house.ts");
  return h.houseOrderUpgrade(window.__game.registry.get("state"));
});
if (!ordered) finding("could not order the upgrade");
const tier = () =>
  p.evaluate(() => window.__game.registry.get("state").houseTier);
for (let n = 0; n < 8 && (await tier()) < 1; n++) {
  await bot.key("z", 600);
  await toFarm("building night");
}
if ((await tier()) !== 1) finding(`tier is ${await tier()} after the nights`);

let list = await beds();
log("beds", JSON.stringify(list));
const bed = list.find((x) => x.x >= 44);
if (!bed) finding("no bed in the bedroom after the upgrade");

await at({ map: "house", entry: "door", minutes: 720 });
await bot.walkTo(47, 31);
await sleepMs(500);
await bot.shot("bed-day");
await at({ minutes: 1320 });
await bot.walkTo(47, 31);
await sleepMs(500);
await bot.shot("bed-night");
await lyingShot(bed, "first");
await sleepIn(bed, "first");

// Move it with the furniture rules, then sleep in it again.
const moved = await p.evaluate(async (from) => {
  const f = await import("/src/core/furniture.ts");
  const m = await import("/src/content/maps.ts");
  const s = window.__game.registry.get("state");
  const map = m.maps.getWith("house", new Set(), 1);
  const up = f.pickUpFurniture(s, "house", from.x, from.y);
  const down = f.placeFurniture(s, map, "house", 49, 32, from.id);
  return [up.ok, down.ok, down.reason ?? ""];
}, bed);
log("move", JSON.stringify(moved));
await at({ map: "house", entry: "door", minutes: 1320 });
await sleepIn({ ...bed, x: 49, y: 32 }, "moved");

// An old save: past the upgrade, no bedroom bed, a chair where the bed would go.
await p.evaluate(async () => {
  const save = await import("/src/core/save.ts");
  const slots = await import("/src/core/slots.ts");
  const s = window.__game.registry.get("state");
  for (const f of [...s.furniture.each("house")])
    if (f.id.includes("bed") && f.x >= 44) s.furniture.removeRecord(f);
  s.furniture.add("house", 46, 28, "rush-chair", 0);
  s.flags = (s.flags ?? []).filter((x) => !x.startsWith("bedroom-bed-"));
  const slot = Number(localStorage.getItem(slots.ACTIVE_SLOT_KEY)) || 1;
  localStorage.setItem(slots.slotKey(slot), save.serialize(s));
  localStorage.removeItem(slots.resumeKey(slot));
});
await p.goto(GAME_URL);
await p.waitForFunction(() => window.__game?.scene.isActive("title"), null, {
  timeout: 90000,
});
await sleepMs(1000);
await bot.key("Enter", 1000);
await waitHooks(p);
await at({ map: "house", entry: "door", minutes: 720 });
list = await beds();
log("old save beds", JSON.stringify(list));
const given = list.filter((x) => x.x >= 44);
if (given.length !== 1) finding(`old save: ${given.length} bedroom beds`);
const chair = await p.evaluate(
  () =>
    window.__game.registry.get("state").furniture.pieceAt("house", 46, 28)?.id,
);
if (chair !== "rush-chair") finding("old save: the chair was moved");
await bot.walkTo(47, 31);
await sleepMs(500);
await bot.shot("bed-oldsave");

if (errs.length) finding(`page errors: ${errs.slice(0, 3).join(" | ")}`);
log(findings.length ? `FINDINGS\n${findings.join("\n")}` : "PASS");
await b.close();
process.exit(findings.length ? 1 : 0);
