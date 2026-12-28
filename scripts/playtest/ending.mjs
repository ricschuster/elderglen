// The end of ring 1 (note 144): from one hand-in left, the Last Seat scene, a night's sleep
// to a sunny day, the bridge scene, over the bridge, another night, Aldreth's visit; then her
// note trail from the first note to the chalk candle. Screenshots go to
// playtest-out/shots/ending-*.png.
// Run with `npm run dev` going: node scripts/playtest/ending.mjs
// (BASE_URL=http://localhost:5174/ if the dev server picked another port.)
import { launch, log, sleepMs, finding, findings, OUT } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });

const active = () =>
  p.evaluate(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
const wait = async (fn, ms = 20000) => {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await fn()) return true;
    await sleepMs(100);
  }
  return false;
};
const shot = (name) =>
  p.screenshot({ path: `${OUT}/shots/ending-${name}.png` });
const check = (ok, msg) => (ok ? log("pass", msg) : finding(msg));
const up = (key) => wait(async () => (await active()).includes(key));
const state = (fn, arg) => p.evaluate(fn, arg);
/** Stand on a tile of a map, facing a way. */
const stand = async (map, x, y, facing = "down") => {
  await state(
    ([map, x, y]) => {
      const farm = window.__game.scene.getScene("farm");
      farm.scene.restart({ map, entry: "door", x, y });
    },
    [map, x, y],
  );
  await sleepMs(1500);
  await state((f) => window.farmFace(f), facing);
};
/** Go to a map's entry (braces: the scene plugin does not serialise). */
const goto = (map, entry) =>
  state(
    ([map, entry]) => {
      window.__game.scene.getScene("farm").scene.restart({ map, entry });
    },
    [map, entry],
  );
const press = async (key) => {
  await p.keyboard.press(key);
  await sleepMs(700);
};
const nextDay = () =>
  state(() => {
    const s = window.__game.registry.get("state");
    window.farmState({ day: s.day.clock.day + 1, weather: "sunny" });
  });

/** Play the running scene to its end, picturing the named lines; returns the frame time. */
async function watch(prefix, lines, answer = "1") {
  await state(() => {
    const s = window.__game.scene.getScene("heart-event");
    s.tweens.timeScale = 3;
    s.time.timeScale = 3;
  });
  const shots = new Set();
  const frames = [];
  const end = Date.now() + 300000;
  while (Date.now() < end) {
    const cur = await state(() => {
      const s = window.__game.scene.getScene("heart-event");
      if (!window.__game.scene.isActive("heart-event") || !s?.run) return null;
      const c = s.run.current();
      return {
        cmd: c?.cmd ?? "",
        line: c?.cmd === "say" ? c.line : "",
        together: c?.cmd === "together",
        typed: s.awaitTap !== undefined,
        ms: window.__game.loop.delta,
        shown: [...s.actors.values()].filter((a) => a.box.visible).length,
      };
    });
    if (!cur) break;
    if (cur.shown > 20) frames.push(cur.ms);
    if (cur.together && lines.includes("walking") && !shots.has("walking")) {
      shots.add("walking");
      await sleepMs(900);
      await shot(`${prefix}-walking`);
    }
    if (cur.cmd === "choose") {
      await shot(`${prefix}-choose`);
      await press(`Digit${answer}`);
      continue;
    }
    if (cur.cmd === "say" || cur.typed) {
      if (lines.includes(cur.line) && !shots.has(cur.line)) {
        shots.add(cur.line);
        await sleepMs(1200);
        await shot(`${prefix}-${cur.line.replace(".", "-")}`);
      }
      await p.keyboard.press("Enter");
    }
    await sleepMs(150);
  }
  check(
    !(await active()).includes("heart-event"),
    `${prefix}: played to the end`,
  );
  for (const l of lines) check(shots.has(l), `${prefix}: saw ${l}`);
  frames.sort((a, b) => a - b);
  return frames[Math.floor(frames.length / 2)];
}

await wait(() => state(() => typeof window.farmStage === "function"));

// ---- One hand-in left: The Long Road.
await state(() => window.farmStage("ending-one-left"));
await sleepMs(2500);
await stand("hall", 27, 30, "up");
await state(() => {
  const farm = window.__game.scene.getScene("farm");
  farm.scene.launch("hall", { room: "last-seat" });
  farm.scene.pause();
});
await up("hall");
await state(() => {
  const hall = window.__game.scene.getScene("hall");
  const inv = window.__game.registry.get("state").inventory;
  for (const [id, n] of [
    ["wood", 100],
    ["stone", 100],
    ["iron-bar", 20],
    ["cloth", 10],
  ])
    for (let i = 0; i < n && inv.count(id) > 0; i++) hall.give("long-road", id);
});
await shot("handed-in");
// The celebration takes the first press.
await state(() => window.__game.scene.getScene("hall").party?.());
await press("Escape");
check(await up("heart-event"), "the last hand-in starts the Last Seat scene");
await watch("seat", ["ls.8"]);
check(
  await state(
    () =>
      window.__game.registry.get("state").inventory.count("elf-letter") === 0,
  ),
  "the letter is not given at the hand-in",
);

