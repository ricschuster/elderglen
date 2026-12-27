// Every tap answers (note 148): on a saved farm, in every map the farmer can reach, each person, counter, sign and way out is
// tapped on its foot, its upper half and its name, with nothing, a rod and an egg in hand. What must hold:
//   lost    a tool, rod, weapon or ring never leaves the pack        silent  a tap that does nothing says so
//   uneven  a thing answers alike wherever it is tapped              error   no page error
// Then, on each open map: the way to each place, read every few steps along the walk, never turns back or falls silent, and
// the current goal reads as it does at home. Last: no open goal is cut off in its box.
//   SAVE_FILE=<save> [MAPS=farm,hearthwell] [THINGS=mailbox] BASE_URL=http://localhost:5173/ node scripts/playtest/tap-sweep.mjs
import fs from "node:fs";
import { clickText, GAME_URL, launch, log, OUT, sleepMs } from "./lib.mjs";

const file = process.env.SAVE_FILE;
if (!file) throw new Error("set SAVE_FILE to a save written by sim:finish");
const only = process.env.MAPS?.split(",");
const things = process.env.THINGS && new RegExp(process.env.THINGS);
const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 1120, height: 630 }, hasTouch: true },
});
const found = [];
const flag = (kind, where, what) => {
  found.push({ kind, where, what });
  log(`${kind.toUpperCase()} ${where}: ${what}`);
};

/** In the page: what the sweep reads and does. */
const install = () => {
  const G = window.__game;
  const F = () => G.scene.getScene("farm");
  const T = 16;
  const S = {};
  window.sweep = S;
  let clock = performance.now();
  /** Run the game on by so many frames without drawing them. */
  S.run = (n) => {
    for (let i = 0; i < n; i++) window.simStep(G, (clock += 33), 33);
  };
  const skip = new Set(["farm", "hud", "title", "boot"]);
  S.open = () =>
    G.scene
      .getScenes(true)
      .map((s) => s.scene.key)
      .filter((k) => !skip.has(k));
  S.close = () => {
    for (const k of S.open()) G.scene.stop(k);
    const f = F();
    if (f.scene.isPaused()) f.scene.resume();
    f.boxLines.length = 0;
    S.run(3);
  };
  S.reach = () => {
    const f = F();
    const me = S.me();
    const seen = new Map([[`${me.x},${me.y}`, 0]]);
    const row = [me];
    for (const t of row)
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ]) {
        const n = { x: t.x + dx, y: t.y + dy };
        const k = `${n.x},${n.y}`;
        if (n.x < 0 || n.y < 0 || n.x >= f.map.width || n.y >= f.map.height)
          continue;
        if (seen.has(k) || f.walkBlocked(n.x, n.y)) continue;
        if (f.map.exitAt(n.x, n.y)) continue;
        seen.set(k, 1);
        row.push(n);
      }
    return row;
  };
  S.me = () => {
    const f = F();
    return {
      x: Math.floor(f.pos.x / T),
      y: Math.floor((f.pos.y - 1) / T),
    };
  };
  S.stand = (x, y) => {
    const f = F();
    f.pos.x = (x + 0.5) * T;
    f.pos.y = (y + 0.9) * T;
    f.tapPath = [];
    f.tapAct = undefined;
  };
  S.things = () => {
    const f = F();
    const tag = (text) => f.labelTags.find((t) => t.o.text === text);
    return [
      // The cave's boxes and dehydrator are there only when they were chosen or bought.
      ...f.map.services
        .filter((s) => !/mushroom-box|cave-dehydrator/.test(s.kind))
        .map((s) => ({
          what: `${s.kind} ${s.id}`,
          type: "service",
          x: s.x,
          y: s.y,
        })),
      ...f.map.exits
        .filter((e) => !/^(barn|coop)$/.test(e.id))
        .map((e) => ({
          what: `exit ${e.id}`,
          type: "exit",
          street:
            f.openAir &&
            !f.mapId.startsWith("farm") &&
            f.walkBlocked(e.x, e.y) &&
            !f.map.serviceAt(e.x + 2, e.y) &&
            !f.map.serviceAt(e.x - 2, e.y),
          x: e.x + Math.floor(e.w / 2),
          y: e.y + Math.floor(e.h / 2),
        })),
      ...f.villagers.map((v) => ({
        what: `person ${v.id}`,
        type: "person",
        id: v.id,
        x: v.x,
        y: v.y,
      })),
    ].map((t) => ({ ...t, tag: !!tag(t.what) }));
  };
  /** Where a person is drawn now, in tiles. */
  S.person = (id) => {
    const s = F().villagerSprites.get(id);
    if (!s || !F().villagers.some((v) => v.id === id)) return undefined;
    const b = s.box.getBounds();
    return { x: b.centerX / T - 0.5, y: b.bottom / T - 1 };
  };
  S.hold = (id) => {
    const f = F();
    const inv = f.state.inventory;
    if (id && inv.count(id) < 1) inv.add(id, 1);
    const slots = inv.save();
    f.selected = id
      ? slots.findIndex((s) => s && s.id === id)
      : Math.max(
          0,
          slots.findIndex((s) => !s),
        );
  };
  S.pack = () => {
    const out = {};
    for (const s of F().state.inventory.save())
      if (s) out[s.id] = (out[s.id] ?? 0) + s.count;
    return out;
  };
  /** Where a world point is on the page, or undefined when it is off the view or under a button. */
  S.screen = (x, y) => {
    const f = F();
    const c = f.cameras.main;
    const o = c.getWorldPoint(0, 0);
    const o1 = { x: o.x, y: o.y };
    const d = c.getWorldPoint(100, 100);
    const sx = ((x - o1.x) * 100) / (d.x - o1.x);
    const sy = ((y - o1.y) * 100) / (d.y - o1.y);
    if (sx < 4 || sy < 4 || sx > f.scale.width - 4 || sy > f.scale.height - 4)
      return undefined;
    if (f.hud.covers(sx, sy)) return undefined;
    const k = document.querySelector("canvas").getBoundingClientRect();
    const s = k.width / f.scale.width;
    return { x: k.x + sx * s, y: k.y + sy * s };
  };
  S.reset = (x, y, hold) => {
    S.close();
    const f = F();
    const g = f.state;
    g.day.clock.minutes = 11 * 60;
    g.day.energy.restore(999);
    f.lastLine = "";
    if (f.news?.lines) f.news.lines.length = 0;
    S.hold(hold);
    S.stand(x, y);
    S.run(20);
  };
  /** Whether the finger comes down on open ground, where a tap is a walk. */
  S.ground = (x, y) => !F().walkBlocked(Math.floor(x / T), Math.floor(y / T));
  S.look = () => {
    const f = F();
    return {
      map: f.mapId,
      leaving: !!f.leaving,
      open: S.open(),
      said: f.lastLine,
      news: (f.news?.lines ?? []).map((l) => l.text).join(" | "),
      walking: f.tapPath.length > 0,
      me: S.me(),
      prompt: f.actionPrompt() ?? "",
    };
  };
};

