import weaponData from "../content/weapons.json";
import { BUNDLES } from "./bundles";
import { Effects } from "./effects";
import { RINGS, bootsById, type KillBuff, type RingDef } from "./equipment";
import { itemById } from "./items";
import { splitQuality } from "./quality";
import {
  SLAYER_GOALS,
  creatureById,
  slayerKills,
  type Creature,
  type SlayerGoal,
} from "./creatures";
import type { Skills } from "./skills";
import { FACING_STEP, type Facing, type Vec } from "./movement";
import type { GameState } from "./save";
import { isToolId } from "./toolitems";

/**
 * Gentle combat (`docs/design/22_mines.md`, build slice 3, part one): one health
 * bar, weapons of three families, the training dummy, the trainer and the defeat
 * rule. Pure rules, free of Phaser. Every number is a placeholder (note 07).
 */

/** Health at the start, and per combat level. */
export const BASE_HEALTH = 100;
export const HEALTH_PER_LEVEL = 5;
/** Seconds of grace after a hit, so a hit never chains (note 22). */
export const GRACE_SECONDS = 1.5;
/** Assist halves damage taken (note 22). */
export const ASSIST_DAMAGE = 0.5;
/** Health restored by food as a share of its energy value (placeholder, note 22 leaves the share open). */
export const HEALTH_PER_ENERGY = 0.5;

/** Extra health the Steady profession gives, and the grace Nimble gives (note 22). */
export const STEADY_HEALTH = 25;
export const NIMBLE_GRACE = 2.5;

/** Level 10 combat professions (placeholders, note 22). */
export const BULWARK_HEALTH = 25;
export const HEAVY_HAND_BONUS = 0.15;
export const QUICKSTEP_FACTOR = 2 / 3;
export const LUCKY_STRIKE_CHANCE = 0.25;

export const maxHealth = (combatLevel = 0): number =>
  BASE_HEALTH + HEALTH_PER_LEVEL * combatLevel;

/** The most health the player can have: the combat level and the Steady profession. */
export const healthFor = (skills: Skills): number =>
  maxHealth(skills.level("combat")) +
  (skills.has("steady") ? STEADY_HEALTH : 0) +
  (skills.has("bulwark") ? BULWARK_HEALTH : 0);

/** Weapon damage with Heavy Hand's 15 percent (rounded, never below the base). */
export const weaponDamageFor = (skills: Skills, base: number): number =>
  skills.has("heavyhand")
    ? Math.max(base, Math.round(base * (1 + HEAVY_HAND_BONUS)))
    : base;

/** Seconds between swings: a third shorter with Quickstep. */
export const cooldownFor = (skills: Skills, base: number): number =>
  skills.has("quickstep") ? base * QUICKSTEP_FACTOR : base;

/**
 * Damage of one hit: Heavy Hand first, then Lucky Strike doubles it one time in
 * four. `random` is injectable, as every combat roll is. Only rolls with the
 * profession, so other farmers never spend a roll.
 */
export function hitDamageFor(
  skills: Skills,
  base: number,
  random: () => number,
): { damage: number; lucky: boolean } {
  const damage = weaponDamageFor(skills, base);
  const lucky = skills.has("luckystrike") && random() < LUCKY_STRIKE_CHANCE;
  return { damage: lucky ? damage * 2 : damage, lucky };
}

/** Seconds of grace after a hit: longer with the Nimble profession. */
export const graceFor = (skills: Skills): number =>
  skills.has("nimble") ? NIMBLE_GRACE : GRACE_SECONDS;

/** The one health bar. Not saved with a clock: grace is a moment of play. */
export class Health {
  current = BASE_HEALTH;
  max = BASE_HEALTH;
  /** Seconds of grace left. */
  grace = 0;
  /** Seconds of grace a hit gives. */
  graceLength = GRACE_SECONDS;

  /**
   * Take a hit. Nothing happens during grace. Assist halves the hit (rounded up,
   * so a hit is never free). Defense from boots comes off first, to a floor of
   * 1 (placeholder rule, note 37). Returns the health actually lost.
   */
  hurt(amount: number, assist = false, defense = 0): number {
    amount = Math.max(1, amount - defense);
    if (this.grace > 0 || this.down) return 0;
    const lost = Math.min(
      this.current,
      Math.max(1, Math.ceil(amount * (assist ? ASSIST_DAMAGE : 1))),
    );
    this.current -= lost;
    this.grace = this.graceLength;
    return lost;
  }

