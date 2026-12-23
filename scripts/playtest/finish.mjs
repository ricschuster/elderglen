// The ending from a save the simulation played (note 143 F1): the farm as a bot
// left it on the day its Last Seat was done, then the Last Seat scene in the
// hall, the bridge scene on a sunny day and the stage 3 visit, in the real game.
// Make the save first:
//   SIM_SAVE=/tmp/finish.save npm run sim:finish -- expert 2
// Then, with `npm run dev` going:
//   SAVE_FILE=/tmp/finish.save node scripts/playtest/finish.mjs
// Screenshots go to playtest-out/shots/finish-*.png.
import fs from "node:fs";
import {
  launch,
  log,
  sleepMs,
  finding,
  findings,
  waitTitle,
  GAME_URL,
  OUT,
} from "./lib.mjs";

const file = process.env.SAVE_FILE;
if (!file) throw new Error("set SAVE_FILE to a save written by sim:finish");
const save = fs.readFileSync(file, "utf8");

const { b, p, errs } = await launch({ fresh: true });
const state = (fn, arg) => p.evaluate(fn, arg);
const active = () =>
  state(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
const shot = (name) =>
  p.screenshot({ path: `${OUT}/shots/finish-${name}.png` });
const check = (ok, msg) => (ok ? log("pass", msg) : finding(msg));

// Put the save where the one save before slots lived: the game moves it to slot 1.
await state((text) => {
  for (const k of Object.keys(localStorage))
    if (k !== "elderglen-settings") localStorage.removeItem(k);
  localStorage.setItem("elderglen-save", text);
}, save);
await p.goto(GAME_URL);
await waitTitle(p);
await shot("title");
const at = await state(() => {
  const title = window.__game.scene.getScene("title");
  const text = title.children.list.find((c) => c.text === "Continue");
  const box = window.__game.canvas.getBoundingClientRect();
  const k = box.width / window.__game.scale.width;
  return text && { x: box.left + text.x * k, y: box.top + text.y * k };
});
if (!at) throw new Error("no Continue on the title: the save did not load");
await p.mouse.click(at.x, at.y);
await p.waitForFunction(() => window.__game.scene.isActive("farm"), null, {
  timeout: 90000,
});
await sleepMs(2000);

const story = () =>
  state(() => [...window.__game.registry.get("state").story.played]);
const goto = async (map, entry) => {
  await state(
    ([map, entry]) => {
      window.__game.scene.getScene("farm").scene.restart({ map, entry });
    },
    [map, entry],
  );
  await sleepMs(2500);
};
const nextDay = async () => {
  await state(() => {
    const s = window.__game.registry.get("state");
    window.farmState({
      day: s.day.clock.day + 1,
      minutes: 600,
      weather: "sunny",
    });
  });
  await sleepMs(1500);
};

/** Play the running scene to its end. */
async function watch() {
  const end = Date.now() + 300000;
  await state(() => {
    const s = window.__game.scene.getScene("heart-event");
    s.tweens.timeScale = 3;
    s.time.timeScale = 3;
  });
  while (Date.now() < end && (await active()).includes("heart-event")) {
    const choose = await state(
      () =>
        window.__game.scene.getScene("heart-event").run?.current()?.cmd ===
        "choose",
    );
    await p.keyboard.press(choose ? "Digit1" : "Enter");
    await sleepMs(200);
  }
}

const done = await state(() =>
  window.__game.registry.get("state").hall.roomComplete("last-seat"),
);
check(done, "the save has the Last Seat done");

// Visit each place a scene can start, a day at a time, as a player would.
const wanted = ["hall-scene-last-seat", "bridge-scene", "stage-3-visit"];
const places = [
  ["hall", "door"],
  ["hearthwell", "door"],
  ["farm", "from_house"],
];
for (let day = 0; day < 12; day++) {
  const seen = await story();
  if (wanted.every((id) => seen.includes(id))) break;
  await nextDay();
  for (const [map, entry] of places) {
    const before = await story();
    await goto(map, entry);
    if (!(await active()).includes("heart-event")) continue;
    await shot(`day${day}-${map}`);
    await watch();
    await sleepMs(1500);
    const played = (await story()).filter((id) => !before.includes(id));
    log("scene", `day +${day + 1} on ${map}: ${played.join(", ")}`);
  }
}
const played = await story();
for (const id of wanted) check(played.includes(id), `${id} played`);
check(
  await state(
    () =>
      window.__game.registry.get("state").inventory.count("elf-letter") === 1,
  ),
  "the letter to the elves is in the pack",
);
await shot("end");

for (const e of errs) finding(e);
await b.close();
log(findings.length ? `${findings.length} FINDINGS` : "ALL PASS");
process.exit(findings.length ? 1 : 0);
