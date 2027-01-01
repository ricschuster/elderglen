// A guest on the picture screens (note 167), by finger: hats, rings, furnace, sewing machine, Cake Day
// table and journal, checked in the host's own record of the guest.
//   node scripts/playtest/visual-screens-two.mjs
// Two real game pages in ONE browser, bridged as in `animals-two.mjs`. Exits 1 on a failed check.
import { launch, sleepMs, waitHooks, GAME_URL } from "./lib.mjs";
import { touchKit } from "./visual-lib.mjs";

const VIEW = { width: 960, height: 540 };
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const {
  b,
  p: host,
  errs,
} = await launch({ fresh: true, context: { viewport: VIEW } });
const gerrs = [];
try {
  const ctx = await b.newContext({ viewport: VIEW, hasTouch: true });
  const guest = await ctx.newPage();
  guest.on("pageerror", (e) => gerrs.push(e.message));
  await guest.addInitScript(() =>
    localStorage.setItem(
      "elderglen-settings",
      JSON.stringify({ version: 1, profile: "touch", touchScheme: "tap" }),
    ),
  );
  await guest.route(/\/src\/main\.ts/, async (route) => {
    const res = await route.fetch();
    const t = (await res.text()).replace(
      /new Phaser\.Game\(|new [\w$]+\.Game\(/,
      (m) => "window.__game = " + m,
    );
    await route.fulfill({ response: res, body: t });
  });
  await guest.goto(GAME_URL + "?new");
  await guest.waitForFunction(
    () => typeof window.farmDebug === "function",
    null,
    { timeout: 60000 },
  );
  await waitHooks(host);
  const hostKit = await touchKit(host, check);
  const kit = await touchKit(guest, check);
  await hostKit.toFarm();
  await kit.toFarm();
  const FIND = `(name) => performance.getEntriesByType("resource").map((e) => e.name).find((n) => n.includes(name)) ?? "/src/" + name`;
  for (const pg of [host, guest]) await pg.evaluate(`window.__mod = ${FIND}`);
  await guest.exposeFunction("__toHost", (text) =>
    host.evaluate((t) => window.__pipeIn(t), text),
  );
  await host.exposeFunction("__toGuest", (text) =>
    guest.evaluate((t) => window.__wsIn(t), text),
  );

  // The host: Cake Day at one o'clock, with the furnace and the sewing machine open, hosting.
  await host.evaluate(() => window.farmStage("cake-day-eve"));
  await sleepMs(2500);
  await host.evaluate(async () => {
    const s = window.__game.scene.getScene("farm");
    const g = s.state;
    g.day.restore(g.day.clock.day + 1, g.day.energy.max, 13 * 60);
    g.furnace.gifted = true;
    g.flags = [...(g.flags ?? []), "tailoring-open"];
    const events = { current: undefined };
    window.__pipeIn = (t) => events.current.onMessage(1, t);
    const pipe = {
      async listen(_port, ev) {
        events.current = ev;
        return { port: 4242, address: "127.0.0.1" };
      },
      send: (_c, text) => void window.__toGuest(text),
      close() {},
      announce() {},
      async stop() {},
    };
    const { startHostSession, setSession } = await import(
      window.__mod("net/session.ts")
    );
    const session = await startHostSession(g, {
      makePipe: () => pipe,
      announceName: "look",
      tickHz: 10,
    });
    setSession(session);
  });
  await sleepMs(1500);

  const id = await guest.evaluate(async () => {
    class Bridge {
      static OPEN = 1;
      readyState = 0;
      constructor() {
        window.__ws = this;
        setTimeout(() => {
          this.readyState = 1;
          this.onopen?.({});
        }, 0);
      }
      send(text) {
        void window.__toHost(text);
      }
      close() {
        this.readyState = 3;
      }
    }
    window.WebSocket = Bridge;
    window.__wsIn = (text) => window.__ws.onmessage?.({ data: text });
    const { GuestClient } = await import(window.__mod("net/client.ts"));
    const { GuestSession, setSession } = await import(
      window.__mod("net/session.ts")
    );
    const client = await GuestClient.connect("ws://bridge", { name: "Ada" });
    const session = new GuestSession(client);
    const g = session.loadFarm();
    window.__game.registry.set("state", g);
    setSession(session);
    window.__game.scene.start("farm", {
      map: "farm",
      entry: "start",
      ...session.spawnTile(),
    });
    return client.id;
  });
  await sleepMs(3000);

  /** The host's record of the guest, and the guest's own copy, read with the same function. */
  const read = (page, fn) =>
    page.evaluate(
      ([fn, id]) =>
        new Function("p", `return (${fn})(p)`)(
          window.__game.registry.get("state").players.get(id),
        ),
      [fn.toString(), id],
    );
  const both = async (fn) => [await read(host, fn), await read(guest, fn)];
  const agree = async (fn, test, what) => {
    let h, g;
    for (let i = 0; i < 20; i++) {
      [h, g] = await both(fn);
      if (test(h) && test(g)) return check(true, what);
      await sleepMs(250);
    }
    check(false, `${what} (host ${h}, guest ${g})`);
  };
  /** How far the last record got, for a failed wait: the host's ticks, and the records that reached the guest. */
  const delivery = async () => {
    const ticks = () =>
      host.evaluate(async () => {
        const { currentSession } = await import(window.__mod("net/session.ts"));
        return currentSession()?.host.ticks;
      });
    const before = await ticks();
    await sleepMs(1000);
    const got = await guest.evaluate(async () => {
      const { currentSession } = await import(window.__mod("net/session.ts"));
      const log = currentSession()?.client.log ?? [];
      const recs = log.filter((m) => m.t === "player");
      const last = recs.at(-1)?.rec;
      const farms = log.filter((m) => m.t === "farm").length;
      return `guest got ${log.length} messages, ${farms} farms, ${recs.length} records, the last with hats ${last?.wardrobe?.owned} and pack ${last?.inventory?.map((s) => s?.id).filter(Boolean)}`;
    });
    return `host ticks ${before} then ${await ticks()}; ${got}; page errors ${[...errs, ...gerrs].join(" | ") || "none"}`;
  };
  /** Put things in the guest's record on the host and wait until the guest has them. */
  const give = async (items, hats = []) => {
    await host.evaluate(
      ([id, items, hats]) => {
        const p = window.__game.registry.get("state").players.get(id);
        for (const [item, n] of items) p.inventory.add(item, n);
        for (const h of hats) p.inventory.add(`hat:${h}`);
      },
      [id, items, hats],
    );
    const has = () =>
      guest.evaluate(
        ([items, hats]) => {
          const g = window.__game.registry.get("state");
          return (
            items.every(([item]) => g.inventory.count(item) > 0) &&
            hats.every((h) => g.inventory.count(`hat:${h}`) > 0)
          );
        },
        [items, hats],
      );
    for (let i = 0; i < 40 && !(await has()); i++) await sleepMs(250);
    if (!(await has()))
      check(
        false,
        `the guest has not got ${items} ${hats} (${await delivery()})`,
      );
  };
  /** Stand the guest on a tile of a map. */
  const goto = async (map, x, y) => {
    await kit.closeAll();
    await guest.evaluate(
      ([map, x, y]) => {
        window.__game.scene
          .getScene("farm")
          .scene.restart({ map, entry: "start", x, y });
      },
      [map, x, y],
    );
    await sleepMs(2500);
  };
  /** Open a shared screen as the Action button does: the host is asked first. */
  const shared = async (x, y, scene) => {
    await guest.evaluate(
      ([x, y]) =>
        void window.__game.scene.getScene("farm").guestSharedScreen({ x, y }),
      [x, y],
    );
    for (let i = 0; i < 25 && !(await kit.scene(scene)); i++)
      await sleepMs(200);
    await sleepMs(700);
    if (!(await kit.scene(scene)))
      throw new Error(
        `${scene} did not open: ${await guest.evaluate(() => window.__game.scene.getScene("farm").message)}`,
      );
  };

  const CASES = {
    async hats() {
      await give([], ["straw-boater", "clay-cap"]);
      // The farm house dresser, opened from the tile below: the guest's moves are intents.
      const at = await host.evaluate(async () => {
        const { homeDresser } = await import("/src/core/dresser.ts");
        const g = window.__game.registry.get("state");
        const d = homeDresser(g, g.players.localId);
        return { mapId: "house", x: d.x, y: d.y };
      });
      await goto("house", at.x, at.y + 1);
      await shared(at.x, at.y, "dresser");
      await kit.tap(kit.label("dresser", "Your things"));
      await kit.tap(kit.cell("dresser", 0));
      await kit.tap(kit.label("dresser", "Put away"));
      const held = () =>
        guest.evaluate(
          (a) =>
            window.__game.registry
              .get("state")
              .furniture.pieceAt(a.mapId, a.x, a.y)?.holds?.length ?? 0,
          at,
        );
      for (let i = 0; i < 40 && !(await held()); i++) await sleepMs(250);
      check(
        (await held()) > 0,
        "hats: the guest's Put away reaches the dresser",
      );
      await kit.tap(kit.label("dresser", "In the dresser"));
      await kit.tap(kit.cell("dresser", 0));
      await kit.tap(kit.label("dresser", "Wear"));
      await agree(
        (p) => p.wardrobe.worn ?? "",
        (v) => v !== "",
        "hats: the guest wears it from the dresser, on both sides",
      );
    },

    async equipment() {
      await give([["small-glow-ring", 1]]);
      await kit.open("equipment");
      await kit.tap(
        guest
          .evaluate(() => {
            const s = window.__game.scene.getScene("equipment").spots[3];
            return s ? [s.x + 32, s.y + 32] : null;
          })
          .then((at) => kit.toPage("equipment", at)),
      );
      await sleepMs(1500);
      await agree(
        (p) => p.equipment.worn().filter(Boolean).length,
        (v) => v === 1,
        "equipment: the guest's ring is on, on both sides",
      );
    },

    async furnace() {
      await give([
        ["copper-ore", 5],
        ["coal", 1],
      ]);
      await goto("farm", 60, 14);
      await shared(60, 13, "furnace");
      await kit.tap(kit.label("furnace", "Smelt", false, 1));
      await sleepMs(1000);
      const job = () =>
        window.__game.registry.get("state").furnace.job?.count ?? 0;
      check(
        (await host.evaluate(job)) === 1 && (await guest.evaluate(job)) === 1,
        `furnace: the guest lights it (${await kit.message("furnace")})`,
      );
    },

    async tailor() {
      await give([
        ["cloth", 1],
        ["wool", 1],
      ]);
      await goto("hatter", 7, 35);
      await shared(7, 34, "tailor");
      await kit.tap(
        guest
          .evaluate(() => {
            const s = window.__game.scene.getScene("tailor");
            const i = s.state.inventory
              .save()
              .findIndex((x) => x?.id === "wool");
            const at = s.grid.at(i);
            return [at.x + 24, at.y + 24];
          })
          .then((at) => kit.toPage("tailor", at)),
      );
      await kit.tap(kit.label("tailor", "Sew"));
      await agree(
        (p) => p.wardrobe.listPieces("shirt").join(),
        (v) => v.includes("plain-shirt"),
        "tailor: the guest's shirt, on both sides",
      );
    },

    async cake() {
      await give([["fried-egg", 1]]);
      // The festival begins once everyone is on its ground.
      await hostKit.closeAll();
      await host.evaluate(() => {
        window.__game.scene
          .getScene("farm")
          .scene.restart({ map: "hearthwell", entry: "start", x: 21, y: 64 });
      });
      await goto("hearthwell", 22, 63);
      await kit.open("cake");
      await kit.tap(kit.label("cake", "Put on table"));
      await sleepMs(1000);
      const said = (await kit.scene("cake"))
        ? await kit.message("cake")
        : "closed";
      await agree(
        (p) => p.inventory.count("fried-egg"),
        (v) => v === 0,
        `cake: the guest's dish is on the table (${said})`,
      );
    },

    async fishing() {
      // The whole round on the guest's own screen (note 168); the bite and the catch are the host's.
      await give([["hazel-rod", 1]]);
      await goto("delta", 61, 32);
      const fish = (src) =>
        guest.evaluate(
          (src) =>
            new Function("f", `return ${src}`)(
              window.__game.scene.getScene("fishing"),
            ),
          src,
        );
      const until = async (src) => {
        for (let i = 0; i < 60 && !(await fish(src)); i++) await sleepMs(100);
        return fish(src);
      };
      const cast = () =>
        guest.evaluate(() => {
          const f = window.__game.scene.getScene("farm");
          const bag = f.state.inventory.save();
          f.select(bag.findIndex((x) => x?.id === "hazel-rod"));
          f.facing = "right";
          f.use();
        });
      // The catches are the farm's, not one player's.
      const caught = (page) =>
        page.evaluate(() => window.__game.registry.get("state").fishing.total);
      const before = await caught(host);
      await cast();
      check(
        await until("f.hostBite?.kind === 'fish'"),
        "fishing: the host says what bites on the guest's line",
      );
      check(
        await until("f.phase === 'hook'"),
        "fishing: the bite comes after a wait of the guest's own",
      );
      const spot = kit.toPage("fishing", [480, 300]);
      await kit.tap(spot);
      check(await until("f.phase === 'fight'"), "fishing: a tap hooks it");
      await fish("f.fight.state = 'caught'");
      check(await until("f.phase === 'card'"), "fishing: the card shows");
      await sleepMs(900);
      await kit.tap(spot);
      // The guest's copy of the shared log is refreshed only on joining and each morning, so ask the host.
      await sleepMs(1000);
      const now = await caught(host);
      check(
        now === before + 1,
        `fishing: the host counts the catch (${before} to ${now})`,
      );
      check(
        !(await kit.scene("fishing")) && (await kit.scene("farm")),
        "fishing: then the guest stands on the bank",
      );
      await cast();
      await until("f.hostBite");
      await kit.tap(spot);
      await sleepMs(600);
      check(
        !(await kit.scene("fishing")) && (await kit.scene("farm")),
        "fishing: a tap takes the line in",
      );
    },

    async journal() {
      await kit.open("journal");
      const before = await kit.texts("journal");
      await kit.tap(kit.label("journal", "Projects"));
      check(
        (await kit.texts("journal")) !== before,
        "journal: the guest opens it and changes the tab",
      );
      await kit.tap(kit.label("journal", "Goals"));
      await kit.tap(kit.label("journal", "    Keep on screen"));
      await sleepMs(1500);
      check(
        await guest.evaluate(
          () => !!window.__game.registry.get("state").goals.pinned,
        ),
        "journal: the guest's kept goal stays",
      );
    },
  };

  const only = process.env.ONLY?.split(",");
  for (const [name, run] of Object.entries(CASES)) {
    if (only && !only.includes(name)) continue;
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
for (const e of [...errs, ...gerrs]) check(false, `page: ${e}`);
console.log(bad ? `${bad} failed` : "all ok");
process.exit(bad ? 1 : 0);
