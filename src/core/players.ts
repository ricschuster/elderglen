import { parseFace, type Face } from "./look";
import { Combat, type CombatSave } from "./combat";
import { Energy } from "./energy";
import { Equipment } from "./equipment";
import { Inventory } from "./inventory";
import { Skills } from "./skills";
import { SKILLS } from "./skills";
import { MAX_TIER, UPGRADABLE, type ToolTiers } from "./upgrades";
import { isObject } from "./guards";
import { Mailbox, type MailEntry } from "./mail";
import { Wardrobe, type WardrobeSave } from "./hats";
import { LOCAL_PLAYER } from "./playerid";
import {
  loadLanternBox,
  newLanternBox,
  saveLanternBox,
  type LanternBox,
} from "./lanternbox";
import { loadCartBox, newCartBox, saveCartBox, type CartBox } from "./cartbox";
import { Friendship } from "./friendship";
import { HeartEvents, type HeartEventsSave } from "./heartevents";
import { Marriage, type MarriageSave } from "./marriage";
import { loadMeals, savedHealthBonus, saveMeals, type Meals } from "./meals";

/** A player's id within one world. Stable for the life of the save (note 53). */
export type PlayerId = string;

export { LOCAL_PLAYER } from "./playerid";

/** Water in a full can at the start (note 103). */
const START_CAN_WATER = 40;

/**
 * One player's own things: what the shared world does not hold (note 53, "What
 * is shared and what is per player"). Small on purpose; the spike measured
 * hundreds of bytes per record. Free of Phaser and the DOM.
 */
export interface PlayerRecord {
  id: PlayerId;
  /** Money of this player. Used when the host chose separate wallets; else the shared wallet is the host's. */
  money: number;
  inventory: Inventory;
  skills: Skills;
  /** Tier of the hoe, can, pickaxe and axe, 0 for basic. */
  toolTiers: ToolTiers;
  /** Water left in the can. */
  canWater: number;
  /** Energy and its ceiling. Single player shares this object with `Day.energy`. */
  energy: Energy;
  /** Health, the trainer, kills and slayer claims of this player (note 109 rules 6, 7 and 10). */
  combat: Combat;
  /** The food and drink effects at work on this player (note 24). */
  meals: Meals;
  /** The rings this player wears (note 109 rule 7: rings stay per player). */
  equipment: Equipment;
  /** The hat, shirt and trousers this player wears, and every piece they have ever had (notes 53 and 169). */
  wardrobe: Wardrobe;
  /** A guest's own hair and eyes (note 158); the host's are the farm's `look`. */
  face?: Face;
  /** This player's own friendship with each villager: points, talks, gifts, the weekly count, the gift log (note 53). */
  friendship: Friendship;
  /** Heart events this player has seen, with their choices' flags (note 53: each player sees their own). */
  heartEvents: HeartEvents;
  /** This player's own courtship and villager marriage, one spouse each (note 12, note 53). */
  marriage: Marriage;
  /** Letters sent to this player, delivered to the mailbox by their home (note 110 rule 3, note 53: mail is per player). */
  mail: Mailbox;
  /** Festival keys this player has: went, claimed, drew, once a year (note 111 rule 9: rewards are per player). */
  festivalsJoined: string[];
  /** Harvest Showing tokens of this player for a year (note 111 rule 6: each collects their own prize). */
  showTokens: { year: number; count: number };
  /** What the lantern box remembers for this player: lamps, lives and scores (note 157). */
  lanternBox: LanternBox;
  /** The same for the box of The Runaway Cart (note 171). */
  cartBox: CartBox;
}

export function newPlayer(
  id: PlayerId,
  money: number,
  energy: Energy = new Energy(),
): PlayerRecord {
  return {
    id,
    money,
    inventory: new Inventory(),
    skills: new Skills(),
    toolTiers: { hoe: 0, can: 0, pickaxe: 0, axe: 0 },
    canWater: START_CAN_WATER,
    energy,
    combat: new Combat(),
    meals: {},
    equipment: new Equipment(),
    wardrobe: new Wardrobe(),
    friendship: new Friendship(),
    heartEvents: new HeartEvents(),
    marriage: new Marriage(),
    mail: new Mailbox(),
    festivalsJoined: [],
    showTokens: { year: 0, count: 0 },
    lanternBox: newLanternBox(),
    cartBox: newCartBox(),
  };
}

/** How gold is held: one pool for the farm, or each player's own (note 53, money mode). */
export type WalletMode = "shared" | "separate";

