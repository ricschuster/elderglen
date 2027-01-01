import type { MarkName } from "./marks";
import achievementData from "../content/achievements.json";
import { CROPS } from "./crops";
import { HATS, wearId } from "./hats";
import { buyWear, hasWear } from "./wear";
import { FISH } from "./fishing";
import { RECIPES, buildable } from "./crafting";
import { splitQuality } from "./quality";
import type { GameState } from "./save";
import { SKILLS } from "./skills";
import { ringProgress } from "./completion";
import { GALLERY_TOTAL, donatedCount } from "./gallery";

/**
 * Achievements and the hatter (`docs/design/38_achievements.md`). The slice 1
 * list that the game can already measure: money, crafting, shipping, a skill
 * at level 10 and the house. Each unlocks one hat for sale at the hatter, who
 * is a counter on the achievements screen until the valley has a shop for
 * her. Fishing goals count the fish landed (note 21). Checks run at day end and on load. The rest of note 38's list waits for
 * its systems. Content is `src/content/achievements.json`. Pure rules.
 */
export type AchievementKind =
  | "money"
  | "craft"
  | "craftAll"
  | "shipEach"
  | "shipOne"
  | "skill"
  | "house"
  | "requests"
  | "fishKinds"
  | "fishTotal"
  | "fishAll"
  /** Elderfruit eaten reaches the threshold (note 39). */
  | "elderfruitAll"
  /** Different items donated to the gallery reach the threshold (note 104). */
  | "donate"
  /** Every gallery item donated (note 104). */
  | "donateAll"
  /** A ring's shown percent (rounded down) reaches the threshold (note 39). */
  | "summit"
  /** Any player has lit all twelve lamps at the lantern box (note 157). */
  | "lampsAll"
  /** Any player has lit them on the standard setting without losing a life. */
  | "lampsClean"
  /** Any player's goat has arrived at the box of The Runaway Cart (note 171). */
  | "cartArrive"
  /** Any player has arrived with every pie in one run on the standard setting. */
  | "cartFeast";

/** The picture of each kind of goal on the achievements page: a mark, an item, or the coin when neither. */
export const GOAL_PICTURE: Record<
  AchievementKind,
  { mark?: MarkName; item?: string }
> = {
  money: {},
  craft: { item: "workbench" },
  craftAll: { item: "workbench" },
  shipEach: { item: "parsnip" },
  shipOne: { item: "pumpkin" },
  skill: { mark: "skill-farming" },
  house: { mark: "visit" },
  requests: { mark: "pin" },
  fishKinds: { mark: "fish" },
  fishTotal: { mark: "fish" },
  fishAll: { mark: "fish" },
  elderfruitAll: { item: "elderfruit" },
  donate: { item: "geode" },
  donateAll: { item: "geode" },
  summit: { mark: "tick" },
  lampsAll: { item: "lantern-box" },
  lampsClean: { item: "lantern-box" },
  cartArrive: { item: "cart-box" },
  cartFeast: { item: "cart-box" },
};

export interface AchievementDef {
  id: string;
  name: string;
  goal: string;
  kind: AchievementKind;
  threshold: number;
  /** Hidden on the list until earned. */
  secret: boolean;
  /** The hat it puts on sale. The game boxes' have none: the box itself is the reward (notes 157, 171). */
  hat?: { id: string; name: string; color: string; price: number };
}

export const ACHIEVEMENTS = achievementData as AchievementDef[];

export type HatAchievement = AchievementDef & {
  hat: NonNullable<AchievementDef["hat"]>;
};

export const hasHat = (a: AchievementDef): a is HatAchievement =>
  a.hat !== undefined;

export interface AchievementsSave {
  earned: string[];
  crafted: string[];
  /** Absent in saves made before the completion tracker (note 39). */
  cooked?: string[];
}

/** What has been earned, and the different things crafted so far. */
export class Achievements {
  private earned: string[] = [];
  private crafted = new Set<string>();
  private cooked = new Set<string>();