  tick(dt: number): void {
    this.grace = Math.max(0, this.grace - dt);
  }

  /**
   * Health a bad effect takes, ignoring grace, Defense and Assist. Never knocks
   * the player out when the health runs out (owner, 2026-11-12: a burn can defeat).
   * Returns what was lost.
   */
  drain(amount: number): number {
    const lost = Math.max(0, Math.min(amount, this.current));
    this.current -= lost;
    return lost;
  }

  heal(n: number): void {
    this.current = Math.min(this.current + n, this.max);
  }

  fill(): void {
    this.current = this.max;
    this.grace = 0;
  }

  get down(): boolean {
    return this.current <= 0;
  }

  get full(): boolean {
    return this.current >= this.max;
  }
}

export type WeaponFamily = "blade" | "club" | "sling";

export interface WeaponDef {
  id: string;
  name: string;
  /** A short label for the toolbar slot. */
  short: string;
  family: WeaponFamily;
  /** 0 is a starter, 1 copper. */
  tier: number;
  damage: number;
  /** Seconds between swings. */
  cooldown: number;
  /** Tiles. A sling shot flies this far. */
  reach: number;
  /** Degrees of the swing in front of the player. 0 for the sling's straight shot. */
  arc: number;
  /** Most creatures one swing can hit. */
  targets: number;
  /** What the smith dwarf asks to forge it. Starters are not forged. */
  forge?: { bar: string; bars: number; gold: number };
  /** What the smith dwarf sells it for in coin (placeholder, note 07). Forged tiers only. */
  price?: number;
}

export const WEAPONS = weaponData as WeaponDef[];
export const weaponById = (id: string): WeaponDef | undefined =>
  WEAPONS.find((w) => w.id === id);
export const isWeapon = (id: string): boolean => weaponById(id) !== undefined;
export const STARTERS = WEAPONS.filter((w) => w.tier === 0);
export const FORGED = WEAPONS.filter((w) => w.forge);

/** Half the body of a creature in pixels, so a swing that grazes its edge lands. */
const BODY = 6;
/** Where a tall body is measured (note 141): pixels above the feet, the usual point first. */
const TALL_POINTS = [6, 10, 14, 18, 22];
const BODY_POINT = [6];
/** How far either side of a sling shot's line still hits, in pixels. */
const SHOT_WIDTH = 6;

/**
 * The creatures one swing reaches, nearest first and no more than the weapon's
 * limit. A blade and a club hit the arc in front of the player. A sling shot
 * flies straight and hits the first creature on its line, along `aim` (a
 * direction from the player, any length) when given, else the faced way.
 */
export function swingTargets(
  w: WeaponDef,
  facing: Facing,
  at: Vec,
  creatures: Creature[],
  tileSize = 16,
  aim?: Vec,
): Creature[] {
  const len = aim ? Math.hypot(aim.x, aim.y) : 0;
  const f =
    w.family === "sling" && aim && len > 0
      ? { x: aim.x / len, y: aim.y / len }
      : FACING_STEP[facing];
  // The swing is centred on the body, a little above the feet.
  const from = { x: at.x, y: at.y - 6 };
  const hits: { c: Creature; d: number }[] = [];
  const half = ((w.arc / 2) * Math.PI) / 180;
  // How far off a point of a body is when the swing reaches it.
  const reaches = (x: number, y: number): number | undefined => {
    const dx = x - from.x;
    const dy = y - from.y;
    const along = dx * f.x + dy * f.y;
    const across = Math.abs(dx * f.y - dy * f.x);
    if (w.family === "sling")
      return along > 0 && along <= w.reach * tileSize && across <= SHOT_WIDTH
        ? along
        : undefined;
    const d = Math.hypot(dx, dy);
    if (d > w.reach * tileSize + BODY) return undefined;
    const angle = d === 0 ? 0 : Math.acos(Math.max(-1, Math.min(1, along / d)));
    // Close in, the angle is less exact: a creature at the feet is hit.
    return d > BODY && angle > half ? undefined : d;
  };
  for (const c of creatures) {
    const points = creatureById(c.kind)?.tall ? TALL_POINTS : BODY_POINT;
    let best: number | undefined;
    for (const up of points) {
      const d = reaches(c.x, c.y - up);
      if (d !== undefined && (best === undefined || d < best)) best = d;
    }
    if (best !== undefined) hits.push({ c, d: best });
  }
  hits.sort((a, b) => a.d - b.d);
  return hits.slice(0, w.targets).map((h) => h.c);
}

