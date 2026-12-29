// One shop screen (note 153, S3): the carpenter's question and three screens, the Night Market stalls, the
// festival counters and Rosmarin's ring, by mouse, then the carpenter and a stall by touch.
//   STILL=1 node scripts/playtest/shop-three.mjs
// Buys furniture, orders building work, buys at a stall and a festival counter, buys the ring, and looks for text
// that spills with little money. Pictures go to art-source/build/review/shop-three-*.png.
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
    await p.screenshot({ path: `${REVIEW}/shop-three-${name}.png` });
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
    // The moved calendar brings the orders board out once, as it would in play.
    await sleepMs(300);
    if (await active("orders")) {
      await p.keyboard.press("Escape");
      await sleepMs(400);
    }
    check(await active("farm"), `${key}: the farm runs again`);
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
      for (const id of ["tilda", "rosmarin"]) g.friendship.meet(id);
      g.money = 600000;
      for (const [id, n] of Object.entries({
        wood: 400,
        stone: 200,
        hardwood: 300,
        "copper-bar": 3,
        clay: 4,
        "hearthsilver-bar": 5,
        cockleshell: 10,
        "spiral-shell": 10,
      }))
        window.farmGive(id, n);
    });

    /** Little money, then back: nothing may spill when every price is short. */
    const poor = async (key, what, name) => {
      await ev((k) => {
        const g = window.__game.registry.get("state");
        window.__keep = g.money;
        g.money = 3;
        window.__game.scene.getScene(k).refresh();
      }, key);
      await clean(key, `${what}, poor`);
      if (name) await shot(name);
      await ev((k) => {
        window.__game.registry.get("state").money = window.__keep;
        window.__game.scene.getScene(k).refresh();
      }, key);
    };
    /** Each page of the list, checked and pictured. */
    const rowsOf = (key) =>
      ev(
        (k) =>
          window.__game.scene
            .getScene(k)
            .rows.map((r) => ({ name: r.name, why: r.why ?? "" })),
        key,
      );
    /** Point the list at a row by name and give its place on screen. */
    const rowAt = async (key, name) => {
      const at = await ev(
        ([k, n]) => {
          const s = window.__game.scene.getScene(k);
          const i = s.rows.findIndex((r) => r.name === n);
          if (i < 0) return -1;
          s.buyMenu.move(-99);
          s.buyMenu.move(i);
          return i - s.buyMenu.first;
        },
        [key, name],
      );
      check(at >= 0, `row ${name}`);
      await sleepMs(300);
      return row(at);
    };
    const pageThrough = async (key, what) => {
      const n = (await rowsOf(key)).length;
      for (let i = 4; i < n; i += 4) {
        await ev(
          ([k, i]) => window.__game.scene.getScene(k).buyMenu.move(i),
          [key, 4],
        );
        await sleepMs(150);
        await clean(key, `${what}, row ${i}`);
      }
      await ev((k) => window.__game.scene.getScene(k).buyMenu.move(-99), key);
      await sleepMs(150);
    };
    const count = (id) =>
      ev((i) => window.__game.registry.get("state").inventory.count(i), id);
    const money = async () => (await state()).money;
    /** A game day by season and day, and a time. */
    const when = (season, day, minutes) =>
      ev(
        async ([season, day, minutes]) => {
          const { dateOf } = await import("/src/core/calendar.ts");
          const g = window.__game.registry.get("state");
          for (let d = 1; d < 200; d++) {
            const at = dateOf(d);
            if (at.season === season && at.dayOfSeason === day) {
              g.day.clock.day = d;
              break;
            }
          }
          g.day.clock.minutes = minutes;
        },
        [season, day, minutes],
      );
    const pre = touch ? "touch-" : "";

    // The carpenter: the question, goods, building work, renovations.
    await ev(() => (window.__game.registry.get("state").houseTier = 1));
    await open("carpenter");
    await shot(`${pre}carpenter-ask`);
    await clean("carpenter", "the carpenter's question");
    await button("carpenter", "Buy goods");
    await shot(`${pre}carpenter-goods`);
    await clean("carpenter", "goods");
    const goods = await rowsOf("carpenter");
    const piece = goods[1].name;
    let was = await money();
    await press(...(await rowAt("carpenter", piece)));
    check(
      (await money()) < was,
      `carpenter: ${piece} is bought (${await said("carpenter")})`,
    );
    await pageThrough("carpenter", "goods");
    await poor("carpenter", "goods");
    await close("carpenter");

    await open("carpenter");
    await button("carpenter", "Building work");
    await shot(`${pre}carpenter-work`);
    await clean("carpenter", "building work");
    await pageThrough("carpenter", "building work");
    await poor("carpenter", "building work", touch ? "" : "carpenter-poor");
    if (!touch) {
      await rowAt("carpenter", "Stable");
      await clean("carpenter", "the stable's row");
      await shot("carpenter-buildings");
      // A building is placed: the screen for that opens and reports back here.
      const coop = (await rowsOf("carpenter")).find((r) =>
        /coop/i.test(r.name),
      ).name;
      await press(...(await rowAt("carpenter", coop)));
      check(await active("placement"), "carpenter: placement opens");
      await ev(() => {
        const pl = window.__game.scene.getScene("placement");
        pl.free = false;
        for (let y = 4; y < 40 && !pl.free; y++)
          for (let x = 4; x < 70 && !pl.free; x++) pl.moveTo(x, y);
        pl.confirm();
      });
      await sleepMs(700);
      check(
        /Ordered/.test(await said("carpenter")),
        `carpenter: the coop is ordered (${await said("carpenter")})`,
      );
      await clean("carpenter", "a building under way");
      await rowAt("carpenter", `${coop} work under way`);
      await shot("carpenter-under-way");
      await close("carpenter");
      await ev(() => {
        window.__game.registry.get("state").animals.build = undefined;
      });
      await open("carpenter");
      await button("carpenter", "Building work");
      const up = (await rowsOf("carpenter"))[0].name;
      was = await money();
      await press(...(await rowAt("carpenter", up)));
      check(
        (await money()) < was,
        `carpenter: ${up} is ordered (${await said("carpenter")})`,
      );
      await ev(() =>
        window.__game.scene.getScene("carpenter").buyMenu.move(-99),
      );
      await clean("carpenter", "the house under way");
    }
    await close("carpenter");

    if (!touch) {
      await open("carpenter");
      await button("carpenter", "Buy goods");
      was = await money();
      await press(...row(0));
      check(
        (await money()) === was,
        `carpenter: no goods while at the house (${await said("carpenter")})`,
      );
      await clean("carpenter", "goods while at the house");
      await shot("carpenter-goods-out");
      await close("carpenter");
      await ev(() => {
        window.__game.registry.get("state").houseBuild = undefined;
      });
      await open("carpenter");
      await button("carpenter", "Renovations");
      await shot("carpenter-reno");
      await clean("carpenter", "renovations");
      await pageThrough("carpenter", "renovations");
      await close("carpenter");
    }

    // The Night Market, Winter 16.
    await when("winter", 16, 18 * 60);
    for (const stall of touch
      ? ["lantern"]
      : ["lantern", "curio", "trader", "hatmaker"]) {
      await open("market", { stall });
      await shot(`${pre}market-${stall}`);
      await clean("market", stall);
      await pageThrough("market", stall);
      await poor("market", stall);
      const at = stall === "trader" ? 1 : 0;
      was = await money();
      await press(...row(at));
      check(
        (await money()) < was,
        `${stall}: bought (${await said("market")})`,
      );
      if (stall === "trader") {
        await press(...row(0));
        check(
          /drink/.test(await said("market")),
          `trader: ${await said("market")}`,
        );
      }
      await clean("market", `${stall}, bought`);
      await close("market");
    }
    if (touch) return;
    await when("winter", 16, 12 * 60);
    await open("market", { stall: "curio" });
    await shot("market-closed");
    await clean("market", "a closed stall");
    await close("market");

    // The festival counters.
    const fairs = [
      ["spring", 10],
      ["spring", 21],
      ["fall", 9],
      ["fall", 21],
      ["winter", 8],
      ["winter", 25],
    ];
    for (const [season, day] of fairs) {
      await when(season, day, 12 * 60);
      const id = await ev(async () => {
        const f = await import("/src/core/festivals.ts");
        const g = window.__game.registry.get("state");
        const fest = f.festivalDayToday(g.day.clock.day);
        g.day.clock.minutes = Math.ceil(fest.opens / 10) * 10;
        f.enterFestival(g);
        if (fest.activity === "showing") g.showTokens = { year: 1, count: 400 };
        return fest.id;
      });
      await ev(() =>
        window.__game.scene
          .getScene("farm")
          .open("festival", { mode: "panel", panel: "counter" }),
      );
      await sleepMs(900);
      check(await active("fair"), `${id}: its counter is open`);
      await shot(`fair-${id}`);
      await clean("fair", id);
      await pageThrough("fair", id);
      await poor("fair", id);
      const lines = await rowsOf("fair");
      const buy = lines.find((r) => !r.why);
      const bought = async () =>
        ev(() => {
          const g = window.__game.registry.get("state");
          return `${g.money} ${g.showTokens.count}`;
        });
      const before = await bought();
      if (buy) await press(...(await rowAt("fair", buy.name)));
      check(
        (await bought()) !== before,
        `${id}: ${buy?.name} is bought (${await said("fair")})`,
      );
      await clean("fair", `${id}, bought`);
      await close("fair");
      check(await active("farm"), `${id}: back on the farm`);
    }

    // Rosmarin's ring.
    await ev(async () => {
      const { setFlag } = await import("/src/core/worldflags.ts");
      const g = window.__game.registry.get("state");
      setFlag(g, "stew-done");
      g.money = 600000;
    });
    await open("ring");
    await shot("ring");
    await clean("ring", "the ring");
    await poor("ring", "the ring", "ring-poor");
    await press(...row(0));
    await sleepMs(900);
    const flag = await ev(async () => {
      const { hasFlag } = await import("/src/core/worldflags.ts");
      return hasFlag(window.__game.registry.get("state"), "beach-ring");
    });
    check(flag && !(await active("ring")), "ring: bought, and the shop closes");
    check((await count("cockleshell")) === 0, "ring: the goods are taken");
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
