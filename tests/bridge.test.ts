import { describe, expect, it, vi } from "vitest";
import { maps } from "../src/content/maps";
import { bridgeState, onFarBank } from "../src/core/bridge";
import { newGame } from "../src/core/save";
import { applyStatePatch } from "../src/core/statepatch";
import { holdsOf } from "../src/core/worldflags";

vi.mock("phaser", () => ({ default: {} }));

const deck: [number, number][] = [];
for (let y = 61; y <= 63; y++)
  for (let x = 109; x <= 118; x++) deck.push([x, y]);

describe("Hearthwell's east bridge", () => {
  it.each([
    ["broken", []],
    ["mended", ["hall-scene-last-seat"]],
    ["whole", ["hall-scene-last-seat", "bridge-scene"]],
  ] as const)("is %s after %j", (state, played) => {
    const g = newGame();
    g.story.played = [...played];
    expect(bridgeState(g)).toBe(state);
    const map = maps.getWith("hearthwell", holdsOf(g), 0);
    for (const [x, y] of deck)
      expect(map.isBlocked(x, y), `${x},${y}`).toBe(state !== "whole");
    // The stone with the carving stays on the bank, readable in every state.
    expect(map.isBlocked(108, 60)).toBe(false);
  });

  it("speaks of the road only on the far bank", () => {
    expect(onFarBank("hearthwell", 119)).toBe(true);
    expect(onFarBank("hearthwell", 118)).toBe(false);
    expect(onFarBank("forest", 119)).toBe(false);
  });

  it("is mended and opened by a stage patch", () => {
    const g = newGame();
    const r = applyStatePatch(g, { storyPlayed: ["hall-scene-last-seat"] });
    expect(r.problems).toEqual([]);
    expect(bridgeState(g)).toBe("mended");
  });
});