export const WALLET_MODES: readonly WalletMode[] = ["shared", "separate"];

/** The player records of one world, keyed by id. The host is first. */
export class Players {
  private readonly byId = new Map<PlayerId, PlayerRecord>();
  /** The player this device controls. */
  localId: PlayerId = LOCAL_PLAYER;
  /** Chosen at game creation. Shared pools every player's gold into the host's record. */
  walletMode: WalletMode = "shared";

  /** `energy` is the first player's energy object (the day's, in single player). */
  constructor(startMoney: number, energy?: Energy) {
    this.add(LOCAL_PLAYER, startMoney, energy);
  }

  add(id: PlayerId, money: number, energy?: Energy): PlayerRecord {
    if (this.byId.has(id)) throw new Error(`player ${id} already exists`);
    const p = newPlayer(id, money, energy);
    this.byId.set(id, p);
    return p;
  }

  remove(id: PlayerId): boolean {
    if (id === LOCAL_PLAYER) return false;
    return this.byId.delete(id);
  }

  has(id: PlayerId): boolean {
    return this.byId.has(id);
  }

  /** The record of a player, or a thrown error for an unknown id. */
  get(id: PlayerId): PlayerRecord {
    const p = this.byId.get(id);
    if (!p) throw new Error(`no player ${id}`);
    return p;
  }

  /** The record whose `money` is this player's gold: their own, or the host's when shared. */
  wallet(id: PlayerId): PlayerRecord {
    return this.walletMode === "shared" ? this.get(LOCAL_PLAYER) : this.get(id);
  }

  /** Gold available to a player. */
  balance(id: PlayerId): number {
    return this.wallet(id).money;
  }

  /** Pay a player, into the shared pool when shared. Returns the new balance. */
  pay(id: PlayerId, amount: number): number {
    const w = this.wallet(id);
    w.money += amount;
    return w.money;
  }

  /**
   * Pay every player the same gold: once into the shared pool when shared, else into each purse
   * (note 53: the request board and special orders pay everyone). `except` is left out, for a
   * player already paid by the action itself.
   */
  payEveryone(amount: number, except?: PlayerId): void {
    const skip = except === undefined ? undefined : this.wallet(except);
    const seen = new Set<PlayerRecord>();
    for (const p of this.byId.values()) {
      const w = this.wallet(p.id);
      if (w === skip || seen.has(w)) continue;
      seen.add(w);
      w.money += amount;
    }
  }

  /** The record of the player on this device. */
  get local(): PlayerRecord {
    return this.get(this.localId);
  }

  get ids(): PlayerId[] {
    return [...this.byId.keys()];
  }

  get count(): number {
    return this.byId.size;
  }

  each(): PlayerRecord[] {
    return [...this.byId.values()];
  }
}

/** The local player's record as readable and writable fields, for `GameState`. */
export function localView(players: Players): {
  money: number;
  inventory: Inventory;
  skills: Skills;
  toolTiers: ToolTiers;
  canWater: number;
  combat: Combat;
  equipment: Equipment;
  meals: Meals;
  wardrobe: Wardrobe;
  friendship: Friendship;
  heartEvents: HeartEvents;
  marriage: Marriage;
  mail: Mailbox;
  festivalsJoined: string[];
  showTokens: { year: number; count: number };
  lanternBox: LanternBox;
  cartBox: CartBox;
} {
  return {
    get money() {
      return players.wallet(players.localId).money;
    },
    set money(v: number) {
      players.wallet(players.localId).money = v;
    },
    get inventory() {
      return players.local.inventory;
    },
    set inventory(v: Inventory) {
      players.local.inventory = v;
    },
    get skills() {
      return players.local.skills;
    },
    set skills(v: Skills) {
      players.local.skills = v;
    },
    get toolTiers() {
      return players.local.toolTiers;
    },
    set toolTiers(v: ToolTiers) {
      players.local.toolTiers = v;
    },
    get canWater() {
      return players.local.canWater;
    },
    set canWater(v: number) {
      players.local.canWater = v;
    },
    get combat() {
      return players.local.combat;
    },
    set combat(v: Combat) {
      players.local.combat = v;
    },
    get equipment() {
      return players.local.equipment;
    },
    set equipment(v: Equipment) {
      players.local.equipment = v;
    },
    get meals() {
      return players.local.meals;
    },
    set meals(v: Meals) {
      players.local.meals = v;
    },
    get wardrobe() {
      return players.local.wardrobe;
    },
    set wardrobe(v: Wardrobe) {
      players.local.wardrobe = v;
    },
    get friendship() {
      return players.local.friendship;
    },
    set friendship(v: Friendship) {
      players.local.friendship = v;
    },
    get heartEvents() {
      return players.local.heartEvents;
    },
    set heartEvents(v: HeartEvents) {
      players.local.heartEvents = v;
    },
    get marriage() {
      return players.local.marriage;
    },
    set marriage(v: Marriage) {
      players.local.marriage = v;
    },
    get mail() {
      return players.local.mail;
    },
    set mail(v: Mailbox) {
      players.local.mail = v;
    },
    get festivalsJoined() {
      return players.local.festivalsJoined;
    },
    set festivalsJoined(v: string[]) {
      players.local.festivalsJoined = v;
    },
    get showTokens() {
      return players.local.showTokens;
    },
    set showTokens(v: { year: number; count: number }) {
      players.local.showTokens = v;
    },
    get lanternBox() {
      return players.local.lanternBox;
    },
    set lanternBox(v: LanternBox) {
      players.local.lanternBox = v;
    },
    get cartBox() {
      return players.local.cartBox;
    },
    set cartBox(v: CartBox) {
      players.local.cartBox = v;
    },
  };
}