/** Smith forging: bars and gold, no wait (note 22). Returns an error line, or undefined when it worked. */
export function forgeWeapon(g: GameState, id: string): string | undefined {
  const w = weaponById(id);
  if (!w?.forge) return "She cannot forge that.";
  const { bar, bars, gold } = w.forge;
  if (g.inventory.count(bar) < bars)
    return `You need ${bars} ${itemById(bar)?.name.toLowerCase()}s.`;
  if (g.money < gold) return "Not enough money.";
  if (g.inventory.count(id) > 0) return "You already carry one.";
  g.inventory.remove(bar, bars);
  if (!g.inventory.add(id)) {
    g.inventory.add(bar, bars);
    return "Your backpack is full.";
  }
  g.money -= gold;
  return undefined;
}

/** The coin price of a forged weapon at the dwarf's shop, 0 when she does not sell it. */
export const weaponPrice = (w: WeaponDef): number => w.price ?? 0;

/**
 * The dwarf sells a forged tier for coin (owner, 2026-11-09). Returns an error
 * line, or undefined when it was bought.
 */
export function buyWeapon(g: GameState, id: string): string | undefined {
  const w = weaponById(id);
  if (!w?.price) return "She does not sell that.";
  if (g.inventory.count(id) > 0) return "You already carry one.";
  if (g.money < w.price) return "Not enough money.";
  if (!g.inventory.add(id)) return "Your backpack is full.";
  g.money -= w.price;
  return undefined;
}

/** The dwarf sells boots for coin (placeholder source, note 37). Returns an error line, or undefined when bought. */
export function buyBoots(g: GameState, id: string): string | undefined {
  const b = bootsById(id);
  if (!b) return "She does not sell that.";
  if (g.inventory.count(id) > 0 || g.equipment.wornBoots() === id)
    return "You already have a pair.";
  if (g.money < b.price) return "Not enough money.";
  if (!g.inventory.add(id)) return "Your backpack is full.";
  g.money -= b.price;
  return undefined;
}

/** True when the player carries the ring or wears it. */
function hasRing(g: GameState, id: string): boolean {
  return g.inventory.count(id) > 0 || g.equipment.worn().includes(id);
}

/** Rings the trainer sells for coin: the Defense +1 ring (note 94), which waits for the trainer's first meeting. */
export const SHOP_RINGS: RingDef[] = RINGS.filter((r) => r.shop);

/** Why a shop ring is not on offer yet, or undefined when it is. */
export function ringLocked(g: GameState, r: RingDef): string | undefined {
  if (!g.combat.trainerMet) return "Take a weapon first.";
  const floor = r.shop?.minFloor ?? 0;
  if (g.mines.deepest < floor) return `Reach floor ${floor} first.`;
  return undefined;
}

/** Buy a Defense ring at the trainer's counter. Returns an error line, or undefined when bought. */
export function buyRing(g: GameState, id: string): string | undefined {
  const r = SHOP_RINGS.find((x) => x.id === id);
  if (!r?.shop) return "She does not sell that.";
  const locked = ringLocked(g, r);
  if (locked) return locked;
  if (hasRing(g, id)) return "You already have one.";
  if (g.money < r.shop.price) return "Not enough money.";
  if (!g.inventory.add(id)) return "Your backpack is full.";
  g.money -= r.shop.price;
  return undefined;
}

/** Slayer rewards that are rings, with the goal that earns each (note 22). */
export const SLAYER_RINGS: RingDef[] = RINGS.filter((r) => r.slayer);

/** True once the kill tally meets the goal of a slayer ring. */
export function slayerRingEarned(g: GameState, r: RingDef): boolean {
  const goal = SLAYER_GOALS.find((s) => s.id === r.slayer);
  return !!goal && slayerKills(goal, g.combat.kills) >= goal.goal;
}

/**
 * Hand a slayer ring over: free the first time the goal is met, then for
 * its `rebuy` price if it is lost (the guild sells lost rewards again, note 22).
 * Returns an error line, or undefined when handed over.
 */
export function claimSlayerRing(g: GameState, id: string): string | undefined {
  const r = SLAYER_RINGS.find((x) => x.id === id);
  if (!r) return "She has no such reward.";
  if (!slayerRingEarned(g, r)) return "That goal is not met yet.";
  if (hasRing(g, id)) return "You already have it.";
  const fee = g.combat.slayerClaimed.includes(id) ? (r.rebuy ?? 0) : 0;
  if (g.money < fee) return "Not enough money.";
  if (!g.inventory.add(id)) return "Your backpack is full.";
  g.money -= fee;
  if (!g.combat.slayerClaimed.includes(id)) g.combat.slayerClaimed.push(id);
  return undefined;
}

