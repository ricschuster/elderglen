import type { FarmScene } from "./FarmScene";
import { audio } from "../audio/engine";
import { itemById, MAKE_ROOM } from "../core/items";
import { castFishById } from "../core/roomplay";
import { currentSession, GuestSession, HostSession } from "../net/session";
import type { ServerMsg } from "../core/protocol";
import Phaser from "phaser";
import { besideFarmer, type Box } from "../core/besidefarmer";
import { actionFor, keyLabel, type Bindings } from "../core/bindings";
import { dateOf } from "../core/calendar";
import {
  CAST_MINUTES,
  CHEST,
  castEnergy,
  Fight,
  barWidth,
  bite,
  distanceShare,
  emptyWaterLine,
  landFish,
  landing,
  rodById,
  type Assist,
  type Bite,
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
  giveTreasure,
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
import { QUALITY_TINT, type Quality } from "../core/quality";
import type { GameState } from "../core/save";
import { MENU_H, MENU_W } from "../core/view";
import type { WaterKind } from "../core/map";
import { mealBonus, toolEnergy } from "../core/meals";
import { STATE_KEY } from "./state";
import { loadDeviceSettings } from "./storage";
import { COLOR, INK, TEXT, fontPx, resizeBox, tipBox } from "./ui-kit";
import { itemIcon } from "./ui-items";
import { keyboardLast, keyIsDown, lastKey } from "./input-mode";
import { picture } from "./pixel-marks";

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
   * A guest's round (note 109, "Fishing"): the water tile the line goes to. The cast goes to the host, which
   * rolls the bite, and the scene tells it how the fight went (`catch`). It lands nothing in the guest's copy:
   * the pack changes when the host's answer arrives.
   */
  guest?: { map: string; x: number; y: number };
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

/** `card`: the catch is shown until a press. `done`: over, and only the release of a press is awaited. */
type Phase = "aim" | "wait" | "hook" | "fight" | "card" | "done";

type HostBite = Extract<ServerMsg, { t: "bite" }>;

/** Seconds the charge takes to reach full power. */
const CHARGE_SECONDS = 1.2;
/** The wait for a bite, in seconds, before bait and lures shorten it. */
const WAIT: [number, number] = [1.5, 4.5];
/** The window to hook a bite, in seconds, wider with assist. */
const HOOK_WINDOW = [2, 3.5] as const;
/** For this long after a fish got away, or a card came up, a press does nothing (note 148, players 29 and 30). */
const LATE = 0.8;

const LOBSTER = "pearl-lobster";
/** How many stars the card shows. */
const STARS: Record<Quality, number> = {
  normal: 0,
  silver: 1,
  gold: 2,
  hearthsilver: 3,
};

/** The catch bar: its frame, and in it the chest's meter, the track and the catch meter. */
const BAR = { w: 84, h: 264 };
const TRACK = { x: 24, y: 16, w: 30, h: 232 };
/** The float, and the farmer's figure, in world pixels: nothing may stand on the first. */
const FLOAT = 9;
const FIGURE = { w: 18, h: 34 };
/** Room between a piece and the window's edge. */
const EDGE = 8;
/** The power bar over the farmer. */
const POWER = { w: 84, h: 16 };
/** The card: its picture, its rim and the height of a row. */
const CARD = { icon: 48, pad: 16, gap: 12, row: 24 };
const AMBER = 0xe09243;

interface Caught {
  item: string;
  length?: number;
  quality?: Quality;
  perfect?: boolean;
  first?: boolean;
  record?: boolean;
  legend?: boolean;
}

/**
 * One round of fishing on the water (notes 21 and 168): hold to charge and let go to cast, wait for the bite, press
 * to hook it, then hold to lift the bar and keep it on the fish until the meter fills. There is no panel: everything
 * stands at the farmer and the float, and after the round the farm runs again. The rules are in `core/fishing.ts`;
 * this scene reads the input and draws. The farm, and with it the clock, is paused behind it.
 */
export class FishingScene extends Phaser.Scene {
  private state!: GameState;
  private cfg!: FishingData;
  private rod!: RodDef;
  private assist: Assist = 0;
  private bindings!: Bindings;
  private phase: Phase = "aim";
  /** The press that is down now: a key's code or a pointer's id. */
  private holder: string | number | undefined;
  private late = 0;
  private charge = 0;
  private timer = 0;
  private reel = 0;
  private pending: Bite = { kind: "none" };
  /** What the host says is on a guest's line. */
  private hostBite: HostBite | undefined;
  /** Tiles out to where the line lies, and that as a share of the rod's range. */
  private spot = 0;
  private distance = 0;
  private fight: Fight | undefined;
  private tutorial = false;
  /** What the chest in this fight holds, when one appears. */
  private chestPrize: Treasure | undefined;
  /** What the rig did to the cast in flight. */
  private effects!: Effects;
  /** What to say on the farm when the round is over. */
  private said: { text: string; item?: string }[] = [];
  /** Where the ring or the float was last, in world pixels. */
  private float: { x: number; y: number } | undefined;

  private frame!: Phaser.GameObjects.NineSlice;
  private meter!: Phaser.GameObjects.Graphics;
  private bang!: Phaser.GameObjects.Text;
  /** What the Sounding Float feels, beside the "!". */
  private feel: Phaser.GameObjects.Image | undefined;
  private card: Phaser.GameObjects.Container | undefined;
  private teachBox!: Phaser.GameObjects.NineSlice;
  private teachText!: Phaser.GameObjects.Text;

  constructor() {
    super("fishing");
  }

  init(data: FishingData): void {
    this.cfg = data;
  }

  private get farm(): FarmScene {
    return this.scene.get("farm") as FarmScene;
  }

  create(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.rod = rodById(this.cfg.rod)!;
    const settings = loadDeviceSettings();
    this.assist = settings.fishingAssist;
    this.bindings = settings.bindings;
    this.phase = "aim";
    this.late = this.charge = this.reel = this.spot = 0;
    this.fight = this.chestPrize = this.hostBite = undefined;
    this.card = this.feel = this.float = undefined;
    this.said = [];
    this.tutorial = this.state.fishing.total === 0;
    this.frame = tipBox(this, 0, 0, BAR.w, BAR.h).setVisible(false);
    this.meter = this.add.graphics();
    this.bang = this.add
      .text(0, 0, "!", {
        ...fontPx(6),
        color: "#ffd34a",
        stroke: INK.outline,
        strokeThickness: 8,
      })
      .setOrigin(0.5, 1)
      .setVisible(false);
    this.teachBox = tipBox(this, 0, 0, 40, 44).setVisible(false);
    this.teachText = this.add
      .text(0, 0, "", TEXT.body)
      .setOrigin(0.5)
      .setVisible(false);
    // A press anywhere is the one input, by pointer or by key.
    this.input.on("pointerdown", (p: Phaser.Input.Pointer) => this.press(p.id));
    this.input.keyboard?.on("keydown", (e: KeyboardEvent) => this.key(e));
    const net = currentSession();
    if (this.cfg.guest && net instanceof GuestSession) {
      const onBite = (b: HostBite): void => void (this.hostBite = b);
      net.onBite = onBite;
      this.events.once("shutdown", () => {
        if (net.onBite === onBite) net.onBite = undefined;
      });
    }
    this.pose("back");
    this.holder = this.openingPress();
    if (this.assist > 0 || !this.stillDown()) this.cast();
  }

  /**
   * The press that opened the round charges it (note 168), and it is often still down on the farm's own key or button.
   * With none down it was a quick tap, or a tap the farmer first walked after: a short cast.
   */
  private openingPress(): string | number | undefined {
    const code = lastKey();
    if (code !== undefined) return this.works(code) ? code : undefined;
    return this.input.manager.pointers
      .filter((p) => p.isDown)
      .sort((a, b) => b.downTime - a.downTime)[0]?.id;
  }

  /** Use, Action and Space work the rod. */
  private works(code: string): boolean {
    const does = actionFor(this.bindings, code);
    return code === "Space" || does === "use" || does === "action";
  }

  private get held(): boolean {
    return this.holder !== undefined;
  }

  /** Asked each frame, as a release can fall where no scene hears it. */
  private stillDown(): boolean {
    const h = this.holder;
    if (typeof h === "string") return keyIsDown(h);
    return this.input.manager.pointers.some((p) => p.id === h && p.isDown);
  }

  private key(e: KeyboardEvent): void {
    if (e.repeat) return;
    if (e.code === "Escape") {
      if (this.phase === "done") return;
      this.holder = e.code;
      if (this.phase === "aim" || this.phase === "card") this.end();
      else this.missed(this.phase === "fight" ? "It got away." : undefined);
    } else if (this.phase === "card" || this.works(e.code)) {
      e.preventDefault();
      this.press(e.code);
    }
  }

  private press(by: string | number): void {
    if (this.held) return;
    this.holder = by;
    if (this.phase === "wait") {
      // The host is still to say what bit: its answer would land in the next round.
      if (this.cfg.guest && !this.hostBite) return;
      this.missed();
    } else if (this.phase === "hook") this.hooked();
    else if (this.phase === "card" && this.late <= 0) this.end();
  }

  private release(): void {
    this.holder = undefined;
    if (this.phase === "aim") this.cast();
  }

  /** The farmer holds the rod back, then out with the line (note 146 G2). */
  private pose(held: "back" | "out" | undefined): void {
    this.farm.showRod(this.cfg.rod, held);
  }

  private say(text: string, item?: string): void {
    this.said.push(item ? { text, item } : { text });
  }

  /** Tell the host how the line came in (a guest's round only). */
  private report(result: {
    perfect?: boolean;
    miss?: boolean;
    chest?: boolean;
  }): void {
    const net = currentSession();
    if (this.cfg.guest && net instanceof GuestSession)
      net.sendIntent({ kind: "catch", ...result });
  }

  /** Why nothing bit, where the water has an hour for it. */
  private emptyWater(): string | undefined {
    const { ice, pier, guest, kind } = this.cfg;
    if (ice || pier || guest) return undefined;
    const g = this.state;
    return emptyWaterLine(kind ?? "river", {
      season: dateOf(g.day.clock.day).season,
      minutes: g.day.clock.minutes,
      raining: isRaining(g.weather),
      ...legendGates(g, this.rod.id),
    });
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

  private cast(): void {
    const spot = this.lands();
    if (spot === undefined) return this.end();
    this.spot = spot;
    this.distance = distanceShare(spot, this.rod.range);
    this.phase = "wait";
    this.pose("out");
    audio.sfx("fish.cast");
    this.time.delayedCall(380, () => audio.sfx("fish.splash"));
    if (this.cfg.guest) return this.castRemote(this.cfg.guest);
    const g = this.state;
    const { season } = dateOf(g.day.clock.day);
    const sea = this.cfg.kind === "sea";
    const base = g.tackle.effects(this.rod.id, sea);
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
    const cost = toolEnergy(
      g.meals,
      castEnergy(g.skills.level("fishing")),
      g.day.clock,
    );
    g.day.act(cost, CAST_MINUTES);
    // The clock stood at 7:10 through a whole morning's fishing (note 148, player m12).
    this.farm.drawHud();
    for (const name of g.tackle.spend(this.rod.id, sea)) {
      const bait = BAITS.find((b) => b.name === name);
      const item = bait ?? LURES.find((l) => l.name === name);
      this.say(`${name} ${bait ? "used up" : "worn out"}.`, item?.id);
    }
    this.startWait(fx.wait);
  }

  private startWait(share: number): void {
    const [lo, hi] = WAIT;
    this.timer = (lo + Math.random() * (hi - lo)) * share;
  }

  /** A guest's line goes to the host, which spends the energy and rolls the bite. */
  private castRemote(at: NonNullable<FishingData["guest"]>): void {
    this.effects = PLAIN_RIG;
    this.startWait(1);
    const net = currentSession();
    if (!(net instanceof GuestSession)) return this.end();
    net.ask(
      { kind: "cast", ...at, rod: this.cfg.rod, distance: this.distance },
      (why) => {
        if (why === undefined || this.phase !== "wait") return;
        this.say(why.endsWith(".") ? why : `The host said no: ${why}.`);
        this.end();
      },
    );
  }

  /** What the host put on a guest's line. */
  private takeHostBite(b: HostBite): void {
    const fish = b.kind === "fish" ? castFishById(b.item ?? "") : undefined;
    if (b.kind === "fish")
      this.pending = fish ? { kind: "fish", fish } : { kind: "none" };
    else if (b.kind === "trash" || b.kind === "find")
      this.pending = { kind: b.kind, item: b.item ?? "" };
    else this.pending = { kind: b.kind };
    this.chestPrize = b.chest;
  }

  private biteArrives(): void {
    if (this.cfg.guest) {
      if (!this.hostBite) return;
      this.takeHostBite(this.hostBite);
    }
    const b = this.pending;
    if (b.kind === "none")
      return this.missed(this.emptyWater() ?? "Nothing is biting.");
    this.phase = "hook";
    audio.sfx("fish.bite");
    this.timer = HOOK_WINDOW[this.assist > 0 ? 1 : 0];
    this.bang.setVisible(true);
    // The Sounding Float shows what is on the line.
    if (this.effects.sounding)
      this.feel = itemIcon(
        this,
        0,
        0,
        b.kind === "fish" ? b.fish.id : b.kind === "lobster" ? LOBSTER : b.item,
        32,
      );
  }

  /** The line comes back empty, with a word for why unless the player took it in. A guest's host drops it too. */
  private missed(line?: string): void {
    if (line) {
      audio.sfx("fish.lost");
      this.say(line);
      // The finger for the fish that got away cast again (note 148, player 29).
      this.farm.rodRest = performance.now() + LATE * 1000;
    }
    this.report({ miss: true });
    this.end();
  }

  /** The round is over. The farm runs on once the press that is down is let go, so it is no new press there. */
  private end(): void {
    this.phase = "done";
    this.bang.setVisible(false);
    this.feel?.setVisible(false);
    this.card?.setVisible(false);
    this.pose("back");
  }

  private hooked(): void {
    this.bang.setVisible(false);
    this.feel?.setVisible(false);
    const b = this.pending;
    // With the calmest fish the fight is skipped: no bar, and never a perfect catch.
    if (b.kind === "fish")
      return this.assist === 2
        ? this.land(b.fish, false, false)
        : this.startFight(b.fish);
    if (b.kind === "none") return this.missed("Nothing is biting.");
    const item = b.kind === "lobster" ? LOBSTER : b.item;
    audio.sfx(b.kind === "lobster" ? "fish.catch" : "item.pickup");
    if (this.cfg.guest) {
      this.report({ perfect: false });
      return this.showCard({ item });
    }
    // Trash and water finds are hauled in with no bar (notes 21 and 93), and the lobster comes without a fight.
    const g = this.state;
    const { at } = this.cfg;
    if (b.kind === "lobster") {
      const r = landLobster(g, at, this.distance, Math.random);
      this.sayLanded(r);
      return this.showCard({ item, quality: r.quality });
    }
    this.sayLanded(
      b.kind === "trash" ? landTrash(g, at, item) : landFind(g, at, item),
    );
    this.showCard({ item });
  }

  /** What a catch has to say beside its card. */
  private sayLanded(r: { dropped: boolean; levelUp?: number }): void {
    if (r.levelUp) this.say(`Fishing is now level ${r.levelUp}.`);
    if (r.dropped) this.say(AT_FEET);
  }

  private startFight(fish: FishDef): void {
    this.phase = "fight";
    // A chest may show in the bar: with the Magpie Hook, or for a Treasure finder. A guest's is the host's roll.
    if (!this.cfg.guest) {
      const chance = treasureChance(
        this.state.skills,
        TREASURE_CHANCE,
        this.effects.treasure,
      );
      this.chestPrize =
        chance > 0 && Math.random() < chance
          ? pickTreasure(this.state.skills.level("fishing"), Math.random)
          : undefined;
    }
    this.fight = new Fight(
      {
        behaviour: fish.behaviour,
        difficulty: fish.difficulty,
        width: barWidth(
          this.rod,
          this.assist,
          this.effects.bar +
            mealBonus(this.state.meals, "fish", this.state.day.clock),
        ),
        assist: this.assist,
        tutorial: this.tutorial,
        legend: fish.rarity === "legend",
        chest: this.chestPrize !== undefined,
      },
      Math.random,
    );
  }

  private land(fish: FishDef, perfect: boolean, chest: boolean): void {
    audio.sfx("fish.catch");
    // The chest pays only when it was fetched as well as the fish.
    const prize = chest ? this.chestPrize : undefined;
    const tell = (t: Treasure): void =>
      this.say(treasureText(t), t.kind === "trinket" ? t.item.id : undefined);
    if (this.cfg.guest) {
      // The host lands it; this screen only shows how the fight went.
      this.report({ perfect, ...(prize ? { chest: true } : {}) });
      if (prize) tell(prize);
      return this.showCard({ item: fish.id, perfect });
    }
    const g = this.state;
    const r = landFish(g, fish, {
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
    if (this.cfg.pier && rollPearl(g, this.cfg.at, Math.random))
      this.say("A pearl was caught in the line! A rare find.");
    if (prize) {
      giveTreasure(g, prize, this.cfg.at);
      tell(prize);
    }
    this.sayLanded(r);
    this.showCard({
      item: fish.id,
      length: r.length,
      quality: r.quality,
      perfect: r.perfect,
      first: r.first,
      record: r.record,
      legend: fish.rarity === "legend",
    });
    // A fetched chest may hold a library page (note 144).
    const page = prize ? findPage(g, "chest", Math.random) : undefined;
    if (page) this.showPage(page);
  }

  /** Lay the found page over the water; closing it comes back here. */
  private showPage(id: string): void {
    this.scene.launch("lore", { id, over: "fishing" });
    this.scene.bringToTop("lore");
    this.scene.pause();
  }

  /** The catch over the farmer: its picture, name, size and stars, and the marks it earned. Any press closes it. */
  private showCard(c: Caught): void {
    this.phase = "card";
    // The finger still on the bar closed it unread (note 148, player 30).
    this.late = LATE;
    this.pose("back");
    const { icon, pad, gap, row } = CARD;
    const x = pad + icon + gap;
    const words = (text: string, color: string) =>
      this.add.text(0, 0, text, { ...TEXT.body, color });
    type Piece = Phaser.GameObjects.Text | Phaser.GameObjects.Image;
    const name = itemById(c.item)?.name ?? c.item;
    const size: Piece[] = c.length
      ? [words(`${c.length} cm`, INK.inkSoft)]
      : [];
    const quality = c.quality ?? "normal";
    for (let i = 0; i < STARS[quality]; i++)
      size.push(
        this.add
          .image(0, 0, picture(this, "mark-star"))
          .setOrigin(0)
          .setScale(3)
          .setTint(QUALITY_TINT[quality]),
      );
    const marks: Piece[] = [];
    if (c.first) marks.push(words("New!", INK.good));
    else if (c.record) marks.push(words("Longest yet!", INK.good));
    if (c.perfect) marks.push(words("Perfect!", INK.gold));
    const rows = [
      [words(name, c.legend ? INK.gold : INK.ink)] as Piece[],
      size,
      marks,
    ].filter((r) => r.length > 0);
    const h = Math.max(icon, rows.length * row) + 2 * pad;
    const top = (h - rows.length * row) / 2;
    let right = x;
    rows.forEach((pieces, i) => {
      let at = x;
      for (const o of pieces) {
        o.setPosition(at, top + i * row);
        at += o.displayWidth + (o instanceof Phaser.GameObjects.Text ? gap : 4);
        right = Math.max(right, o.x + o.displayWidth);
      }
    });
    const w = Math.ceil((right + pad) / 4) * 4;
    const pic = itemIcon(this, pad + icon / 2, h / 2, c.item, icon);
    this.card = this.add
      .container(0, 0, [
        tipBox(this, 0, 0, w, h),
        ...(pic ? [pic] : []),
        ...rows.flat(),
      ])
      .setSize(w, h);
  }

  update(_time: number, delta: number): void {
    const dt = Math.min(delta / 1000, 0.05);
    if (this.held && !this.stillDown()) this.release();
    this.late = Math.max(0, this.late - dt);
    if (this.phase === "aim")
      this.charge = Math.min(this.charge + dt / CHARGE_SECONDS, 1);
    else if (this.phase === "wait") {
      this.timer -= dt;
      if (this.timer <= 0) this.biteArrives();
    } else if (this.phase === "hook") {
      this.timer -= dt;
      if (this.timer <= 0) this.missed("It got away.");
    } else if (this.phase === "fight" && this.fight) {
      this.fight.step(dt, this.held, Math.random);
      this.reel += dt;
      if (this.held && this.reel >= 0.2) {
        this.reel = 0;
        audio.sfx("fish.reel");
      }
      if (this.fight.state === "caught" && this.pending.kind === "fish")
        this.land(this.pending.fish, this.fight.perfect, this.fight.chestGot);
      else if (this.fight.state === "lost") this.missed("It got away.");
    }
    this.draw();
    if (this.phase === "done" && !this.held) this.close();
  }

  /** The step's one line, until the first fish is caught (note 168), in the words of the input in use. */
  private teaching(): string {
    if (!this.tutorial) return "";
    const key = keyboardLast() ? ` ${keyLabel(this.bindings.use ?? "")}` : "";
    const touch = loadDeviceSettings().profile === "touch";
    if (this.phase === "aim") return `Hold${key} to cast, let go to throw.`;
    if (this.phase === "wait" || this.phase === "hook")
      return `${key ? `Press${key}` : touch ? "Tap" : "Click"} when the ! shows.`;
    if (this.phase === "fight")
      return `Hold${key} to lift the bar. Keep it on the fish.`;
    return "";
  }

  /** A box of `w` by `h` world pixels round a place in the world, in this scene's units. */
  private boxAt(x: number, y: number, w: number, h: number): Box {
    const cam = this.farm.cameras.main;
    const { width, height } = this.scale.gameSize;
    const { zoom } = this.cameras.main;
    const k = cam.zoom / zoom;
    // By touch the world starts beside the toolbar, so its camera does not begin at the window's corner.
    const left = (cam.x - width / 2) / zoom + MENU_W / 2;
    const top = (cam.y - height / 2) / zoom + MENU_H / 2;
    return {
      x: (x - w / 2 - cam.worldView.x) * k + left,
      y: (y - h / 2 - cam.worldView.y) * k + top,
      w: w * k,
      h: h * k,
    };
  }

  /** The window clear of the toolbar, in this scene's units. */
  private get view(): Box {
    const { width, height } = this.scale.gameSize;
    const { zoom } = this.cameras.main;
    const { left, foot } = this.farm.hud.room;
    return {
      x: MENU_W / 2 - (width / 2 - left) / zoom + EDGE,
      y: MENU_H / 2 - height / 2 / zoom + EDGE,
      w: (width - left) / zoom - 2 * EDGE,
      h: (height - foot) / zoom - 2 * EDGE,
    };
  }

  private draw(): void {
    const { farm, phase } = this;
    const out = phase === "wait" || phase === "hook" || phase === "fight";
    const at = farm.drawCast(
      phase === "aim" ? "aim" : out ? "out" : undefined,
      phase === "aim" ? (this.lands() ?? 0) : this.spot,
      phase === "hook",
    );
    if (at) this.float = at;
    const view = this.view;
    const { x, y } = farm.pos;
    const me = this.boxAt(x, y - FIGURE.h / 2, FIGURE.w, FIGURE.h);
    const mid = Math.round(me.x + me.w / 2);
    this.meter.clear();
    if (phase === "aim") this.drawPower(mid, Math.max(view.y, me.y - 26));
    const head = Math.round(Math.max(view.y + 60, me.y));
    this.bang.setPosition(mid, head);
    this.feel?.setPosition(mid + 40, head - 30);
    this.drawTeaching(view);
    const float =
      this.float && this.boxAt(this.float.x, this.float.y, FLOAT, FLOAT);
    if (this.card) {
      const size = { w: this.card.width, h: this.card.height };
      const c = besideFarmer(size, view, me, float, farm.facing, "over");
      this.card.setPosition(c.x, c.y);
    }
    const fight = phase === "fight" ? this.fight : undefined;
    this.frame.setVisible(!!fight);
    if (!fight) return;
    const p = besideFarmer(BAR, view, me, float, farm.facing, "side");
    this.frame.setPosition(p.x, p.y);
    this.drawFight(fight, p.x + TRACK.x, p.y + TRACK.y);
  }

  private drawPower(mid: number, top: number): void {
    const { w, h } = POWER;
    const x = mid - w / 2;
    const y = Math.round(top);
    const full = Math.round((w - 6) * this.charge);
    this.meter
      .fillStyle(COLOR.outline, 1)
      .fillRect(x, y, w, h)
      .fillStyle(COLOR.light, 1)
      .fillRect(x + 3, y + 3, w - 6, h - 6)
      .fillStyle(AMBER, 1)
      .fillRect(x + 3, y + 3, full, h - 6);
  }

  private drawTeaching(view: Box): void {
    const words = this.teaching();
    this.teachBox.setVisible(!!words);
    this.teachText.setVisible(!!words).setText(words);
    if (!words) return;
    const w = Math.ceil(this.teachText.width / 4) * 4 + 32;
    const x = Math.round(view.x + (view.w - w) / 2);
    const foot = Math.round(view.y + view.h);
    resizeBox(this.teachBox.setPosition(x, foot - 44), w, 44);
    this.teachText.setPosition(x + w / 2, foot - 24);
  }

  private drawFight(f: Fight, x: number, y: number): void {
    const m = this.meter;
    const { w, h } = TRACK;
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
      m.fillStyle(AMBER, 1).fillRect(
        x - 10,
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
    m.fillStyle(COLOR.ink, 0.35).fillRect(x + w + 8, y, 10, h);
    m.fillStyle(COLOR.gold, 1).fillRect(
      x + w + 8,
      y + h * (1 - f.progress),
      10,
      h * f.progress,
    );
  }

  private close(): void {
    const { farm, said } = this;
    farm.drawCast(undefined, 0);
    this.pose(undefined);
    // The farm clears its line as it wakes, so this round's words come after that.
    farm.events.once("resume", () => {
      for (const { text, item } of said) farm.say(text, item);
    });
    this.scene.stop();
    this.scene.resume("farm");
  }
}
