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
// Step 12.2 (crop stages, second pass): LOOK_CROPS=1 also crops the bed on a frozen clock
// at zoom 2 and zoom 1 (`<LOOK_TAG>-crops-z<zoom>.png`, and the ripe row close at zoom 2,
// `-crops-ripe-dry` and `-wet`); with LOOK_BEFORE=<tag> it writes art-source/build/review/
// look-crops2-sheet.png, that tag's crops beside this run's, each shown at 2x (the before
// run with src/ and the crops sheet checked out from the commit before).
// Step 11.5 (ponds, second pass): LOOK_PONDS2=1 shoots the two ponds at zoom 2 with the
// player on the south bank (as LOOK_PONDS), then each pond whole at zoom 1 centred on it,
// `-z1-pond-small` and `-z1-pond-big` (LOOK_TAG=look-ponds2-after LOOK_PONDS2=1; the
// before shots with the previous map and painter checked out).
// Step 12.3 (pond edges): LOOK_PONDS3=1 crops each pond whole at zoom 1 and a bank at zoom 2 on
// a frozen clock (`<LOOK_TAG>-pond3-<name>.png`); with LOOK_BEFORE=<tag> it writes
// art-source/build/review/look-ponds3-sheet.png, that tag's crops beside this run's (the
// before run with src/ checked out from the commit before).
// Step 11.6 (meadows and lawns): LOOK_MEADOWS=1 shoots a meadow by the west edge, by the
// large pond, under the pine stand, one in open grass and plain grass, at zoom 2, then a
// sunlit lawn whole at zoom 1, `-z1-lawn` (LOOK_TAG=look-meadows-after LOOK_MEADOWS=1; the
// before shots with the previous painter checked out). Since step 12.1 (meadows, second
// pass) it also crops the five views at zoom 2 and zoom 1 on a frozen clock; with
// LOOK_BEFORE=<tag> it writes art-source/build/review/look-meadows2-sheet.png.
// Step 11.7a (touch): LOOK_TOUCH=1 shoots no spots; it checks the real triggers (feet on
// a weed, feet under a big tree) and then, on a clock frozen by `touch.frozenAt`, crops
// frames at 0, 80, 160, 240 and 320 ms of a weed rustle, a young tree (bush) rustle, a
// chop shake and a shake with the tree faded over the player, and writes them as one
// sheet, art-source/build/review/look-touch-sheet.png (zoom 2 crops shown at 2x).
// Step 11.7b (ambient movement): LOOK_AMBIENT=1 shoots no spots; on a frozen clock it
// crops frame strips of a pond's glints and pads, a big tree and a weed in the calm and
// through a gust, a butterfly over its meadow, and a bird before, while and after the
// player walks up, checks the swaying tree stays opaque (as LOOK_TOUCH) and that the bird
// flees and lands again, and writes art-source/build/review/look-ambient-sheet.png.
// Step 11.8a (small fixes): LOOK_FIXES=1 shoots no spots; it hoes the LOOK_CROPS bed
// (dry west half, watered east half) and, on a frozen clock, crops zoom 2 views of the
// yard, a weed-c among weeds, a boulder among stones, twigs, the bed and the mailbox to
// playtest-out/shots/<LOOK_TAG>-fix-<name>.png. With LOOK_BEFORE=<tag> it also writes
// art-source/build/review/look-fixes-sheet.png, that tag's crops beside this run's (the
// before run against a server of the commit before: BASE_URL=http://localhost:5174/).
// Step 12.4 and 12.21 (cliff face, seam, path ends): LOOK_CLIFF=1 shoots no spots; on a
// frozen clock it crops 640 px wide of the window at the north edge at zoom 1, the cave
// and the Forest gap at zoom 2, the cliff top at the top scroll limit, and each path exit
// (east road, south exit, Forest gap) at its scroll limit, to playtest-out/shots/
// <LOOK_TAG>-cliff-<name>.png. With LOOK_BEFORE=<tag> it writes art-source/build/review/
// look-cliff-sheet.png, that tag's crops beside this run's.
// Step 11.8b (deeper edge woods): LOOK_EDGES=1 shoots no spots; on a frozen clock it
// stands the player at the west edge, the east edge and road, the south row, the south
// exit and under the cliff, so the camera sits at its extreme scroll, at zoom 2 (1280
// by 800, 100%) and zoom 1 (640 by 400 at 75%), whole window shots with the toolbar, to
// playtest-out/shots/<LOOK_TAG>-edge-<name>.png, and logs the camera's view and bounds.
// With LOOK_BEFORE=<tag> it writes art-source/build/review/look-edges-sheet.png, that
// tag's shots beside this run's (the before run on the code before the change).
// Steps 12.12 and 12.22 (south exit ground, toolbar room): LOOK_SOUTHEXIT=1 shoots no spots;
// on a frozen clock it stands the player on the delta's from_farm arrival at zoom 2 and
// zoom 1, then at the lowest row of the delta and of the forest at zoom 2, whole window
// shots with the toolbar, to playtest-out/shots/<LOOK_TAG>-sx-<name>.png. With
// LOOK_BEFORE=<tag> it writes art-source/build/review/look-southexit-sheet.png, that
// tag's shots beside this run's.
// Step 12.5 (name tags): LOOK_TAGS=1 shoots no spots; on a frozen clock it crops zoom 2
// views of the bin and mailbox, the cottage door, the cave, the shrine, the greenhouse,
// the east road's exit, the south exit and the Forest exit, each with the player far (out of the crop) and near (beside
// the object), and one zoom 1 view of the bin and mailbox, to
// playtest-out/shots/<LOOK_TAG>-tag-<name>-<far|near>.png. With LOOK_BEFORE=<tag> it
// writes art-source/build/review/look-tags-sheet.png, that tag's crops beside this run's.
// Step 12.9 (tree growth stages and stumps): LOOK_SAPLINGS=1 clears a block south west of
// the yard (x 51 to 62, y 17 to 30) and plants a row per tree kind (oak, birch from maple,
// pine, yew from mahogany), the stages 1 to 4 from west to east and a felled tree's stump
// last, then crops the block on a frozen clock at zoom 2 and zoom 1
// (`<LOOK_TAG>-saplings-z<zoom>.png`); with LOOK_BEFORE=<tag> it writes art-source/build/
// review/look-saplings-sheet.png, that tag's crops beside this run's (the before run with
// src/ stashed).
// Step 12.19 (trees as two pictures): LOOK_TREES2=1 shoots no spots; on a frozen clock it
// crops a chop shake and a gust on an oak, a birch, a pine and a yew at zoom 2, a tree
// faded over the player shaking, and a stand at zoom 1 still and in a gust, to
// playtest-out/shots/<LOOK_TAG>-trees2-<row>-<n>.png, and checks each shaking or swaying
// tree stays opaque. With LOOK_BEFORE=<tag> it writes art-source/build/review/
// look-trees2-sheet.png, that tag's rows over this run's (the before run with src/
// stashed).
// Step 12.15 and 12.20 (cottage details, mailbox shadow and flag): LOOK_COTTAGE=1 shoots no
// spots; on a frozen clock it crops at zoom 2 the chimney's smoke over 3 s and in a gust,
// the water butt, the woodpile, the mailbox beside the bin flag down and flag up, and the
// cottage at 19:30, 20:30 and 22:00 (windows lit), and writes
// art-source/build/review/look-cottage-sheet.png (git-ignored).
// Step 12.13 and 12.17 (debris variety, object shadows): LOOK_DEBRIS=1 shoots no spots; on
// a frozen clock it crops at zoom 2 the stone field, a stretch of edge wood with twigs and
// branches, the bin, a boulder, and each stump kind and the log with their shadows, then
// the boulder, a felled stump and the bin's neighbour stump cleared (the shadow goes with
// it), and writes art-source/build/review/look-debris-sheet.png (git-ignored).
// Step 12.16 (tilled soil wear): LOOK_SOILWEAR=1 crops at zoom 2 a tile just hoed at 0, 200,
// 600 and 2000 ms, and prints across a dry and a wet bed just after a walk and 5 s later,
// and writes art-source/build/review/look-soilwear-sheet.png (git-ignored).
// Steps 12.8 and 12.10 (hedge gaps, grown trees back): LOOK_HEDGES=1 shoots no spots; on a
// frozen clock it crops at zoom 2 each hedge gap with the player standing near it and the
// ten new edge trees, and writes art-source/build/review/look-hedgerows-sheet.png
// (git-ignored).
// Step 12.14 (path edging): LOOK_PATHEDGE=1 shoots no spots; on a frozen clock it crops at
// zoom 2 the east road's west end and its bend, and the north and south exit paths, and
// writes art-source/build/review/look-pathedge-sheet.png (git-ignored).
// Step 12.11 (summer variant): LOOK_SUMMER=1 shoots no spots; on a frozen clock it crops
// at zoom 2 the yard and cottage, a meadow, the west hedge gap (rows 20 to 25), the beds
// with crops and the small pond, and the yard at zoom 1, first in spring, then with the
// clock moved 28 days on into summer (debug state), and writes
// art-source/build/review/look-summer-sheet.png, spring and summer side by side (git-ignored).
// Note 120 package 2: LOOK_SEASONS=1 shoots the same views in all four seasons (the clock
// moved 28 days on per season) and writes art-source/build/review/seasons-p2.png.
//   node scripts/playtest/look-grass.mjs
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { launch, log, sleepMs, OUT } from "./lib.mjs";

