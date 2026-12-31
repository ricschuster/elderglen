/**
 * The hoe, axe and pickaxe seen along the swing, for the farmer facing down or up (note 150,
 * comment 12). From the side the tool's icon serves (`src/scenes/toolswing.ts`); towards or away
 * from the viewer the heads are edge on, so they are drawn here by hand, one pixel a character,
 * centred on the handle. Light from the upper left. Free of Phaser.
 */

export type ChopTool = "hoe" | "axe" | "pickaxe";
/** Up over the head, coming over (foreshortened), or in the ground at the viewer's side. */
export type ToolView = "raised" | "over" | "struck";

/** `o` is the outline, `a` to `e` the tier's metal from dark to the glint, `.` nothing. */
export const HEADS: Record<ChopTool, Record<ToolView, readonly string[]>> = {
  // The blade stands across the swing: a flat plate, its broad face to the viewer.
  hoe: {
    raised: [
      ".oooooooooo.",
      "oeeddddddcbo",
      "odcccccccbbo",
      "ocbbbbbbbbao",
      "obaaaaaaaaao",
      ".oooobaoooo.",
      "....obao....",
    ],
    over: [".oooooooooo.", "oeeeddddccbo", "oaaaaaaaaaao", ".oooobaoooo."],
    struck: [
      "....obao....",
      ".oooobaoooo.",
      "oedddddcccbo",
      "odcccccbbbao",
      "ocbbbbbbbaao",
      "oeeeeddddcco",
      ".oooooooooo.",
    ],
  },
  // The blade lies in the plane of the swing: a narrow wedge, the edge a bright line.
  axe: {
    raised: [
      ".oooo.",
      ".odeo.",
      ".oeco.",
      ".oeco.",
      "odecbo",
      "odecbo",
      "odecao",
      "ocecao",
      "obbaao",
      ".oooo.",
    ],
    over: [
      ".oooo.",
      ".odeo.",
      ".oeco.",
      "odecbo",
      "odecao",
      "ocecao",
      "obbaao",
      ".oooo.",
    ],
    struck: [
      ".oooo.",
      "odccbo",
      "ocbbao",
      "odecao",
      "odecbo",
      "odecbo",
      ".oeco.",
      ".oeco.",
      ".odeo.",
      ".oooo.",
    ],
  },
  // One point towards the viewer: short and thick, four faces meeting in the middle.
  pickaxe: {
    raised: [
      "...oo...",
      "..oeco..",
      ".oddcbo.",
      "oddeebbo",
      "occeeaao",
      ".ocbaao.",
      "..obao..",
      "...oo...",
    ],
    over: [
      "..oooo..",
      ".oddcco.",
      "oddeebbo",
      "occeeaao",
      ".obbaao.",
      "..oooo..",
    ],
    struck: [
      ".oooooo.",
      "odddccbo",
      "oddeebbo",
      "occeeaao",
      ".ocbbao.",
      "..odao..",
      "..ocao..",
      "...oo...",
    ],
  },
};

/** The handle's colours, as on the tool icons: outline, lit side, shaded side. */
export const HANDLE_TONES = ["#330b1b", "#9e4120", "#751d13"] as const;
/** Colours on an icon that are not metal: the handle and the pickaxe's binding. */
const NOT_METAL: readonly string[] = [...HANDLE_TONES, "#c77334"];
/** How far the handle shows behind the lower hand. */
const BUTT = 3;

const light = (hex: string): number => {
  const n = parseInt(hex.slice(1), 16);
  return ((n >> 16) & 255) * 3 + ((n >> 8) & 255) * 6 + (n & 255);
};

/**
 * The six head tones (`o`, `a` to `e`) of a tier, darkest first. The tiers' icons share a layout, so
 * each tone is the colour the tier's icon has most where the plain icon has that tone. Both lists are
 * the icon's pixels in order, "" where there is none.
 */
export function metalRamp(
  plain: readonly string[],
  tier: readonly string[],
): string[] {
  const metal = [...new Set(plain)]
    .filter((c) => c && !NOT_METAL.includes(c))
    .sort((p, q) => light(p) - light(q));
  return metal.map((c) => {
    const found = new Map<string, number>();
    plain.forEach((p, i) => {
      const t = tier[i];
      if (p === c && t) found.set(t, (found.get(t) ?? 0) + 1);
    });
    return [...found].sort((p, q) => q[1] - p[1])[0]![0];
  });
}

/**
 * The tool's pixels from the lower hand (0, 0): `reach` to the far end of the head, along a handle
 * pointing to `angle` (-90 up, 90 down, between them leaning). Rows step sideways for a lean, so
 * nothing is turned or smoothed.
 */
