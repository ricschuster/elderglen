// The picture screens of note 167 by finger: each screen opens, its one main action is done by tap, and a
// finger held on a picture shows its words without doing anything.
//   node scripts/playtest/visual-screens.mjs
//   ONLY=furnace,hats node scripts/playtest/visual-screens.mjs     (only those cases)
// Exits 1 on a failed check or a page error. The guest side is visual-screens-two.mjs.
import { launch, sleepMs, waitHooks } from "./lib.mjs";
import { touchKit } from "./visual-lib.mjs";

const only = process.env.ONLY?.split(",");
const want = (name) => !only || only.includes(name);
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 960, height: 540 }, hasTouch: true },
});
const kit = await touchKit(p, check);
const { ev, open, tap, label, pic, holds, scene } = kit;

/** Put the game at a stage and fill the pack, the purse and the farm. */
async function stage(id, nextDay = true) {
  await kit.closeAll();
  await ev((id) => window.farmStage(id), id);
  await sleepMs(2500);
  await ev(async (nextDay) => {
    const g = window.__game.registry.get("state");
    if (nextDay) g.day.restore(g.day.clock.day + 1, g.day.energy.max, 13 * 60);
    g.inventory.grow(36);
    g.money = 23450;
  }, nextDay);
}
const give = (list) =>
  ev((list) => {
    const g = window.__game.registry.get("state");
    for (const [id, n] of list) g.inventory.add(id, n);
  }, list);
/** A value read from the game state by a function source over `g`. */
const get = (fn, a) =>
  ev(
    ([fn, a]) =>
      new Function("g", "a", `return (${fn})(g, a)`)(
        window.__game.registry.get("state"),
        a,
      ),
    [fn.toString(), a],
  );
const count = (id) => get((g, id) => g.inventory.count(id), id);

