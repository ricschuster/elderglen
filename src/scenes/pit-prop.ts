import type Phaser from "phaser";

const KEY = "mine-pit-prop";

/** Outline, then timber lit to dark (bark 5, 4, 3), then stone lit to dark (stone 4, 3, 2) of the home palette. */
const INK_OF: Record<string, string> = {
  o: "#2e0217",
  h: "#ab9471",
  w: "#8f6b4d",
  d: "#733f2b",
  l: "#c5c2b1",
  s: "#9a9586",
  m: "#6b6351",
};

/** One tile wide and two tall: a timber post on a stone foot, under a beam that holds up the roof. */
const ROWS = [
  "oooooooooooooooo",
  "ohhhhhhhhhhhhhho",
  "owwwwwwwwwwwwwwo",
  "owdwwwwdwwwwdwwo",
  "oddddddddddddddo",
  "oooooooooooooooo",
  ".oddoohwwdooddo.",
  "..oddohwwdoddo..",
  "...odohwwdodo...",
  "....oohwwdoo....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohwddo.....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohdwdo.....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohwwdo.....",
  ".....ohwddo.....",
  "...ooohwwdooo...",
  "..ollohwwdolso..",
  ".ollsohwwdosmso.",
  ".olssoddddosmmo.",
  "olssmsoooosmmmmo",
  "ossmmmlssmlssmmo",
  "omsmmommmmommmmo",
  ".oooooooooooooo.",
];

/** The picture of a mine's pit prop, drawn once in code. */
export function pitPropKey(scene: Phaser.Scene): string {
  if (scene.textures.exists(KEY)) return KEY;
  const tex = scene.textures.createCanvas(KEY, 16, ROWS.length);
  const ctx = tex?.getContext();
  if (!tex || !ctx) return KEY;
  ROWS.forEach((row, y) =>
    [...row].forEach((c, x) => {
      const colour = INK_OF[c];
      if (!colour) return;
      ctx.fillStyle = colour;
      ctx.fillRect(x, y, 1, 1);
    }),
  );
  tex.refresh();
  return KEY;
}
