import pieceData from "../content/room-pieces.json";
import type { RoomsPlan } from "./interior-rooms";
import { TS } from "./interior-shell";

/**
 * How the built-ins of a room plan stand among the people (note 142 F1). Flat pieces and wall pieces
 * are painted into the ground picture; standing ones are images sorted by their foot, so a person
 * passes behind and in front of them. The classes are data (`src/content/room-pieces.json`); a name
 * in no list is an error, never a guess. Free of Phaser; drawn by `src/scenes/art-interiors.ts`.
 */
export type PieceClass = "floor" | "wall" | "top" | "standing";

const CLASSES: readonly PieceClass[] = ["floor", "wall", "top", "standing"];
const CLASS_OF = new Map<string, PieceClass>(
  CLASSES.flatMap((c) => pieceData[c].map((n) => [n, c] as const)),
);

/** The class of a built-in, by its name in the plan (another set's full key counts by its bare name). */
export function pieceClass(name: string): PieceClass {
  const c = CLASS_OF.get(name.replace(/^int-[a-z]+-/, ""));
  if (!c) throw new Error(`built-in "${name}" is in no list of room-pieces`);
  return c;
}

export interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** A built-in at its place in map pixels: the picture's top left corner and size. */
export interface PlacedPiece extends Box {
  name: string;
  kind: PieceClass;
  /** The tile holding its left foot, which says the layer that draws it. */
  tile: { x: number; y: number };
  flip: boolean;
  /** The pixel row it sorts by; undefined when it is painted into the ground. */
  sortY?: number;
}

/** A foot sorts this far above its lower edge, so a person on the same row is in front (as `tileDepth`). */
const FOOT_IN = 4;
/** Pieces on one foot row keep the plan's order: each later one sorts this many px in front. */
const ORDER_STEP = 0.004;

/**
 * The plan's built-ins in its order, each with its place and sort row. `sizeOf` gives a picture's size,
 * undefined when it is not loaded (the piece is left out). A `top` piece sorts just in front of the piece
 * its foot rests on, or by its own foot when it rests on none.
 */
export function placePieces(
  plan: Pick<RoomsPlan, "builtins">,
  sizeOf: (name: string) => { width: number; height: number } | undefined,
): PlacedPiece[] {
  const out: PlacedPiece[] = [];
  plan.builtins.forEach(([name, x, foot, lift = 0, flip], i) => {
    const kind = pieceClass(name);
    const size = sizeOf(name);
    if (!size) return;
    const bottom = (foot + 1) * TS - lift;
    const piece: PlacedPiece = {
      name,
      kind,
      tile: { x: Math.floor(x), y: foot },
      x: x * TS,
      y: bottom - size.height,
      w: size.width,
      h: size.height,
      flip: flip === 1,
    };
    if (kind === "standing" || kind === "top") {
      const rest = { x: piece.x + piece.w / 2, y: bottom - 1, w: 1, h: 1 };
      const hosts =
        kind === "top"
          ? out.filter((p) => p.kind === "standing" && overlap(p, rest))
          : [];
      const foots = hosts.length ? hosts.map((p) => p.y + p.h) : [bottom];
      piece.sortY = Math.max(...foots) - FOOT_IN + i * ORDER_STEP;
    }
    out.push(piece);
  });
  return out;
}

/**
 * The wall and floor pieces the plan paints over a standing piece before them (a lamp hung between two
 * bookcases). The ground picture holds them whole; the part over the standing piece is drawn again on it.
 */
export function paintedOver(
  pieces: readonly PlacedPiece[],
): { piece: PlacedPiece; on: PlacedPiece }[] {
  return pieces.flatMap((piece, i) =>
    piece.sortY !== undefined
      ? []
      : pieces
          .slice(0, i)
          .filter((on) => on.sortY !== undefined && overlap(on, piece))
          .map((on) => ({ piece, on })),
  );
}

/**
 * The row a person lying on tile (x, y) sorts by: their own, or just in front of any standing piece
 * their body lies on, so a bed whose foot is further down does not hide its sleeper.
 */
export function lyingSortY(
  pieces: readonly PlacedPiece[],
  x: number,
  y: number,
): number {
  const feet = (y + 1) * TS - 1;
  const body = { x: x * TS - TS / 2, y: feet - TS, w: 2 * TS, h: TS };
  return pieces.reduce(
    (row, p) =>
      p.sortY !== undefined && overlap(p, body)
        ? Math.max(row, p.sortY + OVER.patch + 0.0005)
        : row,
    feet,
  );
}

/** How far in front of its piece each picture laid over it sorts, in px: under the next piece's step. */
export const OVER = {
  painted: 0.0005,
  night: 0.001,
  lit: 0.002,
  patch: 0.003,
} as const;

/** The box two boxes share, or undefined when they do not meet. */
export function overlap(a: Box, b: Box): Box | undefined {
  const x = Math.max(a.x, b.x);
  const y = Math.max(a.y, b.y);
  const w = Math.min(a.x + a.w, b.x + b.w) - x;
  const h = Math.min(a.y + a.h, b.y + b.h) - y;
  return w > 0 && h > 0 ? { x, y, w, h } : undefined;
}
