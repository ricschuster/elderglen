// Do the menu screens fit? Opens every tab of the in-game menu and every list screen in the running game, scrolls
// each list to its end, and checks by geometry that no text, row or button lies over another or leaves the frame.
// At the desktop sizes and on a touch tablet. Exit code 1 when something overlaps.
//   npm run dev, then `BASE_URL=http://localhost:5173/ node scripts/playtest/menu-fit.mjs`   (about 2 minutes)
// ONLY=<part of a name> runs those screens only. Pictures of the faulty ones: playtest-out/shots/fit-*.png.
import fs from "node:fs";
import { launch, log, sleepMs, waitHooks, OUT } from "./lib.mjs";

const SIZES = [
  ["960x540", 960, 540, false],
  ["1280x720", 1280, 720, false],
  ["1600x1000", 1600, 1000, false],
  ["tablet 1200x700", 1200, 700, true],
];
const TABS =
  "pack skills social map crafting animals special collections guide options exit";
/** Screens opened over the farm: name, and the data they open with. */
const SCREENS = [
  ["achievements"],
  ["bin"],
  // A fourth value is the answer to give first, for a shop that asks (note 153).
  ["carpenter"],
  ["carpenter", undefined, undefined, "1"],
  ["carpenter", undefined, undefined, "2"],
  ["carpenter", undefined, undefined, "3"],
  ["cart", { from: "farm" }],
  ["catalogue"],
  ["collections"],
  ["cooking"],
  ["crafting"],
  ["debug", { group: "items" }],
  ["debug", { group: "tools" }],
  ["debug", { group: "farmer" }],
  ["debug", { group: "world" }],
  ["debug", { group: "farm" }],
  ["debug", { group: "people" }],
  ["debug", { group: "story" }],
  ["debug", { group: "mine" }],
  ["debug", { group: "art" }],
  ["equipment"],
  ["furnace"],
  ["gallery"],
  // The text beside the list is as long as the bundle's: see `EVERY_ROW`.
  ["hall", { room: "foragers-shelf" }],
  ["hall", { room: "larder" }],
  ["hall", { room: "water-room" }],
  ["hall", { room: "hearth" }],
  ["hall", { room: "guests-board" }],
  ["hall", { room: "last-seat" }],
  // The farm house dresser, full: its tile is read from the game below.
  ["dresser"],
  ["journal"],
  ["keeper"],
  ["keeper", undefined, undefined, "1"],
  ["keeper", undefined, undefined, "2"],
  ["ledger"],
  ["lift"],
  ["lore"],
  ["lostfound"],
  ["mailbox"],
  // As the title opens it, with a frame of its own.
  ["options"],
  ["options", { page: "controls" }],
  ["orders", { intro: false }],
  ["requests"],
  ["requests", { list: true }],
  ["shop"],
  ["smith"],
  ["smith", undefined, undefined, "2"],
  ["smith", undefined, undefined, "3"],
  ["smithy"],
  ["smithy", undefined, undefined, "1"],
  ["smithy", undefined, undefined, "2"],
  ["smithy", undefined, undefined, "3"],
  ["tailor", { mode: "sew" }],
  ["tailor", { mode: "dye" }],
  ["trainer"],
  ["walllist"],
  ["cave-choice"],
  // A third value is the state that the screen needs.
  ["cake", undefined, { stage: "cake-day-eve", days: 1 }],
  ["fair", undefined, { stage: "hat-parade-eve", days: 1 }],
  [
    "festival",
    { mode: "panel", panel: "showing" },
    { stage: "harvest-showing-eve", days: 1 },
  ],
  ["fair", undefined, { stage: "harvest-showing-eve", days: 1 }],
  ["festival", { mode: "leave" }, { stage: "harvest-showing-eve", days: 1 }],
  ["market", { stall: "lantern" }, { stage: "night-market-evening-1" }],
  ["pond", { x: 50, y: 18 }, { stage: "farm-pond-quest" }],
];
/** Screens where each row shows its own text: all rows are looked at, not only the first and the last. */
const EVERY_ROW = new Set(["hall", "guide"]);
const only = process.env.ONLY;
const wanted = (n) => !only || n.includes(only);
const faults = [];
fs.mkdirSync(`${OUT}/shots`, { recursive: true });

