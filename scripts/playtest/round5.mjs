// The second round of play comments (note 150), checked in the running game. One PASS or FAIL line a check.
//   BASE_URL=http://localhost:5184/ node scripts/playtest/round5.mjs
// ONLY=14,21 runs some checks (ids: 1 2 3 people 4-10 5-6 7 8 9 14 16 17 21 22 23 24 hats).
// Pictures: art-source/build/review/r5-<item>.png.
import fs from "node:fs";
import {
  clickText,
  GAME_URL,
  launch,
  sleepMs,
  waitHooks,
  waitTitle,
} from "./lib.mjs";

const ROOT = new URL("../../", import.meta.url).pathname;
const REVIEW = `${ROOT}art-source/build/review/`;
fs.mkdirSync(REVIEW, { recursive: true });
const NAMES = JSON.stringify(
  JSON.parse(fs.readFileSync(`${ROOT}src/content/villagers.json`, "utf8")),
).match(/"name":"[^"]+"/g);
const PEOPLE = [...new Set(NAMES.map((n) => n.slice(8, -1)))];
const ONLY = process.env.ONLY?.split(",");

const { b, p, errs } = await launch({
  context: { viewport: { width: 960, height: 540 } },
});
let failed = 0;
const report = (id, ok, got) => {
  if (!ok) failed++;
  console.log(`${ok ? "PASS" : "FAIL"} ${id}: ${got}`);
};
const run = async (id, fn) => {
  if (ONLY && !ONLY.includes(id)) return;
  try {
    await fn();
  } catch (e) {
    report(id, false, `crashed: ${e.message.split("\n")[0]}`);
  }
};
const ev = (f, a) => p.evaluate(f, a);
const shot = (name, clip) =>
  p.screenshot({ path: `${REVIEW}r5-${name}.png`, ...(clip && { clip }) });
const active = (k) => ev((k) => window.__game.scene.isActive(k), k);
const until = (k) =>
  p.waitForFunction((k) => window.__game.scene.isActive(k), k, {
    timeout: 60000,
  });
const press = async (k, ms = 250) => {
  await p.keyboard.press(k);
  await sleepMs(ms);
};
const closeAll = async () => {
  for (let i = 0; i < 6; i++) {
    const over = await ev(() =>
      window.__game.scene
        .getScenes(true)
        .some((s) => !["farm", "hud", "touch"].includes(s.scene.key)),
    );
    if (!over) return;
    await press("Escape");
  }
};
const state = async (patch) => {
  await closeAll();
  await ev((x) => window.farmState(x), patch);
  await sleepMs(1500);
  // A visit or a box may stand over the farm after a jump in time: see it through.
  const keys = ["Escape", "Space", "Enter"];
  let quiet = 0;
  for (let i = 0; i < 60 && quiet < 2; i++) {
    const up = await ev(() =>
      window.__game.scene.getScenes(true).map((s) => s.scene.key),
    );
    quiet = up.join() === "farm" ? quiet + 1 : 0;
    if (!quiet) await press(keys[i % 3], 400);
    else await sleepMs(400);
    if (i === 59) console.log(`stuck after a state jump: ${up.join()}`);
  }
  await waitHooks(p);
};
/** Every visible text of a scene, containers included, with its bounds on the screen. */
const texts = (key) =>
  ev((key) => {
    const sc = window.__game.scene.getScene(key);
    const c = sc.cameras.main;
    const out = [];
    const walk = (list) => {
      for (const o of list) {
        if (!o.visible || o.alpha === 0) continue;
        if (o.type === "Container" || o.type === "Layer") walk(o.list);
        else if (o.type === "Text" && o.text.trim()) {
          const r = o.getBounds();
          const fix = o.scrollFactorX === 0;
          const at = (v, s, size) =>
            fix ? v : size / 2 + (v - s - size / 2) * c.zoom;
          out.push({
            t: o.text,
            x: at(r.x, c.scrollX, c.width),
            y: at(r.y, c.scrollY, c.height),
            w: r.width * (fix ? 1 : c.zoom),
            h: r.height * (fix ? 1 : c.zoom),
          });
        }
      }
    };
    walk(sc.children.list);
    return out;
  }, key);
const inView = (t) =>
  t.x >= -1 && t.y >= -1 && t.x + t.w <= 961 && t.y + t.h <= 541;
/** A world point of the farm scene, on the screen. */
const onScreen = (wx, wy) =>
  ev(
    ([wx, wy]) => {
      const c = window.__game.scene.getScene("farm").cameras.main;
      return {
        x: c.width / 2 + (wx - c.scrollX - c.width / 2) * c.zoom,
        y: c.height / 2 + (wy - c.scrollY - c.height / 2) * c.zoom,
        zoom: c.zoom,
      };
    },
    [wx, wy],
  );