/** Slayer goals whose reward is an item stack rather than a ring. */
export const SLAYER_ITEM_GOALS = SLAYER_GOALS.filter((s) => s.reward);

/** True once the kill tally meets an item-reward goal and it is not yet claimed. */
export function slayerItemReady(g: GameState, goal: SlayerGoal): boolean {
  return (
    !!goal.reward &&
    slayerKills(goal, g.combat.kills) >= goal.goal &&
    !g.combat.slayerClaimed.includes(`goal:${goal.id}`)
  );
}

/** Hand over an item-reward slayer goal once (free, not rebought). Returns an error line, or undefined. */
export function claimSlayerItem(g: GameState, id: string): string | undefined {
  const goal = SLAYER_ITEM_GOALS.find((s) => s.id === id);
  if (!goal?.reward) return "She has no such reward.";
  if (g.combat.slayerClaimed.includes(`goal:${id}`))
    return "You already took it.";
  if (slayerKills(goal, g.combat.kills) < goal.goal)
    return "That goal is not met yet.";
  if (!g.inventory.add(goal.reward.item, goal.reward.count))
    return "Your backpack is full.";
  g.combat.slayerClaimed.push(`goal:${id}`);
  return undefined;
}

/**
 * The trainer hands over a starter weapon free, any time the player carries none
 * of it. Returns an error line, or undefined when it was given.
 */
export function takeStarter(g: GameState, id: string): string | undefined {
  const w = weaponById(id);
  if (!w || w.tier !== 0) return "She has no such thing.";
  if (g.inventory.count(id) > 0) return "You already carry one.";
  if (!g.inventory.add(id)) {
    // A free weapon cost a player whatever they threw away for it (note 148, player m13): she minds a thing instead.
    if (!leaveCheapest(g) || !g.inventory.add(id))
      return "Your backpack is full.";
  }
  g.combat.trainerMet = true;
  return undefined;
}

/** The stack worth least of what a player can spare: no tools, weapons, seeds or things the hall asks for. */
export function leastStack(g: GameState): Lost | undefined {
  return g.inventory
    .save()
    .flatMap((s) =>
      s && !isSafeFromDefeat(s.id) ? [{ id: s.id, count: s.count }] : [],
    )
    .sort((a, b) => recoveryFee(a) - recoveryFee(b))[0];
}

/** Hand the trainer the stack worth least, to keep for nothing. False when the pack holds only what is never left. */
function leaveCheapest(g: GameState): boolean {
  const least = leastStack(g);
  if (!least || !g.inventory.remove(least.id, least.count)) return false;
  g.combat.kept.push(least);
  return true;
}

/** Take back what the trainer minds. Returns an error line, or undefined when it worked. */
export function takeKept(g: GameState, index: number): string | undefined {
  const l = g.combat.kept[index];
  if (!l) return "She has nothing like that.";
  if (!g.inventory.add(l.id, l.count)) return "Your backpack is full.";
  g.combat.kept.splice(index, 1);
  return undefined;
}

/** True for a player with nothing to fight with who has not been to Maren yet: she gives the first one (note 148). */
export const unarmed = (g: GameState): boolean =>
  !g.combat.trainerMet &&
  !g.inventory.save().some((s) => s !== null && isWeapon(s.id));

/**
 * True when talking to the trainer should show the free weapons: they have met, and none was taken yet. The goal says
 * "Get a weapon from Maren", so asking has to do it, not only the rack on the wall (note 148).
 */
export const asksForWeapon = (
  g: GameState,
  mapId: string,
  who: string,
): boolean =>
  who === "maren" &&
  mapId === "mine" &&
  !g.combat.trainerMet &&
  g.friendship.met(who);

/** Items a defeat never takes: tools, weapons, seeds, bundle goods and anything kept (rods, bait, furniture, chests). Note 22, decision 16. */
export function isSafeFromDefeat(id: string): boolean {
  const { base } = splitQuality(id);
  if (isToolId(base) || isWeapon(base)) return true;
  if (itemById(id)?.keep) return true;
  if (/(^|-)(seed|sapling)$/.test(base)) return true;
  return BUNDLES.some((b) =>
    b.items.some((i) => i.id === base || i.anyOf?.includes(base)),
  );
}

/** Chance each eligible stack is taken, and the most stacks taken (placeholders, note 22). */
export const LOSS_CHANCE = 1 / 3;
export const LOSS_MAX_STACKS = 3;

