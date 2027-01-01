import { describe, expect, it } from "vitest";
import {
  DRESSER,
  DRESSER_SPOT,
  dresserCells,
  dresserItems,
  giveDressers,
  homeDresser,
  ownPieces,
} from "../src/core/dresser";
import { canStand, pickUpFurniture } from "../src/core/furniture";
import { HATS, WEAR_KINDS, wearParts } from "../src/core/hats";
import { homeMapOf } from "../src/core/homeplace";
import {
  actionWords,
  resolveAction,
  useOpensDresser,
  type ActionContext,
} from "../src/core/interact";
import { applyScreenIntent } from "../src/core/screenintents";
import { deserialize, newGame, serialize } from "../src/core/save";
import type { GameState } from "../src/core/save";
import { GLOBAL_SECTIONS } from "../src/core/worldfx";

const HAT = "hat:straw-boater";
const dressers = (g: GameState, map = "house") =>
  [...g.furniture.each(map)].filter((p) => p.id === DRESSER);
const cabin = {
  origin: "multiplayer-start",
  nextId: 2,
  cabins: [
    {
      id: 1,
      x: 0,
      y: 0,
      ownerKey: "p2",
      free: true,
      style: "log",
      tier: 0,
      renos: [],
    },
  ],
};
const ref = { map: "house", ...DRESSER_SPOT };
const send = (g: GameState, by: string, kind: string, what: object) =>
  applyScreenIntent(g, by, { kind, dresser: ref, ...what } as never);

/** Every hat of a game's players, wherever it is, as item ids. */
function everywhere(g: GameState): string[] {
  const out: string[] = [];
  for (const p of g.players.each()) {
    for (const k of WEAR_KINDS) out.push(p.wardrobe.wornItem(k) ?? "");
    for (let i = 0; i < p.inventory.size; i++)
      out.push(p.inventory.slot(i)?.id ?? "");
    for (const [id, n] of Object.entries(g.lostFound?.[p.id] ?? {}))
      for (let i = 0; i < n; i++) out.push(id);
  }
  for (const d of g.furniture.holders()) out.push(...d.holds!);
  return out.filter((id) => wearParts(id)).sort();
}

const ALL_OLD = {
  owned: HATS.map((h) => h.id),
  worn: "wool-beret",
  shirts: ["plain-shirt"],
  shirtWorn: "plain-shirt",
  pants: ["work-trousers"],
  tints: {
    "shirt:plain-shirt": { h: 200, s: 0.5, v: 0.9 },
    "pants:work-trousers": { h: 40, s: 0.3, v: 0.7 },
    "hat:straw-boater": { h: 10, s: 1, v: 1 },
  },
};
const WANT = [
  ...HATS.map((h) =>
    h.id === "straw-boater" ? `${HAT}#10.1000.1000` : `hat:${h.id}`,
  ),
  "shirt:plain-shirt#200.500.900",
  "pants:work-trousers#40.300.700",
].sort();

/** A version 4 save: no dresser, no flag, the old wardrobe shape. */
function oldSave(
  wardrobe: unknown,
  edit: (g: GameState) => void = () => {},
  guest?: unknown,
): string {
  const g = newGame("standard", "separate");
  for (const p of dressers(g)) g.furniture.removeRecord(p);
  g.flags = g.flags?.filter((f) => !f.startsWith("dresser-"));
  if (guest) g.players.add("p2", 0);
  edit(g);
  const raw = JSON.parse(serialize(g));
  raw.version = 4;
  raw.wardrobe = wardrobe;
  for (const p of raw.players ?? []) {
    delete p.wardrobe;
    if (p.id === "p2") p.wardrobe = guest;
  }
  return JSON.stringify(raw);
}

/** Loading again must change nothing, and no piece may move, double or go. */
function steady(g: GameState): void {
  const first = deserialize(serialize(g))!;
  const again = deserialize(serialize(first))!;
  expect(JSON.parse(serialize(again))).toEqual(JSON.parse(serialize(first)));
  const own = (s: GameState) => {
    const { wardrobe, furniture, lostFound, mail } = JSON.parse(serialize(s));
    return { wardrobe, furniture, lostFound, mail };
  };
  expect(own(first)).toEqual(own(g));
  expect(everywhere(first)).toEqual(everywhere(g));
}

