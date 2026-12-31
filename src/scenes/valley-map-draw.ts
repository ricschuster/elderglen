import type Phaser from "phaser";
import {
  MAP_SIZE,
  VALLEY_AREAS,
  VALLEY_ROADS,
  sightOf,
  type Sight,
} from "../core/valleymap";
import type { GameState } from "../core/save";
import { holdsOf } from "../core/worldflags";

/**
 * The drawn map of the home valley (note 56): ink and wash on the vellum, one art
 * pixel at a time, at the sizes of `valley-areas.json`. Faint places are washed
 * out and hidden ones are left blank.
 */

// From the home palette (art-source/palette/elderglen-home.gpl).
const INK = "#3d211f";
const SOFT = "#8f6b4d";
const LEAF = ["#023837", "#065233", "#186e23", "#4c8c33"];
const GREEN = "#86ad53";
const WATER = "#9fb0bd";
const WATER_INK = "#4f5670";
const SAND = "#dec9a2";
const ROOF = "#9a5f47";
const WALL = "#f8dcac";
const STONE = "#ab9471";
const CROP = "#cc741d";

type Ctx = CanvasRenderingContext2D;
type Pt = [number, number];

const dot = (c: Ctx, x: number, y: number, col: string, w = 1, h = 1) => {
  c.fillStyle = col;
  c.fillRect(Math.round(x), Math.round(y), w, h);
};

/** A stable number from 0 to 1 for a spot, so the drawing never changes. */
const noise = (x: number, y: number) => {
  const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return n - Math.floor(n);
};

/** A hard edged line; `dash` leaves gaps of that length. */
function line(c: Ctx, a: Pt, b: Pt, col: string, w = 1, dash = 0): void {
  const n = Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]), 1);
  for (let i = 0; i <= n; i++) {
    if (dash && Math.floor(i / dash) % 2) continue;
    const t = i / n;
    dot(c, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, col, w, w);
  }
}

/** A smooth curve through the points, as a chain of points one pixel apart. */
function curve(points: Pt[]): Pt[] {
  const out: Pt[] = [];
  const at = (i: number) =>
    points[Math.max(0, Math.min(points.length - 1, i))]!;
  for (let i = 0; i < points.length - 1; i++) {
    const [p0, p1, p2, p3] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    const n = Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]));
    for (let k = 0; k < n; k++) {
      const t = k / n;
      const f = (j: 0 | 1) =>
        0.5 *
        (2 * p1[j] +
          (p2[j] - p0[j]) * t +
          (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
          (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t);
      out.push([f(0), f(1)]);
    }
  }
  out.push(points[points.length - 1]!);
  return out;
}

function oval(
  c: Ctx,
  x: number,
  y: number,
  rx: number,
  ry: number,
  col: string,
) {
  for (let j = -ry; j <= ry; j++) {
    const half = Math.round(rx * Math.sqrt(1 - (j / (ry + 0.5)) ** 2));
    dot(c, x - half, y + j, col, half * 2 + 1, 1);
  }
}

/** A river: ink banks and a water core that widens downstream. */
function river(c: Ctx, points: Pt[], from: number, to: number): void {
  const path = curve(points);
  const width = (i: number) => from + ((to - from) * i) / path.length;
  path.forEach(([x, y], i) => {
    const r = Math.round(width(i));
    oval(c, x, y, r + 1, r + 1, WATER_INK);
  });
  path.forEach(([x, y], i) => {
    const r = Math.round(width(i));
    oval(c, x, y, r, r, WATER);
  });
}

function lake(c: Ctx, x: number, y: number, rx: number, ry: number): void {
  oval(c, x, y, rx + 1, ry + 1, WATER_INK);
  oval(c, x, y, rx, ry, WATER);
  dot(c, x - rx / 2, y - 1, WALL, 4, 1);
  dot(c, x + 1, y + 2, WALL, 3, 1);
}

function broadleaf(c: Ctx, x: number, y: number, dark = false): void {
  dot(c, x, y + 3, INK, 1, 3);
  oval(c, x, y, 4, 3, INK);
  oval(c, x, y, 3, 2, dark ? LEAF[1]! : LEAF[3]!);
  dot(c, x - 2, y - 2, dark ? LEAF[2]! : GREEN, 2, 1);
  dot(c, x + 1, y + 1, dark ? LEAF[0]! : LEAF[2]!, 2, 1);
}

