/**
 * Art sheets (note 115, note 119 step 1): the rules for the PNG sheets under
 * `art/` and their JSON name files, kept free of Phaser and the DOM so the
 * checks run in unit tests and in the loader alike.
 *
 * A name file is `{ "cell": [w, h], "names": [...] }`. Its names are full
 * texture keys, in cell order, filled left to right along the rows. An
 * optional `"anchors": { key: [x, y] }` gives a picture's foot point (a
 * trunk base, a wall's foot centre) in its cell's pixels, for art whose foot
 * is not the cell's bottom centre or that the game places by it. An optional
 * `"sizes": { key: [w, h] }` gives a picture smaller than its cell, at the cell's
 * top left: its texture is cut to that size (small decor stamps of mixed sizes).
 * An optional `"slices": { key: [l, r, t, b] }` gives a picture's nine slice borders (the UI kit).
 * A recolourable people layer (`art/people/`, issue #1056) adds `"ramp"`, its
 * palette ramp's letter, and `"tones"`, that ramp's six colours (`#rrggbb`) for
 * steps 0 to 5, so the loader finds the ramp's pixels by colour and maps each
 * step to a look colour's tone.
 */

import type { HatFit } from "./wearpic";

export interface NameFile {
  cell: [number, number];
  names: string[];
  anchors?: Record<string, [number, number]>;
  sizes?: Record<string, [number, number]>;
  slices?: Record<string, [number, number, number, number]>;
  ramp?: string;
  tones?: string[];
  /** On the hat sheet (note 170): where a hat goes on each body. */
  fit?: HatFit;
}

const isHex = (c: unknown): boolean =>
  typeof c === "string" && /^#[0-9a-f]{6}$/i.test(c);

const isPoint = (p: unknown): boolean =>
  Array.isArray(p) && p.length === 2 && p.every((n) => Number.isInteger(n));

/** Nine slice borders as [left, right, top, bottom], in the picture's pixels. */
export const isSlice = (p: unknown): boolean =>
  Array.isArray(p) &&
  p.length === 4 &&
  p.every((n) => Number.isInteger(n) && (n as number) >= 0);

/** Where a texture key came from: a sheet's name, or a code painter. */
export const PAINTER = "painter";

/** A sheet's name from its path: `art/nature/nature-spring.png` gives `nature-spring`. */
export function sheetName(path: string): string {
  const file = path.split("/").pop() ?? path;
  return file.replace(/\.(png|json)$/i, "");
}

/** True when a parsed JSON value has the name file shape. */
export function isNameFile(value: unknown): value is NameFile {
  if (typeof value !== "object" || value === null) return false;
  const v = value as Record<string, unknown>;
  const cell = v.cell;
  return (
    Array.isArray(cell) &&
    cell.length === 2 &&
    cell.every((n) => Number.isInteger(n) && (n as number) > 0) &&
    Array.isArray(v.names) &&
    v.names.every((n) => typeof n === "string" && n.length > 0) &&
    (v.anchors === undefined ||
      (typeof v.anchors === "object" &&
        v.anchors !== null &&
        !Array.isArray(v.anchors) &&
        Object.values(v.anchors).every(isPoint))) &&
    (v.sizes === undefined ||
      (typeof v.sizes === "object" &&
        v.sizes !== null &&
        !Array.isArray(v.sizes) &&
        Object.values(v.sizes).every(isPoint))) &&
    (v.slices === undefined ||
      (typeof v.slices === "object" &&
        v.slices !== null &&
        !Array.isArray(v.slices) &&
        Object.values(v.slices).every(isSlice))) &&
    (v.ramp === undefined ||
      (typeof v.ramp === "string" && /^[A-Za-z]$/.test(v.ramp))) &&
    (v.tones === undefined ||
      (Array.isArray(v.tones) &&
        v.tones.length === 6 &&
        v.tones.every(isHex))) &&
    (v.ramp === undefined) === (v.tones === undefined)
  );
}

/**
 * Problems with one sheet (note 115 decision 10): a bad shape, a duplicate
 * name, or a picture whose size does not match its cell count. The picture
 * must be whole cells, and its rows must hold the names with only the last
 * row part filled. An empty list means the sheet is good.
 */
