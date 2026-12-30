// The carpenter's Building work by real mouse in a desktop window (notes 60 and 160): buildings placed and moved on
// the real farm, the view by keys and edges, a winter night, touch, the silo from order to take down, and the
// counter's list. Each case runs alone with ONLY=, in about a minute:
//   STILL=1 ONLY=coop node scripts/playtest/carpenter-buildings.mjs
//   (coop, keys, pond, move, night, farms, touch, silo, menus; all of them without ONLY)
// Pictures go to art-source/build/review/: place-view-*.png, carpenter-*.png and silo-*.png.
import fs from "node:fs";
import { launch, sleepMs, waitHooks } from "./lib.mjs";

const REVIEW = "art-source/build/review";
fs.mkdirSync(REVIEW, { recursive: true });
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

let { b, p, errs } = await launch({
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

/** Any free spot, found by the screen's own rules, some way from `avoid`; the ghost goes back after. */
const freeSpot = (avoid) =>
  ev((avoid) => {
    const s = window.__game.scene.getScene("placement");
    const home = [s.gx, s.gy];
    let found;
    for (let y = 6; y < 55 && !found; y++)
      for (let x = 6; x < 70 && !found; x++) {
        if (Math.abs(x - avoid.x) + Math.abs(y - avoid.y) < 8) continue;
        s.moveTo(x, y);
        if (s.free) found = [s.gx, s.gy];
      }
    s.moveTo(...home);
    return found;
  }, avoid);
/** The window's point over a world tile. */
const tileAt = ([x, y]) =>
  ev(
    ([x, y]) => {
      const s = window.__game.scene.getScene("placement");
      const z = s.cameras.main.zoom;
      return [((x + 0.5) * 16 - s.view.x) * z, ((y + 0.5) * 16 - s.view.y) * z];
    },
    [x, y],
  );
const sizeOf = () =>
  ev(async () => {
    const s = window.__game.scene.getScene("placement");
    const { thingRect } = await import("/src/core/placeview.ts");
    const r = thingRect(s.building, 0, 0);
    return [r.w, r.h];
  });
/** The pointer's place that puts the ghost's top left on a tile. */
const spotAt = async ([x, y]) => {
  const [w, h] = await sizeOf();
  return tileAt([x + Math.floor(w / 2), y + Math.floor(h / 2)]);
};
/** Brings a spot into the window with the ghost, as the arrow keys do. */
const show = (t) =>
  ev((t) => window.__game.scene.getScene("placement").moveTo(...t), t);
const sign = () =>
  ev(() => {
    const s = window.__game.scene.getScene("placement");
    const of = (n) => s.children.getByName(n);
    const cam = s.uiCamera;
    const b = of("sign-line").getBounds();
    return {
      title: of("sign-title").text,
      line: of("sign-line").text,
      fits: b.width <= 500 && b.bottom <= 100,
      zoom: s.cameras.main.zoom,
      play: window.__game.scene.getScene("farm").cameras.main.zoom,
      buttons: s.ui.filter((o) => o.type === "Text").map((o) => o.text),
      ui: cam.zoom,
    };
  });
const view = () =>
  ev(() => ({ ...window.__game.scene.getScene("placement").view }));
/** A button of the placing view, in window pixels. */
const viewButton = (words) =>
  ev((w) => {
    const s = window.__game.scene.getScene("placement");
    const t = s.ui.find((o) => o.type === "Text" && o.text === w);
    return t && [t.x * s.uiCamera.zoom, t.y * s.uiCamera.zoom];
  }, words);
/** What must be as if the player never left the counter. */
const here = () =>
  ev(() => {
    const f = window.__game.scene.getScene("farm");
    const g = window.__game.registry.get("state");
    const c = g.day.clock;
    return JSON.stringify([
      f.hereTile(),
      c.day,
      c.minutes,
      g.day.energy.current,
    ]);
  });
const picture = async (name) => {
  await sleepMs(400);
  await p.screenshot({ path: `${REVIEW}/place-view-${name}.png` });
};
/** To the carpenter's own room: the player stands at her counter there. */
const toSawmill = async () => {
  if (await active("carpenter")) {
    await p.keyboard.press("Escape");
    await sleepMs(400);
  }
  await ev(() => {
    const f = window.__game.scene.getScene("farm");
    f.scene.restart({ map: "sawmill", entry: "door" });
  });
  await sleepMs(1500);
};

/** The view as it opens: nothing of the play screen, the farm at the zoom of play. */
async function opened(what) {
  check(await active("placement"), `${what}: the placing view opens`);
  if (!(await active("placement"))) return false;
  const s = await sign();
  check(s.zoom === s.play, `${what}: the zoom of play (${s.zoom})`);
  check(s.fits, `${what}: sign "${s.title}" / "${s.line}"`);
  const hidden = await ev(() =>
    ["farm", "carpenter"].every((k) => !window.__game.scene.isVisible(k)),
  );
  check(hidden, `${what}: play screen and counter are hidden`);
  return true;
}

/** Places by the real mouse: move there, see the ghost under the pointer, one click. */
async function placeByMouse(what, pictures) {
  if (!(await opened(what))) return undefined;
  const was = await here();
  const spot = await freeSpot(await ghost());
  check(!!spot, `${what}: there is a free spot`);
  await show(spot);
  await p.mouse.move(700, 500);
  await p.mouse.move(...(await spotAt(spot)), { steps: 4 });
  await sleepMs(200);
  const g = await ghost();
  check(
    g.free && g.x === spot[0] && g.y === spot[1],
    `${what}: the ghost is under the pointer on ${spot} (${g.x},${g.y})`,
  );
  if (pictures) await picture(pictures);
  await p.mouse.click(...(await spotAt(spot)));
  await sleepMs(600);
  check(
    !(await active("placement")) && (await active("carpenter")),
    `${what}: one click, back at the counter (${await said()})`,
  );
  const back = await ev(() =>
    ["farm", "carpenter"].every((k) => window.__game.scene.isVisible(k)),
  );
  check(
    back && (await here()) === was,
    `${what}: same tile, same clock ${was}`,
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
  const silo = () =>
    ev(() => {
      const a = window.__game.registry.get("state").animals;
      return { silo: a.silo, days: a.siloDays, hay: a.hay };
    });
  await reset();
  await give();
  await openWork();
  await pick("Silo");
  const spot = await placeByMouse("silo");
  if (!spot) return;
  check(
    String(await stands("silo")) === String(spot),
    `silo: ordered on ${spot} (${await stands("silo")})`,
  );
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
  const to = await placeByMouse("move silo");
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

async function start() {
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
}

try {
  await start();
  const only = process.env.ONLY;
  for (const [name, run] of Object.entries({
    coop: coopCase,
    keys: keysCase,
    pond: pondCase,
    move: moveCase,
    night: nightCase,
    farms: farmsCase,
    touch: touchCase,
    silo: siloCase,
    menus: menusCase,
  }))
    if (!only || only === name) {
      console.log(`-- ${name}`);
      await run();
    }
  check(errs.length === 0, `no page errors ${errs.slice(0, 3)}`);
} finally {
  await b.close();
}
console.log(bad ? `${bad} FAILED` : "all passed");
process.exit(bad ? 1 : 0);

async function order(name) {
  await reset();
  await give();
  await toSawmill();
  await openWork();
  await pick(name);
}

/** A coop: a blocked click says why, then one click on a free spot orders it. */
async function coopCase() {
  await order("Chicken coop");
  if (!(await opened("coop"))) return;
  // A rock in the view: the middle of the ghost goes on it.
  const rock = await ev(() => {
    const s = window.__game.scene.getScene("placement");
    const v = s.view;
    for (const r of s.state.rocks.each())
      if (
        r.x * 16 > v.x + 130 &&
        r.x * 16 < v.x + v.w - 130 &&
        r.y * 16 > v.y + 110 &&
        r.y * 16 < v.y + v.h - 90
      )
        return [r.x, r.y];
  });
  if (rock) {
    const at = await tileAt(rock);
    await p.mouse.move(at[0] + 40, at[1]);
    await p.mouse.move(...at);
    await p.mouse.click(...at);
    await sleepMs(200);
  }
  const s = await sign();
  check(
    !!rock &&
      (await active("placement")) &&
      /^You can't build here\./.test(s.line),
    `coop: blocked click: ${s.line}`,
  );
  check(s.fits, "coop: the reason fits the sign");
  await picture("blocked");
  const spot = await placeByMouse("coop", "coop");
  if (spot)
    check(
      String(await stands("coop")) === String(spot),
      `coop: ordered on ${spot} (${await stands("coop")})`,
    );
  await shot("place-done");
}

/** The view by its edges, WASD and the arrows; saving meanwhile; a new window size; Cancel and Esc. */
async function keysCase() {
  await order("Chicken coop");
  if (!(await opened("keys"))) return;
  const was = await here();
  await p.mouse.move(700, 500);
  let v = await view();
  await p.mouse.move(700, 480);
  const g00 = await ghost();
  await p.mouse.move(1490, 480);
  await sleepMs(500);
  let to = await view();
  check(to.x > v.x, `edge: the view moves right (${v.x} to ${to.x})`);
  await p.mouse.move(700, 480);
  await sleepMs(200);
  check(
    (await ghost()).x - g00.x >= Math.floor((to.x - v.x) / 16),
    "edge: the spot is under the pointer in the moved view",
  );
  await p.mouse.move(700, 500);
  for (const [key, axis, way] of [
    ["a", "x", -1],
    ["s", "y", 1],
    ["w", "y", -1],
    ["d", "x", 1],
  ]) {
    v = await view();
    await p.keyboard.down(key);
    await sleepMs(300);
    await p.keyboard.up(key);
    to = await view();
    check((to[axis] - v[axis]) * way > 0, `${key}: the view moves`);
  }
  // Held to the corner it stops, and shows nothing past the farm.
  await p.keyboard.down("d");
  await p.keyboard.down("s");
  await sleepMs(6000);
  v = await view();
  await sleepMs(300);
  to = await view();
  await p.keyboard.up("d");
  await p.keyboard.up("s");
  check(v.x === to.x && v.y === to.y, `the view stops at ${v.x},${v.y}`);
  const g1 = await ghost();
  await p.keyboard.press("ArrowLeft");
  await p.keyboard.press("ArrowUp");
  const g2 = await ghost();
  check(g2.x === g1.x - 1 && g2.y === g1.y - 1, "arrows move the spot by one");
  // The page hidden or closed during the view saves the counter's tile.
  const saved = await ev(() => {
    window.dispatchEvent(new Event("pagehide"));
    const out = [];
    for (const k of Object.keys(localStorage)) {
      const m = /"map":"(\w+)","x":\d+,"y":\d+/.exec(
        localStorage[k].replaceAll("\\", ""),
      );
      if (m) out.push([k, m[0]]);
    }
    return out;
  });
  const tile = JSON.parse(was)[0];
  check(
    saved.some(([, t]) =>
      t.includes(`"map":"${tile.map}","x":${tile.x},"y":${tile.y}`),
    ),
    `saving during the view keeps the counter's tile (${JSON.stringify(saved)})`,
  );
  await p.setViewportSize({ width: 1000, height: 620 });
  await sleepMs(500);
  const s = await sign();
  check(s.zoom === s.play && s.fits, `a smaller window: zoom ${s.zoom}`);
  await p.setViewportSize({ width: 1495, height: 943 });
  await sleepMs(500);
  await p.mouse.click(...(await viewButton("Cancel")));
  await sleepMs(500);
  check(
    !(await active("placement")) && (await active("carpenter")),
    "Cancel: back at the counter",
  );
  check(
    !(await stands("coop")) && (await here()) === was,
    "Cancel: nothing changed",
  );
  await pick("Chicken coop");
  check(await active("placement"), "the view opens a second time");
  await p.keyboard.press("Escape");
  await sleepMs(500);
  check(
    !(await active("placement")) && (await active("carpenter")),
    "Esc: back at the counter, which stays open",
  );
  // The counter closed under the view, and the host lost: nobody is left in it.
  await pick("Chicken coop");
  await ev(() => void window.__game.scene.stop("carpenter"));
  await sleepMs(500);
  check(!(await active("placement")), "counter gone: the view goes too");
  await ev(() => void window.__game.scene.resume("farm"));
  await openWork();
  await pick("Chicken coop");
  await ev(() => void window.__game.scene.stop("placement"));
  await sleepMs(500);
  check(
    !(await ev(() => window.__game.scene.isPaused("carpenter"))),
    "view put down from outside: no paused counter stays behind",
  );
  await ev(() => void window.__game.scene.resume("farm"));
}

async function pondCase() {
  await order("Fish pond");
  const spot = await placeByMouse("pond", "pond");
  if (spot)
    check(
      String(await stands("pond")) === String(spot),
      `pond: ordered on ${spot} (${await stands("pond")})`,
    );
}

/** A coop that stands is moved: the view opens on it, and the old one is not drawn. */
async function moveCase() {
  await reset();
  await ev(async () => {
    const { buyAnimal } = await import("/src/core/animals.ts");
    const g = window.__game.registry.get("state");
    g.money = 600000;
    g.animals.coopBuilt = true;
    g.animals.tier = 1;
    const hen = buyAnimal(g, "chicken", "Pip");
    if (hen) hen.outside = true;
  });
  await toSawmill();
  await openWork();
  const from = await ev(async () => {
    const { siteOf } = await import("/src/core/animals.ts");
    return siteOf(window.__game.registry.get("state"), "coop", "farm");
  });
  await pick("Move the coop");
  const g = await ghost();
  check(
    g.x === from.x && g.y === from.y,
    `move coop: opens on it (${g.x},${g.y})`,
  );
  const old = await ev(() => {
    const s = window.__game.scene.getScene("placement");
    return s.sprites.filter((o) => /coop/.test(o.texture?.key ?? "")).length;
  });
  check(old === 0, `move coop: the old one is not drawn (${old})`);
  const hens = await ev(
    () => window.__game.scene.getScene("placement").animalHerd.actors.size,
  );
  check(hens === 1, `move coop: the hen outside is on the farm (${hens})`);
  const moved = await placeByMouse("move coop", "move");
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
}

/** Winter, late in the evening: the squares must still be clear. */
async function nightCase() {
  const clock = (day, minutes) =>
    ev(
      ([day, minutes]) => {
        const c = window.__game.registry.get("state").day.clock;
        c.day = day;
        c.minutes = minutes;
      },
      [day, minutes],
    );
  await clock(90, 21 * 60);
  await order("Barn");
  if (!(await opened("winter night"))) return;
  await picture("winter-night");
  await p.keyboard.press("Escape");
  await sleepMs(400);
  await clock(1, 9 * 60);
}

/** Every farm type, at the zooms and interface sizes of the settings. */
async function farmsCase() {
  const types = await ev(async () =>
    (await import("/src/core/farmtypes.ts")).FARM_TYPES.map((t) => t.id),
  );
  await reset();
  await give();
  for (const [i, type] of types.entries()) {
    const zoom = [50, 200][i % 2];
    const ui = [150, 50][i % 2];
    await ev(
      ([type, zoom, ui]) => {
        const r = window.__game.registry;
        r.get("state").farmType = type;
        r.set("worldZoom", zoom);
        r.set("uiSize", ui);
      },
      [type, zoom, ui],
    );
    await toSawmill();
    await openWork();
    await pick("Fish pond");
    const what = `${type}, zoom ${zoom}, interface ${ui}`;
    if (!(await opened(what))) continue;
    const corner = await viewButton("Cancel");
    check(
      corner[0] > 1200 &&
        corner[0] < 1495 &&
        corner[1] > 800 &&
        corner[1] < 943,
      `${what}: Cancel at the bottom right (${corner.map(Math.round)})`,
    );
    if (process.env.LOOK) await picture(`farm-${type}`);
    await p.mouse.click(...corner);
    await sleepMs(400);
    check(await active("carpenter"), `${what}: back at the counter`);
  }
  await ev(() => {
    const r = window.__game.registry;
    r.get("state").farmType = "standard";
    r.set("worldZoom", 100);
    r.set("uiSize", 100);
  });
}

/** A tablet: drag the farm, drag the spot to the edge, a tap builds nothing, then Confirm. */
async function touchCase() {
  const t = await launch({
    fresh: true,
    profile: "touch",
    scheme: "tap",
    context: { viewport: { width: 1280, height: 800 }, hasTouch: true },
  });
  const [desk, deskErrs] = [p, errs];
  try {
    p = t.p;
    errs = t.errs;
    await start();
    await order("Chicken coop");
    if (!(await opened("touch"))) return;
    check(
      (await sign()).buttons.slice(-2).join() === "Cancel,Confirm",
      "touch: Confirm beside Cancel",
    );
    const cdp = await p.context().newCDPSession(p);
    const send = (type, at) =>
      cdp.send("Input.dispatchTouchEvent", {
        type,
        touchPoints: at ? [{ x: at[0], y: at[1] }] : [],
      });
    const drag = async (a, b, hold = 0) => {
      await send("touchStart", a);
      for (let i = 1; i <= 6; i++) {
        await send("touchMove", [
          a[0] + ((b[0] - a[0]) * i) / 6,
          a[1] + ((b[1] - a[1]) * i) / 6,
        ]);
        await sleepMs(60);
      }
      await sleepMs(hold);
      await send("touchEnd");
      await sleepMs(200);
    };
    let v = await view();
    let g = await ghost();
    await drag([200, 600], [400, 500]);
    let to = await view();
    const after = await ghost();
    check(
      to.x < v.x && to.y > v.y && after.x === g.x && after.y === g.y,
      "touch: a drag beside the spot moves the view alone",
    );
    v = await view();
    await drag(await spotAt([g.x, g.y]), [1240, 400], 600);
    to = await view();
    g = await ghost();
    check(
      to.x > v.x && g.x > after.x,
      `touch: the dragged spot takes the view along at the edge (${g.x},${g.y})`,
    );
    const spot = await freeSpot(g);
    // Beside the free spot, then dragged onto it.
    await show([spot[0] + 3, spot[1]]);
    await drag(await spotAt([spot[0] + 3, spot[1]]), await spotAt(spot));
    g = await ghost();
    check(
      g.x === spot[0] && g.y === spot[1] && g.free,
      `touch: dragged to ${spot}`,
    );
    await p.touchscreen.tap(...(await spotAt(spot)));
    await sleepMs(300);
    check(await active("placement"), "touch: a tap does not build");
    await picture("touch");
    await p.touchscreen.tap(...(await viewButton("Confirm")));
    await sleepMs(600);
    check(
      !(await active("placement")) &&
        String(await stands("coop")) === String(spot),
      `touch: Confirm builds on ${spot} (${await said()})`,
    );
    check(errs.length === 0, `touch: no page errors ${errs.slice(0, 3)}`);
  } finally {
    p = desk;
    errs = deskErrs;
    await t.b.close();
  }
}

/** The counter's list: what is short, the house row, and each row's picture. */
async function menusCase() {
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
}
