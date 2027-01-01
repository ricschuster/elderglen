// Two players see the same farm animals (note 140 A4e): one JSON line per case with pass true/false.
//   node scripts/playtest/animals-two.mjs <out dir>
// Two real game pages in ONE browser (separate contexts): the first hosts, the second joins as a guest.
// The pages are bridged through Playwright: the host page gets an injected SocketPipe (src/net/pipe.ts)
// and the guest page a stand-in WebSocket, so the real Room, GuestClient and sessions run unchanged.
// a) the same animals in the same places, b) the host leaves and the guest takes over, c) the host
// comes back, d) the guest pushes an animal, e) the guest pets an animal. Real time, no stepping.
// Ends with a4e-two.png (both pages side by side) in art-source/build/review/.
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { launch, sleepMs, GAME_URL } from "./lib.mjs";

const out = process.argv[2] ?? "playtest-out";
fs.mkdirSync(out, { recursive: true });
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const REVIEW = `${ROOT}art-source/build/review`;
fs.mkdirSync(REVIEW, { recursive: true });
const log = (o) => console.log(JSON.stringify(o));
const VIEW = { width: 800, height: 560 };

const SPECIES = [
  "chicken",
  "chicken",
  "duck",
  "rabbit",
  "chicken",
  "duck",
  "rabbit",
  "chicken",
  "cow",
  "cow",
  "goat",
  "sheep",
  "sheep",
  "pig",
  "pig",
  "goat",
];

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

// The host: the usual launch. The guest: a second context of the same browser, set up the same way.
const {
  b,
  p: host,
  errs,
} = await launch({
  fresh: true,
  context: { viewport: VIEW },
});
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

// Host: the farm with animals out, hosting through the pipe.
await host.evaluate(
  async ({ SPECIES }) => {
    const s = window.__game.scene.getScene("farm");
    const a = s.state.animals;
    a.tier = 3;
    a.barnTier = 3;
    a.coopBuilt = true;
    a.barnBuilt = true;
    a.gates.coop = true;
    a.gates.barn = true;
    a.animals = SPECIES.map((species, i) => ({
      id: i + 1,
      species,
      name: `A${i + 1}`,
      age: 9,
      friendship: 0,
      mood: 100,
      fed: true,
      petted: false,
      outside: true,
      coat: 0,
      fresh: false,
      lay: 0,
      grazed: false,
    }));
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
  },
  { SPECIES },
);
const enter = (page, map, minutes) =>
  page.evaluate(
    ({ map, minutes }) => {
      const s = window.__game.scene.getScene("farm");
      s.controls.vector = () => ({ x: 0, y: 0 });
      for (const o of window.__game.scene.getScenes(true))
        if (o.scene.key !== "farm") o.scene.stop();
      if (s.scene.isPaused()) s.scene.resume();
      window.__game.registry.set("worldZoom", 220);
      window.farmState({ map, entry: "door", minutes });
    },
    { map, minutes },
  );
await enter(host, "farm", 600);
// The first map a host walks into shows "Others can join at ..." in a box over the paused farm.
// Wait for it and close it, as a player does: nothing moves on a paused farm.
const boxShown = await host
  .waitForFunction(
    () => window.__game.scene.getScene("farm").scene.isPaused(),
    null,
    { timeout: 10000 },
  )
  .then(
    () => true,
    () => false,
  );
await host.evaluate(() => {
  window.__game.scene.stop("dialogue");
  window.__game.scene.getScene("farm").scene.resume();
});
log({ case: "0-host-reads-address", boxShown, pass: boxShown });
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
log({ guestStart });
await sleepMs(2500);
{
  const home = await guest.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    const r = { map: s.mapId, active: window.__game.scene.isActive("farm") };
    s.scene.restart({ map: "farm", entry: "start" });
    return r;
  });
  log({
    case: "0-guest-starts-at-home",
    ...home,
    pass: home.active && home.map.startsWith("house@") && !gerrs.length,
  });
}
await sleepMs(2500);
log({
  guestNow: await guest.evaluate(() => {
    const s = window.__game.scene.getScene("farm");
    return {
      scenes: window.__game.scene.getScenes(true).map((o) => o.scene.key),
      map: s.mapId,
      net: s.net?.role,
      animals: s.state.animals.animals.length,
      out: s.state.animals.animals.filter((a) => a.outside).length,
      built: [s.state.animals.coopBuilt, s.state.animals.tier],
      herd: !!s.animalHerd,
    };
  }),
  gerrs,
});