  has(id: string): boolean {
    return this.earned.includes(id);
  }

  list(): string[] {
    return [...this.earned];
  }

  /** Record that a recipe has been crafted at least once. */
  noteCrafted(id: string): void {
    this.crafted.add(id);
  }

  get craftedCount(): number {
    return this.crafted.size;
  }

  hasCrafted(id: string): boolean {
    return this.crafted.has(id);
  }

  /** Record that a cooking recipe has been cooked at least once (note 39). */
  noteCooked(id: string): void {
    this.cooked.add(id);
  }

  get cookedCount(): number {
    return this.cooked.size;
  }

  hasCooked(id: string): boolean {
    return this.cooked.has(id);
  }

  /** Mark an achievement earned. False if unknown or already earned. */
  award(id: string): boolean {
    if (!ACHIEVEMENTS.some((a) => a.id === id) || this.has(id)) return false;
    this.earned.push(id);
    return true;
  }

  save(): AchievementsSave {
    return {
      earned: [...this.earned],
      crafted: [...this.crafted],
      cooked: [...this.cooked],
    };
  }

  load(raw: unknown): void {
    this.earned = [];
    this.crafted = new Set();
    this.cooked = new Set();
    if (typeof raw !== "object" || raw === null) return;
    const data = raw as Partial<AchievementsSave>;
    if (Array.isArray(data.earned))
      for (const id of data.earned) if (typeof id === "string") this.award(id);
    if (Array.isArray(data.crafted))
      for (const id of data.crafted)
        if (typeof id === "string") this.crafted.add(id);
    if (Array.isArray(data.cooked))
      for (const id of data.cooked)
        if (typeof id === "string") this.cooked.add(id);
  }
}

/** How many of a base item have ever been shipped, whatever the quality. */
export function shippedOf(g: GameState, base: string): number {
  let n = 0;
  for (const [id, count] of Object.entries(g.bin.save().shipped))
    if (splitQuality(id).base === base) n += count;
  return n;
}

/** True when an achievement's goal is met now. */
export function met(g: GameState, a: AchievementDef): boolean {
  switch (a.kind) {
    case "money":
      // All gold received, as the cave mark counts (SC-54, SC-61).
      return g.cave.earnings >= a.threshold;
    case "craft":
      return g.achievements.craftedCount >= a.threshold;
    case "craftAll":
      return RECIPES.filter(buildable).every((r) =>
        g.achievements.hasCrafted(r.id),
      );
    case "shipEach":
      return CROPS.every((c) => shippedOf(g, c.id) >= a.threshold);
    case "shipOne":
      return CROPS.some((c) => shippedOf(g, c.id) >= a.threshold);
    case "skill":
      return SKILLS.some((s) => g.skills.level(s) >= a.threshold);
    case "house":
      return g.houseTier >= a.threshold;
    case "requests":
      return g.quests.completed >= a.threshold;
    case "fishKinds":
      return g.fishing.kinds >= a.threshold;
    case "fishTotal":
      return g.fishing.total >= a.threshold;
    case "elderfruitAll":
      return g.elderfruit >= a.threshold;
    case "donate":
      return donatedCount(g) >= a.threshold;
    case "donateAll":
      return donatedCount(g) >= GALLERY_TOTAL;
    case "summit":
      return (
        (ringProgress(g).find((r) => r.id === "ring1")?.percent ?? 0) >=
        a.threshold
      );
    case "lampsAll":
      return g.players.each().some((p) => p.lanternBox.won);
    case "lampsClean":
      return g.players.each().some((p) => p.lanternBox.clean);
    case "cartArrive":
      return g.players.each().some((p) => p.cartBox.won);
    case "cartFeast":
      return g.players.each().some((p) => p.cartBox.feast);
    case "fishAll":
      // Waits for the whole roster of note 21: a part roster never counts.
      return (
        FISH.length >= a.threshold && FISH.every((f) => g.fishing.has(f.id))
      );
  }
}