const soil = process.env.LOOK_SOIL === "1";
const ponds2 = process.env.LOOK_PONDS2 === "1";
const ponds3 = process.env.LOOK_PONDS3 === "1";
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
const ambient = process.env.LOOK_AMBIENT === "1";
const fixes = process.env.LOOK_FIXES === "1";
const edges = process.env.LOOK_EDGES === "1";
const southExit = process.env.LOOK_SOUTHEXIT === "1";
const cliff = process.env.LOOK_CLIFF === "1";
const nameTags = process.env.LOOK_TAGS === "1";
const saplings = process.env.LOOK_SAPLINGS === "1";
const trees2 = process.env.LOOK_TREES2 === "1";
const cottage = process.env.LOOK_COTTAGE === "1";
const debris = process.env.LOOK_DEBRIS === "1";
const pathedge = process.env.LOOK_PATHEDGE === "1";
const hedges = process.env.LOOK_HEDGES === "1";
const soilwear = process.env.LOOK_SOILWEAR === "1";
const summer = process.env.LOOK_SUMMER === "1";
const allSeasons = process.env.LOOK_SEASONS === "1";
// LOOK_SAPLINGS: the block's rows (kinds) and columns (stages, then a stump).
const SAPLING_KINDS = ["oak", "maple", "pine", "mahogany"];
const SAPLING_XS = [52, 54, 56, 58, 60];
const SAPLING_YS = [20, 23, 26, 29];
// LOOK_CROPS: a crop per row, the leaf and stalk crops first, then the root set.
// Since step 12.2: tomato (leaf), cauliflower (pale), corn, wheat, pumpkin, then the
// roots parsnip (pale), garlic (pale), beet and potato.
const BED_CROPS = [
  "tomato",
  "cauliflower",
  "corn",
  "wheat",
  "pumpkin",
  "parsnip",
  "garlic",
  "beet",
  "potato",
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
if (cropBed || fixes)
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
if (saplings)
  await farm(
    (g, f, s, a) => {
      for (let y = 17; y <= 30; y++)
        for (let x = 51; x <= 62; x++) {
          if (s.trees?.at(x, y)) s.trees.remove(x, y);
          for (const key of ["rocks", "weeds", "twigs", "forage", "grass"])
            s[key]?.remove?.(x, y);
        }
      a.kinds.forEach((kind, r) =>
        a.xs.forEach((x, k) => {
          const y = a.ys[r];
          s.trees.add(x, y, Math.min(k + 1, 5));
          const t = s.trees.at(x, y);
          t.kind = kind;
          if (k === 4) t.stump = true;
        }),
      );
    },
    { kinds: SAPLING_KINDS, xs: SAPLING_XS, ys: SAPLING_YS },
  );
await farm((g, f) => {
  f.scene.restart({ map: "farm" });
});
await sleepMs(1500);
const SPOTS =
  touch ||
  summer ||
  allSeasons ||
  hedges ||
  ambient ||
  fixes ||
  edges ||
  southExit ||
  cliff ||
  nameTags ||
  saplings ||
  trees2 ||
  cottage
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
if (ponds3) await pondsSheet();
if (cropBed) await cropsSheet();
if (saplings) await saplingsSheet();
if (meadows) await meadowsSheet();
if (touch) await touchSheet();
if (ambient) await ambientSheet();
if (fixes) await fixesSheet();
if (edges) await edgesSheet();
if (southExit) await southExitSheet();
if (cliff) await cliffSheet();
if (nameTags) await tagsSheet();
if (trees2) await trees2Sheet();
if (cottage) await cottageSheet();
if (debris) await debrisSheet();
if (pathedge) await pathEdgeSheet();
if (hedges) await hedgesSheet();
if (soilwear) await soilWearSheet();
if (summer || allSeasons) await summerSheet();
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
  const cover = await coverShares(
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
  await writeSheet(
    rows,
    FRAMES.map((ms) => `${ms} ms`),
    "art-source/build/review/look-touch-sheet.png",
  );
  log("touch: art-source/build/review/look-touch-sheet.png");
}

/**
 * Of each row's sprite inside at rest (frame 0 differs from the hidden shot `bg` there
 * and 4 screen px to each side), the share each frame still covers; a sprite drawn with
 * holes or see-through shows the ground there instead (the step 11.7a check).
 */
async function coverShares(rows) {
  return p.evaluate(async (rows) => {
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
  }, rows);
}

/**
 * A sheet of frame strips: rows of [name, shots (base64 PNG), labels?], each zoom 2 crop
 * shown at twice its size. `header` labels the columns; a row with its own labels shows
 * them over its cells instead.
 */
async function writeSheet(rows, header, path, K = 2) {
  const png = await p.evaluate(
    async ({ rows, header, K }) => {
      const load = (b64) =>
        new Promise((ok) => {
          const im = new Image();
          im.onload = () => ok(im);
          im.src = `data:image/png;base64,${b64}`;
        });
      const imgs = [];
      for (const [, shots] of rows)
        imgs.push(await Promise.all(shots.map(load)));
      const LABEL = 110;
      const GAP = 8;
      const TOP = 20;
      const SUB = 14;
      // A row may carry its own scale (its fourth entry) in place of K.
      const kOf = (ri) => rows[ri][3] ?? K;
      const cellW = Math.max(
        ...imgs.flatMap((r, ri) => r.map((i) => kOf(ri) * i.width)),
      );
      const cols = Math.max(...imgs.map((r) => r.length));
      const heights = imgs.map(
        (r, ri) =>
          kOf(ri) * Math.max(...r.map((i) => i.height)) +
          (rows[ri][2] ? SUB : 0),
      );
      const c = document.createElement("canvas");
      c.width = LABEL + cols * (cellW + GAP);
      c.height = TOP + heights.reduce((a, b) => a + b + GAP, 0);
      const ctx = c.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      ctx.fillStyle = "#202020";
      ctx.fillRect(0, 0, c.width, c.height);
      ctx.fillStyle = "#e0e0e0";
      ctx.font = "12px sans-serif";
      header.forEach((t, i) => ctx.fillText(t, LABEL + i * (cellW + GAP), 14));
      let y = TOP;
      imgs.forEach((r, ri) => {
        const labels = rows[ri][2];
        ctx.fillStyle = "#e0e0e0";
        ctx.font = "12px sans-serif";
        ctx.fillText(rows[ri][0], 6, y + 16);
        ctx.font = "11px sans-serif";
        if (labels)
          labels.forEach((t, i) =>
            ctx.fillText(t, LABEL + i * (cellW + GAP), y + 11),
          );
        const y0 = y + (labels ? SUB : 0);
        r.forEach((im, i) =>
          ctx.drawImage(
            im,
            LABEL + i * (cellW + GAP),
            y0,
            kOf(ri) * im.width,
            kOf(ri) * im.height,
          ),
        );
        y += heights[ri] + GAP;
      });
      return c.toDataURL("image/png").split(",")[1];
    },
    { rows, header, K },
  );
  mkdirSync("art-source/build/review", { recursive: true });
  writeFileSync(path, Buffer.from(png, "base64"));
}

/**
 * LOOK_AMBIENT (note 119 step 11.7b): frame strips on a frozen clock (`ambient.frozenAt`,
 * `touch.frozenAt`), the camera centred on each subject: a pond with its glints and
 * pads, a big tree and a weed in the calm and through a gust, a butterfly over its
 * meadow, and a bird before, while and after the player walks up. Checks that the
 * swaying tree stays opaque, that the bird flees and lands again, and the cost of a gust.
 */
async function ambientSheet() {
  const BASE = 200000;
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
  });
  // Centre the camera on a world point, step both clocks to `t`, shoot a w by h crop.
  const shotAt = async (cx, cy, w, h, t) => {
    const zoom = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.centerOn(a.cx, a.cy);
        f.touch.frozenAt = a.t;
        f.ambient.frozenAt = a.t;
        return c.zoom;
      },
      { cx, cy, t },
    );
    await sleepMs(150);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const placePlayer = (x, y) =>
    farm(
      (g, f, s, a) => {
        f.pos.x = a.x;
        f.pos.y = a.y;
      },
      { x, y },
    );
  const info = await farm((g, f) => {
    const src = f.ambient.src;
    const wind = f.ambient.wind;
    if (!src || !wind) return undefined;
    // The pad nearest the large pond's middle, a big tree and a weed with a gust over them.
    const pad = src.pads
      .map((p) => ({ x: p.image.x + 8, y: p.y + 8 }))
      .sort(
        (a, b) =>
          Math.hypot(a.x - 600, a.y - 880) - Math.hypot(b.x - 600, b.y - 880),
      )[0];
    const entries = [...f.touch.entries.entries()];
    // A tree standing alone (no other tree sprite near), so hiding it shows the ground.
    const trees = entries.filter(
      ([k]) => k.startsWith("t:") || k.startsWith("wood:"),
    );
    const tree = entries.find(
      ([k, e]) =>
        k.startsWith("t:") &&
        e.image.texture.key.includes("-grown-") &&
        !trees.some(
          ([k2, e2]) =>
            k2 !== k &&
            Math.abs(e2.image.x - e.image.x) < 56 &&
            Math.abs(e2.image.y - e.image.y) < 80,
        ),
    );
    const weed = entries.find(([k]) => k.startsWith("w:"));
    // Times (ms) when the wind's lean at a foot changes during the first gust on it.
    const times = (x, y, kind) => {
      for (let n = 0; n < 6; n++) {
        const gs = wind.gust(n);
        const out = [];
        let last = 0;
        for (let t = gs.start; t < gs.start + gs.travel; t += 10) {
          const v = wind.sway(t, x, y, kind);
          if (v !== last) out.push([t, v]);
          last = v;
        }
        if (out.length) return { calm: gs.start - 1000, changes: out };
      }
      return undefined;
    };
    return {
      pad,
      tree: tree && {
        key: tree[0],
        x: tree[1].image.x,
        y: tree[1].image.y,
        times: times(tree[1].image.x, tree[1].image.y, "tree"),
      },
      weed: weed && {
        key: weed[0],
        x: weed[1].image.x,
        y: weed[1].image.y,
        times: times(weed[1].image.x, weed[1].image.y, "grass"),
      },
      flies: f.ambient.flies.map(({ b }) => b.patch),
      perches: (f.ambient.birds?.perches ?? []).map((q) => ({
        x: q.x,
        y: q.y,
        kind: q.kind,
      })),
      glints: src.glints.length,
      pads: src.pads.length,
      entries: entries.length,
    };
  });
  if (!info) throw new Error("ambient: no ambient sources on the farm");
  log(
    `ambient: ${info.glints} glints, ${info.pads} pads, ${info.flies.length} butterflies, ${info.perches.length} perches (${["grass", "tree", "fence", "hedge", "roof"].map((k) => `${k} ${info.perches.filter((q) => q.kind === k).length}`).join(", ")}), ${info.entries} touch sprites`,
  );
  const rows = [];
  const bgs = new Map();
  // 1. The pond: glints come and go, pads bob.
  await placePlayer(info.pad.x, info.pad.y + 160);
  const PT = [0, 600, 1200, 1800, 2400, 3000];
  const pond = [];
  for (const ms of PT)
    pond.push(await shotAt(info.pad.x, info.pad.y, 112, 72, BASE + ms));
  rows.push(["pond", pond, PT.map((ms) => `${ms} ms`)]);
  // 2. A tree and a weed: the calm, then the gust's changes over each.
  let gustPeak = 0;
  for (const [name, sub, w, h] of [
    ["canopy, gust", info.tree, 64, 92],
    ["weed, gust", info.weed, 32, 28],
  ]) {
    if (!sub?.times) {
      log(`ambient: no gust found for ${name}`);
      continue;
    }
    await placePlayer(sub.x, sub.y + 120);
    const ts = [
      sub.times.calm,
      ...sub.times.changes.slice(0, 5).map(([t]) => t),
    ];
    const labels = [
      "calm",
      ...sub.times.changes
        .slice(0, 5)
        .map(([t, v]) => `+${t - sub.times.calm} ms, ${v} px`),
    ];
    const shots = [];
    for (const t of ts) {
      shots.push(await shotAt(sub.x, sub.y - h / 2 + 6, w, h, t + 0.5));
      gustPeak = Math.max(
        gustPeak,
        await farm((g, f) => f.touch.splitKeys.size),
      );
    }
    // The same crop with the sprite hidden, for the opacity check.
    // Hidden on every frame: a world redraw (a clock tick) makes a new sprite for it.
    const hide = (key) =>
      farm((g, f, s, a) => {
        window.__hideKey = a;
        if (!window.__hider) {
          window.__hider = () => {
            const e = window.__hideKey && f.touch.entries.get(window.__hideKey);
            if (e) e.image.setVisible(false);
          };
          f.events.on("postupdate", window.__hider);
        }
        if (!a) {
          f.events.off("postupdate", window.__hider);
          window.__hider = undefined;
        }
      }, key);
    await hide(sub.key);
    await sleepMs(300);
    bgs.set(shots, await shotAt(sub.x, sub.y - h / 2 + 6, w, h, ts[0]));
    await hide(undefined);
    await farm((g, f, s, a) => {
      f.touch.entries.get(a).image.setVisible(true);
    }, sub.key);
    // The calm frame and the hidden shot, for a look when the check fails.
    const slug = name.split(",")[0];
    writeFileSync(
      `${OUT}/shots/${TAG}-${slug}-calm.png`,
      Buffer.from(shots[0], "base64"),
    );
    writeFileSync(
      `${OUT}/shots/${TAG}-${slug}-hidden.png`,
      Buffer.from(bgs.get(shots), "base64"),
    );
    rows.push([name, shots, labels]);
  }
  log(
    `ambient: at most ${gustPeak} sprites split at once in a gust (of ${info.entries})`,
  );
  const cover = await coverShares(
    rows
      .filter(([, shots]) => bgs.has(shots))
      .map(([n, shots]) => [n, shots, bgs.get(shots)]),
  );
  let opaque = true;
  for (const [name, shares] of cover) {
    log(`ambient: ${name} cover ${shares.map((v) => v.toFixed(3)).join(" ")}`);
    if (Math.min(...shares) < 0.97) opaque = false;
  }
  log(`ambient: opacity check ${opaque ? "pass" : "FAIL"}`);
  if (!opaque)
    errs.push("ambient: a swaying sprite drew see-through or with holes");
  // 3. A butterfly over its meadow.
  if (info.flies.length) {
    const m = info.flies[0];
    const cx = (m.x + 0.5) * 16;
    const cy = (m.y + 0.5) * 16;
    await placePlayer(cx, cy + 140);
    const FT = [0, 400, 800, 1200, 1600, 2000];
    const shots = [];
    for (const ms of FT) shots.push(await shotAt(cx, cy, 128, 96, BASE + ms));
    rows.push(["butterfly", shots, FT.map((ms) => `${ms} ms`)]);
  }
  // 3b. Each butterfly colour, wings open and closed, over its meadow.
  {
    const cols = [];
    const labels = [];
    for (const i of [0, 1, 4]) {
      const seen = await farm(
        (g, f, s, a) => {
          const fly = f.ambient.flies[a.i];
          if (!fly) return undefined;
          const out = {};
          for (let t = a.t0; t < a.t0 + 800; t += 10) {
            f.ambient.frozenAt = t;
            f.touch.frozenAt = t;
            f.ambient.update(0, s.day.clock.minutes, f.pos.x, f.pos.y);
            const w = fly.image.texture.key.endsWith("open")
              ? "open"
              : "closed";
            if (!out[w])
              out[w] = {
                t,
                x: fly.image.x,
                y: fly.image.y,
                key: fly.image.texture.key,
              };
          }
          return out;
        },
        { i, t0: BASE + 3000 },
      );
      if (!seen) continue;
      for (const w of ["open", "closed"]) {
        if (!seen[w]) continue;
        await placePlayer(seen[w].x, seen[w].y + 140);
        cols.push(await shotAt(seen[w].x, seen[w].y, 48, 36, seen[w].t));
        labels.push(seen[w].key.replace("butterfly-spring-", ""));
      }
    }
    log(`ambient: butterfly colours shown ${labels.join(", ")}`);
    rows.push(["butterflies", cols, labels, 3]);
  }
  // 3c. The first four birds on their perches (grass, tree, roof, fence), player far.
  {
    const cols = [];
    const labels = [];
    const n = Math.min(4, info.perches.length);
    for (let i = 0; i < n; i++) {
      const q = info.perches[i];
      await placePlayer(q.x, q.y + 160);
      const t = BASE + 20000;
      await farm((g, f, s, a) => {
        f.ambient.frozenAt = a;
        f.touch.frozenAt = a;
        f.ambient.update(0, s.day.clock.minutes, f.pos.x, f.pos.y);
      }, t);
      cols.push(await shotAt(q.x, q.y - 14, 64, 48, t));
      labels.push(q.kind);
    }
    log(`ambient: perched birds on ${labels.join(", ")}`);
    rows.push(["perched", cols, labels, 3]);
  }
  // 4. A bird: perched, the player walks up, it flies off, later lands again.
  // The bird whose perch is nearest the map's middle, so the crops stay on the map.
  const birdCount = Math.min(4, info.perches.length);
  const bi = [...Array(birdCount).keys()].sort(
    (a, b) =>
      Math.hypot(info.perches[a].x - 640, info.perches[a].y - 520) -
      Math.hypot(info.perches[b].x - 640, info.perches[b].y - 520),
  )[0];
  const bird = info.perches[bi];
  const B = BASE + 50000;
  const birdNow = () => farm((g, f, s, a) => f.ambient.birds.birds[a], bi);
  const stepTo = (t) =>
    farm((g, f, s, a) => {
      f.ambient.frozenAt = a;
      f.touch.frozenAt = a;
      f.ambient.update(0, s.day.clock.minutes, f.pos.x, f.pos.y);
    }, t);
  await placePlayer(bird.x, bird.y + 8 * 16);
  await stepTo(B);
  const shots = [await shotAt(bird.x, bird.y - 30, 128, 80, B)];
  const labels = ["perched, player far"];
  await placePlayer(bird.x + 24, bird.y + 24);
  await stepTo(B + 100);
  const fled = (await birdNow()).mode === "fleeing";
  for (const ms of [100, 400, 900]) {
    await stepTo(B + ms);
    shots.push(await shotAt(bird.x, bird.y - 30, 128, 80, B + ms));
    labels.push(`player near, +${ms} ms`);
  }
  // The flight frames: crops that follow the bird, one flap frame each.
  {
    const cols = [];
    const labels = [];
    for (const ms of [100, 190, 280, 370, 460]) {
      await stepTo(B + ms);
      const at = await farm((g, f, s, a) => {
        const im = f.ambient.birdImages[a];
        return { x: im.x, y: im.y, key: im.texture.key };
      }, bi);
      cols.push(await shotAt(at.x, at.y - 4, 48, 36, B + ms));
      labels.push(at.key.replace("bird-spring-", "fly "));
    }
    rows.push(["flight", cols, labels, 3]);
    await stepTo(B + 900);
  }
  await stepTo(B + 3200);
  shots.push(await shotAt(bird.x, bird.y - 30, 128, 80, B + 3200));
  labels.push("gone, +3200 ms");
  // Wait away on the frozen clock until it lands (the player stays near the old perch).
  let t = B + 3200;
  let landed;
  let mid;
  while (t < B + 40000) {
    t += 100;
    await stepTo(t);
    const now = await birdNow();
    if (now.mode === "landing" && !mid) {
      // Halfway down: shoot it over the perch it is coming to.
      mid = true;
      t += 900;
      const lp = info.perches[now.perch];
      shots.push(await shotAt(lp.x, lp.y - 30, 128, 80, t));
      labels.push(`landing, +${t - B} ms`);
      continue;
    }
    if (now.mode === "perched") {
      landed = { t, perch: now.perch };
      break;
    }
  }
  if (landed) {
    const lp = info.perches[landed.perch];
    shots.push(await shotAt(lp.x, lp.y - 30, 128, 80, landed.t));
    labels.push(`landed, +${landed.t - B} ms`);
  }
  log(
    `ambient: bird fled ${fled}, landed again ${!!landed}${landed ? ` on perch ${landed.perch} at +${landed.t - B} ms` : ""}`,
  );
  if (!fled || !landed)
    errs.push("ambient: the bird did not flee and land again");
  rows.push(["bird", shots, labels]);
  await farm((g, f) => {
    f.ambient.frozenAt = undefined;
    f.touch.frozenAt = undefined;
  });
  await writeSheet(rows, [], "art-source/build/review/look-ambient-sheet.png");
  log("ambient: art-source/build/review/look-ambient-sheet.png");
}

