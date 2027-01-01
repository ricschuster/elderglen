import lamplighter from "../content/lamplighter.json";
import Phaser from "phaser";
import {
  addAnimal,
  gladAnimals,
  removeAnimal,
  resetAnimalDay,
  addCabin,
  DEBUG_QUICK_GO,
  debugBuildingTier,
  debugFloors,
  debugHours,
  debugPlaces,
  finishBuild,
  giveItem,
  giveMoney,
  giveXp,
  refillEnergy,
  removeFreeCabin,
  repairGreenhouse,
  setBuildingTier,
  setSilo,
  setWeather,
  stepHouseTier,
  type DebugPlace,
} from "../core/debug";
import {
  clearFarmLitter,
  grantCartWin,
  grantLanternWin,
  setCartRide,
  setLanternStretch,
  finishBundle,
  growPack,
  raiseSkill,
  ripenCrops,
  setHearts,
  setToolTier,
} from "../core/debugedit";
import { SPECIES, SPECIES_ORDER, type Building } from "../core/animals";
import { CART_BOX } from "../core/cartbox";
import { CABIN_STYLES, CABIN_STYLE_NAMES, freeCabins } from "../core/cabins";
import { dateOf } from "../core/calendar";
import { canWaterLine, fillCan } from "../core/canwater";
import { clockText } from "../core/clock";
import { WEAPONS } from "../core/combat";
import { bandNumber, newCreature, creaturesOfBand } from "../core/creatures";
import { RODS } from "../core/fishing";
import { heartCap } from "../core/friendship";
import { greenhouseRepaired } from "../core/greenhouse";
import { HEART_EVENTS } from "../core/heartevents";
import { allItems } from "../core/items";
import { mineMapId } from "../core/mines";
import { PAINTER } from "../core/artsheets";
import type { GameState } from "../core/save";
import { SKILLS } from "../core/skills";
import { stageList } from "../core/stages";
import { toolItemId, TOOLS } from "../core/toolitems";
import { MAX_TIER, TIER_NAMES, toolAway, UPGRADABLE } from "../core/upgrades";
import { shownName, VILLAGERS } from "../core/villagers";
import { maps } from "../content/maps";
import { gradedIconKey, iconKey } from "./art";
import { artSources, glimpseArtOff, setGlimpseArtOff } from "./art-sheets";
import { cartRideNames } from "./RunawayCartScene";
import type { Row, RowButton } from "./panel";
import { addPortrait } from "./portrait";

/** The rows of the debug menu's pages (note 42), one builder per group. */

/** What a page needs from the menu scene. */
export interface DebugHost {
  scene: Phaser.Scene;
  state: GameState;
  /** Show a line at the foot and redraw. */
  say(text: string): void;
  /** Open a list over this one; Esc comes back. */
  push(page: Page): void;
  /** Close the menu and reload the farm scene on a map. */
  leaveFor(data: { map: string; entry: string; x?: number; y?: number }): void;
  /** Reload the map in place when the menu closes, to draw what changed. */
  changed(): void;
  /** Reload the map in place now. */
  reload(): void;
  /** The farm scene's map, entry and player. */
  farm(): FarmView;
  /** Show a heart event as a replay, which changes nothing, then come back. */
  replay(id: string): void;
  /** Open the Items page on one group. */
  items(group: string): void;
}

export interface FarmView {
  mapId: string;
  entryName: string;
  pos: { x: number; y: number };
  map: { tileSize: number };
  floor?: number;
  floorState?: { creatures: ReturnType<typeof newCreature>[] };
}

export interface Page {
  title: string;
  rows: () => Row[];
}

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

/** A button that edits and then says what happened. */
function edit(
  h: DebugHost,
  text: string,
  run: () => string | void,
  enabled = true,
): RowButton {
  return { text, enabled, run: () => h.say(run() || "") };
}

function opener(h: DebugHost, text: string, page: () => Page): RowButton {
  return { text, run: () => h.push(page()) };
}

