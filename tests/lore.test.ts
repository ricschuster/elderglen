import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { maps } from "../src/content/maps";
import { digSpot } from "../src/core/artifacts";
import {
  findPage,
  INSCRIPTIONS,
  LORE_PAGES,
  markRead,
  PAGE_SHELF,
  PAGE_TOTAL,
  pagesFound,
  shelfRows,
  spans,
} from "../src/core/lore";
import { floorLayout, floorMapJson } from "../src/core/mines";
import { FarmMap } from "../src/core/map";
import { deserialize, newGame, serialize } from "../src/core/save";

const never = () => 0.999;
const always = () => 0;

describe("found pages (note 144)", () => {
  it("come in order, one a day, and stop at twenty", () => {
    const g = newGame();
    for (let i = 0; i < PAGE_TOTAL; i++) {
      g.day.clock.day = i + 1;
      expect(findPage(g, "rock", always)).toBe(LORE_PAGES[i]!.id);
      expect(findPage(g, "chest", always)).toBeUndefined();
    }
    g.day.clock.day = 100;
    expect(findPage(g, "dig", always)).toBeUndefined();
    expect(pagesFound(g)).toBe(PAGE_TOTAL);
  });

  it("makes the dig certain after seven days without one, and only the dig", () => {
    const g = newGame();
    g.day.clock.day = 7;
    expect(findPage(g, "dig", never)).toBeUndefined();
    g.day.clock.day = 8;
    expect(findPage(g, "rock", never)).toBeUndefined();
    expect(findPage(g, "dig", never)).toBe("page-01");
    g.day.clock.day = 14;
    expect(findPage(g, "dig", never)).toBeUndefined();
    g.day.clock.day = 15;
    expect(findPage(g, "dig", never)).toBe("page-02");
  });

  it("is checked before the artifact table on a dug spot", () => {
    const g = newGame();
    g.day.clock.day = 8;
    g.spots.add(5, 5);
    expect(digSpot(g, "forest", 5, 5, never)).toEqual({
      ok: true,
      page: "page-01",
    });
  });

  it("saves the count and the read marks; an old save has none", () => {
    const g = newGame();
    const old = serialize(g);
    expect(old).not.toContain('"lore"');
    expect(pagesFound(deserialize(old)!)).toBe(0);
    g.day.clock.day = 2;
    findPage(g, "chest", always);
    markRead(g, "page-01");
    markRead(g, "page-05");
    const back = deserialize(serialize(g))!;
    expect(back.lore).toEqual({ found: 1, day: 2 });
    expect(shelfRows(back)[0]).toMatchObject({ unread: false });
    expect(shelfRows(back)[1]!.title).toBeUndefined();
    expect(Object.values(back.loreReadBy!)).toEqual([["page-01"]]);
  });

  it("holds every page and inscription of the texts note, word for word", () => {
    const flat = (s: string) =>
      s.replace(/^>\s?/gm, "").replace(/\s+/g, " ").trim();
    const note = flat(
      readFileSync("docs/design/144_ring1_lore_texts.md", "utf8"),
    );
    expect(LORE_PAGES).toHaveLength(20);
    for (const p of LORE_PAGES) {
      for (const part of p.text.split("\n")) expect(note).toContain(flat(part));
      expect(note).toContain(p.title);
      expect(note).toContain(p.byline);
    }
    expect(INSCRIPTIONS).toHaveLength(14);
    for (const c of INSCRIPTIONS) expect(note).toContain(`| ${c.words} |`);
  });

  it("marks italics and the gap", () => {
    expect(spans("**[scraped away]** _The knife_ cut")).toEqual([
      { text: "[scraped away]", italic: false, gap: true },
      { text: " ", italic: false, gap: false },
      { text: "The knife", italic: true, gap: false },
      { text: " cut", italic: false, gap: false },
    ]);
  });
});

describe("inscriptions and the shelf stand where they can be read", () => {
  const spots = [
    ...INSCRIPTIONS,
    { id: "page-shelf", ...PAGE_SHELF, words: "" },
  ];
  for (const c of spots)
    it(c.id, () => {
      // The mine's last hall is built from the day, so look at several days.
      const readings = c.map.startsWith("mine-")
        ? [1, 2, 3, 50, 111].map((day) =>
            FarmMap.fromTiled(floorMapJson(floorLayout(120, day))),
          )
        : [
            maps.getWith(c.map, new Set()),
            maps.getWith(c.map, new Set(["bridge-mended"])),
          ];
      for (const map of readings) {
        expect(map.isBlocked(c.x, c.y)).toBe(true);
        expect(map.serviceAt(c.x, c.y)).toBeUndefined();
        const reach = new Set(
          map.entries.flatMap((e) => [...map.reachable(e)]),
        );
        const front = [
          [0, 1],
          [0, -1],
          [1, 0],
          [-1, 0],
        ].some(([dx, dy]) => reach.has(`${c.x + dx!},${c.y + dy!}`));
        expect(front).toBe(true);
      }
    });
});