/**
 * How far a goal is, for its bar (note 167). `value` reaches `max` when the goal is met; `met`
 * alone decides what is awarded.
 */
export function progress(
  g: GameState,
  a: AchievementDef,
): { value: number; max: number } {
  const to = (value: number, max: number = a.threshold) => ({
    value: Math.min(value, max),
    max,
  });
  switch (a.kind) {
    case "money":
      return to(g.cave.earnings);
    case "craft":
      return to(g.achievements.craftedCount);
    case "craftAll": {
      const all = RECIPES.filter(buildable);
      return to(
        all.filter((r) => g.achievements.hasCrafted(r.id)).length,
        all.length,
      );
    }
    case "shipEach":
      return to(
        CROPS.filter((c) => shippedOf(g, c.id) >= a.threshold).length,
        CROPS.length,
      );
    case "shipOne":
      return to(Math.max(...CROPS.map((c) => shippedOf(g, c.id))));
    case "skill":
      return to(Math.max(...SKILLS.map((s) => g.skills.level(s))));
    case "house":
      return to(g.houseTier);
    case "requests":
      return to(g.quests.completed);
    case "fishKinds":
    case "fishAll":
      return to(g.fishing.kinds);
    case "fishTotal":
      return to(g.fishing.total);
    case "elderfruitAll":
      return to(g.elderfruit);
    case "donate":
      return to(donatedCount(g));
    case "donateAll":
      return to(donatedCount(g), GALLERY_TOTAL);
    case "summit":
      return to(ringProgress(g).find((r) => r.id === "ring1")?.percent ?? 0);
    case "lampsAll":
    case "lampsClean":
    case "cartArrive":
    case "cartFeast":
      return to(met(g, a) ? 1 : 0, 1);
  }
}

/**
 * Check every goal and award what is met. Returns the achievements earned by
 * this check, so the morning report can name them. Safe to repeat.
 */
export function checkAchievements(g: GameState): AchievementDef[] {
  const won: AchievementDef[] = [];
  for (const a of ACHIEVEMENTS)
    if (!g.achievements.has(a.id) && met(g, a) && g.achievements.award(a.id))
      won.push(a);
  return won;
}

/** What the hatter asks for a lost hat that has no price of its own (placeholder, note 07). */
export const LOST_HAT_PRICE = 1000;

/** True when the player never had the hat, or has lost it: it is in none of their places. */
const wanting = (g: GameState, hat: string): boolean => !hasWear(g, "hat", hat);

/** Hats on sale at the hatter: those of earned achievements, never had or lost (note 169, ruling 7). */
export function hatsOnSale(g: GameState): HatAchievement[] {
  return ACHIEVEMENTS.filter(hasHat).filter(
    (a) => g.achievements.has(a.id) && wanting(g, a.hat.id),
  );
}

/** Every other hat the player has had and lost, which the hatter sells again. */
export function lostHats(
  g: GameState,
): { id: string; name: string; price: number }[] {
  const earned = new Set(ACHIEVEMENTS.filter(hasHat).map((a) => a.hat.id));
  return HATS.filter(
    (h) => g.wardrobe.has(h.id) && !earned.has(h.id) && wanting(g, h.id),
  ).map((h) => ({
    id: h.id,
    name: h.name,
    price: h.rebuy ?? LOST_HAT_PRICE,
  }));
}

/** Buy a hat from the hatter. Returns why not, or undefined on success. */
export function buyHat(g: GameState, hatId: string): string | undefined {
  const hat = [...hatsOnSale(g).map((a) => a.hat), ...lostHats(g)].find(
    (h) => h.id === hatId,
  );
  if (!hat) return "The hatter does not have that.";
  if (g.money < hat.price) return "Not enough money.";
  if (!buyWear(g, wearId("hat", hatId))) return "Your pack is full.";
  g.money -= hat.price;
  return undefined;
}
