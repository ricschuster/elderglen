// Key frame 1, the farm yard (note 125): the same moment as look-ground-split.mjs, then the
// scene composed by hand in page JS before the shots. Writes into <out>:
//   today.png         the frame as the game draws it today (uncomposed)
//   today-ground.png  the ground only of that frame
//   full.png          the composed frame (K3 detail bunched, K4 shadows, K5 tree clumps)
//   ground.png        the ground only of the composed frame (moved decor hidden too)
//   BASE_URL=http://localhost:5187/ node scripts/playtest/keyframe-farm-yard.mjs <out dir> [tier]
// Then: python3 scripts/art/keyframe_ground.py <out dir> (K2 ground shapes and K1 grade).
// A target picture, not a build: nothing here changes the game.
import fs from "node:fs";
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
// House tier of the cottage: 0 (a new game, the low cottage) or 2 (the two storey one).
const tier = Number(process.argv[3] ?? 0);
const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 2050, height: 1210 } },
});
for (let i = 0; i < 40; i++) {
  if (
    await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    )
  )
    break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await sleepMs(800);
await p.keyboard.press("g");
await p.evaluate((t) => {
  window.__game.registry.set("worldZoom", 100);
  window.farmState({ map: "farm", minutes: 600, houseTier: t });
}, tier);
// Wait out the fade in after the restart, or the full frame comes out dark.
await sleepMs(6000);
await p.evaluate(() => window.__game.loop.sleep());
await sleepMs(300);
await p.evaluate(() => {
  const s = window.__game.scene.getScene("farm");
  s.sys.displayList.list.forEach((o) => {
    o.__v = o.visible;
  });
  window.__game.loop.wake();
});
const hideNonGround = (keepGround) =>
  p.evaluate((keepGround) => {
    const g = window.__game;
    const s = g.scene.getScene("farm");
    for (const o of s.sys.displayList.list) {
      const k = o.texture?.key ?? "";
      const ground = k.startsWith("mapart") || k.startsWith("ground");
      o.visible = keepGround ? ground && o.__v : o.__v;
    }
    for (const sc of g.scene.getScenes(true))
      if (sc.scene.key !== "farm") sc.sys.setVisible(!keepGround);
  }, keepGround);
let tick = 0;
const shot = async (keepGround, name) => {
  await hideNonGround(keepGround);
  await p.evaluate(
    (t) => window.__game.loop.step(performance.now() + t),
    (tick += 16),
  );
  return p.screenshot({ path: `${out}/${name}` });
};
await sleepMs(50);
await p.evaluate(() => window.__game.loop.sleep());
await shot(false, "today.png");
const groundToday = await shot(true, "today-ground.png");

