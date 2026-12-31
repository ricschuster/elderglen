// Note 166 look: a windy day. GIFs of spring and fall on the farm, four places, the clock icons, an outdoor heart
// event, and the drift's cost a frame.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/windy-look.mjs <out dir>
// Writes windy-*.gif and windy-*.png (needs ffmpeg). ONLY=gifs|places|icon|event|perf runs one part.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { finding, findings, launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const tmp = `${out}/windy-tmp`;
fs.mkdirSync(tmp, { recursive: true });
const only = process.env.ONLY?.split(",");
const want = (part) => !only || only.includes(part);
const ffmpeg = (...a) =>
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", ...a]);

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 720 } },
});

const closeOver = () =>
  p.evaluate(() => {
    const m = window.__game.scene;
    for (const s of m.getScenes(false))
      if (s.scene.key !== "farm" && s.scene.isActive()) m.stop(s.scene.key);
    m.resume("farm");
  });

/** How many petals or leaves show. */
const showing = (key = "farm") =>
  p.evaluate(
    (key) =>
      window.__game.scene
        .getScene(key)
        .children.list.filter(
          (o) => o.texture?.key.startsWith("drift-") && o.visible,
        ).length,
    key,
  );

/** `look` is a tile to hold the camera on, else it follows the player. */
async function at(patch, look) {
  await p.evaluate((patch) => window.farmState(patch), patch);
  await sleepMs(2500);
  await closeOver();
  await sleepMs(1500);
  await closeOver();
  if (look)
    await p.evaluate(([x, y]) => {
      const cam = window.__game.scene.getScene("farm").cameras.main;
      cam.stopFollow();
      cam.centerOn(x * 16, y * 16);
    }, look);
  await sleepMs(900);
}

/** Frames stepped by hand, 40 ms apart, so that the GIF runs at real speed. */
async function gif(name, clip, count, scale) {
  // A neighbour may have stopped by while we waited, with several lines: end them all, or the farm stays paused.
  for (let i = 0; i < 12; i++) {
    await closeOver();
    await sleepMs(700);
    if (
      await p.evaluate(() =>
        window.__game.scene.getScene("farm").scene.isActive(),
      )
    )
      break;
  }
  await p.evaluate(() => window.__game.loop.sleep());
  let now = await p.evaluate(() => window.__game.loop.time);
  for (let i = 0; i < count; i++) {
    now += 40;
    await p.evaluate((now) => window.__game.step(now, 40), now);
    await p.screenshot({
      path: `${tmp}/${name}-${String(i).padStart(3, "0")}.png`,
      clip,
    });
  }
  await p.evaluate(() => window.__game.loop.wake());
  ffmpeg(
    ...["-framerate", "25", "-i", `${tmp}/${name}-%03d.png`, "-vf"],
    `scale=iw*${scale}:ih*${scale}:flags=neighbor,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none`,
    `${out}/${name}.gif`,
  );
}

