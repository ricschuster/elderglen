import { withArticle } from "../core/itemwords";
import type { FarmScene } from "./FarmScene";
import { ENERGY_FLOOR } from "../core/energy";
import { audio } from "../audio/engine";
import { itemById, MAKE_ROOM } from "../core/items";
import { castFishById } from "../core/roomplay";
import { currentSession, GuestSession, HostSession } from "../net/session";
import Phaser from "phaser";
import { dateOf } from "../core/calendar";
import {
  CAST_MINUTES,
  CHEST,
  TOO_TIRED_TO_CAST,
  castEnergy,
  Fight,
  barWidth,
  bite,
  distanceShare,
  emptyWaterLine,
  nextBites,
  WAIT_FOR_FISH,
  landFish,
  landing,
  rodById,
  type Assist,
  type Bite,
  type CatchResult,
  type FishDef,
  type RodDef,
  legendGates,
} from "../core/fishing";
import { iceBite, noteHoleCatch, type IceFishing } from "../core/icefishing";
import {
  PIER_NIGHT_MINUTES,
  luckRare,
  pierBite,
  rollPearl,
} from "../core/marketpier";
import {
  BAITS,
  LURES,
  baitById,
  equipBait,
  equipLure,
  giveTreasure,
  lureById,
  removeBait,
  removeLure,
  pickTreasure,
  TREASURE_CHANCE,
  treasureText,
  type Effects,
  type Treasure,
} from "../core/tackle";
import { treasureChance } from "../core/professions";
import { findPage } from "../core/lore";
import { landLobster, landTrash } from "../core/pots";
import { landFind } from "../core/waterfinds";
import { isRaining } from "../core/weather";
import type { Quality } from "../core/quality";
import type { GameState } from "../core/save";
import { MENU_H, MENU_W } from "../core/view";
import type { WaterKind } from "../core/map";
import { STATE_KEY } from "./state";
import { loadDeviceSettings } from "./storage";
import {
  button,
  COLOR,
  INK,
  panel,
  TEXT,
  fontPx,
  type UiButton,
} from "./ui-kit";
import { itemCell, type ItemCell } from "./ui-items";
import { heldForWords, tipOn, type Tip } from "./marks";
import { hintLine } from "./panel";
import type { KeyHelp } from "./keyhelp";
import { mealBonus, toolEnergy } from "../core/meals";

const AT_FEET = `Your backpack is full, so it lies at your feet. ${MAKE_ROOM}`;

/** What the farm hands over when a rod is used facing water. */
export interface FishingData {
  rod: string;
  /** Distances in tiles from the player where the line of the cast crosses water. */
  water: number[];
  /** The tile at the player's feet, where a fish lies if the backpack is full. */
  at: { x: number; y: number };
  /** The kind of water fished (note 71). Absent means the river. */
  kind?: WaterKind;
  /** The Frostday contest, when the cast went into an ice hole (note 82). */
  ice?: IceFishing;
  /** A cast from the Night Market pier with a permit (note 14): market fish and a pearl. */
  pier?: boolean;
  /**
   * A guest's bar fight (note 109, "Fishing"): the host already cast and rolled the bite, so there is no aim,
   * wait or tackle here. The scene plays the hook and the bar for what the host sent, then tells the host the
   * result (`catch`). It lands nothing in the guest's copy: the pack changes when the host's answer arrives.
   */
  guest?: {
    kind: "fish" | "lobster" | "trash" | "find";
    item?: string;
    /** The chest the host rolled for this fight. */
    chest?: Treasure;
  };
}

/** A guest fishes without bait or lures (note 109). */
const PLAIN_RIG: Effects = {
  wait: 1,
  bar: 0,
  rare: 1,
  night: 1,
  rain: 1,
  treasure: false,
  sounding: false,
};

type Phase = "aim" | "wait" | "hook" | "fight" | "result";

/** A press that opened the panel and let go before this much charge was a tap, not a cast. */
const TAP_CHARGE = 0.25;
/** Seconds the charge takes to reach full power. */
const CHARGE_SECONDS = 1.2;
/** The wait for a bite, in seconds, before bait and lures shorten it. */
const WAIT: [number, number] = [1.5, 4.5];
/** The window to hook a bite, in seconds, wider with assist. */
const HOOK_WINDOW = [2, 3.5] as const;
/** For this long after a fish got away a press does nothing: a late one began a new cast unseen (note 148, player 29). */
const LATE = 0.8;

const QUALITY_LABEL: Record<Quality, string> = {
  normal: "Normal",
  silver: "Silver",
  gold: "Gold",
  hearthsilver: "Hearthsilver",
};

