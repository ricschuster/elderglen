import { describe, expect, it } from "vitest";
import { CROWN, windDir, WindField } from "../src/core/ambient";
import {
  DRIFT,
  driftKind,
  newPiece,
  pieceAt,
  pieceCount,
} from "../src/core/drift";
import { forecastLine } from "../src/core/roadnews";
import { seeded } from "../src/core/rng";
import { isFairDry, rollWeather, WINDY_CHANCE } from "../src/core/weather";

const view = { x: 320, y: 160, width: 640, height: 360 };

describe("windy weather (note 166)", () => {
  it("is the top of the one roll, in spring and fall only", () => {
    expect(rollWeather("spring", 5, () => 0.9)).toBe("windy");
    expect(rollWeather("spring", 5, () => 0.85)).toBe("sunny");
    expect(rollWeather("fall", 5, () => 0.81)).toBe("windy");
    expect(rollWeather("summer", 5, () => 0.999)).toBe("sunny");
    expect(rollWeather("winter", 5, () => 0.999)).toBe("sunny");
    expect(rollWeather("fall", 1, () => 0.999)).toBe("sunny");
  });

  it("draws as often as before, so rain keeps its days", () => {
    let draws = 0;
    rollWeather("fall", 5, () => (draws++, 0.99));
    expect(draws).toBe(1);
  });

  it("is about one day in eight in spring and one in five in fall", () => {
    for (const season of ["spring", "fall"] as const) {
      const random = seeded(7);
      let n = 0;
      for (let i = 0; i < 4000; i++)
        if (rollWeather(season, 5, random) === "windy") n++;
      expect(n / 4000).toBeCloseTo(WINDY_CHANCE[season], 1);
    }
  });

  it("is a fair dry day", () => {
    expect(isFairDry("windy")).toBe(true);
    expect(isFairDry("sunny")).toBe(true);
    expect(isFairDry("snowy")).toBe(false);
  });

  it("is told for spring and for fall", () => {
    // Day 2 is in spring, day 58 in fall.
    expect(forecastLine(2, "windy")).toContain("petals");
    expect(forecastLine(58, "windy")).toContain("leaves");
  });
});

describe("the wind on a windy day", () => {
  const trees = Array.from({ length: 12 }, (_, i) => [
    40 + i * 70,
    60 + i * 30,
  ]);
  const leans = (wind: WindField, weather: string) => {
    const out = [];
    for (let t = 0; t < 120_000; t += 250)
      for (const [x, y] of trees) out.push(wind.crown(t, x!, y!, weather));
    return out;
  };

  it("leaves the other weathers as they were", () => {
    for (const weather of ["sunny", "rainy", "stormy", "snowy"]) {
      const changed = new WindField(3, 960, 640);
      changed.setDay("windy", 4);
      changed.setDay(weather, 4);
      expect(leans(changed, weather)).toEqual(
        leans(new WindField(3, 960, 640), weather),
      );
      expect(changed.cycle).toBe(new WindField(3, 960, 640).cycle);
    }
  });

  it("gusts more often, and everything goes the day's one way", () => {
    for (const day of [2, 3, 4, 9, 30]) {
      const wind = new WindField(3, 960, 640);
      const calm = wind.cycle;
      wind.setDay("windy", day);
      expect(wind.cycle).toBeLessThan(calm);
      for (let n = 0; n < 20; n++) expect(wind.gust(n).dir).toBe(windDir(day));
      for (const lean of leans(wind, "windy"))
        if (lean) expect(lean.dir).toBe(windDir(day));
    }
    expect(CROWN.windy).toEqual(CROWN.storm);
  });

  it("blows both ways over the days", () => {
    const ways = new Set(Array.from({ length: 30 }, (_, d) => windDir(d)));
    expect(ways.size).toBe(2);
  });
});

describe("petals and leaves", () => {
  it("fly only on a windy day in spring and fall", () => {
    expect(driftKind("windy", "spring")).toBe("petal");
    expect(driftKind("windy", "summer")).toBeUndefined();
    expect(driftKind("windy", "fall")).toBe("leaf");
    expect(driftKind("windy", "winter")).toBeUndefined();
    expect(driftKind("sunny", "spring")).toBeUndefined();
  });

  it("are a small pool", () => {
    expect(pieceCount(view)).toBeGreaterThan(20);
    expect(pieceCount(view)).toBeLessThanOrEqual(DRIFT.maxPieces);
  });

  it("go downwind in whole pixels, and some lie on the ground", () => {
    const day = 5;
    let lay = 0;
    let moved = 0;
    for (let i = 0; i < pieceCount(view); i++) {
      for (let t = 0; t < 8000; t += 100) {
        const a = pieceAt(i, t, view, day, undefined, newPiece());
        const b = pieceAt(i, t + 100, view, day, undefined, newPiece());
        expect(Number.isInteger(a.x) && Number.isInteger(a.y)).toBe(true);
        if (a.phase === "lie") lay++;
        const same = a.landX === b.landX && a.landY === b.landY;
        if (a.phase !== "fly" || b.phase !== "fly" || !same) continue;
        moved += (b.x - a.x) * windDir(day);
        expect((b.x - a.x) * windDir(day)).toBeGreaterThanOrEqual(0);
      }
    }
    expect(moved).toBeGreaterThan(0);
    expect(lay).toBeGreaterThan(0);
  });

  it("stay where they are in the world as the camera moves", () => {
    const moved = { ...view, x: view.x + 8 };
    let same = 0;
    const n = pieceCount(view);
    for (let i = 0; i < n; i++) {
      const a = pieceAt(i, 5000, view, 5, undefined, newPiece());
      const b = pieceAt(i, 5000, moved, 5, undefined, newPiece());
      if (a.x === b.x && a.y === b.y) same++;
    }
    expect(same / n).toBeGreaterThan(0.9);
  });

  it("speed on in a gust", () => {
    const calm = pieceAt(1, 500, view, 5, undefined, newPiece());
    const gust = pieceAt(1, 500, view, 5, () => windDir(5), newPiece());
    if (calm.phase === "fly")
      expect((gust.x - calm.x) * windDir(5)).toBeGreaterThan(0);
  });
});
