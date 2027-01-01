// The Runaway Cart's box (note 171): open it in the inn by key and by click, every menu, a real
// jump by key, mouse and touch, pause, leave on the ground and go on, crash to the end, win by
// Debug's short cut (the first win with its prize, a later one, the Endless Line from there, the
// Won mark; the prize as art-source/build/review/cart-won.gif), save and load, the letter next morning, play the box at home, and a tablet.
// `desktop` or `tablet` runs one part; with neither, both run side by side. Runs its own server unless BASE_URL is given, so that file writes by
// others do not reload the page. Shots go to art-source/build/review/cart-menu-*.png.
//   node scripts/playtest/runaway-cart.mjs
import { execFileSync, spawn } from "node:child_process";
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";

// With no part named, the desktop and the tablet run side by side, one browser each.
const PART = process.argv[2];
if (!PART) {
  const me = fileURLToPath(import.meta.url);
  const codes = await Promise.all(
    ["desktop", "tablet"].map(
      (part) =>
        new Promise((done) =>
          spawn(process.execPath, [me, part], { stdio: "inherit" }).on(
            "exit",
            done,
          ),
        ),
    ),
  );
  process.exit(codes.every((c) => c === 0) ? 0 : 1);
}

const server = process.env.BASE_URL
  ? null
  : await createServer({
      server: { port: 5188, hmr: false, watch: null },
      logLevel: "error",
    });
if (server) {
  await server.listen();
  process.env.BASE_URL = server.resolvedUrls.local[0];
}
const { TABLET, finding, findings, launch, log, sleepMs, toStage, waitHooks } =
  await import("./lib.mjs");

const REVIEW = new URL("../../art-source/build/review/", import.meta.url)
  .pathname;
fs.mkdirSync(REVIEW, { recursive: true });
let p;

const shot = (name) => p.screenshot({ path: `${REVIEW}cart-menu-${name}.png` });
const box = () => p.evaluate(() => window.cartState?.());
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
async function until(what, test, ms = 30000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await test()) return true;
    await sleepMs(100);
  }
  finding(`timed out: ${what} (${JSON.stringify(await box())})`);
  return false;
}
const onPage = (page, ms) =>
  until(`page ${page}`, async () => (await box())?.page === page, ms);
const grounded = () =>
  until("on the ground", async () => (await box()).grounded, 8000);

/** Where the button whose words start so is on the screen. */
const where = (words) =>
  p.evaluate((words) => {
    const sc = window.__game.scene.getScene("cart-box");
    const c = sc.cameras.main;
    const o = sc.children.list.find(
      (o) => o.type === "Text" && o.visible && o.text.startsWith(words),
    );
    if (!o) return null;
    const m = o.getCenter();
    return {
      x: c.x + c.width / 2 + (m.x - c.scrollX - c.width / 2) * c.zoom,
      y: c.y + c.height / 2 + (m.y - c.scrollY - c.height / 2) * c.zoom,
    };
  }, words);
