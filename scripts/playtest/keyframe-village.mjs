// Key frame 2, the village square (note 125). One page, two frames of Hearthwell at 3x,
// spring, 10:00, sunny, window 2050 by 1210, the camera on the square and the library:
//   today.png  the village as the game draws it today (the old shell art)
//   full.png   the target: the same map painted by the farm's version 10 passes, with the
//              changes listed in note 125 "Key frame 2" made in page JS before the repaint
//   BASE_URL=http://localhost:5190/ node scripts/playtest/keyframe-village.mjs <out dir>
// Then: python3 scripts/art/keyframe_village.py <out dir> (grey copy, side by side, stats).
//
// How the target is made, all in the page, nothing in the game's files:
// - the farm type list gets one more entry naming Hearthwell, so every pass gated on
//   isFarmMap (version 10 ground, path and water edges, meadow, colour v3, woods floor and
//   tree clumps) paints the village;
// - the map json held in memory is edited (the square paved, the lot placeholders cleared,
//   tree markers added), then the scene restarts and paints it;
// - the buildings are the farm cottage pictures, recoloured and placed on the lots, with the
//   game's own foot shadow; props and litter are the game's object pictures.
// A target picture, not a build: nothing here changes the game.
import fs from "node:fs";
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
// KF_BRIDGE=arch|a|b|c|d|b2|b3|b4|b2-winter picks the bridge: arch, the default, is the
// game's own stone humpback (BR4, bridge-arch-spring from the sheet); a is the game's own
// timber bridge (bridge-road-spring); the rest are BR2, BR3 mock-ups in
// art-source/build/mock/bridge/. KF_FRAME names the target file.
const KF_BRIDGE = process.env.KF_BRIDGE ?? "arch";
const FULL = process.env.KF_FRAME ?? "full.png";
const bridgeMock =
  KF_BRIDGE === "a" || KF_BRIDGE === "arch"
    ? null
    : "data:image/png;base64," +
      fs
        .readFileSync(
          new URL(
            `../../art-source/build/mock/bridge/bridge-${KF_BRIDGE}.png`,
            import.meta.url,
          ),
        )
        .toString("base64");
// The camera's centre in world pixels: the library (lot x 36 to 46) on the west bank, the
// river and the middle bridge, the square (x 64 to 80, y 54 to 70) to the east.
// KF_CAM=hall moves it to the hall (note 127 lot x 75 to 94, y 6 to 15, door (85, 15)) at the
// head of the island avenue; KF_CAM=outpost to the Outpost (lot x 97 to 108, y 52 to 59).
const KF_HALL = process.env.KF_HALL === "restored" ? "restored" : "ruined";
// KF_CAM=library moves it to the library (note 127 lot x 17 to 26, y 21 to 28, door (22, 28)).
// KF_CAM=healer moves it to the elf healer (note 127 lot x 45 to 54, y 82 to 89, door (50, 89)).
// KF_CAM=store moves it to the general store (lot x 44 to 53, y 52 to 59, door (49, 59)).
// KF_CAM=hatter moves it to the hatter (lot x 18 to 27, y 52 to 59, door (23, 59)).
// KF_CAM=smithy moves it to the smithy (lot x 39 to 48, y 21 to 28, door (44, 28)).
// KF_CAM=sawmill moves it to the sawmill (lot x 42 to 55, y 66 to 75, door (49, 75)).
// KF_CAM=burrowyoung moves it to the young adults' burrow (lot x 35 to 40, y 55 to 59, door (38, 59)).
// KF_CAM=burrowgardener moves it to the gardener's burrow (lot x 66 to 71, y 24 to 28, door (69, 28)).
// KF_CAM=burrowretired moves it to the retired couple's burrow (lot x 64 to 69, y 80 to 84, door (67, 84)).
// KF_CAM=square moves it to the square's middle (lot x 64 to 86, y 63 to 76).
// KF_CAM=inn moves it to the inn (lot x 65 to 78, y 44 to 53) on the square's north edge.
// KF_CAM=all frames the whole map (120 by 110 tiles) with every building picture on its lot,
// no HUD, one screen pixel a world pixel (a larger window never reaches the farm scene; scale
// the picture up nearest neighbour instead); the "today" frame is skipped.
const ALL = process.env.KF_CAM === "all";
// KF_PLAN=tight: a mock of a tighter town (owner, 2026-12-06, revising note 127): the shops and
// homes drawn in toward the square and the middle bridge, the Outpost and the Long Table kept
// apart, the inner river unbroken under three stone bridges, homes on the square. The burrows
// and the Outpost are stretched (nearest) to their proposed sizes as stand-ins.
// KF_LAYOUT=<file>: the same mock drawn from a layout JSON (the planner's "Copy layout":
// lots, roads, square, exits, all in tiles) in place of the hard-coded tight plan. The approved
// revision 2 layout is tracked at art-source/layouts/village-layout-v4.json.
const LAYOUT = process.env.KF_LAYOUT
  ? JSON.parse(fs.readFileSync(process.env.KF_LAYOUT, "utf8"))
  : null;
const TIGHT = process.env.KF_PLAN === "tight" || LAYOUT !== null;
const VIEW = ALL
  ? { width: 120 * 16, height: 110 * 16 }
  : { width: 2050, height: 1210 };
const CENTRE =
  process.env.KF_CAM === "hall"
    ? [1368, 210]
    : process.env.KF_CAM === "square"
      ? [1200, 1100]
      : process.env.KF_CAM === "inn"
        ? [1160, 820]
        : process.env.KF_CAM === "outpost"
          ? [1640, 890]
          : process.env.KF_CAM === "library"
            ? [352, 400]
            : process.env.KF_CAM === "healer"
              ? [800, 1312]
              : process.env.KF_CAM === "store"
                ? [784, 896]
                : process.env.KF_CAM === "hatter"
                  ? [368, 896]
                  : process.env.KF_CAM === "smithy"
                    ? [712, 400]
                    : process.env.KF_CAM === "sawmill"
                      ? [784, 1136]
                      : process.env.KF_CAM === "burrowyoung"
                        ? [608, 920]
                        : process.env.KF_CAM === "burrowgardener"
                          ? [1112, 440]
                          : process.env.KF_CAM === "burrowretired"
                            ? [1080, 1300]
                            : [960, 970];
// Each frame gets its own browser: the first visit to a map seeds its trees into the save,
// so the target's map edits must come before the target's first visit.
let b;
let p;
const start = async () => {
  ({ b, p } = await launch({
    fresh: true,
    context: { viewport: VIEW },
  }));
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
  await sleepMs(800);
  await p.keyboard.press("g");
};

