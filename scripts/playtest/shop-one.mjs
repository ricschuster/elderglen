// One shop screen (note 153): the store, a furniture corner, two stalls, and the smithy's question and its
// three screens, by mouse and by touch.
//   node scripts/playtest/shop-one.mjs
// Buys, sells (click, shift click, the touch buttons, the hall's warning), hands a tool over, collects it and cracks
// a geode. Pictures go to art-source/build/review/shop-one-*.png. Exits 1 on a failed check or a page error.
import fs from "node:fs";
import { launch, sleepMs, waitHooks } from "./lib.mjs";

const REVIEW = "art-source/build/review";
fs.mkdirSync(REVIEW, { recursive: true });
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

async function run(touch) {
  const { b, p, errs } = await launch({
    fresh: true,
    profile: touch ? "touch" : "desktop",
    context: { viewport: { width: 960, height: 540 }, hasTouch: touch },
  });
  const ev = (f, a) => p.evaluate(f, a);
  const active = (key) =>
    ev((k) => window.__game?.scene.isActive(k) ?? false, key);
  const open = async (key, data) => {
    await ev(
      ([k, d]) => window.__game.scene.getScene("farm").open(k, d),
      [key, data],
    );
    for (let i = 0; i < 20 && !(await active(key)); i++) await sleepMs(200);
    await sleepMs(500);
    const on = await active(key);
    check(on, `${key} ${data?.stock ?? ""} is open`);
    if (!on)
      throw new Error(
        `up: ${await ev(() => window.__game.scene.getScenes(true).map((s) => s.scene.key))}; ${errs}`,
      );
  };
  const shot = async (name) => {
    await sleepMs(700);
    await p.screenshot({ path: `${REVIEW}/shop-one-${name}.png` });
  };
  const state = (ids = []) =>
    ev((ids) => {
      const g = window.__game.registry.get("state");
      return {
        money: g.money,
        n: Object.fromEntries(ids.map((i) => [i, g.inventory.count(i)])),
        order: g.toolOrder ?? null,
        axe: g.toolTiers.axe,
      };
    }, ids);
  const said = (key) =>
    ev((k) => window.__game.scene.getScene(k).message.text, key);
  /** Every text of a screen that runs out of the panel or into its neighbours on the row. */
  const spills = (key) =>
    ev((k) => {
      const s = window.__game.scene.getScene(k);
      const t = s.children.list
        .filter((o) => o.type === "Text" && o.visible && o.text)
        .map((o) => ({ t: o.text, b: o.getBounds() }));
      const out = t
        .filter(({ b }) => b.x < 36 || b.right > 924 || b.bottom > 522)
        .map(({ t }) => t);
      for (const [i, a] of t.entries())
        for (const c of t.slice(i + 1)) {
          const w = Math.min(a.b.right, c.b.right) - Math.max(a.b.x, c.b.x);
          const h = Math.min(a.b.bottom, c.b.bottom) - Math.max(a.b.y, c.b.y);
          if (w > 2 && h > 8) out.push(`${a.t} / ${c.t}`);
        }
      return out;
    }, key);
  const clean = async (key, what) => {
    const s = await spills(key);
    check(s.length === 0, `${what}: no text spills ${s.join(" | ")}`);
  };
  /** Press a point given in menu units (the window is the menu box). */
  const press = async (x, y, shift = false) => {
    if (shift) await p.keyboard.down("Shift");
    if (touch) await p.touchscreen.tap(x, y);
    else await p.mouse.click(x, y);
    if (shift) await p.keyboard.up("Shift");
    await sleepMs(350);
  };
  const row = (i) => [450, 78 + 52 * i + 24];
  const slotOf = (id) =>
    ev((id) => {
      const s = window.__game.registry.get("state").inventory.save();
      const i = s.findIndex((x) => x?.id === id);
      return [44 + (i % 12) * 50 + 24, 326 + Math.floor(i / 12) * 50 + 24];
    }, id);
  const button = async (key, words) => {
    const at = await ev(
      ([k, w]) => {
        const t = window.__game.scene
          .getScene(k)
          .children.list.find(
            (o) => o.type === "Text" && o.visible && o.text.endsWith(w),
          );
        return t ? [t.getCenter().x, t.getCenter().y] : null;
      },
      [key, words],
    );
    check(!!at, `button ${words}`);
    if (at) await press(...at);
  };
  const close = async (key) => {
    await button(key, "Close");
    check(!(await active(key)), `${key} closes`);
  };

  try {
    await waitHooks(p);
    for (let i = 0; i < 40 && !(await active("farm")); i++) {
      await p.keyboard.press("Enter");
      await sleepMs(300);
    }
    await ev(() => {
      const g = window.__game.registry.get("state");
      g.inventory.grow(36);
      window.farmMoney(99999);
      for (const id of ["odette", "bramwell", "dunmar", "rundahl"])
        g.friendship.meet(id);
      for (const [id, n] of Object.entries({
        parsnip: 12,
        "copper-ore": 9,
        "copper-bar": 7,
        "omni-geode": 3,
        geode: 4,
        sap: 5,
      }))
        window.farmGive(id, n);
    });

    // A good the hall still wants, by the game's own rule; the mark shows once the hall's list has been seen.
    const wants = await ev(async () => {
      const { hallWants } = await import("/src/core/hallwants.ts");
      const g = window.__game.registry.get("state");
      g.guide.visit("hall");
      const id = [
        "parsnip",
        "dandelion",
        "daffodil",
        "leek",
        "potato",
        "cauliflower",
        "wood",
        "stone",
      ].find((i) => hallWants(g, i));
      if (id) window.farmGive(id, 12);
      return id;
    });
    check(!!wants, `the hall wants ${wants}`);

    const pre = touch ? "touch-" : "";
    await open("shop");
    let was = await state(["parsnip-seed", wants]);
    await press(...row(0));
    let now = await state(["parsnip-seed", wants]);
    check(
      now.n["parsnip-seed"] === was.n["parsnip-seed"] + 1 &&
        now.money < was.money,
      `store: a press on a row buys one (${await said("shop")})`,
    );
    was = now;
    await button("shop", "x5");
    now = await state(["parsnip-seed", wants]);
    check(
      now.n["parsnip-seed"] === was.n["parsnip-seed"] + 5,
      "store: x5 buys five",
    );
    was = now;
    const wanted = await ev(
      () =>
        window.__game.scene
          .getScene("shop")
          .pack.cells.filter((c) => c.mark.visible).length,
    );
    check(wanted > 0, `store: the hall mark stands on ${wanted} slots`);
    await press(...(await slotOf(wants)), !touch);
    if (!touch) {
      now = await state([wants]);
      check(now.n[wants] === was.n[wants] - 1, "store: shift click sells 1");
      await press(...(await slotOf(wants)));
      check(
        /village hall wants/.test(await said("shop")),
        "store: the hall's warning",
      );
      await press(...(await slotOf(wants)));
      now = await state([wants]);
      check(now.n[wants] === 0, "store: a second click sells the rest");
    } else {
      await shot("touch-store");
      await clean("shop", "store by touch");
      await button("shop", "Sell 1");
      now = await state([wants]);
      check(now.n[wants] === was.n[wants] - 1, "store: Sell 1");
      await button("shop", "Sell all");
      await button("shop", "Sell all");
      now = await state([wants]);
      check(now.n[wants] === 0, "store: Sell all, asked twice");
    }
    if (!touch) await shot("store");
    await clean("shop", "store");
    await close("shop");

    // The road trader comes on Wednesdays.
    await ev(() => (window.__game.registry.get("state").day.clock.day = 3));
    if (!touch)
      for (const [stock, name] of [
        ["furn-dwarf", "furniture"],
        ["furn-human"],
        ["furn-elf"],
        ["furn-wizard"],
        ["trader", "stall"],
        ["rain", "stall-rain"],
        ["herb"],
        ["fisher", "unmet"],
        ["pin"],
        ["hermit"],
      ]) {
        await open("shop", { stock });
        await clean("shop", stock);
        // Poor, so that every row says what is short.
        await ev(() => {
          const g = window.__game.registry.get("state");
          window.__keep = g.money;
          g.money = 3;
          window.__game.scene.getScene("shop").refresh();
        });
        await clean("shop", `${stock}, poor`);
        await ev(() => {
          const g = window.__game.registry.get("state");
          g.money = window.__keep;
          window.__game.scene.getScene("shop").refresh();
        });
        if (name) await shot(name);
        await close("shop");
      }

    await open("smithy");
    await shot(`${pre}smithy-ask`);
    await clean("smithy", "the smithy's question");
    await button("smithy", "Shop");
    was = await state(["copper-ore", "coal"]);
    await press(...row(0));
    now = await state(["copper-ore", "coal"]);
    check(
      now.n["copper-ore"] === was.n["copper-ore"] + 1 && now.money < was.money,
      `smithy: ore is bought (${await said("smithy")})`,
    );
    if (!touch) {
      await press(...(await slotOf("copper-ore")));
      await press(...(await slotOf("copper-ore")));
      now = await state(["copper-ore"]);
      check(
        now.n["copper-ore"] === 0,
        `smithy: ore is sold (${await said("smithy")})`,
      );
    }
    await shot(`${pre}smithy-shop`);
    await clean("smithy", "smithy shop");
    await close("smithy");

    await open("smithy");
    await button("smithy", "Crack geodes");
    was = await state(["geode"]);
    await press(...row(0));
    now = await state(["geode"]);
    check(
      now.n.geode === was.n.geode - 1 && now.money < was.money,
      `smithy: a geode is cracked (${await said("smithy")})`,
    );
    await shot(`${pre}smithy-geodes`);
    await clean("smithy", "smithy geodes");
    await close("smithy");

    await open("smithy");
    if (touch) await button("smithy", "Upgrade tools");
    else {
      await p.keyboard.press("ArrowDown");
      await sleepMs(100);
      await p.keyboard.press("Enter");
      await sleepMs(400);
    }
    await ev(() => {
      const g = window.__game.registry.get("state");
      Object.assign(g.toolTiers, { hoe: 4, can: 3, pickaxe: 2 });
      g.money = 2100;
      window.__game.scene.getScene("smithy").refresh();
    });
    await shot(`${pre}smithy-upgrade`);
    await clean("smithy", "smithy upgrades");
    await press(...row(3));
    now = await state(["copper-bar"]);
    check(
      now.order?.tool === "axe" && now.n["copper-bar"] === 2,
      `smithy: the axe is handed over (${await said("smithy")})`,
    );
    check(now.money === 100, `smithy: it cost 2000g (${now.money} left)`);
    await clean("smithy", "smithy, a tool away");
    await close("smithy");
    await ev(() => {
      window.__game.registry.get("state").toolOrder.readyDay = 1;
    });
    await open("smithy");
    if (!touch) await shot("smithy-ready");
    if (touch) await button("smithy", "Collect your axe");
    else {
      await p.keyboard.press("Digit1");
      await sleepMs(500);
    }
    now = await state();
    check(
      now.axe === 1 && now.order === null,
      `smithy: the axe is collected first (${await said("smithy")})`,
    );
    await close("smithy");
    if (!touch) {
      await open("smithy");
      await p.keyboard.press("Escape");
      await sleepMs(400);
      check(
        !(await active("smithy")) && (await active("farm")),
        "smithy: Esc leaves the question",
      );
    }
  } finally {
    await b.close();
  }
  for (const e of errs) check(false, `page: ${e}`);
}

for (const touch of [false, true]) {
  console.log(touch ? "-- touch" : "-- mouse and keys");
  await run(touch);
}
console.log(bad ? `${bad} failed` : "all ok");
process.exit(bad ? 1 : 0);