/** The panel stands at one side, so the water, the farmer and the line stay in sight (note 148, players 30 and m3). */
const SIDE = { w: 400, text: 232 };
/** The slots' top, then the two lines of words under them. */
const SLOT_Y = 76;
const TEXT_Y = 136;
const INFO_Y = 242;
/** The buttons stand under the words: as high as `top` when they are few, never lower than `low`. */
const ROWS = { top: 232, low: 336, step: 48, gap: 12 };
/** The key caps' middle, inside the frame's foot. */
const KEYS_Y = 468;
/** The bar's track, from the panel's left edge. */
const TRACK = { x: 296, y: 84, w: 44, h: 340 };

/**
 * The fishing screen (note 21, slices 1 and 2): hold to charge a cast and
 * release, wait for a bite, press to hook it, then keep the bar on the fish
 * until the meter fills. Hold Space or press and hold anywhere to lift the bar.
 * The rules are in `core/fishing.ts`; this scene reads the input and draws.
 * The first catch cannot fail. The farm is paused behind it.
 */
export class FishingScene extends Phaser.Scene {
  private state!: GameState;
  private cfg!: FishingData;
  private rod!: RodDef;
  private assist: Assist = 0;
  private phase: Phase = "aim";
  private held = false;
  private late = 0;
  private charge = 0;
  /** The press began on the farm, before the panel was there: a short one is only the tap that opened it. */
  private carried = false;
  private timer = 0;
  private pending: Bite = { kind: "none" };
  private distance = 0;
  private fight: Fight | undefined;
  private tutorial = false;
  /** What the chest in this fight holds, when one appears. */
  private chestPrize: Treasure | undefined;
  /** What the rig did to the cast in flight. */
  private effects!: Effects;
  /** The rod, bait and lure slots, and the key caps at the foot. */
  private slots: ItemCell[] = [];
  private slotWords: Tip[] = [];
  private slotAt = -1;
  private keys!: KeyHelp;
  private buttons: UiButton[] = [];
  private text!: Phaser.GameObjects.Text;
  private info!: Phaser.GameObjects.Text;
  private meter!: Phaser.GameObjects.Graphics;
  /** The panel's left edge. */
  private left = 0;
  private bang!: Phaser.GameObjects.Text;

  constructor() {
    super("fishing");
  }

  init(data: FishingData): void {
    this.cfg = data;
  }