describe("a dresser in every home", () => {
  it("stands by the back wall of a new farmhouse, empty and movable", () => {
    const g = newGame();
    const [d, ...more] = dressers(g);
    expect(more).toEqual([]);
    expect(d).toMatchObject(DRESSER_SPOT);
    expect(homeMapOf(g, "house")!.isBackWall(d!.x, d!.y - 1)).toBe(true);
    giveDressers(g);
    expect(dressers(g)).toHaveLength(1);
    steady(g);
  });

  it("gives a guest's cabin its own", () => {
    const g = newGame("standard", "separate");
    g.players.add("p2", 0);
    g.cabins = structuredClone(cabin) as never;
    giveDressers(g);
    expect(dressers(g, "house@p2")).toHaveLength(1);
    expect(homeDresser(g, "p2")?.map).toBe("house@p2");
  });

  it("puts away, wears and takes out, and holds nothing else", () => {
    const g = newGame();
    const d = dressers(g)[0]!;
    g.inventory.add(HAT, 2);
    g.inventory.add("wood", 1);
    expect(send(g, "p1", "dresser-put", { item: "wood" })).toMatch(/only hats/);
    expect(send(g, "p1", "dresser-put", { item: HAT })).toBeUndefined();
    expect(send(g, "p1", "dresser-put", { item: HAT })).toBeUndefined();
    expect(send(g, "p1", "dresser-put", { item: HAT })).toMatch(/do not have/);
    expect(send(g, "p1", "dresser-wear", { item: HAT })).toBeUndefined();
    expect(dresserItems(d)).toEqual([HAT]);
    expect(send(g, "p1", "dresser-put", { slot: "hat" })).toBeUndefined();
    expect(g.wardrobe.worn).toBeUndefined();
    expect(dresserItems(d)).toEqual([HAT, HAT]);
    expect(send(g, "p1", "dresser-wear", { item: HAT, slot: "boots" })).toMatch(
      /cannot/,
    );
    expect(send(g, "p1", "dresser-take", { item: "hat:wool-beret" })).toMatch(
      /not in/,
    );
    expect(send(g, "p1", "dresser-take", { item: 4 })).toBe("bad dresser-take");
    for (let n = 0; g.inventory.add(`filler-${n}`); n++);
    expect(send(g, "p1", "dresser-take", { item: HAT })).toBe(
      "The pack is full.",
    );
    expect(dresserItems(d)).toEqual([HAT, HAT]);
    steady(g);
  });

  it("lets a guest use it as themselves, and shows the host's contents to their copy", () => {
    const g = newGame("standard", "separate");
    g.players.add("p2", 0);
    g.players.get("p2").inventory.add(HAT);
    expect(send(g, "p2", "dresser-put", { item: HAT })).toBeUndefined();
    expect(g.wardrobe.has("straw-boater")).toBe(false);
    const s = GLOBAL_SECTIONS.find((x) => x.name === "g:dressers")!;
    const copy = newGame("standard", "separate");
    s.write(copy, JSON.parse(JSON.stringify(s.read(g))) as never);
    expect(dressers(copy)[0]!.holds).toEqual([HAT]);
    s.write(copy, [] as never);
    expect(dressers(copy)[0]!.holds).toBeUndefined();
  });

  it("cannot be taken up while it holds anything", () => {
    const g = newGame();
    const d = dressers(g)[0]!;
    d.holds = [HAT];
    expect(pickUpFurniture(g, "house", d.x, d.y)).toMatchObject({
      ok: false,
      reason: "empty the dresser first",
    });
    delete d.holds;
    expect(pickUpFurniture(g, "house", d.x, d.y).ok).toBe(true);
  });
});

