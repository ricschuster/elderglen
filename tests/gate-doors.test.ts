import { describe, expect, it } from "vitest";
import { mapFiles, maps } from "../src/content/maps";
import {
  DOOR_HOLD,
  doorHeld,
  doorPlace,
  gateDoorLook,
} from "../src/core/gate-doors";

const names = new Set(
  Object.values(
    import.meta.glob<{ names: string[] }>(
      "../art/interiors/interior-door-*.json",
      { eager: true, import: "default" },
    ),
  ).flatMap((s) => s.names),
);

describe("the doors of private rooms (note 146 G6)", () => {
  it("draws a door at every gate, side doors in side openings", () => {
    for (const id of Object.keys(mapFiles))
      for (const g of maps.get(id)?.gates ?? []) {
        const at = `${id}:${g.id}`;
        const d = gateDoorLook(id, g.rule);
        expect(d, at).toBeDefined();
        const side = g.h === 2;
        expect(d!.look.startsWith("side"), at).toBe(side);
        expect(d!.swing !== undefined, at).toBe(side);
        for (const f of d!.look === "hatch" ? [0, 1] : [0, 1, 2])
          expect(names.has(`int-door-${d!.look}-${f}`), at).toBe(true);
      }
  });

  const r = { x: 5, y: 8, w: 1, h: 2 };
  it("opens for a body about to step in, not for one walking past", () => {
    const beside = { x: 6.5 * 16, y: 9.5 * 16 };
    expect(doorHeld(r, beside, false)).toBe(false);
    expect(doorHeld(r, { ...beside, ahead: { x: 6, y: 10 } }, false)).toBe(
      false,
    );
    expect(doorHeld(r, { ...beside, ahead: { x: 5, y: 9 } }, false)).toBe(true);
  });

  it("stays open until the body is clear of the doorway", () => {
    const y = 9.5 * 16;
    expect(doorHeld(r, { x: 5 * 16 - DOOR_HOLD + 1, y }, true)).toBe(true);
    expect(doorHeld(r, { x: 5 * 16 - DOOR_HOLD - 1, y }, true)).toBe(false);
  });

  it("sorts a shut leaf by its foot and an open one behind the doorway", () => {
    expect(doorPlace("side-oak", r, 0).sortY).toBe(160);
    expect(doorPlace("side-oak", r, 2).sortY).toBe(130);
    expect(doorPlace("front-brimmer", { x: 5, y: 8, w: 2, h: 1 }, 2)).toEqual({
      x: 80,
      y: 96,
      sortY: 144,
    });
  });
});
