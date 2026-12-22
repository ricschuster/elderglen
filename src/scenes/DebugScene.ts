import { fertilizerById } from "../core/fertilizer";
import Phaser from "phaser";
import type { GameState } from "../core/save";
import type { Skill } from "../core/skills";
import { footprintAt, siloSiteRect } from "../core/placement";
import { siteOf, type Building } from "../core/animals";
import {
  CABIN_STYLES,
  CABIN_STYLE_NAMES,
  cabinRect,
  freeCabins,
} from "../core/cabins";
import { farmTypeById, isFarmMap } from "../core/farmtypes";
import { greenhouseRepaired } from "../core/greenhouse";
import {
  addCabin,
  debugBuildingTier,
  removeFreeCabin,
  repairGreenhouse,
  setBuildingTier,
  setSilo,
  finishBuild,
  giveItem,
  giveMoney,
  giveXp,
  refillEnergy,
  setWeather,
  stepHouseTier,
  debugHours,
  debugFloors,
  debugPlaces,
  DEBUG_QUICK_GO,
  type DebugFloors,
  type DebugPlace,
} from "../core/debug";
import { clockText } from "../core/clock";
import { maps } from "../content/maps";
import { mineMapId } from "../core/mines";
import { stageList } from "../core/stages";
import { allItems, ITEM_GROUPS } from "../core/items";
import { QUALITIES, withQuality, type Quality } from "../core/quality";
import { frame, Menu, type Row } from "./panel";
import { artSources, glimpseArtOff, setGlimpseArtOff } from "./art-sheets";
import { STATE_KEY } from "./state";
import { PAINTER } from "../core/artsheets";
import { dateOf } from "../core/calendar";
import { TEXT, INK } from "./ui-kit";

/**
 * The dev-only debug menu (`42_debug_menu.md`), drawn over the paused farm.
 * It is registered only in dev builds. A top list of tools, and an item picker
 * behind one of the rows.
 */
