import { describe, expect, it } from "vitest";
import { askBytes, cellBytes, runAway } from "../src/core/awayjobs";
import { snowDrifts } from "../src/core/drifts";
import { grassZones } from "../src/core/grasstones";
import { groundShape, type GroundKind } from "../src/core/groundshape";
import { softenSunlit } from "../src/core/meadows";
import { pondShapes } from "../src/core/pondshape";

const [width, height, ts] = [14, 10, 16];
const wet = (x: number, y: number) => x > 3 && x < 8 && y > 2 && y < 7;
const grass = (x: number, y: number) => !wet(x, y) && y !== 8;

/** As a worker gets it and gives it back. */
const sent: typeof runAway = (kind, job) =>
  structuredClone(runAway(kind, structuredClone(job)));

describe("the painter's sums as jobs for a worker (note 147 W3)", () => {
  it("asks bytes as it would the map, and finds nothing past its edge", () => {
    const ask = askBytes(cellBytes(width, height, wet), width);
    for (let y = -1; y <= height; y++)
      for (let x = -1; x <= width; x++) expect(ask(x, y)).toBe(wet(x, y));
  });

  it("gives the tones, outlines and drifts the painter works out itself", () => {
    const on = cellBytes(width, height, grass);
    const zones = grassZones(width, height, grass, "forest");
    expect(
      sent("tones", { width, height, mapId: "forest", grass: on }),
    ).toEqual(softenSunlit(zones, width, height, grass, "forest"));
    const kind = (x: number, y: number): GroundKind => (grass(x, y) ? 1 : 2);
    const kinds = cellBytes(width, height, kind);
    expect(sent("earth", { width, height, ts, kinds, seed: 5 })).toEqual(
      groundShape(width, height, ts, kind, 5),
    );
    const map = { width, height, ground: grass, snow: grass };
    expect(
      sent("drifts", {
        width,
        height,
        ground: on,
        snow: on,
        season: "winter",
        mapId: "forest",
      }),
    ).toEqual(snowDrifts(map, "winter", "forest"));
  });

  it("sends a pond's cells in place of the question whose they are", () => {
    const [pond] = sent("ponds", {
      width,
      height,
      ts,
      wet: cellBytes(width, height, wet),
    });
    const [here] = pondShapes(width, height, ts, wet);
    expect(pond!.inside).toEqual(here!.inside);
    expect(pond!.own).toEqual(cellBytes(width, height, here!.owns));
  });
});