/**
 * LOOK_FIXES (note 119 step 11.8a): zoom 2 crops of each small fix on a frozen clock,
 * the camera centred on the subject and the player out of the way. With LOOK_BEFORE, the
 * before run's crops and these side by side in look-fixes-sheet.png (shown at 1x).
 */
async function fixesSheet() {
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 30 * 16;
    f.pos.y = 34 * 16;
  });
  await sleepMs(400);
  // The subjects found on the live sprites: a weed-c with weeds round it, a boulder
  // with stones round it, the most twigs in a view; else a fixed tile.
  const at = await farm((g, f, s) => {
    const imgs = f.sprites.filter((i) => i.active);
    const key = (i) => i.texture.key;
    const near = (a, list, r) =>
      list.filter((b) => Math.hypot(a.x - b.x, a.y - b.y) < r).length;
    const best = (cands, list, r) =>
      cands.sort((a, b) => near(b, list, r) - near(a, list, r))[0];
    const weeds = imgs.filter((i) => key(i).startsWith("weed"));
    const weedC =
      best(
        weeds.filter((i) => key(i).endsWith("-c")),
        weeds,
        48,
      ) ?? weeds[0];
    const stones = imgs.filter((i) => key(i).startsWith("rock-stone"));
    const boulder = best(
      imgs.filter((i) => key(i).startsWith("rock-boulder")),
      stones,
      40,
    );
    // Twigs in the open (no tree within 3 tiles), from the tiles, not the nudged
    // sprites, so the before and after runs pick the same twig.
    const tile = (t) => ({ x: (t.x + 0.5) * 16, y: (t.y + 1) * 16 });
    const twigTiles = [...s.twigs.each()].map(tile);
    const trees = [...s.trees.each()].map(tile);
    const open = twigTiles.filter((t) => near(t, trees, 48) === 0);
    const twig = best(open.length ? open : twigTiles, twigTiles, 56);
    const mail = f.map.services.find((m) => m.kind === "mailbox");
    const pt = (i, dy = -8) =>
      i && { x: Math.round(i.x), y: Math.round(i.y + dy) };
    return {
      weed: pt(weedC),
      boulder: pt(boulder, -12),
      twig: pt(twig),
      mail: mail && { x: (mail.x + 0.5) * 16, y: mail.y * 16 + 4 },
    };
  });
  const T = 1000;
  const shotAt = async (cx, cy, w, h) => {
    const zoom = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.centerOn(a.cx, a.cy);
        if (f.touch) f.touch.frozenAt = a.t;
        if (f.ambient) f.ambient.frozenAt = a.t;
        return c.zoom;
      },
      { cx, cy, t: T },
    );
    await sleepMs(250);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const subjects = [
    ["yard", 62.5 * 16, 8.5 * 16, 288, 176, "yard, no wall"],
    ["weeds", at.weed?.x, at.weed?.y, 144, 96, "weeds, c mid"],
    ["boulder", at.boulder?.x, at.boulder?.y, 144, 96, "boulder, stones"],
    ["twigs", at.twig?.x, at.twig?.y, 144, 96, "twigs"],
    ["soil", 60 * 16, 21.5 * 16, 160, 112, "bed dry | wet"],
    ["mailbox", at.mail?.x - 24, at.mail?.y, 144, 96, "mailbox, bin"],
  ];
  const BEFORE = process.env.LOOK_BEFORE;
  const rows = [];
  for (const [name, x, y, w, h, label] of subjects) {
    if (x === undefined || Number.isNaN(x)) {
      log(`fixes: no ${name} found`);
      continue;
    }
    const shot = await shotAt(x, y, w, h);
    writeFileSync(
      `${OUT}/shots/${TAG}-fix-${name}.png`,
      Buffer.from(shot, "base64"),
    );
    const prev = BEFORE && `${OUT}/shots/${BEFORE}-fix-${name}.png`;
    if (prev && existsSync(prev))
      rows.push([label, [readFileSync(prev).toString("base64"), shot]]);
    else rows.push([label, [shot]]);
    log(`fixes: ${name} at ${Math.round(x)}, ${Math.round(y)}`);
  }
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
  });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after"],
    "art-source/build/review/look-fixes-sheet.png",
    1,
  );
  log("fixes: art-source/build/review/look-fixes-sheet.png");
}

/**
 * LOOK_DEBRIS (note 119 step 12.13 and 12.17): zoom 2 crops of the debris pictures and the
 * object shadows, found by the textures the farm drew. Clears one boulder and one stump
 * through the rules and redraws, to show the shadow goes with the thing.
 */