/** In the page: everything visible of a scene that must not be covered, and what covers what. */
const measure = (key) => {
  const sc = window.__game.scene.getScene(key);
  const hosted = sc.scene.settings.data?.menuHost === true;
  // A second full panel (a festival's) hides what was drawn before it.
  const drawn = sc.children.list;
  const from = drawn.findLastIndex(
    (o) => o.type === "Image" && o.getBounds().width >= 950,
  );
  const seen = drawn
    .slice(from + 1)
    .filter((o) => o.visible && o.alpha > 0 && o.getBounds);
  const box = (o, what, name, trim = 0) => {
    const b = o.getBounds();
    return {
      what,
      name,
      l: b.x,
      r: b.right,
      t: b.y + trim,
      b: b.bottom - trim,
    };
  };
  // The words of a held or pointed-at piece float over the screen on purpose: they only have to stay in the window.
  const tips = seen
    .filter((o) => o.type === "NineSlice" && o.texture?.key === "ui-tooltip")
    .map((o) => box(o, "tip", "tip"));
  const within = (g, t) =>
    g.x >= t.l && g.right <= t.r && g.y >= t.t && g.bottom <= t.b;
  const all = [];
  for (const o of seen) {
    const tex = o.texture?.key ?? "";
    if (o.type === "Text" && tips.some((t) => within(o.getBounds(), t)))
      continue;
    if (o.type === "Text" && o.text.trim())
      // The box of a text is taller than its letters.
      all.push(box(o, "text", o.text.replace(/\s+/g, " ").slice(0, 44), 4));
    else if (o.type === "NineSlice" && tex.startsWith("ui-button"))
      all.push(box(o, "button", "button"));
    else if (o.type === "NineSlice" && tex === "ui-inset")
      all.push(box(o, "row", "row"));
  }
  const inside = (a, b) =>
    a.l >= b.l - 1 && a.r <= b.r + 1 && a.t >= b.t - 1 && a.b <= b.b + 1;
  for (const b of all.filter((x) => x.what === "button")) {
    const own = all.find((x) => x.what === "text" && inside(x, b));
    if (own) b.name = `button ${own.name}`;
  }
  const out = [];
  for (const t of tips)
    if (!inside(t, { l: 0, r: 960, t: 0, b: 540 }))
      out.push("a tip leaves the window");
  // Text keeps 36 units from the sides. A menu page's own rim (20 units) starts at 32, under the tabs, and at 500.
  const rim = { l: 36, r: 924, t: hosted ? 50 : 34, b: hosted ? 500 : 504 };
  for (const a of all)
    if (!inside(a, rim))
      out.push(
        `${a.what} "${a.name}" leaves the frame (${Math.round(a.l)},${Math.round(a.t)} to ${Math.round(a.r)},${Math.round(a.b)})`,
      );
  for (let i = 0; i < all.length; i++)
    for (let j = i + 1; j < all.length; j++) {
      const a = all[i];
      const b = all[j];
      const x = Math.min(a.r, b.r) - Math.max(a.l, b.l);
      const y = Math.min(a.b, b.b) - Math.max(a.t, b.t);
      if (x <= 2 || y <= 2) continue;
      // A label in its button or row, a button in its row, and a progress bar (an inset too) in its row.
      const nests = a.what !== b.what || a.what === "row";
      if (nests && (inside(a, b) || inside(b, a))) continue;
      out.push(
        `${a.what} "${a.name}" and ${b.what} "${b.name}" overlap by ${Math.round(x)} x ${Math.round(y)}`,
      );
    }
  return out;
};

