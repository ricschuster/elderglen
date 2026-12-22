import { describe, expect, it } from "vitest";
import {
  roomsOf,
  windowBuiltins,
  windowPatchRect,
} from "../src/core/interior-rooms";

describe("village window built-ins (note 136 W3)", () => {
  it("lists windows and not window seats", () => {
    const plan = {
      builtins: [
        ["round-window-0", 5, 3, 6],
        ["window-seat-0", 7, 4],
        ["timber-window-1", 9, 3, 4, 1],
        ["table-0", 2, 5],
      ],
    } as never;
    expect(windowBuiltins(plan)).toEqual([
      { name: "round-window-0", x: 5, foot: 3, lift: 6, flip: false },
      { name: "timber-window-1", x: 9, foot: 3, lift: 4, flip: true },
    ]);
  });
  it("puts the patch two tiles deep below the foot row", () => {
    const w = { name: "x-window-0", x: 5, foot: 3, lift: 6, flip: false };
    expect(windowPatchRect(w, 16, 16)).toEqual({
      x: 80,
      y: 64,
      width: 16,
      height: 32,
    });
  });
  it("finds windows on the inn", () => {
    const r = roomsOf("inn");
    expect(r && windowBuiltins(r.plan).length).toBeGreaterThan(0);
  });
  it("gives the fisher's shop timber windows and the loft one round one", () => {
    const names = (id: string) =>
      windowBuiltins(roomsOf(id)!.plan).map((w) => w.name);
    expect(names("fisher-hut")).toEqual(["timber-window-0", "timber-window-1"]);
    expect(names("fisher-loft")).toEqual(["round-window-0"]);
  });
  it("gives the farmstead a round window in the bedroom, the living room and the shop", () => {
    const wins = windowBuiltins(roomsOf("forest-farmstead")!.plan);
    expect(wins.map((w) => [w.name, w.x, w.foot])).toEqual([
      ["round-window-0", 3, 2],
      ["round-window-0", 14, 3],
      ["round-window-0", 9, 11],
    ]);
  });
});
