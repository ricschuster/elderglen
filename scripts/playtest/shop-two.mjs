// The shared shop screen at the forge hut, the trainer, the animal keeper and the backpack offer (note 153 S2),
// by mouse and by touch.
//   STILL=1 node scripts/playtest/shop-two.mjs
// Hands over the copper, buys and sells ore, buys a weapon, works a ring, takes a weapon from the trainer, buys
// hay and an animal (named first), and buys the backpack. Pictures go to art-source/build/review/shop-two-*.png.
// Exits 1 on a failed check or a page error.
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
    await p.screenshot({ path: `${REVIEW}/shop-two-${name}.png` });
  };
  const count = (id) =>
    ev((i) => window.__game.registry.get("state").inventory.count(i), id);
  const money = () => ev(() => window.__game.registry.get("state").money);
  const g = (f, a) =>
    ev(
      ([src, arg]) =>
        new Function("g", "a", `return (${src})(g, a)`)(
          window.__game.registry.get("state"),
          arg,
        ),
      [f.toString(), a],
    );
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
            (o) => o.type === "Text" && o.visible && o.text.includes(w),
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

  /** With next to no money every row says what is short: nothing may spill, at the top or the bottom. */
  const poor = async (key, what) => {
    await ev((k) => {
      const g = window.__game.registry.get("state");
      window.__keep = g.money;
      g.money = 3;
      window.__game.scene.getScene(k).refresh();
    }, key);
    await clean(key, `${what}, poor`);
    for (let i = 0; i < 24; i++) await p.keyboard.press("ArrowDown");
    await sleepMs(300);
    await clean(key, `${what}, poor, last rows`);
    await ev((k) => {
      const g = window.__game.registry.get("state");
      g.money = window.__keep;
      window.__game.scene.getScene(k).refresh();
    }, key);
    for (let i = 0; i < 24; i++) await p.keyboard.press("ArrowUp");
    await sleepMs(300);
  };
  const pre = touch ? "touch-" : "";

  try {
    await waitHooks(p);
    for (let i = 0; i < 40 && !(await active("farm")); i++) {
      await p.keyboard.press("Enter");
      await sleepMs(300);
    }
    const rings = await ev(async () => {
      const { RINGS } = await import("/src/core/equipment.ts");
      const g = window.__game.registry.get("state");
      g.inventory.grow(24);
      window.farmMoney(99999);
      for (const id of ["korvi", "dilly", "maren", "odette"])
        g.friendship.meet(id);
      const two = RINGS.slice(0, 2).map((r) => r.id);
      for (const [id, n] of [
        ["copper-ore", 9],
        ["hearthsilver-ore", 90],
        [two[0], 1],
        [two[1], 1],
        ["parsnip", 3],
      ])
        window.farmGive(id, n);
      return two;
    });

    // The forge hut: the question, the gift, ore, arms, rings.
    await open("smith");
    await shot(`${pre}forge-ask`);
    await clean("smith", "the forge's question");
    let had = await count("copper-ore");
    await button("smith", "Show her a copper ore");
    check(
      (await count("copper-ore")) === had - 1 &&
        (await g((s) => s.mines.copperHandedIn)),
      `forge: the copper is handed over (${await said("smith")})`,
    );
    await close("smith");

    await open("smith");
    await button("smith", "Ore and coal");
    had = await count("coal");
    let was = await money();
    await press(...row(3));
    check(
      (await count("coal")) === had + 1 && (await money()) < was,
      `forge: coal is bought (${await said("smith")})`,
    );
    if (!touch) {
      was = await money();
      await press(...(await slotOf("copper-ore")));
      await press(...(await slotOf("copper-ore")));
      check(
        (await count("copper-ore")) === 0 && (await money()) > was,
        `forge: ore is sold (${await said("smith")})`,
      );
    }
    await shot(`${pre}forge-ore`);
    await clean("smith", "forge ore");
    await poor("smith", "forge ore");
    await close("smith");

    await open("smith");
    await button("smith", "Weapons, boots and bombs");
    was = await money();
    await press(...row(0));
    check(
      /hands you/.test(await said("smith")) && (await money()) < was,
      `forge: a weapon is bought (${await said("smith")})`,
    );
    await shot(`${pre}forge-arms`);
    await clean("smith", "forge arms");
    await poor("smith", "forge arms");
    await close("smith");

    await open("smith");
    await button("smith", "Work on rings");
    await shot(`${pre}forge-rings`);
    await clean("smith", "forge rings");
    await g((s) => s.inventory.remove("hearthsilver-ore", 90));
    await p.evaluate(() => window.__game.scene.getScene("smith").refresh());
    await clean("smith", "forge rings, no ore");
    await ev(() => {
      window.farmGive("hearthsilver-ore", 90);
      window.__game.scene.getScene("smith").refresh();
    });
    await press(...row(0));
    check(
      (await count(rings[0])) === 0 && (await count("hearthsilver-ore")) < 90,
      `forge: the rings are joined (${await said("smith")})`,
    );
    await clean("smith", "forge rings, after");
    await press(...row(0));
    check(
      (await count(rings[0])) === 1,
      `forge: and split again (${await said("smith")})`,
    );
    await close("smith");

    // The trainer.
    await open("trainer");
    await clean("trainer", "trainer, first visit");
    had = await count("hazel-switch");
    await press(...row(0));
    check(
      (await count("hazel-switch")) === had + 1,
      `trainer: the switch is taken (${await said("trainer")})`,
    );
    await shot(`${pre}trainer`);
    await clean("trainer", "trainer");
    await poor("trainer", "trainer");
    await close("trainer");

    // The animal keeper.
    await g((s) => {
      s.animals.coopBuilt = true;
      s.animals.barnBuilt = true;
    });
    await open("keeper");
    await shot(`${pre}keeper-ask`);
    await clean("keeper", "the keeper's question");
    await button("keeper", "Hay and goods");
    had = await count("hay");
    await press(...row(0));
    check(
      (await count("hay")) === had + 10,
      `keeper: hay is bought (${await said("keeper")})`,
    );
    await shot(`${pre}keeper-goods`);
    await clean("keeper", "keeper goods");
    await poor("keeper", "keeper goods");
    await close("keeper");

    await open("keeper");
    await button("keeper", "Young animals");
    await shot(`${pre}keeper-animals`);
    await clean("keeper", "keeper animals");
    await poor("keeper", "keeper animals");
    const animals = () => g((s) => s.animals.animals.length);
    had = await animals();
    was = await money();
    await press(...row(0));
    check(
      (await animals()) === had && (await money()) === was,
      `keeper: the animal is shown first (${await said("keeper")})`,
    );
    await shot(`${pre}keeper-offer`);
    await clean("keeper", "keeper offer");
    await press(...row(1));
    check(await active("name-horse"), "keeper: the naming screen opens");
    await p.keyboard.press("Escape");
    await sleepMs(600);
    check(
      !(await active("name-horse")) && (await active("keeper")),
      "keeper: and comes back to the offer",
    );
    await clean("keeper", "keeper, back from naming");
    await button("keeper", "Close");
    check(await active("keeper"), "keeper: Close leaves the offer first");
    await press(...row(0));
    await press(...row(0));
    check(
      (await animals()) === had + 1 && (await money()) < was,
      `keeper: the animal is bought (${await said("keeper")})`,
    );
    await clean("keeper", "keeper, after buying");
    await close("keeper");

    // The backpack offer.
    await g((s) => (s.money = 3));
    await open("packoffer");
    await shot(`${pre}pack-poor`);
    await clean("packoffer", "backpack, poor");
    const size = () => g((s) => s.inventory.size);
    had = await size();
    await button("packoffer", "A bigger backpack");
    check(
      (await size()) === had && (await money()) === 3,
      "backpack: not sold without the money",
    );
    await button("packoffer", "Close");
    await g((s) => (s.money = 99999));
    await open("packoffer");
    await shot(`${pre}pack`);
    await clean("packoffer", "backpack");
    await button("packoffer", "A bigger backpack");
    check((await size()) > had, `backpack: it now holds ${await size()}`);
    await clean("packoffer", "backpack, bought");
    await button("packoffer", "Close");
    check(!(await active("packoffer")), "packoffer closes");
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