/** The tile the player stands on, for a reload in place. */
export function here(h: DebugHost): {
  map: string;
  entry: string;
  x: number;
  y: number;
} {
  const farm = h.farm();
  const ts = farm.map.tileSize;
  return {
    map: farm.mapId,
    entry: farm.entryName,
    x: Math.floor(farm.pos.x / ts),
    y: Math.floor(farm.pos.y / ts),
  };
}

function toolRows(h: DebugHost): Row[] {
  const g = h.state;
  const tools: Row[] = TOOLS.map((tool) => {
    const icon = gradedIconKey(toolItemId(tool), g.toolTiers) ?? "";
    const up = UPGRADABLE.find((t) => t === tool);
    if (!up)
      return {
        label: cap(tool),
        detail: "has no levels",
        icon,
        buttons: [],
      };
    const tier = g.toolTiers[up];
    return {
      label: tool === "can" ? "Watering can" : cap(tool),
      detail: `${TIER_NAMES[tier]} (level ${tier} of ${MAX_TIER})${toolAway(g, up) ? ", at the smith" : ""}`,
      icon,
      buttons: [
        edit(h, "Level -", () => setToolTier(g, up, tier - 1), tier > 0),
        edit(h, "Level +", () => setToolTier(g, up, tier + 1), tier < MAX_TIER),
      ],
    };
  });
  const owned = (id: string, name: string): Row => ({
    label: name,
    detail: `held ${g.inventory.count(id)}`,
    icon: iconKey(id) ?? "",
    buttons: [
      edit(h, "Give", () =>
        giveItem(g, id, 1) === "ok" ? "" : "No room in the backpack.",
      ),
      edit(
        h,
        "Take",
        () => void g.inventory.remove(id),
        g.inventory.count(id) > 0,
      ),
    ],
  });
  return [
    ...tools,
    {
      label: "Water in the can",
      detail: canWaterLine(g),
      icon: gradedIconKey(toolItemId("can"), g.toolTiers) ?? "",
      buttons: [edit(h, "Fill", () => fillCan(g))],
    },
    {
      label: "Backpack",
      detail: `${g.inventory.size} slots`,
      buttons: [
        edit(h, "Bigger", () =>
          growPack(g) ? "" : "It is the biggest pack already.",
        ),
      ],
    },
    {
      label: "Rings, boots, bait",
      detail: "on the Items page",
      buttons: ["Rings", "Boots", "Fish and rods"].map((group) => ({
        text: group === "Fish and rods" ? "Bait" : group,
        run: () => h.items(group),
      })),
    },
    ...RODS.map((r) => owned(r.id, r.name)),
    ...WEAPONS.map((w) => owned(w.id, w.name)),
  ];
}

function farmerRows(h: DebugHost): Row[] {
  const g = h.state;
  const money = (n: number) =>
    edit(h, `+${n.toLocaleString("en")}`, () => giveMoney(g, n));
  const health = g.combat.health;
  return [
    {
      label: "Money",
      detail: `${g.money}g`,
      buttons: [
        money(100),
        money(1000),
        money(10000),
        edit(h, "Set 0", () => giveMoney(g, -g.money)),
      ],
    },
    {
      label: "Energy",
      detail: `${Math.ceil(g.day.energy.current)} of ${g.day.energy.max}`,
      buttons: [edit(h, "Refill", () => refillEnergy(g))],
    },
    {
      label: "Health",
      detail: `${Math.ceil(health.current)} of ${health.max}`,
      buttons: [edit(h, "Refill", () => void (health.current = health.max))],
    },
    ...SKILLS.map((skill): Row => ({
      label: cap(skill),
      detail: `level ${g.skills.level(skill)}, ${g.skills.xpOf(skill)} XP`,
      buttons: [
        edit(h, "+100 XP", () => {
          const level = giveXp(g, skill, 100);
          return level ? `${skill} is now level ${level}.` : "";
        }),
        edit(h, "+1 level", () => raiseSkill(g, skill)),
      ],
    })),
  ];
}

