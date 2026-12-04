import { describe, expect, it } from "vitest";
import {
  glimpseKey,
  glimpseKeys,
  glimpseSheets,
  hasGlimpseArt,
  snowCoversGround,
} from "../src/core/artseason";

describe("glimpse art seasons (note 119 step 12.11)", () => {
  it("draws in all four seasons (note 120 package 2)", () => {
    expect(hasGlimpseArt("spring")).toBe(true);
    expect(hasGlimpseArt("summer")).toBe(true);
    expect(hasGlimpseArt("fall")).toBe(true);
    expect(hasGlimpseArt("winter")).toBe(true);
  });

  it("keeps spring keys as they are", () => {
    expect(glimpseKey("ground-grass-spring-full", "spring")).toBe(
      "ground-grass-spring-full",
    );
  });

  it("maps a spring key or prefix to the summer sheet's", () => {
    expect(glimpseKey("ground-grass-spring-full", "summer")).toBe(
      "ground-grass-summer-full",
    );
    expect(glimpseKey("ground-wet-lip-spring-", "summer")).toBe(
      "ground-wet-lip-summer-",
    );
    expect(glimpseKey("lily-spring-a", "summer")).toBe("lily-summer-a");
    expect(glimpseKey("woodpile-spring", "summer")).toBe("woodpile-summer");
    expect(glimpseKey("ground-grass-spring-full", "fall")).toBe(
      "ground-grass-fall-full",
    );
    expect(glimpseKey("tree-oak-grown-spring", "winter")).toBe(
      "tree-oak-grown-winter",
    );
  });

  it("maps only the first whole season word", () => {
    expect(glimpseKey("crop-spring-onion-x", "summer")).toBe(
      "crop-summer-onion-x",
    );
    expect(glimpseKey("springbok-a", "summer")).toBe("springbok-a");
    expect(glimpseKey("tile-grass", "summer")).toBe("tile-grass");
  });

  it("maps lists and records", () => {
    expect(glimpseKeys(["bird-spring-sit", "x"], "summer")).toEqual([
      "bird-spring-sit".replace("spring", "summer"),
      "x",
    ]);
    expect(
      glimpseSheets(
        { tilled: "ground-tilled-spring-", wet: "ground-wet-spring-" },
        "summer",
      ),
    ).toEqual({ tilled: "ground-tilled-summer-", wet: "ground-wet-summer-" });
  });

  it("lays snow over all the ground in winter only (note 120 ruling 4)", () => {
    expect(snowCoversGround("winter")).toBe(true);
    expect(snowCoversGround("spring")).toBe(false);
    expect(snowCoversGround("summer")).toBe(false);
    expect(snowCoversGround("fall")).toBe(false);
  });
});
