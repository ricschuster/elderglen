import { describe, expect, it } from "vitest";
import { SEASONS } from "../src/core/calendar";
import { sceneryIn, type SceneryName } from "../src/core/scenery";
import { weddingDress } from "../src/core/weddingdress";
import { readFileSync } from "node:fs";
import { HEART_EVENTS, LINES, PLAYER, type Cmd } from "../src/core/heartevents";
import { weddingEvent, WEDDING_SPOTS } from "../src/core/courtship";
import { areaRect, markTile, pathTiles, stageNames } from "../src/core/map";
import { inArea, placesAt } from "../src/core/eventrun";
import { presenceOverlaps } from "../src/core/heartevents";
import { resolvePlace } from "../src/core/villagers";
import { mapFiles, maps } from "../src/content/maps";
import stages from "../src/content/heart-event-stages.json";
import villagers from "../src/content/villagers.json";

/**
 * Build step 1 of note 62 ("Stage, motion, trigger and replay"): every mark and path a heart
 * event scene names must exist on the event's own map, and each must sit on a walkable tile.
 * Scenes name the map's own marks and paths directly (build step 2); `heart-event-stages.json`
 * only says which map each place plays on. The wedding scene is built from the id, so it is
 * checked here too.
 */
const table = stages.places as Record<string, { map: string; area: string }>;
const PLACES = villagers.places as Record<string, { interior?: string }>;
const AREAS = villagers.areas as Record<string, { map: string | null }>;

const mapOfPlace = (place: string): string | undefined =>
  PLACES[place]?.interior ?? AREAS[place.split(":")[0]!]?.map ?? undefined;

