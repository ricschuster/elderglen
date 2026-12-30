// The lantern box (note 157): open it in the inn, play by key and by touch, lose a life, leave
// and go on, the endless road, win, the letter next morning, place the box at home and play it.
// One browser at a time. Shots go to playtest-out/shots/ and, with REVIEW_DIR set, the ones
// to look at are saved there as lantern-ingame-*.png.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/lantern-box.mjs
import {
  OUT,
  TABLET,
  finding,
  findings,
  launch,
  log,
  sleepMs,
  toStage,
  waitHooks,
} from "./lib.mjs";

const REVIEW = process.env.REVIEW_DIR;
let p;

const shot = async (name, review = true) => {
  const path =
    REVIEW && review
      ? `${REVIEW}/lantern-ingame-${name}.png`
      : `${OUT}/shots/lantern-${name}.png`;
  await p.screenshot({ path });
};
const box = () => p.evaluate(() => window.lanternState?.());
const active = (key) => p.evaluate((k) => window.__game.scene.isActive(k), key);
const game = (fn, arg) =>
  p.evaluate(
    ([src, a]) =>
      new Function("g", "farm", "a", `return (${src})(g, farm, a)`)(
        window.__game.registry.get("state"),
        window.__game.scene.getScene("farm"),
        a,
      ),
    [fn.toString(), arg],
  );
const expect = (ok, what) => {
  if (ok) log("ok:", what);
  else finding(what);
};
async function until(what, test, ms = 20000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await test()) return true;
    await sleepMs(100);
  }
  finding(`timed out: ${what}`);
  return false;
}
const inPhase = (phase, ms) =>
  until(`phase ${phase}`, async () => (await box())?.phase === phase, ms);

/** Where a button's words are on the screen. */
const where = (words) =>
  p.evaluate((words) => {
    for (const sc of window.__game.scene.getScenes(true)) {
      const c = sc.cameras.main;
      const o = sc.children.list.find(
        (o) => o.type === "Text" && o.visible && o.text === words,
      );
      if (!o) continue;
      const m = o.getCenter();
      return {
        x: c.x + c.width / 2 + (m.x - c.scrollX - c.width / 2) * c.zoom,
        y: c.y + c.height / 2 + (m.y - c.scrollY - c.height / 2) * c.zoom,
      };
    }
  }, words);
async function press(words, touch = false) {
  const at = await where(words);
  if (!at) return finding(`no "${words}" on the screen`);
  if (touch) await p.touchscreen.tap(at.x, at.y);
  else await p.mouse.click(at.x, at.y);
  await sleepMs(350);
}
const key = async (code, wait = 350) => {
  await p.keyboard.press(code);
  await sleepMs(wait);
};
const playing = () => inPhase("play");

async function open() {
  await key("KeyW", 300);
  const words = await game((g, farm) => farm.actionPrompt()?.words);
  expect(words === "Play at the lantern box", `the prompt names it (${words})`);
  await key("KeyX", 800);
  return active("lantern-box");
}

// ---- desktop, keys and mouse