const CASES = {
  async furnace() {
    await give([
      ["copper-ore", 25],
      ["coal", 20],
    ]);
    await get((g) => {
      g.furnace.gifted = true;
      g.furnace.job = undefined;
    });
    await open("furnace");
    await holds("furnace", pic("furnace", "^clock$"), "the clock", () =>
      get((g) => [g.furnace.job?.count ?? 0, g.inventory.count("coal")]),
    );
    const ore = await count("copper-ore");
    await tap(label("furnace", "Smelt", false, 1));
    check(
      (await get((g) => g.furnace.job?.count)) === 1 &&
        (await count("copper-ore")) === ore - 5,
      "furnace: a tap on Smelt lights it",
    );
  },

  async requests() {
    await open("requests");
    const taken = () => get((g) => g.quests.open().length);
    await holds("requests", pic("requests", "mark-coin"), "the coin", taken);
    const n = await taken();
    await tap(label("requests", "Accept"));
    check((await taken()) === n + 1, "requests: a tap on Accept takes one");
  },

  async orders() {
    await open("orders", { intro: false });
    const taken = () => get((g) => g.orders.active.length);
    await holds("orders", pic("orders", "mark-coin"), "the coin", taken);
    const n = await taken();
    await tap(label("orders", "Take"));
    check((await taken()) === n + 1, "orders: a tap on Take takes one");
  },

  async walllist() {
    await ev(async () => {
      const g = window.__game.registry.get("state");
      const { wallList } = await import("/src/core/slayerlist.ts");
      const first = wallList(g)[0].goal;
      g.combat.kills[first.kinds[0]] = first.goal;
    });
    await open("walllist");
    const claimed = () => get((g) => g.combat.slayerClaimed.length);
    await holds("walllist", pic("walllist", "^tick$"), "the tick", claimed);
    const n = await claimed();
    await tap(label("walllist", "Claim"));
    check((await claimed()) === n + 1, "wall list: a tap on Claim claims");
  },

  async catalogue() {
    await get((g) => {
      g.catalogue = true;
    });
    await open("catalogue");
    const owned = () =>
      get((g) => g.inventory.save().reduce((n, s) => n + (s?.count ?? 0), 0));
    const title = () => kit.texts("catalogue");
    const before = await title();
    const n = await owned();
    await kit.hold(await kit.cell("catalogue", 3), null);
    check(
      (await title()) !== before && (await owned()) === n,
      "catalogue: a held finger on a piece shows its name and takes nothing",
    );
    await tap(label("catalogue", "Take"));
    check((await owned()) === n + 1, "catalogue: a tap on Take takes a copy");
  },

  async dresser() {
    const at = await ev(async () => {
      const g = window.__game.registry.get("state");
      const { HATS } = await import("/src/core/hats.ts");
      const { homeDresser } = await import("/src/core/dresser.ts");
      const d = homeDresser(g, g.players.localId);
      d.holds = HATS.slice(0, 5).map((h) => `hat:${h.id}`);
      g.inventory.add("shirt:field-smock");
      return { mapId: "house", x: d.x, y: d.y };
    });
    await open("dresser", at);
    const worn = () =>
      get((g) => [g.wardrobe.worn ?? "", g.wardrobe.shirtWorn ?? ""]);
    const was = String(await worn());
    const before = await kit.texts("dresser");
    await kit.hold(await kit.cell("dresser", 2), null);
    check(
      (await kit.texts("dresser")) !== before && String(await worn()) === was,
      "dresser: a held finger on a hat shows its name and wears nothing",
    );
    await tap(label("dresser", "Wear"));
    check((await worn())[0] !== "", "dresser: a tap on Wear puts the hat on");
    // The dresser adds a cropped frame to the hat's picture; the Pack must still draw the whole cell.
    await kit.closeAll();
    await open("menu", { tab: "pack" });
    const size = await ev(() => {
      const { hat } = window.__game.scene.getScene("pack").worn;
      return [hat.visible, hat.frame.width, hat.frame.height].join();
    });
    check(
      size === "true,16,36",
      `dresser: the Pack draws the new hat on the head (${size})`,
    );
    await open("dresser", at);
    await tap(label("dresser", "Your things"));
    // Worn hat, worn shirt and trousers if any, then the pack: the smock is the last cell.
    const cells = await ev(
      () => window.__game.scene.getScene("dresser").entries.length,
    );
    const held = () =>
      ev(
        (a) =>
          window.__game.registry
            .get("state")
            .furniture.pieceAt(a.mapId, a.x, a.y).holds?.length ?? 0,
        at,
      );
    const n = await held();
    await tap(kit.cell("dresser", cells - 1));
    await tap(label("dresser", "Put away"));
    check((await held()) === n + 1, "dresser: a tap on Put away stores it");
    await tap(label("dresser", "In the dresser"));
    await tap(kit.cell("dresser", 0));
    await tap(label("dresser", "Take out"));
    check((await held()) === n, "dresser: a tap on Take out takes it");
  },

  async achievements() {
    await ev(async () => {
      const g = window.__game.registry.get("state");
      const { ACHIEVEMENTS } = await import("/src/core/achievements.ts");
      for (const a of ACHIEVEMENTS.filter((a) => a.hat).slice(0, 2))
        g.achievements.award(a.id);
    });
    await open("achievements");
    const hats = () => get((g) => g.wardrobe.list().length);
    const n = await hats();
    const at = await ev(() => {
      const s = window.__game.scene.getScene("achievements");
      return s.shown.findIndex(
        (a) => a.hat && s.state.achievements.has(a.id) && !s.owned(a),
      );
    });
    const before = await kit.texts("achievements");
    await kit.hold(await kit.cell("achievements", at), null);
    check(
      (await hats()) === n &&
        ((await kit.texts("achievements")) !== before || at === 0),
      "achievements: a held finger on a badge shows it and buys nothing",
    );
    await tap(label("achievements", "Buy", true));
    check((await hats()) === n + 1, "achievements: a tap on Buy buys the hat");
  },

  async equipment() {
    const ring = await ev(async () => {
      const g = window.__game.registry.get("state");
      const { RINGS } = await import("/src/core/equipment.ts");
      g.equipment.load(undefined);
      g.inventory.add(RINGS[0].id, 1);
      return RINGS[0].id;
    });
    await open("equipment");
    const worn = () => get((g) => g.equipment.worn().filter(Boolean).length);
    const cell = () =>
      ev(() => {
        const s = window.__game.scene.getScene("equipment");
        const spot = s.spots[3];
        return spot ? [spot.x + 32, spot.y + 32] : null;
      }).then((at) => kit.toPage("equipment", at));
    await holds("equipment", cell(), "a ring in the pack", worn);
    await tap(cell());
    check(
      (await worn()) === 1 && (await count(ring)) === 0,
      "equipment: a tap puts the ring on",
    );
    await tap(
      ev(() => {
        const s = window.__game.scene.getScene("equipment").spots[0];
        return [s.x + 32, s.y + 32];
      }).then((at) => kit.toPage("equipment", at)),
    );
    check(
      (await worn()) === 0 && (await count(ring)) === 1,
      "equipment: a tap on the worn ring takes it off",
    );
  },

  async journal() {
    await open("journal");
    const kept = () => get((g) => g.goals.pinned ?? "");
    await holds("journal", pic("journal", "^pin$"), "the map pin", kept);
    await get((g) => {
      delete g.goals.pinned;
    });
    await open("journal");
    await tap(label("journal", "    Keep on screen"));
    check((await kept()) !== "", "journal: a tap keeps the goal on screen");
    const before = await kit.texts("journal");
    await tap(label("journal", "Projects"));
    check(
      (await kit.texts("journal")) !== before &&
        (await ev(
          () => window.__game.scene.getScene("journal").section === "projects",
        )),
      "journal: a tap changes the tab",
    );
  },

  async collections() {
    await open("collections");
    const opened = () =>
      ev(() => !!window.__game.scene.getScene("collections").open);
    await holds(
      "collections",
      pic("collections", "ui-inset", 2),
      "a category's bar",
      opened,
    );
    await tap(label("collections", "Show"));
    check(await opened(), "collections: a tap on Show opens the category");
  },

  async profession() {
    await ev(() => {
      const s = window.__game.registry.get("state").skills;
      // Level 5 only: at level 10 the farm would put the second choice up over the next screen.
      while (s.level("farming") < 5) s.gain("farming", 50);
    });
    await open("profession");
    const chosen = () => get((g) => g.skills.saveProfessions());
    const before = JSON.stringify(await chosen());
    // The words stand on the card itself: there is no picture to hold.
    await tap(kit.toPage("profession", [280, 240]));
    check(
      JSON.stringify(await chosen()) !== before,
      "profession: a tap on a card chooses",
    );
  },

  async cave() {
    await get((g) => {
      g.cave.asked = true;
      g.cave.choice = undefined;
    });
    await open("cave-choice");
    const choice = () => get((g) => g.cave.save().choice ?? "");
    await holds(
      "cave-choice",
      pic("cave-choice", "ui-slot", 0),
      "a fruit",
      choice,
    );
    await tap(label("cave-choice", "Choose fruit bats"));
    check((await choice()) === "bats", "cave: a tap chooses the bats");
  },

  async cake() {
    await stage("cake-day-eve");
    await give([
      ["fried-egg", 1],
      ["salad", 1],
    ]);
    await open("cake");
    const table = () =>
      get((g) => [
        g.inventory.count("fried-egg"),
        g.inventory.count("salad"),
      ]).then(String);
    await holds("cake", kit.slotWith("cake", "fried-egg"), "a dish", table);
    const before = await table();
    await tap(label("cake", "Put on table"));
    check((await table()) !== before, "cake: a tap puts the dish on the table");
  },

  async fishing() {
    // A round has no panel (note 168): a tap that is over casts, and nothing but the line and its one word shows.
    await give([["hazel-rod", 1]]);
    await open("fishing", {
      rod: "hazel-rod",
      water: [2, 3, 4, 5],
      at: { x: 10, y: 10 },
    });
    const f = (src) =>
      ev(
        (src) =>
          new Function("f", `return ${src}`)(
            window.__game.scene.getScene("fishing"),
          ),
        src,
      );
    check((await f("f.phase")) === "wait", "fishing: a tap casts");
    check(
      (await f("f.frame.visible || !!f.card")) === false,
      "fishing: no panel stands by the water",
    );
    await ev(() => {
      const f = window.__game.scene.getScene("fishing");
      f.pending = { kind: "trash", item: "driftwood" };
      f.timer = 0;
    });
    await sleepMs(300);
    const spot = kit.toPage("fishing", [480, 300]);
    await tap(spot);
    check((await f("f.phase")) === "card", "fishing: a tap hauls it in");
    await sleepMs(900);
    await tap(spot);
    await sleepMs(300);
    check(
      !(await scene("fishing")) && (await scene("farm")),
      "fishing: a tap closes the card and the farm runs",
    );
  },

  async packrod() {
    await give([
      ["heron-rod", 1],
      ["plain-bait", 20],
      ["fine-bait", 5],
      ["moth-lure", 1],
    ]);
    await get((g) => g.tackle.load(undefined));
    await open("menu", { tab: "pack" }, "pack");
    const rig = () =>
      get((g) => {
        const r = g.tackle.rig("heron-rod");
        return [r.bait?.id ?? "", ...r.lures.map((l) => l.id)].join();
      });
    const cellOf = (id) =>
      ev((id) => {
        const s = window.__game.scene.getScene("pack");
        const i = s.state.inventory.save().findIndex((x) => x?.id === id);
        const b = s.cells[i].slot.hit.getBounds();
        return [b.centerX, b.centerY];
      }, id).then((at) => kit.toPage("pack", at));
    const fit = async (id) => {
      await tap(cellOf(id));
      await tap(cellOf("heron-rod"));
    };
    await fit("plain-bait");
    check(
      (await rig()) === "plain-bait" && (await count("plain-bait")) === 0,
      "pack rod: a tap puts the held bait on",
    );
    // What came off would stay in the hand: let go of it before the next stack.
    await fit("fine-bait");
    check(
      (await rig()) === "fine-bait" && (await count("plain-bait")) === 20,
      "pack rod: another bait swaps, the first comes back",
    );
    await tap(cellOf("plain-bait"));
    await fit("moth-lure");
    check(
      (await rig()) === "fine-bait,moth-lure" &&
        (await count("moth-lure")) === 0,
      "pack rod: a lure goes on",
    );
    const words = await kit.hold(cellOf("heron-rod"), null);
    check(
      /Fine Bait x5/.test(words) && (await rig()) === "fine-bait,moth-lure",
      `pack rod: a held finger shows what is on it (${words})`,
    );
    // The lift picked the rod up: put it down, then hold on past the words.
    await tap(cellOf("heron-rod"));
    const longHold = async () => {
      const [x, y] = await cellOf("heron-rod");
      const cdp = await p.context().newCDPSession(p);
      await cdp.send("Input.dispatchTouchEvent", {
        type: "touchStart",
        touchPoints: [{ x, y }],
      });
      await sleepMs(1800);
      await cdp.send("Input.dispatchTouchEvent", {
        type: "touchEnd",
        touchPoints: [],
      });
      await sleepMs(500);
    };
    await longHold();
    check(
      (await rig()) === "fine-bait" && (await count("moth-lure")) === 1,
      "pack rod: holding on takes the lure off",
    );
    await longHold();
    check(
      (await rig()) === "" && (await count("fine-bait")) === 5,
      "pack rod: and then the bait",
    );
  },

  async packrod() {
    await give([
      ["heron-rod", 1],
      ["plain-bait", 20],
      ["fine-bait", 5],
      ["moth-lure", 1],
    ]);
    await get((g) => g.tackle.load(undefined));
    await open("menu", { tab: "pack" }, "pack");
    const rig = () =>
      get((g) => {
        const r = g.tackle.rig("heron-rod");
        return [r.bait?.id ?? "", ...r.lures.map((l) => l.id)].join();
      });
    const cellOf = (id) =>
      ev((id) => {
        const s = window.__game.scene.getScene("pack");
        const i = s.state.inventory.save().findIndex((x) => x?.id === id);
        const b = s.cells[i].slot.hit.getBounds();
        return [b.centerX, b.centerY];
      }, id).then((at) => kit.toPage("pack", at));
    const fit = async (id) => {
      await tap(cellOf(id));
      await tap(cellOf("heron-rod"));
    };
    await fit("plain-bait");
    check(
      (await rig()) === "plain-bait" && (await count("plain-bait")) === 0,
      "pack rod: a tap puts the held bait on",
    );
    // What came off would stay in the hand: let go of it before the next stack.
    await fit("fine-bait");
    check(
      (await rig()) === "fine-bait" && (await count("plain-bait")) === 20,
      "pack rod: another bait swaps, the first comes back",
    );
    await tap(cellOf("plain-bait"));
    await fit("moth-lure");
    check(
      (await rig()) === "fine-bait,moth-lure" &&
        (await count("moth-lure")) === 0,
      "pack rod: a lure goes on",
    );
    const words = await kit.hold(cellOf("heron-rod"), null);
    check(
      /Fine Bait x5/.test(words) && (await rig()) === "fine-bait,moth-lure",
      `pack rod: a held finger shows what is on it (${words})`,
    );
    // The lift picked the rod up: put it down, then hold on past the words.
    await tap(cellOf("heron-rod"));
    const longHold = async () => {
      const [x, y] = await cellOf("heron-rod");
      const cdp = await p.context().newCDPSession(p);
      await cdp.send("Input.dispatchTouchEvent", {
        type: "touchStart",
        touchPoints: [{ x, y }],
      });
      await sleepMs(1800);
      await cdp.send("Input.dispatchTouchEvent", {
        type: "touchEnd",
        touchPoints: [],
      });
      await sleepMs(500);
    };
    await longHold();
    check(
      (await rig()) === "fine-bait" && (await count("moth-lure")) === 1,
      "pack rod: holding on takes the lure off",
    );
    await longHold();
    check(
      (await rig()) === "" && (await count("fine-bait")) === 5,
      "pack rod: and then the bait",
    );
  },

  async report() {
    await kit.closeAll();
    // A night with much to say, so there are two pages.
    const lines = await ev(async () => {
      const g = window.__game.registry.get("state");
      const { sleep } = await import("/src/core/sleep.ts");
      const { reportLines } = await import("/src/core/report.ts");
      const r = sleep(g, [], Math.random);
      r.newMail = 2;
      r.coopFinished = true;
      r.withered = 3;
      r.requestsLapsed = Array.from(
        { length: 30 },
        (_, i) => `Something long enough happened in the night, number ${i}.`,
      );
      return reportLines(r);
    });
    await open("report", { lines });
    const page = () => kit.texts("report");
    const zone = () =>
      ev(() => {
        const z = window.__game.scene
          .getScene("report")
          .children.list.find((o) => o.type === "Zone");
        return [z.x + 20, z.y + z.height / 2];
      }).then((at) => kit.toPage("report", at));
    await holds("report", zone(), "a news card", page);
    const before = await page();
    await tap(label("report", "More"));
    check((await page()) !== before, "report: a tap on More turns the page");
    await tap(label("report", "Start the day"));
    check(!(await scene("report")), "report: a tap starts the day");
  },

  async tailor() {
    await stage("hall-3");
    await give([
      ["cloth", 2],
      ["wool", 1],
    ]);
    await get((g) => {
      g.flags = [...(g.flags ?? []), "tailoring-open"];
    });
    await open("tailor", { mode: "sew" });
    const made = () => get((g) => g.wardrobe.listPieces("shirt").length);
    const slotOf = (id) =>
      ev((id) => {
        const s = window.__game.scene.getScene("tailor");
        const i = s.state.inventory.save().findIndex((x) => x?.id === id);
        const at = s.grid.at(i);
        return [at.x + 24, at.y + 24];
      }, id).then((at) => kit.toPage("tailor", at));
    await tap(slotOf("wool"));
    const spool = () =>
      ev(() => window.__game.scene.getScene("tailor").spool ?? "");
    check((await spool()) === "wool", "tailor: a tap spools the wool");
    await holds(
      "tailor",
      kit.slotWith("tailor", "wool"),
      "the spool slot",
      spool,
    );
    const n = await made();
    await tap(label("tailor", "Sew"));
    check((await made()) === n + 1, "tailor: a tap on Sew makes the shirt");

    // One thing for each of the six pots.
    const dyes = ["tomato", "pumpkin", "daffodil", "kale", "snowdrop", "grape"];
    await give(dyes.map((id) => [id, 1]));
    await get((g) => {
      g.wardrobe.setWorn("shirt", "shirt:plain-shirt");
    });
    await open("tailor", { mode: "dye" });
    const goods = () =>
      get((g, ids) => ids.map((id) => g.inventory.count(id)).join(), dyes);
    await holds("tailor", kit.slotWith("tailor", "tomato"), "a pot", goods);
    const before = await goods();
    await tap(label("tailor", "Dye"));
    check((await goods()) !== before, "tailor: a tap on Dye dyes the shirt");
  },

  async showing() {
    await stage("harvest-showing-eve");
    await give([
      ["parsnip", 3],
      ["egg", 3],
    ]);
    await open("festival", { mode: "panel", panel: "showing" });
    const table = () =>
      ev(() =>
        window.__game.scene
          .getScene("festival")
          .children.list.filter((o) => o.type === "Text" && /\/9$/.test(o.text))
          .map((o) => o.text)
          .join(),
      );
    const pack = (id) =>
      ev((id) => {
        const s = window.__game.registry.get("state").inventory.save();
        const i = s.findIndex((x) => x?.id === id);
        return [48 + (i % 12) * 50 + 24, i];
      }, id);
    const packAt = async (id) => {
      const [x, i] = await pack(id);
      const y = await ev(() => {
        const s = window.__game.scene.getScene("festival");
        return Math.min(
          ...s.children.list
            .filter(
              (o) => o.texture?.key?.startsWith("ui-slot") && o.scaleX === 3,
            )
            .map((o) => o.y),
        );
      });
      return kit.toPage("festival", [x, y + Math.floor(i / 12) * 50 + 24]);
    };
    await tap(packAt("parsnip"));
    check((await table()) === "1/9", "showing: a tap puts a good on the table");
    const place = () => kit.slotWith("festival", "parsnip");
    await holds("festival", place(), "a good on the table", table);
    await tap(place());
    check((await table()) === "0/9", "showing: a tap on the table takes back");
    await tap(packAt("parsnip"));
    await tap(packAt("egg"));
    await tap(label("festival", "Judge"));
    check(
      /points: place/.test(await kit.message("festival")),
      "showing: a tap on Judge scores the table",
    );
  },

  async lift() {
    await stage("hall-3");
    await get((g) => {
      g.mines.deepest = 10;
    });
    await open("lift");
    const up = () => scene("lift");
    await holds("lift", pic("lift", "rock|ore|node", 0), "a rock", up);
    await tap(label("lift", "5"));
    await sleepMs(2000);
    check(
      /mine/.test(await ev(() => window.__game.scene.getScene("farm").mapId)),
      "lift: a tap on floor 5 goes down",
    );
  },

  async cart() {
    await stage("hall-3");
    await open("cart", { from: "farm" });
    const up = () => scene("cart");
    await holds("cart", pic("cart", "^pin$"), "a pin", up);
    const name = await ev(
      () => window.__game.scene.getScene("cart").stops[0]?.name,
    );
    check(!!name, `cart: there is a stop (${name})`);
    const was = await ev(() => window.__game.scene.getScene("farm").mapId);
    await tap(label("cart", name));
    await sleepMs(2000);
    check(
      (await ev(() => window.__game.scene.getScene("farm").mapId)) !== was,
      "cart: a tap on a stop rides there",
    );
  },

  async chest() {
    await stage("hall-3");
    await ev(() => window.farmState({ map: "farm", entry: "start" }));
    await sleepMs(1500);
    await get((g) => {
      g.chests.load([
        ...g.chests.save(),
        {
          map: "farm",
          x: 40,
          y: 20,
          id: "big-chest",
          slots: [{ id: "wood", count: 20 }],
        },
      ]);
    });
    await open("chest", { mapId: "farm", x: 40, y: 20 });
    const card = () =>
      ev(() => window.__game.scene.getScene("chest").card.length > 0);
    await tap(label("chest", "Help"));
    check(await card(), "chest: a tap on Help opens the card");
    await tap(kit.toPage("chest", [480, 270]));
    check(!(await card()), "chest: a tap closes the card");
  },

  async animals() {
    await stage("hall-3");
    await ev(async () => {
      const g = window.__game.registry.get("state");
      const { setBuildingTier } = await import("/src/core/debug.ts");
      const { buyAnimal } = await import("/src/core/animals.ts");
      g.money = 99999;
      for (const [b, kind] of [
        ["coop", "chicken"],
        ["barn", "cow"],
      ]) {
        setBuildingTier(g, b, 2);
        for (let i = 0; i < 4; i++) buyAnimal(g, kind, `${kind}${i}`);
      }
    });
    await open("menu", { tab: "animals" }, "animals");
    const names = () => kit.texts("animals");
    await holds(
      "animals",
      pic("animals", "^(un)?petted$|^fed$|^hungry$", 0),
      "a mark on a card",
      names,
    );
    const before = await names();
    await tap(label("animals", "More"));
    check((await names()) !== before, "animals: a tap on More turns the page");
  },
};

try {
  await waitHooks(p);
  await kit.toFarm();
  await stage("hall-3");
  for (const [name, run] of Object.entries(CASES)) {
    if (!want(name)) continue;
    console.log(`-- ${name}`);
    try {
      await run();
    } catch (e) {
      check(false, `${name}: ${e.message.split("\n")[0]}`);
    }
  }
} finally {
  await b.close();
}
for (const e of errs) check(false, `page: ${e}`);
console.log(bad ? `${bad} failed` : "all ok");
process.exit(bad ? 1 : 0);