async function debrisSheet() {
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 30 * 16;
    f.pos.y = 34 * 16;
    // Fell three mature trees of different kinds, so each kind's stump draws.
    const seen = new Set();
    for (const t of s.trees.each())
      if (
        t.stage === 5 &&
        !t.large &&
        !t.stump &&
        !seen.has(t.kind) &&
        seen.size < 3
      ) {
        seen.add(t.kind);
        t.stump = true;
      }
    f.render();
  });
  await sleepMs(400);
  const spots = await farm((g, f) => {
    const imgs = [...new Set([...f.sprites, ...f.children.list])].filter(
      (i) => i.active && i.texture && i.x !== undefined,
    );
    const keyOf = (i) => i.texture.key;
    const pick = (re, n = 1, skip = 0) =>
      imgs
        .filter((i) => re.test(keyOf(i)))
        .sort((a, b) => a.y - b.y || a.x - b.x)
        .slice(skip, skip + n)
        .map((i) => ({ x: i.x, y: i.y, key: keyOf(i) }));
    const near = (a, list, r) =>
      list.filter((b) => Math.hypot(a.x - b.x, a.y - b.y) < r).length;
    const stones = imgs.filter((i) => /^rock-stone/.test(keyOf(i)));
    const peb = imgs.filter((i) => /pebbles/.test(keyOf(i)));
    const twigs = imgs.filter((i) => /^twig-/.test(keyOf(i)));
    const br = imgs.filter((i) => /branch/.test(keyOf(i)));
    const trees = imgs.filter((i) =>
      /tree|oak|pine|birch|ash|beech|yew/.test(keyOf(i)),
    );
    // The densest stone spot, and the branch with most trees around it.
    const field = [...stones].sort(
      (a, b) => near(b, stones, 60) - near(a, stones, 60),
    )[0];
    const wood = [...br].sort(
      (a, b) => near(b, trees, 60) - near(a, trees, 60),
    )[0];
    const count = (list) => list.length;
    return {
      field: field && { x: field.x, y: field.y },
      wood: wood && { x: wood.x, y: wood.y },
      counts: {
        stones: count(stones),
        pebbles: count(peb),
        twigs: count(twigs),
        branches: count(br),
      },
      bin: pick(/^bin-/),
      boulder: [...pick(/^rock-boulder.*-a$/), ...pick(/^rock-boulder.*-b$/)],
      felled: pick(/^stump-felled/, 3),
      large: pick(/^stump-large/),
      log: pick(/^log-hollow/),
      shadows: imgs.filter((i) => /^shadow-/.test(keyOf(i))).length,
    };
  });
  log(`debris: ${JSON.stringify(spots)}`);
  const shotAt = async (cx, cy, w, h) => {
    const zoom = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.centerOn(a.cx, a.cy);
        if (f.touch) f.touch.frozenAt = 0;
        return c.zoom;
      },
      { cx, cy },
    );
    await sleepMs(220);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const one = (list) => list && list[0];
  const rows = [];
  if (spots.field)
    rows.push([
      "stone field",
      [await shotAt(spots.field.x, spots.field.y - 6, 150, 100)],
      ["field"],
      1,
    ]);
  if (spots.wood)
    rows.push([
      "edge wood",
      [await shotAt(spots.wood.x, spots.wood.y - 6, 150, 100)],
      ["twigs and branches"],
      1,
    ]);
  const things = [
    ["bin", one(spots.bin)],
    ["boulder a", spots.boulder[0]],
    ["boulder b", spots.boulder[1]],
    ...spots.felled.map((v, k) => [`felled stump ${k + 1}`, v]),
    ["large stump", one(spots.large)],
    ["hollow log", one(spots.log)],
  ].filter(([, v]) => v);
  const before = [];
  for (const [, v] of things) before.push(await shotAt(v.x, v.y - 8, 56, 48));
  rows.push(["with shadows", before, things.map(([l]) => l), 2]);
  // Clear the first boulder and the felled stump through the rules, and redraw.
  const gone = await farm(
    (g, f, s, a) => {
      const done = [];
      for (const t of a) {
        const x = Math.floor(t.x / 16);
        const y = Math.floor((t.y - 1) / 16);
        if (t.kind === "rock") done.push(f.rocks().remove(x, y));
        else done.push(!!s.trees.at(x, y) && (s.trees.remove(x, y), true));
      }
      f.render();
      return done;
    },
    [
      spots.boulder[0] && { ...spots.boulder[0], kind: "rock" },
      spots.felled[0] && { ...spots.felled[0], kind: "tree" },
    ].filter(Boolean),
  );
  log(`debris: cleared ${JSON.stringify(gone)}`);
  const after = [];
  for (const [label, v] of things)
    if (label === "boulder a" || label === "felled stump 1")
      after.push(await shotAt(v.x, v.y - 8, 56, 48));
  rows.push(["after clearing", after, ["boulder a", "felled stump 1"], 2]);
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
  });
  await writeSheet(
    rows,
    [],
    "art-source/build/review/look-debris-sheet.png",
    1,
  );
  log("debris: art-source/build/review/look-debris-sheet.png");
}

/**
 * LOOK_COTTAGE (note 119 step 12.15 and 12.20): zoom 2 crops of the cottage's details on
 * a frozen clock, the player out of the way: the chimney's smoke every 600 ms over 3 s and
 * while a gust passes it, the water butt and the woodpile by day, the mailbox by the bin
 * with its flag down and up, and the cottage at 19:30, 20:30 and 22:00. Checks the
 * windows are dark by day and lit at night by reading the cottage's lit pane sprites.
 */
async function cottageSheet() {
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 30 * 16;
    f.pos.y = 34 * 16;
  });
  await sleepMs(400);
  const info = await farm((g, f) => {
    const wind = f.ambient.wind;
    const at = f.ambient.smokeAt;
    if (!wind || !at) return undefined;
    // A moment a gust blows hard at the chimney, and the way it blows.
    let gust;
    for (let t = 0; t < 4 * wind.cycle && !gust; t += 100)
      if (Math.abs(wind.strength(t, at.x, at.y)) > 0.9) gust = t;
    const mail = f.map.services.find((m) => m.kind === "mailbox");
    return {
      at,
      gust,
      dir: gust === undefined ? 0 : Math.sign(wind.strength(gust, at.x, at.y)),
      mail: mail && { x: (mail.x + 0.5) * 16, y: mail.y * 16 + 4 },
      lit: f.ambient.lit.length,
    };
  });
  if (!info) {
    log("cottage: no ambient sources or no cottage drawn");
    return;
  }
  log(
    `cottage: smoke at ${info.at.x},${info.at.y}, gust at ${info.gust} (${info.dir}), ${info.lit} lit windows`,
  );
  const shotAt = async (cx, cy, w, h, t) => {
    const zoom = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.centerOn(a.cx, a.cy);
        if (f.touch) f.touch.frozenAt = a.t;
        if (f.ambient) f.ambient.frozenAt = a.t;
        return c.zoom;
      },
      { cx, cy, t },
    );
    await sleepMs(220);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const save = (name, shot) =>
    writeFileSync(
      `${OUT}/shots/${TAG}-cottage-${name}.png`,
      Buffer.from(shot, "base64"),
    );
  const rows = [];
  const sx = info.at.x;
  const sy = info.at.y + 24;
  const calm = [];
  for (let k = 0; k < 6; k++) calm.push(await shotAt(sx, sy, 72, 96, k * 600));
  rows.push(["smoke, calm", calm, calm.map((_, k) => `${k * 600} ms`)]);
  if (info.gust !== undefined) {
    const blow = [];
    for (let k = 0; k < 6; k++)
      blow.push(await shotAt(sx, sy, 72, 96, info.gust + k * 400));
    rows.push([
      `smoke, gust ${info.dir > 0 ? "east" : "west"}`,
      blow,
      blow.map((_, k) => `+${k * 400} ms`),
    ]);
  }
  const L = 929;
  const T = 122;
  const day = [
    await shotAt(L + 10, T + 56, 40, 40, 0),
    await shotAt(L + 108, T + 58, 40, 40, 0),
  ];
  rows.push(["butt, pile", day, ["butt", "woodpile"], 3]);
  const mailShots = [];
  const mailClose = [];
  for (const up of [false, true]) {
    await farm(
      (g, f, s, a) => {
        const mail = s.players.get("p1").mail;
        mail.load([]);
        if (a.up) {
          mail.queue("look-cottage", 0);
          mail.deliver(1);
        }
        f.render();
      },
      { up },
    );
    mailShots.push(await shotAt(info.mail.x - 22, info.mail.y - 2, 112, 72, 0));
    mailClose.push(await shotAt(info.mail.x, info.mail.y - 2, 32, 32, 0));
  }
  await farm((g, f, s) => {
    s.players.get("p1").mail.load([]);
    f.render();
  });
  rows.push(["mailbox, bin", mailShots, ["flag down", "flag up"]]);
  rows.push(["mailbox close", mailClose, ["flag down", "flag up"], 3]);
  const dusk = [];
  for (const [label, minutes] of [
    ["10:00", 600],
    ["19:30", 1170],
    ["20:30", 1230],
    ["22:00", 1320],
  ]) {
    await farm(
      (g, f, s, a) => {
        s.day.clock.minutes = a.minutes;
      },
      { minutes },
    );
    await sleepMs(300);
    const lit = await farm((g, f) =>
      f.ambient.lit.map((i) => [i.visible, Math.round(i.alpha * 100) / 100]),
    );
    log(`cottage: ${label} lit panes ${JSON.stringify(lit)}`);
    const shot = await shotAt(L + 59, T + 50, 130, 90, 0);
    save(`dusk-${minutes}`, shot);
    dusk.push(shot);
  }
  rows.push(["cottage dusk", dusk, ["10:00", "19:30", "20:30", "22:00"]]);
  await farm((g, f, s) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    s.day.clock.minutes = 600;
  });
  await writeSheet(
    rows,
    [],
    "art-source/build/review/look-cottage-sheet.png",
    1,
  );
  log("cottage: art-source/build/review/look-cottage-sheet.png");
}

/**
 * LOOK_PATHEDGE (note 119 step 12.14): zoom 2 crops, on a frozen clock, of the farm's paths
 * where they meet the grass: the east road's west end and its bend, and the north and
 * south exit paths.
 */
/**
 * LOOK_SUMMER (note 119 step 12.11): the same views in spring and in summer (the clock
 * moved 28 days on, the farm scene restarted so the summer sheets paint), side by side.
 */
async function summerSheet() {
  const VIEWS = [
    ["yard and cottage", 62, 12, 2, 320, 200],
    ["meadow, west edge", 8, 21, 2, 320, 200],
    ["hedge gap, west rows 20 to 25", 4.5, 23, 2, 200, 176],
    ["beds with crops", 47, 23, 2, 320, 200],
    ["south bed", 68, 27, 2, 240, 136],
    ["small pond", 73, 25, 2, 240, 176],
    ["yard, zoom 1", 62, 18, 1, 560, 340],
  ];
  // Note 120 package 3 (LOOK_P3=1 with LOOK_SEASONS=1): the woodland floor, the cliff,
  // a meadow and the yard, to seasons-p3.png.
  const p3 = process.env.LOOK_P3 === "1";
  if (p3)
    VIEWS.splice(
      0,
      VIEWS.length,
      ["west woods", 3, 30, 2, 200, 200],
      ["cliff", 24, 6, 2, 320, 200],
      ["meadow, west edge", 8, 21, 2, 320, 200],
      ["yard and cottage", 62, 12, 2, 320, 200],
    );
  const shots = [];
  const seasons = allSeasons
    ? ["spring", "summer", "fall", "winter"]
    : ["spring", "summer"];
  for (const season of seasons) {
    if (season !== "spring") {
      await farm((g, f, s) => {
        s.day.clock.day += 28;
      });
      await farm((g, f) => {
        f.scene.restart({ map: "farm" });
      });
      await sleepMs(1500);
    }
    await farm((g, f, s) => {
      // a season's first morning may open the orders board; close it for the shot
      if (g.scene.isActive("orders")) g.scene.stop("orders");
      s.day.clock.minutes = 600;
      f.pos.x = 30 * 16;
      f.pos.y = 40 * 16;
    });
    const row = [];
    for (const [, x, y, zoom, w, h] of VIEWS) {
      await farm(
        (g, f, s, a) => {
          const c = f.cameras.main;
          c.stopFollow();
          c.removeBounds();
          c.setZoom(a.zoom);
          c.centerOn(a.x * 16, a.y * 16);
          if (f.touch) f.touch.frozenAt = 0;
          if (f.ambient) f.ambient.frozenAt = 0;
        },
        { x, y, zoom },
      );
      await sleepMs(300);
      const clip = {
        x: Math.round(640 - (w * zoom) / 2),
        y: Math.round(400 - (h * zoom) / 2),
        width: w * zoom,
        height: h * zoom,
      };
      row.push((await p.screenshot({ clip })).toString("base64"));
    }
    shots.push(row);
    log(`summer: ${season} shot`);
  }
  await farm(
    (g, f, s, a) => {
      s.day.clock.day -= a.back;
      if (f.touch) f.touch.frozenAt = undefined;
      if (f.ambient) f.ambient.frozenAt = undefined;
      f.cameras.main.setZoom(2);
    },
    { back: 28 * (seasons.length - 1) },
  );
  const rows = VIEWS.map(([label], i) => [label, shots.map((r) => r[i])]);
  const out = allSeasons
    ? `art-source/build/review/seasons-${p3 ? "p3" : "p2"}.png`
    : "art-source/build/review/look-summer-sheet.png";
  await writeSheet(rows, seasons, out, 1);
  log(`summer: ${out}`);
}

async function hedgesSheet() {
  const map = JSON.parse(readFileSync("src/content/maps/farm.json", "utf8"));
  const gaps = [
    ["west", 20, 25],
    ["west", 46, 50],
    ["east", 25, 29],
    ["east", 40, 44],
  ];
  const first = map.nextobjectid - 10;
  const trees = map.layers
    .find((l) => l.name === "markers")
    .objects.filter((o) => o.type === "tree" && o.id >= first)
    .map((o) => ({
      x: o.x / 16,
      y: o.y / 16,
      kind: o.properties.find((q) => q.name === "kind").value,
    }));
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
  });
  const shotAt = async (tx, ty, w, h, px, py) => {
    const zoom = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        f.pos.x = a.px * 16 + 8;
        f.pos.y = a.py * 16 + 8;
        c.stopFollow();
        c.removeBounds();
        c.centerOn(a.cx, a.cy);
        if (f.touch) f.touch.frozenAt = 0;
        if (f.ambient) f.ambient.frozenAt = 0;
        return c.zoom;
      },
      { cx: tx * 16, cy: ty * 16, px, py },
    );
    await sleepMs(300);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const rows = [];
  for (const [side, y0, y1] of gaps) {
    const mid = (y0 + y1) / 2 + 0.5;
    const cx = side === "west" ? 4.5 : 75.5;
    const px = side === "west" ? 5 : 74;
    rows.push([
      `${side} gap, rows ${y0} to ${y1}`,
      [
        await shotAt(
          cx,
          mid,
          200,
          (y1 - y0 + 1) * 16 + 80,
          px,
          Math.floor(mid),
        ),
      ],
    ]);
  }
  const crops = [];
  for (const t of trees)
    crops.push(
      await shotAt(
        t.x + 0.5,
        t.y - 1,
        80,
        100,
        t.x + (t.x < 40 ? 3 : -3),
        t.y + 1,
      ),
    );
  rows.push([
    `new trees (${trees.map((t) => t.kind).join(", ")})`,
    crops.slice(0, 5),
  ]);
  rows.push(["", crops.slice(5)]);
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
  });
  await writeSheet(
    rows,
    [],
    "art-source/build/review/look-hedgerows-sheet.png",
    1,
  );
  log("hedges: art-source/build/review/look-hedgerows-sheet.png");
}