// Helpers inside both pages: a per-frame sampler (largest one-frame jump, distance walked), and herd reads.
const HELP = () => {
  const S = () => window.__game.scene.getScene("farm");
  const T = (window.__t = { S, maxJump: 0, walked: 0, last: new Map() });
  T.reset = () => {
    T.maxJump = 0;
    T.walked = 0;
    T.last = new Map();
  };
  const frame = () => {
    const h = S().animalHerd;
    if (h && h.map === S().mapId) {
      const seen = new Set();
      for (const a of h.actors.values()) {
        seen.add(a.id);
        const l = T.last.get(a.id);
        if (l) {
          const d = Math.hypot(a.x - l.x, a.y - l.y);
          if (d < 200) {
            T.maxJump = Math.max(T.maxJump, d);
            T.walked += d;
          }
        }
        T.last.set(a.id, { x: a.x, y: a.y });
      }
      for (const id of [...T.last.keys()]) if (!seen.has(id)) T.last.delete(id);
    }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  T.herd = () => {
    const h = S().animalHerd;
    return {
      map: S().mapId,
      role: h?.role,
      n: h?.actors.size ?? 0,
      pos: Object.fromEntries(
        [...(h?.actors.values() ?? [])].map((a) => [a.id, [a.x, a.y, a.mode]]),
      ),
    };
  };
};
await host.evaluate(HELP);
await guest.evaluate(HELP);
const herds = async () => [
  await host.evaluate(() => window.__t.herd()),
  await guest.evaluate(() => window.__t.herd()),
];
/** Largest distance (pixels) between the two pages' drawn animals, and how many were compared. */
const gap = (h, g) => {
  let max = 0;
  let n = 0;
  for (const [id, [x, y]] of Object.entries(h.pos)) {
    const o = g.pos[id];
    if (!o) continue;
    n++;
    max = Math.max(max, Math.hypot(x - o[0], y - o[1]));
  }
  return { max: Math.round(max * 10) / 10, n };
};
const TILE = 16;

// a) the same animals in the same places.
let aOk = true;
let aMax = 0;
let aN = 0;
let roles = "";
await sleepMs(10000);
for (let i = 0; i < 10; i++) {
  const [h, g] = await herds();
  const d = gap(h, g);
  roles = `${h.role}/${g.role}`;
  aMax = Math.max(aMax, d.max);
  aN = Math.max(aN, d.n);
  if (d.max > 1.5 * TILE || d.n < SPECIES.length - 2) aOk = false;
  await sleepMs(2000);
}
log({
  case: "a-same-places",
  maxGapPx: aMax,
  compared: aN,
  roles,
  pass: aOk && roles === "runner/follower",
});

// b) the host leaves for the house: the guest takes over.
await host.evaluate(() => window.__t.reset());
await guest.evaluate(() => window.__t.reset());
await enter(host, "house", 600);
await sleepMs(12000);
const gb = await guest.evaluate(() => ({
  ...window.__t.herd(),
  maxJump: window.__t.maxJump,
  walked: window.__t.walked,
}));
log({
  case: "b-host-leaves",
  role: gb.role,
  maxJumpPx: Math.round(gb.maxJump * 10) / 10,
  walkedPx: Math.round(gb.walked),
  animals: gb.n,
  pass:
    gb.role === "runner" &&
    gb.maxJump <= TILE &&
    gb.walked > 40 &&
    gb.n >= SPECIES.length - 2,
});

// c) the host comes back: it runs the herd from the guest's rows.
await guest.evaluate(() => window.__t.reset());
await enter(host, "farm", 600);
await host.evaluate(() => window.__t.reset());
await sleepMs(7000);
const [hc, gc] = await herds();
const gcj = await guest.evaluate(() => ({
  maxJump: window.__t.maxJump,
  walked: window.__t.walked,
}));
await sleepMs(4000);
const [hc2, gc2] = await herds();
const hcj = await host.evaluate(() => ({
  maxJump: window.__t.maxJump,
  walked: window.__t.walked,
}));
const dc = gap(hc2, gc2);
log({
  case: "c-host-returns",
  roles: `${hc.role}/${gc.role}`,
  gapPx: dc.max,
  compared: dc.n,
  guestMaxJumpPx: Math.round(gcj.maxJump * 10) / 10,
  hostMaxJumpPx: Math.round(hcj.maxJump * 10) / 10,
  hostWalkedPx: Math.round(hcj.walked),
  pass:
    hc.role === "runner" &&
    gc.role === "follower" &&
    dc.max <= 1.5 * TILE &&
    dc.n >= SPECIES.length - 2 &&
    gcj.maxJump <= TILE &&
    hcj.maxJump <= TILE &&
    hcj.walked > 40,
});

// Where a resting animal on the guest page has three free tiles behind it (the lane the guest comes by).
const FIND = () => {
  const T = window.__t;
  const s = T.S();
  const free = (x, y) =>
    x >= 0 &&
    y >= 0 &&
    x < s.map.width &&
    y < s.map.height &&
    !s.tileBlocked(x, y) &&
    !s.map.exitAt(x, y) &&
    !s.store.soil.plotAt(x, y)?.crop;
  const tiles = [...s.animalHerd.actors.values()].map((a) => ({
    id: a.id,
    x: Math.floor(a.x / 16),
    y: Math.floor((a.y - 1) / 16),
    mode: a.mode,
    cell: a.cell,
  }));
  for (const a of tiles) {
    if (a.mode !== "rest" || a.cell > 16) continue;
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ]) {
      let ok = free(a.x + dx, a.y + dy) && free(a.x - dx, a.y - dy);
      for (let i = 1; i <= 3 && ok; i++) {
        const x = a.x - dx * i;
        const y = a.y - dy * i;
        if (
          !free(x, y) ||
          tiles.some((o) => o.id !== a.id && o.x === x && o.y === y)
        )
          ok = false;
      }
      if (ok) return { id: a.id, x: a.x, y: a.y, dx, dy };
    }
  }
  return undefined;
};