function pine(c: Ctx, x: number, y: number, dark = false): void {
  for (let j = 0; j < 9; j++) {
    const half = Math.floor((j % 3) + j / 3);
    dot(c, x - half - 1, y - 5 + j, INK, half * 2 + 3, 1);
    dot(c, x - half, y - 5 + j, dark ? LEAF[0]! : LEAF[1]!, half * 2 + 1, 1);
    dot(c, x - half, y - 5 + j, dark ? LEAF[1]! : LEAF[2]!, half, 1);
  }
  dot(c, x, y + 4, INK, 1, 2);
}

/** A peak with its shaded east side hatched, as old maps draw hills. */
function peak(c: Ctx, x: number, y: number, h: number, snow = false): void {
  const w = Math.round(h * 1.1);
  for (let j = 0; j <= h; j++) {
    const half = Math.round((w * j) / h);
    const row = y - h + j;
    dot(c, x - half, row, WALL, half * 2 + 1, 1);
    dot(c, x + 1, row, STONE, half, 1);
    if (snow && j < h / 3) dot(c, x - half, row, "#f7f2e1", half * 2 + 1, 1);
  }
  line(c, [x - w, y], [x, y - h], INK);
  line(c, [x, y - h], [x + w, y], INK);
  for (let k = 3; k < w - 1; k += 3)
    line(c, [x + k, y - h + k + 2], [x + k - 3, y - 2], SOFT);
}

function hill(c: Ctx, x: number, y: number, r: number): void {
  for (let i = -r; i <= r; i++) {
    const top = y - Math.round((r / 2) * (1 - (i / r) ** 2));
    dot(c, x + i, top, SOFT);
    if (i > 0 && i % 3 === 0) dot(c, x + i, top + 2, SOFT, 1, 2);
  }
}

function tuft(c: Ctx, x: number, y: number, col = LEAF[3]!): void {
  dot(c, x, y - 2, col, 1, 3);
  dot(c, x - 2, y - 1, col, 1, 2);
  dot(c, x + 2, y - 1, col, 1, 2);
}

/** A little gabled house, `w` wide. */
function house(c: Ctx, x: number, y: number, w: number, roof = ROOF): void {
  const half = Math.floor(w / 2);
  dot(c, x - half, y, INK, half * 2 + 1, 7);
  dot(c, x - half + 1, y, WALL, half * 2 - 1, 6);
  for (let j = 0; j <= half; j++)
    dot(c, x - j - 1, y - half + j - 1, INK, j * 2 + 3, 1);
  for (let j = 0; j <= half; j++) {
    dot(c, x - j, y - half + j, roof, j * 2 + 1, 1);
    // The lit west slope.
    dot(c, x - j, y - half + j, WALL);
  }
  dot(c, x - half - 1, y, INK, half * 2 + 3, 1);
  dot(c, x - 1, y + 3, INK, 2, 3);
}

/**
 * A wood: trees strewn over an oval with a clearing in the middle, drawn from the
 * back so the nearer ones overlap. Dark woods are thicker.
 */
function wood(
  c: Ctx,
  x: number,
  y: number,
  rx: number,
  ry: number,
  count: number,
  dark: boolean,
): void {
  const spots: Pt[] = [];
  for (let i = 1; spots.length < count && i < count * 20; i++) {
    const dx = noise(i, 1) * 2 - 1;
    const dy = noise(2, i) * 2 - 1;
    const tx = Math.round(x + dx * rx);
    const ty = Math.round(y + dy * ry);
    // Ragged at the edge, open round the water, and never on top of another.
    if (dx * dx + dy * dy > 0.85 + noise(i, i) * 0.5) continue;
    if (Math.abs(tx - x) < 13 && Math.abs(ty - y) < 9) continue;
    if (spots.some(([a, b]) => Math.hypot(a - tx, (b - ty) * 1.4) < 6.5))
      continue;
    spots.push([tx, ty]);
  }
  spots.sort((a, b) => a[1] - b[1]);
  for (const [tx, ty] of spots)
    (noise(tx, ty) < (dark ? 0.7 : 0.4) ? pine : broadleaf)(c, tx, ty, dark);
}