function hourPage(h: DebugHost): Page {
  const g = h.state;
  return {
    title: "Time (the map reloads, you stay where you are)",
    rows: () =>
      debugHours().map((m) => ({
        label: clockText(m),
        detail: m === Math.floor(g.day.clock.minutes / 60) * 60 ? "now" : "",
        buttons: [
          {
            text: "Go",
            run: () => {
              g.day.clock.minutes = m;
              h.leaveFor(here(h));
            },
          },
        ],
      })),
  };
}

function goPages(h: DebugHost): Page {
  const all = debugPlaces(maps);
  const go = (map: string, entry: string): RowButton => ({
    text: "Go",
    run: () => h.leaveFor({ map, entry }),
  });
  const ways = (p: DebugPlace): Page => ({
    title: `Go to: ${p.map}`,
    rows: () =>
      p.entries.map((e) => ({
        label: `${p.map}: ${e}`,
        buttons: [go(p.map, e)],
      })),
  });
  const group = (name: DebugPlace["group"]): Page => ({
    title: `Go to: ${name}`,
    rows: () =>
      all
        .filter((p) => p.group === name)
        .map((p) => ({
          label: p.map,
          detail:
            p.entries.length > 1 ? `${p.entries.length} ways in` : p.entries[0],
          buttons: [
            p.entries.length > 1
              ? opener(h, "Open", () => ways(p))
              : go(p.map, p.entries[0]!),
          ],
        })),
  });
  return {
    title: "Go to",
    rows: () =>
      (["Indoors", "Outdoors"] as const).map((name) => ({
        label: name,
        detail: `${all.filter((p) => p.group === name).length} maps`,
        buttons: [opener(h, "Open", () => group(name))],
      })),
  };
}

function worldRows(h: DebugHost): Row[] {
  const g = h.state;
  const date = dateOf(g.day.clock.day);
  return [
    {
      label: "Day",
      detail: "runs the normal sleep",
      buttons: [
        {
          text: "Next morning",
          run: () => {
            h.scene.scene.stop();
            h.scene.scene.resume("farm", { sleep: true });
          },
        },
      ],
    },
    {
      label: "Time",
      detail: clockText(g.day.clock.minutes),
      buttons: [opener(h, "Pick hour", () => hourPage(h))],
    },
    {
      label: "Season",
      detail: `${date.season}; sets day 1 at noon`,
      buttons: (["spring", "summer", "fall", "winter"] as const).map(
        (season, i) => ({
          text: cap(season),
          run: () => {
            g.day.clock.day = i * 28 + 1;
            g.day.clock.minutes = 12 * 60;
            const farm = h.farm();
            h.leaveFor({ map: farm.mapId, entry: farm.entryName });
          },
        }),
      ),
    },
    {
      label: "Weather today",
      detail: g.weather,
      buttons: [
        edit(h, "Sunny", () => setWeather(g, "sunny")),
        edit(h, "Rainy", () => setWeather(g, "rainy")),
        edit(h, "Storm", () => setWeather(g, "stormy")),
        edit(h, "Snow", () => setWeather(g, "snowy")),
        edit(h, "Windy", () => setWeather(g, "windy")),
      ],
    },
    {
      label: "Quick go",
      buttons: DEBUG_QUICK_GO.map(({ text, map, entry }) => ({
        text,
        run: () => h.leaveFor({ map, entry }),
      })),
    },
    {
      label: "Go to",
      detail: "any map, at one of its ways in",
      buttons: [opener(h, "Open", () => goPages(h))],
    },
  ];
}

/** A plain item in big steps (wood and stone build most things). */
function stackRow(h: DebugHost, label: string, id: string): Row {
  const g = h.state;
  return {
    label,
    detail: `held ${g.inventory.count(id)}`,
    icon: iconKey(id) ?? "",
    buttons: [10, 100, 500].map((n) =>
      edit(h, `+${n}`, () =>
        giveItem(g, id, n) === "ok" ? "" : "No room in the backpack.",
      ),
    ),
  };
}

