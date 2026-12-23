// The songs and fireside tales (note 144 section 4): each is set off the way a player
// would, played through and pictured, then found again on the library shelf.
// Screenshots: playtest-out/shots/song-*.png. Run with `npm run dev` going.
import { readdirSync, readFileSync } from "node:fs";
import { launch, log, sleepMs, finding, findings, OUT } from "./lib.mjs";

// Every heart event counts as seen, so none of them cuts in front of a song.
const dir = "src/content/heart-events";
const events = readdirSync(dir).flatMap((f) =>
  (JSON.parse(readFileSync(`${dir}/${f}`, "utf8")).events ?? []).map(
    (e) => e.id,
  ),
);

const { b, p, errs } = await launch({ fresh: true });
const state = (fn, arg) => p.evaluate(fn, arg);
const active = () =>
  state(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
const wait = async (fn, ms = 8000) => {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await fn()) return true;
    await sleepMs(100);
  }
  return false;
};
const playing = async () => (await active()).includes("heart-event");

await wait(() => state(() => typeof window.farmState === "function"), 30000);
const go = async (map, day, minutes, x, y) => {
  await state(
    ([day, minutes, events]) => {
      window.farmState({ day, minutes, weather: "sunny" });
      const s = window.__game.registry.get("state");
      s.friendship.hearts = () => 8;
      s.mines.deepest = 81;
      for (const id of events) s.heartEvents.mark(id, 0);
    },
    [day, minutes, events],
  );
  await sleepMs(600);
  await state(
    ([map, x, y]) => {
      const farm = window.__game.scene.getScene("farm");
      farm.scene.restart({ map, entry: "door", x, y });
    },
    [map, x, y],
  );
  await sleepMs(1200);
};

/** Stand on an open tile beside someone, face them and talk. */
const talkTo = async (who) => {
  const spot = await state((who) => {
    const farm = window.__game.scene.getScene("farm");
    const v = farm.villagers.find((v) => v.id === who);
    if (!v) return null;
    for (const [dx, dy, face] of [
      [0, 1, "up"],
      [-1, 0, "right"],
      [1, 0, "left"],
      [0, -1, "down"],
    ]) {
      const x = v.x + dx;
      const y = v.y + dy;
      if (!farm.map.isBlocked(x, y) && !farm.map.isWater(x, y))
        return { x, y, face, map: farm.mapId };
    }
    return null;
  }, who);
  if (!spot) return false;
  await state(({ map, x, y }) => {
    const farm = window.__game.scene.getScene("farm");
    farm.scene.restart({ map, entry: "door", x, y });
  }, spot);
  await sleepMs(1200);
  await state((f) => window.farmFace(f), spot.face);
  await p.keyboard.press("KeyX");
  if (!(await wait(playing, 2500))) return false;
  return true;
};

/** Play the running performance, with one picture of its second line. */
async function watch(id) {
  const first = await state(
    () => window.__game.scene.getScene("heart-event").event?.id,
  );
  if (first !== id) finding(`${id}: the scene shown was ${first}`);
  let lines = 0;
  const end = Date.now() + 40000;
  while (Date.now() < end && (await playing())) {
    const cur = await state(() => {
      const s = window.__game.scene.getScene("heart-event");
      const c = s.run?.current();
      return { line: c?.cmd === "say" ? c.line : "" };
    });
    if (cur.line.endsWith(".1") && lines === 0) {
      lines = 1;
      await sleepMs(2500);
      await p.screenshot({ path: `${OUT}/shots/song-${id}.png` });
    }
    await p.keyboard.press("Enter");
    await sleepMs(150);
  }
  if (await playing()) {
    const at = await state(() => {
      const s = window.__game.scene.getScene("heart-event");
      return JSON.stringify([s.run?.current(), !!s.awaitTap]);
    });
    finding(`${id}: did not end, at ${at} ${errs.slice(0, 3).join(" | ")}`);
    await p.keyboard.press("Escape");
    await sleepMs(800);
  } else log("pass", `${id}: heard`);
}

