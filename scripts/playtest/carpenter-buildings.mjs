// The carpenter's Building work by real mouse in a desktop window (note 60): a coop and a pond placed, a coop
// moved, a price refused, the house ordered, then each row's picture.
//   STILL=1 node scripts/playtest/carpenter-buildings.mjs
//   STILL=1 ONLY=silo node scripts/playtest/carpenter-buildings.mjs  (the silo from order to take down)
// Pictures go to art-source/build/review/carpenter-*.png.
import fs from "node:fs";
import { launch, sleepMs, waitHooks } from "./lib.mjs";

const REVIEW = "art-source/build/review";
fs.mkdirSync(REVIEW, { recursive: true });
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1495, height: 943 } },
});
const ev = (f, a) => p.evaluate(f, a);
const active = (k) => ev((k) => window.__game?.scene.isActive(k) ?? false, k);
const shot = async (name) => {
  await sleepMs(500);
  await p.screenshot({ path: `${REVIEW}/carpenter-${name}.png` });
};
/** A point of a scene's menu box, in window pixels. */
const at = (key, x, y) =>
  ev(
    ([k, x, y]) => {
      const c = window.__game.scene.getScene(k).cameras.main;
      return [(x - c.worldView.x) * c.zoom, (y - c.worldView.y) * c.zoom];
    },
    [key, x, y],
  );
