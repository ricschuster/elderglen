// Look shots for note 119 step 9 (more grass): a new game on Spring 1 at 10:00 in a
// 1280 by 800 window at zoom 2, with tilled beds hoed by a dev hook on grass and across
// an earth edge, and the same farm with the glimpse art off. Needs `npm run dev`.
// Output: playtest-out/shots/look-grass-*.png (full size; tile them, do not read them).
// Step 10.2 (grass tones and wildflowers) adds a meadow of flowers tiles; LOOK_TAG
// renames the shots (LOOK_TAG=look-tones gives look-tones-*.png).
// Step 10.3 (dry soil and earth colour): LOOK_SOIL=1 also clears and hoes a bed on the
// stone field's earth patch, its west half dry and its east half watered, and shoots only
// the soil spots (LOOK_TAG=look-soil-after LOOK_SOIL=1 gives look-soil-after-*.png).
// Step 10.4 (ponds): LOOK_PONDS=1 shoots only the two farm ponds, the player on the
// south bank of each (LOOK_TAG=look-ponds-after LOOK_PONDS=1).
// Step 10.5 (pine stand): LOOK_PINES=1 shoots only three views of the west pine stand
// (LOOK_TAG=look-pines-after LOOK_PINES=1).
// Step 10.6 (rocks and weeds): LOOK_ROCKS=1 shoots only the stone field, a weed meadow
// and the yard (LOOK_TAG=look-rocks-after LOOK_ROCKS=1).
// Step 10.7 (stumps and the log): LOOK_STUMPS=1 fells two trees east of the stand so
// their stumps show, then shoots the stand's logs and large stumps, the east stumps,
// and the player just behind and just in front of a large stump
// (LOOK_TAG=look-stumps-after LOOK_STUMPS=1).
// Step 10.8 (look sheet): LOOK_GLIMPSE=1 shoots the step 8 set of views, crops at mixed
// stages in the south bed, and a last zoomed out overview of the whole farm
// (LOOK_TAG=look-glimpse LOOK_GLIMPSE=1).
// Step 11.1 (greenhouse): LOOK_GREENHOUSE=1 shoots the ruin with the player in front of
// it and behind its roof, then completes the Larder (as greenhouse-smoke does) and shoots
// the repaired house the same two ways (LOOK_TAG=look-greenhouse LOOK_GREENHOUSE=1).
// Step 11.2 (north edge): LOOK_NORTH=1 shoots the cliff west, middle and at the cave,
// where it meets the side woods on both sides, the Forest gap, and the player standing in
// front of the cave (LOOK_TAG=look-north-after LOOK_NORTH=1).
// Step 11.3 (walls, fence, hedgerows): LOOK_WALLS=1 shoots the yard's gate, the north
// fence, both yard corners, the player behind the south wall, and last the hedgerows by
// the south exit with the camera lifted clear of the toolbar (LOOK_TAG=look-walls-after
// LOOK_WALLS=1; the before shots with the boundary sheet moved aside).
// Step 11.4 (crop stages and the bin): LOOK_CROPS=1 clears a bed south west of the yard
// (x 56 to 63, y 19 to 27) and plants a crop per row, leaf crops above root crops, the
// four stages from west to east dry (x 56 to 59) and again watered (x 60 to 63), then
// shoots the bed, a closer view of it with the player beside it, and the bin by the
// yard (LOOK_TAG=look-crops-after LOOK_CROPS=1; the before shots with the crops sheet
// moved aside).
// Step 11.5 (ponds, second pass): LOOK_PONDS2=1 shoots the two ponds at zoom 2 with the
// player on the south bank (as LOOK_PONDS), then each pond whole at zoom 1 centred on it,
// `-z1-pond-small` and `-z1-pond-big` (LOOK_TAG=look-ponds2-after LOOK_PONDS2=1; the
// before shots with the previous map and painter checked out).
// Step 11.6 (meadows and lawns): LOOK_MEADOWS=1 shoots a meadow by the west edge, by the
// large pond, under the pine stand, one in open grass and plain grass, at zoom 2, then a
// sunlit lawn whole at zoom 1, `-z1-lawn` (LOOK_TAG=look-meadows-after LOOK_MEADOWS=1; the
// before shots with the previous painter checked out).
// Step 11.7a (touch): LOOK_TOUCH=1 shoots no spots; it checks the real triggers (feet on
// a weed, feet under a big tree) and then, on a clock frozen by `touch.frozenAt`, crops
// frames at 0, 80, 160, 240 and 320 ms of a weed rustle, a young tree (bush) rustle, a
// chop shake and a shake with the tree faded over the player, and writes them as one
// sheet, art-source/build/review/look-touch-sheet.png (zoom 2 crops shown at 2x).
//   node scripts/playtest/look-grass.mjs
import { mkdirSync, writeFileSync } from "node:fs";
import { launch, log, sleepMs, OUT } from "./lib.mjs";