/** Farm animals: add and take away by species, and the day's care to try again. */
function animalPage(h: DebugHost): Page {
  const g = h.state;
  const shows = " It shows when you close the menu.";
  const done = (problem: string | undefined) => {
    if (problem === undefined) h.changed();
    return problem ?? `Done.${shows}`;
  };
  const care = (text: string, run: () => void): RowButton =>
    edit(
      h,
      text,
      () => {
        run();
        return done(undefined);
      },
      g.animals.animals.length > 0,
    );
  return {
    title: "Farm animals (the coop and barn grow to fit)",
    rows: () => [
      {
        label: "All animals",
        detail: `${g.animals.animals.length} on the farm`,
        buttons: [
          care("Hungry, unpetted", () => resetAnimalDay(g)),
          care("Full hearts", () => gladAnimals(g)),
        ],
      },
      ...SPECIES_ORDER.map((id): Row => {
        const n = g.animals.animals.filter((a) => a.species === id).length;
        return {
          label: SPECIES[id].name,
          detail: `${n}, lives in the ${SPECIES[id].building}`,
          buttons: [
            edit(h, "+1 grown", () => done(addAnimal(g, id, true))),
            edit(h, "+1 young", () => done(addAnimal(g, id, false))),
            edit(
              h,
              "Remove",
              () => done(removeAnimal(g, id) ? undefined : "There is none."),
              n > 0,
            ),
          ],
        };
      }),
    ],
  };
}

function farmRows(h: DebugHost): Row[] {
  const g = h.state;
  const shows = " It shows when you close the menu.";
  const did = (problem: string | undefined) => {
    if (problem === undefined) h.changed();
    return problem ?? `Done.${shows}`;
  };
  const tiered = (label: string, b: Building, max: number): Row => {
    const tier = debugBuildingTier(g, b);
    const to = (text: string, t: number) =>
      edit(h, text, () => did(setBuildingTier(g, b, t)), t >= 0 && t <= max);
    return {
      label,
      detail: tier === 0 ? "not built" : max === 1 ? "built" : `tier ${tier}`,
      buttons:
        max === 1
          ? [tier === 0 ? to("Build", 1) : to("Remove", 0)]
          : [to("Tier -", tier - 1), to("Tier +", tier + 1)],
    };
  };
  const build = g.houseBuild;
  const silo = g.animals.silo;
  const repaired = greenhouseRepaired(g);
  const cabins = g.cabins?.cabins ?? [];
  const chore = (label: string, text: string, run: () => string): Row => ({
    label,
    buttons: [
      edit(h, text, () => {
        h.changed();
        return run() + shows;
      }),
    ],
  });
  return [
    chore("Crops", "Ripen all", () => `${ripenCrops(g)} crops ripened.`),
    chore("Soil", "Water all", () => {
      g.farm.waterAll();
      return "Watered.";
    }),
    chore(
      "Weeds, twigs, rocks",
      "Clear",
      () => `${clearFarmLitter(g)} cleared.`,
    ),
    stackRow(h, "Wood", "wood"),
    stackRow(h, "Hardwood", "hardwood"),
    stackRow(h, "Stone", "stone"),
    {
      label: "House",
      detail: build
        ? `tier ${g.houseTier}, building tier ${build.tier} (${build.daysLeft} days left)`
        : `tier ${g.houseTier}`,
      buttons: [
        edit(h, "Tier -", () => stepHouseTier(g, -1)),
        edit(h, "Tier +", () => stepHouseTier(g, 1)),
        edit(
          h,
          "Finish build",
          () => {
            finishBuild(g);
            return "The new rooms are open.";
          },
          build !== undefined,
        ),
      ],
    },
    tiered("Coop", "coop", 3),
    tiered("Barn", "barn", 3),
    {
      label: "Animals",
      detail: `${g.animals.animals.length} on the farm`,
      buttons: [opener(h, "Open", () => animalPage(h))],
    },
    tiered("Stable", "stable", 1),
    {
      label: "Silo",
      detail: silo ? "built" : "not built",
      buttons: [
        edit(h, silo ? "Remove" : "Build", () => {
          return did(setSilo(g, !silo));
        }),
      ],
    },
    {
      label: "Greenhouse",
      detail: repaired
        ? "repaired"
        : "ruin; a repair fills the first two hall rooms",
      buttons: [edit(h, "Repair", () => did(repairGreenhouse(g)), !repaired)],
    },
    {
      label: "Guest cabins",
      detail: `${cabins.length} on the farm`,
      buttons: [
        ...CABIN_STYLES.map((style) =>
          edit(h, `+${CABIN_STYLE_NAMES[style]}`, () =>
            did(addCabin(g, style)),
          ),
        ),
        edit(
          h,
          "Remove",
          () =>
            did(removeFreeCabin(g) ? undefined : "No empty cabin to remove."),
          !!g.cabins && freeCabins(g.cabins).length > 0,
        ),
      ],
    },
  ];
}

