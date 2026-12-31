/**
 * The slow sums of the map painter that need no canvas (note 147 W3), as jobs whose question
 * and answer are plain data, so a worker can do them off the game's own thread
 * (`scenes/away.ts`). Free of Phaser and the DOM.
 */
import type { Season } from "./calendar";
import { snowDrifts } from "./drifts";
import { grassZones } from "./grasstones";
import { groundShape, type GroundKind, type GroundShape } from "./groundshape";
import { meadowZones, softenSunlit } from "./meadows";
import { pondShapes, type PondShape } from "./pondshape";
import {
  WOODS_FLOOR,
  woodPixels,
  woodsFloor,
  type FloorTree,
} from "./woodsfloor";

interface MapSize {
  width: number;
  height: number;
}

/** One byte a cell, row by row, wherever a job asks about cells. */
export interface AwayJobs {
  /** The grass tone of every pixel, with the meadows' own when there are any. */
  tones: MapSize & {
    mapId: string;
    grass: Uint8Array;
    meadow?: { grass: Uint8Array; density: Float32Array };
  };
  /** The wandering outline of the bare earth. */
  earth: MapSize & { ts: number; kinds: Uint8Array; seed: number };
  /** The outlines of the waters. */
  ponds: MapSize & { ts: number; wet: Uint8Array };
  /** The woods floor, in steps. */
  floor: MapSize & {
    ts: number;
    wood: Uint8Array;
    trees: readonly FloorTree[];
    seed: number;
    clumps: readonly (readonly FloorTree[])[];
    /** The trees of the woods that can be felled (note 165). */
    deep: readonly FloorTree[];
  };
  /** The snow drifts. */
  drifts: MapSize & {
    ground: Uint8Array;
    snow: Uint8Array;
    season: Season;
    mapId: string;
  };
}

export interface AwayAnswers {
  tones: Uint8Array;
  earth: GroundShape;
  /** A pond's own cells stand in for the question `owns`, which cannot be sent. */
  ponds: (Omit<PondShape, "owns"> & { own: Uint8Array })[];
  floor: { steps: Uint8Array; under: Uint8Array; cells: Uint8Array };
  drifts: Uint8Array;
}

export type AwayKind = keyof AwayJobs;

/** A question about cells as one byte a cell. */
export function cellBytes(
  width: number,
  height: number,
  ask: (x: number, y: number) => boolean | number,
): Uint8Array {
  const out = new Uint8Array(width * height);
  for (let y = 0, i = 0; y < height; y++)
    for (let x = 0; x < width; x++, i++) out[i] = Number(ask(x, y));
  return out;
}

/** The question again; no cell off the map has anything. */
export const askBytes =
  (cells: Uint8Array, width: number) =>
  (x: number, y: number): boolean =>
    x >= 0 && x < width && y >= 0 && cells[y * width + x] === 1;

const RUN: { [K in AwayKind]: (job: AwayJobs[K]) => AwayAnswers[K] } = {
  tones: ({ width, height, mapId, grass, meadow }) => {
    const on = askBytes(grass, width);
    const soft = softenSunlit(
      grassZones(width, height, on, mapId),
      width,
      height,
      on,
      mapId,
    );
    if (!meadow) return soft;
    const no = () => false;
    const map = { width, height, edge: no, water: no, trees: [] };
    return meadowZones(
      soft,
      { ...map, grass: askBytes(meadow.grass, width) },
      meadow.density,
      mapId,
    );
  },
  earth: ({ width, height, ts, kinds, seed }) =>
    groundShape(
      width,
      height,
      ts,
      (x, y) => kinds[y * width + x] as GroundKind,
      seed,
    ),
  ponds: ({ width, height, ts, wet }) =>
    pondShapes(width, height, ts, askBytes(wet, width)).map(
      ({ owns, ...shape }) => ({
        ...shape,
        own: cellBytes(width, height, owns),
      }),
    ),
  floor: ({ width, height, ts, wood, trees, seed, clumps, deep }) => {
    const w = width * ts;
    const h = height * ts;
    const mask = woodPixels(width, height, ts, askBytes(wood, width));
    const under = new Uint8Array(w * h);
    const field = woodsFloor(w, h, mask, trees, seed, clumps, under, deep);
    const steps = new Uint8Array(field.length);
    const cells = new Uint8Array(width * height);
    for (let i = 0, y = 0; y < h; y++)
      for (let x = 0; x < w; x++, i++) {
        if (field[i] === 0) continue;
        steps[i] = Math.round(field[i]! * WOODS_FLOOR.steps);
        cells[Math.floor(y / ts) * width + Math.floor(x / ts)] = 1;
      }
    return { steps, under, cells };
  },
  drifts: ({ width, height, ground, snow, season, mapId }) =>
    snowDrifts(
      {
        width,
        height,
        ground: askBytes(ground, width),
        snow: askBytes(snow, width),
      },
      season,
      mapId,
    ),
};

export const runAway = <K extends AwayKind>(
  kind: K,
  job: AwayJobs[K],
): AwayAnswers[K] => RUN[kind](job);