const soil = process.env.LOOK_SOIL === "1";
const ponds2 = process.env.LOOK_PONDS2 === "1";
const ponds = process.env.LOOK_PONDS === "1" || ponds2;
const pines = process.env.LOOK_PINES === "1";
const rocks = process.env.LOOK_ROCKS === "1";
const stumps = process.env.LOOK_STUMPS === "1";
const glimpse = process.env.LOOK_GLIMPSE === "1";
const greenhouse = process.env.LOOK_GREENHOUSE === "1";
const north = process.env.LOOK_NORTH === "1";
const walls = process.env.LOOK_WALLS === "1";
const cropBed = process.env.LOOK_CROPS === "1";
const meadows = process.env.LOOK_MEADOWS === "1";
const touch = process.env.LOOK_TOUCH === "1";
// LOOK_CROPS: a crop per row, leaf set first, then the root set.
const BED_CROPS = [
  "tomato",
  "cauliflower",
  "corn",
  "pumpkin",
  "tulip",
  "parsnip",
  "potato",
  "beet",
  "radish",
];
const OFF_KEY = "elderglen-debug-glimpse-art-off";
const off = process.env.GLIMPSE_OFF === "1";
const TAG = process.env.LOOK_TAG ?? "look-grass";
const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1280, height: 800 } },
});
await p.evaluate(
  ([k, v]) => (v ? localStorage.setItem(k, "1") : localStorage.removeItem(k)),
  [OFF_KEY, off],
);
if (off) {
  await p.reload();
  await sleepMs(1500);
}
const farm = (fn, arg) =>
  p.evaluate(
    ([src, arg]) => {
      const g = window.__game;
      const f = g.scene.getScene("farm");
      return new Function("g", "f", "s", "arg", src)(
        g,
        f,
        g.registry.get("state"),
        arg,
      );
    },
    [`return (${fn.toString()})(g, f, s, arg)`, arg],
  );