async function desktop() {
  const {
    b,
    p: page,
    errs,
  } = await launch({
    fresh: true,
    context: { viewport: { width: 1280, height: 720 } },
  });
  p = page;
  try {
    await waitHooks(p);
    await toStage(p, "lantern-box");
    await waitHooks(p);
    await sleepMs(1500);
    await shot("inn-desktop");
    expect(await open(), "Action in the inn opens the box");
    const minutes = await game((g) => g.day.clock.minutes);
    await shot("menu-desktop");
    await press("How to play");
    await shot("howto-desktop");
    await press("Back");

    await press("The twelve lamps: start");
    await playing();
    await key("Space", 120);
    expect((await box()).y > 0.3, "Space jumps");
    await shot("play-desktop");
    await inPhase("play");
    // The bound Action key and the mouse jump too.
    await until("landed", async () => (await box()).y === 0, 4000);
    await p.keyboard.down("KeyX");
    await sleepMs(120);
    expect((await box()).y !== 0, "the Action key jumps");
    await p.keyboard.up("KeyX");
    await until("landed", async () => (await box()).y === 0, 4000);
    await p.mouse.move(300, 300);
    await p.mouse.down();
    await sleepMs(150);
    expect((await box()).y !== 0, "a mouse click jumps");
    await p.mouse.up();

    await key("Escape");
    const held = (await box()).x;
    await sleepMs(700);
    expect(
      (await box()).page === "paused" && (await box()).x === held,
      "Esc pauses and the road stands still",
    );
    await shot("paused-desktop", false);
    await press("Go on");
    await p.evaluate(() => window.__game.events.emit("blur"));
    await sleepMs(200);
    expect((await box()).page === "paused", "losing focus pauses");
    await press("Go on");

    // Nobody jumps: a life goes.
    await until("a life lost", async () => (await box()).lives === 2, 40000);
    await shot("life-lost-desktop", false);
    await key("Escape");
    await press("Leave");
    expect(!(await active("lantern-box")), "Leave closes the box");
    expect(
      (await game((g) => g.day.clock.minutes)) === minutes,
      "the clock stood still while playing alone",
    );
    expect(await open(), "it opens again");
    // Left by "Leave": the next visit starts at the top, so Enter plays and does not leave.
    await key("Enter");
    expect(
      (await box())?.page === "game",
      "Enter on a new visit goes on, not out",
    );
    expect((await box()).lives === 2, "the lives are remembered");
    await key("Escape");
    await press("Back to the box");

    // A gamepad's B goes back.
    await p.evaluate(() => {
      window.__pad = [];
      navigator.getGamepads = () => [
        {
          buttons: Array.from({ length: 17 }, (_, i) => ({
            pressed: window.__pad.includes(i),
          })),
        },
      ];
    });
    await press("How to play");
    await p.evaluate(() => (window.__pad = [1]));
    await sleepMs(200);
    await p.evaluate(() => (window.__pad = []));
    await sleepMs(300);
    expect((await box()).page === "menu", "a gamepad's B goes back");

    await press("The endless road");
    await shot("board-desktop", false);
    await press("Start");
    await until(
      "the road ends",
      async () => (await box()).page === "over",
      40000,
    );
    await shot("endless-over-desktop", false);
    // A card takes no press at once, so a late jump chooses nothing.
    await sleepMs(800);
    await press("Back to the box");
    expect(
      (await game((g) => g.lanternBox.best)) > 0,
      "the endless best is kept",
    );

    // All twelve lamps, by the dev short cut to each lamp.
    await press("The twelve lamps: go on");
    for (let lamp = 1; lamp <= 12; lamp++) {
      await inPhase("ready", 15000);
      if ([1, 4, 7, 10].includes(lamp)) {
        await playing();
        await sleepMs(1800);
        await shot(`part-${(lamp + 2) / 3}-desktop`);
      }
      await p.evaluate(() => window.lanternSkip());
      await until(
        `lamp ${lamp}`,
        async () => (await box()).lamps === lamp,
        8000,
      );
      if (lamp === 3) await shot("lamp-lit-desktop", false);
    }
    await until("won", async () => (await box()).page === "won", 10000);
    await shot("won-desktop");
    expect(await game((g) => g.lanternBox.won), "the win is kept");
    expect(
      !(await game((g) => g.mail.has("lantern-box-letter"))),
      "no letter on the same day",
    );
    await sleepMs(800);
    await press("Back to the box");
    await press("Leave");

    // The night: the letter is in the mailbox in the morning.
    const day = await game((g) => g.day.clock.day);
    await key("KeyZ", 800);
    await key("Enter", 1500);
    await until(
      "the next morning",
      async () => {
        if ((await game((g) => g.day.clock.day)) === day) return false;
        const busy = await p.evaluate(() =>
          window.__game.scene
            .getScenes(true)
            .some((s) => s.scene.key !== "farm"),
        );
        if (busy) await key("Enter", 600);
        return !busy;
      },
      40000,
    );
    expect(
      await game(
        (g) => g.mail.entry("lantern-box-letter")?.state === "waiting",
      ),
      "Korvi's letter waits the next morning",
    );
    expect(
      await game((g) => g.achievements.has("twelfth-lamp")),
      "the achievement is earned at day end",
    );
    await sleepMs(1500);
    // Other post may come first.
    for (let i = 0; i < 6; i++) {
      if (await game((g) => g.inventory.count("lantern-box") > 0)) break;
      await game((g, farm) => farm.open("mailbox"));
      await sleepMs(900);
      if (
        await game((g) => g.mail.entry("lantern-box-letter").state === "taken")
      )
        await shot("letter-desktop");
      await key("Escape", 700);
    }
    expect(
      (await game((g) => g.inventory.count("lantern-box"))) === 1,
      "the box comes with the letter",
    );

    // Stand it in the farm house with the Use key.
    await game((g, farm) =>
      farm.select(g.inventory.save().findIndex((s) => s?.id === "lantern-box")),
    );
    let stood = false;
    for (let y = 28; y >= 25 && !stood; y--)
      for (let x = 32; x <= 40 && !stood; x++) {
        // A block body: what restart returns cannot be sent back from the page.
        await game(
          (g, farm, a) => {
            farm.scene.restart({
              map: "house",
              entry: "door",
              x: a[0],
              y: a[1],
            });
          },
          [x, y],
        );
        await sleepMs(900);
        await key("KeyW", 150);
        await game((g, farm) =>
          farm.select(
            g.inventory.save().findIndex((s) => s?.id === "lantern-box"),
          ),
        );
        await key("KeyC", 500);
        stood = await game((g) => g.furniture.has("lantern-box"));
      }
    expect(stood, "the box stands in the farm house");
    await sleepMs(800);
    await shot("home-desktop");
    expect(await open(), "Action at home opens the box");
    await press("The twelve lamps: start");
    await playing();
    await p.evaluate(() => window.lanternSkip());
    await until("a lamp at home", async () => (await box()).lamps === 1, 8000);
    await key("Escape");
    await press("Leave");
    expect(
      (await game((g) => g.lanternBox.standard?.lamps)) === 1,
      "the same progress is kept at home",
    );
    expect(
      (await game((g) => g.inventory.count("lantern-box"))) === 0,
      "playing does not lift the box",
    );

    await p.setViewportSize({ width: 800, height: 450 });
    await sleepMs(800);
    await open();
    await shot("menu-small");
    await press("The twelve lamps: go on");
    await playing();
    await shot("play-small");
  } finally {
    for (const e of errs) finding(`page error: ${e}`);
    await b.close();
  }
}