async function pathEdgeSheet() {
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 30 * 16;
    f.pos.y = 34 * 16;
  });
  await sleepMs(400);
  const shotAt = async (tx, ty, w, h) => {
    const zoom = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.centerOn(a.cx, a.cy);
        if (f.touch) f.touch.frozenAt = 0;
        if (f.ambient) f.ambient.frozenAt = 0;
        return c.zoom;
      },
      { cx: tx * 16, cy: ty * 16 },
    );
    await sleepMs(220);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const rows = [
    ["east road, west end", [await shotAt(64, 13.5, 150, 90)]],
    ["east road, bend", [await shotAt(76, 14, 150, 110)]],
    [
      "exit paths",
      [await shotAt(46.5, 3, 110, 110), await shotAt(46.5, 62.5, 110, 110)],
    ],
  ];
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
  });
  await writeSheet(
    rows,
    [],
    "art-source/build/review/look-pathedge-sheet.png",
    1,
  );
  log("pathedge: art-source/build/review/look-pathedge-sheet.png");
}

/**
 * LOOK_EDGES (note 119 step 11.8b): the camera at its extreme scroll by each farm edge,
 * at zoom 2 and zoom 1, whole window shots with the toolbar. The player stands one tile
 * inside the walkable edge and the camera follows as in play (its own bounds). With
 * LOOK_BEFORE, the before run's shots and these side by side in look-edges-sheet.png.
 */
async function edgesSheet() {
  const spots = [
    ["west", 2, 34, "west edge"],
    ["east", 77, 34, "east edge"],
    ["road", 77, 14, "east road"],
    ["south", 20, 62, "south row"],
    ["exit", 46, 62, "south exit"],
    ["north", 20, 4, "under the cliff"],
  ];
  const zooms = [
    ["z2", 1280, 800, 100, 0.5],
    ["z1", 640, 400, 75, 1],
  ];
  const BEFORE = process.env.LOOK_BEFORE;
  const rows = [];
  for (const [z, w, h, percent, k] of zooms) {
    await p.setViewportSize({ width: w, height: h });
    await sleepMs(600);
    await farm(
      (g, f, s, a) => {
        g.registry.set("worldZoom", a.percent);
        f.layoutView();
      },
      { percent },
    );
    for (const [name, x, y, label] of spots) {
      const view = await farm(
        (g, f, s, a) => {
          s.day.clock.minutes = 600;
          f.pos.x = (a.x + 0.5) * 16;
          f.pos.y = (a.y + 1) * 16 - 2;
          if (f.touch) f.touch.frozenAt = 1000;
          if (f.ambient) f.ambient.frozenAt = 1000;
        },
        { x, y },
      );
      await sleepMs(700);
      const cam = await farm((g, f) => {
        const c = f.cameras.main;
        const v = c.worldView;
        const r = (n) => Math.round(n);
        return {
          zoom: c.zoom,
          view: [r(v.x), r(v.y), r(v.width), r(v.height)],
          bounds: [
            r(c._bounds.x),
            r(c._bounds.y),
            r(c._bounds.width),
            r(c._bounds.height),
          ],
        };
      });
      void view;
      const file = `${OUT}/shots/${TAG}-edge-${z}-${name}.png`;
      await p.screenshot({ path: file });
      writeFileSync(file.replace(/png$/, "json"), JSON.stringify(cam));
      log(
        `edges: ${z} ${name} zoom ${cam.zoom} view ${cam.view} bounds ${cam.bounds}`,
      );
      const shot = readFileSync(file).toString("base64");
      const prev = BEFORE && `${OUT}/shots/${BEFORE}-edge-${z}-${name}.png`;
      const tag = `${label}, zoom ${z.slice(1)}`;
      if (prev && existsSync(prev))
        rows.push([
          tag,
          [readFileSync(prev).toString("base64"), shot],
          undefined,
          k,
        ]);
      else rows.push([tag, [shot], undefined, k]);
    }
  }
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    g.registry.set("worldZoom", 100);
  });
  await p.setViewportSize({ width: 1280, height: 800 });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after"],
    "art-source/build/review/look-edges-sheet.png",
    0.5,
  );
  log("edges: art-source/build/review/look-edges-sheet.png");
}

/**
 * LOOK_SOUTHEXIT (note 119 steps 12.12 and 12.22): the delta's arrival at zoom 2 and 1,
 * and the lowest scroll of the delta and the forest at zoom 2, whole window shots.
 */
async function southExitSheet() {
  const spots = [
    ["arrive-z2", "delta", 13, 3, 1280, 800, 100, "arrival, zoom 2"],
    ["arrive-z1", "delta", 13, 3, 640, 400, 75, "arrival, zoom 1"],
    ["delta-low", "delta", 20, 67, 1280, 800, 100, "delta south row"],
    ["forest-low", "forest", 20, 117, 1280, 800, 100, "forest south row"],
  ];
  const BEFORE = process.env.LOOK_BEFORE;
  const rows = [];
  let at = "";
  for (const [name, map, x, y, w, h, percent, label] of spots) {
    await p.setViewportSize({ width: w, height: h });
    await sleepMs(600);
    if (at !== map) {
      await farm(
        (g, f, s, a) => {
          f.scene.restart({ map: a.map, entry: a.entry });
        },
        {
          map,
          entry: map === "delta" ? "from_farm" : undefined,
        },
      );
      await sleepMs(2000);
      at = map;
    }
    await farm(
      (g, f, s, a) => {
        g.registry.set("worldZoom", a.percent);
        f.layoutView();
        s.day.clock.minutes = 600;
        f.pos.x = (a.x + 0.5) * 16;
        f.pos.y = (a.y + 1) * 16 - 2;
        if (f.touch) f.touch.frozenAt = 1000;
        if (f.ambient) f.ambient.frozenAt = 1000;
      },
      { percent, x, y },
    );
    await sleepMs(900);
    const cam = await farm((g, f) => {
      const c = f.cameras.main;
      const v = c.worldView;
      const r = (n) => Math.round(n);
      return {
        view: [r(v.x), r(v.y), r(v.width), r(v.height)],
        bounds: [
          r(c._bounds.x),
          r(c._bounds.y),
          r(c._bounds.width),
          r(c._bounds.height),
        ],
      };
    });
    const file = `${OUT}/shots/${TAG}-sx-${name}.png`;
    await p.screenshot({ path: file });
    log(`southexit: ${name} view ${cam.view} bounds ${cam.bounds}`);
    const shot = readFileSync(file).toString("base64");
    const prev = BEFORE && `${OUT}/shots/${BEFORE}-sx-${name}.png`;
    const k = w > 700 ? 0.5 : 1;
    rows.push([
      label,
      prev && existsSync(prev)
        ? [readFileSync(prev).toString("base64"), shot]
        : [shot],
      undefined,
      k,
    ]);
  }
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    g.registry.set("worldZoom", 100);
    f.scene.restart({ map: "farm" });
  });
  await p.setViewportSize({ width: 1280, height: 800 });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after"],
    "art-source/build/review/look-southexit-sheet.png",
    0.5,
  );
  log("southexit: art-source/build/review/look-southexit-sheet.png");
}

/**
 * LOOK_CLIFF (note 119 steps 12.4 and 12.21): crops of the window at the cliff and the
 * path exits, on a frozen clock, the player a tile inside the edge so the camera sits at
 * its limit. Each spot is [name, zoom id, tile x, tile y, clip anchor, label]; the clip is
 * 640 by 320 px of the window, anchored top, bottom, right or centre.
 */
async function cliffSheet() {
  const spots = [
    ["north-mid", "z1", 24, 4, "top", "cliff, zoom 1"],
    ["north-wide", "z1", 62, 4, "top", "cliff east, zoom 1"],
    ["cave", "z2", 38.5, 5, "top", "cave, zoom 2"],
    ["gap", "z2", 46, 4, "top", "Forest gap, zoom 2"],
    ["top-seam", "z2", 20, 4, "top", "cliff top seam, zoom 2"],
    ["top-seam-z1", "z1", 30, 4, "top", "cliff top seam, zoom 1"],
    ["east-road", "z2", 77, 14, "right", "east road end, zoom 2"],
    ["south-exit", "z2", 46, 62, "bottom", "south exit end, zoom 2"],
  ];
  const zooms = { z2: [1280, 800, 100], z1: [640, 400, 75] };
  const BEFORE = process.env.LOOK_BEFORE;
  const rows = [];
  let cur = "";
  for (const [name, z, x, y, anchor, label] of spots) {
    if (cur !== z) {
      cur = z;
      const [w, h, percent] = zooms[z];
      await p.setViewportSize({ width: w, height: h });
      await sleepMs(600);
      await farm(
        (g, f, s, a) => {
          g.registry.set("worldZoom", a.percent);
          f.layoutView();
        },
        { percent },
      );
    }
    await farm(
      (g, f, s, a) => {
        s.day.clock.minutes = 600;
        f.pos.x = (a.x + 0.5) * 16;
        f.pos.y = (a.y + 1) * 16 - 2;
        if (f.touch) f.touch.frozenAt = 1000;
        if (f.ambient) f.ambient.frozenAt = 1000;
      },
      { x, y },
    );
    await sleepMs(700);
    const [w, h] = zooms[z];
    const cw = Math.min(640, w);
    const ch = Math.min(320, h);
    const clip = {
      x: anchor === "right" ? w - cw : Math.round((w - cw) / 2),
      y:
        anchor === "bottom"
          ? h - ch
          : anchor === "top"
            ? 0
            : Math.round((h - ch) / 2),
      width: cw,
      height: ch,
    };
    const file = `${OUT}/shots/${TAG}-cliff-${name}.png`;
    await p.screenshot({ path: file, clip });
    log(`cliff: ${name}`);
    const shot = readFileSync(file).toString("base64");
    const prev = BEFORE && `${OUT}/shots/${BEFORE}-cliff-${name}.png`;
    if (prev && existsSync(prev))
      rows.push([
        label,
        [readFileSync(prev).toString("base64"), shot],
        undefined,
        1,
      ]);
    else rows.push([label, [shot], undefined, 1]);
  }
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    g.registry.set("worldZoom", 100);
  });
  await p.setViewportSize({ width: 1280, height: 800 });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after"],
    "art-source/build/review/look-cliff-sheet.png",
    1,
  );
  log("cliff: art-source/build/review/look-cliff-sheet.png");
}

/**
 * LOOK_TAGS (note 119 step 12.5): crops of each named object with the player far and
 * near, at zoom 2 and one at zoom 1, on a frozen clock. The camera is centred on the
 * subject; the far player stands 12 tiles below it, the near one a tile or two from
 * it. With LOOK_BEFORE, the before run's near crop beside this run's far and near.
 */
