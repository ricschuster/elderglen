import { readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";
import { describe, expect, it } from "vitest";

const SRC = join(__dirname, "../src");
const MARK = "PLACEHOLDER TEXT";

describe("placeholder text", () => {
  it("is nowhere in the data or the code", () => {
    const files = readdirSync(SRC, { recursive: true, withFileTypes: true })
      .filter((f) => f.isFile() && /\.(json|ts)$/.test(f.name))
      .map((f) => relative(SRC, join(f.parentPath, f.name)));
    expect(files.length).toBeGreaterThan(100);
    const marked = files.filter((f) =>
      readFileSync(join(SRC, f), "utf8").includes(MARK),
    );
    expect(marked).toEqual([]);
  });
});