for (let i = 0; i < 40; i++) {
  const ok = await p.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
  if (ok) break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
// Beds: one blob on open grass south of the yard, one across the earth edge mid-farm.
const beds = [];
for (let y = 25; y <= 29; y++)
  for (let x = 64; x <= 72; x++)
    if (!((y === 25 || y === 29) && (x === 64 || x === 72)))
      beds.push({ x, y });
for (let y = 20; y <= 24; y++)
  for (let x = 43; x <= 50; x++) beds.push({ x, y });
// The earth bed (LOOK_SOIL): dry at x 59 to 62, watered at x 63 to 66, the clutter
// cleared two tiles round it so field earth shows on every side.
const earthBeds = [];
if (soil)
  for (let y = 46; y <= 53; y++)
    for (let x = 57; x <= 68; x++)
      earthBeds.push({ x, y, bed: y >= 48 && y <= 51 && x >= 59 && x <= 66 });
await farm(
  (g, f, s, a) => {
    s.day.clock.minutes = 600;
    for (const t of a.beds) {
      s.farm.till(t.x, t.y);
      const pl = s.farm.plotAt(t.x, t.y);
      if (pl && t.x < 68) pl.wateredToday = true;
      if (pl && t.x >= 45 && t.x <= 48)
        s.farm.plant(t.x, t.y, "parsnip", "spring");
      // LOOK_GLIMPSE: a crop per row in the south bed, older to the east.
      if (pl && a.crops && t.y >= 25 && t.x >= 65 && t.x <= 71) {
        const id = a.crops[t.y - 25];
        if (s.farm.plant(t.x, t.y, id, "spring") && pl.crop)
          pl.crop.daysGrown = (t.x - 65) * 2;
      }
    }
    // Two felled trees east of the stand (LOOK_STUMPS), so the 1 tile stump shows.
    for (const t of a.felled) {
      const tree = s.trees?.at(t.x, t.y);
      if (tree && !tree.large) tree.stump = true;
    }
    for (const t of a.earthBeds) {
      if (s.trees?.at(t.x, t.y)?.stump) s.trees.remove(t.x, t.y);
      for (const k of ["rocks", "weeds", "twigs"]) s[k]?.remove?.(t.x, t.y);
      if (!t.bed) continue;
      s.farm.till(t.x, t.y);
      const pl = s.farm.plotAt(t.x, t.y);
      if (pl && t.x >= 63) pl.wateredToday = true;
    }
  },
  {
    beds,
    earthBeds,
    crops: glimpse
      ? ["parsnip", "potato", "cauliflower", "green-bean", "kale"]
      : undefined,
    felled: stumps
      ? [
          { x: 50, y: 42 },
          { x: 48, y: 42 },
        ]
      : [],
  },
);
if (cropBed)
  await farm(
    (g, f, s, a) => {
      for (let r = 0; r < a.ids.length; r++)
        for (let k = 0; k < 8; k++) {
          const x = 56 + k;
          const y = 19 + r;
          if (s.trees?.at(x, y)) s.trees.remove(x, y);
          for (const key of ["rocks", "weeds", "twigs", "forage", "grass"])
            s[key]?.remove?.(x, y);
          s.farm.till(x, y);
          const pl = s.farm.plotAt(x, y);
          if (!pl) continue;
          pl.wateredToday = k >= 4;
          const id = a.ids[r];
          if (!s.farm.plant(x, y, id, a.seasons[r])) continue;
          const stage = k % 4;
          pl.crop.daysGrown = Math.round(a.grow[r] * [0, 0.4, 0.75, 1][stage]);
        }
    },
    {
      ids: BED_CROPS,
      ...(await p.evaluate(async (ids) => {
        const data = await (await fetch("/src/content/crops.json")).json();
        const by = Object.fromEntries(data.map((c) => [c.id, c]));
        return {
          seasons: ids.map((id) => by[id].seasons[0]),
          grow: ids.map((id) => by[id].growDays),
        };
      }, BED_CROPS)),
    },
  );
await farm((g, f) => f.scene.restart({ map: "farm" }));
await sleepMs(1500);
const SPOTS = touch
  ? []
  : meadows
    ? [
        ["edge", 5, 21],
        ["pond", 35, 47],
        ["trees", 8, 47],
        ["open", 28, 59],
        ["plain", 56, 30],
      ]
    : off
      ? [["off-yard", 62, 16]]
      : cropBed
        ? [
            ["bed", 60, 24],
            ["bed-near", 64, 23],
            ["bin", 66, 15],
          ]
        : walls
          ? [
              ["gate", 62, 15],
              ["fence", 62, 5],
              ["corner-west", 55, 13],
              ["corner-east", 70, 13],
              ["behind", 58, 11],
            ]
          : north
            ? [
                ["west", 12, 6],
                ["mid", 26, 6],
                ["cave", 38, 7],
                ["cave-front", 38, 4],
                ["gap", 46, 6],
                ["corner-west", 3, 6],
                ["corner-east", 76, 6],
              ]
            : greenhouse
              ? [
                  ["ruin", 27, 16],
                  ["ruin-behind", 27, 9],
                ]
              : glimpse
                ? [
                    ["yard", 62, 16],
                    ["mid", 38, 32],
                    ["stone-field", 63, 50],
                    ["pines", 11, 43],
                    ["pond-small", 73, 26],
                    ["pond-big", 37, 62],
                    ["woods-south", 50, 63],
                    ["woods-east", 78, 40],
                    ["north-greenhouse", 30, 14],
                    ["north-cave", 38, 5],
                    ["beds", 68, 27],
                  ]
                : stumps
                  ? [
                      ["stand", 11, 41],
                      ["east", 48, 41],
                      ["behind", 48, 43],
                      ["front", 49, 46],
                    ]
                  : rocks
                    ? [
                        ["stone-field", 63, 50],
                        ["meadow", 40, 25],
                        ["yard", 62, 16],
                      ]
                    : pines
                      ? [
                          ["pines-north", 12, 33],
                          ["pines-mid", 11, 43],
                          ["pines-south", 18, 55],
                        ]
                      : ponds
                        ? [
                            ["pond-small", 73, 26],
                            ["pond-big", 37, 62],
                          ]
                        : soil
                          ? [
                              ["earth", 62, 47],
                              ["grass", 68, 24],
                            ]
                          : [
                              ["1-yard", 62, 16],
                              ["2-beds-grass", 68, 27],
                              ["3-beds-edge", 46, 22],
                              ["4-mid", 38, 32],
                              ["5-west", 10, 40],
                              ["6-stone-field", 63, 50],
                              ["7-north", 36, 10],
                              ["8-south-pond", 20, 52],
                              ["9-meadow", 64, 8],
                            ];
async function shoot(spots) {
  for (const [tag, x, y] of spots) {
    await farm(
      (g, f, s, a) => {
        f.pos.x = (a.x + 0.5) * 16;
        f.pos.y = (a.y + 1) * 16 - 2;
      },
      { x, y },
    );
    await sleepMs(500);
    await p.screenshot({ path: `${OUT}/shots/${TAG}-${tag}.png` });
    // Where the shot sits in the world, so a sheet script can crop by tile.
    const view = await farm((g, f) => {
      const c = f.cameras.main;
      return { x: c.worldView.x, y: c.worldView.y, zoom: c.zoom };
    });
    writeFileSync(`${OUT}/shots/${TAG}-${tag}.json`, JSON.stringify(view));
    log(`${tag}: shot`);
  }
}
await shoot(SPOTS);
const ZOOM1 = meadows
  ? [["z1-lawn", 46, 30]]
  : [
      ["z1-pond-small", 73, 22],
      ["z1-pond-big", 37, 55],
    ];
if (ponds2 || meadows)
  for (const [tag, x, y] of ZOOM1) {
    // The pond whole at zoom 1, the camera centred on it (the HUD stays on top).
    const view = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.setZoom(1);
        c.centerOn((a.x + 0.5) * 16, (a.y + 0.5) * 16);
        return {
          x: (a.x + 0.5) * 16 - c.width / 2,
          y: (a.y + 0.5) * 16 - c.height / 2,
          zoom: 1,
        };
      },
      { x, y },
    );
    await sleepMs(800);
    await p.screenshot({ path: `${OUT}/shots/${TAG}-${tag}.png` });
    writeFileSync(`${OUT}/shots/${TAG}-${tag}.json`, JSON.stringify(view));
    log(`${tag}: shot`);
  }