export interface Lost {
  id: string;
  count: number;
}

/**
 * Defeat takes up to three stacks from the pack, whole or halved by a coin
 * flip, and leaves them at the trainer's counter to buy back (note 22). Only
 * the latest defeat is kept there. Assist loses no items. Money is the day
 * rule's job. Returns what was lost.
 */
export function loseItems(
  g: GameState,
  random: () => number,
  assist: boolean,
): Lost[] {
  if (assist) return [];
  const stacks: Lost[] = [];
  for (let i = 0; i < g.inventory.size; i++) {
    const s = g.inventory.slot(i);
    if (s && !isSafeFromDefeat(s.id)) stacks.push(s);
  }
  const lost: Lost[] = [];
  for (const s of stacks) {
    if (lost.length >= LOSS_MAX_STACKS) break;
    if (random() >= LOSS_CHANCE) continue;
    const half = random() < 0.5 && s.count > 1;
    const count = half ? Math.floor(s.count / 2) : s.count;
    if (g.inventory.remove(s.id, count)) lost.push({ id: s.id, count });
  }
  g.combat.counter = lost.map((l) => ({ ...l }));
  return lost;
}

/** The fee to buy a lost stack back: its sell value, no profession bonus (note 22). */
export function recoveryFee(l: Lost): number {
  return (itemById(l.id)?.sellPrice ?? 0) * l.count;
}

/**
 * Buy one stack back from the trainer's counter. The other stacks from that
 * defeat are then gone for good (Stardew's guild sells back one). Returns an
 * error line, or undefined when it worked.
 */
export function buyBack(g: GameState, index: number): string | undefined {
  const l = g.combat.counter[index];
  if (!l) return "She has nothing like that.";
  const fee = recoveryFee(l);
  if (g.money < fee) return "Not enough money.";
  if (!g.inventory.add(l.id, l.count)) return "Your backpack is full.";
  g.money -= fee;
  g.combat.counter = [];
  return undefined;
}

export interface CombatSave {
  health: number;
  trainerMet: boolean;
  kills: Record<string, number>;
  counter: Lost[];
  /** Stacks the trainer minds, free to take back (note 148). */
  kept?: Lost[];
  /** The day Oil of Garlic was taken, so it lasts until the next morning (note 89). */
  oilDay?: number;
  /** Slayer rings already handed over, so a lost one costs coin to get again. */
  slayerClaimed?: string[];
  /** Rare creature kinds found at least once (a quiet tracker entry, note 22). */
  rareFound?: string[];
  /** Camp floors whose chest this player has opened (guests only; the host's are `Mines.campOpened`). */
  campOpened?: number[];
}

/** The sound stacks of a saved list. */
function stacksOf(raw: unknown): Lost[] {
  return (Array.isArray(raw) ? (raw as Partial<Lost>[]) : []).flatMap((l) =>
    l &&
    typeof l.id === "string" &&
    itemById(l.id) &&
    Number.isInteger(l.count) &&
    l.count! > 0
      ? [{ id: l.id, count: l.count! }]
      : [],
  );
}

/** What the player carries into a fight: health, the trainer's progress and the kill tally. */
export class Combat {
  readonly health = new Health();
  /** The bad effects on the player: in memory only, cleared by sleep, defeat and leaving a floor (note 94). */
  readonly effects = new Effects();
  /** True once the trainer has handed a first weapon over. */
  trainerMet = false;
  /** Set when health ran out: the day ends and the defeat rule runs (see `sleep`). */
  defeatPending = false;
  /** The stacks the latest defeat took, for sale back at the trainer's counter (note 22). */
  counter: Lost[] = [];
  /** What the trainer minds for the player, free to take back: no defeat clears it (note 148). */
  kept: Lost[] = [];
  /** The day Oil of Garlic was taken, or 0 when none is working (note 89). */
  oilDay = 0;
  /** Slayer ring ids handed over once (note 22). */
  slayerClaimed: string[] = [];
  /** Rare creature kinds beaten at least once: a quiet tracker entry that adds to no completion total (note 22). */
  rareFound: string[] = [];
  /** Camp floors whose one item this player took, kept here for a guest (note 109 rule 4). The host's list is `Mines`. */
  campOpened: number[] = [];
  /** Beaten creatures by kind, for the slayer list later (note 22). */
  kills: Record<string, number> = {};
  /** The Assist toggle, synced from the device settings by the scene. Never saved here. */
  assist = false;
  /** The "no creatures" setting, synced from the device settings. Never saved here. */
  noCreatures = false;