const page = (fn, ...a) => p.evaluate(`(${fn})(...${JSON.stringify(a)})`);
const sweep = (name, ...a) =>
  p.evaluate(([n, a]) => window.sweep[n](...a), [name, a]);
/** Put the saved farm back, so no tap changes what the next one meets. */
const text = fs.readFileSync(file, "utf8");
const reload = async () => {
  await p.evaluate((t) => {
    for (const k of Object.keys(localStorage))
      if (k !== "elderglen-settings") localStorage.removeItem(k);
    localStorage.setItem("elderglen-save", t);
  }, text);
  await p.goto(GAME_URL);
  await sleepMs(4000);
  await clickText(p, "Continue");
  await p.waitForFunction(() => window.__game?.scene.isActive("farm"), null, {
    timeout: 60000,
  });
  await sleepMs(3000);
  await page(install);
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    g.pet.arrived = true;
    g.combat.noCreatures = true;
    // Everybody is known: a first meeting takes no gift, and hides what the second tap does.
    for (const v of ["odette", "alder", "maren"]) g.friendship.meet?.(v);
  });
  await sweep("close");
};
const goalsNow = () =>
  p.evaluate(async () => {
    const { openGoals } = await import("/src/core/goals.ts");
    return openGoals(window.__game.registry.get("state")).map(
      (o) => `${o.id}: ${o.line}`,
    );
  });

const go = async (map, entry = "door") => {
  await page(
    (map, entry) => {
      const f = window.__game.scene.getScene("farm");
      window.sweep.close();
      f.leaving = false;
      f.travel(map, entry);
    },
    map,
    entry,
  );
  for (let i = 0; i < 40; i++) {
    await sleepMs(150);
    const at = await sweep("look");
    if (at.map === map && !at.leaving) break;
  }
  await sweep("close");
  await sweep("run", 10);
};

