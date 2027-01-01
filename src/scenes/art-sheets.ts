import type Phaser from "phaser";
import { setAnchor } from "./art-anchors";
import {
  ArtSources,
  cellRect,
  checkSheet,
  crossSheetDuplicates,
  isNameFile,
  type NameFile,
  PAINTER,
  sheetName,
} from "../core/artsheets";
import { DEBUG_TOOLS } from "../core/debugtools";

/**
 * The art sheets under `art/` at the repo root (note 115, note 119 step 1).
 *
 * How they are served: `import.meta.glob` over `/art/`. The PNGs come in as
 * `?url`, so Vite serves them from the folder in dev (save a PNG, reload the
 * page) and copies them, hashed, into the build; they are loaded by Phaser's
 * loader in the boot scene. The name files are small, so they are bundled
 * into the code as JSON and need no second request. This is simpler than a
 * second `publicDir` or a copy step (the existing `public/` stays as it is),
 * and a glob that matches nothing gives empty objects, so with no sheets the
 * game runs unchanged.
 */
// The people hairstyles other than hair-short (note 121, package H1) stay out of the
// eager set: 280 sheets. The villagers' styles are loaded lazily (`villagerHairSheets`),
// and the hair choice will load the one it needs the same way. The face items (package A1,
// `people-<body>-acc-<id>`) stay out too, for the picker package to load the same way.
const pngs = {
  ...import.meta.glob<string>(
    [
      "/art/**/*.png",
      "!/art/people/*/*-hair-*",
      "!/art/people/*/*-acc-*",
      "!/art/people/*/*-outfit-*",
      "!/art/people/*/*-wear-*",
      // The Runaway Cart's sheets load when its box is opened (`cart-art.ts`).
      "!/art/cart/**",
    ],
    {
      query: "?url",
      import: "default",
      eager: true,
    },
  ),
  // The waist-length shirt and whole trousers every farmer may need (note 170).
  ...import.meta.glob<string>("/art/people/*/*-wear-base-*.png", {
    query: "?url",
    import: "default",
    eager: true,
  }),
  ...import.meta.glob<string>("/art/people/*/*-hair-short-*.png", {
    query: "?url",
    import: "default",
    eager: true,
  }),
};
const names = {
  ...import.meta.glob<unknown>(
    [
      "/art/**/*.json",
      "!/art/people/*/*-hair-*",
      "!/art/people/*/*-acc-*",
      "!/art/people/*/*-outfit-*",
      "!/art/people/*/*-wear-*",
      "!/art/cart/**",
    ],
    {
      import: "default",
      eager: true,
    },
  ),
  ...import.meta.glob<unknown>("/art/people/*/*-wear-base-*.json", {
    import: "default",
    eager: true,
  }),
  ...import.meta.glob<unknown>("/art/people/*/*-hair-short-*.json", {
    import: "default",
    eager: true,
  }),
};

const lazyPeoplePngs = import.meta.glob<string>(
  [
    "/art/people/*/*-hair-*.png",
    "/art/people/*/*-acc-*.png",
    "/art/people/*/*-outfit-*.png",
    "/art/people/*/*-wear-*.png",
  ],
  { query: "?url", import: "default" },
);
const lazyPeopleNames = import.meta.glob<unknown>(
  [
    "/art/people/*/*-hair-*.json",
    "/art/people/*/*-acc-*.json",
    "/art/people/*/*-outfit-*.json",
    "/art/people/*/*-wear-*.json",
  ],
  { import: "default" },
);

/**
 * The sheets of the given hairstyles (back and front) on the given bodies, loaded on demand
 * so unused styles stay out of the boot. A style with no sheets gives none (a warning).
 */
export async function hairSheets(
  pairs: readonly { body: string; style: string }[],
): Promise<Sheet[]> {
  return layerSheets(
    pairs
      .filter((p) => p.style !== "short")
      .flatMap(({ body, style }) =>
        ["back", "front"].map((part) => ({
          body,
          layer: `hair-${style}-${part}`,
        })),
      ),
  );
}

