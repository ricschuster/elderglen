import { describe, expect, it } from "vitest";
import { defaultBindings } from "../src/core/bindings";
import { partsFor, SCHEME_IDS } from "../src/core/controlschemes";
import {
  controlLines,
  learn,
  LESSONS,
  lessonLine,
  nextLesson,
  type LessonId,
} from "../src/core/lessons";
import { deserialize, newGame, serialize } from "../src/core/save";

const all = { tool: true, thing: true };

describe("first lessons", () => {
  it("shows one at a time, and skips one that is no use yet", () => {
    expect(nextLesson([], all)).toBe("walk");
    expect(nextLesson(["walk", "choose"], { tool: false, thing: false })).toBe(
      "journal",
    );
    expect(nextLesson(["walk", "choose"], all)).toBe("use");
    expect(nextLesson([...LESSONS], all)).toBeUndefined();
  });

  it("shows the row of plants only when there is one to water", () => {
    const known: LessonId[] = ["walk", "choose", "use", "act"];
    expect(nextLesson(known, all)).toBe("journal");
    expect(nextLesson(known, { ...all, row: true })).toBe("row");
  });

  it("counts what is done unprompted, once", () => {
    const g: { lessons: LessonId[] } = { lessons: [] };
    expect(learn(g, "menu")).toBe(true);
    expect(learn(g, "menu")).toBe(false);
    expect(g.lessons).toEqual(["menu"]);
  });

  it("is kept in the save, and an old save gets none", () => {
    const g = newGame();
    expect(deserialize(serialize(g))!.lessons).toBeUndefined();
    expect(learn(g, "walk")).toBe(false);
    expect(nextLesson(g.lessons, all)).toBeUndefined();
    g.lessons = ["walk"];
    expect(deserialize(serialize(g))!.lessons).toEqual(["walk"]);
  });

  it("speaks in the player's own keys", () => {
    const bindings = { ...defaultBindings(), action: "KeyP" };
    expect(lessonLine("act", { touch: false, bindings })).toContain("Press P");
    expect(controlLines({ touch: false, bindings }).join("\n")).toContain(
      "Action: P",
    );
  });

  it("has a short line with no key names for every touch scheme", () => {
    for (const id of SCHEME_IDS)
      for (const lesson of LESSONS) {
        const line = lessonLine(lesson, {
          touch: true,
          parts: partsFor(id, false),
        });
        expect(line.length).toBeGreaterThan(0);
        expect(line.length).toBeLessThanOrEqual(45);
        expect(line).not.toMatch(/Press|click/);
      }
  });
});
