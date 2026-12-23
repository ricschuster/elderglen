import { describe, expect, it } from "vitest";
import voiceData from "../src/content/spouse-voices.json";
import {
  dailyLine,
  momentLine,
  voiceOf,
  type Moment,
} from "../src/core/spousevoice";
import { VILLAGERS } from "../src/core/villagers";

const CANDIDATES = VILLAGERS.filter((v) => v.candidate);
const dry = { rain: false, winter: false };
const TOLD: Moment[] = ["kiss", "jealousy", "perk"];

describe("spouse voices", () => {
  it.each(CANDIDATES.map((v) => v.id))(
    "%s has every line of their own",
    (id) => {
      const own = (voiceData.people as Record<string, object>)[id]!;
      expect(Object.keys(own).sort()).toEqual(
        Object.keys(voiceData.shared).sort(),
      );
    },
  );

  it("belongs only to people who can be married", () => {
    const ids = CANDIDATES.map((v) => v.id).sort();
    expect(Object.keys(voiceData.people).sort()).toEqual(ids);
  });

  it("falls back to the shared lines", () => {
    expect(voiceOf("nobody")).toEqual(voiceData.shared);
    expect(momentLine("nobody", "kiss", "Ann")).toBe("Ann kisses you.");
  });

  it("nobody says a line that somebody else says", () => {
    const all = [voiceData.shared, ...Object.values(voiceData.people)].flatMap(
      (v) => [
        ...v.lines.flatMap((t) => t.lines),
        ...v.rain,
        ...v.winter,
        ...Object.values(v).filter((x) => typeof x === "string"),
      ],
    );
    expect(new Set(all).size).toBe(all.length);
    // One page of the dialogue box, and no opening quote for its big first letter.
    for (const l of all) expect(l.length, l).toBeLessThanOrEqual(125);
    for (const l of all) expect(l).toMatch(/^[A-Z{]/);
    expect(all.join("")).not.toContain(String.fromCharCode(0x2014));
  });

  it("names the person when it tells about them, and not when they speak", () => {
    for (const { id, name } of CANDIDATES)
      for (const [key, text] of Object.entries(voiceOf(id)))
        if (typeof text === "string")
          expect(
            text.includes("{name}") && !text.includes(name),
            `${id} ${key}`,
          ).toBe(TOLD.includes(key as Moment));
  });

  it("picks by hearts, rain and winter, and moves on each day", () => {
    const v = voiceOf("korvi");
    const at = (hearts: number, when = dry) =>
      new Set(
        Array.from({ length: 12 }, (_, d) =>
          dailyLine("korvi", hearts, d, when),
        ),
      );
    expect(at(9)).toEqual(new Set(v.lines[0]!.lines));
    expect(at(10)).toEqual(new Set(v.lines[1]!.lines));
    expect(at(14)).toEqual(new Set(v.lines[2]!.lines));
    expect(at(14, { rain: true, winter: true })).toEqual(new Set(v.rain));
    expect(at(14, { rain: false, winter: true })).toEqual(
      new Set([...v.lines[2]!.lines, ...v.winter]),
    );
  });
});