const KEEP = /^tool:|rod$|pole$|ring$|switch$|sword$|blade$|boots$/;
/** One tap, and what came of it in at most eight seconds of the game. */
const tapAt = async (map, stand, t, dy, hold, dx) => {
  await sweep("reset", stand.x, stand.y, hold);
  // People walk on while the farmer is set down: where they are now.
  const now = t.type === "person" ? await sweep("person", t.id) : t;
  if (!now) return { kind: "gone", lost: [], me: stand };
  const point = { x: (now.x + 0.5 + dx) * 16, y: (now.y + dy) * 16 };
  const at = await sweep("screen", point.x, point.y);
  if (!at) return undefined;
  const before = await sweep("pack");
  const ground = await sweep("ground", point.x, point.y);
  await p.touchscreen.tap(at.x, at.y);
  let o;
  for (let i = 0; i < 16; i++) {
    await sweep("run", 15);
    o = await sweep("look");
    if (o.map !== map || o.leaving || o.open.length) break;
    if (!o.walking && i > 2) break;
  }
  const after = await sweep("pack");
  const lost = Object.keys(before).filter(
    (id) => KEEP.test(id) && (after[id] ?? 0) < before[id],
  );
  const kind =
    o.map !== map || o.leaving
      ? "leaves"
      : o.open.length
        ? `opens ${o.open.join("+")}`
        : o.said || o.news
          ? "says"
          : o.prompt
            ? "asks"
            : ground
              ? "walks"
              : "nothing";
  if (things) log(JSON.stringify({ stand, point, ground, kind, ...o }));
  return { kind, lost, said: o.said || o.news, me: o.me };
};

const seen = new Set();
const tapped = { n: 0 };
const sweepMap = async (map) => {
  const reach = await sweep("reach");
  for (const t of await sweep("things")) {
    if (things && !things.test(t.what)) continue;
    // A few steps off, in the open: first below the thing, as one comes to it.
    const stands = reach
      .map((r) => ({
        ...r,
        d: Math.abs(r.x - t.x) + Math.abs(r.y - t.y),
        off: Math.abs(r.x - t.x) * 2 + (r.y > t.y ? 0 : 6),
      }))
      .filter((r) => r.d >= 3 && r.d <= 7)
      .sort((a, b) => a.off - b.off || a.d - b.d);
    if (stands.length === 0) {
      if (t.type !== "person")
        log(`${map}: ${t.what} has no open ground near it`);
      continue;
    }
    const points = [
      ["foot", 0.5],
      ["upper", -0.4],
      ...(t.type === "person" ? [["name", -1.5]] : []),
      // A street door: the front of its house beside it means the door too.
      ...(t.street
        ? [
            ["left", 0.5, -2],
            ["right", 0.5, 2],
          ]
        : []),
    ];
    const hands = t.type === "person" ? [undefined, "hazel-rod"] : [undefined];
    const out = [];
    let again = false;
    for (const hold of hands)
      for (const [name, dy, dx = 0] of points) {
        let o;
        for (const s of stands.slice(0, 3)) {
          o = await tapAt(map, s, t, dy, hold, dx);
          if (o) break;
        }
        // The view may have stayed where the last tap led: come to the map anew, once for each thing.
        if (!o && !again) {
          again = true;
          await go(map);
          o = await tapAt(map, stands[0], t, dy, hold, dx);
        }
        const where = `${map} ${t.what} (${name}${hold ? `, ${hold} in hand` : ""})`;
        if (!o) {
          log(`${where}: under the buttons from every side`);
          continue;
        }
        tapped.n++;
        out.push({ name, hold, ...o });
        if (o.lost.length) flag("lost", where, o.lost.join(", "));
        if (o.kind === "nothing" || (o.kind === "walks" && name === "foot"))
          flag("silent", where, `at ${o.me.x},${o.me.y}`);
        if (o.kind === "leaves") await go(map);
      }
    const kinds = [
      ...new Set(
        out
          .filter((o) => !/nothing|walks|asks|gone/.test(o.kind))
          .map((o) => o.kind),
      ),
    ];
    // The first word with a person is talk, and only then do they sell: that is meant.
    if (kinds.length > 1 && t.type !== "person")
      flag(
        "uneven",
        `${map} ${t.what}`,
        out.map((o) => `${o.name}: ${o.kind}`).join("; "),
      );
    for (const e of errs.splice(0)) flag("error", `${map} ${t.what}`, e);
  }
};