// Talk pieces: the map, the day and the times to look for the singer there.
const talks = [
  ["song-place-1", "hattie", ["inn"], 3, [1090, 1150, 1210]],
  ["song-place-2", "walter", ["hearthwell"], 3, [600, 720, 840, 960]],
  ["song-place-3", "rushie", ["delta"], 3, [1030, 1090, 1150]],
  ["tale-mule", "walter", ["inn"], 3, [1180, 1200, 1230]],
  ["tale-plate", "hester", ["hearthwell", "inn"], 3, [600, 720, 960]],
  ["tale-ledger", "rosmarin", ["hermit-tower"], 3, [600, 720, 1200]],
  ["tale-diggers", "korvi", ["forge"], 3, [600, 720, 960]],
  ["tale-bowl", "rundahl", ["forest"], 3, [1150, 1210, 1270]],
];
for (const [id, who, maps, day, times] of talks) {
  let started = false;
  for (const map of maps) {
    for (const t of times) {
      for (const d of [day, day + 1, day + 3]) {
        await go(map, d, t);
        started = await talkTo(who);
        if (started) break;
        await p.keyboard.press("Escape");
        await sleepMs(300);
      }
      if (started) break;
    }
    if (started) break;
  }
  if (started) await watch(id);
  else finding(`${id}: never set off (${who} on ${maps.join(", ")})`);
}

// Group songs start by themselves. Spring 5 is a Friday; summer 24 is Lamplight Evening.
for (const [id, map, day, minutes, x, y] of [
  ["song-hamond", "inn", 12, 1210],
  ["song-hats", "hearthwell", 11, 600, 80, 92],
  ["song-candle", "delta", 52, 1270],
]) {
  await go(map, day, minutes, x, y);
  if (await wait(playing)) await watch(id);
  else finding(`${id}: never started`);
}

// The library shelf.
await state(() => {
  const farm = window.__game.scene.getScene("farm");
  farm.scene.launch("lore", {});
  farm.scene.pause();
});
await sleepMs(900);
await p.screenshot({ path: `${OUT}/shots/song-shelf.png` });

await p.keyboard.press("Escape");
await sleepMs(600);

// The summit at the Long Table (note 39), in the mended hall.
await state(() =>
  window.farmState({
    hallRooms: [
      "foragers-shelf",
      "larder",
      "water-room",
      "hearth",
      "guests-board",
      "last-seat",
    ],
    storyPlayed: [
      "hall-scene-foragers-shelf",
      "hall-scene-larder",
      "hall-scene-water-room",
      "hall-scene-hearth",
      "hall-scene-guests-board",
      "hall-scene-last-seat",
      "bridge-scene",
      "stage-3-visit",
    ],
  }),
);
await sleepMs(1500);
await go("farm", 60, 600);
await state(() => {
  const farm = window.__game.scene.getScene("farm");
  window.__game.registry.get("state").summit.load({ scenePending: true });
  farm.scene.launch("summit");
  farm.scene.pause();
});
if (await wait(playing)) {
  await state(() => {
    const s = window.__game.scene.getScene("heart-event");
    s.tweens.timeScale = 3;
    s.time.timeScale = 3;
  });
  let said = 0;
  const end = Date.now() + 120000;
  while (Date.now() < end && (await playing())) {
    const cmd = await state(
      () =>
        window.__game.scene.getScene("heart-event").run?.current()?.cmd ?? "",
    );
    if (cmd === "say" && [0, 12].includes(said)) {
      await sleepMs(900);
      await p.screenshot({ path: `${OUT}/shots/song-summit-${said}.png` });
    }
    if (cmd === "say") said++;
    await p.keyboard.press(cmd === "choose" ? "Digit1" : "Enter");
    await sleepMs(250);
  }
  const done = await state(
    () => window.__game.registry.get("state").summit.scenePending === false,
  );
  if (done && !(await playing())) log("pass", "summit: played");
  else finding("summit: did not finish");
} else finding("summit: never started");

if (errs.length) finding(`console errors: ${errs.slice(0, 4).join(" | ")}`);
log(findings.length ? `${findings.length} FINDINGS` : "ALL PASS");
await b.close();
process.exit(findings.length ? 1 : 0);
