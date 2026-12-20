import Phaser from "phaser";
import { paintCanvas } from "./art-sheets";

/** The horse stand-in (note 137 F3tb); the farm animals are in art-animal.ts, drawn in code like art.ts. */

/**
 * A sprite as rows of palette letters ("." is clear), facing right. Letters in
 * `ramp` get a lit tone on their top and left edges and a shade tone on their
 * bottom and right edges, and the whole shape gets a 1px dark outline.
 */
type Grid = {
  rows: string[];
  palette: Record<string, string>;
  ramp?: Record<string, [lit: string, shade: string]>;
  outline?: string;
};

const OUTLINE = "#2a1d17";

/** Paint a grid with a 1px outline round it (the texture is 2px bigger). */
function paintGrid(scene: Phaser.Scene, key: string, g: Grid): void {
  const h = g.rows.length;
  const w = Math.max(...g.rows.map((r) => r.length));
  const at = (x: number, y: number) => (g.rows[y] ?? "").charAt(x) || ".";
  const t = paintCanvas(scene, key, w + 2, h + 2);
  const c = t.getContext();
  const put = (colour: string, x: number, y: number) => {
    c.fillStyle = colour;
    c.fillRect(x + 1, y + 1, 1, 1);
  };
  for (let y = -1; y <= h; y++)
    for (let x = -1; x <= w; x++) {
      const ch = at(x, y);
      if (ch === ".") {
        const edge =
          at(x - 1, y) !== "." ||
          at(x + 1, y) !== "." ||
          at(x, y - 1) !== "." ||
          at(x, y + 1) !== ".";
        if (edge) put(g.outline ?? OUTLINE, x, y);
        continue;
      }
      let colour = g.palette[ch];
      const ramp = g.ramp?.[ch];
      if (ramp) {
        if (at(x, y - 1) === "." || at(x - 1, y) === ".") colour = ramp[0];
        else if (at(x, y + 1) === "." || at(x + 1, y) === ".") colour = ramp[1];
      }
      if (colour) put(colour, x, y);
    }
  t.refresh();
}

const GRIDS: Record<string, Grid> = {
  steed: {
    palette: {
      b: "#8a5a33",
      l: "#a87547",
      s: "#6a4426",
      m: "#4a301e",
      n: "#7a5434",
      z: "#c49a6a",
      k: "#1f1a16",
      h: "#3a302a",
      r: "#a8402c",
      q: "#d86a4a",
      u: "#3f6fa8",
      y: "#e8c050",
    },
    ramp: { b: ["#a87547", "#74492a"] },
    rows: [
      "..................b.b...",
      ".................nbbbb..",
      "................mnbbkbb.",
      "...............nmbbbbbbz",
      "......rqqr....mnbbbbbzzz",
      ".nm.lrrrrrrllnbbbb......",
      "mnmbbuuuuuubbbbbbb......",
      "nmnbbbuuuuybbbbbbb......",
      "mnmbbbbbbbybbbbbbs......",
      "n.m.ssssssyyyssss.......",
      "m.n.bb.ss.....ssbb......",
      "..m.bb.ss.....ssbb......",
      "....bb.ss.....ssbb......",
      "....hh.hh.....hhhh......",
    ],
  },
};

/** Make the horse texture. */
export function paintAnimals(scene: Phaser.Scene): void {
  for (const [key, grid] of Object.entries(GRIDS)) paintGrid(scene, key, grid);
}