export class DebugScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
  private money!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;
  private picker = false;
  /** The stage list is open (`core/stages.ts`), a second picker. */
  private stages = false;
  /** The stage group open on the stage list, or undefined on the group list. */
  private stageGroup: string | undefined;
  /** The item group open in the picker, or undefined on the group list. */
  private group: string | undefined;
  private quality: Quality = "normal";
  /** The Art list is open (note 119): the keys that came from sheets. */
  private artList = false;
  /** The hour list is open (note 42, Time). */
  private hours = false;
  /** The Go to list is open (note 42): groups, then maps, then a map's ways in. */
  private places = false;
  private placeGroup: DebugPlace["group"] | undefined;
  private placeMap: DebugPlace | undefined;
  /** The Mine level list is open (note 42): the tens, then the floors of one. */
  private levels = false;
  private levelTens: DebugFloors | undefined;
  /** The Farm buildings list is open (note 42). */
  private buildings = false;
  /** A farm building changed, so closing the menu reloads the map to draw it. */
  private rebuilt = false;

  constructor() {
    super("debug");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.picker = false;
    this.stages = false;
    this.stageGroup = undefined;
    this.group = undefined;
    this.quality = "normal";
    this.artList = false;
    this.hours = false;
    this.places = false;
    this.placeGroup = undefined;
    this.placeMap = undefined;
    this.levels = false;
    this.levelTens = undefined;
    this.buildings = false;
    this.rebuilt = false;
  }

  create(): void {
    const { money, message } = frame(this, "Debug menu", () => this.back());
    this.money = money;
    this.message = message;
    this.add.text(
      48,
      482,
      "Arrows: move   1-4: press button   Esc: back or close   (dev builds only)",
      { ...TEXT.body, color: INK.inkSoft },
    );
    this.menu = new Menu(this, { x: 24, y: 64, w: 912, title: "Tools" });
    this.menu.setFocus(true);
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    ["ONE", "TWO", "THREE", "FOUR"].forEach((key, n) =>
      kb?.on(`keydown-${key}`, () => this.menu.press(n)),
    );
    this.refresh();
  }

  /** Esc: leave the item picker, or close the menu from the top list. */
  private back(): void {
    if (this.buildings) {
      this.buildings = false;
      this.menu.cursor = 0;
      this.say("");
      return;
    }
    if (this.hours) {
      this.hours = false;
      this.menu.cursor = 0;
      this.say("");
      return;
    }
    if (this.levels) {
      if (this.levelTens) this.levelTens = undefined;
      else this.levels = false;
      this.menu.cursor = 0;
      this.say("");
      return;
    }
    if (this.places) {
      if (this.placeMap) this.placeMap = undefined;
      else if (this.placeGroup) this.placeGroup = undefined;
      else this.places = false;
      this.menu.cursor = 0;
      this.say("");
      return;
    }
    if (this.artList) {
      this.artList = false;
      this.menu.cursor = 0;
      this.say("");
      return;
    }
    if (this.stages) {
      if (this.stageGroup !== undefined) this.stageGroup = undefined;
      else this.stages = false;
      this.menu.cursor = 0;
      this.message.setText("");
      this.refresh();
      return;
    }
    if (this.picker && this.group !== undefined) {
      this.group = undefined;
      this.menu.cursor = 0;
      this.message.setText("");
      this.refresh();
      return;
    }
    if (this.picker) {
      this.picker = false;
      this.message.setText("");
      this.refresh();
      return;
    }
    if (this.rebuilt) {
      this.reloadFarm();
      return;
    }
    this.scene.stop();
    this.scene.resume("farm");
  }

  private say(text: string): void {
    this.message.setText(text);
    this.refresh();
  }

  private refresh(): void {
    const g = this.state;
    this.money.setText(`Money ${g.money}g`);
    this.menu.setRows(
      this.hours
        ? this.hourRows()
        : this.levels
          ? this.levelRows()
          : this.places
            ? this.placeRows()
            : this.artList
              ? this.artRows()
              : this.stages
                ? this.stageRows()
                : this.picker
                  ? this.pickerRows()
                  : this.buildings
                    ? this.buildingRows()
                    : this.toolRows(),
    );
  }

  private toolRows(): Row[] {
    const g = this.state;
    const money = (n: number) => ({
      text: `${n > 0 ? "+" : ""}${n.toLocaleString("en")}`,
      run: () => {
        giveMoney(g, n);
        this.say("");
      },
    });
    const xp = (skill: Skill) => ({
      text: `+100 ${skill}`,
      run: () => {
        const level = giveXp(g, skill, 100);
        this.say(level ? `${skill} is now level ${level}.` : "");
      },
    });
    const build = g.houseBuild;
    return [
      {
        label: "Money",
        buttons: [
          money(100),
          money(1000),
          money(10000),
          {
            text: "Set 0",
            run: () => {
              giveMoney(g, -g.money);
              this.say("");
            },
          },
        ],
      },
      this.stackRow("Wood", "wood"),
      this.stackRow("Hardwood", "hardwood"),
      this.stackRow("Stone", "stone"),
      {
        label: "Quick go",
        buttons: DEBUG_QUICK_GO.map(({ text, map, entry }) => ({
          text,
          run: () => this.leaveFor({ map, entry }),
        })),
      },
      {
        label: "Mine level",
        detail: `any floor; the lift then reaches it (deepest ${g.mines.deepest})`,
        buttons: [
          {
            text: "Open",
            run: () => {
              this.levels = true;
              this.menu.cursor = 0;
              this.say("");
            },
          },
        ],
      },
      {
        label: "Items",
        detail: "wood, seeds, crops, forage",
        buttons: [
          {
            text: "Open",
            run: () => {
              this.picker = true;
              this.menu.cursor = 0;
              this.message.setText("");
              this.refresh();
            },
          },
        ],
      },
      {
        label: "Stages",
        detail: "a new game at a named point (plays in slot 5)",
        buttons: [
          {
            text: "Open",
            run: () => {
              this.stages = true;
              this.menu.cursor = 0;
              this.message.setText("");
              this.refresh();
            },
          },
        ],
      },
      this.artRow(),
      {
        label: "Glimpse art off",
        detail: `${glimpseArtOff() ? "set, placeholders show" : "not set, sheets load"} (reload to apply)`,
        buttons: [
          {
            text: glimpseArtOff() ? "Clear" : "Set",
            toggle: true,
            run: () => {
              setGlimpseArtOff(!glimpseArtOff());
              this.say("Reload the page to apply.");
            },
          },
        ],
      },
      {
        label: "Skill XP",
        buttons: [
          xp("farming"),
          xp("foraging"),
          xp("mining"),
          xp("fishing"),
          xp("combat"),
        ],
      },
      {
        label: "Day",
        detail: "runs the normal sleep",
        buttons: [
          {
            text: "Next morning",
            run: () => {
              this.scene.stop();
              this.scene.resume("farm", { sleep: true });
            },
          },
        ],
      },
      {
        label: "Time",
        detail: `${clockText(g.day.clock.minutes)}; a jump keeps you where you stand`,
        buttons: [
          {
            text: "Pick hour",
            run: () => {
              this.hours = true;
              this.menu.cursor = 0;
              this.say("");
            },
          },
        ],
      },
      {
        label: "Go to",
        detail: "any map, at one of its ways in",
        buttons: [
          {
            text: "Open",
            run: () => {
              this.places = true;
              this.menu.cursor = 0;
              this.say("");
            },
          },
        ],
      },
      {
        label: "Season",
        detail: `${dateOf(g.day.clock.day).season}; a jump sets day 1 at noon and reloads the map`,
        buttons: (["spring", "summer", "fall", "winter"] as const).map(
          (season, i) => ({
            text: season.charAt(0).toUpperCase() + season.slice(1),
            run: () => {
              g.day.clock.day = i * 28 + 1;
              g.day.clock.minutes = 12 * 60;
              const farm = this.scene.get("farm") as unknown as {
                mapId: string;
                entryName: string;
              };
              this.scene.stop();
              this.scene.get("farm").scene.restart({
                map: farm.mapId,
                entry: farm.entryName,
              });
            },
          }),
        ),
      },
      {
        label: "Weather today",
        detail: g.weather,
        buttons: [
          {
            text: "Sunny",
            run: () => {
              setWeather(g, "sunny");
              this.say("");
            },
          },
          {
            text: "Rainy",
            run: () => {
              setWeather(g, "rainy");
              this.say("");
            },
          },
          {
            text: "Storm",
            run: () => {
              setWeather(g, "stormy");
              this.say("");
            },
          },
        ],
      },
      {
        label: "House",
        detail: build
          ? `tier ${g.houseTier}, building tier ${build.tier} (${build.daysLeft} days left)`
          : `tier ${g.houseTier}`,
        buttons: [
          {
            text: "Tier -",
            run: () => {
              stepHouseTier(g, -1);
              this.say("");
            },
          },
          {
            text: "Tier +",
            run: () => {
              stepHouseTier(g, 1);
              this.say("");
            },
          },
          {
            text: "Finish build",
            enabled: build !== undefined,
            run: () => {
              finishBuild(g);
              this.say("The new rooms are open.");
            },
          },
        ],
      },
      {
        label: "Farm buildings",
        detail: "coop, barn, stable, silo, greenhouse, cabins",
        buttons: [
          {
            text: "Open",
            run: () => {
              this.buildings = true;
              this.menu.cursor = 0;
              this.say("");
            },
          },
        ],
      },
      {
        label: "Energy",
        detail: `${Math.ceil(g.day.energy.current)}`,
        buttons: [
          {
            text: "Refill",
            run: () => {
              refillEnergy(g);
              this.say("");
            },
          },
        ],
      },
    ];
  }

  /** Farm buildings, up or down at once and free; the farm redraws when the menu closes. */
  private buildingRows(): Row[] {
    const g = this.state;
    const did = (problem: string | undefined) => {
      if (problem === undefined) this.rebuilt = true;
      this.say(problem ?? "Done. It shows when you close the menu.");
    };
    const tiered = (label: string, b: Building, max: number): Row => {
      const tier = debugBuildingTier(g, b);
      const to = (text: string, t: number) => ({
        text,
        enabled: t >= 0 && t <= max,
        run: () => did(setBuildingTier(g, b, t)),
      });
      return {
        label,
        detail: tier === 0 ? "not built" : max === 1 ? "built" : `tier ${tier}`,
        buttons:
          max === 1
            ? [tier === 0 ? to("Build", 1) : to("Remove", 0)]
            : [to("Tier -", tier - 1), to("Tier +", tier + 1)],
      };
    };
    const silo = g.animals.silo;
    const repaired = greenhouseRepaired(g);
    const cabins = g.cabins?.cabins ?? [];
    return [
      tiered("Coop", "coop", 3),
      tiered("Barn", "barn", 3),
      tiered("Stable", "stable", 1),
      {
        label: "Silo",
        detail: silo ? "built" : "not built",
        buttons: [
          {
            text: silo ? "Remove" : "Build",
            run: () => {
              setSilo(g, !silo);
              did(undefined);
            },
          },
        ],
      },
      {
        label: "Greenhouse",
        detail: repaired
          ? "repaired"
          : "ruin; a repair fills the first two hall rooms",
        buttons: [
          {
            text: "Repair",
            enabled: !repaired,
            run: () => did(repairGreenhouse(g)),
          },
        ],
      },
      {
        label: "Guest cabins",
        detail: `${cabins.length} on the farm`,
        buttons: [
          ...CABIN_STYLES.map((style) => ({
            text: `+${CABIN_STYLE_NAMES[style]}`,
            run: () => did(addCabin(g, style)),
          })),
          {
            text: "Remove",
            enabled: !!g.cabins && freeCabins(g.cabins).length > 0,
            run: () =>
              did(removeFreeCabin(g) ? undefined : "No empty cabin to remove."),
          },
        ],
      },
    ];
  }

  /** Reload the map in place, moving the player out of a building that now stands on them or is gone. */
  private reloadFarm(): void {
    const g = this.state;
    const farm = this.farm();
    const ts = farm.map.tileSize;
    const x = Math.floor(farm.pos.x / ts);
    const y = Math.floor(farm.pos.y / ts);
    const home = farmTypeById(g.farmType).map;
    for (const b of ["coop", "barn"] as const)
      if (farm.mapId === b && debugBuildingTier(g, b) === 0) {
        this.leaveFor({ map: home, entry: `from_${b}` });
        return;
      }
    const under = (r: { x: number; y: number; w: number; h: number }) =>
      x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
    const rects = (["coop", "barn", "stable"] as const).flatMap((b) => {
      const s = siteOf(g, b, farm.mapId);
      return s && debugBuildingTier(g, b) > 0 ? [footprintAt(b, s.x, s.y)] : [];
    });
    const silo = g.animals.silo ? siloSiteRect(farm.mapId) : undefined;
    if (silo) rects.push(silo);
    for (const c of g.cabins?.cabins ?? []) rects.push(cabinRect(c));
    const at = { map: farm.mapId, entry: farm.entryName };
    this.leaveFor(
      isFarmMap(farm.mapId) && rects.some(under) ? at : { ...at, x, y },
    );
  }

  /** Whole hours, 6:00 to 1:00: the clock jumps there and the map reloads with you on the same tile. */
  private hourRows(): Row[] {
    const g = this.state;
    return debugHours().map((m) => ({
      label: clockText(m),
      detail: m === Math.floor(g.day.clock.minutes / 60) * 60 ? "now" : "",
      buttons: [
        {
          text: "Go",
          run: () => {
            g.day.clock.minutes = m;
            const farm = this.farm();
            const ts = farm.map.tileSize;
            this.leaveFor({
              map: farm.mapId,
              entry: farm.entryName,
              x: Math.floor(farm.pos.x / ts),
              y: Math.floor(farm.pos.y / ts),
            });
          },
        },
      ],
    }));
  }

  /** Go to: the two groups, then the maps of one, then the ways in of a map with more than one. */
  private placeRows(): Row[] {
    const all = debugPlaces(maps);
    const go = (map: string, entry: string) => ({
      text: "Go",
      run: () => this.leaveFor({ map, entry }),
    });
    if (this.placeMap) {
      const p = this.placeMap;
      return p.entries.map((e) => ({
        label: `${p.map}: ${e}`,
        buttons: [go(p.map, e)],
      }));
    }
    if (this.placeGroup) {
      return all
        .filter((p) => p.group === this.placeGroup)
        .map((p) => ({
          label: p.map,
          detail:
            p.entries.length > 1 ? `${p.entries.length} ways in` : p.entries[0],
          buttons: [
            p.entries.length > 1
              ? {
                  text: "Open",
                  run: () => {
                    this.placeMap = p;
                    this.menu.cursor = 0;
                    this.say("");
                  },
                }
              : go(p.map, p.entries[0]!),
          ],
        }));
    }
    return (["Indoors", "Outdoors"] as const).map((group) => ({
      label: group,
      detail: `${all.filter((p) => p.group === group).length} maps`,
      buttons: [
        {
          text: "Open",
          run: () => {
            this.placeGroup = group;
            this.menu.cursor = 0;
            this.say("");
          },
        },
      ],
    }));
  }

  /** Mine level: the floors in tens, then the ten of one, each reached beside its ladder up. */
  private levelRows(): Row[] {
    if (this.levelTens)
      return this.levelTens.floors.map(({ floor, camp }) => ({
        label: `Floor ${floor}`,
        detail: camp ? "rest camp" : "",
        buttons: [
          {
            text: "Go",
            run: () =>
              this.leaveFor({ map: mineMapId(floor), entry: "from_above" }),
          },
        ],
      }));
    return debugFloors().map((tens) => ({
      label: tens.label,
      detail: tens.band,
      buttons: [
        {
          text: "Open",
          run: () => {
            this.levelTens = tens;
            this.menu.cursor = 0;
            this.say("");
          },
        },
      ],
    }));
  }

  /** The farm scene's map, entry and player, for a reload in place. */
  private farm(): {
    mapId: string;
    entryName: string;
    pos: { x: number; y: number };
    map: { tileSize: number };
  } {
    return this.scene.get("farm") as unknown as ReturnType<DebugScene["farm"]>;
  }

  /** Close the menu and reload the farm scene on a map (as the Season jump does). */
  private leaveFor(data: {
    map: string;
    entry: string;
    x?: number;
    y?: number;
  }): void {
    this.scene.stop();
    this.scene.get("farm").scene.restart(data);
  }

  /** Art sources (note 119): the count of texture keys by sheet and painter. */
  private artRow(): Row {
    const counts = artSources.counts();
    return {
      label: "Art",
      detail: artSummary(counts),
      buttons: [
        {
          text: "Sheet keys",
          enabled: artSources.sheetKeys().length > 0,
          run: () => {
            this.artList = true;
            this.menu.cursor = 0;
            this.say("");
          },
        },
      ],
    };
  }

  /** Every key a sheet gave; "sheet only" marks keys no painter makes. */
  private artRows(): Row[] {
    return artSources.sheetKeys().map((k) => ({
      label: k.key,
      detail: `${k.sheet}${k.painterToo ? "" : ", sheet only"}`,
      buttons: [],
    }));
  }

  /** A top level row that hands out one plain item in big steps (wood and stone build most things). */
  private stackRow(label: string, id: string): Row {
    const g = this.state;
    const give = (n: number) => ({
      text: `+${n}`,
      run: () => {
        const result = giveItem(g, id, n);
        this.say(result === "ok" ? "" : "No room in the backpack.");
      },
    });
    return {
      label,
      detail: `held ${g.inventory.count(id)}`,
      buttons: [give(10), give(100), give(500)],
    };
  }

  /** Stage groups, then the stages of one group. Picking one starts a new game there (`window.farmStage`). */
  private stageRows(): Row[] {
    if (this.stageGroup === undefined) {
      return [...new Set(stageList().map((s) => s.group))].map((name) => ({
        label: name,
        detail: `${stageList().filter((s) => s.group === name).length} stages`,
        buttons: [
          {
            text: "Open",
            run: () => {
              this.stageGroup = name;
              this.menu.cursor = 0;
              this.say("");
            },
          },
        ],
      }));
    }
    return stageList()
      .filter((s) => s.group === this.stageGroup)
      .map((s) => ({
        label: s.label,
        detail: s.id,
        buttons: [
          {
            text: "Go",
            run: () => {
              this.scene.stop();
              this.scene.resume("farm");
              (
                window as unknown as { farmStage: (n: string) => unknown }
              ).farmStage(s.id);
            },
          },
        ],
      }));
  }

  private pickerRows(): Row[] {
    const g = this.state;
    const next = QUALITIES[(QUALITIES.indexOf(this.quality) + 1) % 3]!;
    const all = allItems();
    const inGroup = (i: { group?: string }) =>
      (i.group ?? "Other") === this.group;
    if (this.group === undefined) {
      return ITEM_GROUPS.flatMap((name): Row[] => {
        const n = all.filter((i) => (i.group ?? "Other") === name).length;
        if (n === 0) return [];
        return [
          {
            label: name,
            detail: `${n} items`,
            buttons: [
              {
                text: "Open",
                run: () => {
                  this.group = name;
                  this.menu.cursor = 0;
                  this.say("");
                },
              },
            ],
          },
        ];
      });
    }
    const rows: Row[] = [
      {
        label: `${this.group} (Esc: back to groups)`,
        detail: `quality: ${this.quality}`,
        buttons: [
          {
            text: `Switch to ${next}`,
            run: () => {
              this.quality = next;
              this.say("");
            },
          },
        ],
      },
    ];
    const give = (id: string, n: number) => ({
      text: `+${n}`,
      run: () => {
        const result = giveItem(g, id, n);
        this.say(
          result === "ok"
            ? ""
            : result === "full"
              ? "No room in the backpack."
              : "Unknown item.",
        );
      },
    });
    for (const item of all.filter(inGroup)) {
      // Only goods have a quality; seeds, wood and sap do not.
      const id = this.hasQuality(item.id)
        ? withQuality(item.id, this.quality)
        : item.id;
      rows.push({
        label: item.name,
        detail: `held ${g.inventory.count(id)}`,
        buttons: [give(id, 1), give(id, 10), give(id, 100)],
      });
    }
    return rows;
  }

  /** Crops and forage carry a quality; seeds, wood and sap do not. */
  private hasQuality(id: string): boolean {
    return (
      !id.endsWith("-seed") &&
      id !== "wood" &&
      id !== "hardwood" &&
      id !== "sap" &&
      id !== "fiber" &&
      !fertilizerById(id)
    );
  }
}

/** One short line for the Art row: sheets and their keys, then painter keys. */
function artSummary(counts: { source: string; count: number }[]): string {
  const sheets = counts.filter((c) => c.source !== PAINTER);
  const keys = sheets.reduce((n, c) => n + c.count, 0);
  const painter = counts.find((c) => c.source === PAINTER)?.count ?? 0;
  if (!sheets.length && !painter) return "none yet";
  return `${sheets.length} sheets, ${keys} sheet keys, painter ${painter}`;
}