async function tagsSheet() {
  // name, crop centre (tile), crop size (world px), near tile, label
  const subjects = [
    ["bin", [67, 13], [144, 96], [67, 15], "bin, mailbox"],
    ["door", [62, 10], [160, 112], [62, 13], "cottage door"],
    ["cave", [39, 3], [160, 96], [39, 5], "cave"],
    ["shrine", [7, 5], [160, 96], [7, 8], "shrine"],
    ["greenhouse", [26, 11], [176, 128], [26, 14], "greenhouse"],
    ["exit", [76, 14], [160, 112], [77, 14], "east road exit"],
    ["south", [46, 62], [160, 112], [46, 62], "south exit"],
    ["forest", [46, 2], [160, 112], [46, 3], "Forest exit"],
  ];
  const zooms = [
    ["z2", 1280, 800, 100, 1],
    ["z1", 640, 400, 75, 2],
  ];
  const BEFORE = process.env.LOOK_BEFORE;
  const rows = [];
  for (const [z, vw, vh, percent, k] of zooms) {
    await p.setViewportSize({ width: vw, height: vh });
    await sleepMs(600);
    await farm(
      (g, f, s, a) => {
        g.registry.set("worldZoom", a.percent);
        f.layoutView();
      },
      { percent },
    );
    for (const [name, [cx, cy], [w, h], [nx, ny], label] of subjects) {
      if (z === "z1" && name !== "bin") continue;
      const shots = [];
      for (const [who, px, py] of [
        ["far", cx, cy + 12],
        ["near", nx, ny],
      ]) {
        const zoom = await farm(
          (g, f, s, a) => {
            s.day.clock.minutes = 600;
            f.pos.x = (a.px + 0.5) * 16;
            f.pos.y = (a.py + 1) * 16 - 2;
            const c = f.cameras.main;
            c.stopFollow();
            c.removeBounds();
            // At zoom 1 the subject sits lower in the window, clear of the key hints.
            c.centerOn((a.cx + 0.5) * 16, (a.cy + 0.5) * 16 - a.lift / c.zoom);
            if (f.touch) f.touch.frozenAt = 1000;
            if (f.ambient) f.ambient.frozenAt = 1000;
            return c.zoom;
          },
          { px, py, cx, cy, lift: z === "z1" ? vh * 0.2 : 0 },
        );
        // Long enough for a tag's fade (about 200 ms) to finish.
        await sleepMs(700);
        const clip = {
          x: Math.round(vw / 2 - (w * zoom) / 2),
          y: Math.round(vh * (z === "z1" ? 0.7 : 0.5) - (h * zoom) / 2),
          width: Math.round(w * zoom),
          height: Math.round(h * zoom),
        };
        const file = `${OUT}/shots/${TAG}-tag-${z}-${name}-${who}.png`;
        await p.screenshot({ path: file, clip });
        shots.push(file);
        const prev =
          BEFORE && `${OUT}/shots/${BEFORE}-tag-${z}-${name}-${who}.png`;
        if (prev && existsSync(prev)) shots.push(prev);
      }
      // Columns: before (near), after far, after near.
      const b64 = (f) => readFileSync(f).toString("base64");
      const cells =
        shots.length === 4
          ? [shots[3], shots[0], shots[2]].map(b64)
          : shots.map(b64);
      rows.push([`${label}, zoom ${z.slice(1)}`, cells, undefined, k]);
      log(`tags: ${z} ${name}`);
    }
  }
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    g.registry.set("worldZoom", 100);
    f.cameras.main.startFollow(f.player, true);
    f.layoutView();
  });
  await p.setViewportSize({ width: 1280, height: 800 });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after far", "after near"],
    "art-source/build/review/look-tags-sheet.png",
    1,
  );
  log("tags: art-source/build/review/look-tags-sheet.png");
}

/**
 * LOOK_MEADOWS (note 119 step 12.1): the same five meadow views as step 11.6 (west edge,
 * the large pond's north shore, the pine stand, open grass, plain grass with a stray),
 * each centred on its tile at zoom 2 and zoom 1 on a frozen clock, the player out of
 * the way, to playtest-out/shots/<LOOK_TAG>-meadow-<name>-z<zoom>.png. With LOOK_BEFORE,
 * the before run's crops and these side by side in look-meadows2-sheet.png (1x).
 */
async function meadowsSheet() {
  const VIEWS = [
    ["edge", 5, 21, "west edge"],
    ["pond", 35, 47, "pond north"],
    ["trees", 8, 47, "pine stand"],
    ["open", 28, 59, "open grass"],
    ["plain", 56, 30, "plain, stray"],
  ];
  const T = 1000;
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 62 * 16;
    f.pos.y = 10 * 16;
  });
  await sleepMs(400);
  const BEFORE = process.env.LOOK_BEFORE;
  const rows = [];
  for (const zoom of [1, 2]) {
    const w = zoom === 2 ? 320 : 560;
    const h = zoom === 2 ? 200 : 340;
    for (const [name, x, y, label] of VIEWS) {
      await farm(
        (g, f, s, a) => {
          const c = f.cameras.main;
          c.stopFollow();
          c.removeBounds();
          c.setZoom(a.zoom);
          c.centerOn((a.x + 0.5) * 16, (a.y + 0.5) * 16);
          if (f.touch) f.touch.frozenAt = a.t;
          if (f.ambient) f.ambient.frozenAt = a.t;
        },
        { x, y, zoom, t: T },
      );
      await sleepMs(300);
      const clip = {
        x: Math.round(640 - (w * zoom) / 2),
        y: Math.round(400 - (h * zoom) / 2),
        width: w * zoom,
        height: h * zoom,
      };
      const shot = (await p.screenshot({ clip })).toString("base64");
      const file = `${TAG}-meadow-${name}-z${zoom}`;
      writeFileSync(`${OUT}/shots/${file}.png`, Buffer.from(shot, "base64"));
      const prev =
        BEFORE && `${OUT}/shots/${BEFORE}-meadow-${name}-z${zoom}.png`;
      const tag = `${label} z${zoom}`;
      if (prev && existsSync(prev))
        rows.push([tag, [readFileSync(prev).toString("base64"), shot]]);
      else rows.push([tag, [shot]]);
      log(`meadows: ${name} z${zoom}`);
    }
  }
  const strip = await meadowGustStrip();
  if (strip) rows.push(...strip);
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    f.cameras.main.setZoom(2);
  });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after"],
    "art-source/build/review/look-meadows2-sheet.png",
    1,
  );
  log("meadows: art-source/build/review/look-meadows2-sheet.png");
}

/**
 * Step 12.3 (pond edges): each pond whole at zoom 1 and a bank at zoom 2, cropped round the
 * subject on a frozen clock, to playtest-out/shots/<LOOK_TAG>-pond3-<name>.png. With
 * LOOK_BEFORE, the before run's crops and these side by side in look-ponds3-sheet.png (the
 * zoom 1 rows shown at 2x, the zoom 2 rows as shot).
 */
async function pondsSheet() {
  const VIEWS = [
    ["small", 72.5, 21.5, 1, 176, 128, "small pond z1"],
    ["big", 37, 55.5, 1, 336, 288, "large pond z1"],
    ["small-bank", 70, 22.5, 2, 160, 112, "small bank z2"],
    ["big-bank", 31, 51, 2, 160, 112, "large bank z2"],
  ];
  const T = 1000;
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 62 * 16;
    f.pos.y = 10 * 16;
  });
  await sleepMs(400);
  const BEFORE = process.env.LOOK_BEFORE;
  const rows = [];
  for (const [name, x, y, zoom, w, h, label] of VIEWS) {
    await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.setZoom(a.zoom);
        c.centerOn(a.x * 16, a.y * 16);
        if (f.touch) f.touch.frozenAt = a.t;
        if (f.ambient) f.ambient.frozenAt = a.t;
      },
      { x, y, zoom, t: T },
    );
    await sleepMs(300);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    const shot = (await p.screenshot({ clip })).toString("base64");
    writeFileSync(
      `${OUT}/shots/${TAG}-pond3-${name}.png`,
      Buffer.from(shot, "base64"),
    );
    const prev = BEFORE && `${OUT}/shots/${BEFORE}-pond3-${name}.png`;
    const k = zoom === 1 ? 2 : 1;
    if (prev && existsSync(prev))
      rows.push([
        label,
        [readFileSync(prev).toString("base64"), shot],
        null,
        k,
      ]);
    else rows.push([label, [shot], null, k]);
    log(`ponds3: ${name}`);
  }
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    f.cameras.main.setZoom(2);
  });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after"],
    "art-source/build/review/look-ponds3-sheet.png",
    1,
  );
  log("ponds3: art-source/build/review/look-ponds3-sheet.png");
}

/**
 * Step 12.23 (flower sway): a zoom 2 crop of the pond meadow on a frozen clock, in the
 * calm and through a gust (frames round the moment the gust's middle passes it), shown
 * at 2x, as one sheet row; logs the head chunks and how many lean at the peak.
 */
async function meadowGustStrip() {
  const cx = 35.5 * 16;
  const cy = 48.5 * 16;
  const plan = await farm(
    (g, f, s, a) => {
      const wind = f.ambient?.windField();
      if (!wind) return undefined;
      const gust = wind.gust(1);
      let best = gust.start;
      let top = 0;
      for (let t = gust.start; t < gust.start + gust.travel; t += 10) {
        const v = Math.abs(wind.strength(t, a.cx, a.cy));
        if (v > top) {
          top = v;
          best = t;
        }
      }
      return { start: gust.start, peak: Math.round(best) };
    },
    { cx, cy },
  );
  if (!plan) {
    log("meadows: no wind here");
    return undefined;
  }
  const frames = [
    ["calm", plan.start - 500],
    ["-400", plan.peak - 400],
    ["-200", plan.peak - 200],
    ["peak", plan.peak],
    ["+200", plan.peak + 200],
    ["+400", plan.peak + 400],
  ];
  const w = 120;
  const h = 72;
  const shots = [];
  let leaning = 0;
  let chunks = 0;
  for (const [, t] of frames) {
    const n = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.setZoom(2);
        c.centerOn(a.cx, a.cy);
        f.touch.frozenAt = a.t;
        f.ambient.frozenAt = a.t;
        return 0;
      },
      { cx, cy, t },
    );
    void n;
    await sleepMs(300);
    const lean = await farm((g, f) => {
      const src = f.ambient?.src;
      const heads = src?.flowers ?? [];
      return {
        chunks: heads.length,
        leaning: heads.filter((h) => h.image.x !== h.x).length,
      };
    });
    chunks = lean.chunks;
    leaning = Math.max(leaning, lean.leaning);
    const clip = { x: 640 - w, y: 400 - h, width: 2 * w, height: 2 * h };
    shots.push((await p.screenshot({ clip })).toString("base64"));
  }
  log(`meadows: ${chunks} flower head chunks, at most ${leaning} leaning`);
  return [
    [
      "gust, pond z2",
      shots,
      frames.map(([l]) => (l === "calm" ? "calm" : `${l} ms`)),
      2,
    ],
  ];
}

/**
 * LOOK_CROPS (note 119 step 12.2): the bed (x 56 to 63, y 19 to 27; dry west half,
 * watered east half, the four stages from west to east in each) on a frozen clock at
 * zoom 2 and zoom 1, and the ripe stage's two columns close at zoom 2, to
 * playtest-out/shots/<LOOK_TAG>-crops-<name>.png. With LOOK_BEFORE, the before run's
 * crops and these side by side in look-crops2-sheet.png (each shown at 2x).
 */
async function cropsSheet() {
  const T = 1000;
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 62 * 16;
    f.pos.y = 10 * 16;
  });
  await sleepMs(400);
  const BEFORE = process.env.LOOK_BEFORE;
  const VIEWS = [
    ["z2", 2, 60, 22.9, 152, 172, "bed, zoom 2"],
    ["z1", 1, 60, 22.9, 152, 172, "bed, zoom 1"],
    ["ripe-dry", 2, 59.5, 22.9, 40, 172, "ripe column, dry"],
    ["ripe-wet", 2, 63.5, 22.9, 40, 172, "ripe column, wet"],
  ];
  const rows = [];
  for (const [name, zoom, x, y, w, h, label] of VIEWS) {
    await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.setZoom(a.zoom);
        c.centerOn(a.x * 16, a.y * 16);
        if (f.touch) f.touch.frozenAt = a.t;
        if (f.ambient) f.ambient.frozenAt = a.t;
      },
      { x, y, zoom, t: T },
    );
    await sleepMs(300);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    const shot = (await p.screenshot({ clip })).toString("base64");
    writeFileSync(
      `${OUT}/shots/${TAG}-crops-${name}.png`,
      Buffer.from(shot, "base64"),
    );
    const prev = BEFORE && `${OUT}/shots/${BEFORE}-crops-${name}.png`;
    if (prev && existsSync(prev))
      rows.push([label, [readFileSync(prev).toString("base64"), shot]]);
    else rows.push([label, [shot]]);
    log(`crops: ${name}`);
  }
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    f.cameras.main.setZoom(2);
  });
  if (!BEFORE) return;
  await writeSheet(
    rows,
    ["before", "after"],
    "art-source/build/review/look-crops2-sheet.png",
    2,
  );
  log("crops: art-source/build/review/look-crops2-sheet.png");
}