export function checkSheet(
  name: string,
  file: unknown,
  size: { width: number; height: number },
): string[] {
  if (!isNameFile(file))
    return [`${name}: name file must be { "cell": [w, h], "names": [...] }`];
  const problems: string[] = [];
  const seen = new Set<string>();
  for (const key of file.names) {
    if (seen.has(key)) problems.push(`${name}: duplicate name ${key}`);
    seen.add(key);
  }
  const [cw, ch] = file.cell;
  for (const [key, [x, y]] of Object.entries(file.anchors ?? {})) {
    if (!seen.has(key)) problems.push(`${name}: anchor for unnamed key ${key}`);
    else if (x < 0 || y < 0 || x >= cw || y >= ch)
      problems.push(`${name}: anchor of ${key} lies outside its cell`);
  }
  for (const [key, [w, h]] of Object.entries(file.sizes ?? {})) {
    if (!seen.has(key)) problems.push(`${name}: size for unnamed key ${key}`);
    else if (w < 1 || h < 1 || w > cw || h > ch)
      problems.push(`${name}: size of ${key} does not fit its cell`);
  }
  const { width, height } = size;
  if (width % cw !== 0 || height % ch !== 0) {
    problems.push(
      `${name}: ${width} by ${height} is not whole ${cw} by ${ch} cells`,
    );
    return problems;
  }
  const cols = width / cw;
  const rows = height / ch;
  const n = file.names.length;
  if (n > cols * rows || n <= cols * (rows - 1))
    problems.push(
      `${name}: ${n} names do not fit ${cols} by ${rows} cells (only the last row may be part filled)`,
    );
  return problems;
}

/** Keys that more than one sheet names, each with the sheets that name it. */
export function crossSheetDuplicates(
  sheets: { name: string; file: NameFile }[],
): string[] {
  const owner = new Map<string, string>();
  const problems: string[] = [];
  for (const s of sheets)
    for (const key of new Set(s.file.names)) {
      const first = owner.get(key);
      if (first) problems.push(`${key} is named by ${first} and ${s.name}`);
      else owner.set(key, s.name);
    }
  return problems;
}

/** The pixel rectangle of cell `index` in a sheet `width` pixels wide. */
export function cellRect(
  index: number,
  cell: [number, number],
  width: number,
): { x: number; y: number; w: number; h: number } {
  const [w, h] = cell;
  const cols = Math.max(1, Math.floor(width / w));
  return { x: (index % cols) * w, y: Math.floor(index / cols) * h, w, h };
}

/**
 * Which source gave each texture key, for the Debug, Art view. Painters that
 * met a key a sheet already gave are noted too, so the view can show sheet
 * keys no painter makes (new art, or a name the game may never ask for).
 */
export class ArtSources {
  private readonly sources = new Map<string, string>();
  private readonly overridden = new Set<string>();

  record(key: string, source: string): void {
    this.sources.set(key, source);
  }

  source(key: string): string | undefined {
    return this.sources.get(key);
  }

  fromSheet(key: string): boolean {
    const s = this.sources.get(key);
    return s !== undefined && s !== PAINTER;
  }

  /** A painter asked for a key a sheet already gave, and was skipped. */
  noteOverride(key: string): void {
    this.overridden.add(key);
  }

  /** Count of keys by source, painters last. */
  counts(): { source: string; count: number }[] {
    const by = new Map<string, number>();
    for (const s of this.sources.values()) by.set(s, (by.get(s) ?? 0) + 1);
    return [...by.entries()]
      .map(([source, count]) => ({ source, count }))
      .sort(
        (a, b) =>
          Number(a.source === PAINTER) - Number(b.source === PAINTER) ||
          a.source.localeCompare(b.source),
      );
  }

  /** Keys from sheets, sorted, with their sheet and whether a painter also makes them. */
  sheetKeys(): { key: string; sheet: string; painterToo: boolean }[] {
    return [...this.sources.entries()]
      .filter(([, s]) => s !== PAINTER)
      .map(([key, sheet]) => ({
        key,
        sheet,
        painterToo: this.overridden.has(key),
      }))
      .sort((a, b) => a.key.localeCompare(b.key));
  }
}

/**
 * The size a picture of `w` by `h` shows at inside a square slot `box` pixels
 * across: scaled to fit whole (a person-height 16 by 32 machine fills the
 * slot's height), keeping its aspect.
 */
export function fitSize(
  w: number,
  h: number,
  box: number,
): { w: number; h: number } {
  const s = box / Math.max(w, h, 1);
  return { w: w * s, h: h * s };
}
