import { readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";
import { describe, expect, it } from "vitest";

const SRC = join(__dirname, "../src");
const MARK = "PLACEHOLDER TEXT";

/**
 * Heart event files whose people are not written yet (note 145). Take a name out as soon as
 * their scenes are finished. When the list is empty, the note in `_shared.json` loses its
 * mention of the mark, `_shared` goes too, and nothing in the game is exempt.
 */
const UNWRITTEN = [
  "_shared",
  "aldreth",
  "barnaby",
  "cordelia",
  "cuthbert",
  "hester",
  "linnet",
  "rushie",
  "thalwen",
  "thistle",
  "toby",
  "walter",
  "wren",
].map((who) => join("content", "heart-events", `${who}.json`));

describe("placeholder text", () => {
  it("is nowhere in the data or the code but the unwritten heart events", () => {
    const files = readdirSync(SRC, { recursive: true, withFileTypes: true })
      .filter((f) => f.isFile() && /\.(json|ts)$/.test(f.name))
      .map((f) => relative(SRC, join(f.parentPath, f.name)));
    expect(files.length).toBeGreaterThan(100);
    const marked = files.filter(
      (f) =>
        !UNWRITTEN.includes(f) &&
        readFileSync(join(SRC, f), "utf8").includes(MARK),
    );
    expect(marked).toEqual([]);
  });
});