/**
 * LOOK_SAPLINGS (note 119 step 12.9): the block of young trees (a row per kind, the
 * stages 1 to 4 west to east, then a felled tree's stump) on a frozen clock at zoom 2 and
 * zoom 1, to playtest-out/shots/<LOOK_TAG>-saplings-<name>.png. Checks the young trees
 * and stumps cover the ground as drawn (`coverShares`, every frame the same picture).
 * With LOOK_BEFORE, the before run's crops and these side by side in
 * look-saplings-sheet.png (each shown at 2x).
 */
async function saplingsSheet() {
  const T = 1000;
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 62 * 16;
    f.pos.y = 10 * 16;
  });
  await sleepMs(400);
  const BEFORE = process.env.LOOK_BEFORE;
  const VIEWS = [
    ["z2", 2, 56.5, 25, 192, 216, "block, zoom 2"],
    ["z1", 1, 56.5, 25, 192, 216, "block, zoom 1"],
  ];
  const rows = [];
  for (const [name, zoom, x, y, w, h, label] of VIEWS) {
    await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.setZoom(a.zoom);
        c.centerOn(a.x * 16, a.y * 16);
        if (f.touch) f.touch.frozenAt = a.t;
        if (f.ambient) f.ambient.frozenAt = a.t;
      },
      { x, y, zoom, t: T },
    );
    await sleepMs(300);
    const clip = {
      x: Math.round(640 - (w * zoom) / 2),
      y: Math.round(400 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    const shot = (await p.screenshot({ clip })).toString("base64");
    writeFileSync(
      `${OUT}/shots/${TAG}-saplings-${name}.png`,
      Buffer.from(shot, "base64"),
    );
    const prev = BEFORE && `${OUT}/shots/${BEFORE}-saplings-${name}.png`;
    if (prev && existsSync(prev))
      rows.push([label, [readFileSync(prev).toString("base64"), shot]]);
    else rows.push([label, [shot]]);
    log(`saplings: ${name}`);
  }
  // What the scene drew for each young tree and stump (the texture key per tile).
  const keys = await farm(
    (g, f, s, a) => {
      const out = [];
      for (const y of a.ys)
        for (const x of a.xs) {
          const im = f.sprites.find(
            (i) =>
              Math.floor(i.x / 16) === x &&
              Math.round(i.y) === (y + 1) * 16 &&
              i.texture?.key?.match(/tree|stump/),
          );
          out.push(`${x},${y}: ${im?.texture.key ?? "-"}`);
        }
      return out;
    },
    { xs: SAPLING_XS, ys: SAPLING_YS },
  );
  log(`saplings drawn: ${keys.join("; ")}`);
  // Each bush (stage 4) rustles as the touch code moves it: frames on the frozen clock at
  // zoom 2, cropped round it, and the opacity check of the touch sheet (step 11.7a).
  const FRAMES = [0, 80, 160, 240];
  const BASE = 100000;
  await farm(
    (g, f, s, a) => {
      const c = f.cameras.main;
      c.setZoom(2);
      c.centerOn(a.x * 16, a.y * 16);
    },
    { x: 56.5, y: 25 },
  );
  await sleepMs(300);
  const rustle = [];
  const bgs = new Map();
  const frames = new Map();
  for (const [r, y] of SAPLING_YS.entries()) {
    const x = SAPLING_XS[3];
    const key = `t:${x},${y}`;
    const kind = await farm((g, f, s, a) => f.touch.kindOf(a) ?? "none", key);
    await farm(
      (g, f, s, a) => {
        f.touch.frozenAt = a.base;
        f.touch.poke(a.key, 0, 1);
      },
      { key, base: BASE },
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
      clip = {
        x: Math.round(((x + 0.5) * 16 - 18 - view.x) * view.zoom),
        y: Math.round(((y + 1) * 16 + 4 - 46 - view.y) * view.zoom),
        width: 36 * view.zoom,
        height: 46 * view.zoom,
      };
      shots.push((await p.screenshot({ clip })).toString("base64"));
    }
    // Hidden: every sprite drawn for the tile (a redraw may have replaced the entry's).
    const hide = (on) =>
      farm(
        (g, f, s, a) => {
          f.touch.entries.get(a.key)?.image.setVisible(a.on);
          for (const im of f.sprites)
            if (
              Math.floor(im.x / 16) === a.x &&
              Math.round(im.y) === (a.y + 1) * 16 &&
              im.texture?.key?.startsWith("tree-")
            )
              im.setVisible(a.on);
        },
        { key, x, y, on },
      );
    // A redraw (the clock's tick) between the hide and the shot shows the tree again:
    // retry while the hidden shot still matches the rest frame.
    let bg = shots[0];
    for (let k = 0; k < 4 && bg === shots[0]; k++) {
      await hide(false);
      await sleepMs(200);
      bg = (await p.screenshot({ clip })).toString("base64");
    }
    bgs.set(shots, bg);
    await hide(true);
    await farm((g, f) => {
      f.touch.frozenAt = undefined;
    });
    await sleepMs(300);
    // The frames side by side in one picture, so the strip fits the sheet's cells.
    const strip = await p.evaluate(async (shots) => {
      const ims = await Promise.all(
        shots.map(async (b64) => {
          const im = new Image();
          im.src = `data:image/png;base64,${b64}`;
          await im.decode();
          return im;
        }),
      );
      const c = document.createElement("canvas");
      c.width = ims.reduce((w, im) => w + im.width + 4, 0);
      c.height = ims[0].height;
      const ctx = c.getContext("2d");
      ctx.fillStyle = "#202020";
      ctx.fillRect(0, 0, c.width, c.height);
      let x = 0;
      for (const im of ims) {
        ctx.drawImage(im, x, 0);
        x += im.width + 4;
      }
      return c.toDataURL("image/png").split(",")[1];
    }, shots);
    writeFileSync(
      `${OUT}/shots/${TAG}-saplings-rustle-${r}.png`,
      Buffer.from(strip, "base64"),
    );
    rustle.push([
      `${SAPLING_KINDS[r]} bush (${kind})`,
      [strip],
      [`rustle ${FRAMES.join(", ")} ms`],
    ]);
    frames.set(strip, shots);
  }
  const cover = await coverShares(
    rustle.map(([name, [strip]]) => {
      const shots = frames.get(strip);
      return [name, shots, bgs.get(shots)];
    }),
  );
  // The dark crowns (pine, yew) must cover 97% in every frame, as the touch sheet's. The
  // oak's and birch's lit leaves are within the helper's colour step of the grass, so a
  // leaf slid 2 px over a lit patch counts as ground: their shares are logged, not judged
  // (look at the strips).
  let opaque = true;
  for (const [k, [name, shares]] of cover.entries()) {
    const judged = ["pine", "mahogany"].includes(SAPLING_KINDS[k]);
    log(
      `saplings: ${name} cover ${shares.map((v) => v.toFixed(3)).join(" ")}${judged ? "" : " (not judged)"}`,
    );
    if (judged && Math.min(...shares) < 0.97) opaque = false;
  }
  log(`saplings: rustle opacity check ${opaque ? "pass" : "FAIL"}`);
  if (!opaque) errs.push("saplings: a rustling young tree drew with holes");
  await farm((g, f) => {
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
    f.cameras.main.setZoom(2);
  });
  if (!BEFORE) return;
  await writeSheet(
    [...rows, ...rustle],
    ["before", "after"],
    "art-source/build/review/look-saplings-sheet.png",
    2,
  );
  log("saplings: art-source/build/review/look-saplings-sheet.png");
}

/**
 * LOOK_TREES2 (note 119 step 12.19): a grown tree of each drawing (oak, birch, pine, yew)
 * shaken by a chop and leaned by a gust on a frozen clock (`touch.frozenAt`), zoom 2
 * crops round the tree; the shake of a tree faded over the player; a stand at zoom 1
 * still and at a gust's lean. Each shaking or swaying tree's cover is checked as the
 * step 11.7a check does. With LOOK_BEFORE, the before run's rows over this run's.
 */