// Compose in the page. The uncomposed ground frame tells where dirt, water and grass are.
const report = await p.evaluate(
  async ({ png }) => {
    const s = window.__game.scene.getScene("farm");
    const cam = s.cameras.main;
    const z = cam.zoom;
    const vx = cam.worldView.x;
    const vy = cam.worldView.y;
    const W = Math.ceil(cam.worldView.width);
    const H = Math.ceil(cam.worldView.height);
    const img = new Image();
    img.src = `data:image/png;base64,${png}`;
    await img.decode();
    const cv = document.createElement("canvas");
    cv.width = img.width;
    cv.height = img.height;
    const ctx = cv.getContext("2d");
    ctx.drawImage(img, 0, 0);
    const px = ctx.getImageData(0, 0, cv.width, cv.height).data;

    // Ground classes on a 1x world grid of the view: 1 dirt, 2 grass, 3 water, 0 other.
    const cls = new Uint8Array(W * H);
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        const sx = Math.floor((x + 0.5) * z);
        const sy = Math.floor((y + 0.5) * z);
        if (sx >= cv.width || sy >= cv.height) continue;
        const i = (sy * cv.width + sx) * 4;
        const r = px[i] / 255;
        const g = px[i + 1] / 255;
        const bl = px[i + 2] / 255;
        const mx = Math.max(r, g, bl);
        const d = mx - Math.min(r, g, bl);
        let h = 0;
        if (d > 0) {
          if (mx === r) h = ((g - bl) / d + 6) % 6;
          else if (mx === g) h = (bl - r) / d + 2;
          else h = (r - g) / d + 4;
        }
        h *= 60;
        cls[y * W + x] =
          d < 0.04
            ? 0
            : h > 15 && h < 55
              ? 1
              : h < 170
                ? h >= 55
                  ? 2
                  : 0
                : h < 260
                  ? 3
                  : 0;
      }
    // Integral images to count a class in a square around a point.
    const integral = (c) => {
      const I = new Int32Array((W + 1) * (H + 1));
      for (let y = 0; y < H; y++) {
        let row = 0;
        for (let x = 0; x < W; x++) {
          row += cls[y * W + x] === c ? 1 : 0;
          I[(y + 1) * (W + 1) + x + 1] = I[y * (W + 1) + x + 1] + row;
        }
      }
      return (x, y, r) => {
        const x0 = Math.max(0, Math.round(x - r));
        const y0 = Math.max(0, Math.round(y - r));
        const x1 = Math.min(W, Math.round(x + r + 1));
        const y1 = Math.min(H, Math.round(y + r + 1));
        if (x1 <= x0 || y1 <= y0) return 0;
        return (
          I[y1 * (W + 1) + x1] -
          I[y0 * (W + 1) + x1] -
          I[y1 * (W + 1) + x0] +
          I[y0 * (W + 1) + x0]
        );
      };
    };
    const dirtN = integral(1);
    const grassN = integral(2);
    const waterN = integral(3);
    const otherN = integral(0);
    const at = (wx, wy) => {
      const x = Math.floor(wx - vx);
      const y = Math.floor(wy - vy);
      return x < 0 || y < 0 || x >= W || y >= H ? -1 : cls[y * W + x];
    };
    const L = (wx, wy) => [wx - vx, wy - vy];

    const list = s.sys.displayList.list;
    const key = (o) => o.texture?.key ?? "";
    const inView = (o, m = 0) =>
      o.x >= vx - m && o.x <= vx + W + m && o.y >= vy - m && o.y <= vy + H + m;
    const sortDepth = (y) => 2 * Math.floor((y - 1) / 16) + 11.5;
    let seed = 125;
    const rnd = () => {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 2 ** 32;
    };

    // K5: the build (step 6, T3) now clumps the free standing trees itself, with one shade
    // pool per clump, so nothing is hidden or moved here. The clump list is read from the
    // trees in view, for the decor placer's "foot of a kept tree" test. The game's own clump
    // pools (woodsfloor.ts) are the deep shade, so no hand drawn ovals are added any more.
    const hideTrees = [];
    const farmTrees = list.filter(
      (o) =>
        o.__v &&
        /^tree-/.test(key(o)) &&
        !/sapling/.test(key(o)) &&
        inView(o, 40),
    );
    const clumps = [farmTrees.map((o) => [Math.round(o.x), Math.round(o.y)])];
    const hidden = [];
    for (const [k, x, y] of hideTrees) {
      for (const o of list) {
        if (key(o) === k && Math.abs(o.x - x) < 1 && Math.abs(o.y - y) < 1) {
          o.__v = false;
          hidden.push(k);
        }
        if (
          key(o).startsWith("shadow-ground-oval") &&
          Math.abs(o.x - x) < 3 &&
          Math.abs(o.y - y) < 3
        )
          o.__v = false;
      }
    }
    const keptTrees = clumps.flat();
    const shade = 0; // the game draws the clump pools itself (K5, woodsfloor.ts)

    // K4 is built (step 3: footShadow and propShadow draw the ground shadow under the player,
    // props, stones and plants), so no shadow is added here any more.
    const added = [];

    // K3: decor leaves open grass and gathers at edges. An item stays where it is if it
    // sits at a dirt edge, the wall foot, the pond rim or the foot of a kept tree;
    // otherwise it moves into a clump at one of the anchor spots below.
    const decor = list.filter(
      (o) =>
        o.__v &&
        inView(o, 8) &&
        /^(weed|twig|grass|rock-stone)-spring/.test(key(o)),
    );
    // the step 6 cottage: tier 0 and tier 2 share one footprint (solid rect 2,33 to 158,145)
    const cottage = { x0: 925, x1: 1079, y0: 104, y1: 190 };
    const nearTree = (x, y, r) =>
      keptTrees.some(
        ([tx, ty]) => Math.abs(tx - x) < r && Math.abs(ty - y) < r * 0.7,
      );
    const anchored = (x, y) => {
      const [lx, ly] = L(x, y - 2);
      const n = (2 * 7 + 1) ** 2;
      const dn = dirtN(lx, ly, 7);
      const c = cls[Math.floor(ly) * W + Math.floor(lx)];
      if (c === 1) return dn < n * 0.8 && dirtN(lx, ly, 3) < 49; // on dirt only at its rim
      if (dn > 4) return true; // grass at a dirt edge
      if (waterN(lx, ly, 10) > 0) return true;
      if (otherN(lx, ly, 6) > 20 && y < 90) return true; // wall foot
      if (
        x > cottage.x0 - 14 &&
        x < cottage.x1 + 14 &&
        y > cottage.y1 - 10 &&
        y < cottage.y1 + 12 &&
        (x < cottage.x0 + 14 || x > cottage.x1 - 14)
      )
        return true;
      return nearTree(x, y, 22);
    };
    // K3a: the same pieces by a tile reach test (note 125). The test above wants dirt within
    // 7 pixels of the sprite's foot, which a piece one tile off an edge (8 to 14 pixels from
    // it, by the side the edge lies on) fails; this one takes an edge class within about a
    // tile and a half: dirt, water, the wall foot, the cottage rim (all four sides of the
    // footprint) or a kept tree's shade.
    const tileReach = (x, y) => {
      const [lx, ly] = L(x, y - 2);
      if (dirtN(lx, ly, 12) > 4 || waterN(lx, ly, 16) > 0) return true;
      if (otherN(lx, ly, 12) > 20 && y < 100) return true;
      if (
        x > cottage.x0 - 20 &&
        x < cottage.x1 + 20 &&
        y > cottage.y0 - 10 &&
        y < cottage.y1 + 24
      )
        return true;
      return nearTree(x, y, 30);
    };
    const litterOnly = decor.filter((o) => !/^grass/.test(key(o)));
    const share = (f) =>
      Math.round(
        (1000 * litterOnly.filter((o) => f(o.x, o.y)).length) /
          litterOnly.length,
      ) / 10;
    const edgeShares = {
      litter: litterOnly.length,
      strictPct: share(anchored),
      off: litterOnly
        .filter((o) => !(anchored(o.x, o.y) || tileReach(o.x, o.y)))
        .map((o) => [key(o), Math.floor(o.x / 16), Math.floor(o.y / 16)]),
      tilePct: share((x, y) => anchored(x, y) || tileReach(x, y)),
    };
    const keep = [];
    const move = [];
    for (const o of decor) (anchored(o.x, o.y) ? keep : move).push(o);

    // Places things may not land: standing things, the HUD, the door path's middle.
    const blocks = [
      [cottage.x0 - 4, cottage.y0, cottage.x1 + 4, cottage.y1 + 2],
      [985, 190, 1015, 232], // player and the door step
      [1050, 205, 1112, 230], // bin and mailbox
    ];
    const hud = (x, y) => {
      const sx = (x - vx) * z;
      const sy = (y - vy) * z;
      return (
        (sx > 1720 && sy < 260) ||
        (sx > 600 && sx < 1450 && sy > 1110) ||
        sx < 30 ||
        sy < 20 ||
        sx > 2020 ||
        sy > 1190
      );
    };
    const free = (x, y) =>
      !hud(x, y) &&
      !blocks.some(([a, b2, c, d]) => x > a && x < c && y > b2 && y < d) &&
      !nearTree(x, y, 10);
    // Spots on the grass side of an edge: dirt, water or the wall within a few pixels.
    const spot = (x, y) => {
      const [lx, ly] = L(x, y - 2);
      const c = cls[Math.floor(ly) * W + Math.floor(lx)];
      if (c !== 2) return false;
      return (
        (dirtN(lx, ly, 4) > 3 && dirtN(lx, ly, 4) < 30) ||
        waterN(lx, ly, 5) > 0 ||
        (otherN(lx, ly, 5) > 15 && y < 90)
      );
    };
    // Anchor spots in world pixels (chosen from the frame), snapped to the nearest edge.
    const wanted = [
      [918, 200], // cottage west corner
      [1088, 200], // cottage east corner
      [1120, 204], // east path, north edge by the mailbox
      [1190, 246], // cart path, south edge
      [1110, 330], // pond rim west
      [1165, 306], // pond rim north
      [1150, 394], // pond rim south
      [850, 62], // wall foot west
      [1000, 64], // wall foot middle
      [1150, 62], // wall foot east
      [880, 260], // left dirt, west edge
      [940, 306], // left dirt, south edge
      [1000, 264], // middle dirt, north edge
      [1135, 320], // middle dirt, east edge
      [1050, 374], // middle dirt, south edge
      [760, 310], // lower left dirt, north edge
      [835, 356], // lower left dirt, east edge
    ];
    const anchors = [];
    for (const [ax, ay] of wanted) {
      let best = null;
      for (let dy = -30; dy <= 30; dy += 2)
        for (let dx = -30; dx <= 30; dx += 2) {
          const x = ax + dx;
          const y = ay + dy;
          if (!spot(x, y) || !free(x, y)) continue;
          const d = dx * dx + dy * dy;
          if (!best || d < best[2]) best = [x, y, d];
        }
      if (best) anchors.push([best[0], best[1]]);
    }
    // Deal the moved items out so each clump mixes kinds: stones first, then tufts, weeds, twigs.
    const rank = (o) =>
      /rock-stone-spring-[a-d]$/.test(key(o))
        ? 0
        : /pebbles/.test(key(o))
          ? 1
          : /grass/.test(key(o))
            ? 2
            : /weed/.test(key(o))
              ? 3
              : 4;
    move.sort((a, b2) => rank(a) - rank(b2));
    const perClump = Math.min(
      4,
      Math.ceil(move.length / Math.max(1, anchors.length)),
    );
    const placed = anchors.map(() => []);
    let movedN = 0;
    move.forEach((o, i) => {
      const a = i % anchors.length;
      if (placed[a].length >= perClump) {
        o.__v = false;
        return;
      }
      const [ax, ay] = anchors[a];
      let pos = null;
      for (let t = 0; t < 200 && !pos; t++) {
        const x = Math.round(ax + (rnd() - 0.5) * 30);
        const y = Math.round(ay + (rnd() - 0.5) * 18);
        if (!free(x, y) || !(spot(x, y) || t > 150)) continue;
        if (placed[a].some(([px2, py2]) => Math.hypot(px2 - x, py2 - y) < 7))
          continue;
        pos = [x, y];
      }
      if (!pos) {
        o.__v = false;
        return;
      }
      placed[a].push(pos);
      o.x = pos[0];
      o.y = pos[1];
      if (o.depth > 6) o.setDepth(sortDepth(o.y));
      movedN++;
    });
    // K6: a few of the spare items gather at the east wood edge (tufts, weeds, twigs).
    const spare = move.filter((o) => !o.__v && !/rock-stone/.test(key(o)));
    const woodEdge = [
      [1238, 128],
      [1240, 300],
      [1236, 346],
    ];
    let edgeN = 0;
    woodEdge.forEach(([ax, ay], a) => {
      for (let j = 0; j < 3; j++) {
        const o = spare[a * 3 + j];
        if (!o) return;
        const x = Math.round(ax + (rnd() - 0.5) * 16);
        const y = Math.round(ay + (rnd() - 0.5) * 12);
        if (hud(x, y)) continue;
        o.x = x;
        o.y = y;
        o.__v = true;
        edgeN++;
      }
    });
    const stoneShadows = 0;
    return {
      view: [vx, vy, W, H],
      treesHidden: hidden.length,
      clumpShade: shade,
      shadowsAdded: added.map((a) => a[0]),
      stoneShadows,
      decor: decor.length,
      kept: keep.length,
      moved: movedN,
      hiddenDecor: move.length - movedN,
      anchors: anchors.length,
      edgeShares,
      // every piece the edge test sent to the anchors: its texture and tile (K3a)
      offEdge: move.map((o) => [
        key(o),
        Math.floor(o.x / 16),
        Math.floor(o.y / 16),
      ]),
      decorKinds: decor.reduce(
        (c, o) => ({ ...c, [key(o)]: (c[key(o)] ?? 0) + 1 }),
        {},
      ),
      woodEdge: edgeN,
      // tree feet in view, for the woods floor shade pools in keyframe_ground.py
      trees: list
        .filter((o) => o.__v && /^tree-/.test(key(o)) && inView(o, 40))
        .map((o) => [Math.round(o.x), Math.round(o.y), key(o)]),
    };
  },
  { png: groundToday.toString("base64") },
);
console.log(JSON.stringify(report));
fs.writeFileSync(`${out}/compose.json`, JSON.stringify(report));
await shot(false, "full.png");
await shot(true, "ground.png");
// Round 4: masks for the grade. Only the trees and stumps, then only the big shadow ovals,
// each on a magenta backdrop, so keyframe_ground.py can grade trees apart.
const only = async (re, name) => {
  await p.evaluate((src) => {
    const g = window.__game;
    const s = g.scene.getScene("farm");
    const re2 = new RegExp(src);
    for (const o of s.sys.displayList.list)
      o.visible = !!o.__v && re2.test(o.texture?.key ?? "");
    for (const sc of g.scene.getScenes(true))
      if (sc.scene.key !== "farm") sc.sys.setVisible(false);
    s.cameras.main.setBackgroundColor("#ff00ff");
  }, re.source);
  await p.evaluate(
    (t) => window.__game.loop.step(performance.now() + t),
    (tick += 16),
  );
  await p.screenshot({ path: `${out}/${name}` });
};
await only(/^(tree|stump)-/, "trees.png");
await only(/^shadow-ground-oval-(34x12|20x7)$/, "shadows.png");
await b.close();