// ---- The bridge is mended but for one stone, and waits for a sunny day.
await stand("hearthwell", 108, 62, "right");
check(!(await active()).includes("heart-event"), "not the same day");
await shot("bridge-mended");
const idle = await state(async () => {
  const a = [];
  for (let i = 0; i < 90; i++) {
    await new Promise((r) => requestAnimationFrame(r));
    a.push(window.__game.loop.delta);
  }
  a.sort((x, y) => x - y);
  return a[45];
});
log(`median frame on the same spot with no scene: ${Math.round(idle)} ms`);
await goto("farm", "from_house");
await sleepMs(1500);
await nextDay();
await sleepMs(1500);
await stand("hearthwell", 100, 62, "right");
check(
  await up("heart-event"),
  "the bridge scene starts on entering the village",
);
const ms = await watch("bridge", [
  "br.1",
  "br.3",
  "br.5",
  "br.6",
  "br.letter2",
  "br.10",
  "br.13",
  "walking",
  "br.song2",
  "br.road",
]);
log(`median frame with the whole valley on stage: ${Math.round(ms ?? 0)} ms`);
await sleepMs(2000);
const after = await state(() => {
  const s = window.__game.registry.get("state");
  return {
    letter: s.inventory.count("elf-letter"),
    kept: s.mail.kept().map((e) => e.id),
  };
});
check(after.letter === 1, "the letter is in the pack, once");
check(after.kept.includes("letter-to-the-elves"), "and can be read again");

// ---- Over the bridge.
await stand("hearthwell", 114, 62, "right");
await shot("bridge-whole");
await p.keyboard.down("d");
await wait(async () => (await active()).includes("dialogue"), 8000);
await p.keyboard.up("d");
check((await active()).includes("dialogue"), "the far bank says its line");
await shot("far-bank");
await press("Escape");

// ---- The morning after: Aldreth on the fence.
await goto("farm", "from_house");
await sleepMs(1500);
await nextDay();
check(await up("heart-event"), "Aldreth is on the farm the next morning");
await watch("visit", ["vi.1", "vi.3", "vi.5", "vi.6"]);
check(
  await state(
    () =>
      window.__game.registry.get("state").inventory.count("carriers-mark") ===
      1,
  ),
  "she gives the carrier's mark",
);

// ---- The trail, first note to last.
const holding = (id) =>
  state((id) => {
    const farm = window.__game.scene.getScene("farm");
    const inv = farm.state.inventory;
    for (let i = 0; i < inv.size; i++)
      if (inv.slot(i)?.id === id) {
        farm.selected = i;
        return true;
      }
    return false;
  }, id);
const step = () =>
  state(() => {
    const s = window.__game.registry.get("state");
    return s.story.trail[s.players.localId]?.step ?? 0;
  });
/** Press Action and close whatever it opened, after a picture of it. */
const act = async (name) => {
  await press("KeyX");
  await sleepMs(900);
  if (name) await shot(name);
  await press("Escape");
};

await state(() =>
  window.farmState({ items: { carp: 1, "melon-jam": 1, parsnip: 10 } }),
);
await sleepMs(1500);
// From beside it first, so the farmer does not stand over the stone in the picture.
await stand("secret-woods", 34, 12, "right");
await shot("trail-stone-seen");
await stand("secret-woods", 36, 13, "up");
await shot("trail-stone");
await act("trail-note-1");
check((await step()) === 1, "the first note is read under the stone");
const drops = [
  ["carp", "inn", 25, 17, "up", "fish"],
  ["melon-jam", "library", 3, 24, "down", "jar"],
  ["parsnip", "hearthwell", 103, 61, "up", "crop"],
];
for (const [i, [id, map, x, y, facing, name]] of drops.entries()) {
  await stand(map, x, y, facing);
  check(await holding(id), `${name}: held`);
  await act(`trail-${name}-left`);
  check((await step()) === 2 + i * 2, `${name}: left (step ${await step()})`);
  await nextDay();
  await sleepMs(1500);
  await stand(map, x, y, facing);
  await shot(`trail-${name}-waiting`);
  await act(`trail-note-${i + 2}`);
  check((await step()) === 3 + i * 2, `${name}: answered`);
}
await stand("hearthwell", 101, 60, "up");
await shot("trail-candle");
await act("trail-board");

// ---- The journal keeps them.
await state(() => {
  const farm = window.__game.scene.getScene("farm");
  farm.scene.launch("mailbox");
  farm.scene.pause();
});
await sleepMs(1000);
await shot("letters");

check(errs.length === 0, `no console errors ${errs.slice(0, 5).join(" | ")}`);
log(findings.length ? `${findings.length} FINDINGS` : "ALL PASS");
await b.close();
process.exit(findings.length ? 1 : 0);