/** The prop kinds, read from the source: the module itself needs Phaser. */
const PROP_KINDS = new Set(
  [
    ...readFileSync("src/scenes/story-props.ts", "utf8")
      .split("export const PROP_KINDS")[1]!
      .matchAll(/^ {2}"?([a-z-]+)"?: (?:\{|hat\(|jar\()/gm),
  ].map((m) => m[1]!),
);

const isPerson = (id: string): boolean =>
  id === PLAYER || villagers.villagers.some((v) => v.id === id);

describe("heart event stage marks and paths", () => {
  it("every event place has a table row on the right map", () => {
    for (const e of HEART_EVENTS) {
      const row = table[e.place];
      expect(row, `${e.id}: no stage row for ${e.place}`).toBeDefined();
      expect(row!.map, e.place).toBe(mapOfPlace(e.place));
      expect(mapFiles[row!.map], row!.map).toBeDefined();
    }
  });

  it("every mark and path a scene names exists on its map", () => {
    const bad: string[] = [];
    const wedding = weddingEvent("alder", [
      "aldreth",
      "barnaby",
      "bramwell",
      "cordelia",
    ]);
    for (const e of [...HEART_EVENTS, wedding]) {
      const row = table[e.place]!;
      const json = mapFiles[row.map]!;
      for (const c of e.scene as Cmd[]) {
        if (c.cmd === "place" && !markTile(json, c.mark))
          bad.push(`${e.id}: place mark "${c.mark}" on ${row.map}`);
        if (c.cmd === "walk" && !pathTiles(json, c.path))
          bad.push(`${e.id}: walk path "${c.path}" on ${row.map}`);
        if (c.cmd === "pan" && !isPerson(c.to) && !markTile(json, c.to))
          bad.push(`${e.id}: pan target "${c.to}" on ${row.map}`);
      }
    }
    expect(bad).toEqual([]);
  });

  it("each event place has at least 4 marks and 2 paths", () => {
    // No upper limit: finished scenes add marks and paths named by tile (note 145).
    for (const [place, row] of Object.entries(table)) {
      const names = stageNames(mapFiles[row.map]!);
      const pre = PLACES[place]?.interior
        ? ""
        : place.split(":")[1]!.replace(/-/g, "_") + "_";
      const marks = names.marks.filter((n) => n.startsWith(pre));
      const paths = names.paths.filter((n) => n.startsWith(pre));
      if (pre) {
        expect(marks.length, place).toBeGreaterThanOrEqual(4);
        expect(paths.length, place).toBeGreaterThanOrEqual(2);
      } else {
        expect(names.marks.length, place).toBeGreaterThanOrEqual(4);
        expect(names.paths.length, place).toBeGreaterThanOrEqual(2);
      }
    }
  });

  it("marks and path waypoints are walkable and joined", () => {
    const bad: string[] = [];
    for (const id of new Set(Object.values(table).map((r) => r.map))) {
      const json = mapFiles[id]!;
      // The bridge scene's marks stand on the deck, open once the bridge is whole.
      const map = maps.getWith(id, new Set(["bridge-whole"]), 0);
      const { marks, paths } = stageNames(json);
      const ok = (t: { x: number; y: number }) =>
        !map.isBlocked(t.x, t.y) &&
        // The deck lies over the river.
        (!map.isWater(t.x, t.y) ||
          (id === "hearthwell" && t.x >= 109 && t.y >= 61 && t.y <= 63)) &&
        !map.trees.some((r) => r.stage > 1 && r.x === t.x && r.y === t.y) &&
        !map.rocks.some((r) => r.x === t.x && r.y === t.y);
      for (const n of marks) {
        // A stepping stone the scene lays in the river: hopped onto, never walked (note 145).
        if (n.includes("_stone_")) continue;
        const t = markTile(json, n)!;
        if (!ok(t))
          bad.push(`${id}: mark ${n} at ${t.x},${t.y} is not walkable`);
      }
      for (const n of paths) {
        const pts = pathTiles(json, n)!;
        if (pts.length < 2) bad.push(`${id}: path ${n} has no waypoints`);
        const open = map.reachable(pts[0]!);
        for (const t of pts)
          if (!ok(t) || !open.has(`${t.x},${t.y}`))
            bad.push(
              `${id}: path ${n} waypoint ${t.x},${t.y} is not reachable`,
            );
      }
    }
    expect(bad).toEqual([]);
  });
});

/** Build step 3 of note 62 (point 6): the trigger is entering an area or a building. */
describe("heart event areas", () => {
  const areaOf = (place: string) => {
    const row = table[place]!;
    return row.area === "interior"
      ? undefined
      : areaRect(mapFiles[row.map]!, row.area);
  };

  it("every event place has an area: a zone on its map, or the whole interior", () => {
    for (const e of HEART_EVENTS) {
      const row = table[e.place]!;
      expect(row.area, e.place).toBeTruthy();
      if (row.area !== "interior") {
        expect(row.area, e.place).toBe(e.place);
        expect(areaOf(e.place), `${e.place} zone`).toBeDefined();
      }
    }
  });

  it("an interior area is only used for an interior map", () => {
    for (const [place, row] of Object.entries(table)) {
      const sharing = Object.entries(table).filter(
        ([, r]) => r.map === row.map,
      );
      if (row.area === "interior") {
        expect(sharing.length, `${place} shares ${row.map}`).toBe(1);
        expect(PLACES[place]?.interior ?? "mine", place).toBeTruthy();
      } else expect(areaOf(place), place).toBeDefined();
    }
  });

  it("the area contains the place's marks and paths", () => {
    const bad: string[] = [];
    for (const [place, row] of Object.entries(table)) {
      if (row.area === "interior") continue;
      const json = mapFiles[row.map]!;
      const pre = place.split(":")[1]!.replace(/-/g, "_") + "_";
      const { marks, paths } = stageNames(json);
      const tiles = [
        ...marks
          .filter((n) => n.startsWith(pre) && !n.includes("_stone_"))
          .map((n) => markTile(json, n)!),
        ...paths
          .filter((n) => n.startsWith(pre))
          .flatMap((n) => pathTiles(json, n)!),
      ];
      for (const t of tiles)
        if (!inArea(place, row.map, t.x, t.y))
          bad.push(`${place}: ${t.x},${t.y} is outside its area`);
    }
    expect(bad).toEqual([]);
  });

  it("the person's usual spot is inside the area, and the route holds them there in the window", () => {
    for (const e of HEART_EVENTS) {
      const row = table[e.place]!;
      // An interior's whole map is the area; its place tile is the door outside.
      if (row.area === "interior") continue;
      const spot = resolvePlace(e.place)!;
      expect(spot.map, e.id).toBe(row.map);
      expect(inArea(e.place, row.map, spot.x, spot.y), e.id).toBe(true);
      expect(placesAt(row.map, spot.x, spot.y), e.id).toContain(e.place);
      expect(presenceOverlaps(e), e.id).toBe(true);
    }
  });

  it("one scene in each kind of place is blocked with walk, face and pose (#1002)", () => {
    // An interior (store), the green and a path; the rest is blocked in M3d (#950).
    const blocked = ["odette-store-2", "pim-green-2", "aurelle-river-path-2"];
    for (const id of blocked) {
      const e = HEART_EVENTS.find((x) => x.id === id)!;
      expect(e, id).toBeDefined();
      const cmds = new Set<string>((e.scene as Cmd[]).map((c) => c.cmd));
      for (const c of ["walk", "face", "pose"])
        expect(cmds.has(c), `${id} ${c}`).toBe(true);
      // The walker starts from a placed mark, and the path is on the map (the test above).
      for (const c of e.scene as Cmd[]) {
        if (c.cmd === "walk")
          expect(
            pathTiles(mapFiles[table[e.place]!.map]!, c.path),
          ).toBeDefined();
      }
    }
  });
});

/**
 * Finished scenes (note 145): play every answer and walk each person tile by tile the way
 * `HeartEventScene` does, so nobody goes through a wall or a table or ends on somebody else.
 */
describe("finished heart event scenes", () => {
  const lines = (e: (typeof HEART_EVENTS)[number]): string[] =>
    e.scene.flatMap((c) =>
      c.cmd === "say"
        ? [LINES[c.line]!]
        : c.cmd === "choose"
          ? c.answers.map((a) => LINES[a.line]!)
          : [],
    );
  const finished = HEART_EVENTS.filter(
    (e) => !lines(e).some((l) => l.startsWith("PLACEHOLDER")),
  );

  it("nobody walks through a thing or stands on somebody", () => {
    const bad: string[] = [];
    for (const e of finished) {
      const id = table[e.place]!.map;
      const json = mapFiles[id]!;
      const map = maps.get(id);
      const solid = (x: number, y: number): boolean =>
        map.isBlocked(x, y) ||
        map.isWater(x, y) ||
        map.trees.some((r) => r.stage > 1 && r.x === x && r.y === y) ||
        map.rocks.some((r) => r.x === x && r.y === y);
      const at = new Map<string, { x: number; y: number }>();
      const props = new Set<string>();
      const run = (c: Cmd): void => {
        if (c.cmd === "together") {
          c.cmds.forEach(run);
          return;
        }
        if (c.cmd === "put") {
          props.add(c.prop);
          if (!PROP_KINDS.has(c.kind)) bad.push(`${e.id}: prop ${c.kind}`);
          if (c.at && !markTile(json, c.at)) bad.push(`${e.id}: at ${c.at}`);
        }
        if (
          (c.cmd === "carry" ||
            c.cmd === "move" ||
            c.cmd === "remove" ||
            c.cmd === "anim") &&
          !props.has(c.prop)
        )
          bad.push(`${e.id}: ${c.cmd} of ${c.prop} before it is put down`);
        if (c.cmd === "remove") props.delete(c.prop);
        if (c.cmd === "place") at.set(c.who, { ...markTile(json, c.mark)! });
        if (c.cmd === "hop") at.set(c.who, { ...markTile(json, c.to)! });
        if (c.cmd !== "walk") return;
        const p = at.get(c.who);
        const goals = pathTiles(json, c.path);
        if (!p || !goals) {
          bad.push(`${e.id}: walk ${c.who} ${c.path}`);
          return;
        }
        for (const g of goals)
          while (p.x !== g.x || p.y !== g.y) {
            const dx = g.x - p.x;
            const dy = g.y - p.y;
            if (Math.abs(dx) >= Math.abs(dy)) p.x += Math.sign(dx);
            else p.y += Math.sign(dy);
            if (solid(p.x, p.y))
              bad.push(`${e.id}: ${c.who} walks into ${p.x},${p.y}`);
          }
      };
      const rest = (i: number): void => {
        const spots = [...at.values()].map((t) => `${t.x},${t.y}`);
        if (new Set(spots).size < spots.length)
          bad.push(`${e.id}: two on one tile after #${i}`);
      };
      const labels = new Map<string, number>();
      e.scene.forEach((c, i) => {
        if (c.cmd === "label") labels.set(c.name, i);
      });
      for (const answer of [0, 1]) {
        at.clear();
        props.clear();
        for (let i = 0; i < e.scene.length; i++) {
          const c = e.scene[i]!;
          if (c.cmd === "end") break;
          if (c.cmd === "jump") i = labels.get(c.to)!;
          else if (c.cmd === "choose") i = labels.get(c.answers[answer]!.goto)!;
          else {
            run(c);
            if (c.cmd === "walk" || c.cmd === "hop" || c.cmd === "together")
              rest(i);
          }
        }
      }
    }
    expect(bad).toEqual([]);
  });

  it("somebody walks, and no line is too long for the talk box", () => {
    for (const e of finished) {
      expect(
        e.scene.some((c) => c.cmd === "walk"),
        e.id,
      ).toBe(true);
      for (const l of lines(e)) expect(l.length, l).toBeLessThanOrEqual(200);
    }
  });
});

/** Note 143 D8: the village on the green at a wedding. */
describe("wedding guests", () => {
  const json = mapFiles.hearthwell!;
  const map = maps.get("hearthwell");
  const standing = (spouse: string, exes: string[] = []) =>
    weddingEvent(spouse, exes).scene.flatMap((c) =>
      c.cmd === "place" ? [{ who: c.who, ...markTile(json, c.mark)! }] : [],
    );

  it("has a spot for every villager", () => {
    expect(Object.keys(WEDDING_SPOTS).sort()).toEqual(
      villagers.villagers.map((v) => v.id).sort(),
    );
  });

  it("places everybody once, on free ground, with the aisle clear", () => {
    for (const exes of [
      [],
      ["bramwell"],
      ["bramwell", "maren"],
      ["bramwell", "maren", "marl", "rushie"],
    ]) {
      const all = standing("alder", exes);
      expect(all.map((p) => p.who).sort()).toEqual(
        [PLAYER, ...villagers.villagers.map((v) => v.id)].sort(),
      );
      const tiles = all.map((p) => `${p.x},${p.y}`);
      expect(new Set(tiles).size).toBe(tiles.length);
      for (const p of all) {
        expect(map.isBlocked(p.x, p.y) || map.isWater(p.x, p.y), p.who).toBe(
          false,
        );
        if (p.who !== PLAYER && p.who !== "alder")
          expect(Math.abs(p.y - 90), p.who).toBeGreaterThanOrEqual(2);
        // Two tiles tall: nobody stands right in front of or behind another.
        expect(
          all.some((q) => q.x === p.x && q.y === p.y + 1),
          p.who,
        ).toBe(false);
      }
    }
  });

  it("dresses the green in every season without standing on anybody", () => {
    const stood = new Set(standing("alder").map((p) => `${p.x},${p.y}`));
    for (const season of SEASONS) {
      const dress = weddingDress(season);
      expect(dress.some((m) => m.art === "wedding-arch")).toBe(true);
      for (const m of dress) {
        const art = m.art as SceneryName;
        expect(sceneryIn(art, season), `${art} ${season}`).toBe(art);
        // Cuthbert stands under the arch, and the pair at the ends of the cloth.
        if (art === "wedding-arch" || art === "wedding-runner") continue;
        expect(stood.has(`${m.x},${m.y}`), `${m.x},${m.y}`).toBe(false);
        expect(map.isWater(m.x, m.y)).toBe(false);
      }
    }
  });
});
