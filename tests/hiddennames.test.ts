import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { actorName } from "../src/core/eventrun";
import { shownNameOf } from "../src/core/villagers";

// Note 146 G15: the courier is "Lane" until the story names her (stage 4, ring 2, note 09).
const HIDDEN = /\bAldreth\b/;
/** Allowed: the roster's own `name`, and the debug menu's "Lane (Aldreth)". */
const ALLOWED = ['"name": "Aldreth"', "Lane (Aldreth)"];

const files = (dir: string): string[] =>
  readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? files(p) : [p];
  });

describe("the courier's hidden name", () => {
  it("is in no content text", () => {
    const found = files("src/content")
      .filter((p) => p.endsWith(".json"))
      .flatMap((p) =>
        readFileSync(p, "utf8")
          .split("\n")
          .filter((l) => HIDDEN.test(l) && !ALLOWED.some((a) => l.includes(a)))
          .map((l) => `${p}: ${l.trim()}`),
      );
    expect(found).toEqual([]);
  });

  it("is not what a name plate reads", () => {
    expect(shownNameOf("aldreth")).toBe("Lane");
    expect(actorName("aldreth")).toBe("Lane");
    expect(shownNameOf("nobody")).toBeUndefined();
  });
});
