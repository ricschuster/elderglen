import { describe, expect, it } from "vitest";
import { rankWays } from "../src/core/ways";

const ways = [
  { map: "hearthwell", dx: 15, dy: 0 },
  { map: "forest", dx: -18, dy: -13 },
  { map: "delta", dx: -18, dy: 47 },
];
const order = (x: number, y: number) =>
  rankWays(ways, { x, y }).map((w) => w.map);

describe("which way out the player takes (note 147 W3)", () => {
  it("is the nearest while the player stands", () => {
    expect(order(0, 0)).toEqual(["hearthwell", "forest", "delta"]);
  });

  it("is the one walked towards, though another is nearer", () => {
    expect(order(-1, 0)[0]).toBe("forest");
    expect(order(-0.7, -0.7)[0]).toBe("forest");
    expect(order(1, 0)[0]).toBe("hearthwell");
  });
});
