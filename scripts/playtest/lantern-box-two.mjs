// A guest at a game box in a hosted game (notes 157 and 171): their own progress and their own
// letter, the time of day shown, the night closing the box, and the host's box untouched.
// The lantern box by default; BOX=cart-box is The Runaway Cart, which also loses the host mid
// ride and rejoins.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/lantern-box-two.mjs
// Two real game pages in ONE browser, bridged as in `animals-two.mjs`.
import { OUT, launch, sleepMs, GAME_URL } from "./lib.mjs";

const VIEW = { width: 960, height: 600 };
const BOXES = {
  "lantern-box": { state: "lanternState", x: 21, entry: "lantern_box" },
  "cart-box": { state: "cartState", x: 16, entry: "cart_box" },
};
const BOX = process.env.BOX ?? "lantern-box";
const AT = BOXES[BOX];
if (!AT) throw new Error(`BOX is one of ${Object.keys(BOXES).join(", ")}`);
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};
const inFarm = (page) =>
  page.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
async function toFarm(page) {
  for (let i = 0; i < 40; i++) {
    if (await inFarm(page)) break;
    await page.keyboard.press("Enter");
    await sleepMs(300);
  }
  await sleepMs(800);
}

const {
  b,
  p: host,
  errs,
} = await launch({ fresh: true, context: { viewport: VIEW } });
const gerrs = [];
try {
  const ctx = await b.newContext({ viewport: VIEW });
  const guest = await ctx.newPage();
  guest.on("pageerror", (e) => gerrs.push(e.message));
  await guest.addInitScript(() =>
    localStorage.setItem(
      "elderglen-settings",
      JSON.stringify({ version: 1, profile: "desktop", touchScheme: "stick" }),
    ),
  );
  // STILL=1 for the guest's page too, as `launch` does for the host's.
  if (process.env.STILL)
    await guest.addInitScript(() => {
      const Real = window.WebSocket;
      window.WebSocket = class extends Real {
        constructor(url, protocols) {
          if (/^vite/.test(String(protocols)))
            return Object.assign(new EventTarget(), { send() {} });
          super(url, protocols);
        }
      };
    });
  await guest.route(/\/src\/main\.ts/, async (route) => {
    const res = await route.fetch();
    const t = (await res.text()).replace(
      /new Phaser\.Game\(|new [\w$]+\.Game\(/,
      (m) => "window.__game = " + m,
    );
    await route.fulfill({ response: res, body: t });
  });
  await guest.goto(GAME_URL + "?new");
  await guest
    .waitForFunction(() => typeof window.farmDebug === "function", null, {
      timeout: 60000,
    })
    .catch(() => {});
  const FIND_MODULE = `(name) => {
  const hit = performance
    .getEntriesByType("resource")
    .map((e) => e.name)
    .find((n) => n.includes(name));
  return hit ?? "/src/" + name;
}`;
  await toFarm(host);
  await toFarm(guest);
  for (const pg of [host, guest])
    await pg.evaluate(`window.__mod = ${FIND_MODULE}`);

  // The bridge. Host page: a pipe whose sends go to the guest page; guest page: a WebSocket whose sends go to the host page.
  await guest.exposeFunction("__toHost", (text) =>
    host.evaluate((t) => window.__pipeIn(t), text),
  );
  await host.exposeFunction("__toGuest", (text) =>
    guest.evaluate((t) => window.__wsIn(t), text),
  );

  // The host hosts through the pipe.
  const startHost = () =>
    host.evaluate(async () => {
      const s = window.__game.scene.getScene("farm");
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
      const session = await startHostSession(s.state, {
        makePipe: () => pipe,
        announceName: "look",
        tickHz: 10,
      });
      setSession(session);
      window.farmState({ map: "farm", entry: "door", minutes: 600 });
    });
  await startHost();
  await sleepMs(1500);

  // Guest: join through the stand-in socket, take the host's farm, start on it.
  const join = (rejoinId) =>
    guest.evaluate(async (rejoinId) => {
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
      const client = await GuestClient.connect("ws://bridge", {
        name: "Ada",
        rejoinId,
      });
      const session = new GuestSession(client);
      const g = session.loadFarm();
      window.__game.registry.set("state", g);
      setSession(session);
      const at = session.spawnTile();
      window.__guestSession = session;
      try {
        // As the lobby does: a guest starts in their own home.
        window.__game.scene.start("farm", {
          map: "farm",
          entry: "start",
          ...at,
        });
      } catch (e) {
        return { at, err: String(e) };
      }
      return { at };
    }, rejoinId);
  const guestStart = await join();
  console.log("guest joined", JSON.stringify(guestStart));
  await sleepMs(3000);

  const scenes = () =>
    guest.evaluate(() =>
      window.__game.scene.getScenes(true).map((s) => s.scene.key),
    );
  const boxOpen = async () => (await scenes()).includes(BOX);
  const box = () => guest.evaluate((f) => window[f](), AT.state);
  const words = () =>
    guest.evaluate(
      (key) =>
        window.__game.scene
          .getScene(key)
          .children.list.filter((o) => o.type === "Text" && o.visible)
          .map((o) => o.text),
      BOX,
    );
  const key = async (code, wait = 400) => {
    await guest.keyboard.press(code);
    await sleepMs(wait);
  };
  const setHostClock = async (minutes) => {
    await host.evaluate((m) => {
      window.__game.registry.get("state").day.clock.minutes = m;
    }, minutes);
    await sleepMs(2500);
  };
  async function until(what, test, ms = 30000) {
    const end = Date.now() + ms;
    while (Date.now() < end) {
      if (await test()) return true;
      await sleepMs(200);
    }
    check(false, `timed out: ${what}`);
    return false;
  }
  async function openBox() {
    // A block body: what restart returns cannot be sent back from the page.
    await guest.evaluate((entry) => {
      window.__game.scene.getScene("farm").scene.restart({ map: "inn", entry });
    }, AT.entry);
    await sleepMs(1500);
    // The cart's entry is right before its box: face it, no walk needed.
    if (BOX === "cart-box") {
      await key("KeyW", 300);
      return key("KeyX", 1200);
    }
    await guest.evaluate((x) => void window.farmWalk(x, 18), AT.x);
    await sleepMs(2000);
    await guest.evaluate((x) => void window.farmWalk(x, 16), AT.x);
    await sleepMs(2000);
    await key("KeyX", 1200);
  }

  const hostNow = () =>
    host.evaluate(() => {
      const g = window.__game.registry.get("state");
      return JSON.stringify({
        ...g.day.clock,
        s: window.__game.scene.getScenes(true).map((s) => s.scene.key),
      });
    });
  // The host's clock stands while a box of words is up on their screen: close what comes up.
  async function closeHostWords(while_) {
    for (let i = 0; i < 30 && (await while_()); i++) {
      if ((await hostNow()).includes("dialogue"))
        await host.keyboard.press("Escape");
      await sleepMs(1000);
    }
  }

  async function lanternChecks() {
    await openBox();
    check(await boxOpen(), "the guest opens the box in the inn");
    const first = (await words()).find((t) => /\d:\d\d [ap]m/.test(t));
    check(!!first, `the menu shows the time (${first})`);
    await setHostClock(900);
    // The host sends the time on its own ticks.
    await until("the time follows the host's clock", async () =>
      (await words()).some((t) => t.startsWith("3:")),
    );
    await setHostClock(1450);
    check(
      (await words()).some((t) => t.includes("time for bed")),
      "past midnight it says so",
    );
    await guest.screenshot({
      path: `${OUT}/shots/lantern-guest-late-menu.png`,
    });
    await setHostClock(900);

    // The guest wins by the dev short cut; the host's box stays as it was.
    await key("Enter", 800);
    for (let lamp = 1; lamp <= 12; lamp++) {
      await until("ready", async () => (await box()).phase === "ready");
      await guest.evaluate(() => window.lanternSkip());
      await until(`lamp ${lamp}`, async () => (await box()).lamps === lamp);
    }
    await guest.screenshot({ path: `${OUT}/shots/lantern-guest-play.png` });
    await until("won", async () => (await box()).page === "won");
    await sleepMs(1500);
    const records = () =>
      host.evaluate(() => {
        const g = window.__game.registry.get("state");
        const id = g.players.ids.find((i) => i !== "p1");
        return {
          guest: g.players.get(id).lanternBox,
          host: g.players.get("p1").lanternBox,
          hostLetter: g.players.get("p1").mail.has("lantern-box-letter"),
          guestLetter: g.players.get(id).mail.has("lantern-box-letter"),
        };
      });
    const won = await records();
    check(won.guest.won, "the host keeps the guest's win for the guest");
    check(
      !won.host.won && !won.host.standard,
      "the host's own box is untouched",
    );

    // The day runs out with the guest in a game.
    await key("Enter", 800);
    await key("Enter", 800);
    check((await box()).page === "game", "the guest is playing again");
    await setHostClock(1550);
    await closeHostWords(boxOpen);
    console.log("host", await hostNow(), "guest", await scenes());
    await until("the night closes the box", async () => !(await boxOpen()));
    await sleepMs(4000);
    const after = await records();
    check(after.guestLetter, "the guest gets their own letter");
    check(!after.hostLetter, "the host gets none");
    check(
      await guest.evaluate(() =>
        window.__game.registry.get("state").mail.has("lantern-box-letter"),
      ),
      "the guest sees it in their own mail",
    );
  }

  async function cartChecks() {
    const cartBoxOf = () =>
      guest.evaluate(() => window.__game.registry.get("state").cartBox);
    const records = () =>
      host.evaluate(() => {
        const g = window.__game.registry.get("state");
        const id = g.players.ids.find((i) => i !== "p1");
        const of = (p) => ({
          box: g.players.get(p).cartBox,
          letter: g.players.get(p).mail.entry("cart-box-letter") ?? null,
        });
        return { guest: of(id), host: of("p1") };
      });
    const untouched = ({ host }) =>
      !host.box.won &&
      !host.box.standard &&
      !host.box.easier &&
      host.box.best === 0;
    const drive = (o) => guest.evaluate((o) => void window.cartDrive(o), o);
    // The bot of the other cart playtest presses for the rider.
    const ride = (clock) =>
      guest.evaluate(async (clock) => {
        const { solve } = await import("/tests/runawayCartBot.ts");
        const content = (await import("/src/content/runaway-cart.json"))
          .default;
        const { ride } = window.cartDrive({});
        let jumps = null;
        let next = 0;
        let release = 0;
        let steps = 0;
        let last = -1;
        const pilot = (cart) => {
          if (!jumps || cart.time < last) {
            const post = cart.post;
            const world = { ride, tuning: content.tuning, easy: false, post };
            jumps =
              solve({ ...world, bells: "ring" }).jumps ??
              solve(world).jumps ??
              [];
            next = 0;
            release = 0;
          }
          last = cart.time;
          const j = jumps[next];
          const down = !!j && cart.x >= j.x - 1e-9;
          if (down) {
            release = steps + j.hold;
            next++;
          }
          return { held: steps++ < release, pressed: down };
        };
        window.cartDrive({ pilot, clock, cannotLose: true });
      }, clock);
    const onPage = (page, ms) =>
      until(`page ${page}`, async () => (await box()).page === page, ms);
    // The first button of a title or a card: Enter.
    const enter = async (page) => {
      await sleepMs(700);
      await key("Enter");
      await onPage(page, 5000);
    };
    const timeSays = async (test, ms = 8000) => {
      const end = Date.now() + ms;
      while (Date.now() < end) {
        if ((await words()).some(test)) return true;
        await sleepMs(200);
      }
      return false;
    };
    const three = (t) => t.startsWith("3:");
    const click = async (words) => {
      await sleepMs(700); // a card takes no press at once
      const at = await guest.evaluate((words) => {
        const sc = window.__game.scene.getScene("cart-box");
        const c = sc.cameras.main;
        const o = sc.children.list.find(
          (o) => o.type === "Text" && o.visible && o.text === words,
        );
        if (!o) return null;
        const m = o.getCenter();
        return {
          x: c.x + c.width / 2 + (m.x - c.scrollX - c.width / 2) * c.zoom,
          y: c.y + c.height / 2 + (m.y - c.scrollY - c.height / 2) * c.zoom,
        };
      }, words);
      if (at) await guest.mouse.click(at.x, at.y);
      return !!at;
    };
    // Leave by its button: a ride is paused first, and a tally goes by the title.
    const leaveBox = async () => {
      if ((await box()).page === "game") await key("Escape");
      if (!(await click("Leave"))) {
        await click("Back to the title");
        await onPage("title", 5000);
        await click("Leave");
      }
      await until("Leave closes the box", async () => !(await boxOpen()), 5000);
    };

    await openBox();
    check(await boxOpen(), "the guest opens the box in the inn");
    const first = (await words()).find((t) => /\d:\d\d [ap]m/.test(t));
    check(!!first, `the title shows the time (${first})`);
    await setHostClock(900);
    check(
      await timeSays(three, 5000),
      "the title's time follows the host's clock",
    );

    // The endless line, for a best score; the ride stands nearly still for the time.
    await key("ArrowDown", 100);
    await enter("intro");
    await enter("game");
    await drive({ clock: 0.1, cannotLose: true });
    check(await timeSays(three), "while playing the time is shown");
    await setHostClock(960);
    check(
      await timeSays((t) => t.startsWith("4:")),
      "while playing the time follows the host's clock",
    );
    await setHostClock(1450);
    check(
      await timeSays((t) => t.includes("time for bed")),
      "past midnight it says so",
    );
    await guest.screenshot({ path: `${OUT}/shots/cart-guest-late.png` });
    await setHostClock(900);
    await ride(4);
    await until("a score", async () => (await box()).score > 20);
    await leaveBox();
    await sleepMs(500);
    const best = (await cartBoxOf()).best;
    check(best > 0, `the endless line leaves a best (${best})`);

    // A ride done and left: the run is kept and comes back.
    await openBox();
    await enter("intro");
    await enter("game");
    await ride(12);
    await onPage("tally", 60000);
    await leaveBox();
    await sleepMs(1000);
    let now = await records();
    check(
      now.guest.box.standard?.ride === 1 && now.guest.box.best === best,
      "the host keeps the guest's run and best",
    );
    check(untouched(now), "the host's own record is untouched");
    await openBox();
    check(
      (await words()).some((t) => t.startsWith("Go on: ride 2 of")),
      "the guest's kept run comes back",
    );

    // The last ride, set by hand in the box as it stands at the title, to the hay.
    await openBox();
    await guest.evaluate(() => {
      const { box } = window.__game.scene.getScene("cart-box");
      box.standard = { ...box.standard, ride: 5, post: -1 };
    });
    await enter("intro");
    await enter("game");
    await ride(12);
    await onPage("won", 60000);
    await sleepMs(1500);
    await guest.screenshot({ path: `${OUT}/shots/cart-guest-won.png` });
    now = await records();
    check(now.guest.box.won, "the host keeps the guest's win for the guest");
    check(untouched(now), "the host's own record is still untouched");

    // The day runs out with the guest in a ride.
    await leaveBox();
    await openBox();
    await enter("intro");
    await enter("game");
    await drive({ clock: 0.1, cannotLose: true });
    const day = await guest.evaluate(
      () => window.__game.registry.get("state").day.clock.day,
    );
    await setHostClock(1550);
    await closeHostWords(boxOpen);
    await until("the night closes the box", async () => !(await boxOpen()));
    await sleepMs(4000);
    now = await records();
    const morning = await host.evaluate(
      () => window.__game.registry.get("state").day.clock.day,
    );
    check(
      morning === day + 1,
      `the night passes for the host (day ${morning})`,
    );
    check(
      now.guest.box.standard?.lives === 3,
      "the night takes no life from the run",
    );
    const letter = now.guest.letter;
    check(
      letter?.state === "waiting" && letter.received === morning,
      "the guest gets their own letter the next morning",
    );
    check(!now.host.letter, "the host gets none");
    check(
      await guest.evaluate(() =>
        window.__game.registry.get("state").mail.has("cart-box-letter"),
      ),
      "the guest sees it in their own mail",
    );
    // One more night: no second letter.
    await setHostClock(1550);
    await closeHostWords(async () =>
      (await hostNow()).includes(`"day":${morning},`),
    );
    await sleepMs(3000);
    now = await records();
    check(
      now.guest.letter?.received === letter?.received &&
        now.guest.letter?.state === "waiting" &&
        !now.host.letter,
      "a night later it has not come again",
    );

    // The host leaves mid ride, past a signal post.
    await openBox();
    await enter("intro");
    await enter("game");
    await ride(4);
    await until("a signal post", async () => (await box()).post >= 0, 60000);
    await drive({ clock: 0.1 });
    await sleepMs(1000);
    const held = (await records()).guest.box;
    check(held.standard?.post >= 0, "the host has the run at the post");
    const id = await guest.evaluate(() => window.__guestSession.client.id);
    await host.evaluate(async () => {
      const { setSession } = await import(window.__mod("net/session.ts"));
      setSession(undefined);
    });
    await guest.evaluate(() => {
      window.__ws.close();
      window.__ws.onclose?.();
    });
    await sleepMs(1500);
    const left = await scenes();
    check(
      left.includes("title") && !left.includes(BOX),
      `the host leaving closes the box (${left})`,
    );
    const saved = await host.evaluate(async () => {
      const s = await import(window.__mod("core/save.ts"));
      const g = window.__game.registry.get("state");
      const back = s.deserialize(s.serialize(g));
      const id = back.players.ids.find((i) => i !== "p1");
      return back.players.get(id).cartBox;
    });
    check(
      JSON.stringify(saved) === JSON.stringify(held),
      `the host's save keeps the run at the post (ride ${saved.standard?.ride}, post ${saved.standard?.post}, lives ${saved.standard?.lives}), the best and the win`,
    );
    // Hosting the same farm again, as after loading it, and the same guest back.
    await startHost();
    await sleepMs(1500);
    const failed = await join(id).then(
      () => null,
      (e) => e.message.split("\n")[0],
    );
    check(!failed, `the guest rejoins the farm hosted again (${failed})`);
    if (failed) return;
    await sleepMs(3000);
    check(
      JSON.stringify(await cartBoxOf()) === JSON.stringify(held),
      "rejoined, the run, the best and the win come back",
    );
  }

  await (BOX === "cart-box" ? cartChecks() : lanternChecks());
} finally {
  for (const e of [...errs, ...gerrs]) check(false, `page error: ${e}`);
  await b.close();
}
console.log(bad ? `${bad} failed` : "all passed");
process.exit(bad ? 1 : 0);