export function toolView(
  tool: ChopTool,
  view: ToolView,
  angle: number,
  reach: number,
  ramp: readonly string[],
): { x: number; y: number; colour: string }[] {
  const up = angle < 0;
  const slope = up ? 1 / Math.tan((-angle * Math.PI) / 180) : 0;
  const out = new Map<string, { x: number; y: number; colour: string }>();
  const put = (x: number, y: number, colour: string) =>
    out.set(`${x},${y}`, { x, y, colour });
  const shift = (y: number) => Math.round(-y * slope);
  const head = HEADS[tool][view];
  const top = up ? -reach : reach - head.length;
  const middle = top + (head.length >> 1);
  const [edge, lit, shade] = HANDLE_TONES;
  const butt = up ? BUTT : -BUTT;
  for (let y = Math.min(butt, middle); y <= Math.max(butt, middle); y++) {
    const dx = shift(y);
    if (y === butt) {
      put(dx - 1, y, edge);
      put(dx, y, edge);
    } else [edge, lit, shade, edge].forEach((c, i) => put(dx - 2 + i, y, c));
  }
  const dx = shift(middle);
  head.forEach((row, j) => {
    for (let i = 0; i < row.length; i++) {
      const k = "oabcde".indexOf(row[i]!);
      if (k >= 0) put(dx - row.length / 2 + i, top + j, ramp[k]!);
    }
  });
  return [...out.values()];
}

/**
 * The watering can facing down or up (note 150). `level` is upright, `pour` is tipped. The rows are
 * as in `HEADS`; `left` and `top` place the first pixel from the point between the two hands, and
 * `rose` is where the water leaves. The can has five tones, so `o` and `a` to `d`.
 */
export type CanView = "pour" | "level";

export interface CanPicture {
  rows: readonly string[];
  left: number;
  top: number;
  rose: { x: number; y: number };
  /** The drops fall this far to each side of the rose, so they are not lost against it. */
  spray?: number;
}

export const CANS: Record<"down" | "up", Record<CanView, CanPicture>> = {
  // From the front: the handle arched between the hands, the spout and its rose towards the viewer.
  down: {
    level: {
      left: -6,
      top: -1,
      rose: { x: 0, y: 10 },
      rows: [
        "..oooooooo..",
        ".oddddddcbo.",
        ".ocoooooobo.",
        ".oco....obo.",
        ".oooooooooo.",
        "oddaaaaaacbo",
        "oddddccccbbo",
        "odcooooooboo",
        "ocodadaddobo",
        "ocoddadadoao",
        "ocodadaddoao",
        "obbooooooaao",
        ".obbbbbbaao.",
        "..oooooooo..",
      ],
    },
    pour: {
      left: -6,
      top: -1,
      rose: { x: 0, y: 15 },
      rows: [
        "..oooooooo..",
        ".oddddddcbo.",
        ".ocoooooobo.",
        ".oco....obo.",
        ".oddddccbbo.",
        "oddbaaaabcao",
        "oddddccccbbo",
        "odccccccbbao",
        ".occcbbbbao.",
        "..oooccaooo.",
        "....odbo....",
        "..ooodcbooo.",
        ".oddddddccbo",
        "oddadaddadbo",
        "odddadaddcbo",
        "odcadcadcbbo",
        ".obbbbbbbbo.",
        "..oooooooo..",
      ],
    },
  },
  // From behind, held ahead: the body hides the can, and the spout and the back of its rose stand
  // straight up over the head. The drops fall past both sides of the rose.
  up: {
    level: {
      left: -5,
      top: -19,
      rose: { x: 0, y: -17 },
      spray: 6,
      rows: [
        "..oooooo..",
        ".oddddcbo.",
        "oddcccbbbo",
        ".obbbbaao.",
        "..oobboo..",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        ".oooooooo.",
        "oddddccbbo",
        "odccccbbao",
        ".oooooooo.",
      ],
    },
    pour: {
      left: -5,
      top: -22,
      rose: { x: 0, y: -19 },
      spray: 6,
      rows: [
        "..oooooo..",
        ".oacacaco.",
        "oddddccbbo",
        "oddcccbbbo",
        "occcbbbbao",
        ".obbbbaao.",
        "..oobboo..",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        "...odbo...",
        ".oooooooo.",
        "oddddccbbo",
        "odccccbbao",
        ".oooooooo.",
      ],
    },
  },
};

/** The can's pixels from the point between the hands (0, 0). */
export function canView(
  facing: "down" | "up",
  view: CanView,
  ramp: readonly string[],
): { x: number; y: number; colour: string }[] {
  const { rows, left, top } = CANS[facing][view];
  return rows.flatMap((row, j) =>
    [...row].flatMap((c, i) => {
      const k = "oabcd".indexOf(c);
      return k < 0 ? [] : [{ x: left + i, y: top + j, colour: ramp[k]! }];
    }),
  );
}