/** The words of the way, read every few steps along it. */
const sweepWays = async (map) => {
  const bad = await page((map) => {
    const f = window.__game.scene.getScene("farm");
    const out = [];
    const from = { ...f.pos };
    const start = window.sweep.me();
    for (const id of [
      "farm",
      "hearthwell",
      "forest",
      "mountain",
      "mines",
      "delta",
      "beach",
    ]) {
      window.sweep.stand(start.x, start.y);
      const field = f.areaField(id);
      if (!field) continue;
      let k = start.y * field.width + start.x;
      const said = [];
      for (let n = 0; n < 900; n++) {
        const next = field.next[k];
        if (next === undefined || next === -1) {
          if (n === 0) out.push(`no way to ${id} from ${start.x},${start.y}`);
          break;
        }
        if (n % 5 === 0) {
          window.sweep.stand(k % field.width, Math.floor(k / field.width));
          said.push(f.wayToArea(id));
        }
        if (next === k) break;
        k = next;
      }
      const words = said.map((s) => s.split(" ")[0]);
      const back = {
        north: "south",
        south: "north",
        east: "west",
        west: "east",
      };
      for (let i = 2; i < words.length; i++)
        if (
          words[i] &&
          words[i] === words[i - 2] &&
          back[words[i]] === words[i - 1]
        )
          out.push(
            `to ${id} turns about: ${said.slice(i - 2, i + 1).join(" / ")}`,
          );
      const silent = said.slice(0, -3).filter((s) => !s).length;
      if (silent) out.push(`to ${id} silent at ${silent} of ${said.length}`);
    }
    f.pos.x = from.x;
    f.pos.y = from.y;
    return out;
  }, map);
  for (const what of bad) flag("way", map, what);
};

const started = Date.now();
try {
  await reload();
  const queue = [await page(() => window.__game.scene.getScene("farm").mapId)];
  if (queue[0] !== "farm") queue.unshift("farm");
  for (let i = 0; i < queue.length; i++) {
    const map = queue[i];
    if (seen.has(map)) continue;
    seen.add(map);
    if (/^mine-\d|^maze|^hedge|festival/.test(map)) continue;
    try {
      // Against the map before: what is tapped on the way changes the goals too.
      const home = await goalsNow();
      await go(map);
      const at = await sweep("look");
      if (at.map !== map) {
        log(`${map}: not reached (${at.map})`);
        continue;
      }
      queue.push(
        ...(await page(() =>
          window.__game.scene.getScene("farm").map.exits.map((e) => e.map),
        )),
      );
      if (only && !only.includes(map)) continue;
      const n = tapped.n;
      const now = await goalsNow();
      const other = now.filter((g) => !home.includes(g));
      if (other.length) flag("goals", map, other.slice(0, 3).join(" | "));
      if (await page(() => window.__game.scene.getScene("farm").openAir))
        await sweepWays(map);
      await sweepMap(map);
      log(`${map}: ${tapped.n - n} taps`);
    } catch (e) {
      flag("error", map, e.message.slice(0, 200));
      await reload();
    }
  }
  // The box of each open goal, with the longest way there is.
  await go("farm");
  const cut = await page(() => {
    const f = window.__game.scene.getScene("farm");
    const g = f.hud.goal;
    return import("/src/core/goals.ts").then(({ openGoals }) =>
      openGoals(f.state)
        .map((o) => o.line)
        .concat(openGoals(f.state).map((o) => o.inHall ?? ""))
        .filter(Boolean)
        .filter((line) => {
          g.text.setText(`${line} (go south-east about 120 steps, then north)`);
          return (
            g.text.getWrappedText(g.text.text).length > g.text.style.maxLines
          );
        }),
    );
  });
  for (const line of cut) flag("cut", "goal box", line);
} catch (e) {
  flag("error", "sweep", e.message);
} finally {
  await b.close();
}
fs.writeFileSync(`${OUT}/tap-sweep.json`, JSON.stringify(found, null, 1));
log(
  `${tapped.n} taps on ${seen.size} maps in ${Math.round((Date.now() - started) / 1000)} s`,
);
log(`FINDINGS: ${found.length || "none"}`);
process.exit(found.length ? 1 : 0);