async function press(words, touch = false) {
  await sleepMs(700); // a card takes no press at once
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
/** Whether the cart leaves the ground within a short moment. */
async function jumped(act) {
  await grounded();
  await act();
  for (let i = 0; i < 6; i++) {
    if (!(await box()).grounded) return true;
    await sleepMs(30);
  }
  return false;
}
const noJumpYet = async (what) => {
  await sleepMs(60);
  const s = await box();
  expect(s.page === "game" && s.grounded, what);
};

/** The test player of the other cart playtest presses, and the clock runs fast. */
const drive = (clock) =>
  p.evaluate(async (clock) => {
    const { solve } = await import("/tests/runawayCartBot.ts");
    const content = (await import("/src/content/runaway-cart.json")).default;
    const { ride } = window.cartDrive({});
    let jumps = null;
    let next = 0;
    let release = 0;
    let steps = 0;
    let last = -1;
    const pilot = (cart) => {
      if (!jumps || cart.time < last) {
        const post = cart.post;
        const world = { ride, tuning: content.tuning, easy: false, post };
        jumps =
          solve({ ...world, bells: "ring" }).jumps ?? solve(world).jumps ?? [];
        next = 0;
        release = 0;
      }
      last = cart.time;
      const j = jumps[next];
      const down = !!j && cart.x >= j.x - 1e-9;
      if (down) {
        release = steps + j.hold;
        next++;
      }
      return { held: steps++ < release, pressed: down };
    };
    window.cartDrive({ pilot, clock, cannotLose: true });
  }, clock);

async function openInInn() {
  await key("KeyW", 300);
  const words = await game((g, farm) => farm.actionPrompt()?.words);
  expect(words === "Play The Runaway Cart", `the prompt names it (${words})`);
  await key("KeyX", 800);
  return onPage("title");
}
/** Whether words that start so are on the screen. */
const shows = async (words) => !!(await where(words));
/** Where the cabinet in the inn is on the screen. */
const cabinetAt = () =>
  game((g, farm) => {
    const i = farm.sprites.find((o) => /^cart-box-\d$/.test(o.texture?.key));
    if (!i) return null;
    const c = farm.cameras.main;
    return {
      x: (i.x - c.worldView.x) * c.zoom + c.x,
      y: (i.y - 16 - c.worldView.y) * c.zoom + c.y,
    };
  });
/** The endless line's card before the start, and back. */
async function lineCard(name, touch = false) {
  await press("The Endless Line", touch);
  await onPage("intro");
  expect(
    (await shows("One life. A point a tile, 5 a carrot, 50 a pie.")) &&
      (await shows("Rundahl")) &&
      (await shows("You")),
    "the endless card says what counts and shows the board",
  );
  await shot(`line-${name}`);
  await press("Back to the title", touch);
  await onPage("title");
}
const toInn = async () => {
  await game((g, farm) => {
    farm.scene.restart({ map: "inn", entry: "door", x: 16, y: 16 });
  });
  await sleepMs(1200);
};

const PRIZE = "This cart box is yours.";
/** The last ride to the hay, from the title, and the prize given time to come to life. */
async function win(touch = false) {
  await p.evaluate(async () => {
    const { newCartSave } = await import("/src/core/cartgame.ts");
    const sc = window.__game.scene.getScene("cart-box");
    sc.box.standard = { ...newCartSave(false), ride: 5 };
    sc.show("title");
  });
  await press("Go on:", touch);
  await press("Go", touch);
  await drive(12);
  await onPage("won", 60000);
  await p.evaluate(() => window.cartDrive({ clock: 1 }));
  await sleepMs(3500);
}
/** On the card of a first win, then the Won mark, a later win and the Endless Line from it. */
async function afterFirstWin(name, touch = false) {
  expect(
    (await shows(PRIZE)) && (await shows("The Endless Line")),
    `${name}: the first win gives the prize and offers the Endless Line`,
  );
  await shot(`won-${name}`);
  await press("Back to the title", touch);
  expect(await shows("Won"), `${name}: the title is marked Won`);
  await shot(`title-won-${name}`);
  await win(touch);
  expect(
    !(await shows(PRIZE)) && (await shows("The goat would do it all again.")),
    `${name}: a later win has no prize`,
  );
  await shot(`won-again-${name}`);
  await press("The Endless Line", touch);
  await onPage("intro");
  expect(
    await shows("One life."),
    `${name}: the won card starts the Endless Line`,
  );
  await press("Back to the title", touch);
  await onPage("title");
}
/** The prize coming to life as a GIF, its time set by hand so every step is seen. */
async function film() {
  const dir = fs.mkdtempSync(`${REVIEW}cart-won-`);
  const step = 100;
  try {
    await p.evaluate(() => {
      const sc = window.__game.scene.getScene("cart-box");
      window.__prize = sc.prize;
      sc.prize = undefined;
    });
    const times = [];
    for (let ms = 0; ms <= 4500; ms += step) {
      await p.evaluate((ms) => window.__prize(ms), ms);
      await sleepMs(50);
      times.push(ms);
      await p.screenshot({
        path: `${dir}/${String(times.length).padStart(3, "0")}.png`,
        clip: { x: 260, y: 80, width: 760, height: 480 },
      });
    }
    await p.evaluate(() => {
      window.__game.scene.getScene("cart-box").prize = window.__prize;
    });
    execFileSync("python3", [
      "-I",
      "-c",
      `import sys,glob,json
from PIL import Image
f=[Image.open(n).convert("RGB") for n in sorted(glob.glob(sys.argv[1]+"/*.png"))]
t=json.loads(sys.argv[3])
d=[b-a for a,b in zip(t,t[1:])]+[1200]
f[0].save(sys.argv[2],save_all=True,append_images=f[1:],duration=d,loop=0)`,
      dir,
      `${REVIEW}cart-won.gif`,
      JSON.stringify(times),
    ]);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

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
    await sleepMs(1000);
    await toInn();
    expect(await openInInn(), "Action by key in the inn opens the box");
    const minutes = await game((g) => g.day.clock.minutes);
    await sleepMs(500);
    await shot("title-desktop");
    expect(await shows("Korvi built this box."), "the first visit names Korvi");
    await lineCard("desktop");
    await press("How to play");
    await shot("howto-desktop");
    await key("Escape");
    expect((await box()).page === "title", "Esc goes back to the title");
    await press("Easier setting");
    expect((await box()).easy, "the easier setting goes on");
    await press("Easier setting");

    await press("New run");
    await onPage("intro");
    await shot("ride-desktop");
    await press("Go");
    await noJumpYet("the click on Go does not jump");
    // The checks below take their time: a gap on the way must not cost the kept lives.
    await p.evaluate(() => window.cartDrive({ cannotLose: true }));
    expect(await jumped(() => key("Space", 10)), "Space jumps");
    expect(
      await jumped(async () => {
        await p.mouse.move(400, 400);
        await p.mouse.down();
      }),
      "a mouse press jumps",
    );
    await p.mouse.up();
    await grounded();
    await key("Escape");
    const x = (await box()).x;
    await sleepMs(500);
    expect(
      (await box()).page === "paused" && (await box()).x === x,
      "Esc pauses and the cart stands still",
    );
    await shot("paused-desktop");
    expect(
      !(await shows("You are in the air.")),
      "paused on the ground, nothing is said of a crash",
    );
    await press("Go on");
    await grounded();
    await key("Space", 10);
    await key("Escape");
    expect(
      !(await box()).grounded && (await shows("You are in the air.")),
      "paused in the air, the card says leaving counts as a crash",
    );
    await shot("paused-air-desktop");
    await press("Go on");
    await grounded();
    await p.evaluate(() => window.__game.events.emit("blur"));
    await sleepMs(200);
    expect((await box()).page === "paused", "losing focus pauses");
    await press("Go on");

    // A gamepad jumps and its B goes back.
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
    const pad = (i) => p.evaluate((v) => (window.__pad = v), i);
    expect(await jumped(() => pad([0])), "a gamepad's A jumps");
    await pad([]);
    await grounded();
    await pad([1]);
    await onPage("paused");
    await pad([]);

    // Leave on the ground and come back to the same ride and lives.
    await press("Leave");
    expect(!(await active("cart-box")), "Leave closes the box");
    expect(
      (await game((g) => g.day.clock.minutes)) === minutes,
      "the clock stood still while playing alone",
    );
    const kept = await game((g) => g.cartBox.standard);
    expect(kept?.ride === 0 && kept.lives === 3, "the run is kept");
    await key("KeyX", 800);
    await onPage("title");
    await shot("title-kept-desktop");
    await press("New run");
    await shot("confirm-desktop");
    await press("Keep my run");
    await press("Go on:");
    await onPage("intro");
    await press("Go");
    expect((await box()).lives === 3, "the same ride and lives");

    // Nobody presses: three crashes end the run.
    await p.evaluate(() => window.cartDrive({ clock: 3 }));
    await onPage("over", 90000);
    await shot("over-desktop");
    expect((await box()).lives === 0, "no lives left shows 0");
    expect((await game((g) => g.cartBox.standard)) === null, "the run is gone");
    await pad([15]);
    await sleepMs(150);
    expect((await box()).focus === 1, "a gamepad's right moves on");
    await pad([]);
    await sleepMs(150);
    await pad([14]);
    await sleepMs(150);
    expect((await box()).focus === 0, "a gamepad's left moves back");
    await pad([]);
    await press("Back to the title");

    // A ride's tally, by a run that cannot be lost.
    await press("New run");
    await press("Go");
    await drive(3);
    await until(
      "the first signal post is named",
      async () => (await box()).message === "Signal post",
    );
    await shot("post-desktop");
    await drive(12);
    await onPage("tally", 60000);
    await shot("tally-desktop");
    await press("Next ride");
    await onPage("intro");
    await press("Back to the title");
    expect(
      (await game((g) => g.cartBox.standard?.ride)) === 1,
      "the next ride is the kept one",
    );

    // The last ride from Debug's setter, to the hay.
    await game((g) => {
      g.cartBox.standard = { ...g.cartBox.standard, ride: 5, post: -1 };
    });
    await press("Leave");
    await key("KeyX", 800);
    await onPage("title");
    await press("Go on:");
    await press("Go");
    await drive(12);
    await onPage("won", 60000);
    await p.evaluate(() => window.cartDrive({ clock: 1 }));
    await sleepMs(3500);
    expect(await game((g) => g.cartBox.won), "the win is kept");
    await film();
    await afterFirstWin("desktop");
    await press("Leave");

    // The mouse on the cabinet, after a practice run from Debug, which opens nothing again.
    await game((g, farm) => farm.open("cart-box", { ride: 2, easy: true }));
    await onPage("intro");
    expect(await shows("Easier setting"), "the ride card names the setting");
    await shot("ride-easy-desktop");
    await press("Back to the title");
    await press("Leave");
    const cab = await cabinetAt();
    if (!cab) return finding("no cabinet to click");
    await p.mouse.click(cab.x, cab.y);
    await onPage("title", 10000);
    await press("New run");
    await press("Go");
    await key("Escape");
    await press("Leave");
    expect(
      (await game((g) => g.cartBox.standard?.ride)) === 0,
      "after a practice run the inn's box keeps a run again",
    );

    // Save and load keep the box.
    const back = await p.evaluate(async () => {
      const s = await import("/src/core/save.ts");
      const g = window.__game.registry.get("state");
      return s.deserialize(s.serialize(g))?.cartBox;
    });
    expect(back?.won === true && back.seen, "save and load keep the box");

    // The night: the letter is in the mailbox in the morning.
    const day = await game((g) => g.day.clock.day);
    await game((g, farm) => {
      farm.scene.restart({ map: "house", entry: "door", x: 34, y: 27 });
    });
    await sleepMs(1200);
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
      await game((g) => g.mail.entry("cart-box-letter")?.state === "waiting"),
      "Korvi's letter waits the next morning",
    );

    // The box at home, won, is played and not lifted.
    let stood = false;
    for (let y = 28; y >= 25 && !stood; y--)
      for (let at = 32; at <= 40 && !stood; at++) {
        await game(
          (g, farm, a) => {
            farm.scene.restart({
              map: "house",
              entry: "door",
              x: a[0],
              y: a[1],
            });
          },
          [at, y],
        );
        await sleepMs(900);
        await key("KeyW", 150);
        stood = await game((g, farm) => {
          const { x, y } = farm.aimTile();
          return g.furniture.add("house", x, y, "cart-box");
        });
      }
    expect(stood, "the box stands in the farm house");
    await sleepMs(300);
    await key("KeyX", 800);
    expect(await onPage("title"), "Action at home opens the box");
    await key("Escape");
    expect(!(await active("cart-box")), "Esc on the title leaves");
    await p.setViewportSize({ width: 800, height: 450 });
    await sleepMs(800);
    await key("KeyX", 800);
    await onPage("title");
    await shot("title-small");
    await press("How to play");
    await shot("howto-small");
    await press("Back");
    await lineCard("small");
    await press("New run");
    // The run left in the inn asks first.
    // By key: the card's heading starts with the same words as the button.
    if ((await box()).page === "confirm") {
      await key("ArrowDown");
      await key("Enter");
    }
    await press("Go");
    await key("Escape");
    await press("Back to the title");
    await shot("title-kept-small");
    await press("The Endless Line");
    await press("Go");
    await p.evaluate(() => window.cartDrive({ clock: 4 }));
    await onPage("over", 90000);
    await shot("line-over-small");
    await press("Back to the title");
    await p.evaluate(() => {
      window.__game.scene.getScene("cart-box").box.won = false;
    });
    await win();
    await afterFirstWin("small");
  } finally {
    for (const e of errs) finding(`page error: ${e}`);
    await b.close();
  }
}