/** The same for single layers (accessories and garments), by layer name. */
export async function layerSheets(
  layers: readonly { body: string; layer: string }[],
): Promise<Sheet[]> {
  const out: Sheet[] = [];
  for (const { body, layer } of layers) {
    const base = `/art/people/${body}/people-${body}-${layer}`;
    const png = lazyPeoplePngs[`${base}.png`];
    const json = lazyPeopleNames[`${base}.json`];
    if (!png || !json) {
      console.warn(`art: no sheet ${base}`);
      continue;
    }
    const file = await json();
    if (!isNameFile(file)) continue;
    out.push({ name: sheetName(base), url: await png(), file });
  }
  return out;
}

export interface Sheet {
  name: string;
  url: string;
  file: NameFile;
}

/** Which source gave each texture key: a sheet's name, or `painter`. */
export const artSources = new ArtSources();

/** Nine slice borders [left, right, top, bottom] from the name files' `slices`, by texture key. */
const slices = new Map<string, [number, number, number, number]>();

/** A UI picture's nine slice borders, in its pixels. */
export function artSlice(key: string): [number, number, number, number] {
  return slices.get(key) ?? [0, 0, 0, 0];
}

/** Debug toggle (note 119): skip the sheets so the placeholders show. Read at boot. */
const GLIMPSE_OFF_KEY = "elderglen-debug-glimpse-art-off";

// Plain localStorage, not `storage.ts`, so the painters that import this file
// stay light for the unit tests that load them.
export function glimpseArtOff(): boolean {
  try {
    return DEBUG_TOOLS && localStorage.getItem(GLIMPSE_OFF_KEY) === "1";
  } catch {
    return false;
  }
}

export function setGlimpseArtOff(off: boolean): void {
  try {
    if (off) localStorage.setItem(GLIMPSE_OFF_KEY, "1");
    else localStorage.removeItem(GLIMPSE_OFF_KEY);
  } catch {
    // Private windows can refuse a write; the toggle then does nothing.
  }
}

/** The version 10 art folders the "glimpse art off" toggle skips (note 119). */
const GLIMPSE_FOLDERS = ["trees", "buildings", "ground", "objects"];

/**
 * Every sheet with both a PNG and a good name file; the rest are warned about.
 * With "glimpse art off" the version 10 folders are skipped, but the seeded
 * sheets (note 115 step 2, the painters' pictures) still load: they are the
 * placeholders now.
 */
export function artSheets(): Sheet[] {
  const sheets: Sheet[] = [];
  const off = glimpseArtOff();
  for (const [path, url] of Object.entries(pngs)) {
    if (off && GLIMPSE_FOLDERS.some((f) => path.startsWith(`/art/${f}/`)))
      continue;
    const jsonPath = path.replace(/\.png$/i, ".json");
    const file = names[jsonPath];
    if (!isNameFile(file)) {
      console.warn(`art: ${path} has no good name file ${jsonPath}, skipped`);
      continue;
    }
    sheets.push({ name: sheetName(path), url, file });
  }
  for (const p of crossSheetDuplicates(sheets)) console.warn(`art: ${p}`);
  return sheets;
}

/** True when a body has a sheet for a layer that is loaded on demand. */
export const hasLayer = (body: string, layer: string): boolean =>
  `/art/people/${body}/people-${body}-${layer}.png` in lazyPeoplePngs;

/** Sheets kept whole (note 170): a game shows few of their cells, and those are cut and coloured on first use. */
const WHOLE = new Set(["people-hats", "items-clothes"]);
const wholeCells = new Map<
  string,
  { sheet: string; i: number; file: NameFile }
>();

/** A cell of a whole sheet: the picture, the cell's box in it, and the sheet's name file. */
export interface WholeCell {
  name: string;
  image: CanvasImageSource;
  x: number;
  y: number;
  w: number;
  h: number;
  file: NameFile;
}

