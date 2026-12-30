// The home mirror (note 158): open it by key and by tap, step the style, pick colours, Cancel and Done.
//   BASE_URL=http://localhost:5233/ node scripts/playtest/mirror.mjs
// Writes mirror-room.png, mirror-panel-desktop.png and mirror-panel-tablet.png to art-source/build/review/.
import fs from "node:fs";
import {
  clickText,
  finding,
  findings,
  launch,
  log,
  sleepMs,
  TABLET,
} from "./lib.mjs";

const REVIEW = new URL("../../art-source/build/review/", import.meta.url)
  .pathname;
fs.mkdirSync(REVIEW, { recursive: true });
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);

async function run(tablet) {
  const { b, p } = await launch({
    fresh: true,
    profile: tablet ? "touch" : "desktop",
    scheme: "tapAuto",
    context: tablet ? TABLET : { viewport: { width: 1280, height: 720 } },
  });
  const errs = [];
  p.on("pageerror", (e) => errs.push(String(e)));
  const active = (key) =>
    p.evaluate((k) => window.__game.scene.isActive(k), key);
  const until = (key) =>
    p.waitForFunction((k) => window.__game.scene.isActive(k), key, {
      timeout: 30000,
    });
  const farm = (fn, arg) => p.evaluate(fn, arg);
  const look = () =>
    farm(() => {
      const l = window.__game.scene.getScene("farm").state.look;
      return { hair: l.hair, style: l.hairStyle, eyes: l.eyes };
    });
  const draft = () => farm(() => window.__game.scene.getScene("mirror").draft);
  /** A screen point in a scene's own units, to the page. */
  const at = (key, x, y) =>
    farm(
      ([key, x, y]) => {
        const c = window.__game.scene.getScene(key).cameras.main;
        const r = window.__game.canvas.getBoundingClientRect();
        const k = r.width / window.__game.scale.width;
        return {
          x:
            r.x +
            k * (c.x + c.width / 2 + (x - c.scrollX - c.width / 2) * c.zoom),
          y:
            r.y +
            k * (c.y + c.height / 2 + (y - c.scrollY - c.height / 2) * c.zoom),
        };
      },
      [key, x, y],
    );
  const press = async (x, y) => {
    const q = await at("mirror", x, y);
    if (tablet) await p.touchscreen.tap(q.x, q.y);
    else await p.mouse.click(q.x, q.y);
    await sleepMs(250);
  };
  try {
    for (let i = 0; i < 60 && !(await active("farm")); i++) {
      await p.keyboard.press("Enter");
      await sleepMs(400);
    }
    await until("farm");
    await sleepMs(800);
    await farm(() => window.farmState({ map: "house", minutes: 600 }));
    await sleepMs(1500);
    const m = await farm(() =>
      window.__game.scene
        .getScene("farm")
        .state.furniture.all("home-mirror")
        .map((q) => ({ x: q.x, y: q.y }))
        .at(0),
    );
    check("the mirror hangs in the house", !!m, JSON.stringify(m));
    const tag = tablet ? "tablet" : "desktop";
    // Stand beside it for the picture, so it is not hidden.
    await farm(({ x, y }) => window.farmWalk(x + 1, y + 1), m);
    await sleepMs(3500);
    await farm(() => window.farmFace("down"));
    await sleepMs(600);
    await p.screenshot({
      path: `${REVIEW}mirror-room${tablet ? "-tablet" : ""}.png`,
    });
    if (!tablet) {
      await farm(({ x, y }) => window.farmWalk(x, y + 1), m);
      await sleepMs(2000);
      await farm(() => window.farmFace("up"));
      await sleepMs(600);
    }
    const before = await look();
    const open = async () => {
      if (tablet) {
        const q = await at("farm", (m.x + 0.5) * 16, (m.y + 0.5) * 16);
        await p.touchscreen.tap(q.x, q.y);
      } else await p.keyboard.press("KeyX");
      await until("mirror");
      await sleepMs(600);
    };
    await open();
    await press(868, 162); // >
    check("the style steps", (await draft()).hairStyle !== before.style);
    check("the farm keeps the old one", (await look()).style === before.style);
    await press(756, 250); // Change colour, hair
    await press(160 + 9 * 56 + 24, 480); // a ready colour
    check("a ready colour is taken", (await draft()).hair !== before.hair);
    await p.screenshot({ path: `${REVIEW}mirror-panel-${tag}.png` });
    await press(832, 480); // Done in the picker
    await p.screenshot({ path: `${REVIEW}mirror-panel-${tag}-closed.png` });
    await p.keyboard.press("Escape");
    await sleepMs(600);
    check("Escape closes", !(await active("mirror")));
    check(
      "and keeps the old look",
      JSON.stringify(await look()) === JSON.stringify(before),
    );
    await open();
    await press(868, 162);
    await press(756, 328); // eyes
    await press(160 + 2 * 56 + 24, 480);
    await press(832, 480);
    const want = await draft();
    await press(836, 472); // Done
    await sleepMs(600);
    const got = await look();
    check(
      "Done keeps the new look",
      got.style === want.hairStyle && got.eyes === want.eyes,
      JSON.stringify(got),
    );
    await p.screenshot({ path: `${REVIEW}mirror-after-${tag}.png` });
    if (tablet) {
      // The new game screen's picker, which the mirror shares.
      await farm(() => {
        const g = window.__game;
        g.scene.stop("farm");
        g.scene.start("creator", {});
      });
      await until("creator");
      await sleepMs(1500);
      const q = await at("creator", 600, 55 + 5 * 27);
      await p.touchscreen.tap(q.x, q.y);
      await sleepMs(600);
      await p.screenshot({ path: `${REVIEW}mirror-creator-picker.png` });
    }
    check("no page errors", errs.length === 0, errs.join("; "));
  } finally {
    await b.close();
  }
}

await run(false);
await run(true);
log(`findings: ${findings.length}`);
process.exit(findings.length ? 1 : 0);