async function tablet() {
  const {
    b,
    p: page,
    errs,
  } = await launch({
    fresh: true,
    profile: "touch",
    scheme: "tapAuto",
    context: { ...TABLET },
  });
  p = page;
  const { width, height } = TABLET.viewport;
  try {
    await waitHooks(p);
    await toStage(p, "lantern-box");
    await waitHooks(p);
    await sleepMs(1000);
    await toInn();
    // A tap on the cabinet itself.
    const at = await cabinetAt();
    if (!at) return finding("no cabinet to tap");
    await p.touchscreen.tap(at.x, at.y);
    if (!(await onPage("title", 10000))) return;
    log("ok:", "a tap on the cabinet opens the box");
    await sleepMs(500);
    await shot("title-tablet");
    await lineCard("tablet", true);
    await press("How to play", true);
    await shot("howto-tablet");
    await p.evaluate(() => window.elderBack());
    await sleepMs(300);
    expect((await box()).page === "title", "back goes back to the title");
    await press("New run", true);
    await shot("ride-tablet");
    await press("Go", true);
    await noJumpYet("the tap on Go does not jump");
    expect(
      await jumped(() => p.touchscreen.tap(width / 2, height / 2)),
      "a tap jumps",
    );
    await grounded();
    await press("Pause", true);
    await shot("paused-tablet");
    await press("Go on", true);
    await p.setViewportSize({ width: height, height: width });
    await sleepMs(600);
    await shot("portrait-tablet");
    await p.setViewportSize({ width, height });
    await sleepMs(600);
    await p.evaluate(() => window.cartDrive({ clock: 3 }));
    await onPage("over", 90000);
    await shot("over-tablet");
    await press("Start again", true);
    await press("Go", true);
    await drive(12);
    await onPage("tally", 60000);
    await shot("tally-tablet");
    await press("Back to the title", true);
    await shot("title-kept-tablet");
    // Still the first visit: the last ride, set in the open box.
    await win(true);
    await afterFirstWin("tablet", true);
    expect(
      await shows("The goat has made it down."),
      "a win on the first visit changes the title's line",
    );
    await press("Leave", true);
    expect(!(await active("cart-box")), "Leave closes it");
  } finally {
    for (const e of errs) finding(`page error: ${e}`);
    await b.close();
  }
}

try {
  await (PART === "tablet" ? tablet() : desktop());
} finally {
  await server?.close();
}
log(findings.length ? `${findings.length} findings` : "no findings");
for (const f of findings) log("  -", f);
process.exit(findings.length ? 1 : 0);