// ---- the tablet, by touch

async function tablet(name, viewport) {
  const {
    b,
    p: page,
    errs,
  } = await launch({
    fresh: true,
    profile: "touch",
    context: { ...TABLET, viewport },
  });
  p = page;
  try {
    await waitHooks(p);
    await toStage(p, "lantern-box");
    await waitHooks(p);
    await sleepMs(1500);
    await shot(`inn-${name}`);
    // Walk up to the box from below, as a player would, then the touch scheme's Action button.
    await p.evaluate(() => window.farmWalk(21, 18));
    await sleepMs(2000);
    await p.evaluate(() => window.farmWalk(21, 16));
    await sleepMs(2000);
    // The farm draws its buttons with its own UI camera, so their places are screen places.
    const action = await game((g, farm) => {
      const t = farm.children.list.find((o) => o.text === "Action");
      return t && { x: t.x, y: t.y };
    });
    await p.touchscreen.tap(action.x, action.y);
    await sleepMs(1200);
    expect(
      await active("lantern-box"),
      `${name}: the Action button opens the box`,
    );
    await shot(`menu-${name}`);
    await press("The twelve lamps: start", true);
    await playing();
    await p.touchscreen.tap(viewport.width / 2, viewport.height / 2);
    await sleepMs(120);
    expect((await box()).y > 0.3, `${name}: a tap jumps`);
    await shot(`play-${name}`);
    await press("Pause", true);
    expect((await box()).page === "paused", `${name}: Pause pauses`);
    await shot(`paused-${name}`, false);
    await press("Go on", true);
    // The tablet's back button does what Esc does.
    await p.evaluate(() => window.elderBack());
    await sleepMs(300);
    expect((await box()).page === "paused", `${name}: back pauses`);
    await press("Leave", true);
    expect(!(await active("lantern-box")), `${name}: Leave closes it`);
  } finally {
    for (const e of errs) finding(`page error: ${e}`);
    await b.close();
  }
}