// d) the guest pushes an animal.
let d = { pass: false, note: "no spot" };
for (let tries = 0; tries < 6; tries++) {
  const spot = await guest.evaluate(FIND);
  if (!spot) {
    await sleepMs(1500);
    continue;
  }
  await guest.evaluate((sp) => {
    const s = window.__t.S();
    s.pos = {
      x: (sp.x - sp.dx * 3 + 0.5) * 16,
      y: (sp.y - sp.dy * 3 + 0.5) * 16 + 3,
    };
    s.controls.vector = () => ({ x: 0, y: 0 });
  }, spot);
  await sleepMs(500);
  const start = await guest.evaluate((sp) => {
    const s = window.__t.S();
    const a = s.animalHerd.actors.get(sp.id);
    window.__t.dStart = { x: a.x, y: a.y };
    s.controls.vector = () => ({ x: sp.dx, y: sp.dy });
    return { x: a.x, y: a.y };
  }, spot);
  await sleepMs(3500);
  const end = await guest.evaluate((sp) => {
    const s = window.__t.S();
    s.controls.vector = () => ({ x: 0, y: 0 });
    const a = s.animalHerd.actors.get(sp.id);
    const along =
      (s.pos.x - (sp.x + 0.5) * 16) * sp.dx +
      (s.pos.y - 3 - (sp.y + 0.5) * 16) * sp.dy;
    return {
      x: a.x,
      y: a.y,
      along: Math.round(along),
      role: s.animalHerd.role,
    };
  }, spot);
  await sleepMs(500);
  const [hh, gg] = await herds();
  const moved = Math.hypot(end.x - start.x, end.y - start.y) > 8;
  const passed = end.along > 1;
  const same =
    Math.hypot(
      hh.pos[spot.id][0] - gg.pos[spot.id][0],
      hh.pos[spot.id][1] - gg.pos[spot.id][1],
    ) <=
    1.5 * TILE;
  d = {
    case: "d-guest-pushes",
    id: spot.id,
    animalMoved: moved,
    guestPassed: passed,
    samePlaceOnBoth: same,
    pass: (moved || passed) && same,
  };
  if (d.pass || tries === 5) break;
}
log(d);