const MARKS: Record<string, (c: Ctx, x: number, y: number) => void> = {
  farm(c, x, y) {
    for (const [fx, fy, crop] of [
      [-30, -4, GREEN],
      [-30, 9, CROP],
      [8, 9, GREEN],
    ] as const) {
      for (let j = 0; j < 10; j += 3) {
        dot(c, x + fx, y + fy + j, SOFT, 20, 1);
        for (let i = 1; i < 20; i += 3)
          dot(c, x + fx + i, y + fy + j - 1, crop, 2, 1);
      }
    }
    house(c, x - 2, y - 2, 14);
    house(c, x + 15, y - 1, 10, "#a34d14");
    for (let i = -34; i <= 30; i += 5) dot(c, x + i, y + 20, INK, 1, 3);
    line(c, [x - 34, y + 21], [x + 31, y + 21], INK);
  },
  hearthwell(c, x, y) {
    house(c, x - 17, y - 6, 10);
    house(c, x - 3, y - 11, 12, "#71261f");
    house(c, x + 13, y - 5, 10);
    house(c, x - 13, y + 9, 12, "#a34d14");
    house(c, x + 3, y + 7, 8);
    // The hall, long and tall, with a banner.
    house(c, x + 19, y + 9, 16, "#71261f");
    line(c, [x + 19, y - 4], [x + 19, y + 1], INK);
    dot(c, x + 20, y - 4, CROP, 5, 3);
    // The well on the green.
    oval(c, x - 2, y + 17, 3, 2, INK);
    oval(c, x - 2, y + 17, 2, 1, WATER);
  },
  forest(c, x, y) {
    wood(c, x, y, 52, 24, 74, false);
    lake(c, x + 2, y + 1, 9, 4);
  },
  "secret-woods"(c, x, y) {
    wood(c, x, y, 28, 20, 34, true);
    oval(c, x, y, 7, 4, WATER_INK);
    oval(c, x, y, 6, 3, WATER);
  },
  mountain(c, x, y) {
    peak(c, x - 30, y + 14, 18);
    peak(c, x + 26, y + 12, 20);
    peak(c, x - 8, y + 4, 30, true);
    peak(c, x + 10, y + 16, 16);
    lake(c, x - 14, y + 17, 8, 3);
    for (const [i, j] of [
      [-42, 18],
      [24, 20],
      [34, 16],
    ] as const)
      pine(c, x + i, y + j);
  },
  mines(c, x, y) {
    peak(c, x, y + 10, 24);
    oval(c, x, y + 6, 6, 5, INK);
    dot(c, x - 6, y + 6, INK, 13, 5);
    dot(c, x - 7, y + 1, "#57311f", 2, 10);
    dot(c, x + 6, y + 1, "#57311f", 2, 10);
    dot(c, x - 8, y, "#57311f", 17, 2);
    line(c, [x - 2, y + 11], [x - 5, y + 16], SOFT);
    line(c, [x + 2, y + 11], [x + 5, y + 16], SOFT);
    for (let j = 12; j < 17; j += 2) dot(c, x - 3, y + j, SOFT, 7, 1);
  },
  quarry(c, x, y) {
    for (let k = 0; k < 3; k++) {
      oval(c, x, y + k * 3, 17 - k * 5, 9 - k * 3, INK);
      oval(c, x, y + k * 3, 16 - k * 5, 8 - k * 3, [WALL, STONE, SOFT][k]!);
    }
    for (const [i, j] of [
      [-20, 6],
      [16, 8],
      [20, 4],
    ] as const) {
      dot(c, x + i, y + j, INK, 5, 4);
      dot(c, x + i + 1, y + j + 1, STONE, 3, 2);
    }
  },
  delta(c, x, y) {
    for (let i = 0; i < 26; i++) {
      const tx = x - 40 + Math.round(noise(i, 3) * 80);
      const ty = y - 8 + Math.round(noise(7, i) * 20);
      tuft(c, tx, ty, noise(i, i) < 0.5 ? LEAF[3]! : LEAF[2]!);
    }
    lake(c, x - 24, y + 2, 9, 4);
    house(c, x + 24, y - 6, 9);
    line(c, [x + 14, y + 2], [x + 22, y + 2], INK);
  },
  beach(c, x, y) {
    house(c, x + 8, y - 8, 10, "#4f5670");
    for (const [i, j] of [
      [-18, 2],
      [-6, 9],
      [22, 6],
    ] as const) {
      dot(c, x + i, y + j, INK, 3, 2);
      dot(c, x + i + 1, y + j - 1, ROOF);
    }
    // A palm of dune grass and a beached boat.
    tuft(c, x - 12, y - 2);
    dot(c, x - 2, y + 4, INK, 13, 2);
    dot(c, x, y + 6, INK, 9, 1);
    dot(c, x - 1, y + 4, ROOF, 11, 1);
  },
  cove(c, x, y) {
    // A bay held by two rocky arms.
    lake(c, x, y, 18, 9);
    for (const side of [-1, 1])
      for (let k = 0; k < 5; k++) {
        const rx = x + side * (19 - k);
        const ry = y - 7 + k * 4 - (k > 2 ? (k - 2) * 2 : 0);
        oval(c, rx + side * 2, ry, 3, 2, INK);
        oval(c, rx + side * 2, ry, 2, 1, STONE);
      }
    pine(c, x - 27, y);
    pine(c, x + 27, y - 2);
  },
};