const click = async (key, x, y) => {
  await p.mouse.click(...(await at(key, x, y)));
  await sleepMs(350);
};
const button = async (key, words) => {
  const xy = await ev(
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
  if (!xy) return check(false, `button ${words} on ${key}`);
  await click(key, ...xy);
};
const openWork = async () => {
  if (await active("carpenter")) {
    await p.keyboard.press("Escape");
    await sleepMs(400);
  }
  await ev(() => window.__game.scene.getScene("farm").open("carpenter"));
  await sleepMs(600);
  await button("carpenter", "Building work");
};
const rows = () =>
  ev(() => window.__game.scene.getScene("carpenter").rows.map((r) => r.name));
/** Click a row by its name, scrolling the list to it first. */
const pick = async (name) => {
  const i = await ev((n) => {
    const s = window.__game.scene.getScene("carpenter");
    const i = s.rows.findIndex((r) => r.name === n);
    if (i < 0) return -1;
    s.buyMenu.move(-99);
    s.buyMenu.move(i);
    return i - s.buyMenu.first;
  }, name);
  if (i < 0) return check(false, `no row ${name}: ${await rows()}`);
  await sleepMs(200);
  await click("carpenter", 450, 78 + 52 * i + 24);
};
const said = () =>
  ev(() => window.__game.scene.getScene("carpenter").message.text);
const ghost = () =>
  ev(() => {
    const s = window.__game.scene.getScene("placement");
    return { x: s.gx, y: s.gy, free: s.free };
  });
const GOODS = {
  wood: 900,
  stone: 900,
  hardwood: 200,
  "copper-bar": 10,
  "iron-bar": 10,
  clay: 20,
  seaweed: 10,
  pondweed: 10,
};
const give = () =>
  ev((goods) => {
    const g = window.__game.registry.get("state");
    for (const [id, n] of Object.entries(goods))
      window.farmGive(id, n - g.inventory.count(id));
    g.money = 600000;
  }, GOODS);
const take = () =>
  ev((ids) => {
    const g = window.__game.registry.get("state");
    for (const id of ids) g.inventory.remove(id, g.inventory.count(id));
    g.money = 600000;
  }, Object.keys(GOODS));
/** Nothing under way and nothing new standing. */
const reset = () =>
  ev(() => {
    const g = window.__game.registry.get("state");
    g.animals.build = undefined;
    g.animals.siloDays = 0;
    g.houseBuild = undefined;
    for (const p of [...g.placed.each("farm")])
      if (p.id === "fish-pond") g.placed.remove("farm", p.x, p.y);
  });

/** A spot for the ghost, found by the screen's own rules, far from where it is. */
const freeSpot = (avoid) =>
  ev((avoid) => {
    const s = window.__game.scene.getScene("placement");
    const home = [s.gx, s.gy];
    let found;
    // Far from the start, and left of the side panel.
    for (let y = 3; y < 58 && !found; y++)
      for (let x = 3; x < 72 && !found; x++) {
        if (Math.abs(x - home[0]) + Math.abs(y - home[1]) < 8) continue;
        if (Math.abs(x - avoid.x) + Math.abs(y - avoid.y) < 8) continue;
        s.moveTo(x, y);
        if (s.free) found = [s.gx, s.gy];
      }
    s.moveTo(...home);
    return found;
  }, avoid);
/** The pointer's place that puts the ghost's top left on a tile. */
const spotAt = async ([x, y], size) => {
  const l = await ev(() => window.__game.scene.getScene("placement").layout);
  const ts = 16 * l.scale;
  return at(
    "placement",
    l.x + (x + Math.floor(size[0] / 2) + 0.5) * ts,
    l.y + (y + Math.floor(size[1] / 2) + 0.5) * ts,
  );
};
const sizeOf = () =>
  ev(async () => {
    const s = window.__game.scene.getScene("placement");
    const { footprintAt } = await import("/src/core/placement.ts");
    if (s.building === "pond") return [5, 5];
    const f = footprintAt(s.building, 0, 0);
    return [f.w, f.h];
  });

/**
 * On the placing screen, by the mouse alone: the ghost follows a click and a drag on several spots, then the
 * order lands on the last one, by the Confirm button or by a second click.
 */
async function placeByMouse(what, how, pictures) {
  check(await active("placement"), `${what}: placing screen opens`);
  if (!(await active("placement"))) return undefined;
  const size = await sizeOf();
  const began = await ghost();
  const [px0] = await at("placement", 0, 0);
  const [px1] = await at(
    "placement",
    16 *
      (await ev(() => window.__game.scene.getScene("placement").layout.scale)),
    0,
  );
  check(
    px1 - px0 >= 14,
    `${what}: the farm fills the window (tile ${px1 - px0} px)`,
  );
  for (const t of [
    [4, 4],
    [70, 55],
    [52, 20],
    [9, 20],
  ]) {
    await p.mouse.click(...(await spotAt(t, size)));
    await sleepMs(150);
    const g = await ghost();
    check(
      g.x === t[0] && g.y === t[1],
      `${what}: click moves to ${t} (${g.x},${g.y})`,
    );
    if (await active("placement")) continue;
    return undefined;
  }
  await p.mouse.move(...(await spotAt([9, 20], size)));
  await p.mouse.down();
  await p.mouse.move(...(await spotAt([22, 8], size)), { steps: 5 });
  await p.mouse.up();
  await sleepMs(150);
  let g = await ghost();
  check(g.x === 22 && g.y === 8, `${what}: drag moves to 22,8 (${g.x},${g.y})`);
  const spot = await freeSpot(began);
  check(!!spot, `${what}: there is a free spot`);
  await p.mouse.click(...(await spotAt(spot, size)));
  await sleepMs(200);
  g = await ghost();
  check(
    g.free && g.x === spot[0] && g.y === spot[1],
    `${what}: ghost on free ${spot}`,
  );
  if (pictures) await shot(pictures);
  if (how === "button") await button("placement", "Confirm");
  else await p.mouse.click(...(await spotAt(spot, size)));
  await sleepMs(600);
  check(
    !(await active("placement")),
    `${what}: confirmed by ${how} (${await said()})`,
  );
  return spot;
}
const stands = (id) =>
  ev((id) => {
    const g = window.__game.registry.get("state");
    if (id === "pond") {
      const p = [...g.placed.each("farm")].find((q) => q.id === "fish-pond");
      return p && [p.x, p.y];
    }
    const s = g.animals.sites?.[id];
    return s && [s.x, s.y];
  }, id);
const BUILD = [
  ["coop", "Chicken coop"],
  ["barn", "Barn"],
  ["stable", "Stable"],
  ["pond", "Fish pond"],
];

/** The silo from order to take down, by the mouse; the pictures show it on the farm. */
async function siloCase() {
  const look = async (spot, name) => {
    await ev(([x, y]) => {
      const f = window.__game.scene.getScene("farm");
      for (const k of ["carpenter", "placement"]) window.__game.scene.stop(k);
      window.__game.scene.resume("farm");
      f.scene.restart({ map: "farm", x: x + 1, y: y + 3 });
    }, spot);
    await sleepMs(1500);
    await p.screenshot({ path: `${REVIEW}/silo-${name}.png` });
  };
  const toSawmill = async () => {
    await openWork();
  };
  const silo = () =>
    ev(() => {
      const a = window.__game.registry.get("state").animals;
      return { silo: a.silo, days: a.siloDays, hay: a.hay };
    });
  await reset();
  await give();
  await toSawmill();
  await pick("Silo");
  const spot = await placeByMouse("silo", "button", "");
  if (!spot) return;
  check(
    String(await stands("silo")) === String(spot),
    `silo: ordered on ${spot} (${await stands("silo")})`,
  );
  // The placing screen again, for its picture, then the site on the farm.
  await ev(() => (window.__game.registry.get("state").animals.siloDays = 0));
  await openWork();
  await pick("Silo");
  await p.mouse.click(...(await spotAt(await freeSpot(await ghost()), [3, 3])));
  await shot("x");
  fs.renameSync(`${REVIEW}/carpenter-x.png`, `${REVIEW}/silo-place.png`);
  await p.keyboard.press("Escape");
  await sleepMs(400);
  await ev(() => (window.__game.registry.get("state").animals.siloDays = 2));
  await look(spot, "site");

  await ev(async () => {
    const { advanceSilo } = await import("/src/core/animals.ts");
    const g = window.__game.registry.get("state");
    for (let i = 0; i < 9 && !g.animals.silo; i++) {
      g.day.clock.day++;
      advanceSilo(g);
    }
    g.day.clock.day = 1;
  });
  check((await silo()).silo, "silo: finished");
  const used = await ev(async ([x, y]) => {
    const { useSiloIntent } = await import("/src/core/interact.ts");
    const g = window.__game.registry.get("state");
    window.farmGive("hay", 5);
    const i = [...Array(36).keys()].find(
      (i) => g.inventory.slot(i)?.id === "hay",
    );
    return useSiloIntent(g, "farm", x, y + 2, i);
  }, spot);
  check((await silo()).hay === 5, `silo: takes hay (${JSON.stringify(used)})`);

  await openWork();
  await pick("Take down the silo");
  check(/holds 5 hay/.test(await said()), `silo: ${await said()}`);
  check(
    (await ev(
      () => window.__game.scene.getScene("carpenter").message.getBounds().right,
    )) <= 806,
    "silo: the hay line clears Close",
  );
  await pick("Move the silo");
  const to = await placeByMouse("move silo", "second click", "");
  if (!to) return;
  check(
    String(await stands("silo")) === String(to) && (await silo()).hay === 5,
    `silo: moved to ${to} with its hay`,
  );
  await look(to, "moved");

  await ev(() => (window.__game.registry.get("state").animals.hay = 0));
  await openWork();
  await pick("Take down the silo");
  await pick("Sure? Take down the silo");
  check(!(await silo()).silo, `silo: taken down (${await said()})`);
}

try {
  await waitHooks(p);
  for (let i = 0; i < 40 && !(await active("farm")); i++) {
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }
  await ev(() => {
    const g = window.__game.registry.get("state");
    g.inventory.grow(36);
    g.houseTier = 1;
  });
  if (process.env.ONLY === "silo") {
    await siloCase();
    check(errs.length === 0, `no page errors ${errs.slice(0, 3)}`);
  } else await everything();
} finally {
  await b.close();
}
console.log(bad ? `${bad} FAILED` : "all passed");
process.exit(bad ? 1 : 0);

async function everything() {
  for (const [id, name, how] of [
    ["coop", "Chicken coop", "button"],
    ["pond", "Fish pond", "second click"],
  ]) {
    await reset();
    await give();
    await openWork();
    await pick(name);
    const spot = await placeByMouse(
      id,
      how,
      id === "coop" ? "place-ghost" : "",
    );
    if (spot)
      check(
        String(await stands(id)) === String(spot),
        `${id}: ordered on ${spot} (${await stands(id)})`,
      );
    if (id === "coop") await shot("place-done");
  }
  // A building that stands is moved.
  await reset();
  await ev(() => {
    window.__game.registry.get("state").animals.coopBuilt = true;
    window.__game.registry.get("state").animals.tier = 1;
  });
  await openWork();
  await pick("Move the coop");
  const moved = await placeByMouse("move coop", "button", "");
  if (moved)
    check(
      String(await stands("coop")) === String(moved),
      `move coop: it stands on ${moved}`,
    );
  await ev(() => {
    const a = window.__game.registry.get("state").animals;
    a.coopBuilt = false;
    a.tier = 0;
    a.sites = {};
  });

  // Money in hand but none of the goods: refused, and the words say why and what comes next.
  await ev(() => (window.__game.registry.get("state").farmType = "standard"));
  await reset();
  await take();
  await openWork();
  await ev(() => (window.__game.registry.get("state").money = 0));
  for (const [id, name] of BUILD) {
    await pick(name);
    const words = await said();
    check(!(await active("placement")), `short ${id}: no placing screen`);
    check(
      /short\. You choose the spot/.test(words) && !(await stands(id)),
      `short ${id}: ${words}`,
    );
    const right = await ev(
      () => window.__game.scene.getScene("carpenter").message.getBounds().right,
    );
    check(right <= 806, `short ${id}: the line clears Close (${right})`);
    if (id === "coop") await shot("short");
  }

  // The house row is work on your own house: no spot, said plainly; the rest waits for it.
  await reset();
  await give();
  await openWork();
  const house = (await rows())[0];
  check(/^House: /.test(house), `the first row names the house (${house})`);
  await shot("house-row");
  await pick(house);
  check(!(await active("placement")), "house: no placing screen");
  check(/your house/.test(await said()), `house: ${await said()}`);
  check(
    (await ev(
      () => window.__game.scene.getScene("carpenter").message.getBounds().right,
    )) <= 806,
    "house: the line clears Close",
  );
  await shot("house-ordered");
  await pick("Chicken coop");
  check(
    !(await active("placement")) && /busy with your house/.test(await said()),
    `busy: ${await said()}`,
  );
  await ev(async () => {
    const { advanceBuild } = await import("/src/core/house.ts");
    const g = window.__game.registry.get("state");
    for (let i = 0; i < 9 && g.houseBuild; i++) {
      g.day.clock.day++;
      advanceBuild(g);
    }
    g.day.clock.day = 1;
  });
  await openWork();
  await pick("Chicken coop");
  check(
    await active("placement"),
    "after the house: the coop's spot is chosen",
  );
  await p.keyboard.press("Escape");
  await sleepMs(500);

  // Every row's picture, page by page: nothing built, then everything standing.
  const pages = async (from) => {
    const n = (await rows()).length;
    let page = from;
    for (let i = 0; i < n; i += 4) {
      await ev((i) => {
        const s = window.__game.scene.getScene("carpenter");
        s.buyMenu.move(-99);
        s.buyMenu.move(Math.min(i + 3, s.rows.length - 1));
      }, i);
      await shot(`icons-${page++}`);
    }
    return page;
  };
  await give();
  await openWork();
  let page = await pages(1);
  await ev(() => {
    const g = window.__game.registry.get("state");
    g.animals.tier = 1;
    g.animals.barnTier = 1;
    Object.assign(g.animals, {
      coopBuilt: true,
      barnBuilt: true,
      stableBuilt: true,
    });
    g.hall.roomComplete = () => true;
  });
  await openWork();
  console.log((await rows()).join(" | "));
  page = await pages(page);
  await ev(() => {
    const g = window.__game.registry.get("state");
    g.animals.build = { building: "barn", daysLeft: 2, tier: 2 };
    g.animals.siloDays = 2;
  });
  await openWork();
  page = await pages(page);
  console.log("pages", page - 1);
  check(errs.length === 0, `no page errors ${errs.slice(0, 3)}`);
}