const go = async () => {
  await p.evaluate(() => {
    window.__game.registry.set("worldZoom", 100);
    window.farmState({
      map: "hearthwell",
      entry: "from_cart-square",
      minutes: 600,
    });
  });
  // Wait out the fade in after the restart, or the frame comes out dark.
  await sleepMs(6000);
};
let tick = 0;
const shot = async (name) => {
  await p.evaluate(
    ([cx, cy, t, all]) => {
      const g = window.__game;
      const s = g.scene.getScene("farm");
      const cam = s.cameras.main;
      cam.stopFollow();
      if (all) {
        cam.removeBounds();
        cam.setZoom(1);
        cam.centerOn(960, 880);
        s.cameras.cameras[1].visible = false;
      } else cam.centerOn(cx, cy);
      g.loop.step(performance.now() + t);
    },
    [...CENTRE, (tick += 16), ALL],
  );
  await p.screenshot({ path: `${out}/${name}` });
};

// 1. Today (not in the whole map mode).
if (!ALL) {
  await start();
  await go();
  await p.evaluate(() => window.__game.loop.sleep());
  await shot("today.png");
  await b.close();
}

// 2. The target: farm passes on, the map edited in memory, then a repaint.
await start();
const edits = await p.evaluate(
  async ([TIGHT, L, ROADS]) => {
    // KF_ROADS=earth: the layout's roads drawn as packed earth (ground 5), whose painter gives
    // a wandering outline off the tile grid, in place of the path tiles (ground 3).
    const ROADK = L && ROADS === "earth" ? 5 : 3;
    const ft = await import("/src/core/farmtypes.ts");
    ft.FARM_TYPES.push({
      ...ft.FARM_TYPES[0],
      id: "kf-village",
      map: "hearthwell",
    });
    const { mapFiles } = await import("/src/content/maps.ts");
    const json = mapFiles.hearthwell;
    const W = json.width;
    const layer = (n) => json.layers.find((l) => l.name === n);
    const ground = layer("ground").data;
    const objects = layer("objects").data;
    const markers = layer("markers").objects;
    const hash = (x, y, s) => {
      let h = (x * 374761393 + y * 668265263 + s * 2147483647) | 0;
      h = Math.imul(h ^ (h >>> 13), 1274126177);
      return ((h ^ (h >>> 16)) >>> 0) / 0x100000000;
    };
    // K2: the square as one rounded patch of packed earth (the earth painter gives it a
    // wandering outline), the road crossing it stays the lightest path; a grass island in
    // its north half for the square's oak, and grass corners, so no edge runs straight.
    let paved = 0;
    if (!TIGHT)
      for (let y = 52; y <= 72; y++)
        for (let x = 62; x <= 82; x++) {
          const dx = (x + 0.5 - 72.5) / 8.6;
          const dy = (y + 0.5 - 62) / 7.6;
          const r = Math.hypot(dx, dy) + (hash(x, y, 7) - 0.5) * 0.18;
          const island = Math.hypot(
            (x + 0.5 - 75.5) / 2.2,
            (y + 0.5 - 56.5) / 1.8,
          );
          const i = y * W + x;
          if (ground[i] === 4) continue;
          if (r < 1 && island > 1) {
            if (ground[i] === 3) continue;
            paved++;
            ground[i] = 5;
          } else if (island <= 1) ground[i] = 1;
        }
    // The road west of the bridge narrows from five rows to four, a grass verge on its
    // south side (the library's doorstep on row 60 keeps its path).
    let verge = 0;
    if (!TIGHT)
      for (let x = 34; x <= 55; x++) {
        ground[64 * W + x] = 1;
        verge++;
      }
    // BR1: the river runs unbroken at the crossings (x 56 to 62): any deck tiles go back to
    // water, and a bridge picture is placed over them below. The map itself (B3) is unbroken
    // water with 3 row decks at rows 44 to 46, 60 to 62 and 90 to 92, so no old causeway grass
    // (row 30) remains to draw.
    let wet = 0;
    for (const y of [44, 45, 46, 60, 61, 62, 63, 64, 90, 91, 92])
      for (let x = 56; x <= 62; x++) {
        ground[y * W + x] = 4;
        wet++;
      }
    // The lot placeholders (wall, roof, door tiles) cleared where a cottage picture stands.
    const lots = [[42, 66, 14, 10]];
    for (const [x0, y0, w, h] of lots)
      for (let y = y0; y < y0 + h; y++)
        for (let x = x0; x < x0 + w; x++) objects[y * W + x] = 0;
    // The map now carries note 127 (the town plan). The inn (65, 44, 14 by 10), the hall
    // (75, 6, 20 by 10) the Outpost (97, 52, 12 by 8) and the library (17, 21, 10 by 8) lots are grassed in this frame only, so
    // each picture stands clean (road and water tiles stay); the map JSON is untouched.
    for (const [x0, y0, w, h] of [
      [65, 44, 14, 10],
      [75, 6, 20, 10],
      [97, 52, 12, 8],
      [17, 21, 10, 8],
      [45, 82, 10, 8],
      [44, 52, 10, 8],
      [18, 52, 10, 8],
      [39, 21, 10, 8],
      [42, 66, 14, 10],
      [35, 55, 6, 5],
      [64, 80, 6, 5],
      [66, 24, 6, 5],
    ])
      for (let y = y0; y < y0 + h; y++)
        for (let x = x0; x < x0 + w; x++) {
          objects[y * W + x] = 0;
          if (ground[y * W + x] !== 4) ground[y * W + x] = 1;
        }
    // KF_PLAN=tight: every road and the old square back to grass, the inner river unbroken from
    // the map's top edge to its bend (the bridges are pictures), then the tight plan's roads and
    // a rounded square in front of the inn.
    if (TIGHT) {
      for (let i = 0; i < ground.length; i++)
        if (ground[i] === 3 || ground[i] === 5) ground[i] = 1;
      for (let y = 0; y <= 99; y++)
        for (let x = 56; x <= 62; x++) ground[y * W + x] = 4;
      const road = (x0, y0, x1, y1) => {
        for (let y = y0; y <= y1; y++)
          for (let x = x0; x <= x1; x++)
            if (ground[y * W + x] !== 4) ground[y * W + x] = ROADK;
      };
      // KF_LAYOUT: old towns grew, so no road runs ruler straight. Each road is a smooth curve
      // through control points about 9 tiles apart along its box, each pushed off the box's
      // middle line by up to 1.6 tiles (a seeded value per point); the curve is stamped with
      // a round brush whose radius swells and thins between 1.0 and 1.5 tiles (2 to 3 rows).
      // Ends stay on the box's line (exits, junctions), and so do the river crossings
      // (x 53 to 65, the bridges); where lots front a road the curve only bends away from
      // their doors. Each door gets a short path down to the road; each junction a little
      // widening.
      const fronted = (r, x) =>
        Object.values(L.lots).some(
          (l) => l.y + l.h === r.y && x >= l.x - 1 && x <= l.x + l.w,
        );
      const stamp = (cx, cy, rad) => {
        for (let y = Math.floor(cy - rad); y <= cy + rad; y++)
          for (let x = Math.floor(cx - rad); x <= cx + rad; x++)
            if (
              x >= 0 &&
              y >= 0 &&
              x < W &&
              y < json.height &&
              Math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= rad
            )
              road(x, y, x, y);
      };
      const cr = (p0, p1, p2, p3, t) =>
        0.5 *
        (2 * p1 +
          (-p0 + p2) * t +
          (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
          (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
      const wander = (r, ri) => {
        const horiz = r.w >= r.h;
        const len = horiz ? r.w : r.h;
        const mid = horiz ? r.y + r.h / 2 : r.x + r.w / 2;
        const start = horiz ? r.x + 0.5 : r.y + 0.5;
        const n = Math.max(1, Math.round((len - 1) / 9));
        const pts = [];
        for (let i = 0; i <= n; i++) {
          const along = start + ((len - 1) * i) / n;
          let off = (hash(i, ri, 11) * 2 - 1) * 1.6;
          if (i === 0 || i === n) off = 0;
          if (horiz && along >= 52 && along <= 66) off = 0;
          if (horiz && fronted(r, Math.floor(along))) off = Math.abs(off) * 0.4;
          pts.push(off);
        }
        const at = (i) => pts[Math.max(0, Math.min(n, i))];
        for (let s = 0; s <= (len - 1) * 4; s++) {
          const u = (s / ((len - 1) * 4 || 1)) * n;
          const i = Math.min(n - 1, Math.floor(u));
          let off = cr(at(i - 1), at(i), at(i + 1), at(i + 2), u - i);
          const along = start + s / 4;
          if (horiz && along >= 53 && along <= 65) off = 0;
          if (horiz && fronted(r, Math.floor(along))) off = Math.max(0, off);
          const thick = Math.min(r.w, r.h);
          const rad =
            thick <= 2 ? 0.95 : 1.25 + 0.25 * Math.sin(along * 0.23 + ri * 1.7);
          if (horiz) stamp(along, mid + off, rad);
          else stamp(mid + off, along, rad);
        }
      };
      const roadsDone = () => {
        L.roads.forEach((r, ri) => wander(r, ri));
        // Junction widening: where a road's end meets another road, away from the map edge.
        for (const r of L.roads) {
          const horiz = r.w >= r.h;
          const ends = horiz
            ? [
                [r.x + 0.5, r.y + r.h / 2],
                [r.x + r.w - 0.5, r.y + r.h / 2],
              ]
            : [
                [r.x + r.w / 2, r.y + 0.5],
                [r.x + r.w / 2, r.y + r.h - 0.5],
              ];
          for (const [ex, ey] of ends)
            if (ex > 2 && ey > 2 && ex < W - 2 && ey < json.height - 2)
              stamp(ex, ey, 1.9);
        }
        // Door paths: from the tile under each door straight down to the first road tile.
        for (const l of Object.values(L.lots)) {
          if (!l.door) continue;
          const [dx] = l.door;
          let reach = -1;
          for (let y = l.y + l.h; y < l.y + l.h + 5 && reach < 0; y++)
            if (ground[y * W + dx] === ROADK) reach = y;
          if (reach < 0) continue;
          for (let y = l.y + l.h; y < reach; y++) {
            stamp(dx + 0.5, y + 0.5, 0.75);
          }
        }
      };
      // KF_LAYOUT: the roads and the exits' edge tiles from the layout, the square an ellipse
      // in its box with the oak's grass island at its middle.
      const sq = L
        ? {
            cx: L.square.x + L.square.w / 2,
            cy: L.square.y + L.square.h / 2,
            rx: L.square.w / 2,
            ry: L.square.h / 2,
          }
        : { cx: 75, cy: 67, rx: 10.5, ry: 6.5 };
      if (L) roadsDone();
      if (L)
        for (const r of L.exits) road(r.x, r.y, r.x + r.w - 1, r.y + r.h - 1);
      else {
        road(0, 60, 108, 64); // cart road, farm exit to the broken bridge
        road(0, 58, 4, 59); // the farm exit's mouth
        road(30, 44, 32, 109); // west avenue and south road
        road(18, 44, 88, 46); // north street, down from row 30
        road(51, 0, 53, 46); // mountain road, one tile east
        road(86, 19, 88, 76); // island avenue, three tiles east
        road(30, 76, 55, 77); // sawmill lane
        road(30, 90, 70, 92); // south street
        road(30, 108, 76, 109); // the bottom path
      }
      for (let y = Math.floor(sq.cy - sq.ry); y <= sq.cy + sq.ry; y++)
        for (let x = Math.floor(sq.cx - sq.rx); x <= sq.cx + sq.rx; x++) {
          const i = y * W + x;
          if (ground[i] === 4) continue;
          const r =
            Math.hypot((x + 0.5 - sq.cx) / sq.rx, (y + 0.5 - sq.cy) / sq.ry) +
            (hash(x, y, 7) - 0.5) * 0.18;
          const island = Math.hypot(
            (x + 0.5 - sq.cx - 0.5) / 1.8,
            (y + 0.5 - sq.cy - 1.5) / 1.5,
          );
          if (island <= 1) ground[i] = 1;
          else if (r < 1 && ground[i] !== 3 && ground[i] !== ROADK) {
            ground[i] = 5;
            paved++;
          }
        }
    }
    // KF_LAYOUT: the map's mill wheel region (32 by 80, drawn from its bottom left) moved to
    // the layout's sawmill, its foot one row under the sawmill's.
    if (L) {
      const wr = markers.find((o) => o.name === "mill-wheel");
      if (wr) wr.y = (L.lots.sawmill.y + L.lots.sawmill.h + 1) * 16 - wr.height;
    }
    // K5: a few clumps, not scattered trees: the square's oak, a stand on the north east
    // corner of the square, one between the library and the river, birches south west.
    const tightTrees = [
      [75, 68, "oak"],
      [64, 73, "oak"],
      [66, 74, "birch"],
      [63, 76, "oak"],
      [84, 73, "oak"],
      [82, 75, "birch"],
      [91, 70, "oak"],
      [93, 72, "birch"],
      [96, 70, "oak"],
      [36, 48, "oak"],
      [38, 49, "birch"],
      [25, 52, "oak"],
      [23, 54, "birch"],
      [26, 56, "oak"],
    ];
    // KF_LAYOUT: the clumps kept off the lots, the roads and the square, the oak moved to the
    // square's island.
    const inBox = (x, y, r) =>
      x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
    const layoutTrees = L
      ? [
          [
            Math.floor(L.square.x + L.square.w / 2),
            Math.floor(L.square.y + L.square.h / 2 + 1),
            "oak",
          ],
          ...tightTrees.filter(
            ([x, y]) =>
              !Object.values(L.lots).some((r) => inBox(x, y, r)) &&
              !L.roads.some((r) => inBox(x, y, r)) &&
              !inBox(x, y, L.square),
          ),
        ]
      : null;
    const trees = TIGHT
      ? (layoutTrees ?? tightTrees)
      : [
          [75, 56, "oak"],
          [68, 50, "oak"],
          [70, 49, "oak"],
          [66, 51, "birch"],
          [69, 52, "oak"],
          [48, 53, "oak"],
          [50, 52, "oak"],
          [51, 54, "birch"],
          [64, 72, "birch"],
          [66, 73, "birch"],
          [63, 74, "oak"],
        ];
    for (const [x, y, kind] of trees)
      markers.push({
        id: 90000 + x * 100 + y,
        name: "tree",
        type: "tree",
        x: x * 16 + 8,
        y: y * 16 + 8,
        width: 0,
        height: 0,
        rotation: 0,
        visible: true,
        properties: [{ name: "kind", type: "string", value: kind }],
      });
    // The map registry read the file at start up: read Hearthwell again so the trees
    // and the cleared lots count (private fields, reached from page JS only).
    const { maps } = await import("/src/content/maps.ts");
    const { FarmMap } = await import("/src/core/map.ts");
    const tiers = maps.maps.get("hearthwell");
    maps.maps.set(
      "hearthwell",
      tiers.map((_, t) => FarmMap.fromTiled(json, t)),
    );
    maps.variants.clear();
    // The village's world was made at the new game, so the trees go into it (and the farm's)
    // (grown, stage 5) as the game's own trees: the farm's tree pictures, canopy and shadow.
    const st = window.__game.scene.getScene("farm").state;
    window.__kfTrees = trees;
    // The farm greenhouse ruin comes with the borrowed farm type: stood off the map.
    if (TIGHT) st.greenhouseSite = { x: 400, y: 400 };
    for (const world of [st, st.areas?.hearthwell])
      for (const [x, y, kind] of trees) {
        if (!world) continue;
        world.trees.add(x, y, 5);
        const t = world.trees.at(x, y);
        if (t) t.kind = kind;
      }
    return { paved, verge, wet, trees: trees.length };
  },
  [TIGHT, LAYOUT, process.env.KF_ROADS],
);
await go();
await p.evaluate(() => window.__game.loop.sleep());

const report = await p.evaluate(
  async ([bridgeMock, KF_BRIDGE, KF_HALL, TIGHT, L]) => {
    const g = window.__game;
    const s = g.scene.getScene("farm");
    const { footShadow } = await import("/src/scenes/shadows.ts");
    const { sortDepth, DEPTH } = await import("/src/scenes/depth.ts");
    const { footShadowKey } = await import("/src/scenes/footshadow.ts");
    const list = [...s.sys.displayList.list];
    const key = (o) => o.texture?.key ?? "";
    // Shell placeholders and labels off: the lot and region rectangles, place names, the
    // name tags (the HUD stays as it is, as in key frame 1).
    // World things are the ones the interface camera skips (cameraFilter 2); the region
    // washes are the decal graphics.
    const ui = s.cameras.cameras[1];
    let hidden = 0;
    for (const o of list)
      if (
        ((o.type === "Rectangle" || o.type === "Text") &&
          o.cameraFilter === 2) ||
        (o.type === "Graphics" && o.cameraFilter === 2 && o.depth < 8)
      ) {
        // Name tags are shown again each frame by their owners, so they stay hidden.
        o.visible = false;
        Object.defineProperty(o, "visible", {
          get: () => false,
          set: () => {},
        });
        hidden++;
      }
    // The farm's day one litter (the spoof brings it) and the pond's lilies on the river.
    const litter = list.filter((o) =>
      /^(rock-stone|weed|twig|grass)-spring/.test(key(o)),
    );
    for (const o of list)
      if (/^(lil|rock-boulder|stump|log-hollow)/.test(key(o)))
        o.visible = false;
    for (const o of litter) o.visible = false;
    // A recoloured copy of a picture: the light cob wall pixels (light, low saturation, warm)
    // tinted, the rest kept. Our own cottage art, a tint the build could do as a palette swap.
    const recolour = (src, name, tint, flip) => {
      if (g.textures.exists(name)) g.textures.remove(name);
      const img = g.textures.get(src).getSourceImage();
      const cv = document.createElement("canvas");
      cv.width = img.width;
      cv.height = img.height;
      const ctx = cv.getContext("2d");
      if (flip) {
        ctx.translate(img.width, 0);
        ctx.scale(-1, 1);
      }
      ctx.drawImage(img, 0, 0);
      const d = ctx.getImageData(0, 0, cv.width, cv.height);
      const px = d.data;
      for (let i = 0; i < px.length; i += 4) {
        if (!px[i + 3]) continue;
        const r = px[i] / 255;
        const gg = px[i + 1] / 255;
        const bl = px[i + 2] / 255;
        const mx = Math.max(r, gg, bl);
        const mn = Math.min(r, gg, bl);
        const sat = mx ? (mx - mn) / mx : 0;
        if (mx > 0.62 && sat < 0.3 && r >= bl) {
          px[i] = Math.min(255, px[i] * tint[0]);
          px[i + 1] = Math.min(255, px[i + 1] * tint[1]);
          px[i + 2] = Math.min(255, px[i + 2] * tint[2]);
        }
      }
      ctx.putImageData(d, 0, 0);
      g.textures.addCanvas(name, cv);
      return name;
    };
    const place = (k, x, y, w) => {
      const im = s.add
        .image(x, y, k)
        .setOrigin(0.5, 1)
        .setDepth(sortDepth(y - 2));
      ui.ignore(im);
      if (w) ui.ignore(footShadow(s, x, y - 1, w));
      return im;
    };
    if (!TIGHT) {
      // LB1: the dwarf library on its lot (note 127: 17, 21, 10 by 8), door tile (22, 28), foot on
      // row 29. The picture is 160 wide (the lot) with its door at x 88, so it is centred on the
      // door tile's west edge (x 22 * 16) and spans x 17 to 26.
      if (g.textures.exists("library-spring"))
        place("library-spring", 22 * 16, 29 * 16, 142);
      // HL1: the elf healer on its lot (note 127: 45, 82, 10 by 8), door tile (50, 89), foot on
      // row 90. The picture is 160 wide (the lot) with its door at x 88, so it is centred on the
      // door tile's centre (x 50 * 16 + 8) and spans x 45 to 54.
      if (g.textures.exists("healer-spring")) {
        place("healer-spring", 50 * 16 + 8, 90 * 16, 0);
        // HL1b: no foot rectangle; a soft shadow hugging the herb wall's curve (the picture's wall
        // is a half ellipse, 54 each side, centre (88, 172), 17 deep, the door gap 10 each side).
        const cv = document.createElement("canvas");
        cv.width = 160;
        cv.height = 32;
        const cx = cv.getContext("2d");
        for (let u = 28; u <= 148; u++) {
          const dx = u - 88;
          const arc =
            Math.abs(dx) < 10 ? 0 : Math.sqrt(Math.max(0, 1 - (dx / 54) ** 2));
          const vb = Math.round(172 + 17 * arc + 5);
          for (let v = 177; v <= vb + 4; v++) {
            const a = v <= vb ? 0.26 : [0.2, 0.14, 0.08, 0.04][v - vb - 1];
            const edge = Math.min(u - 28, 148 - u);
            cx.fillStyle = `rgba(38, 54, 78, ${(a * Math.min(1, (edge + 1) / 4)).toFixed(3)})`;
            cx.fillRect(u, v - 176, 1, 1);
          }
        }
        g.textures.addCanvas("kf-healer-shadow", cv);
        const sh = s.add
          .image(808 - 80, 1440 - 200 + 176, "kf-healer-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
      // ST1: the general store on its lot (note 127: 44, 52, 10 by 8), door tile (49, 59), foot on
      // row 60. The picture is 160 wide (the lot) with its door at x 88, so it is centred on the
      // door tile's centre (x 49 * 16 + 8) and spans x 44 to 53. A soft shadow under the shopfront
      // (facade 3 to 156), rounded at the ends and fading down, with no hard rectangle.
      if (g.textures.exists("store-spring")) {
        place("store-spring", 49 * 16 + 8, 60 * 16, 0);
        const cv = document.createElement("canvas");
        cv.width = 160;
        cv.height = 8;
        const cx = cv.getContext("2d");
        for (let u = 3; u <= 156; u++) {
          const edge = Math.min(u - 3, 156 - u);
          const rows = edge < 3 ? 2 + edge : 6;
          for (let v = 0; v < rows; v++) {
            const a = 0.26 * (1 - v / rows) * Math.min(1, (edge + 1) / 4);
            cx.fillStyle = `rgba(38, 54, 78, ${a.toFixed(3)})`;
            cx.fillRect(u, v, 1, 1);
          }
        }
        g.textures.addCanvas("kf-store-shadow", cv);
        const sh = s.add
          .image(49 * 16 + 8 - 88, 60 * 16, "kf-store-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
      // HT1: the hatter on its lot (note 127: 18, 52, 10 by 8), door tile (23, 59), foot on row 60.
      // The picture is 160 wide (the lot) with its door at x 88, so it is centred on the door
      // tile's centre (x 23 * 16 + 8) and spans x 18 to 27. A soft shadow under the shopfront
      // (facade 3 to 156), rounded at the ends and fading down, with no hard rectangle.
      if (g.textures.exists("hatter-spring")) {
        place("hatter-spring", 23 * 16 + 8, 60 * 16, 0);
        const cv = document.createElement("canvas");
        cv.width = 160;
        cv.height = 8;
        const cx = cv.getContext("2d");
        for (let u = 3; u <= 156; u++) {
          const edge = Math.min(u - 3, 156 - u);
          const rows = edge < 3 ? 2 + edge : 6;
          for (let v = 0; v < rows; v++) {
            const a = 0.26 * (1 - v / rows) * Math.min(1, (edge + 1) / 4);
            cx.fillStyle = `rgba(38, 54, 78, ${a.toFixed(3)})`;
            cx.fillRect(u, v, 1, 1);
          }
        }
        g.textures.addCanvas("kf-hatter-shadow", cv);
        const sh = s.add
          .image(23 * 16 + 8 - 88, 60 * 16, "kf-hatter-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
      // SM1: the smithy on its lot (note 127: 39, 21, 10 by 8), door tile (44, 28), foot on row 29.
      // The picture is 160 wide (the lot) with its door at x 88, so it is centred on the door
      // tile's centre (x 44 * 16 + 8). A soft foot shadow under the facade (3 to 156).
      if (g.textures.exists("smithy-spring")) {
        place("smithy-spring", 44 * 16 + 8, 29 * 16, 0);
        const cv = document.createElement("canvas");
        cv.width = 160;
        cv.height = 8;
        const cx = cv.getContext("2d");
        for (let u = 3; u <= 156; u++) {
          const edge = Math.min(u - 3, 156 - u);
          const rows = edge < 3 ? 2 + edge : 6;
          for (let v = 0; v < rows; v++) {
            const a = 0.26 * (1 - v / rows) * Math.min(1, (edge + 1) / 4);
            cx.fillStyle = `rgba(38, 54, 78, ${a.toFixed(3)})`;
            cx.fillRect(u, v, 1, 1);
          }
        }
        g.textures.addCanvas("kf-smithy-shadow", cv);
        const sh = s.add
          .image(44 * 16 + 8 - 88, 29 * 16, "kf-smithy-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
      // SW1: the sawmill on its lot (note 127: 42, 66, 14 by 10, moved east 2026-12-06), door tile (49, 75), foot on row 76.
      // The picture is 224 wide (the lot) with its door at x 120, so it is centred on the door
      // tile's centre (x 49 * 16 + 8). A soft foot shadow under the facade (12 to 204).
      if (g.textures.exists("sawmill-spring")) {
        place("sawmill-spring", 49 * 16 + 8, 76 * 16, 144);
        const cv = document.createElement("canvas");
        cv.width = 224;
        cv.height = 8;
        const cx = cv.getContext("2d");
        for (let u = 12; u <= 204; u++) {
          const edge = Math.min(u - 12, 204 - u);
          const rows = edge < 3 ? 2 + edge : 6;
          for (let v = 0; v < rows; v++) {
            const a = 0.26 * (1 - v / rows) * Math.min(1, (edge + 1) / 4);
            cx.fillStyle = `rgba(38, 54, 78, ${a.toFixed(3)})`;
            cx.fillRect(u, v, 1, 1);
          }
        }
        g.textures.addCanvas("kf-sawmill-shadow", cv);
        const sh = s.add
          .image(49 * 16 + 8 - 120, 76 * 16, "kf-sawmill-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
      // WH2: the sawmill's water wheel against its east facade (region mill-wheel, tile 56, 72,
      // 2 by 5), anchored at the region's bottom left corner (x 896, foot row 1232); the loop's
      // frames are swapped about 7 times a second, as the game's MillWheel does.
      if (g.textures.exists("mill-wheel-spring-0")) {
        const wheel = s.add
          .image(56 * 16, 77 * 16, "mill-wheel-spring-0")
          .setOrigin(32 / 64, 1)
          .setDepth(sortDepth(77 * 16));
        ui.ignore(wheel);
        let wf = 0;
        setInterval(
          () => wheel.setTexture(`mill-wheel-spring-${wf++ % 8}`),
          143,
        );
      }
      // BY1: the young adults' burrow on its lot (note 127: 35, 55, 6 by 5), door tile (38, 59),
      // foot on row 60. The picture is 96 wide (the lot) with its door at x 56, so it is centred
      // on the door tile's centre (x 38 * 16 + 8). A soft foot shadow under the house (24 to 86).
      if (g.textures.exists("burrow-young-spring")) {
        place("burrow-young-spring", 38 * 16 + 8, 60 * 16, 0);
        const cv = document.createElement("canvas");
        cv.width = 96;
        cv.height = 8;
        const cx = cv.getContext("2d");
        for (let u = 24; u <= 86; u++) {
          const edge = Math.min(u - 24, 86 - u);
          const rows = edge < 3 ? 2 + edge : 6;
          for (let v = 0; v < rows; v++) {
            const a = 0.26 * (1 - v / rows) * Math.min(1, (edge + 1) / 4);
            cx.fillStyle = `rgba(38, 54, 78, ${a.toFixed(3)})`;
            cx.fillRect(u, v, 1, 1);
          }
        }
        g.textures.addCanvas("kf-burrow-young-shadow", cv);
        const sh = s.add
          .image(38 * 16 + 8 - 56, 60 * 16, "kf-burrow-young-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
      // BG1: the gardener's burrow on its lot (note 127: 66, 24, 6 by 5), door tile (69, 28), foot
      // on row 29. The picture is 96 wide (the lot) with its door at x 56, so it is centred on the
      // door tile's centre (x 69 * 16 + 8). A soft foot shadow under the house (16 to 95).
      if (g.textures.exists("burrow-gardener-spring")) {
        place("burrow-gardener-spring", 69 * 16 + 8, 29 * 16, 0);
        const cv = document.createElement("canvas");
        cv.width = 96;
        cv.height = 8;
        const cx = cv.getContext("2d");
        for (let u = 17; u <= 95; u++) {
          const edge = Math.min(u - 17, 95 - u);
          const rows = edge < 3 ? 2 + edge : 6;
          for (let v = 0; v < rows; v++) {
            const a = 0.26 * (1 - v / rows) * Math.min(1, (edge + 1) / 4);
            cx.fillStyle = `rgba(38, 54, 78, ${a.toFixed(3)})`;
            cx.fillRect(u, v, 1, 1);
          }
        }
        g.textures.addCanvas("kf-burrow-gardener-shadow", cv);
        const sh = s.add
          .image(69 * 16 + 8 - 56, 29 * 16, "kf-burrow-gardener-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
      // BR1: the retired couple's burrow on its lot (note 127: 64, 80, 6 by 5), door tile (67, 84),
      // foot on row 85. The picture is 128 wide with its door at x 72, so its door is on
      // the door tile's centre (x 67 * 16 + 8). A soft foot shadow under the house (20 to 92).
      if (g.textures.exists("burrow-retired-spring")) {
        place("burrow-retired-spring", 67 * 16 + 8, 85 * 16, 0).setOrigin(
          72 / 128,
          1,
        );
        const cv = document.createElement("canvas");
        cv.width = 128;
        cv.height = 8;
        const cx = cv.getContext("2d");
        for (let u = 20; u <= 92; u++) {
          const edge = Math.min(u - 20, 92 - u);
          const rows = edge < 3 ? 2 + edge : 6;
          for (let v = 0; v < rows; v++) {
            const a = 0.26 * (1 - v / rows) * Math.min(1, (edge + 1) / 4);
            cx.fillStyle = `rgba(38, 54, 78, ${a.toFixed(3)})`;
            cx.fillRect(u, v, 1, 1);
          }
        }
        g.textures.addCanvas("kf-burrow-retired-shadow", cv);
        const sh = s.add
          .image(67 * 16 + 8 - 72, 85 * 16, "kf-burrow-retired-shadow")
          .setOrigin(0, 0)
          .setDepth(DEPTH.decal + 0.5);
        ui.ignore(sh);
      }
    }
    // KF_PLAN=tight: each picture's left edge on its lot's west tile, its foot on the lot's
    // south edge (tiles). The sawmill, its wheel and the healer stay where note 127 has them.
    if (TIGHT) {
      // The sheet's frames are whole cells with the picture centred, so the picture's own
      // drawn width (w, pixels) places its left edge.
      const lot = (k, x0, foot, w, scale = 1, shadow = 0) => {
        if (!g.textures.exists(k)) return;
        place(k, x0 * 16 + (w * scale) / 2, foot * 16, shadow).setScale(scale);
      };
      // KF_LAYOUT: lot key, picture key, drawn width, scale, shadow width.
      const pics = [
        ["library", "library-spring", 160, 1, 142],
        ["burrow-young", "burrow-young-spring", 128, 1, 108],
        ["smithy", "smithy-spring", 160, 1, 150],
        ["hatter", "hatter-spring", 160, 1, 150],
        ["general-store", "store-spring", 160, 1, 150],
        ["burrow-gardener", "burrow-gardener-spring", 128, 1, 108],
        ["inn", "inn-spring", 238, 1, 200],
        ["burrow-retired", "burrow-retired-spring", 128, 1, 108],
        ["outpost", "outpost-spring", 192, 1, 190],
        ["healer", "healer-spring", 159, 1, 120],
      ];
      const fixed = {
        library: [20, 44],
        "burrow-young": [33, 44],
        smithy: [41, 44],
        hatter: [34, 60],
        "general-store": [45, 60],
        "burrow-gardener": [63, 60],
        inn: [71, 60],
        "burrow-retired": [89, 60],
        outpost: [97, 60],
      };
      for (const [id, k, w, sc, sh] of pics) {
        const r = L?.lots[id];
        if (r) lot(k, r.x, r.y + r.h, w, sc, sh);
        else if (fixed[id]) lot(k, ...fixed[id], w, sc, sh);
      }
      if (!L && g.textures.exists("healer-spring"))
        place("healer-spring", 50 * 16 + 8, 90 * 16, 120);
      const mill = L?.lots.sawmill ?? { x: 42, y: 66, w: 14, h: 10 };
      const millFoot = mill.y + mill.h;
      if (g.textures.exists("sawmill-spring"))
        place("sawmill-spring", (mill.x + 7.5) * 16, millFoot * 16, 144);
      if (!L && g.textures.exists("mill-wheel-spring-0")) {
        const wheel = s.add
          .image(56 * 16, (millFoot + 1) * 16, "mill-wheel-spring-0")
          .setOrigin(32 / 64, 1)
          .setDepth(sortDepth((millFoot + 1) * 16));
        ui.ignore(wheel);
      }
    }
    // LT1: the Long Table on the hall lot (note 127: 75, 6, 20 by 10), 288 by 212, foot on the
    // lot's south edge (row 16), its door over the hall door tile (85, 15). Ruined or restored by
    // KF_HALL.
    const hallKey = `long-table-${KF_HALL}-spring`;
    // LT2: the forecourt under the hall (ground level, over the ground, 16 by 3 tiles from the
    // hall's foot row, note 127 forecourt 77, 16) and the wing flush to its west: the wing
    // picture (centred 40 px west of its right edge) ends 22 px inside the hall picture's left
    // edge, same foot row, a little lower than the hall.
    const HX = (L ? L.lots.hall.x + 10.5 : TIGHT ? 87.5 : 85.5) * 16;
    const courtKey = `long-table-forecourt-${KF_HALL}-spring`;
    if (g.textures.exists(courtKey))
      place(courtKey, HX, 19 * 16).setDepth(DEPTH.decal + 1);
    // IN1, IN2: the inn on its lot, door tile (72, 53), foot on the lot's south edge (row 54).
    // The picture is 240 by 204 now (IN2 trimmed 28 rows, note 127 revision 2); width and foot
    // are unchanged, so only its height shrinks.
    if (!TIGHT && g.textures.exists("inn-spring"))
      place("inn-spring", 72.5 * 16, 54 * 16, 200);
    // OU1, OU2: the Outpost on its lot (note 127: 97, 52, 12 by 8), door tile (103, 59), foot on
    // row 60. The picture is 192 wide (the lot) and 224 tall (the tower 181 px of shaft) with its
    // door at x 104, so it is centred 8 px west of the door tile's centre and spans x 97 to 108;
    // the picture overhangs the lot to the north.
    if (!TIGHT && g.textures.exists("outpost-spring"))
      place("outpost-spring", 103 * 16, 60 * 16, 190);
    const wingKey = `long-table-wing-${KF_HALL}-spring`;
    if (g.textures.exists(wingKey))
      place(wingKey, HX - 144 + 22 - 40, 16 * 16, 60).setDepth(
        sortDepth(16 * 16 - 4),
      );
    if (g.textures.exists(hallKey)) place(hallKey, HX, 16 * 16, 270);
    // BR1: the timber road bridge over the river's middle crossing (road rows 60 to 64, water
    // x 56 to 62, plus half a tile of bank each side): the picture is 128 by 92, its far rail
    // top on the road's north edge (y 960), so its foot is at y 1047. Flat on the ground, under
    // the figures (a walker on the deck must show over it).
    let bridge = false;
    if (bridgeMock) {
      // BR2: a mock picture (scripts/art/mock_bridges.py), 128 by 108, far parapet top on row 2.
      const img = new Image();
      img.src = bridgeMock;
      await img.decode();
      g.textures.addImage("bridge-mock", img);
      place("bridge-mock", 59.5 * 16, 958 + 108).setDepth(DEPTH.decal + 1);
      bridge = true;
    } else if (
      !L &&
      KF_BRIDGE === "arch" &&
      g.textures.exists("bridge-arch-spring")
    ) {
      // BR4: the stone humpback from the game's sheet (now 128 by 92 with the 3 row deck, BD2;
      // this old plan's 5 row road no longer fits it), foot 76 below y 958.
      place("bridge-arch-spring", 59.5 * 16, 958 + 76).setDepth(
        DEPTH.decal + 1,
      );
      bridge = true;
    } else if (KF_BRIDGE === "a" && g.textures.exists("bridge-road-spring")) {
      place("bridge-road-spring", 59.5 * 16, 1047).setDepth(DEPTH.decal + 1);
      bridge = true;
    }
    // KF_PLAN=tight: the same stone humpback over the north street and the south street.
    // KF_LAYOUT: one over every road that crosses the river (x 56 to 62), bar the middle one.
    const tops = L
      ? L.roads
          .filter((r) => r.x <= 56 && r.x + r.w >= 63 && r.h <= 4)
          .map((r) => r.y * 16 - 2)
      : [44 * 16 - 2, 90 * 16 - 2];
    // BD2: the humpback picture itself has the 3 row earth deck now (128 by 92, foot 76 below
    // the road's top edge), so nothing is cut here.
    const archKey = "bridge-arch-spring";
    if (TIGHT && g.textures.exists(archKey))
      for (const top of tops)
        place(archKey, 59.5 * 16, top + 76).setDepth(DEPTH.decal + 1);
    // Square furniture from the game's own pictures: two lamp posts at the bridge end and by
    // the hall road, a water butt at the library's corner.
    // KF_PLAN=tight: lamps at both bridge ends and the square's east corners, two benches
    // and flower clumps round the square's oak.
    const sqL = L?.square;
    for (const [k, x, y] of sqL
      ? [
          ["light-wood-lamp-post", 55 * 16 + 2, 59 * 16 + 14],
          ["light-wood-lamp-post", 63 * 16 + 2, 59 * 16 + 14],
          ["light-wood-lamp-post", sqL.x * 16 + 2, sqL.y * 16 + 14],
          [
            "light-wood-lamp-post",
            (sqL.x + sqL.w - 1) * 16 + 2,
            sqL.y * 16 + 14,
          ],
          [
            "light-wood-lamp-post",
            (sqL.x + 1) * 16 + 2,
            (sqL.y + sqL.h - 2) * 16,
          ],
          [
            "light-wood-lamp-post",
            (sqL.x + sqL.w - 2) * 16 + 2,
            (sqL.y + sqL.h - 2) * 16,
          ],
          [
            "furniture-harvest-bench",
            (sqL.x + sqL.w / 2 - 3.5) * 16,
            (sqL.y + sqL.h / 2 + 3) * 16,
          ],
          [
            "furniture-harvest-bench",
            (sqL.x + sqL.w / 2 + 3.5) * 16,
            (sqL.y + sqL.h / 2 + 3) * 16,
          ],
          [
            "ground-decor-spring-flowers-mixed",
            (sqL.x + sqL.w / 2 - 1) * 16,
            (sqL.y + sqL.h / 2 + 3) * 16,
          ],
          [
            "ground-decor-spring-flowers-pink",
            (sqL.x + sqL.w / 2 + 2) * 16,
            (sqL.y + sqL.h / 2 + 3) * 16 + 4,
          ],
          [
            "ground-decor-spring-flowers-yellow-a",
            (sqL.x + sqL.w / 2 - 2) * 16,
            (sqL.y + sqL.h / 2) * 16,
          ],
        ]
      : TIGHT
        ? [
            ["light-wood-lamp-post", 55 * 16 + 2, 59 * 16 + 14],
            ["light-wood-lamp-post", 63 * 16 + 2, 59 * 16 + 14],
            ["light-wood-lamp-post", 63 * 16 + 2, 65 * 16 + 4],
            ["light-wood-lamp-post", 85 * 16 + 2, 59 * 16 + 14],
            ["light-wood-lamp-post", 85 * 16 + 2, 65 * 16 + 4],
            ["furniture-harvest-bench", 72 * 16, 70 * 16],
            ["furniture-harvest-bench", 79 * 16, 70 * 16],
            ["ground-decor-spring-flowers-mixed", 74 * 16, 70 * 16],
            ["ground-decor-spring-flowers-pink", 77 * 16, 70 * 16 + 4],
            ["ground-decor-spring-flowers-yellow-a", 73 * 16, 67 * 16],
            ["water-butt-spring", 44 * 16 + 10, 59 * 16 + 14],
          ]
        : [
            ["light-wood-lamp-post", 64 * 16 + 2, 59 * 16 + 14],
            ["light-wood-lamp-post", 64 * 16 + 2, 65 * 16 + 4],
            ["water-butt-spring", 46 * 16 + 10, 59 * 16 + 14],
          ])
      if (g.textures.exists(k)) place(k, x, y, 12);

    // SQ1: the square's own props (well, market stall, a fence section along its south edge),
    // from the game's sheet; the foot shadow widths are the pictures' bodies.
    if (sqL) {
      const sqProps = [
        ["well-spring", (sqL.x + 4.5) * 16, (sqL.y + 5) * 16, 28],
        ["stall-spring", (sqL.x + sqL.w - 4) * 16, (sqL.y + 5) * 16, 40],
      ];
      const fy = (sqL.y + sqL.h - 1) * 16;
      const fx = (sqL.x + 3) * 16 + 8;
      ["left", "mid", "mid", "mid", "mid", "mid", "right"].forEach((part, n) =>
        sqProps.push([`fence-sq-${part}-spring`, fx + n * 16, fy, 0]),
      );
      for (const [k, x, y, w] of sqProps)
        if (g.textures.exists(k)) place(k, x, y, w);
    }

    // K5: the tree clumps. The village's trees do not reach the farm's tree drawing from
    // page JS (it draws the trees of the farm's world on the farm), so the same pictures are
    // placed here by the markers' tiles, with the game's foot shadow widened to a pool.
    let treesPlaced = 0;
    for (const [tx, ty, kind] of window.__kfTrees ?? []) {
      const k = `tree-${kind}-grown-spring`;
      if (!g.textures.exists(k)) continue;
      if (TIGHT) {
        place(k, (tx + 0.5) * 16, (ty + 1) * 16, 0);
        const sk = footShadowKey(s, "tree", 48, {
          x: (tx + 0.5) * 16,
          y: (ty + 1) * 16 + 2,
        });
        ui.ignore(
          s.add
            .image((tx + 0.5) * 16, (ty + 1) * 16 + 2, sk)
            .setDepth(DEPTH.decal),
        );
        treesPlaced++;
        continue;
      }
      // ST1b: no tree marker on the general store's lot (44 to 53, 52 to 59): its crown showed
      // as a dark outline over the mound. Dropped in the frame only, the map json is untouched.
      if (tx >= 44 && tx <= 53 && ty >= 52 && ty <= 59) continue;
      // BR1: the same for the retired burrow's lot (64 to 69, 80 to 84).
      if (tx >= 64 && tx <= 69 && ty >= 80 && ty <= 84) continue;
      // BG1: likewise none on the gardener's burrow lot (66 to 71, 24 to 28).
      if (tx >= 66 && tx <= 71 && ty >= 24 && ty <= 28) continue;
      const x = (tx + 0.5) * 16;
      const y = (ty + 1) * 16;
      place(k, x, y, 0);
      // The farm tree's own crown shadow (farm-draw's "tree" pool under the trunk).
      const sk = footShadowKey(s, "tree", 48, { x, y: y + 2 });
      ui.ignore(s.add.image(x, y + 2, sk).setDepth(DEPTH.decal));
      treesPlaced++;
    }

    // K3: litter bunched in a few clumps at edges (square rim, library foot, river banks,
    // road verge); open grass and the paved square rest.
    const anchors = TIGHT
      ? []
      : [
          [36 * 16 + 4, 59 * 16 + 12],
          [47 * 16 + 4, 58 * 16 + 4],
          [55 * 16, 56 * 16],
          [63 * 16, 58 * 16],
          [63 * 16 + 8, 67 * 16],
          [79 * 16, 66 * 16],
          [69 * 16, 54 * 16 + 4],
          [50 * 16, 65 * 16 + 4],
        ];
    const rank = (o) =>
      /stone-spring-[a-d]$/.test(key(o))
        ? 0
        : /pebbles/.test(key(o))
          ? 1
          : /grass/.test(key(o))
            ? 2
            : /weed/.test(key(o))
              ? 3
              : 4;
    litter.sort((a, c) => rank(a) - rank(c));
    let seed = 225;
    const rnd = () => {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 2 ** 32;
    };
    let moved = 0;
    anchors.forEach(([ax, ay], a) => {
      for (let j = 0; j < 3; j++) {
        const o = litter[a + j * anchors.length];
        if (!o) return;
        o.x = Math.round(ax + (rnd() - 0.5) * 22);
        o.y = Math.round(ay + (rnd() - 0.5) * 12);
        o.setDepth(sortDepth(o.y));
        o.visible = true;
        moved++;
      }
    });
    return {
      hidden,
      bridge,
      litter: litter.length,
      moved,
      treesPlaced,
    };
  },
  [bridgeMock, KF_BRIDGE, KF_HALL, TIGHT, LAYOUT],
);
console.log(JSON.stringify({ edits, report }));
fs.writeFileSync(`${out}/compose.json`, JSON.stringify({ edits, report }));
await shot(FULL);
await b.close();