function peopleRows(h: DebugHost): Row[] {
  const g = h.state;
  const f = g.friendship;
  const day = g.day.clock.day;
  const all = (text: string, run: (id: string) => void) =>
    edit(h, text, () => VILLAGERS.forEach((v) => run(v.id)));
  const events = (id: string, name: string): Page => ({
    title: `${name}: heart events (a replay changes nothing)`,
    rows: () =>
      HEART_EVENTS.filter((e) => e.villager === id).map((e) => ({
        label: e.id,
        detail: `${e.hearts} hearts, ${g.heartEvents.seen(e.id) ? "seen" : "not seen"}`,
        buttons: [{ text: "Watch", run: () => h.replay(e.id) }],
      })),
  });
  return [
    {
      label: "Everyone",
      detail: "hearts",
      buttons: [
        all("0", (id) => setHearts(g, id, 0)),
        all("5", (id) => setHearts(g, id, 5)),
        all("10", (id) => setHearts(g, id, 10)),
        all("Meet", (id) => f.meet(id)),
        all("Reset day", (id) => f.resetLimits(id)),
      ],
    },
    ...VILLAGERS.map((v): Row => {
      const name = shownName(v);
      const hearts = f.hearts(v.id);
      const gifted = f.giftedOn(v.id, day) ? ", gifted today" : "";
      return {
        label: name,
        detail: f.met(v.id) ? `${hearts} hearts${gifted}` : "not met",
        art: (x, y) =>
          addPortrait(h.scene, v.id, x, y, 40, true) as unknown as {
            destroy(): void;
          }[],
        buttons: [
          edit(h, "-1", () => setHearts(g, v.id, hearts - 1), hearts > 0),
          edit(
            h,
            "+1",
            () => setHearts(g, v.id, hearts + 1),
            hearts < heartCap(v.id, true),
          ),
          edit(h, "Max", () => setHearts(g, v.id, heartCap(v.id, true))),
          edit(h, "Reset day", () => f.resetLimits(v.id)),
          {
            text: "Events",
            enabled: HEART_EVENTS.some((e) => e.villager === v.id),
            run: () => h.push(events(v.id, name)),
          },
        ],
      };
    }),
  ];
}

/** Stage groups, then the stages of one group. Picking one starts a new game there (`window.farmStage`). */
function stagePages(h: DebugHost): Page {
  const group = (name: string): Page => ({
    title: `Stages: ${name}`,
    rows: () =>
      stageList()
        .filter((s) => s.group === name)
        .map((s) => ({
          label: s.label,
          detail: s.id,
          buttons: [
            {
              text: "Go",
              run: () => {
                h.scene.scene.stop();
                h.scene.scene.resume("farm");
                (
                  window as unknown as { farmStage: (n: string) => unknown }
                ).farmStage(s.id);
              },
            },
          ],
        })),
  });
  return {
    title: "Stages (a new game, plays in slot 5)",
    rows: () =>
      [...new Set(stageList().map((s) => s.group))].map((name) => ({
        label: name,
        detail: `${stageList().filter((s) => s.group === name).length} stages`,
        buttons: [opener(h, "Open", () => group(name))],
      })),
  };
}