// e) the guest pets an animal: the friendship rises once on the host.
let e = { case: "e-guest-pets", pass: false, note: "no spot" };
for (let tries = 0; tries < 8; tries++) {
  const spot = await guest.evaluate(FIND);
  if (!spot) {
    await sleepMs(1500);
    continue;
  }
  const dir = { 1: "right", "-1": "left" };
  await guest.evaluate((sp) => {
    const s = window.__t.S();
    s.pos = { x: (sp.x - sp.dx + 0.5) * 16, y: (sp.y - sp.dy + 0.5) * 16 + 3 };
    s.facing =
      sp.dx === 1
        ? "right"
        : sp.dx === -1
          ? "left"
          : sp.dy === 1
            ? "down"
            : "up";
    s.controls.vector = () => ({ x: 0, y: 0 });
  }, spot);
  void dir;
  await sleepMs(600);
  const near = await guest.evaluate((sp) => {
    const a = window.__t.S().animalHerd.actors.get(sp.id);
    const s = window.__t.S();
    const me = s.hereTile();
    const t = { x: Math.floor(a.x / 16), y: Math.floor((a.y - 1) / 16) };
    return (
      Math.max(Math.abs(t.x - me.x), Math.abs(t.y - me.y)) <= 1 &&
      a.mode !== "walk"
    );
  }, spot);
  if (!near) continue;
  const before = await host.evaluate((id) => {
    const an = window.__game.registry
      .get("state")
      .animals.animals.find((x) => x.id === id);
    return { f: an.friendship, petted: an.petted };
  }, spot.id);
  await guest.evaluate(() => window.__t.S().action());
  await sleepMs(900);
  const mid = await host.evaluate((id) => {
    const an = window.__game.registry
      .get("state")
      .animals.animals.find((x) => x.id === id);
    return { f: an.friendship, petted: an.petted };
  }, spot.id);
  await guest.evaluate(() => window.__t.S().action());
  await sleepMs(900);
  const after = await host.evaluate((id) => {
    const an = window.__game.registry
      .get("state")
      .animals.animals.find((x) => x.id === id);
    return { f: an.friendship, petted: an.petted };
  }, spot.id);
  e = {
    case: "e-guest-pets",
    id: spot.id,
    before,
    mid,
    after,
    pass: mid.petted && !before.petted && mid.f > before.f && after.f === mid.f,
  };
  break;
}
log(e);

// The picture: both players stand by the same animals, pages side by side (host left, guest right).
const spotAt = await guest.evaluate(FIND);
if (spotAt) {
  for (const [pg, off] of [
    [host, 3],
    [guest, 3],
  ])
    await pg.evaluate(
      ({ sp, off }) => {
        const s = window.__t.S();
        s.pos = {
          x: (sp.x - sp.dx * off + 0.5) * 16,
          y: (sp.y - sp.dy * off + 0.5) * 16 + 3,
        };
        s.message = "";
      },
      { sp: spotAt, off },
    );
  await sleepMs(2500);
}
const shot = async (page) =>
  (await page.screenshot({ type: "png" })).toString("base64");
const hb = await shot(host);
const gb64 = await shot(guest);
const view = await b.newPage({ viewport: { width: 1600, height: 560 } });
await view.setContent(
  `<body style="margin:0;display:flex;background:#000"><img src="data:image/png;base64,${hb}"><img src="data:image/png;base64,${gb64}"></body>`,
);
await view.screenshot({ path: `${REVIEW}/a4e-two.png` });
await view.close();
const bad = [...errs, ...gerrs].filter((m) => !/favicon/.test(m));
log({ case: "errors", errors: bad.slice(0, 5), pass: bad.length === 0 });
await b.close();