const noon = { map: "farm", entry: "start", minutes: 720, weather: "windy" };
try {
  for (let i = 0; i < 40; i++) {
    if (
      await p.evaluate(() =>
        window.__game?.scene
          .getScenes(true)
          .some((s) => s.scene.key === "farm"),
      )
    )
      break;
    await p.keyboard.press("Enter");
    await sleepMs(300);
  }

  if (want("gifs"))
    for (const season of ["spring", "fall"]) {
      // Indoors first: the farm draws a new season only when it is loaded again.
      await at({ ...noon, season, map: "house", entry: "door" });
      await at({ ...noon, season });
      console.log(season, "showing", await showing());
      if ((await showing()) === 0) finding(`${season}: nothing drifts`);
      await gif(
        `windy-${season}`,
        { x: 220, y: 90, width: 840, height: 540 },
        90,
        1,
      );
    }

  if (want("places")) {
    const places = [
      ["farm", { ...noon, season: "spring" }],
      [
        "village",
        { ...noon, season: "fall", map: "hearthwell", entry: "from_farm" },
      ],
      [
        "forest",
        { ...noon, season: "fall", map: "forest", entry: "from_farm" },
      ],
      [
        "lake",
        { ...noon, season: "spring", map: "forest", entry: "from_farm" },
        [47, 14],
      ],
    ];
    for (const [name, patch, look] of places) {
      await at(patch, look);
      console.log(name, "showing", await showing());
      await p.screenshot({ path: `${tmp}/place-${name}.png` });
    }
    ffmpeg(
      ...places.flatMap(([n]) => ["-i", `${tmp}/place-${n}.png`]),
      "-filter_complex",
      "xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0",
      `${out}/windy-places.png`,
    );
  }

  if (want("icon")) {
    const all = ["sunny", "rainy", "stormy", "snowy", "windy"];
    for (const weather of all) {
      await at({ ...noon, season: "spring", weather });
      await p.screenshot({
        path: `${tmp}/icon-${weather}.png`,
        clip: { x: 1000, y: 0, width: 280, height: 130 },
      });
    }
    ffmpeg(
      ...all.flatMap((w) => ["-i", `${tmp}/icon-${w}.png`]),
      "-filter_complex",
      "hstack=inputs=5,scale=iw*2:ih*2:flags=neighbor",
      `${out}/windy-icon.png`,
    );
  }

  if (want("event")) {
    await at({
      ...noon,
      season: "spring",
      map: "hearthwell",
      entry: "from_farm",
    });
    await p.evaluate(async () => {
      const url = performance
        .getEntriesByType("resource")
        .map((r) => r.name)
        .find((n) => /\/src\/core\/heartevents\.ts/.test(n));
      const ev = await import(url ?? "/src/core/heartevents.ts");
      ev.HEART_EVENTS.push({
        id: "windy-probe",
        villager: "odette",
        place: "hw:square",
        hearts: 0,
        scene: [
          { cmd: "place", who: "player", mark: "square_entry" },
          { cmd: "place", who: "odette", mark: "square_centre" },
          { cmd: "pan", to: "odette" },
          { cmd: "hold", ms: 30000 },
        ],
      });
      window.__game.scene
        .getScene("farm")
        .open("heart-event", { id: "windy-probe" });
    });
    await sleepMs(3000);
    console.log("event showing", await showing("heart-event"));
    if ((await showing("heart-event")) === 0) finding("event: nothing drifts");
    await p.screenshot({ path: `${out}/windy-event.png` });
  }

  if (want("perf")) {
    await at({ ...noon, season: "spring" });
    const cost = await p.evaluate(async () => {
      const g = window.__game;
      const f = g.scene.getScene("farm");
      g.loop.sleep();
      let now = g.loop.time;
      const update = f.drift.update.bind(f.drift);
      let spent = 0;
      const run = (on) => {
        f.drift.update = (...a) => {
          const from = performance.now();
          if (!on) a[5] = false;
          update(...a);
          spent += performance.now() - from;
        };
        spent = 0;
        const from = performance.now();
        for (let i = 0; i < 300; i++) g.step((now += 16), 16);
        return {
          frame: +((performance.now() - from) / 300).toFixed(2),
          drift: +(spent / 300).toFixed(3),
        };
      };
      run(true);
      const rounds = [];
      for (let k = 0; k < 3; k++)
        rounds.push({ without: run(false), with: run(true) });
      g.loop.wake();
      return rounds;
    });
    console.log("ms a frame", JSON.stringify(cost));
  }
} finally {
  await b.close();
  fs.rmSync(tmp, { recursive: true, force: true });
}
if (errs?.length) console.log("errors", errs.slice(0, 5));
console.log(findings.length === 0 ? "PASS" : `FAIL ${findings.length}`);
process.exitCode = findings.length === 0 ? 0 : 1;
