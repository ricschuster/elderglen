import { describe, expect, it } from "vitest";
import {
  boxTiming,
  gains,
  messageKind,
  NewsLog,
  NEWS_MAX,
  NEWS_MS,
} from "../src/core/messages";

describe("message kinds (note 146 G7)", () => {
  it("is news unless said otherwise or the refusal needs explaining", () => {
    expect(messageKind({})).toBe("news");
    expect(messageKind({ kind: "box" })).toBe("box");
    expect(messageKind({ refusal: "needs a better axe" })).toBe("box");
    expect(messageKind({ refusal: "not hungry" })).toBe("news");
  });

  it("holds the box back while busy or swinging", () => {
    const free = { busy: false, swinging: false, activity: false };
    expect(boxTiming(free)).toBe("open");
    expect(boxTiming({ ...free, busy: true })).toBe("wait");
    expect(boxTiming({ ...free, swinging: true })).toBe("wait");
    expect(boxTiming({ ...free, activity: true })).toBe("news");
  });
});

describe("news lines", () => {
  const texts = (log: NewsLog) => log.lines.map((l) => l.text);

  it("keeps the newest few, newest last, and lets them fade out", () => {
    const log = new NewsLog();
    for (let i = 0; i <= NEWS_MAX; i++) log.post(`line ${i}`);
    expect(texts(log)).toEqual(["line 1", "line 2", "line 3", "line 4"]);
    log.tick(NEWS_MS);
    expect(log.lines).toEqual([]);
  });

  it("raises the count of the same item", () => {
    const log = new NewsLog();
    log.gain("wood", "Wood", 1);
    log.post("A ladder is revealed!");
    log.gain("wood", "Wood", 2);
    expect(texts(log)).toEqual(["A ladder is revealed!", "+3 Wood"]);
  });

  it("does not stack a repeated or extended line", () => {
    const log = new NewsLog();
    log.post("Too tired.");
    log.post("Too tired.");
    log.post("Too tired. Go home.");
    expect(texts(log)).toEqual(["Too tired. Go home."]);
  });

  it("finds what the pack gained", () => {
    const before = new Map([
      ["wood", 2],
      ["stone", 5],
    ]);
    const after = new Map([
      ["wood", 4],
      ["stone", 1],
      ["sap", 1],
    ]);
    expect(gains(before, after)).toEqual([
      ["wood", 2],
      ["sap", 1],
    ]);
  });
});
