import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import sheet from "../art/portraits/portraits.json";
import data from "../src/content/portraits.json";
import looks from "../src/content/villager-looks.json";
import {
  drawnCrop,
  headCrop,
  headTop,
  PORTRAIT_CROP,
  portraitKey,
  portraitOrigin,
  portraitPicture,
  portraitScale,
} from "../src/core/portrait";

describe("portrait maths", () => {
  it("uses whole-number scales", () => {
    expect(portraitScale(48)).toBe(3);
    expect(portraitScale(88)).toBe(5);
    expect(portraitScale(5)).toBe(1);
  });
  it("centres the crop in the box", () => {
    const o = portraitOrigin(100, 50, 48);
    expect(o.scale).toBe(3);
    expect(o.x + PORTRAIT_CROP.x * 3).toBe(100);
    expect(o.y + PORTRAIT_CROP.y * 3).toBe(50);
  });
});

describe("portrait crop per height", () => {
  const frame = (top: number): Uint8ClampedArray => {
    const data = new Uint8ClampedArray(16 * 36 * 4);
    for (let y = top; y < 34; y++) data[(y * 16 + 7) * 4 + 3] = 255;
    return data;
  };
  it("finds the top of the head", () => {
    for (const top of [2, 8, 14]) expect(headTop(frame(top), 16)).toBe(top);
  });
  it("shows head and shoulders with room for hair", () => {
    expect(headCrop(14, 48)).toEqual({ x: 0, y: 11, w: 16, h: 16 });
    expect(headCrop(0, 48).y).toBe(0);
    expect(headCrop(35, 48).y).toBe(20);
  });
  it("shows the face alone in a small well", () => {
    expect(headCrop(6, 24)).toEqual({ x: 2, y: 7, w: 12, h: 12 });
  });
});

describe("drawn portraits", () => {
  // The wells of the 144, 120, 112, 80, 64 and 40 unit boxes, inside their frames.
  const wells = [
    { inner: 112, size: 56, scale: 2 },
    { inner: 128, size: 64, scale: 2 },
    { inner: 88, size: 44, scale: 2 },
    { inner: 80, size: 40, scale: 2 },
    { inner: 48, size: 48, scale: 1 },
    { inner: 56, size: 56, scale: 1 },
    { inner: 32, size: 32, scale: 1 },
  ];
  it("fills every well at a whole-number scale, inside the picture", () => {
    for (const id of [...Object.keys(data.face), "nobody"])
      for (const { inner, size, scale } of wells) {
        const crop = drawnCrop(id, inner);
        expect([crop.w, crop.h]).toEqual([size, size]);
        expect(portraitScale(inner, crop)).toBe(scale);
        for (const v of [crop.x, crop.y]) {
          expect(v).toBeGreaterThanOrEqual(0);
          expect(v + size).toBeLessThanOrEqual(64);
        }
      }
  });
  it("shows the whole portrait where it fits", () => {
    expect(drawnCrop("odette", 64)).toEqual({ x: 0, y: 0, w: 64, h: 64 });
  });
  it("uses the drawn portrait when there is one, else the sprite", () => {
    const top = () => 14;
    expect(portraitPicture("odette", 48, true, top)).toEqual({
      drawn: true,
      crop: drawnCrop("odette", 48),
    });
    expect(portraitPicture("odette", 48, false, top)).toEqual({
      drawn: false,
      crop: headCrop(14, 48),
    });
  });

  const dir = join(__dirname, "..", "art-source", "portraits");
  const ids = readdirSync(dir)
    .filter((f) => f.endsWith(".png"))
    .map((f) => f.slice(0, -4))
    .sort();
  it("every portrait on disk is a cast member's, 64 by 64 and exported", () => {
    const cast = Object.keys(looks.looks);
    expect(ids.filter((id) => !cast.includes(id))).toEqual([]);
    for (const id of ids) {
      const png = readFileSync(join(dir, `${id}.png`));
      expect([id, png.readUInt32BE(16), png.readUInt32BE(20)]).toEqual([
        id,
        64,
        64,
      ]);
    }
    expect([...sheet.names].sort()).toEqual(ids.map(portraitKey));
    expect(sheet.cell).toEqual([64, 64]);
  });
  it("every face in the data has a portrait", () => {
    expect(Object.keys(data.face).filter((id) => !ids.includes(id))).toEqual(
      [],
    );
  });
});
