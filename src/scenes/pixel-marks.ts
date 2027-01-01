import type Phaser from "phaser";

/** Tiny pictures drawn in code, as the hall mark is: a coin, a show token, a quality star and a tick. */
const INKS: Record<string, string> = {
  o: "#2b1a12",
  g: "#f2b32e",
  l: "#ffe08a",
  d: "#b9781c",
  w: "#ffffff",
  k: "#265434",
  n: "#9fe06a",
  b: "#3b62ae",
  c: "#7fa6e6",
};

const PICTURES = {
  "mark-coin": [
    "...ooooo...",
    "..ollllgo..",
    ".ollggggdo.",
    "olggddddgdo",
    "olgdllggddo",
    "olgdlgggddo",
    "olgdlgggddo",
    "ogggggggddo",
    ".oggggdddo.",
    "..odddddo..",
    "...ooooo...",
  ],
  /** A blue rosette. */
  "mark-token": [
    "...ooooo...",
    "..occcbbo..",
    ".occlllbbo.",
    ".oclggglbo.",
    ".oclggglbo.",
    ".obbllbbbo.",
    "..obbbbbo..",
    "..obooobo..",
    ".occo.obbo.",
    ".oco...obo.",
    "..o.....o..",
  ],
  /** White, so the quality's tint colours it. */
  "mark-star": [
    "...o...",
    "..owo..",
    "oowwwoo",
    "owwwwwo",
    ".owwwo.",
    "owwowwo",
    "ooo.ooo",
  ],
  "mark-tick": [
    "........oo.",
    ".......onno",
    "......onnko",
    ".oo..onnko.",
    "onnoonnko..",
    "onknnnko...",
    ".okknko....",
    "..okko.....",
    "...oo......",
  ],
} as const;

export type Picture = keyof typeof PICTURES;

/** The texture key of a picture, made the first time it is asked for. */
export function picture(scene: Phaser.Scene, key: Picture): string {
  if (!scene.textures.exists(key)) {
    const rows: readonly string[] = PICTURES[key];
    const tex = scene.textures.createCanvas(key, rows[0]!.length, rows.length)!;
    const ctx = tex.getContext();
    rows.forEach((row, y) =>
      [...row].forEach((c, x) => {
        const ink = INKS[c];
        if (!ink) return;
        ctx.fillStyle = ink;
        ctx.fillRect(x, y, 1, 1);
      }),
    );
    tex.refresh();
  }
  return key;
}
