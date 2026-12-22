// The village hall's six story scenes and the doorstop (note 144, "Story scenes"): each is
// reached from its stage, played to the end with Enter, and checked for real movement of
// people and props. Also Skip, the Last Seat at the hand-in panel's close (no end screen),
// and the doorstop's Action. Screenshots go to playtest-out/shots/hall-*.png.
// Run with `npm run dev` going: node scripts/playtest/hall-scenes.mjs
// (BASE_URL=http://localhost:5174/ if the dev server picked another port.)
import { launch, log, sleepMs, finding, findings, OUT } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
const only = process.argv.slice(2);

const active = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
const wait = async (fn, ms = 15000) => {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await fn()) return true;
    await sleepMs(100);
  }
  return false;
};
const shot = (name) => p.screenshot({ path: `${OUT}/shots/${name}.png` });
const check = (ok, msg) => (ok ? log("pass", msg) : finding(msg));

/** What the running scene shows: its command, the people and the props. */
const look = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("heart-event");
    if (!window.__game.scene.isActive("heart-event") || !s?.run) return null;
    const c = s.run.current();
    return {
      at: s.run.position,
      cmd: c?.cmd ?? "",
      line: c?.cmd === "say" ? c.line : "",
      prop: c?.prop ?? "",
      typed: s.awaitTap !== undefined,
      people: [...s.actors].map(([id, a]) => [
        id,
        Math.round(a.box.x),
        Math.round(a.box.y),
        a.box.visible,
      ]),
      props: [...s.props].map(([id, q]) => [
        id,
        Math.round(q.img.x),
        Math.round(q.img.y),
      ]),
    };
  });

const stage = async (id) => {
  await p.evaluate((x) => window.farmStage(x), id);
  const up = await wait(async () => (await active()).includes("heart-event"));
  // Headless drawing is slow, so the scene's clocks run faster.
  await p.evaluate(() => {
    const s = window.__game.scene.getScene("heart-event");
    s.tweens.timeScale = 3;
    s.time.timeScale = 3;
  });
  return up;
};
const played = () =>
  p.evaluate(() => window.__game.registry.get("state").story.played);

const at = (list, id) => list.find((x) => x[0] === id);
/** Scene: the lines to picture, and motion moments by the running command. */
const SCENES = {
  "hall-scene-foragers-shelf": {
    lines: ["fs.1", "fs.3", "fs.8"],
    moving: ["doorstop", "crate", "jar5"],
  },
  "hall-scene-larder": {
    lines: ["la.1", "la.5", "la.10"],
    moving: ["cheese", "apron"],
    mid: {
      "cheese-rolls": (c) => at(c.props, "cheese")?.[2] > 440,
    },
  },
  "hall-scene-water-room": {
    lines: ["wa.1", "wa.4", "wa.10"],
    moving: ["doorstop"],
  },
  "hall-scene-hearth": {
    lines: ["he.2", "he.6", "he.11"],
    moving: ["lamp"],
    mid: { "lamps-lit": (c) => !!at(c.props, "wall4") },
  },
  "hall-scene-guests-board": {
    lines: ["gb.2", "gb.4", "gb.8"],
    moving: ["leaf5"],
  },
  "hall-scene-last-seat": {
    lines: ["ls.1", "ls.5", "ls.8", "ls.12"],
    moving: ["doorstop", "seat", "bulge", "stool"],
    mid: {
      "under-table": (c) => at(c.props, "bulge")?.[1] > 400,
      "door-slam": (c) => at(c.people, "marl")?.[2] < 450,
    },
  },
};