// ---- a finger on the box itself, in every scheme that walks by tap

async function tapping(scheme) {
  const {
    b,
    p: page,
    errs,
  } = await launch({
    fresh: true,
    profile: "touch",
    scheme,
    context: { ...TABLET },
  });
  p = page;
  // Some steps off the box, with it on the screen.
  let home = [];
  const stand = async (map) => {
    const [x, y] = map === "inn" ? [21, 19] : (home ?? []);
    await game(
      (g, farm, a) => {
        farm.scene.restart({ map: a[0], entry: "door", x: a[1], y: a[2] });
      },
      [map, x, y],
    );
    await sleepMs(1200);
  };
  const boxImage = () =>
    game((g, farm) => {
      const i = farm.sprites.find((o) =>
        /^lantern-box-\d$/.test(o.texture?.key),
      );
      if (!i) return null;
      const c = farm.cameras.main;
      const at = (x, y) => ({
        x: (x - c.worldView.x) * c.zoom + c.x,
        y: (y - c.worldView.y) * c.zoom + c.y,
      });
      const tag = farm.labelTags.find(
        (t) => t.o.visible && t.o.text === "Lantern box",
      );
      const t = tag?.o.getBounds();
      return {
        tile: { x: i.x, y: i.y },
        cabinet: at(i.x, i.y - 16),
        screen: at(i.x - 4, i.y - 24),
        tag: t && at(t.centerX, t.centerY),
      };
    });
  // The camera follows the farmer, so the box is looked up again for each tap.
  const tapOpens = async (map, spot) => {
    await stand(map);
    const at = (await boxImage())?.[spot];
    if (!at) return finding(`${scheme} ${map}: no ${spot} to tap`);
    await p.touchscreen.tap(at.x, at.y);
    if (
      await until(
        `${scheme} ${map}: a tap on the ${spot}`,
        () => active("lantern-box"),
        9000,
      )
    ) {
      log("ok:", `${scheme} ${map}: a tap on the ${spot} opens the box`);
      await press("Leave", true);
    }
  };
  try {
    await waitHooks(p);
    await toStage(p, "lantern-box");
    await waitHooks(p);
    await sleepMs(1500);
    for (const spot of ["cabinet", "screen", "tag"])
      await tapOpens("inn", spot);
    await stand("house");
    // To the right of the screen: with a shown joystick, a finger on the left half is the stick's, for everything.
    // The box two tiles wide, on open floor with room below to stand: then walk to it from there.
    home = await game((g, farm) => {
      const open = (x, y) =>
        !farm.walkBlocked(x, y) && !g.furniture.at("house", x, y);
      for (let x = 42; x >= 30; x--)
        for (let y = 34; y >= 31; y--) {
          const room = [0, 1, 2, 3].every((d) =>
            [x, x + 1].every((c) => open(c, y + d)),
          );
          if (room && g.furniture.add("house", x, y, "lantern-box"))
            return [x, y + 3];
        }
      return null;
    });
    expect(!!home, `${scheme}: the box stands in the farm house`);
    for (const spot of ["cabinet", "screen"]) await tapOpens("house", spot);
  } finally {
    for (const e of errs) finding(`page error: ${e}`);
    await b.close();
  }
}

await desktop();
for (const scheme of [
  "tapAuto",
  "tapAim",
  "tapStickButtons",
  "tapStickButtonsWeapon",
  "tapStickWeaponButtons",
  "tapStick",
])
  await tapping(scheme);
await tablet("tablet", TABLET.viewport);
await tablet("tablet-small", { width: 960, height: 600 });
log(findings.length ? `${findings.length} findings` : "no findings");
for (const f of findings) log("  -", f);
process.exit(findings.length ? 1 : 0);