function storyRows(h: DebugHost): Row[] {
  const g = h.state;
  return [
    {
      label: "Stages",
      detail: "a new game at a named point",
      buttons: [opener(h, "Open", () => stagePages(h))],
    },
    ...g.hall.rooms.flatMap((room) =>
      g.hall.bundles
        .filter((b) => b.room === room.id)
        .map((b): Row => ({
          label: b.name,
          detail: `${room.name}${g.hall.complete(b.id) ? ", done" : ""}`,
          icon: iconKey(b.items[0]?.anyOf?.[0] ?? b.items[0]?.id ?? "") ?? "",
          buttons: [
            edit(
              h,
              "Finish",
              () => finishBundle(g, b.id) ?? "Done. No reward is paid.",
              !g.hall.complete(b.id),
            ),
          ],
        })),
    ),
  ];
}

function mineRows(h: DebugHost): Row[] {
  const g = h.state;
  const farm = h.farm();
  const floor = farm.floor;
  const levels: Page = {
    title: "Mine level",
    rows: () =>
      debugFloors().map((tens) => ({
        label: tens.label,
        detail: tens.band,
        buttons: [
          opener(h, "Open", () => ({
            title: tens.label,
            rows: () =>
              tens.floors.map(({ floor, camp }) => ({
                label: `Floor ${floor}`,
                detail: camp ? "rest camp" : "",
                buttons: [
                  {
                    text: "Go",
                    run: () =>
                      h.leaveFor({
                        map: mineMapId(floor),
                        entry: "from_above",
                      }),
                  },
                ],
              })),
          })),
        ],
      })),
  };
  const state = farm.floorState;
  const spawns: Row[] =
    floor === undefined || !state
      ? [
          {
            label: "Spawn a creature",
            detail: "go to a mine floor first",
            buttons: [],
          },
        ]
      : creaturesOfBand(bandNumber(floor)).map((def) => ({
          label: def.name,
          detail: "beside you",
          buttons: [
            edit(h, "Spawn", () => {
              const uid = Math.max(0, ...state.creatures.map((c) => c.uid)) + 1;
              state.creatures.push(
                newCreature(uid, def.id, farm.pos.x + 40, farm.pos.y),
              );
              h.reload();
            }),
          ],
        }));
  return [
    {
      label: "Mine level",
      detail: `any floor; the lift then reaches it (deepest ${g.mines.deepest})`,
      buttons: [opener(h, "Open", () => levels)],
    },
    ...DEBUG_QUICK_GO.filter((q) => q.text.startsWith("Mine")).map((q) => ({
      label: q.text,
      buttons: [{ text: "Go", run: () => h.leaveFor(q) }],
    })),
    ...spawns,
  ];
}

/** One short line for the Art row: sheets and their keys, then painter keys. */
function artSummary(counts: { source: string; count: number }[]): string {
  const sheets = counts.filter((c) => c.source !== PAINTER);
  const keys = sheets.reduce((n, c) => n + c.count, 0);
  const painter = counts.find((c) => c.source === PAINTER)?.count ?? 0;
  if (!sheets.length && !painter) return "none yet";
  return `${sheets.length} sheets, ${keys} sheet keys, painter ${painter}`;
}

/**
 * The Runaway Cart (note 171): set the kept run to a ride, practise any ride (nothing is
 * saved), or count the goat as arrived.
 */
function cartRows(h: DebugHost): Row[] {
  const g = h.state;
  const rides: Page = {
    title: "Runaway Cart: rides",
    rows: () =>
      cartRideNames().map((name, ride) => {
        // The hidden ride cannot be a kept run's ride: the pies open it.
        const set = ride < cartRideNames().length - 1;
        return {
          label: `${ride + 1}. ${name}`,
          detail: set ? "set the run, or practise" : "practise",
          buttons: [
            ...(set ? [edit(h, "Set", () => setCartRide(g, ride))] : []),
            {
              text: "Play",
              // The farm stays paused under the box, as under this menu.
              run: () => h.scene.scene.start(CART_BOX, { ride }),
            },
          ],
        };
      }),
  };
  return [
    {
      label: "Runaway Cart",
      detail: g.cartBox.won
        ? "won: the letter comes the next morning"
        : "not won yet",
      buttons: [
        opener(h, "Rides", () => rides),
        edit(h, "Win", () => grantCartWin(g), !g.cartBox.won),
      ],
    },
  ];
}