/** The land that is there whatever the player knows: sea, rivers, hills. */
function land(c: Ctx): void {
  const { w, h } = MAP_SIZE;
  // From the mountain lake, around the village on two arms, and out by the delta.
  river(
    c,
    [
      [202, 57],
      [196, 70],
      [210, 80],
      [208, 87],
    ],
    1,
    1,
  );
  river(
    c,
    [
      [208, 87],
      [178, 98],
      [172, 116],
      [182, 134],
      [176, 148],
    ],
    1,
    2,
  );
  river(
    c,
    [
      [208, 87],
      [236, 96],
      [240, 116],
      [222, 136],
      [176, 148],
    ],
    1,
    2,
  );
  river(
    c,
    [
      [176, 148],
      [160, 160],
      [164, 176],
      [150, 195],
    ],
    2,
    3,
  );
  river(
    c,
    [
      [161, 162],
      [128, 174],
      [118, 198],
    ],
    1,
    2,
  );
  river(
    c,
    [
      [163, 170],
      [186, 180],
      [190, 196],
    ],
    1,
    2,
  );
  const coast: Pt[] = [
    [0, 204],
    [34, 207],
    [72, 205],
    [106, 196],
    [140, 190],
    [176, 195],
    [214, 184],
    [252, 186],
    [290, 176],
    [328, 170],
  ];
  const shore = curve(coast);
  const mouths = [118, 150, 190];
  for (const [x, y] of shore) {
    // Sand above the east shore, then the water with its shore lines.
    if (x > 196)
      for (let j = 1; j < 14 - (x < 216 ? 216 - x : 0) / 2; j++)
        if (noise(x, j) < 0.9) dot(c, x, y - j, SAND);
    dot(c, x, y, WATER, 2, h - y);
  }
  for (const [x, y] of shore) {
    // No shore line across a river's mouth.
    if (mouths.some((m) => Math.abs(x - m) < 4)) continue;
    dot(c, x, y, WATER_INK, 2, 1);
    if (Math.floor(x / 7) % 3) dot(c, x, y + 4, WATER_INK, 1, 1);
  }
  for (let j = 0; j < 4; j++)
    for (let i = 0; i < 9; i++) {
      const x = i * 37 + (j % 2) * 18 + 6;
      const y = 196 + j * 8 + Math.round(noise(i, j) * 4);
      const coastY = shore.find(([sx]) => sx >= Math.min(x, w - 1))?.[1] ?? y;
      if (y < coastY + 8 || y > h - 8 || (x > 236 && y > 192)) continue;
      line(c, [x, y], [x + 3, y - 2], WATER_INK);
      line(c, [x + 4, y - 2], [x + 7, y], WATER_INK);
    }
  // The old bridge over the east arm, and the road on out of the valley.
  for (const [x, y] of curve([
    [228, 112],
    [262, 116],
    [296, 110],
    [327, 116],
  ]))
    if (Math.floor(x / 3) % 2) dot(c, x, y, SOFT, 2, 2);
  // Two rails over a low arch.
  for (let i = 0; i <= 18; i++) {
    const lift = Math.round(3 * Math.sin((i / 18) * Math.PI));
    const x = 231 + i;
    dot(c, x, 111 - lift, INK, 1, 7);
    dot(c, x, 112 - lift, i % 3 ? STONE : SOFT, 1, 5);
  }
  for (const [x, y, r] of [
    [164, 20, 9],
    [180, 70, 7],
    [252, 66, 8],
    [316, 58, 8],
    [262, 140, 9],
    [304, 134, 11],
    [30, 82, 9],
    [56, 72, 7],
    [20, 136, 8],
    [150, 82, 6],
  ] as const)
    hill(c, x, y, r);
  for (const [x, y] of [
    [56, 150],
    [66, 156],
    [48, 158],
    [288, 148],
    [308, 154],
    [296, 62],
    [62, 96],
    [140, 76],
  ] as const)
    broadleaf(c, x, y);
  for (let i = 0; i < 60; i++) {
    const x = 6 + Math.round(noise(i, 11) * (w - 12));
    const y = 66 + Math.round(noise(13, i) * 100);
    if (noise(x, y) < 0.6) tuft(c, x, y, SOFT);
  }
}