  /** Seconds left of the speed and damage buffs a kill starts (savage and warrior rings). In memory only. */
  buffs = { speed: 0, damage: 0, speedFactor: 1, damageFactor: 1 };

  /** Health a food effect adds to the ceiling (`meals.ts`). Set by `syncMealHealth`, never saved. */
  healthBonus = 0;

  /** Take the health ceiling and grace from the skills and rings. Never heals. */
  sync(skills: Skills, graceBonus = 0): void {
    this.health.max = healthFor(skills) + this.healthBonus;
    this.health.current = Math.min(this.health.current, this.health.max);
    this.health.graceLength = graceFor(skills) + graceBonus;
  }

  /** Start the ring buffs a kill gives. */
  startKillBuffs(speed?: KillBuff, damage?: KillBuff): void {
    if (speed) {
      this.buffs.speed = speed.seconds;
      this.buffs.speedFactor = speed.factor;
    }
    if (damage) {
      this.buffs.damage = damage.seconds;
      this.buffs.damageFactor = damage.factor;
    }
  }

  /** Run the kill buffs down. */
  tickBuffs(dt: number): void {
    this.buffs.speed = Math.max(0, this.buffs.speed - dt);
    this.buffs.damage = Math.max(0, this.buffs.damage - dt);
  }

  /** Multiplier on walk speed from a kill buff. */
  killSpeedFactor(): number {
    return this.buffs.speed > 0 ? this.buffs.speedFactor : 1;
  }

  /** Multiplier on weapon damage from a kill buff. */
  killDamageFactor(): number {
    return this.buffs.damage > 0 ? this.buffs.damageFactor : 1;
  }

  noteKill(kind: string): void {
    this.kills[kind] = (this.kills[kind] ?? 0) + 1;
  }

  save(): CombatSave {
    return {
      health: this.health.current,
      trainerMet: this.trainerMet,
      kills: { ...this.kills },
      counter: this.counter.map((l) => ({ ...l })),
      ...(this.kept.length ? { kept: this.kept.map((l) => ({ ...l })) } : {}),
      ...(this.oilDay > 0 ? { oilDay: this.oilDay } : {}),
      ...(this.slayerClaimed.length
        ? { slayerClaimed: [...this.slayerClaimed] }
        : {}),
      ...(this.rareFound.length ? { rareFound: [...this.rareFound] } : {}),
      ...(this.campOpened.length ? { campOpened: [...this.campOpened] } : {}),
    };
  }

  load(saved: unknown, skills?: Skills): void {
    const raw =
      typeof saved === "object" && saved !== null
        ? (saved as Partial<CombatSave>)
        : undefined;
    this.health.max =
      (skills ? healthFor(skills) : maxHealth()) + this.healthBonus;
    this.health.graceLength = skills ? graceFor(skills) : GRACE_SECONDS;
    this.health.grace = 0;
    this.health.current =
      typeof raw?.health === "number"
        ? Math.min(Math.max(Math.round(raw.health), 1), this.health.max)
        : this.health.max;
    this.trainerMet = raw?.trainerMet === true;
    this.oilDay =
      Number.isInteger(raw?.oilDay) && (raw?.oilDay ?? 0) > 0
        ? (raw!.oilDay as number)
        : 0;
    this.slayerClaimed = (
      Array.isArray(raw?.slayerClaimed) ? raw.slayerClaimed : []
    ).filter(
      (x) =>
        SLAYER_RINGS.some((r) => r.id === x) ||
        SLAYER_GOALS.some((s) => `goal:${s.id}` === x),
    );
    this.rareFound = (
      Array.isArray(raw?.rareFound) ? raw.rareFound : []
    ).filter((x) => creatureById(x)?.rare !== undefined);
    this.campOpened = (
      Array.isArray(raw?.campOpened) ? raw.campOpened : []
    ).filter((n) => Number.isInteger(n) && n > 0);
    this.kills = {};
    for (const [k, v] of Object.entries(raw?.kills ?? {}))
      if (Number.isInteger(v) && v > 0) this.kills[k] = v;
    this.counter = stacksOf(raw?.counter);
    this.kept = stacksOf(raw?.kept);
  }
}

/** True where health can be lost, so the bar shows (note 22, decision 17). */
export const healthShown = (
  onCreatureFloor: boolean,
  noCreatures: boolean,
): boolean => onCreatureFloor && !noCreatures;