describe("old saves (ruling 8)", () => {
  it("keeps what was worn on and moves all 88 hats and the dyed pieces to the dresser", () => {
    expect(HATS).toHaveLength(88);
    const g = deserialize(oldSave(ALL_OLD))!;
    expect(g.wardrobe.worn).toBe("wool-beret");
    expect(g.wardrobe.tintOf("shirt", "plain-shirt")).toEqual({
      h: 200,
      s: 0.5,
      v: 0.9,
    });
    expect(dressers(g)).toHaveLength(1);
    expect(dressers(g)[0]!.holds).toHaveLength(88);
    expect(everywhere(g)).toEqual(WANT);
    expect(g.wardrobe.list()).toHaveLength(88);
    expect(g.lostFound?.p1).toBeUndefined();
    steady(g);
  });

  it("keeps every piece safe when the house is full", () => {
    const text = oldSave(ALL_OLD, (g) => {
      const map = homeMapOf(g, "house")!;
      for (let y = 0; y < map.height; y++)
        for (let x = 0; x < map.width; x++)
          if (canStand(g, map, "house", x, y, "rush-chair"))
            g.furniture.add("house", x, y, "rush-chair");
    });
    const g = deserialize(text)!;
    expect(dressers(g)).toEqual([]);
    expect(everywhere(g)).toEqual(WANT);
    expect(Object.keys(g.lostFound!.p1!)).toHaveLength(88);
    expect(g.mail.has("first-dresser")).toBe(true);
    steady(g);
  });

  it("puts a guest's in their cabin, or in their lost box when they have none", () => {
    const guest = { owned: ["clay-cap", "wool-beret"], worn: "clay-cap" };
    const home = deserialize(
      oldSave(
        { owned: ["straw-boater"] },
        (g) => (g.cabins = structuredClone(cabin) as never),
        guest,
      ),
    )!;
    expect(home.players.get("p2").wardrobe.worn).toBe("clay-cap");
    expect(dressers(home, "house@p2")[0]!.holds).toEqual(["hat:wool-beret"]);
    expect(dressers(home)[0]!.holds).toEqual([HAT]);
    steady(home);
    const none = deserialize(oldSave(undefined, () => {}, guest))!;
    expect(none.lostFound?.p2).toEqual({ "hat:wool-beret": 1 });
    steady(none);
  });

  it("gives a save without a wardrobe or flags its dresser, empty", () => {
    const raw = JSON.parse(oldSave(undefined));
    delete raw.flags;
    const g = deserialize(JSON.stringify(raw))!;
    expect(dressers(g)).toHaveLength(1);
    expect(everywhere(g)).toEqual([]);
    steady(g);
  });
});

describe("the dresser's screen", () => {
  it("shows the dresser by kind, two alike as two cells", () => {
    const g = newGame();
    const p = dressers(g)[0]!;
    const items = ["defense-ring", "shirt:plain-shirt", HAT, HAT];
    p.holds = [...items];
    expect(dresserCells(p)).toEqual([
      HAT,
      HAT,
      "shirt:plain-shirt",
      "defense-ring",
    ]);
    expect(p.holds).toEqual(items);
  });

  it("lists what is worn first, then the pack, and each put away leaves the list", () => {
    const g = newGame();
    g.wardrobe.setWorn("hat", HAT);
    g.equipment.setWorn(1, "defense-ring");
    g.inventory.add("shirt:plain-shirt");
    g.inventory.add("wood", 3);
    expect(ownPieces(g)).toEqual([
      { item: HAT, slot: "hat" },
      { item: "defense-ring", slot: 1 },
      { item: "shirt:plain-shirt" },
    ]);
    expect(send(g, "p1", "dresser-put", { slot: 1 })).toBeUndefined();
    expect(send(g, "p1", "dresser-put", { slot: "hat" })).toBeUndefined();
    expect(ownPieces(g)).toEqual([{ item: "shirt:plain-shirt" }]);
  });

  it("opens by Action, and by Use unless the hand takes it up", () => {
    const g = newGame();
    const map = homeMapOf(g, "house")!;
    const c: ActionContext = {
      mapId: "house",
      map,
      facing: "up",
      rockAt: () => false,
      litBombAt: () => false,
      personAt: () => false,
      ladderAt: () => false,
    };
    const empty = { kind: "empty" } as const;
    expect(actionWords(g, "p1", c, empty, DRESSER_SPOT)).toBe(
      "Open the dresser",
    );
    expect(resolveAction(g, "p1", c, empty, DRESSER_SPOT)).toMatchObject({
      kind: "open",
      scene: "dresser",
    });
    const opens = (held: Parameters<typeof useOpensDresser>[4]) =>
      useOpensDresser(g, "house", DRESSER_SPOT.x, DRESSER_SPOT.y, held);
    expect(opens(empty)).toBe(true);
    expect(opens({ kind: "item", id: HAT, count: 1 })).toBe(true);
    expect(opens({ kind: "tool", tool: "hoe" })).toBe(true);
    expect(opens({ kind: "tool", tool: "axe" })).toBe(false);
    expect(opens({ kind: "item", id: DRESSER, count: 1 })).toBe(false);
    expect(useOpensDresser(g, "house", 0, 0, empty)).toBe(false);
  });
});