if (walls) {
  // The hedgerows by the south exit: the camera lifted so row 64 clears the toolbar.
  await farm((g, f) => {
    f.pos.x = (46 + 0.5) * 16;
    f.pos.y = 62 * 16 - 2;
  });
  await sleepMs(500);
  await farm((g, f) => {
    const c = f.cameras.main;
    c.stopFollow();
    c.removeBounds();
    c.scrollY += 40;
  });
  await sleepMs(500);
  await p.screenshot({ path: `${OUT}/shots/${TAG}-hedge.png` });
  const wv = await farm((g, f) => {
    const c = f.cameras.main;
    return { x: c.worldView.x, y: c.worldView.y, zoom: c.zoom };
  });
  writeFileSync(`${OUT}/shots/${TAG}-hedge.json`, JSON.stringify(wv));
  log("hedge: shot");
}
if (greenhouse) {
  // The Larder done, as greenhouse-smoke repairs it; the farm redraws the repaired house.
  await farm((g, f, s) => {
    s.hall.roomComplete = (id) => id === "larder";
    f.render();
  });
  await sleepMs(500);
  await shoot([
    ["repaired", 27, 16],
    ["repaired-behind", 27, 9],
  ]);
}
if (glimpse) {
  // The whole farm, zoomed out to fit the window; the HUD stays on top.
  const view = await farm((g, f) => {
    const c = f.cameras.main;
    const w = f.map.width * 16;
    const h = f.map.height * 16;
    c.stopFollow();
    c.removeBounds();
    const zoom = Math.min(c.width / w, c.height / h);
    c.setZoom(zoom);
    c.centerOn(w / 2, h / 2);
    // worldView updates on the next render, so work the corner out here.
    return {
      x: w / 2 - c.width / zoom / 2,
      y: h / 2 - c.height / zoom / 2,
      zoom,
    };
  });
  await sleepMs(800);
  await p.screenshot({ path: `${OUT}/shots/${TAG}-overview.png` });
  writeFileSync(`${OUT}/shots/${TAG}-overview.json`, JSON.stringify(view));
  log("overview: shot");
}
if (touch) await touchSheet();
await p.evaluate((k) => localStorage.removeItem(k), OFF_KEY);
if (errs.length) log(`console errors:\n  ${errs.join("\n  ")}`);
else log("console errors: 0");
await b.close();