  create(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.rod = rodById(this.cfg.rod)!;
    this.keyLine = "";
    this.assist = loadDeviceSettings().fishingAssist;
    this.phase = "aim";
    this.held = false;
    this.carried = false;
    this.late = 0;
    this.charge = 0;
    this.fight = undefined;
    const farm = this.scene.get("farm") as FarmScene;
    this.left = farm.facing === "left" ? MENU_W - SIDE.w : 0;
    const x = this.left + 40;
    const back = panel(this, this.left, 0, SIDE.w, MENU_H).setInteractive();
    this.add.text(x, 44, "Fishing", TEXT.title);
    this.stop = button(
      this,
      this.left + 226,
      ROWS.top + 2 * ROWS.step,
      134,
      44,
      "Stop fishing",
      () => this.close(),
    );
    this.input.keyboard?.on("keydown-ESC", () => this.close());
    this.meter = this.add.graphics();
    this.text = this.add.text(x, TEXT_Y, "", {
      ...TEXT.body,
      color: INK.ink,
      wordWrap: { width: SIDE.text },
    });
    this.info = this.add.text(x, INFO_Y, "", {
      ...TEXT.body,
      color: INK.inkSoft,
      wordWrap: { width: SIDE.text },
    });
    this.slots = [];
    this.slotWords = [];
    this.slotAt = -1;
    this.keys = hintLine(this, "", {
      x: this.left + (this.rod.lures > 0 ? 24 : 40),
      y: KEYS_Y,
    });
    this.buttons = [];
    this.waiter = button(this, x, ROWS.top, 200, 44, "Wait for the fish", () =>
      this.waitForFish(),
    );
    this.tackleButton(x, ROWS.top + 2 * ROWS.step, "Bait", () =>
      this.cycleBait(),
    );
    this.tackleButton(x, ROWS.top + ROWS.step, "Lure", () => this.addLure());
    this.tackleButton(x + 104, ROWS.top + ROWS.step, "No lure", () =>
      this.dropLure(),
    );
    this.bang = this.add
      .text(this.left + TRACK.x + TRACK.w / 2, 240, "!", {
        ...fontPx(10),
        color: INK.gold,
      })
      .setOrigin(0.5)
      .setVisible(false);
    // A press anywhere but on a button is the one input, held or released. The panel takes presses too, so it has to
    // be let through: until note 148 no finger on it ever cast a line.
    this.input.on(
      "pointerdown",
      (_p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]) => {
        // Between casts a slot takes its own press; in a fight a press on one still lifts the bar.
        const through = (o: Phaser.GameObjects.GameObject) =>
          o === back || (!this.fitting && this.slots.some((s) => s.hit === o));
        if (over.every(through)) this.press();
      },
    );
    this.input.on("pointerup", () => this.release());
    const kb = this.input.keyboard;
    kb?.on("keydown-SPACE", () => this.press());
    kb?.on("keyup-SPACE", () => this.release());
    kb?.on("keydown-B", () => this.cycleBait());
    kb?.on("keydown-L", () => this.addLure());
    kb?.on("keydown-X", () => this.dropLure());
    kb?.on("keydown-TAB", (e: KeyboardEvent) => {
      e.preventDefault();
      this.slotWords[this.slotAt]?.focus(false);
      this.slotAt = (this.slotAt + 1) % Math.max(1, this.slotWords.length);
      this.slotWords[this.slotAt]?.focus(true);
    });
    this.showAim();
    // The finger that opened the panel may still be down on the water: it charges the cast. Held there it did nothing,
    // and the player shut the panel to try again, for ever (note 148, player m8).
    if (!this.cfg.guest && this.assist === 0 && this.input.activePointer.isDown)
      this.held = this.carried = true;
    if (this.cfg.guest) this.startRemote(this.cfg.guest);
  }

  /** A guest's catch screen: go straight to the hook for the bite the host rolled. */
  private startRemote(b: NonNullable<FishingData["guest"]>): void {
    const fish = b.kind === "fish" && b.item ? castFishById(b.item) : undefined;
    this.pending =
      b.kind === "fish"
        ? fish
          ? { kind: "fish", fish }
          : { kind: "none" }
        : b.kind === "lobster"
          ? { kind: "lobster" }
          : { kind: b.kind, item: b.item ?? "" };
    this.effects = PLAIN_RIG;
    this.distance = 0.5;
    this.spot = this.cfg.water[0] ?? 1;
    this.pose("out");
    this.tutorial = this.state.fishing.total === 0;
    this.info.setText("");
    this.biteArrives();
    this.draw();
  }

  /** A guest's fish got away (hook window or bar): the host drops the line. */
  private lostRemote(): void {
    if (this.cfg.guest) this.report({ miss: true });
  }

  /** Tell the host how the fight ended (a guest's catch screen only). */
  private report(result: {
    perfect?: boolean;
    miss?: boolean;
    chest?: boolean;
  }): void {
    const net = currentSession();
    if (net instanceof GuestSession)
      net.sendIntent({ kind: "catch", ...result });
  }

  private press(): void {
    if (this.held) return;
    this.held = true;
    if (this.phase === "aim") {
      this.charge = 0;
      // With assist the cast needs no charge: a press casts.
      if (this.assist > 0) this.cast();
    } else if (this.phase === "hook") this.hooked();
    else if (this.phase === "result") {
      if (this.late > 0) return;
      if (this.cfg.guest) this.close();
      else this.showAim();
    }
  }

  private release(): void {
    if (!this.held) return;
    this.held = false;
    const tap = this.carried && this.charge < TAP_CHARGE;
    this.carried = false;
    if (tap) {
      this.charge = 0;
      return this.draw();
    }
    if (this.phase === "aim" && this.assist === 0 && this.charge > 0)
      this.cast();
  }

  /** The farmer behind the panel holds the rod back, then out with the line (note 146 G2). */
  private pose(held: "back" | "out" | undefined): void {
    (this.scene.get("farm") as FarmScene).showRod(this.cfg.rod, held);
  }

  private showAim(): void {
    this.phase = "aim";
    this.pose("back");
    this.charge = 0;
    this.fight = undefined;
    this.bang.setVisible(false);
    if (this.state.day.over) return this.close();
    this.text.setText(
      !this.first
        ? ""
        : this.assist > 0
          ? "Press to cast."
          : `${this.touch ? "Hold a finger on the water" : "Hold Space"} to charge the cast, let go to throw. The ring shows where it lands. Far out the fish are bigger.`,
    );
    this.info.setText(
      this.first
        ? "Your first catch cannot get away. Keep the green bar over the fish while the meter fills."
        : (this.emptyWater() ?? ""),
    );
    this.showRig();
    this.draw();
  }

  private get touch(): boolean {
    return loadDeviceSettings().profile === "touch";
  }

  /** Nothing caught yet: the panel still says how it is done. After that the key caps and buttons do. */
  private get first(): boolean {
    return this.state.fishing.total === 0;
  }

  private get barWords(): string {
    return `${this.touch ? "Hold a finger down" : "Hold Space"} to raise it, let go to let it sink.`;
  }

  /** The keys for this moment. A tablet has none to show. */
  private showKeys(): void {
    const line = {
      aim: "Space: cast",
      wait: "Space: hook",
      hook: "Space: hook",
      fight: "Space: lift",
      result: "Space: again",
    }[this.phase];
    const fit =
      this.fitting && !this.cfg.guest && this.rod.bait
        ? `   B: bait${this.rod.lures > 0 ? "   L: lure   X: off" : ""}`
        : "";
    const words = this.touch ? "" : line + fit;
    if (words === this.keyLine) return;
    this.keyLine = words;
    this.keys.setText(words);
  }

  private keyLine = "";

  private tackleButton(
    x: number,
    y: number,
    label: string,
    run: () => void,
  ): void {
    this.buttons.push(button(this, x, y, 98, 40, label, run));
  }

  /** Bait and lures change between casts only. */
  private get fitting(): boolean {
    return this.phase === "aim" || this.phase === "result";
  }

  private showRig(): void {
    this.showSlots();
    this.waiter.setVisible(this.phase === "aim" && this.toWait() !== undefined);
    // The first is for bait, the others for lures: none for what the rod cannot take.
    this.buttons.forEach((b, i) =>
      b.setVisible(
        this.rod.bait &&
          (i === 0 || this.rod.lures > 0) &&
          this.fitting &&
          !this.cfg.guest,
      ),
    );
    this.placeButtons();
  }

  /** The waiting button, the lure row and the bait and stop row, under the words. */
  private placeButtons(): void {
    // With no words above them, the second lines take their place.
    this.info.setY(this.text.text ? INFO_Y : TEXT_Y);
    const words = Math.max(
      this.text.y + this.text.height,
      this.info.y + this.info.height,
    );
    const top = Math.min(ROWS.low, Math.max(ROWS.top, words + ROWS.gap));
    const rows = [
      [this.waiter],
      [this.buttons[1], this.buttons[2]],
      [this.buttons[0], this.stop],
    ];
    rows.forEach((row, i) => {
      for (const b of row) b?.move(b.face.x, Math.round(top + i * ROWS.step));
    });
  }

  /** A slot for the rod, and one each for the bait and lures it takes, with words on each. */
  private showSlots(): void {
    for (const c of this.slots) c.destroy();
    this.slots = [];
    this.slotWords = [];
    const rig = this.state.tackle.rig(this.rod.id);
    const fit = this.fitting && !this.cfg.guest;
    const add = (
      item: string | undefined,
      count: number | undefined,
      words: string,
      click?: () => void,
    ) => {
      const at = this.slots.length;
      const cell = itemCell(
        this,
        this.left + 40 + at * 56,
        SLOT_Y,
        {
          ...(item ? { item } : {}),
          ...(count ? { count } : {}),
        },
        3,
      );
      this.slots.push(cell);
      this.slotWords.push(tipOn(cell.hit, words));
      if (!click || !fit) return;
      let armed = false;
      cell.hit.on("pointerdown", () => (armed = true));
      cell.hit.on("pointerup", (p: Phaser.Input.Pointer) => {
        if (armed && !heldForWords(p)) click();
        armed = false;
      });
    };
    const press = this.touch ? "Tap" : "Click";
    const none = !this.rod.bait
      ? ". No bait or lure slots."
      : this.rod.lures === 0
        ? ". No lure slot."
        : "";
    add(this.rod.id, undefined, `${this.rod.name}${none}`);
    if (!this.rod.bait) return;
    const b = rig.bait;
    add(
      b?.id,
      b?.count,
      b
        ? `${baitById(b.id)?.name} x${b.count}`
        : `No bait. ${press} to fit some from your backpack.`,
      () => this.cycleBait(),
    );
    for (let i = 0; i < this.rod.lures; i++) {
      const l = rig.lures[i];
      add(
        l?.id,
        l?.left,
        l
          ? `${lureById(l.id)?.name}: ${l.left} casts left.${i === rig.lures.length - 1 ? ` ${press} to take off.` : ""}`
          : `No lure. ${press} to fit one.`,
        l
          ? i === rig.lures.length - 1
            ? () => this.dropLure()
            : undefined
          : () => this.addLure(),
      );
    }
    this.slotWords[this.slotAt]?.focus(true);
  }

  /** The way to pass the time, while it is of use. */
  private waiter!: ReturnType<typeof button>;
  private stop!: ReturnType<typeof button>;

  private fit(refusal: string | undefined, done: string): void {
    this.info.setText(refusal ?? done);
    this.showRig();
  }

  private cycleBait(): void {
    if (!this.fitting || !this.rod.bait) return;
    const g = this.state;
    const rig = g.tackle.rig(this.rod.id);
    const owned = BAITS.filter(
      (b) =>
        (!b.sea || this.cfg.kind === "sea") &&
        (g.inventory.count(b.id) > 0 || rig.bait?.id === b.id),
    );
    const at = owned.findIndex((b) => b.id === rig.bait?.id);
    const next = owned[at + 1];
    if (next) {
      if (rig.bait?.id === next.id) return;
      return this.fit(
        equipBait(g.tackle, g.inventory, this.rod, next.id),
        `${next.name} fitted.`,
      );
    }
    if (at >= 0 || owned.length === 0)
      this.fit(
        removeBait(g.tackle, g.inventory, this.rod),
        owned.length === 0
          ? "You have no bait. The fisher sells it."
          : "Bait taken off.",
      );
  }

  private addLure(): void {
    if (!this.fitting || this.rod.lures === 0) return;
    const g = this.state;
    const rig = g.tackle.rig(this.rod.id);
    const next = LURES.find(
      (l) =>
        g.inventory.count(l.id) > 0 && !rig.lures.some((x) => x.id === l.id),
    );
    if (!next)
      return this.fit("You have no other lure. The fisher sells them.", "");
    this.fit(
      equipLure(g.tackle, g.inventory, this.rod, next.id),
      `${next.name} fitted: ${next.text}`,
    );
  }

  private dropLure(): void {
    if (!this.fitting || this.rod.lures === 0) return;
    const g = this.state;
    const rig = g.tackle.rig(this.rod.id);
    if (rig.lures.length === 0) return;
    this.fit(
      removeLure(g.tackle, g.inventory, this.rod, rig.lures.length - 1),
      "Lure taken off.",
    );
  }

  /** Tiles out to where the line lies. */
  private spot = 0;

  /** Said before the cast costs bait: that nothing swims here now, and from when something does. */
  private emptyWater(): string | undefined {
    const c = this.conditions();
    return c && emptyWaterLine(this.cfg.kind ?? "river", c);
  }

  /** What the fish go by now, where the panel can know it. */
  private conditions() {
    const { ice, pier, guest } = this.cfg;
    if (ice || pier || guest) return undefined;
    const g = this.state;
    return {
      season: dateOf(g.day.clock.day).season,
      minutes: g.day.clock.minutes,
      raining: isRaining(g.weather),
      ...legendGates(g, this.rod.id),
    };
  }

  /**
   * The minutes until the fish come, when they do soon. The clock stands while the panel is open, so a player told
   * "from 8:00" stood there and nothing changed (note 148, player m14). Not with others: their clock runs on.
   */
  private toWait(): number | undefined {
    const c = this.conditions();
    if (!c || currentSession()) return undefined;
    const from = nextBites(this.cfg.kind ?? "river", c);
    const n = from === undefined ? undefined : from - c.minutes;
    return n !== undefined && n <= WAIT_FOR_FISH ? n : undefined;
  }

  private waitForFish(): void {
    const n = this.phase === "aim" ? this.toWait() : undefined;
    if (n === undefined) return;
    this.state.day.act(0, n);
    (this.scene.get("farm") as FarmScene).drawHud();
    this.showAim();
    this.info.setText("You wait by the water. Now the fish are out.");
  }

  /** Where a cast let go now would land. */
  private lands(): number | undefined {
    return landing(
      this.cfg.water,
      this.rod.range,
      Math.min(this.charge, 1),
      this.assist,
      this.cfg.ice !== undefined,
    );
  }

  private get track(): typeof TRACK {
    return { ...TRACK, x: this.left + TRACK.x };
  }

  private cast(): void {
    const cost = toolEnergy(
      this.state.meals,
      castEnergy(this.state.skills.level("fishing")),
      this.state.day.clock,
    );
    if (this.state.day.energy.current - cost <= ENERGY_FLOOR) {
      this.text.setText(TOO_TIRED_TO_CAST);
      this.charge = 0;
      return;
    }
    const spot = this.lands();
    if (spot === undefined) {
      this.text.setText("There is no water in reach. Turn to it and cast.");
      this.charge = 0;
      return;
    }
    this.spot = spot;
    this.slotAt = -1;
    this.distance = distanceShare(spot, this.rod.range);
    this.pose("out");
    const g = this.state;
    const { season } = dateOf(g.day.clock.day);
    this.tutorial = g.fishing.total === 0;
    const base = g.tackle.effects(this.rod.id, this.cfg.kind === "sea");
    // A floated lantern's luck lifts the rare bites until morning (placeholder).
    const fx = { ...base, rare: base.rare * luckRare(g) };
    this.effects = fx;
    this.pending = bite(
      this.cfg.kind ?? "river",
      {
        season,
        // The pier draws the night odds from 17:00 to 23:00 (note 14).
        minutes: this.cfg.pier ? PIER_NIGHT_MINUTES : g.day.clock.minutes,
        raining: isRaining(g.weather),
        ...legendGates(g, this.rod.id),
      },
      Math.random,
      this.tutorial,
      fx,
    );
    if (this.cfg.ice)
      this.pending = iceBite(this.pending, this.tutorial, Math.random);
    if (this.cfg.pier)
      this.pending = pierBite(
        this.pending,
        this.tutorial,
        Math.random,
        luckRare(g),
      );
    // A cast takes game time, win or lose, and spends the bait and a lure cast.
    g.day.act(cost, CAST_MINUTES);
    // The clock stood at 7:10 through a whole morning's fishing (note 148, player m12).
    (this.scene.get("farm") as FarmScene).drawHud();
    const gone = g.tackle.spend(this.rod.id);
    this.phase = "wait";
    audio.sfx("fish.cast");
    this.time.delayedCall(380, () => audio.sfx("fish.splash"));
    const [lo, hi] = WAIT;
    this.timer = (lo + Math.random() * (hi - lo)) * fx.wait;
    this.text.setText(
      this.tutorial
        ? `Waiting for a bite. ${this.touch ? "Tap" : "Press"} when the ! shows.`
        : "Waiting for a bite.",
    );
    this.info.setText(gone.length ? `${gone.join(" and ")} used up.` : "");
    this.showRig();
    this.draw();
  }

  private biteArrives(): void {
    if (this.pending.kind === "none") {
      this.text.setText(this.emptyWater() ?? "Nothing is biting.");
      this.lostRemote();
      return this.rest();
    }
    this.phase = "hook";
    audio.sfx("fish.bite");
    this.timer = HOOK_WINDOW[this.assist > 0 ? 1 : 0];
    this.bang.setVisible(true);
    const b = this.pending;
    // The Sounding Float names what is on the line.
    this.text.setText(
      this.effects.sounding
        ? `A bite! It feels like a ${b.kind === "fish" ? b.fish.name : b.kind === "trash" || b.kind === "find" ? "Something heavy" : "Pearl Lobster"}.`
        : !this.tutorial
          ? "A bite!"
          : this.touch
            ? "A bite! Tap now!"
            : "A bite! Press now!",
    );
  }

  /** Back to the cast after a miss. A short pause so the message can be read. */
  private rest(): void {
    this.phase = "result";
    // The finger still on the bar cast again before the catch was read (note 148, player 30).
    this.late = LATE;
    this.bang.setVisible(false);
    this.showRig();
    this.draw();
  }

  private hooked(): void {
    this.bang.setVisible(false);
    const b = this.pending;
    if (this.cfg.guest) return this.hookedRemote(b);
    if (b.kind === "lobster") return this.landPearlLobster();
    if (b.kind === "trash") return this.landTrashCatch(b.item);
    if (b.kind === "find") return this.landFindCatch(b.item);
    if (b.kind !== "fish") return;
    if (this.assist === 2) {
      // The fight is skipped: no bar, and never a perfect catch.
      return this.land(b.fish.id, false);
    }
    this.startFight(b.fish);
  }

  /** A guest's hook: only a fish has a bar; the rest are hauled in and the host lands them. */
  private hookedRemote(b: Bite): void {
    if (b.kind === "fish" && this.assist !== 2) return this.startFight(b.fish);
    this.report({ perfect: false });
    audio.sfx(b.kind === "fish" ? "fish.catch" : "item.pickup");
    this.text.setText(
      b.kind === "fish"
        ? `You land ${withArticle(b.fish.name)}.`
        : b.kind === "lobster"
          ? "A Pearl Lobster! A rare catch."
          : b.kind === "none"
            ? "Nothing is on the line."
            : `You pull in ${itemById(b.item)?.name ?? b.item}.`,
    );
    this.info.setText(this.backWords);
    this.rest();
  }

  private startFight(fish: FishDef): void {
    const b = { fish };
    this.phase = "fight";
    // A chest may show in the bar: with the Magpie Hook, or for a Treasure finder.
    const chance = treasureChance(
      this.state.skills,
      TREASURE_CHANCE,
      this.effects.treasure,
    );
    // A guest's chest is the host's roll: the host pays it.
    if (this.cfg.guest) this.chestPrize = this.cfg.guest.chest;
    else
      this.chestPrize =
        chance > 0 && Math.random() < chance
          ? pickTreasure(this.state.skills.level("fishing"), Math.random)
          : undefined;
    this.fight = new Fight(
      {
        behaviour: b.fish.behaviour,
        difficulty: b.fish.difficulty,
        width: barWidth(
          this.rod,
          this.assist,
          this.effects.bar +
            mealBonus(this.state.meals, "fish", this.state.day.clock),
        ),
        assist: this.assist,
        tutorial: this.tutorial,
        legend: b.fish.rarity === "legend",
        chest: this.chestPrize !== undefined,
      },
      Math.random,
    );
    const chest = this.chestPrize
      ? "A chest may show in the bar: fetch it too."
      : "";
    this.text.setText(
      this.tutorial
        ? `Keep the bar on the fish! ${this.barWords} ${chest}`
        : chest,
    );
  }

  /** For a guest: a tablet has no key cap to say how the screen is left. */
  private get backWords(): string {
    return this.touch ? "Tap to go back to the bank." : "";
  }

  /** Trash is hauled in with no bar (note 21). */
  private reel = 0;

  private landTrashCatch(item: string): void {
    audio.sfx("item.pickup");
    const r = landTrash(this.state, this.cfg.at, item);
    this.text.setText(
      `You pull in ${itemById(item)?.name ?? item}. Trash.${r.dropped ? ` ${AT_FEET}` : ""}${r.levelUp ? ` Fishing is now level ${r.levelUp}.` : ""}`,
    );
    this.info.setText("The recycler turns trash into useful things.");
    this.rest();
  }

  /** A water plant or jelly is lifted with no bar (note 93). */
  private landFindCatch(item: string): void {
    audio.sfx("item.pickup");
    const r = landFind(this.state, this.cfg.at, item);
    this.text.setText(
      `You lift ${itemById(item)?.name ?? item} from the water.${r.dropped ? ` ${AT_FEET}` : ""}${r.levelUp ? ` Fishing is now level ${r.levelUp}.` : ""}`,
    );
    this.info.setText("");
    this.rest();
  }

  /** The Pearl Lobster takes the line without a fight (note 21). */
  private landPearlLobster(): void {
    audio.sfx("fish.catch");
    const r = landLobster(this.state, this.cfg.at, this.distance, Math.random);
    this.text.setText(
      `A Pearl Lobster! A rare catch.${r.quality === "normal" ? "" : ` ${QUALITY_LABEL[r.quality]} quality.`}${r.dropped ? ` ${AT_FEET}` : ""}${r.levelUp ? ` Fishing is now level ${r.levelUp}.` : ""}`,
    );
    this.info.setText("");
    this.rest();
  }

  private land(id: string, perfect: boolean, chest = false): void {
    const b = this.pending;
    if (b.kind !== "fish" || b.fish.id !== id) return;
    if (this.cfg.guest) {
      // The host lands it; this screen only says how the fight went.
      const got = chest ? this.chestPrize : undefined;
      this.report({ perfect, ...(got ? { chest: true } : {}) });
      audio.sfx("fish.catch");
      this.text.setText(
        `You caught ${withArticle(b.fish.name)}!${perfect ? "\nA perfect catch!" : ""}${got ? `\n${treasureText(got)}` : ""}`,
      );
      this.info.setText(this.backWords);
      return this.rest();
    }
    const g = this.state;
    audio.sfx("fish.catch");
    const r = landFish(g, b.fish, {
      perfect,
      distance: this.distance,
      random: Math.random,
      at: this.cfg.at,
    });
    if (this.cfg.ice) {
      noteHoleCatch(this.cfg.ice, this.cfg.kind, true);
      // The host's own hole catch counts in the shared contest (a guest's is counted by the host's cast, note 111).
      const net = currentSession();
      if (net instanceof HostSession && this.cfg.kind === "forest-lake")
        net.world.festival.iceCatch(net.localId);
    }
    const pearl = this.cfg.pier && rollPearl(g, this.cfg.at, Math.random);
    // The chest pays only when it was fetched as well as the fish.
    const prize = chest ? this.chestPrize : undefined;
    if (prize) giveTreasure(g, prize, this.cfg.at);
    // A fetched chest may hold a library page (note 144).
    const page = prize ? findPage(g, "chest", Math.random) : undefined;
    if (page) this.showPage(page);
    this.text.setText(
      [
        this.describe(r),
        pearl ? "A pearl was caught in the line! A rare find." : "",
        prize ? treasureText(prize) : "",
      ]
        .filter((l) => l)
        .join("\n"),
    );
    this.info.setText(
      this.state.fishing.total === 1 && r.first
        ? `The first catch is always an easy one. ${this.touch ? "Tap to cast again." : "Cast again with Space."}`
        : "",
    );
    this.rest();
  }

  /** Lay the found page over the water; closing it comes back here. */
  private showPage(id: string): void {
    this.scene.launch("lore", { id, over: "fishing" });
    this.scene.bringToTop("lore");
    this.scene.pause();
  }

  private describe(r: CatchResult): string {
    const lines = [
      r.fish.rarity === "legend"
        ? `A legend! You caught ${r.fish.name}! ${r.length} cm.`
        : `You caught ${withArticle(r.fish.name)}! ${r.length} cm.`,
      r.quality === "normal" ? "" : `${QUALITY_LABEL[r.quality]} quality.`,
      r.perfect ? "A perfect catch!" : "",
      r.first ? "First catch!" : r.record ? "New record!" : "",
      `+${r.xp} fishing XP.`,
      r.levelUp ? `Fishing is now level ${r.levelUp}.` : "",
      r.dropped ? AT_FEET : "",
    ];
    return lines.filter((l) => l).join("\n");
  }

  update(_time: number, delta: number): void {
    // A long catch report ran into the line below it (note 148, player m22).
    this.info.y = Math.max(INFO_Y, this.text.y + this.text.height + 6);
    this.showKeys();
    const dt = Math.min(delta / 1000, 0.05);
    this.late = Math.max(0, this.late - dt);
    if (this.phase === "aim" && this.held && this.assist === 0)
      this.charge = Math.min(this.charge + dt / CHARGE_SECONDS, 1);
    else if (this.phase === "wait") {
      this.timer -= dt;
      if (this.timer <= 0) this.biteArrives();
    } else if (this.phase === "hook") {
      this.timer -= dt;
      if (this.timer <= 0) {
        this.bang.setVisible(false);
        audio.sfx("fish.lost");
        this.late = LATE;
        this.text.setText(
          this.tutorial
            ? `It got away. ${this.touch ? "Tap" : "Press"} as soon as the ! shows.`
            : "It got away.",
        );
        this.lostRemote();
        this.rest();
      }
    } else if (this.phase === "fight" && this.fight) {
      this.fight.step(dt, this.held, Math.random);
      this.reel += dt;
      if (this.held && this.reel >= 0.2) {
        this.reel = 0;
        audio.sfx("fish.reel");
      }
      if (this.fight.state === "caught" && this.pending.kind === "fish")
        this.land(
          this.pending.fish.id,
          this.fight.perfect,
          this.fight.chestGot,
        );
      else if (this.fight.state === "lost") {
        audio.sfx("fish.lost");
        this.text.setText("It got away.");
        this.lostRemote();
        this.rest();
      }
    }
    this.draw();
  }

  private draw(): void {
    const m = this.meter;
    m.clear();
    if (this.phase === "aim" && this.charge > 0) {
      const { x, y, w, h } = this.track;
      m.fillStyle(COLOR.ink, 0.35).fillRect(x, y, w, h);
      const up = h * this.charge;
      m.fillStyle(COLOR.gold, 1).fillRect(x, y + h - up, w, up);
    }
    const line = this.phase === "aim" ? "aim" : "out";
    (this.scene.get("farm") as FarmScene).drawCast(
      this.phase === "result" ? undefined : line,
      this.phase === "aim" ? (this.lands() ?? 0) : this.spot,
      this.phase === "hook",
    );
    const f = this.fight;
    if (this.phase !== "fight" || !f) return;
    const { x, y, w, h } = this.track;
    m.fillStyle(0x1b4f7a, 1).fillRect(x, y, w, h);
    const bar = f.setup.width * h;
    m.fillStyle(0x6fcf6a, 0.8).fillRect(x, y + h - f.barPos * h - bar, w, bar);
    if (f.chestShown && f.chestAt !== undefined) {
      const ch = CHEST.size * h;
      m.fillStyle(0xb5651d, 1).fillRect(
        x + 4,
        y + h - f.chestAt * h - ch / 2,
        w - 8,
        ch,
      );
      m.fillStyle(0xffe9a0, 1).fillRect(
        x - 12,
        y + h * (1 - f.chestProgress),
        6,
        h * f.chestProgress,
      );
    }
    // Whole inside the track, also at its ends.
    const fy = Phaser.Math.Clamp(y + h - f.fishPos * h, y + 9, y + h - 9);
    m.fillStyle(0xffd34a, 1).fillCircle(x + w / 2, fy, 9);
    if (f.setup.legend) {
      // The crown of a legend: three points over the fish.
      const cx = x + w / 2;
      m.fillStyle(0xfff3b0, 1).fillTriangle(
        cx - 9,
        fy - 10,
        cx - 9,
        fy - 20,
        cx - 3,
        fy - 13,
      );
      m.fillTriangle(cx - 5, fy - 13, cx, fy - 24, cx + 5, fy - 13);
      m.fillTriangle(cx + 3, fy - 13, cx + 9, fy - 20, cx + 9, fy - 10);
      m.fillRect(cx - 9, fy - 12, 18, 4);
    }
    m.fillStyle(COLOR.ink, 0.35).fillRect(x + w + 16, y, 14, h);
    m.fillStyle(COLOR.gold, 1).fillRect(
      x + w + 16,
      y + h * (1 - f.progress),
      14,
      h * f.progress,
    );
  }

  private close(): void {
    (this.scene.get("farm") as FarmScene).drawCast(undefined, 0);
    this.pose(undefined);
    this.scene.stop();
    this.scene.resume("farm");
  }
}