/** One player's record as saved (note 52). The host's flat fields stay in the save too. */
export interface PlayerSave {
  id: PlayerId;
  money: number;
  inventory: ReturnType<Inventory["save"]>;
  skills: ReturnType<Skills["save"]>;
  professions: ReturnType<Skills["saveProfessions"]>;
  topProfessions: ReturnType<Skills["saveTopProfessions"]>;
  toolTiers: ToolTiers;
  canWater: number;
  energy: number;
  /** Energy hit 0 today, and a skill leveled up today (optional: older saves lack them). */
  exhausted?: boolean;
  levelled?: boolean;
  /** Combat record and rings (optional: older saves lack them). */
  combat?: CombatSave;
  equipment?: unknown;
  /** Food and drink effects at work (optional: absent with none, and in older saves). */
  meals?: Meals;
  /** Hats and clothes worn and ever had (optional: older saves lack it; the host's flat `wardrobe` is the one read for p1). */
  wardrobe?: WardrobeSave;
  /** A guest's hair and eyes (optional: absent until one is theirs). */
  face?: Face;
  /** Friendship and heart events seen (optional: older saves lack them; the host's flat fields are the ones read for p1). */
  friendship?: ReturnType<Friendship["save"]>;
  heartEvents?: HeartEventsSave;
  /** Courtship and villager marriage (optional: older saves lack it; the host's flat `marriage` is the one read for p1). */
  marriage?: MarriageSave;
  /** A guest's letters (the host's are the save's flat `mail`). Optional: older saves lack it. */
  mail?: MailEntry[];
  /** A guest's festival keys and show tokens (the host's are the save's flat fields). Optional: older saves lack them. */
  festivals?: string[];
  tokens?: { year: number; count: number };
  /** The lantern box (note 157; the host's is the save's flat `lanternBox`). Optional: absent while untouched. */
  lanternBox?: LanternBox;
  /** The box of The Runaway Cart (note 171), the same way. */
  cartBox?: CartBox;
}

export function savePlayer(p: PlayerRecord): PlayerSave {
  return {
    id: p.id,
    money: p.money,
    inventory: p.inventory.save(),
    skills: p.skills.save(),
    professions: p.skills.saveProfessions(),
    topProfessions: p.skills.saveTopProfessions(),
    toolTiers: { ...p.toolTiers },
    canWater: p.canWater,
    energy: p.energy.current,
    ...(p.energy.wasExhausted ? { exhausted: true } : {}),
    ...(p.skills.levelledToday ? { levelled: true } : {}),
    combat: p.combat.save(),
    equipment: p.equipment.save(),
    ...(saveMeals(p.meals) ? { meals: saveMeals(p.meals) } : {}),
    wardrobe: p.wardrobe.save(),
    ...(p.face ? { face: { ...p.face } } : {}),
    friendship: p.friendship.save(),
    heartEvents: p.heartEvents.save(),
    marriage: p.marriage.save(),
    ...(saveLanternBox(p.lanternBox)
      ? { lanternBox: saveLanternBox(p.lanternBox) }
      : {}),
    ...(saveCartBox(p.cartBox) ? { cartBox: saveCartBox(p.cartBox) } : {}),
    ...(p.id !== LOCAL_PLAYER
      ? {
          mail: p.mail.save(),
          festivals: [...p.festivalsJoined],
          tokens: { ...p.showTokens },
        }
      : {}),
  };
}