await wait(() => p.evaluate(() => typeof window.farmStage === "function"));
for (const [id, want] of Object.entries(SCENES)) {
  if (only.length > 0 && !only.includes(id)) continue;
  if (!(await stage(id))) {
    finding(`${id}: did not start`);
    continue;
  }
  const seen = new Map();
  const shots = new Set();
  const end = Date.now() + 200000;
  let cur;
  while (Date.now() < end && (cur = await look())) {
    for (const [who, x, y] of [...cur.people, ...cur.props]) {
      if (x < 0) continue;
      const set = seen.get(who) ?? new Set();
      set.add(`${x},${y}`);
      seen.set(who, set);
    }
    for (const [name, when] of Object.entries(want.mid ?? {}))
      if (!shots.has(name) && when(cur)) {
        shots.add(name);
        await shot(`${id}-${name}`);
      }
    if (cur.cmd === "say") {
      if (want.lines.includes(cur.line) && !shots.has(cur.line)) {
        shots.add(cur.line);
        // Let the words finish typing and the camera settle.
        await sleepMs(900);
        await shot(`${id}-${cur.line.replace(".", "-")}`);
      }
      await p.keyboard.press("Enter");
    }
    await sleepMs(110);
  }
  check(!(await active()).includes("heart-event"), `${id}: plays to the end`);
  check((await played()).includes(id), `${id}: recorded as played`);
  const movers = [...seen].filter(([, s]) => s.size > 2).map(([k]) => k);
  for (const m of want.moving)
    check(movers.includes(m), `${id}: the ${m} moves (${seen.get(m)?.size})`);
  check(
    movers.filter((m) => !want.moving.includes(m)).length >= 2,
    `${id}: people walk (${movers.join(", ")})`,
  );
  for (const l of want.lines) check(shots.has(l), `${id}: line ${l} shown`);
}

// ---- Skip ends a scene and records it.
await stage("hall-scene-water-room");
await sleepMs(1500);
await p.keyboard.press("Escape");
check(
  await wait(async () => !(await active()).includes("heart-event"), 4000),
  "Escape skips the scene",
);
check(
  (await played()).includes("hall-scene-water-room"),
  "a skipped scene counts as played",
);
await sleepMs(1500);
check(!(await active()).includes("heart-event"), "and does not start again");

// ---- The doorstop: there before the Last Seat, read with Action.
await p.evaluate(() => window.farmState({ map: "hall" }));
await sleepMs(1500);
const stand = (x, y, facing) =>
  p.evaluate(
    ([tx, ty, f]) => {
      const farm = window.__game.scene.getScene("farm");
      farm.pos = { x: (tx + 0.5) * 16, y: (ty + 1) * 16 - 2 };
      farm.facing = f;
      farm.render();
    },
    [x, y, facing],
  );
await stand(27, 32, "left");
await sleepMs(300);
await shot("hall-doorstop");
await p.keyboard.press("KeyF");
const box = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("dialogue");
    return s.scene.isActive() ? (s.scene.settings.data.text ?? "") : "";
  });
if (!(await wait(async () => (await box()) !== "", 1500))) {
  await p.evaluate(() => {
    const farm = window.__game.scene.getScene("farm");
    farm.action();
  });
  await wait(async () => (await box()) !== "", 1500);
}
check(
  (await box()).startsWith("A wedge of grey stone"),
  "Action reads the doorstop",
);

// ---- The Last Seat starts when the hand-in panel closes, and no end screen.
await p.evaluate(() => window.farmStage("hall-scene-last-seat"));
await wait(async () => (await active()).includes("heart-event"));
await p.keyboard.press("Escape");
await sleepMs(800);
await p.evaluate(() => {
  const farm = window.__game.scene.getScene("farm");
  const state = window.__game.registry.get("state");
  state.story.played = state.story.played.filter(
    (x) => x !== "hall-scene-last-seat",
  );
  state.endSeen = false;
  farm.scene.launch("hall", { room: "last-seat" });
  farm.scene.pause();
});
await sleepMs(800);
await p.keyboard.press("Escape");
await sleepMs(800);
let now = await active();
check(now.includes("heart-event"), "closing the hand-in panel starts it");
check(!now.includes("end"), "the end screen does not come");
await p.keyboard.press("Escape");
await sleepMs(1500);
now = await active();
check(now.includes("farm") && !now.includes("end"), "and play goes on");
check(
  await p.evaluate(() => window.__game.registry.get("state").endSeen),
  "the end is still counted as reached",
);

check(errs.length === 0, `no console errors ${errs.slice(0, 5).join(" | ")}`);
log(findings.length ? `${findings.length} FINDINGS` : "ALL PASS");
await b.close();
process.exit(findings.length ? 1 : 0);
