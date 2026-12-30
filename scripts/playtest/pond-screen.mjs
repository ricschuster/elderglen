// The fish pond's screen in icons (note 93): a stocked pond, the fish asking, goods waiting, empty, being dug,
// and a full pond by touch. The Empty button by key and by finger.
//   STILL=1 node scripts/playtest/pond-screen.mjs
// Pictures: art-source/build/review/pond-screen-*.png. Exits 1 on a failed check or a page error.
import fs from "node:fs";
import { Bot, launch, sleepMs, TABLET, toStage, waitHooks } from "./lib.mjs";

const REVIEW = "art-source/build/review";
fs.mkdirSync(REVIEW, { recursive: true });
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};
const full = {
  building: 0,
  species: "carp",
  count: 7,
  capLevel: 3,
  quest: { item: "copper-ore", need: 3, given: 1 },
  out: { item: "carp-roe", count: 2 },
};

async function run(touch) {
  const { b, p, errs } = await launch({
    fresh: true,
    profile: touch ? "touch" : "desktop",
    context: touch ? TABLET : { viewport: { width: 960, height: 540 } },
  });
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  const texts = () =>
    p.evaluate(() =>
      window.__game.scene
        .getScene("pond")
        .children.list.filter((o) => o.type === "Text")
        .map((o) => o.text),
    );
  const count = () =>
    p.evaluate(
      () =>
        window.__game.scene.getScene("farm").state.placed.get("farm", 50, 18)
          .state?.count ?? 0,
    );
  /** Open the screen on the pond, in `state` when given, and picture it. */
  const show = async (name, state) => {
    await bot.dismissModals();
    await p.evaluate((state) => {
      const f = window.__game.scene.getScene("farm");
      if (window.__game.scene.isActive("pond")) {
        window.__game.scene.stop("pond");
        f.scene.resume();
      }
      if (state) f.state.placed.get("farm", 50, 18).state = state;
      f.scene.pause();
      f.scene.launch("pond", { x: 50, y: 18 });
    }, state);
    await sleepMs(900);
    await p.screenshot({ path: `${REVIEW}/pond-screen-${name}.png` });
    return (await texts()).join(" | ");
  };
  try {
    await waitHooks(p);
    for (let i = 0; i < 40; i++) {
      if (await p.evaluate(() => window.__game.scene.isActive("farm"))) break;
      await p.keyboard.press("Enter");
      await sleepMs(300);
    }
    if (touch) {
      await toStage(p, "farm-pond-stocked");
      let t = await show("touch", full);
      check(t.includes("7 of 10 fish"), `touch, a full pond: ${t}`);
      const at = await p.evaluate(() => {
        const s = window.__game.scene.getScene("pond");
        const c = s.cameras.main;
        const m = s.children.list
          .find((o) => o.type === "Text" && o.text === "Empty")
          .getCenter();
        const r = window.__game.canvas.getBoundingClientRect();
        const k = r.width / window.__game.scale.width;
        return {
          x:
            r.x +
            k * (c.x + c.width / 2 + (m.x - c.scrollX - c.width / 2) * c.zoom),
          y:
            r.y +
            k *
              (c.y + c.height / 2 + (m.y - c.scrollY - c.height / 2) * c.zoom),
        };
      });
      await p.touchscreen.tap(at.x, at.y);
      await sleepMs(600);
      check((await count()) === 0, "a tap on Empty empties the pond");
    } else {
      await toStage(p, "farm-pond-stocked");
      let t = await show("fish");
      check(t.includes("2 of 3 fish"), `fish: ${t}`);
      await toStage(p, "farm-pond-quest");
      t = await show("ask");
      check(
        t.includes("0 of 3 given") && t.includes("The fish want"),
        `ask: ${t}`,
      );
      await toStage(p, "farm-pond-product");
      t = await show("goods");
      check(t.includes("Ready to take"), `goods: ${t}`);
      t = await show("both", full);
      check(t.includes("1 of 3 given"), `ask and goods: ${t}`);
      t = await show("empty", { building: 0, count: 0, capLevel: 0 });
      check(t.includes("No fish yet"), `empty: ${t}`);
      t = await show("digging", { building: 2, count: 0, capLevel: 0 });
      check(t.includes("2 days"), `digging: ${t}`);
      await show("enter", full);
      await p.keyboard.press("Enter");
      await sleepMs(600);
      t = (await texts()).join(" | ");
      check(
        (await count()) === 0 && t.includes("in your pack"),
        `Enter empties the pond and the screen redraws: ${t}`,
      );
      await p.keyboard.press("Escape");
      await sleepMs(400);
      check(
        !(await p.evaluate(() => window.__game.scene.isActive("pond"))),
        "Esc closes",
      );
      fs.rmSync(`${REVIEW}/pond-screen-enter.png`);
    }
    check(errs.length === 0, `no page error ${errs.slice(0, 3).join(" | ")}`);
  } finally {
    await b.close();
  }
}

await run(false);
await run(true);
process.exit(bad ? 1 : 0);