const isCount = (v: unknown): v is number =>
  typeof v === "number" && Number.isInteger(v) && v >= 0;

/**
 * Read a saved guest record into `players` (not the host: its fields load from
 * the flat part of the save). A malformed record is skipped, fields it lacks
 * take the new-player defaults. Returns true when a record was added.
 */
export function loadPlayerInto(players: Players, raw: unknown): boolean {
  if (!isObject(raw) || typeof raw.id !== "string" || raw.id === "")
    return false;
  if (raw.id === LOCAL_PLAYER || players.has(raw.id)) return false;
  const p = players.add(raw.id, isCount(raw.money) ? raw.money : 0);
  fillPlayer(p, raw);
  return true;
}

/** Read a saved record's fields into a player (`raw` already known to be an object with this player's id). */
function fillPlayer(p: PlayerRecord, raw: Record<string, unknown>): void {
  if (Array.isArray(raw.inventory)) {
    const ok = raw.inventory.every(
      (s) =>
        s === null ||
        (isObject(s) && typeof s.id === "string" && isCount(s.count)),
    );
    if (ok) p.inventory.load(raw.inventory as ReturnType<Inventory["save"]>);
  }
  if (isObject(raw.skills)) {
    const sk = raw.skills;
    const levels = {} as Record<(typeof SKILLS)[number], number>;
    for (const k of SKILLS) levels[k] = isCount(sk[k]) ? sk[k] : 0;
    p.skills.load(levels);
  }
  if (isObject(raw.toolTiers))
    for (const t of UPGRADABLE) {
      const v = raw.toolTiers[t];
      if (isCount(v)) p.toolTiers[t] = Math.min(v, MAX_TIER);
    }
  if (isCount(raw.canWater)) p.canWater = raw.canWater;
  if (typeof raw.energy === "number" && Number.isFinite(raw.energy))
    p.energy.current = Math.min(raw.energy, p.energy.max);
  p.energy.wasExhausted = raw.exhausted === true;
  p.skills.levelledToday = raw.levelled === true;
  p.meals = loadMeals(raw.meals);
  p.combat.healthBonus = savedHealthBonus(p.meals);
  p.combat.load(raw.combat, p.skills);
  p.equipment.load(raw.equipment);
  if (raw.wardrobe !== undefined) p.wardrobe.load(raw.wardrobe);
  if (raw.id !== LOCAL_PLAYER) p.face = parseFace(raw.face) ?? p.face;
  // The host's friendship loads from the flat part of the save, which knows the spouse and the exes.
  if (raw.id !== LOCAL_PLAYER) {
    // The spouse's cap and the exes are known before the points load, or points above the bouquet cap clamp.
    p.marriage.load(raw.marriage);
    p.friendship.setSpouse(p.marriage.married ? p.marriage.spouse : null);
    p.friendship.setExes(p.marriage.exes);
    p.friendship.load(raw.friendship);
    p.heartEvents.load(raw.heartEvents);
  }
  if (raw.id !== LOCAL_PLAYER) {
    p.mail.load(raw.mail);
    if (raw.lanternBox !== undefined)
      p.lanternBox = loadLanternBox(raw.lanternBox);
    if (raw.cartBox !== undefined) p.cartBox = loadCartBox(raw.cartBox);
    if (Array.isArray(raw.festivals))
      p.festivalsJoined = raw.festivals.filter(
        (k): k is string => typeof k === "string",
      );
    const t = raw.tokens;
    if (isObject(t) && isCount(t.year) && isCount(t.count))
      p.showTokens = { year: t.year, count: t.count };
  }
}

/**
 * Bring a guest's record in a copy of the world up to what the host holds for them (a hit, a kill or a catch the
 * host resolved): the fields are replaced in place, so the scene's references stay good. The host's own record
 * is never touched. Returns false for an unknown player or an unreadable record.
 */
export function syncPlayer(players: Players, raw: unknown): boolean {
  if (!isObject(raw) || typeof raw.id !== "string" || raw.id === LOCAL_PLAYER)
    return false;
  if (!players.has(raw.id)) return false;
  const p = players.get(raw.id);
  if (isCount(raw.money)) p.money = raw.money;
  fillPlayer(p, raw);
  return true;
}
