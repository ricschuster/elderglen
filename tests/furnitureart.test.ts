import { describe, expect, it } from "vitest";
import { furnitureFrame } from "../src/core/furnitureart";

const has = (...keys: string[]) => {
  const s = new Set(keys);
  return (k: string) => s.has(k);
};

describe("furnitureFrame", () => {
  it("uses the picture of the turn", () => {
    expect(furnitureFrame("chair", 1, has("chair-0", "chair-1"))).toEqual({
      key: "chair-1",
      flipX: false,
      lit: false,
    });
  });
  it("mirrors turn 1 for turn 3", () => {
    expect(furnitureFrame("chair", 3, has("chair-1"))).toEqual({
      key: "chair-1",
      flipX: true,
      lit: false,
    });
  });
  it("prefers turn 3's own picture", () => {
    expect(furnitureFrame("chair", 3, has("chair-1", "chair-3"))?.flipX).toBe(
      false,
    );
  });
  it("has no frame for a missing turn without a mirror", () => {
    expect(
      furnitureFrame("chair", 2, has("chair-0", "chair-1")),
    ).toBeUndefined();
    expect(furnitureFrame("chair", 0, has())).toBeUndefined();
  });
  it("takes the lit picture only when wanted and present", () => {
    const h = has("hearth-0", "hearth-0-lit");
    expect(furnitureFrame("hearth", 0, h, true)?.key).toBe("hearth-0-lit");
    expect(furnitureFrame("hearth", 0, h, false)?.key).toBe("hearth-0");
    expect(furnitureFrame("lamp", 0, has("lamp-0"), true)).toEqual({
      key: "lamp-0",
      flipX: false,
      lit: false,
    });
  });
});