for (const [size, width, height, touch] of SIZES) {
  const { b, p, errs } = await launch({
    fresh: true,
    profile: touch ? "touch" : "desktop",
    context: {
      viewport: { width, height },
      ...(touch ? { hasTouch: true, isMobile: true } : {}),
    },
  });
  await waitHooks(p);
  await sleepMs(500);
  await p.evaluate(() => window.farmStage("late-game-100"));
  await sleepMs(3000);
  /** A full life: hats, mail, rings, a posted request, things in the bin. */
  await p.evaluate(async () => {
    const { HATS } = await import("/src/core/hats.ts");
    const g = window.__game.registry.get("state");
    for (const h of HATS) g.inventory.add(`hat:${h.id}`);
    for (let i = 0; i < 9; i++)
      g.mail.queue(`fit-${i}`, 1, {
        id: `fit-${i}`,
        sender: "Hattie",
        title: `Letter number ${i}`,
        body: "Come in and eat.",
        trigger: { kind: "year", year: 0 },
      });
    g.mail.deliver(g.day.clock.day);
    g.catalogue = true;
    const { homeDresser } = await import("/src/core/dresser.ts");
    homeDresser(g, g.players.localId).holds = HATS.map((h) => `hat:${h.id}`);
    const { setBuildingTier } = await import("/src/core/debug.ts");
    const { buyAnimal } = await import("/src/core/animals.ts");
    for (const [b, kind] of [
      ["coop", "chicken"],
      ["barn", "cow"],
    ]) {
      setBuildingTier(g, b, 3);
      for (let i = 0; i < 6; i++) buyAnimal(g, kind, `Buttercup the ${i}th`);
    }
  });
  const check = async (name, key) => {
    const found = new Set();
    const steps = EVERY_ROW.has(key)
      ? ["top", ...Array.from({ length: 24 }, (_, i) => `row ${i + 1}`)]
      : ["top", "end"];
    for (const at of steps) {
      if (at !== "top") {
        const more = await p.evaluate(
          ([k, by]) => {
            const sc = window.__game.scene.getScene(k);
            const lists = Object.values(sc).filter(
              (v) =>
                v &&
                typeof v.move === "function" &&
                typeof v.setRows === "function",
            );
            lists.forEach((l) => l.move(by));
            return lists.length > 0;
          },
          [key, at === "end" ? 999 : 1],
        );
        if (!more) break;
        await sleepMs(120);
      }
      for (const f of await p.evaluate(measure, key)) found.add(f);
      const cut = await p.evaluate((k) => {
        const sc = window.__game.scene.getScene(k);
        const v = sc.cameras.main.worldView;
        // A menu page stands 20 units lower in the window (HOST_SHIFT).
        const up = sc.scene.settings.data?.menuHost === true ? 20 : 0;
        return (
          v.x > 0.5 ||
          v.y > 0.5 - up ||
          v.right < 959.5 ||
          v.bottom < 539.5 - up
        );
      }, key);
      if (cut) found.add("the box is larger than the window");
      if (found.size)
        await p.screenshot({
          path: `${OUT}/shots/fit-${name.replace(/\W+/g, "-")}-${width}-${at.replace(" ", "")}.png`,
        });
    }
    for (const f of found) faults.push(`${size} ${name}: ${f}`);
    log(
      found.size ? "FAIL" : "pass",
      size,
      name,
      found.size ? [...found].slice(0, 6).join(" | ") : "",
    );
  };
  const close = () =>
    p.evaluate(() => {
      for (const s of window.__game.scene.getScenes(true))
        if (s.scene.key !== "farm") s.scene.stop();
    });
  const farmOpen = (key, data) =>
    p.evaluate(
      ([k, d]) => {
        const farm = window.__game.scene.getScene("farm");
        if (!window.__game.scene.isPaused("farm")) farm.scene.pause();
        farm.scene.launch(k, d);
      },
      [key, data],
    );
  for (const t of TABS.split(" ")) {
    if (!wanted(`menu ${t}`)) continue;
    await farmOpen("menu", { tab: t });
    await sleepMs(350);
    const on = await p.evaluate((k) => window.__game.scene.isActive(k), t);
    if (on) await check(`menu ${t}`, t);
    else log("skip", size, `menu ${t}`, "(nothing to show)");
    await close();
    await sleepMs(60);
  }
  let stage = "late-game-100";
  for (let [key, data, need, answer] of SCREENS) {
    const name =
      (data ? `${key} ${Object.values(data).join(" ")}` : key) +
      (answer ? ` answer ${answer}` : "");
    if (!wanted(name)) continue;
    if (key === "dresser")
      data = await p.evaluate(async () => {
        const { homeDresser } = await import("/src/core/dresser.ts");
        const g = window.__game.registry.get("state");
        const d = homeDresser(g, g.players.localId);
        return { mapId: "house", x: d.x, y: d.y };
      });
    const known = await p.evaluate(
      (k) => !!window.__game.scene.getScene(k),
      key,
    );
    if (!known) {
      faults.push(`${name}: no such screen`);
      continue;
    }
    if (need && need.stage !== stage) {
      stage = need.stage;
      await p.evaluate((id) => window.farmStage(id), stage);
      await sleepMs(2500);
      if (need.days)
        await p.evaluate(() => {
          const g = window.__game.registry.get("state");
          g.day.restore(g.day.clock.day + 1, g.day.energy.max, 13 * 60);
        });
      await close();
    }
    await farmOpen(key, data);
    await sleepMs(350);
    if (answer) {
      await p.keyboard.press(answer);
      await sleepMs(350);
    }
    const on = await p.evaluate((k) => window.__game.scene.isActive(k), key);
    if (on) await check(name, key);
    else faults.push(`${size} ${name}: did not stay open`);
    await close();
    await sleepMs(60);
  }
  if (errs.length)
    faults.push(`${size}: console errors ${errs.slice(0, 3).join(" | ")}`);
  await b.close();
}
for (const f of faults) log(f);
log(faults.length ? `${faults.length} faults` : "every screen fits");
process.exit(faults.length ? 1 : 0);