async function trees2Sheet() {
  const BEFORE = process.env.LOOK_BEFORE;
  const SHAKE = [0, 30, 60, 95, 160, 190, 230, 310];
  await farm((g, f, s) => {
    s.day.clock.minutes = 600;
  });
  // A lone tree of each drawing (no other tree sprite near), and its first gust's leans.
  const info = await farm((g, f) => {
    const wind = f.ambient.wind;
    const entries = [...f.touch.entries.entries()].filter(
      ([k]) => k.startsWith("t:") || k.startsWith("wood:"),
    );
    const near = (e, k, dx, dy) =>
      entries.filter(
        ([k2, e2]) =>
          k2 !== k &&
          Math.abs(e2.image.x - e.image.x) < dx &&
          Math.abs(e2.image.y - e.image.y) < dy,
      ).length;
    const times = (x, y) => {
      for (let n = 0; n < 6; n++) {
        const gs = wind.gust(n);
        const out = [];
        let last = 0;
        for (let t = gs.start; t < gs.start + gs.travel; t += 10) {
          const v = wind.sway(t, x, y, "tree");
          if (v !== last) out.push([t, v]);
          last = v;
        }
        if (out.length) return { calm: gs.start - 1000, changes: out };
      }
      return undefined;
    };
    const pick = (art) => {
      // On the map, clear of its edges, so the crop shows no void past the margin.
      const mw = f.map.width * 16;
      const mh = f.map.height * 16;
      const all = entries.filter(
        ([, e]) =>
          e.image.texture.key.startsWith(`tree-${art}-grown-`) &&
          e.image.x > 48 &&
          e.image.x < mw - 48 &&
          e.image.y > 112 &&
          e.image.y < mh - 16,
      );
      const best = all
        .map(([k, e]) => [k, e, near(e, k, 56, 80) * 100 + near(e, k, 96, 120)])
        .sort((a, b) => a[2] - b[2])[0];
      if (!best) return undefined;
      const [k, e] = best;
      return {
        key: k,
        x: e.image.x,
        y: e.image.y,
        h: e.image.height,
        times: times(e.image.x, e.image.y),
      };
    };
    // The stand: the farm tree with the most trees round it.
    const crowd = entries
      .filter(([k]) => k.startsWith("t:"))
      .map(([k, e]) => [k, e, near(e, k, 96, 96)])
      .sort((a, b) => b[2] - a[2])[0];
    return {
      stand: crowd && {
        key: crowd[0],
        x: crowd[1].image.x,
        y: crowd[1].image.y,
        times: times(crowd[1].image.x, crowd[1].image.y),
      },
      trees: Object.fromEntries(
        ["oak", "birch", "pine", "yew"].map((a) => [a, pick(a)]),
      ),
      count: entries.length,
    };
  });
  log(
    `trees2: ${info.count} trees registered; picked ${JSON.stringify(
      Object.fromEntries(
        Object.entries(info.trees).map(([a, t]) => [a, t && t.key]),
      ),
    )}`,
  );
  const shotAt = async (cx, cy, w, h, t, zoomTo) => {
    const zoom = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        if (a.zoomTo) c.setZoom(a.zoomTo);
        c.centerOn(a.cx, a.cy);
        f.touch.frozenAt = a.t;
        f.ambient.frozenAt = a.t;
        return c.zoom;
      },
      { cx, cy, t, zoomTo },
    );
    await sleepMs(150);
    const { width, height } = p.viewportSize();
    const clip = {
      x: Math.round(width / 2 - (w * zoom) / 2),
      y: Math.round(height / 2 - (h * zoom) / 2),
      width: w * zoom,
      height: h * zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const placePlayer = (x, y) =>
    farm(
      (g, f, s, a) => {
        f.pos.x = a.x;
        f.pos.y = a.y;
      },
      { x, y },
    );
  // Hide one tree on every frame (a world redraw makes a new sprite), for the cover check.
  const hide = (key) =>
    farm((g, f, s, a) => {
      window.__hideKey = a;
      if (!window.__hider) {
        window.__hider = () => {
          const e = window.__hideKey && f.touch.entries.get(window.__hideKey);
          if (e) e.image.setVisible(false);
        };
        f.events.on("postupdate", window.__hider);
      }
      if (!a) {
        f.events.off("postupdate", window.__hider);
        window.__hider = undefined;
        for (const e of f.touch.entries.values())
          if (e.image.active) e.image.setVisible(true);
      }
    }, key);
  const rows = [];
  const covers = [];
  const W = 64;
  const H = 92;
  for (const art of ["oak", "birch", "pine", "yew"]) {
    const t = info.trees[art];
    if (!t?.times) {
      log(`trees2: no ${art} (or no gust over it)`);
      continue;
    }
    const cy = t.y - H / 2 + 6;
    await placePlayer(t.x, t.y + 120);
    await sleepMs(300);
    const calm = t.times.calm;
    // The chop shake: poked at the calm time, frames after it.
    await farm(
      (g, f, s, a) => {
        f.touch.frozenAt = a.t;
        f.touch.poke(a.key, 0, 1);
      },
      { key: t.key, t: calm },
    );
    const shake = [];
    for (const ms of SHAKE) shake.push(await shotAt(t.x, cy, W, H, calm + ms));
    rows.push([`${art} chop`, shake, SHAKE.map((ms) => `${ms} ms`)]);
    // The gust: the calm, then each change of the lean.
    const changes = t.times.changes.slice(0, 6);
    const gust = [await shotAt(t.x, cy, W, H, calm - 600)];
    for (const [ms] of changes)
      gust.push(await shotAt(t.x, cy, W, H, ms + 0.5));
    rows.push([
      `${art} gust`,
      gust,
      ["calm", ...changes.map(([ms, v]) => `+${ms - calm} ms, ${v} px`)],
    ]);
    await hide(t.key);
    await sleepMs(300);
    const bg = await shotAt(t.x, cy, W, H, calm - 600);
    await hide(undefined);
    covers.push([`${art} chop`, shake, bg], [`${art} gust`, gust, bg]);
  }
  // A tree faded over the player, shaking: walk out and back in on the frozen clock.
  const ft = info.trees.oak;
  if (ft?.times) {
    const calm = ft.times.calm;
    const cy = ft.y - H / 2 + 6;
    await farm((g, f, s, a) => {
      f.touch.frozenAt = a;
    }, calm);
    await placePlayer(ft.x, ft.y + 60);
    await sleepMs(300);
    await placePlayer(ft.x + 4, ft.y - 14);
    await sleepMs(400);
    const faded = [];
    for (const ms of SHAKE) faded.push(await shotAt(ft.x, cy, W, H, calm + ms));
    rows.push(["oak faded", faded, SHAKE.map((ms) => `${ms} ms`)]);
  }
  // The player just in front of a shaking trunk: the crown's bands sort as the tree.
  if (ft?.times) {
    const calm = ft.times.calm;
    const cy = ft.y - H / 2 + 6;
    await placePlayer(ft.x + 4, ft.y + 6);
    await sleepMs(300);
    await farm(
      (g, f, s, a) => {
        f.touch.frozenAt = a.t;
        f.touch.poke(a.key, 0, -1);
      },
      { key: ft.key, t: calm },
    );
    const front = [];
    for (const ms of [0, 60, 190])
      front.push(await shotAt(ft.x, cy + 10, W, H + 20, calm + ms));
    rows.push(["oak, player in front", front, ["0 ms", "60 ms", "190 ms"]]);
  }
  // A stand at zoom 1 (frames shown at 2x): still, then at the gust's strongest lean.
  const st = info.stand;
  if (st?.times) {
    await placePlayer(st.x, st.y + 150);
    await sleepMs(400);
    const strongest = [...st.times.changes].sort(
      (a, b) => Math.abs(b[1]) - Math.abs(a[1]),
    )[0];
    const stand = [
      await shotAt(st.x, st.y - 40, 240, 150, st.times.calm - 600, 1),
      await shotAt(st.x, st.y - 40, 240, 150, strongest[0] + 0.5, 1),
    ];
    rows.push(["stand, zoom 1", stand, ["still", `gust, ${strongest[1]} px`]]);
    await farm((g, f) => f.layoutView());
    await sleepMs(400);
    // Cost at zoom 2 over the stand in a gust: sprites split and pieces drawn, and the
    // time of one update steady (the lean holds) and churning (each call a new lean).
    const cost = await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.centerOn(a.x, a.y);
        const view = c.worldView;
        const tm = f.touch;
        const time = (ts) => {
          const t0 = performance.now();
          for (let i = 0; i < 200; i++) {
            tm.frozenAt = ts[i % ts.length];
            tm.update(0, view);
          }
          return (performance.now() - t0) / 200;
        };
        const steady = time([a.t]);
        const split = tm.splitKeys.size;
        let pieces = 0;
        for (const e of tm.entries.values())
          pieces += e.bend ? 1 + e.bands.length : e.top ? 2 : 0;
        const churn = time(a.ts);
        return { steady, churn, split, pieces, sprites: tm.entries.size };
      },
      {
        x: st.x,
        y: st.y,
        t: strongest[0] + 0.5,
        ts: st.times.changes.map(([t]) => t + 0.5),
      },
    );
    log(
      `trees2: gust cost at zoom 2: ${cost.split} sprites split (of ${cost.sprites}), ${cost.pieces} pieces drawn; update ${cost.steady.toFixed(3)} ms steady, ${cost.churn.toFixed(3)} ms churning`,
    );
  }
  const peak = await farm((g, f) => f.touch.splitKeys.size);
  await farm((g, f) => {
    f.touch.frozenAt = undefined;
    f.ambient.frozenAt = undefined;
  });
  log(`trees2: ${peak} sprites split at the last frame`);
  const cover = await coverShares(covers);
  let opaque = true;
  for (const [name, shares] of cover) {
    log(`trees2: ${name} cover ${shares.map((v) => v.toFixed(3)).join(" ")}`);
    // The birch is logged, not judged (as step 12.9): its lit leaves are within the
    // helper's colour step of the grass, so a moved strand reads as uncovered.
    if (!name.startsWith("birch") && Math.min(...shares) < 0.97) opaque = false;
  }
  log(`trees2: opacity check ${opaque ? "pass" : "FAIL"}`);
  if (!opaque)
    errs.push("trees2: a moving tree drew see-through or with holes");
  // Save every row's frames, then pair them with the before run's.
  const slug = (name) => name.replace(/[^a-z0-9]+/g, "-").replace(/-$/, "");
  for (const [name, shots] of rows)
    shots.forEach((b64, i) =>
      writeFileSync(
        `${OUT}/shots/${TAG}-trees2-${slug(name)}-${i}.png`,
        Buffer.from(b64, "base64"),
      ),
    );
  if (!BEFORE) return;
  const sheet = [];
  for (const [name, shots, labels, k] of rows) {
    const prev = shots.map(
      (_, i) => `${OUT}/shots/${BEFORE}-trees2-${slug(name)}-${i}.png`,
    );
    if (prev.every((f) => existsSync(f)))
      sheet.push([
        `${name}, before`,
        prev.map((f) => readFileSync(f).toString("base64")),
        labels,
        k,
      ]);
    sheet.push([`${name}, after`, shots, labels, k]);
  }
  await writeSheet(sheet, [], "art-source/build/review/look-trees2-sheet.png");
  log("trees2: art-source/build/review/look-trees2-sheet.png");
}

/**
 * LOOK_SOILWEAR (note 119 step 12.16): the clods of a fresh hoe at four ages, and the prints
 * of a walk over the dry and the wet bed, just made and 5 s on. The ages are set on the
 * effect owner (backdated), the rest is the scene's own draw.
 */
async function soilWearSheet() {
  // A fresh patch of 9 by 4 tiles north of where the player stands: dry on the east, wet
  // on the west, tilled here so the look does not depend on the other beds.
  const o = await farm((g, f, s) => {
    s.day.clock.minutes = 600;
    f.pos.x = 70 * 16;
    f.pos.y = 31 * 16;
    const ox = Math.floor(f.pos.x / 16);
    const oy = Math.floor(f.pos.y / 16) - 5;
    for (let y = oy; y < oy + 4; y++)
      for (let x = ox - 4; x <= ox + 4; x++) {
        s.farm.till(x, y);
        const pl = s.farm.plotAt(x, y);
        if (pl && x < ox) pl.wateredToday = true;
      }
    return { ox, oy };
  });
  await sleepMs(2500);
  // The camera follows the player, so the crop is read off its view: the world rect
  // (tx, ty, w, h in px) at the camera's own zoom.
  const shotAt = async (tx, ty, w, h) => {
    await farm(
      (g, f, s, a) => {
        const c = f.cameras.main;
        c.stopFollow();
        c.removeBounds();
        c.centerOn(a.cx, a.cy);
      },
      { cx: tx * 16, cy: ty * 16 },
    );
    await sleepMs(150);
    const v = await farm((g, f) => {
      const c = f.cameras.main;
      return { x: c.worldView.x, y: c.worldView.y, zoom: c.zoom };
    });
    const clip = {
      x: Math.round((tx * 16 - w / 2 - v.x) * v.zoom),
      y: Math.round((ty * 16 - h / 2 - v.y) * v.zoom),
      width: w * v.zoom,
      height: h * v.zoom,
    };
    return (await p.screenshot({ clip })).toString("base64");
  };
  const walkRow = [];
  for (const after of [0, 5000]) {
    await farm(
      (g, f, s, a) => {
        const w = f.wearOf();
        w.clear();
        const now = f.time.now - a.after;
        // Along a dry row (east, going out), a wet row (west, coming back) and down the middle.
        const L = 16;
        for (let x = (a.ox + 1) * L; x < (a.ox + 5) * L; x += 6)
          w.walk(6, x, (a.oy + 1) * L + 10, 1, 0, true, now);
        for (let x = a.ox * L - 2; x > (a.ox - 4) * L; x -= 6)
          w.walk(6, x, (a.oy + 2) * L + 10, -1, 0, true, now);
        for (let y = a.oy * L + 4; y < (a.oy + 4) * L; y += 6)
          w.walk(6, (a.ox + 3) * L + 8, y, 0, 1, true, now);
        w.prints.forEach((q) => (q.born = now));
      },
      { after, ox: o.ox, oy: o.oy },
    );
    await sleepMs(60);
    walkRow.push(await shotAt(o.ox + 0.5, o.oy + 2, 160, 80));
  }
  // The hoed tile: the camera is centred on it (crop from its world position and the
  // camera's view), then each age is set on the effect owner and shot 60 ms on, so the
  // ages are backdated by that much.
  const hoeRow = [];
  await farm((g, f) => {
    f.wearOf().clear();
    if (f.touch) f.touch.frozenAt = 0;
    if (f.ambient) f.ambient.frozenAt = 0;
  });
  const hx = o.ox + 1,
    hy = o.oy + 1;
  const SETTLE = 60;
  await shotAt(hx + 0.5, hy + 0.5, 48, 48); // centres the camera on the tile
  const view = await farm((g, f) => {
    const c = f.cameras.main;
    return { x: c.worldView.x, y: c.worldView.y, zoom: c.zoom };
  });
  const box = 48;
  const hoeClip = {
    x: Math.round(((hx + 0.5) * 16 - box / 2 - view.x) * view.zoom),
    y: Math.round(((hy + 0.5) * 16 - box / 2 - view.y) * view.zoom),
    width: box * view.zoom,
    height: box * view.zoom,
  };
  for (const age of [0, 200, 600, 2000]) {
    await farm(
      (g, f, s, a) => {
        const w = f.wearOf();
        w.clear();
        w.hoe(a.x, a.y, 1000);
        w.thrown[0].at = f.time.now - a.age;
      },
      { age: Math.max(0, age - SETTLE), x: hx, y: hy },
    );
    await sleepMs(SETTLE);
    hoeRow.push((await p.screenshot({ clip: hoeClip })).toString("base64"));
  }
  await farm((g, f) => {
    f.wearOf()?.clear();
    if (f.touch) f.touch.frozenAt = undefined;
    if (f.ambient) f.ambient.frozenAt = undefined;
  });
  await writeSheet(
    [
      ["hoed: 0, 200, 600, 2000 ms", hoeRow, undefined, 1],
      ["walk: just now, 5 s on", walkRow, undefined, 1],
    ],
    [],
    "art-source/build/review/look-soilwear-sheet.png",
    1,
  );
  log("soilwear: art-source/build/review/look-soilwear-sheet.png");
}