/**
 * LOOK_TOUCH: frames of each wobble on a frozen clock, cropped round the sprite, as one
 * sheet. Rows: weed rustle, bush rustle, chop shake, shake under the faded tree.
 */
async function touchSheet() {
  const FRAMES = [0, 80, 160, 240, 320];
  const BASE = 100000;
  // Pick a weed, a big tree with room round it, and plant a young tree beside the weed.
  const pick = await farm((g, f, s) => {
    const entries = [...f.touch.entries.entries()];
    const free = (x, y) =>
      !s.trees.at(x, y) &&
      !s.weeds.at?.(x, y) &&
      !f.rocks()?.at(x, y) &&
      !f.tileBlocked(x, y);
    const weed = entries
      .map(([k]) => k)
      .filter((k) => k.startsWith("w:"))
      .map((k) => k.slice(2).split(",").map(Number))
      .find(([x, y]) => x > 20 && x < 70 && y > 18 && y < 55 && free(x + 2, y));
    const tree = entries
      .filter(
        ([k, e]) =>
          k.startsWith("t:") && e.image.texture.key.includes("-grown-"),
      )
      .map(([k]) => k.slice(2).split(",").map(Number))
      .find(([x, y]) => free(x, y + 1) && free(x, y + 2) && free(x + 1, y + 1));
    const bush = weed && [weed[0] + 2, weed[1]];
    if (bush) {
      s.trees.add(bush[0], bush[1], 3);
      f.render();
    }
    return { weed, tree, bush };
  });
  log(`touch: picked ${JSON.stringify(pick)}`);
  if (!pick.weed || !pick.tree) throw new Error("touch: nothing to shoot");
  const at = async (x, y) => {
    await farm(
      (g, f, s, a) => {
        f.pos.x = (a.x + 0.5) * 16;
        f.pos.y = (a.y + 1) * 16 - 2;
      },
      { x, y },
    );
    await sleepMs(300);
  };
  // Real triggers: feet on the weed, then feet under the big tree.
  await at(pick.weed[0], pick.weed[1] + 3);
  await at(pick.weed[0], pick.weed[1]);
  const weedHit = await farm(
    (g, f, s, a) => f.touch.moving(a),
    `w:${pick.weed[0]},${pick.weed[1]}`,
  );
  await at(pick.tree[0], pick.tree[1] + 4);
  await at(pick.tree[0], pick.tree[1] - 1);
  const treeHit = await farm(
    (g, f, s, a) => f.touch.moving(a),
    `t:${pick.tree[0]},${pick.tree[1]}`,
  );
  log(`touch: weed fired ${weedHit}, tree under fired ${treeHit}`);
  await sleepMs(700);
  // One row: freeze the clock, start the wobble, shoot each frame cropped round the tile.
  const row = async (key, tile, w, h, standAt, poke = true) => {
    await at(standAt[0], standAt[1]);
    await sleepMs(400);
    await farm(
      (g, f, s, a) => {
        f.touch.frozenAt = a.base;
        if (a.poke) f.touch.poke(a.key, 0, 1);
      },
      { key, base: BASE, poke },
    );
    const shots = [];
    let clip;
    for (const ms of FRAMES) {
      const view = await farm(
        (g, f, s, a) => {
          f.touch.frozenAt = a.t;
          const c = f.cameras.main;
          return { x: c.worldView.x, y: c.worldView.y, zoom: c.zoom };
        },
        { t: BASE + ms },
      );
      await sleepMs(150);
      const cx = (tile[0] + 0.5) * 16;
      const by = (tile[1] + 1) * 16;
      clip = {
        x: Math.round((cx - w / 2 - view.x) * view.zoom),
        y: Math.round((by + 6 - h - view.y) * view.zoom),
        width: w * view.zoom,
        height: h * view.zoom,
      };
      shots.push((await p.screenshot({ clip })).toString("base64"));
    }
    // The same crop with the sprite hidden (its top part follows), for the opacity check.
    await farm((g, f, s, a) => {
      f.touch.entries.get(a).image.setVisible(false);
    }, key);
    await sleepMs(150);
    bgs.set(shots, (await p.screenshot({ clip })).toString("base64"));
    await farm((g, f, s, a) => {
      f.touch.entries.get(a).image.setVisible(true);
    }, key);
    await farm((g, f) => {
      f.touch.frozenAt = undefined;
    });
    await sleepMs(300);
    return shots;
  };
  const bgs = new Map();
  const [wx, wy] = pick.weed;
  const [tx, ty] = pick.tree;
  const rows = [
    [
      "weed rustle",
      await row(`w:${wx},${wy}`, pick.weed, 32, 28, [wx, wy + 3]),
    ],
    [
      "bush rustle",
      await row(`t:${wx + 2},${wy}`, pick.bush, 32, 36, [wx + 2, wy + 3]),
    ],
    ["chop shake", await row(`t:${tx},${ty}`, pick.tree, 64, 92, [tx, ty + 3])],
  ];
  // Under the tree: walk out and back in on the frozen clock, so the real trigger starts it.
  await at(tx, ty + 4);
  await farm((g, f, s, a) => {
    f.touch.frozenAt = a;
  }, BASE);
  rows.push([
    "under, faded",
    await row(`t:${tx},${ty}`, pick.tree, 64, 92, [tx, ty - 1], false),
  ]);
  // Opacity check (the step 11.7a fix): of the sprite's inside at rest (frame 0 differs
  // from the hidden shot there and 4 screen px to each side), each frame must still cover
  // nearly all; a sprite drawn with holes or see-through shows the ground there instead.
  const cover = await p.evaluate(
    async (rows) => {
      let w = 0;
      const pixels = async (b64) => {
        const im = new Image();
        im.src = `data:image/png;base64,${b64}`;
        await im.decode();
        const c = document.createElement("canvas");
        c.width = im.width;
        c.height = im.height;
        w = im.width;
        const ctx = c.getContext("2d");
        ctx.drawImage(im, 0, 0);
        return ctx.getImageData(0, 0, im.width, im.height).data;
      };
      const differs = (a, b, i) =>
        Math.abs(a[i] - b[i]) +
          Math.abs(a[i + 1] - b[i + 1]) +
          Math.abs(a[i + 2] - b[i + 2]) >
        24;
      const out = [];
      for (const [name, shots, bg] of rows) {
        const back = await pixels(bg);
        const frames = await Promise.all(shots.map(pixels));
        // 4 screen px is a 2 px swing at zoom 2, so a swing alone never uncovers it.
        const at = (i) => differs(frames[0], back, i);
        const mask = [];
        for (let i = 0; i < back.length; i += 4) {
          const x = (i / 4) % w;
          if (x < 4 || x >= w - 4) continue;
          let inside = true;
          for (let d = -4; d <= 4 && inside; d++) inside = at(i + d * 4);
          if (inside) mask.push(i);
        }
        out.push([
          `${name} (${mask.length} px)`,
          frames.map((f) =>
            mask.length
              ? mask.filter((i) => differs(f, back, i)).length / mask.length
              : 0,
          ),
        ]);
      }
      return out;
    },
    rows.slice(0, 3).map(([name, shots]) => [name, shots, bgs.get(shots)]),
  );
  let opaque = true;
  for (const [name, shares] of cover) {
    const low = Math.min(...shares);
    log(`touch: ${name} cover ${shares.map((v) => v.toFixed(3)).join(" ")}`);
    if (low < 0.97) opaque = false;
  }
  log(`touch: opacity check ${opaque ? "pass" : "FAIL"}`);
  if (!opaque)
    errs.push("touch: a touched sprite drew see-through or with holes");
  const png = await p.evaluate(
    async ({ rows, frames }) => {
      const load = (b64) =>
        new Promise((ok) => {
          const im = new Image();
          im.onload = () => ok(im);
          im.src = `data:image/png;base64,${b64}`;
        });
      const imgs = [];
      for (const [, shots] of rows)
        imgs.push(await Promise.all(shots.map(load)));
      // Each zoom 2 crop is shown at twice its size, pixels kept square.
      const K = 2;
      const LABEL = 110;
      const GAP = 8;
      const TOP = 20;
      const cellW = K * Math.max(...imgs.flat().map((i) => i.width));
      const heights = imgs.map((r) => K * Math.max(...r.map((i) => i.height)));
      const c = document.createElement("canvas");
      c.width = LABEL + frames.length * (cellW + GAP);
      c.height = TOP + heights.reduce((a, b) => a + b + GAP, 0);
      const ctx = c.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      ctx.fillStyle = "#202020";
      ctx.fillRect(0, 0, c.width, c.height);
      ctx.fillStyle = "#e0e0e0";
      ctx.font = "12px sans-serif";
      frames.forEach((ms, i) =>
        ctx.fillText(`${ms} ms`, LABEL + i * (cellW + GAP), 14),
      );
      let y = TOP;
      imgs.forEach((r, ri) => {
        ctx.fillStyle = "#e0e0e0";
        ctx.fillText(rows[ri][0], 6, y + 16);
        r.forEach((im, i) =>
          ctx.drawImage(
            im,
            LABEL + i * (cellW + GAP),
            y,
            K * im.width,
            K * im.height,
          ),
        );
        y += heights[ri] + GAP;
      });
      return c.toDataURL("image/png").split(",")[1];
    },
    { rows, frames: FRAMES },
  );
  mkdirSync("art-source/build/review", { recursive: true });
  writeFileSync(
    "art-source/build/review/look-touch-sheet.png",
    Buffer.from(png, "base64"),
  );
  log("touch: art-source/build/review/look-touch-sheet.png");
}