/** The lantern box (note 157): start the twelve lamps at any stretch, or count them as lit. */
function lanternRows(h: DebugHost): Row[] {
  const g = h.state;
  const stretches: Page = {
    title: "Lantern box: start at a stretch",
    rows: () =>
      lamplighter.stretches.map((s, i) => ({
        label: `${i + 1}. ${s.name}`,
        detail: "then play at the box",
        buttons: [edit(h, "Set", () => setLanternStretch(g, i))],
      })),
  };
  return [
    {
      label: "Lantern box",
      detail: g.lanternBox.won
        ? "won: the letter comes the next morning"
        : "not won yet",
      buttons: [
        opener(h, "Stretch", () => stretches),
        edit(h, "Win", () => grantLanternWin(g), !g.lanternBox.won),
      ],
    },
  ];
}

function artRows(h: DebugHost): Row[] {
  /** Every key a sheet gave; "sheet only" marks keys no painter makes. */
  const keys: Page = {
    title: "Sheet keys",
    rows: () =>
      artSources.sheetKeys().map((k) => ({
        label: k.key,
        detail: `${k.sheet}${k.painterToo ? "" : ", sheet only"}`,
        buttons: [],
      })),
  };
  return [
    {
      label: "Art",
      detail: artSummary(artSources.counts()),
      buttons: [
        {
          text: "Sheet keys",
          enabled: artSources.sheetKeys().length > 0,
          run: () => h.push(keys),
        },
      ],
    },
    {
      label: "Glimpse art off",
      detail: `${glimpseArtOff() ? "set, placeholders show" : "not set, sheets load"} (reload to apply)`,
      buttons: [
        {
          text: glimpseArtOff() ? "Clear" : "Set",
          toggle: true,
          run: () => {
            setGlimpseArtOff(!glimpseArtOff());
            h.say("Reload the page to apply.");
          },
        },
      ],
    },
  ];
}

export type GroupId =
  | "items"
  | "hats"
  | "tools"
  | "farmer"
  | "world"
  | "farm"
  | "people"
  | "story"
  | "mine"
  | "art";

/** The side list, in order, with the item whose picture stands for each. */
export const DEBUG_GROUPS: readonly {
  id: GroupId;
  label: string;
  icon: () => string;
}[] = [
  { id: "items", label: "Items", icon: () => "parsnip" },
  { id: "hats", label: "Clothes", icon: () => "cloth" },
  { id: "tools", label: "Tools", icon: () => toolItemId("axe") },
  { id: "farmer", label: "Farmer", icon: () => firstOf("Dishes") },
  { id: "world", label: "World", icon: () => "sunflower" },
  { id: "farm", label: "Farm", icon: () => "hay" },
  { id: "people", label: "People", icon: () => firstOf("Courtship") },
  { id: "story", label: "Story", icon: () => "elf-letter" },
  { id: "mine", label: "Mine", icon: () => "copper-ore" },
  { id: "art", label: "Art", icon: () => "maple-seed" },
];

function firstOf(group: string): string {
  return allItems().find((i) => i.group === group)?.id ?? "";
}

export type RowsGroupId = Exclude<GroupId, "items" | "hats">;

export function groupPage(h: DebugHost, id: RowsGroupId): Page {
  const builders = {
    tools: toolRows,
    farmer: farmerRows,
    world: worldRows,
    farm: farmRows,
    people: peopleRows,
    story: (host: DebugHost) => [
      ...lanternRows(host),
      ...cartRows(host),
      ...storyRows(host),
    ],
    mine: mineRows,
    art: artRows,
  };
  return {
    title: DEBUG_GROUPS.find((g) => g.id === id)!.label,
    rows: () => builders[id](h),
  };
}