const around = async (wx, wy, w, h) => {
  const at = await onScreen(wx, wy);
  return {
    x: Math.max(0, Math.min(960 - w, at.x - w / 2)),
    y: Math.max(0, Math.min(540 - h, at.y - h / 2)),
    width: w,
    height: h,
  };
};
const goalOn = () => ev(() => window.__game.scene.getScene("farm").hud.goal.on);
/** Hold the digit slot of a tool or item. */
const hold = async (id) => {
  const i = await ev((id) => {
    const f = window.__game.scene.getScene("farm");
    const inv = f.state.inventory;
    for (let i = 0; i < 12; i++) {
      const got = inv.slot(i)?.id ?? "";
      if (got === id || got.split(":").at(-1) === id) return i;
    }
    return -1;
  }, id);
  if (i < 0) throw new Error(`no ${id} in the pack`);
  await press(["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="][i]);
};
/** Put the farmer on a tile, facing a way. */
const stand = async (x, y, dir = "down") => {
  await ev(
    ([x, y, dir]) => {
      const f = window.__game.scene.getScene("farm");
      f.pos = { x: x * 16 + 8, y: y * 16 + 8 };
      window.farmFace(dir);
    },
    [x, y, dir],
  );
  await sleepMs(300);
};
/** Free farm ground: a `w` by `h` block with nothing on it. */
const freeBlock = (w, h) =>
  ev(
    ([w, h]) => {
      const f = window.__game.scene.getScene("farm");
      const g = f.state;
      const free = (x, y) =>
        !f.tileBlocked(x, y) &&
        !f.map.isWater(x, y) &&
        !g.weeds.at(x, y) &&
        !g.grass.at(x, y) &&
        !g.twigs.at(x, y) &&
        !g.rocks.at(x, y) &&
        !g.farm.plotAt?.(x, y) &&
        (f.map.isTillable?.(x, y) ?? true);
      for (let y = 8; y < 45; y++)
        for (let x = 5; x < 55; x++) {
          let ok = true;
          for (let j = 0; j < h && ok; j++)
            for (let i = 0; i < w && ok; i++) ok = free(x + i, y + j);
          if (ok) return { x, y };
        }
    },
    [w, h],
  );
const dialogueBody = () =>
  ev(() => {
    const d = window.__game.scene.getScene("dialogue");
    return d.box.body.text;
  });

