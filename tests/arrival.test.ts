import { describe, expect, it } from "vitest";
import { deserialize, newGame, serialize } from "../src/core/save";
import {
  ARRIVAL_SCENE,
  dueStoryScene,
  finishStory,
  STORY_LINES,
  validateStory,
} from "../src/core/storyscenes";
import { mapFiles, maps } from "../src/content/maps";
import { markTile, pathTiles } from "../src/core/map";

describe("Cuthbert's welcome (note 148)", () => {
  it("is owed only to a farmer made on the new game screen, on either farm", () => {
    const g = newGame();
    expect(dueStoryScene(g, "farm")).toBeUndefined();
    g.story.arrival = true;
    expect(dueStoryScene(g, "house")).toBeUndefined();
    for (const map of ["farm", "farm-woodland"])
      expect(dueStoryScene(g, map)?.id).toBe(ARRIVAL_SCENE);
  });

  it("is still owed after a save, and gone for good once seen or skipped", () => {
    const g = newGame();
    g.story.arrival = true;
    const back = deserialize(serialize(g))!;
    expect(back.story.arrival).toBe(true);
    finishStory(back, ARRIVAL_SCENE);
    expect(dueStoryScene(back, "farm")).toBeUndefined();
    expect(deserialize(serialize(back))!.story.arrival).toBeUndefined();
    // It is not the day's one scene: a hall scene may still play.
    expect(back.story.day).toBe(0);
  });

  it("walks over open ground on both farms", () => {
    for (const id of ["farm", "farm-woodland"]) {
      const map = maps.get(id);
      const json = mapFiles[id]!;
      const tiles = [
        ...["ar_cuthbert", "ar_far", "ar_player"].map((m) =>
          markTile(json, m)!,
        ),
        ...["ar_in", "ar_off_1", "ar_off_2"].flatMap((p) =>
          pathTiles(json, p)!,
        ),
      ];
      for (const t of tiles)
        expect(map.isBlocked(t.x, t.y), `${id} ${t.x},${t.y}`).toBe(false);
    }
  });

  it("keeps its data and its words in order", () => {
    expect(validateStory()).toEqual([]);
    const said = Object.entries(STORY_LINES).filter(([k]) =>
      k.startsWith("ar."),
    );
    // Lane never says she knew Oriel here: that is for the visit after the bridge.
    for (const [k, v] of said)
      if (k.startsWith("ar.lane")) expect(v).not.toContain("Oriel");
  });
});
