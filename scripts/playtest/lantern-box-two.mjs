// A guest at the lantern box in a hosted game (note 157): their own progress and their own
// letter, the time of day shown, the night closing the box, and the host's box untouched.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/lantern-box-two.mjs
// Two real game pages in ONE browser, bridged as in `animals-two.mjs`.
import { OUT, launch, sleepMs, GAME_URL } from "./lib.mjs";

const VIEW = { width: 960, height: 600 };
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
  const gerrs = [];
  guest.on("pageerror", (e) => gerrs.push(e.message));
  await guest.addInitScript(() =>
    localStorage.setItem(
      "elderglen-settings",
      JSON.stringify({ version: 1, profile: "desktop", touchScheme: "stick" }),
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
  await host.evaluate(async () => {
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
  await sleepMs(1500);

  // Guest: join through the stand-in socket, take the host's farm, start on it.
  const guestStart = await guest.evaluate(async () => {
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
    const at = session.spawnTile();
    window.__guestSession = session;
    try {
      // As the lobby does: a guest starts in their own home.
      window.__game.scene.start("farm", { map: "farm", entry: "start", ...at });
    } catch (e) {
      return { at, err: String(e) };
    }
    return { at };
  });
  console.log("guest joined", JSON.stringify(guestStart));
  await sleepMs(3000);

  const scenes = () =>
    guest.evaluate(() =>
      window.__game.scene.getScenes(true).map((s) => s.scene.key),
    );
  const boxOpen = async () => (await scenes()).includes("lantern-box");
  const box = () => guest.evaluate(() => window.lanternState());
  const words = () =>
    guest.evaluate(() =>
      window.__game.scene
        .getScene("lantern-box")
        .children.list.filter((o) => o.type === "Text" && o.visible)
        .map((o) => o.text),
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
    await guest.evaluate(() => {
      window.__game.scene
        .getScene("farm")
        .scene.restart({ map: "inn", entry: "lantern_box" });
    });
    await sleepMs(1500);
    await guest.evaluate(() => void window.farmWalk(21, 18));
    await sleepMs(2000);
    await guest.evaluate(() => void window.farmWalk(21, 16));
    await sleepMs(2000);
    await key("KeyX", 1200);
  }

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
  await guest.screenshot({ path: `${OUT}/shots/lantern-guest-late-menu.png` });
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
  check(!won.host.won && !won.host.standard, "the host's own box is untouched");

  // The day runs out with the guest in a game.
  await key("Enter", 800);
  await key("Enter", 800);
  check((await box()).page === "game", "the guest is playing again");
  await setHostClock(1550);
  const hostNow = () =>
    host.evaluate(() => {
      const g = window.__game.registry.get("state");
      return JSON.stringify({
        ...g.day.clock,
        s: window.__game.scene.getScenes(true).map((s) => s.scene.key),
      });
    });
  // The host's clock stands while a box of words is up on their screen: close what comes up.
  for (let i = 0; i < 30 && (await boxOpen()); i++) {
    if ((await hostNow()).includes("dialogue"))
      await host.keyboard.press("Escape");
    await sleepMs(1000);
  }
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
} finally {
  for (const e of [...errs, ...gerrs]) check(false, `page error: ${e}`);
  await b.close();
}
console.log(bad ? `${bad} failed` : "all passed");
process.exit(bad ? 1 : 0);