try {
  await p.goto(GAME_URL);
  await waitTitle(p);

  await run("1", async () => {
    await sleepMs(1500);
    await shot("01-title");
    report("1", true, "title picture taken, judged by eye (r5-01-title)");
  });

  // ---- 2, 3, 5, 6: the new game screen and the hints switch.
  await clickText(p, "New game");
  await until("creator");
  await sleepMs(600);
  await p.keyboard.type("Wren");
  await press("ArrowDown");
  await p.keyboard.type("Alder");
  const creator = () =>
    ev(() => {
      const s = window.__game.scene.getScene("creator");
      return {
        body: s.look.body,
        style: s.look.hairStyle,
        pet: s.pet.frame.name,
        kind: s.look.pet?.kind ?? s.look.pet,
        flip: s.pet.flipX,
        hints: s.settings.hints,
      };
    });
  const turnTo = (d) =>
    ev((d) => {
      const s = window.__game.scene.getScene("creator");
      while (s.dir !== d) s.turn();
    }, d);
  await run("2", async () => {
    await turnTo(3);
    await sleepMs(300);
    const s = await creator();
    const petOk = s.flip && s.pet.startsWith("right");
    // Every pet the screen offers, by the same sprite.
    const kinds = [];
    for (const k of ["Cat", "Dog"]) {
      const has = (await texts("creator")).some((t) => t.t === k);
      if (!has) continue;
      await clickText(p, k);
      await sleepMs(250);
      await turnTo(3);
      const n = await creator();
      kinds.push(`${k} ${n.flip ? "left" : "NOT left"}`);
    }
    await shot("02-pet-left");
    report(
      "2",
      petOk && !kinds.some((k) => k.includes("NOT")),
      `pet frame ${s.pet} flipped ${s.flip}; ${kinds.join(", ")}`,
    );
  });
  await run("3", async () => {
    await turnTo(0);
    const styles = new Set([(await creator()).style]);
    for (let i = 0; i < 4; i++) {
      await clickText(p, ">");
      await sleepMs(200);
      styles.add((await creator()).style);
    }
    const clip = { x: 0, y: 0, width: 960, height: 540 };
    const pics = [];
    for (const body of ["Female", "Male"]) {
      await clickText(p, body);
      await sleepMs(500);
      await shot(`03-${body.toLowerCase()}`, clip);
      pics.push(await p.screenshot());
    }
    report(
      "3",
      styles.size === 5 && !pics[0].equals(pics[1]),
      `${styles.size} styles in 4 steps; female and male drawn apart (r5-03-female, r5-03-male)`,
    );
  });
  await run("people", async () => {
    const got = [];
    for (const body of ["Female", "Male"]) {
      await clickText(p, body);
      await sleepMs(400);
      got.push(
        await ev((body) => {
          const s = window.__game.scene.getScene("creator");
          const all = s.children.list;
          const words = ["Human", "Elf", "Wizard", "Brimmer", "Dwarf"];
          const faceOf = (t) =>
            all
              .filter((o) => o.texture?.key?.startsWith("ui-button"))
              .find((o) => {
                const r = o.getBounds();
                return r.contains(t.x, t.y);
              });
          const word = (w) =>
            all.find((o) => o.type === "Text" && o.text === w);
          const spare = words.map((w) => {
            const t = word(w);
            return Math.floor(faceOf(t).getBounds().width - t.width);
          });
          const right = faceOf(word("Dwarf")).getBounds().right;
          const gold = ["Female", "Male"].filter(
            (w) => faceOf(word(w)).tint !== 0xffffff,
          );
          return { body, spare, right, gold: gold.join() };
        }, body),
      );
      await shot(`people-${body.toLowerCase()}`, {
        x: 455,
        y: 95,
        width: 450,
        height: 80,
      });
    }
    report(
      "people",
      got.every(
        (g) => g.gold === g.body && g.right <= 900 && Math.min(...g.spare) >= 8,
      ),
      JSON.stringify(got),
    );
  });
  const hintsAtStart = (await creator()).hints;
  const hasRow = (await texts("creator")).some((t) => /^Hints/.test(t.t));
  await clickText(p, "OK");
  await until("intro");
  await sleepMs(1500);
  for (let i = 0; i < 4 && !(await active("farm")); i++)
    await press("Escape", 1500);
  await waitHooks(p);
  await sleepMs(2500);
  await closeAll();

  const setHints = async (word) => {
    await ev(() =>
      window.__game.scene.getScene("farm").open("menu", { tab: "options" }),
    );
    await until("options");
    await sleepMs(500);
    let all, row;
    for (let i = 0; i < 20 && !row; i++) {
      all = await texts("options");
      row = all.find((t) => t.t === "Hints" && inView(t));
      if (!row) await press("ArrowDown", 120);
    }
    const on = all
      .filter((t) => t.t.replace(/[[\]]/g, "") === word)
      .sort((a, b) => Math.abs(a.y - row.y) - Math.abs(b.y - row.y))[0];
    await p.mouse.click(on.x + on.w / 2, on.y + on.h / 2);
    await sleepMs(400);
    await closeAll();
    await sleepMs(2500);
    await closeAll();
    const saved = await ev(
      () => JSON.parse(localStorage.getItem("elderglen-settings")).hints,
    );
    const why = await ev(() => {
      const f = window.__game.scene.getScene("farm");
      return {
        on: f.hintsOn,
        words: f.goalWords,
        underDoor: f.goalHides,
        covered: f.hud.covered,
        map: f.mapId,
        up: window.__game.scene.getScenes(true).map((s) => s.scene.key),
      };
    });
    console.log(word, JSON.stringify(why));
    return { saved, box: await goalOn() };
  };
  await run("5-6", async () => {
    const up = () =>
      ev(() => window.__game.scene.getScenes(true).map((s) => s.scene.key));
    console.log("before", (await up()).join());
    const before = await goalOn();
    const on = await setHints("On");
    await shot("06-hints-on");
    const off = await setHints("Off");
    await setHints("On");
    // The harness rewrites the settings on every load of `p`, so a second page stands for the reload.
    const other = await b.newContext({
      storageState: await p.context().storageState(),
    });
    const q = await other.newPage();
    await q.goto(GAME_URL);
    await waitTitle(q);
    // What a fresh load reads: the game's own loader.
    const kept = await q.evaluate(
      async () =>
        (await import("/src/scenes/storage.ts")).loadDeviceSettings().hints,
    );
    await other.close();
    await sleepMs(2500);
    const reloaded = await goalOn();
    report(
      "5-6",
      hasRow &&
        hintsAtStart === false &&
        !before &&
        on.saved &&
        on.box &&
        !off.saved &&
        !off.box &&
        kept &&
        reloaded,
      `row ${hasRow}, default ${hintsAtStart}, box before ${before}, On ${JSON.stringify(on)}, Off ${JSON.stringify(off)}, a fresh load reads ${kept}, box still ${reloaded}`,
    );
  });

  // ---- 4 and 10: selling what the hall wants.
  await run("4-10", async () => {
    await state({ map: "farm", minutes: 600 });
    let got;
    // Ask the game's own rule which goods the hall still wants.
    const wanted = await ev(async () => {
      const { hallWants } = await import("/src/core/hallwants.ts");
      const g = window.__game.scene.getScene("farm").state;
      // The mark shows once the hall's list has been seen (note 148).
      g.guide.visit("hall");
      return [
        "dandelion",
        "parsnip",
        "daffodil",
        "leek",
        "wild-onion",
        "spring-onion",
        "potato",
        "cauliflower",
        "wood",
        "stone",
      ].filter((id) => hallWants(g, id));
    });
    for (const id of wanted.slice(0, 2)) {
      await ev((id) => window.farmGive(id, 5), id);
      await ev(() => window.__game.scene.getScene("farm").open("shop"));
      await until("shop");
      await sleepMs(600);
      got = await ev((id) => {
        const f = window.__game.scene.getScene("farm");
        const inv = f.state.inventory;
        const s = window.__game.scene.getScene("shop");
        let i = 0;
        while (i < 36 && inv.slot(i)?.id !== id) i++;
        if (i === 36) return;
        const had = inv.count(id);
        s.sellSlot(i, true);
        return { id, had, left: inv.count(id) };
      }, id);
      await sleepMs(300);
      const line = (await texts("shop")).find((t) =>
        /village\s+hall/i.test(t.t),
      );
      if (got && line) {
        got.line = line.t;
        await shot("04-sell-warning");
        break;
      }
      await closeAll();
    }
    report(
      "4-10",
      !!got?.line && got.left === got.had - 1,
      JSON.stringify({ wanted, ...got }),
    );
    await closeAll();
  });

  // ---- 7: no jump after a talk.
  const walker = async () => {
    for (let minutes = 480; minutes <= 1140; minutes += 60) {
      await state({
        season: "spring",
        dayOfSeason: 2,
        minutes,
        weather: "sunny",
        map: "hearthwell",
        entry: "from_farm",
        meetAll: true,
      });
      for (let i = 0; i < 10; i++) {
        const spots = () =>
          ev(() =>
            [...window.__game.scene.getScene("farm").villagerSprites].map(
              ([id, s]) => [id, s.box.x, s.box.y],
            ),
          );
        const a = await spots();
        await sleepMs(500);
        const c = await spots();
        const id = c.find(([id, x, y]) =>
          a.some((q) => q[0] === id && (q[1] !== x || q[2] !== y)),
        )?.[0];
        if (id) return { id, minutes };
        await sleepMs(400);
      }
    }
  };
  const where = (id) =>
    ev((id) => {
      const s = window.__game.scene.getScene("farm").villagerSprites.get(id);
      return s && { x: s.box.x, y: s.box.y };
    }, id);
  const trace = async (id, ms) => {
    const out = [await where(id)];
    const end = Date.now() + ms;
    while (Date.now() < end) {
      await sleepMs(100);
      out.push(await where(id));
    }
    return out;
  };
  const step = (a, b) => (a && b ? Math.hypot(a.x - b.x, a.y - b.y) : 999);
  await run("7", async () => {
    const w = await walker();
    if (!w) return report("7", false, "nobody found on a walk");
    const usual = await trace(w.id, 1000);
    const max = Math.max(...usual.slice(1).map((q, i) => step(q, usual[i])));
    const before = await where(w.id);
    const met = await ev((id) => {
      const f = window.__game.scene.getScene("farm");
      const v = f.villagers.find((v) => v.id === id);
      f.wantedId = id;
      return f.meetVillager({ x: v.x, y: v.y });
    }, w.id);
    await until("dialogue");
    await sleepMs(8000);
    await press("Escape", 0);
    const after = await trace(w.id, 1000);
    const jumps = [before, ...after];
    const most = Math.max(...jumps.slice(1).map((q, i) => step(q, jumps[i])));
    const total = step(before, after.at(-1));
    report(
      "7",
      met && most <= Math.max(16, 2 * max) && total <= Math.max(32, 12 * max),
      `${w.id} at ${w.minutes}: usual step ${max.toFixed(1)}px/100ms, after an 8s talk the largest ${most.toFixed(1)}px, 1s total ${total.toFixed(1)}px`,
    );
    await closeAll();
  });

  // ---- 9: no name tags.
  const tags = async (key) =>
    (await texts(key)).filter((t) => PEOPLE.includes(t.t.trim()));
  let eventShot = false;
  await run("9", async () => {
    await state({
      minutes: 600,
      map: "hearthwell",
      entry: "from_farm",
      dayOfSeason: 2,
      weather: "sunny",
      meetAll: true,
    });
    await sleepMs(1500);
    const n = await ev(
      () => window.__game.scene.getScene("farm").villagers.length,
    );
    const village = await tags("farm");
    const hud = [];
    await shot("09-village");
    const id = JSON.parse(
      fs.readFileSync(`${ROOT}src/content/heart-events/alder.json`, "utf8"),
    ).events[0].id;
    await ev(
      (id) => window.__game.scene.getScene("farm").open("heart-event", { id }),
      id,
    );
    await until("heart-event");
    await sleepMs(2500);
    const seen = [];
    let spoken = [];
    for (let i = 0; i < 4 && (await active("heart-event")); i++) {
      const all = await texts("heart-event");
      // The speaker's name on the talk box is not a bubble: that sits in the lower half.
      seen.push(...all.filter((t) => PEOPLE.includes(t.t) && t.y < 270));
      const long = all.filter((t) => t.t.length > 15);
      if (long.length && !eventShot) {
        spoken = long.map((t) => t.t);
        await shot("25-heart-event");
        eventShot = spoken;
      }
      await press("Space", 900);
      await press("Space", 900);
    }
    await closeAll();
    report(
      "9",
      n > 0 && !village.length && !hud.length && !seen.length,
      `${n} villagers in the village, name tags ${village.length + hud.length}; heart event ${id} tags ${seen.length}`,
    );
  });

  // ---- 8 and 25: five talks fit the box and start with a plain letter.
  await run("8", async () => {
    await state({
      minutes: 600,
      map: "hearthwell",
      entry: "from_farm",
      dayOfSeason: 3,
      weather: "sunny",
      meetAll: true,
    });
    const got = [];
    const bad = [];
    let plain = true;
    for (let k = 0; k < 5; k++) {
      const id = await ev((done) => {
        const f = window.__game.scene.getScene("farm");
        const v = f.villagers.find((v) => !done.includes(v.id));
        if (!v) return;
        f.wantedId = v.id;
        f.meetVillager({ x: v.x, y: v.y });
        return v.id;
      }, got);
      if (!id) break;
      got.push(id);
      await until("dialogue");
      await sleepMs(2500);
      for (let page = 0; page < 5 && (await active("dialogue")); page++) {
        const m = await ev(() => {
          const d = window.__game.scene.getScene("dialogue");
          const r = d.box.body.getBounds();
          const loose = d.children.list.filter(
            (o) => o.type === "Text" && o.visible && o.text.length === 1,
          ).length;
          return {
            t: d.box.body.text,
            right: r.right,
            bottom: r.bottom,
            loose,
          };
        });
        if (m.right > 930 || m.bottom > 538)
          bad.push(`${id}: ${Math.round(m.right)},${Math.round(m.bottom)}`);
        if (m.loose) plain = false;
        if (!k && !page) await shot("25-dialogue");
        if (k === 4 && !page) await shot("08-dialogue");
        await press("Space", 1500);
      }
      await closeAll();
    }
    report(
      "8",
      got.length === 5 && !bad.length,
      `${got.join(", ")}; overflow ${bad.join("; ") || "none"}`,
    );
    report(
      "25-dialogue",
      plain,
      "no lone first letter object in the box (r5-25-dialogue)",
    );
    report(
      "25-event",
      !!eventShot,
      `heart event text "${String(eventShot?.[0] ?? "").slice(0, 40)}" (r5-25-heart-event)`,
    );
  });

  await run("25", async () => {
    await state({});
    await ev(() => {
      const f = window.__game.scene.getScene("farm");
      const m = f.state.mail;
      const day = f.state.day.clock.day;
      m.queue("hatters-letter", day);
      m.deliver(day);
      f.open("mailbox", { read: "hatters-letter" });
    });
    await until("mailbox");
    await sleepMs(800);
    const t = await texts("mailbox");
    await shot("25-letter");
    report(
      "25-letter",
      t.some((x) => x.t.length > 30),
      "letter open (r5-25-letter)",
    );
    await closeAll();
  });

  // ---- 14: energy warnings, box at 0, pass-out at -15.
  await run("14", async () => {
    await state({ map: "farm", entry: "door", minutes: 600, dayOfSeason: 3 });
    const at = await freeBlock(5, 3);
    await hold("hoe");
    let n = 0;
    const energy = () =>
      ev(() => {
        const s = window.__game.scene.getScene("farm").state.day;
        return { e: s.energy.current, over: s.over };
      });
    const hoe = async () => {
      await stand(at.x + (n % 5), at.y + (Math.floor(n / 5) % 3), "down");
      n++;
      await p.keyboard.press("KeyC");
      await sleepMs(120);
      return ev(() => {
        const f = window.__game.scene.getScene("farm");
        return {
          e: f.state.day.energy.current,
          shake: f.hud.panel.shakeUntil > f.hud.panel.energyTag.scene.time.now,
          msg: f.message,
          box: window.__game.scene.isActive("dialogue"),
        };
      });
    };
    const got = [];
    for (const [from, mark] of [
      [21, 20],
      [11, 10],
      [1, 0],
    ]) {
      await ev((v) => {
        window.__game.scene.getScene("farm").state.day.energy.current = v;
      }, from);
      await sleepMs(300);
      const r = await hoe();
      await sleepMs(500);
      const box = await active("dialogue");
      const msg = box
        ? await dialogueBody()
        : await ev(() => window.__game.scene.getScene("farm").message);
      if (mark === 10) await shot("14-energy-10");
      if (mark === 0) await shot("14-energy-0");
      got.push({ mark, e: r.e, shake: r.shake, msg, box });
      await closeAll();
    }
    for (const g of got)
      report(
        `14-at-${g.mark}`,
        g.e <= g.mark && g.shake && !!g.msg && g.box === (g.mark === 0),
        `energy ${g.e}, shake ${g.shake}, box ${g.box}, "${g.msg}"`,
      );
    // Slow walking at 0: the same hold of the arrow key with energy and without.
    const speed = async (e) => {
      await ev(
        (e) =>
          (window.__game.scene.getScene("farm").state.day.energy.current = e),
        e,
      );
      await stand(at.x, at.y, "right");
      const x = () => ev(() => window.__game.scene.getScene("farm").pos.x);
      const x0 = await x();
      await p.keyboard.down("ArrowRight");
      await sleepMs(900);
      await p.keyboard.up("ArrowRight");
      return (await x()) - x0;
    };
    const fast = await speed(50);
    const slow = await speed(0);
    report(
      "14-slow",
      slow < fast * 0.8,
      `walked ${fast.toFixed(0)}px, at 0 ${slow.toFixed(0)}px`,
    );
    await ev(
      () =>
        (window.__game.scene.getScene("farm").state.day.energy.current = -1),
    );
    let last = (await energy()).e;
    let end;
    for (let i = 0; i < 20; i++) {
      const before = await energy();
      if (before.over) break;
      last = before.e;
      await hoe();
      await sleepMs(300);
      end = await energy();
      if (end.over || end.e > last) break;
      await closeAll();
    }
    report(
      "14-pass-out",
      last > -15 && (end.over || end.e > last || (await active("end"))),
      `still up at ${last}, then over ${end.over} energy ${end.e}`,
    );
    for (let i = 0; i < 5 && (await active("end")); i++)
      await press("Enter", 1500);
  });

  // ---- 16: grass.
  await run("16", async () => {
    await state({
      map: "farm",
      entry: "door",
      minutes: 600,
      dayOfSeason: 4,
      money: 2000,
    });
    const had = () =>
      ev(() =>
        window.__game.scene
          .getScene("farm")
          .state.inventory.count("grass-starter"),
      );
    await ev(() => window.__game.scene.getScene("farm").open("shop"));
    await until("shop");
    await sleepMs(600);
    let row;
    for (let i = 0; i < 30 && !row; i++) {
      row = (await texts("shop")).find(
        (t) => /^Grass starter/i.test(t.t) && inView(t),
      );
      if (!row) await press("ArrowDown", 120);
    }
    if (row) {
      await p.mouse.click(row.x + row.w / 2, row.y + row.h / 2);
      await sleepMs(300);
      if (!(await had())) await press("Enter", 300);
    }
    const bought = await had();
    await closeAll();
    if (!bought) await ev(() => window.farmGive("grass-starter", 1));
    const at = await freeBlock(5, 3);
    await hold("grass-starter");
    await stand(at.x + 2, at.y, "down");
    await press("KeyC", 600);
    const planted = await ev(
      ([x, y]) => window.__game.scene.getScene("farm").state.grass.at(x, y),
      [at.x + 2, at.y + 1],
    );
    report(
      "16-buy-plant",
      !!bought && planted,
      `bought at the store ${!!bought} (row ${!!row}), grass stands ${planted}`,
    );

    // A patch of grass and a few weeds to look at.
    await ev(
      ([x, y]) => {
        const f = window.__game.scene.getScene("farm");
        const g = f.state;
        for (const [dx, dy] of [
          [1, 1],
          [3, 1],
          [1, 2],
          [2, 2],
          [3, 2],
        ])
          g.grass.add?.(x + dx, y + dy);
      },
      [at.x, at.y],
    );
    await state({});
    const spot = await ev(() => {
      const f = window.__game.scene.getScene("farm");
      const w = [...f.state.weeds.each()][0];
      const gr = [...f.state.grass.each()];
      return { w, g: gr.length };
    });
    const tipAt = async (x, y) => {
      await stand(x - 2, y, "right");
      await sleepMs(500);
      const c = await onScreen(x * 16 + 8, y * 16 + 8);
      await p.mouse.move(c.x - 2, c.y);
      await p.mouse.move(c.x, c.y);
      await sleepMs(800);
      return (await texts("farm")).map((t) => t.t);
    };
    const gTips = await tipAt(at.x + 2, at.y + 1);
    await shot(
      "16-grass",
      await around((at.x + 2) * 16 + 8, (at.y + 1) * 16 + 8, 420, 300),
    );
    const wTips = await tipAt(spot.w.x, spot.w.y);
    await shot(
      "16-weeds",
      await around(spot.w.x * 16 + 8, spot.w.y * 16 + 8, 420, 300),
    );
    report(
      "16-names",
      gTips.some((t) => /^Grass/.test(t)) &&
        wTips.some((t) => /^Weeds/.test(t)),
      `grass hover ${gTips.some((t) => /^Grass/.test(t))}, weeds hover ${wTips.some((t) => /^Weeds/.test(t))}`,
    );
    await p.mouse.move(5, 5);

    // Walk through the patch: each clump keeps its foot, its top leans, and all comes to rest as it was.
    await state({});
    const tiles = [
      [1, 2],
      [2, 2],
      [3, 2],
    ].map(([dx, dy]) => [(at.x + dx) * 16 + 8, (at.y + dy) * 16 + 8]);
    const look = () =>
      ev((tiles) => {
        const f = window.__game.scene.getScene("farm");
        return tiles.map(([cx, cy]) =>
          f.children.list
            .filter(
              (o) =>
                /^grass(-(spring|summer|fall|winter)-\w+)?$/.test(
                  o.texture?.key ?? "",
                ) &&
                o.visible &&
                Math.abs(o.x - cx) < 6 &&
                o.y > cy &&
                o.y <= cy + 9,
            )
            .map((o) => ({
              x: o.x,
              y: o.y,
              crop: o.isCropped ? [o._crop.y, o._crop.height].join() : "",
            })),
        );
      }, tiles);
    await stand(at.x, at.y + 2, "right");
    await sleepMs(1500);
    const rest = await look();
    const seq = [];
    await ev(([x, y]) => window.farmWalk(x, y), [at.x + 4, at.y + 2]);
    for (let i = 0; i < 40; i++) {
      seq.push(await look());
      await sleepMs(40);
    }
    await sleepMs(2000);
    const end = await look();
    let lean = 0;
    let lift = 0;
    for (const s of seq)
      s.forEach((objs, t) => {
        const home = rest[t][0];
        for (const o of objs) {
          lean = Math.max(lean, Math.abs(o.x - home.x));
          lift = Math.max(lift, Math.abs(o.y - home.y));
        }
      });
    const same = JSON.stringify(end) === JSON.stringify(rest);
    report(
      "16-sway",
      rest.every((t) => t.length === 1) &&
        lean > 0 &&
        lean <= 3 &&
        lift === 0 &&
        same,
      `clumps at rest ${rest.map((t) => t.length).join()}, largest lean ${lean}px, up or down ${lift}px, rest as before ${same}${same ? "" : ` ${JSON.stringify([rest, end])}`}`,
    );
  });

  // ---- 17: the farm boulder.
  await run("17", async () => {
    await state({ map: "farm", entry: "door", minutes: 600, dayOfSeason: 5 });
    const spot = await ev(() => {
      const f = window.__game.scene.getScene("farm");
      for (const r of f.state.rocks.each()) {
        if (!f.map.isBoulder(r.x, r.y)) continue;
        for (const [dx, dy, dir] of [
          [0, -1, "down"],
          [-1, 0, "right"],
          [1, 0, "left"],
          [0, 1, "up"],
        ])
          if (!f.tileBlocked(r.x + dx, r.y + dy))
            return { x: r.x, y: r.y, px: r.x + dx, py: r.y + dy, dir };
      }
    });
    if (!spot) return report("17", false, "no boulder on this farm");
    await hold("pickaxe");
    const there = () =>
      ev(
        ([x, y]) => !!window.__game.scene.getScene("farm").state.rocks.at(x, y),
        [spot.x, spot.y],
      );
    const swing = async () => {
      await stand(spot.px, spot.py, spot.dir);
      await press("KeyC", 900);
      const line = (await active("dialogue"))
        ? await dialogueBody()
        : await ev(() => window.__game.scene.getScene("farm").message);
      await closeAll();
      return line;
    };
    let said = "";
    for (let i = 0; i < 6; i++) said = (await swing()) || said;
    const basic = await there();
    await ev(() => {
      const f = window.__game.scene.getScene("farm");
      f.state.toolTiers.pickaxe = 2;
      f.state.day.energy.current = 100;
    });
    for (let i = 0; i < 12 && (await there()); i++) await swing();
    const steel = await there();
    report(
      "17",
      basic && /Steel pickaxe/.test(said) && !steel,
      `basic left it ${basic}, said "${said}"; Steel broke it ${!steel}`,
    );
    await ev(
      () => (window.__game.scene.getScene("farm").state.toolTiers.pickaxe = 0),
    );
  });

  // ---- 22: the sign at the west end of town.
  await run("22", async () => {
    await state({ map: "hearthwell", entry: "from_farm", minutes: 600 });
    const read = async () =>
      (await active("dialogue"))
        ? await dialogueBody()
        : await ev(() => window.__game.scene.getScene("farm").message);
    let text = "";
    for (const [x, y, dir] of [
      [27, 67, "up"],
      [27, 66, "up"],
      [27, 65, "down"],
      [26, 66, "right"],
      [28, 65, "left"],
    ]) {
      await closeAll();
      await stand(x, y, dir);
      await press("KeyX", 900);
      text = await read();
      if (/(North|East|South|West)/.test(text ?? "")) break;
    }
    await shot("22-sign");
    const lines = String(text).split("\n").filter(Boolean);
    const once = (l) => {
      const places = l.replace(/^[^:]*: |\.$/g, "").split(", ");
      return places.every(
        (a, i) => !places.some((b, j) => i !== j && b.startsWith(a)),
      );
    };
    const ok =
      lines.length > 1 &&
      lines.filter((l) => !l.startsWith("Village hall")).every(once) &&
      lines.every(
        (l) => (l.match(/\b(North|East|South|West)\b/g) ?? []).length <= 1,
      );
    report("22", ok, JSON.stringify(text));
    await closeAll();
  });

  // ---- 23: chimney smoke.
  await run("23", async () => {
    await state({ map: "farm", entry: "door", minutes: 420 });
    const smoke = async (lit) => {
      await ev((lit) => {
        const f = window.__game.scene.getScene("farm");
        for (const q of f.state.furniture.list)
          if (/hearth|stove|fire/.test(q.id)) q.lit = lit;
      }, lit);
      await sleepMs(8000);
      return ev(() => {
        const a = window.__game.scene.getScene("farm").ambient;
        return {
          fire: a.fire,
          ats: a.smokeAts.length,
          amount: a.smoking,
          puffs: a.smoke.filter((s) => s.visible && s.alpha > 0).length,
          lit: window.__game.scene.getScene("farm").state.furniture.fireLit(),
        };
      });
    };
    const off = await smoke(false);
    const c = await ev(
      () => window.__game.scene.getScene("farm").ambient.smokeAts[0],
    );
    const clip = c ? await around(c.x, c.y + 24, 260, 200) : undefined;
    await shot("23-smoke-off", clip);
    const on = await smoke(true);
    await shot("23-smoke-on", clip);
    report(
      "23",
      !off.lit && off.puffs === 0 && on.lit && on.puffs > 0,
      `fire out: ${off.puffs} puffs; fire lit: ${on.puffs} puffs (chimneys ${on.ats}, strength ${on.amount.toFixed(2)})`,
    );
  });

  // ---- 24: the Skills page.
  await run("24", async () => {
    await state({ map: "farm" });
    await ev(() =>
      window.__game.scene.getScene("farm").open("menu", { tab: "skills" }),
    );
    await sleepMs(1200);
    const up = await ev(() =>
      window.__game.scene.getScenes(true).map((s) => s.scene.key),
    );
    const t = [];
    for (const k of up.filter((k) => k !== "farm")) t.push(...(await texts(k)));
    await shot("24-skills");
    const line = t.find((x) => /harvest/i.test(x.t));
    const out = t.filter((x) => !inView(x));
    const over = [];
    for (let i = 0; i < t.length; i++)
      for (let j = i + 1; j < t.length; j++) {
        const [a, c] = [t[i], t[j]];
        const w = Math.min(a.x + a.w, c.x + c.w) - Math.max(a.x, c.x);
        const h = Math.min(a.y + a.h, c.y + c.h) - Math.max(a.y, c.y);
        if (w > 4 && h > 4)
          over.push(`${a.t.slice(0, 20)} / ${c.t.slice(0, 20)}`);
      }
    report(
      "24",
      !!line && !out.length && !over.length,
      `"${
        line?.t ??
        t
          .map((x) => x.t)
          .join("|")
          .slice(0, 300)
      }"; off screen ${out.length}, overlaps ${over.slice(0, 3).join("; ") || "none"}`,
    );
    await closeAll();
  });

  // ---- 21: two people side by side, and one a step in front of the other.
  await run("21", async () => {
    await state({
      minutes: 600,
      map: "hearthwell",
      entry: "from_farm",
      dayOfSeason: 2,
      weather: "sunny",
      meetAll: true,
    });
    const nameOf = (id) => id[0].toUpperCase() + id.slice(1);
    const got = [];
    const cases = [
      ["side", [0, 0], [1, 0], 0, ["body", "head"], ["body", "head"]],
      ["side", [0, 0], [1, 0], 1, ["body", "head"], ["body", "head"]],
      // The back one's body is behind the front one's head, so only the back head is theirs to click.
      ["front", [0, 0], [0, 1], 0, ["head"], ["body", "head"]],
    ];
    for (const [shape, a, c2, from, partsA, partsB] of cases)
      for (const [who, parts] of [
        [0, partsA],
        [1, partsB],
      ])
        for (const part of parts) {
          await closeAll();
          // Their walk hands the pictures over (`busy`), and each is placed as the walker places one.
          const set = await ev(
            ([a, b]) => {
              const f = window.__game.scene.getScene("farm");
              // People who stay on this map a while: standing ones first.
              const seen = f.villagers
                .filter((v) => !v.lying && f.villagerSprites.has(v.id))
                .sort((a, b) => !!a.ahead - !!b.ahead)
                .slice(0, 2);
              if (seen.length < 2)
                throw new Error(`only ${seen.length} people on the map`);
              const t = {
                x: Math.floor(f.pos.x / 16),
                y: Math.floor(f.pos.y / 16),
              };
              // Clear of the west edge, and the same spot for every case.
              let spot = window.__spot21;
              for (let r = 2; r < 14 && !spot; r++)
                for (
                  let x = Math.max(6, t.x - r);
                  x <= t.x + r + 6 && !spot;
                  x++
                )
                  for (let y = t.y - r; y <= t.y + r && !spot; y++)
                    if (
                      [0, 1].every((i) =>
                        [0, 1, 2, 3].every((j) => !f.tileBlocked(x + i, y + j)),
                      )
                    )
                      spot = { x, y };
              window.__spot21 = spot;
              const fixed = seen.map((v, i) => {
                const [dx, dy] = [a, b][i];
                const x = spot.x + dx;
                const y = spot.y + dy;
                return {
                  ...v,
                  x,
                  y,
                  fx: x,
                  fy: y,
                  walking: false,
                  marching: false,
                  lying: false,
                  ahead: undefined,
                };
              });
              for (const v of fixed) {
                f.walkers.busy.add(v.id);
                const s = f.villagerSprites.get(v.id);
                const py = (v.y + 1) * 16 - 1;
                // The walker's own depth rule (`sortDepth`).
                s.box.setPosition((v.x + 0.5) * 16, py).setDepth(10 + py / 8);
              }
              Object.defineProperty(f, "villagers", {
                configurable: true,
                get: () => fixed,
                set: () => {},
              });
              return { spot, ids: fixed.map((v) => v.id), fixed };
            },
            [a, c2],
          );
          const tile = [a, c2][from];
          const under = shape === "front" ? 2 : 1;
          await stand(
            set.spot.x + (shape === "front" ? 0 : tile[0]),
            set.spot.y + under,
            "up",
          );
          const id = set.ids[who];
          const box = await ev((id) => {
            const f = window.__game.scene.getScene("farm");
            const r = f.villagerSprites.get(id).box.getBounds();
            return { x: r.centerX, bottom: r.bottom };
          }, id);
          const c = await onScreen(
            box.x,
            box.bottom - (part === "body" ? 9 : 24),
          );
          await p.mouse.move(c.x, c.y);
          await sleepMs(300);
          const prompt = await ev(
            () => window.__game.scene.getScene("farm").actionPrompt()?.words,
          );
          if (shape === "front" && who === 1 && part === "head")
            await shot(
              "21-front",
              await around(box.x, box.bottom - 16, 200, 160),
            );
          await p.mouse.click(c.x, c.y);
          await sleepMs(1500);
          const talk = (await active("dialogue"))
            ? (await texts("dialogue")).find((t) => PEOPLE.includes(t.t))?.t
            : undefined;
          got.push({ want: id, at: `${shape}${from} ${part}`, talk, prompt });
          await closeAll();
          await ev(() => {
            const f = window.__game.scene.getScene("farm");
            f.walkers.busy.clear();
            // Hand the list back to the game, which fills it again next frame.
            delete f.villagers;
            f.villagers = [];
          });
          await sleepMs(300);
        }
    const wrong = got.filter(
      (g) =>
        g.talk?.toLowerCase() !== g.want ||
        // The back one stands two tiles off: out of reach, so the Use prompt stays with the front one.
        (g.prompt &&
          g.at !== "front0 head" &&
          !g.prompt.includes(nameOf(g.want))),
    );
    const named = got.filter((g) => g.prompt?.includes(nameOf(g.want))).length;
    report(
      "21",
      !wrong.length && named > 0,
      `${got.length} clicks, ${named} prompts name the person, wrong: ${JSON.stringify(wrong)}`,
    );
    await state({});
  });

  // ---- hats over tall hair.
  await run("hats", async () => {
    const out = [];
    await state({ map: "farm", entry: "door", minutes: 600 });
    for (const style of ["buns", "wild"]) {
      await ev((style) => {
        const f = window.__game.scene.getScene("farm");
        f.state.look.hairStyle = style;
        f.state.wardrobe.add("straw-boater");
        f.state.wardrobe.wear("straw-boater");
      }, style);
      // Worn things are painted again when a screen closes.
      await ev(() =>
        window.__game.scene.getScene("farm").open("menu", { tab: "skills" }),
      );
      await sleepMs(800);
      await closeAll();
      for (const dir of ["down", "right", "up"]) {
        await ev((dir) => window.farmFace(dir), dir);
        await sleepMs(600);
        const at = await ev(() => {
          const f = window.__game.scene.getScene("farm");
          return {
            pos: f.pos,
            frame: f.player.frame.name,
            facing: f.facing,
            hat: f.state.wardrobe.worn,
          };
        });
        console.log("hat", style, dir, at.facing, at.frame, at.hat);
        const clip = await around(at.pos.x, at.pos.y - 14, 80, 100);
        out.push((await p.screenshot({ clip })).toString("base64"));
      }
    }
    const sheet = await ev(async (pics) => {
      const c = document.createElement("canvas");
      c.width = pics.length * 240;
      c.height = 300;
      const x = c.getContext("2d");
      x.imageSmoothingEnabled = false;
      for (const [i, d] of pics.entries()) {
        const img = new Image();
        img.src = `data:image/png;base64,${d}`;
        await img.decode();
        x.drawImage(img, i * 240, 0, 240, 300);
      }
      return c.toDataURL();
    }, out);
    fs.writeFileSync(
      `${REVIEW}r5-hats.png`,
      Buffer.from(sheet.split(",")[1], "base64"),
    );
    report(
      "hats",
      true,
      "buns and wild, down, right and up, judged by eye (r5-hats)",
    );
  });
} catch (e) {
  report("run", false, `crashed: ${e.message.split("\n")[0]}`);
} finally {
  await b.close();
}
if (errs.length) console.log(`page errors: ${errs.slice(0, 5).join(" | ")}`);
console.log(`${failed} failed`);
process.exit(failed ? 1 : 0);