export function wholeCell(
  scene: Phaser.Scene,
  name: string,
): WholeCell | undefined {
  const at = wholeCells.get(name);
  if (!at) return undefined;
  const { file, i, sheet } = at;
  const image = scene.textures.get(sheet).getSourceImage() as HTMLImageElement;
  return { name, image, ...cellRect(i, file.cell, image.width), file };
}

/** The loader key of a sheet's picture. */
export const sheetTextureKey = (s: Sheet) => `art-sheet-${s.name}`;

/**
 * Cut each loaded sheet into one canvas texture per named cell, under the key
 * the game asks for, so a sheet cell is the same kind of texture a painter
 * makes. A sheet that fails its checks is skipped whole; a key an earlier
 * sheet gave is kept. The pictures render crisp because the game has
 * `pixelArt` on, which makes every texture filter nearest.
 */
export function registerSheets(scene: Phaser.Scene, sheets: Sheet[]): void {
  const textures = scene.textures;
  for (const s of sheets) {
    const loaded = sheetTextureKey(s);
    if (!textures.exists(loaded)) {
      console.warn(`art: ${s.name} did not load, skipped`);
      continue;
    }
    const img = textures.get(loaded).getSourceImage() as CanvasImageSource & {
      width: number;
      height: number;
    };
    const problems = checkSheet(s.name, s.file, img);
    if (problems.length > 0) {
      for (const p of problems) console.warn(`art: ${p}`);
      textures.remove(loaded);
      continue;
    }
    if (WHOLE.has(s.name)) {
      s.file.names.forEach((name, i) =>
        wholeCells.set(name, { sheet: loaded, i, file: s.file }),
      );
      continue;
    }
    s.file.names.forEach((key, i) => {
      if (textures.exists(key)) return;
      const r = cellRect(i, s.file.cell, img.width);
      const size = s.file.sizes?.[key];
      if (size) [r.w, r.h] = size;
      // Drawn before it becomes a texture, so it goes to the graphics chip once: there are thousands of cells.
      const cell = document.createElement("canvas");
      cell.width = r.w;
      cell.height = r.h;
      cell
        .getContext("2d", { willReadFrequently: true })!
        .drawImage(img, r.x, r.y, r.w, r.h, 0, 0, r.w, r.h);
      textures.addCanvas(key, cell);
      artSources.record(key, s.name);
      const a = s.file.anchors?.[key];
      if (a) setAnchor(key, a);
      const sl = s.file.slices?.[key];
      if (sl) slices.set(key, sl);
    });
    // The cells are copies, so the whole sheet is not kept.
    textures.remove(loaded);
  }
}

/** What a painter draws into: a canvas texture, or a scratch one that is thrown away. */
export interface PaintTarget {
  getContext(): CanvasRenderingContext2D;
  refresh(): unknown;
  add(
    name: string,
    sourceIndex: number,
    x: number,
    y: number,
    w: number,
    h: number,
  ): unknown;
}

/**
 * The one guard for the code painters (note 115 decision 4): a fresh canvas
 * texture for `key`, or, when the key already exists (a sheet gave it, or it
 * was painted before), a scratch canvas that is never registered, so the
 * painter runs as before and its picture is dropped. Phaser's own
 * `createCanvas` returns null on an existing key.
 */
export function paintCanvas(
  scene: Phaser.Scene,
  key: string,
  width: number,
  height: number,
): PaintTarget {
  if (scene.textures.exists(key)) {
    if (artSources.fromSheet(key)) artSources.noteOverride(key);
    return scratch(width, height);
  }
  const t = scene.textures.createCanvas(key, width, height)!;
  artSources.record(key, PAINTER);
  return t;
}

let scratchCanvas: HTMLCanvasElement | undefined;

function scratch(width: number, height: number): PaintTarget {
  scratchCanvas ??= document.createElement("canvas");
  scratchCanvas.width = width;
  scratchCanvas.height = height;
  const c = scratchCanvas.getContext("2d")!;
  return { getContext: () => c, refresh: () => {}, add: () => {} };
}