/** The tracks between areas; `bend` keeps them from running ruler straight. */
function tracks(c: Ctx, sights: Record<string, Sight>): void {
  const bend: Record<string, Pt[]> = {
    "farm forest": [[108, 76]],
    "farm hearthwell": [
      [132, 118],
      [160, 108],
    ],
    "farm delta": [
      [112, 136],
      [126, 150],
    ],
    "forest secret-woods": [[70, 32]],
    "forest mountain": [
      [146, 50],
      [172, 40],
    ],
    "mountain mines": [[258, 40]],
    "mountain quarry": [[260, 76]],
    "mountain hearthwell": [
      [222, 70],
      [214, 92],
    ],
    "hearthwell delta": [
      [200, 138],
      [176, 152],
    ],
    "delta cove": [
      [108, 182],
      [86, 196],
    ],
  };
  const at = (id: string) => VALLEY_AREAS.find((a) => a.id === id)!;
  for (const [a, b] of VALLEY_ROADS) {
    if (sights[a] === "hidden" || sights[b] === "hidden") continue;
    const path = curve([
      [at(a).x, at(a).y],
      ...(bend[`${a} ${b}`] ?? []),
      [at(b).x, at(b).y],
    ]);
    const faint = sights[a] === "faint" || sights[b] === "faint";
    c.globalAlpha = faint ? 0.4 : 1;
    // The cove is reached by the ferry, the rest on foot.
    const ferry = b === "cove";
    path.forEach(([x, y], i) => {
      if (i % (ferry ? 7 : 5) < (ferry ? 2 : 3))
        dot(c, x, y, ferry ? INK : "#57311f", 2, 2);
    });
    c.globalAlpha = 1;
  }
}

function compass(c: Ctx, x: number, y: number): void {
  for (let j = 0; j <= 12; j++) {
    const half = Math.round(j / 4);
    dot(c, x - half, y - 14 + j, INK, half + 1, 1);
    dot(c, x + 1, y - 14 + j, CROP, half, 1);
    dot(c, x - half, y + 14 - j, SOFT, half * 2 + 1, 1);
    dot(c, x - 14 + j, y - half, SOFT, 1, half * 2 + 1);
    dot(c, x + 14 - j, y - half, SOFT, 1, half * 2 + 1);
  }
  oval(c, x, y, 2, 2, INK);
  dot(c, x, y, WALL);
}

/** A double ink frame with small corner knots. */
function border(c: Ctx): void {
  const { w, h } = MAP_SIZE;
  c.strokeStyle = INK;
  c.lineWidth = 1;
  c.strokeRect(0.5, 0.5, w - 1, h - 1);
  c.strokeStyle = SOFT;
  c.strokeRect(2.5, 2.5, w - 5, h - 5);
  for (const x of [0, w - 5])
    for (const y of [0, h - 5]) {
      dot(c, x, y, INK, 5, 5);
      dot(c, x + 1, y + 1, CROP, 3, 3);
      dot(c, x + 2, y + 2, INK);
    }
}

export const COMPASS_AT: Pt = [20, 152];

/** What the player knows of each place. */
export function valleySights(g: GameState): Record<string, Sight> {
  const holds = holdsOf(g);
  return Object.fromEntries(
    VALLEY_AREAS.map((a) => [
      a.id,
      sightOf(a, holds, (id) => g.guide.visited(id)),
    ]),
  );
}

/** Draw the map for what the player knows, and give the texture's key. */
export function paintValleyMap(
  scene: Phaser.Scene,
  sights: Record<string, Sight>,
): string {
  const key = "valley-map";
  if (scene.textures.exists(key)) scene.textures.remove(key);
  const { w, h } = MAP_SIZE;
  const texture = scene.textures.createCanvas(key, w, h)!;
  const c = texture.context;
  land(c);
  tracks(c, sights);
  for (const a of VALLEY_AREAS) {
    const sight = sights[a.id];
    if (sight === "hidden") continue;
    // Drawn apart and laid on whole, so a faint mark fades as one.
    const layer = document.createElement("canvas");
    layer.width = w;
    layer.height = h;
    MARKS[a.id]?.(layer.getContext("2d")!, a.x, a.y);
    c.globalAlpha = sight === "faint" ? 0.42 : 1;
    c.drawImage(layer, 0, 0);
    c.globalAlpha = 1;
  }
  compass(c, ...COMPASS_AT);
  border(c);
  texture.refresh();
  texture.setFilter(1); // nearest
  return key;
}
