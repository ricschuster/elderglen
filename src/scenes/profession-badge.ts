/**
 * The pictures of the professions (note 167): one badge each, for the Skills tab, and the bigger
 * picture with its number on the card that asks for the pick.
 */
import { POT_ITEM } from "../core/pots";
import type { MarkName } from "../core/marks";

export type Pic = { item: string } | { mark: MarkName | "coin" | "star" };

export const BADGES: Record<string, { item: string } | { mark: MarkName }> = {
  tiller: { item: "parsnip" },
  rancher: { item: "milk" },
  agriculturist: { item: "parsnip-seed" },
  artisan: { item: "grape-jam" },
  coopmaster: { item: "egg" },
  shepherd: { item: "wool" },
  forester: { item: "wood" },
  gatherer: { item: "wild-garlic" },
  lumberjack: { item: "hardwood" },
  tapmaster: { item: "oak-resin" },
  botanist: { item: "chanterelle" },
  tracker: { mark: "pin" },
  prospector: { item: "copper-ore" },
  rockhound: { item: "geode" },
  barwright: { item: "copper-bar" },
  coalseeker: { item: "coal" },
  geodehunter: { item: "omni-geode" },
  gemcutter: { item: "gem-mid-a" },
  steady: { mark: "shield" },
  nimble: { mark: "clock" },
  bulwark: { mark: "shield" },
  heavyhand: { mark: "damage" },
  quickstep: { mark: "clock" },
  luckystrike: { mark: "damage" },
  fisher: { item: "carp" },
  trapper: { item: POT_ITEM },
  angler: { item: "catfish" },
  pirate: { item: "pearl" },
  mariner: { item: "shell" },
  luremaster: { item: "plain-bait" },
};

export interface CardPicture {
  /** One or two pictures of what changes. */
  pics: readonly Pic[];
  /** Between two pictures: what it turns into, or what goes with it. */
  join?: "arrow" | "plus";
  number: string;
}

const paid = (item: string, number: string): CardPicture => ({
  pics: [{ item }, { mark: "coin" }],
  join: "arrow",
  number,
});

const one = (pic: Pic, number: string): CardPicture => ({
  pics: [pic],
  number,
});

const two = (
  a: Pic,
  b: Pic,
  number: string,
  join: "arrow" | "plus" = "plus",
): CardPicture => ({ pics: [a, b], join, number });

export const CARDS: Record<string, CardPicture> = {
  tiller: paid("parsnip", "+10%"),
  rancher: paid("milk", "+20%"),
  agriculturist: two(
    { item: "parsnip-seed" },
    { item: "parsnip" },
    "20% faster",
    "arrow",
  ),
  artisan: paid("grape-jam", "+40%"),
  coopmaster: two({ item: "egg" }, { mark: "petted" }, "1/2 time"),
  shepherd: two({ item: "wool" }, { mark: "petted" }, "-1 day"),
  forester: one({ item: "wood" }, "+25%"),
  gatherer: two({ item: "wild-garlic" }, { item: "wild-garlic" }, "20%"),
  lumberjack: two({ item: "wood" }, { item: "hardwood" }, "25%", "arrow"),
  tapmaster: paid("oak-resin", "+25%"),
  botanist: two({ item: "chanterelle" }, { mark: "star" }, "always"),
  tracker: two({ mark: "pin" }, { item: "wild-garlic" }, "+1 a day"),
  prospector: two({ item: "copper-ore" }, { item: "copper-ore" }, "25%"),
  rockhound: two({ item: "geode" }, { item: "gem-mid-a" }, "x2"),
  barwright: paid("copper-bar", "+50%"),
  coalseeker: two({ item: "coal" }, { mark: "clock" }, "x2"),
  geodehunter: one({ item: "omni-geode" }, "x4"),
  gemcutter: paid("gem-mid-a", "+30%"),
  steady: one({ mark: "shield" }, "+25"),
  nimble: two({ mark: "shield" }, { mark: "clock" }, "2.5 s"),
  bulwark: one({ mark: "shield" }, "+25"),
  heavyhand: one({ mark: "damage" }, "+15%"),
  quickstep: two({ mark: "damage" }, { mark: "clock" }, "1/3 sooner"),
  luckystrike: two({ mark: "damage" }, { mark: "damage" }, "1 in 4"),
  fisher: paid("carp", "+25%"),
  trapper: paid(POT_ITEM, "+25%"),
  angler: paid("catfish", "+50%"),
  pirate: one({ item: "pearl" }, "1 in 10"),
  mariner: two({ item: POT_ITEM }, { mark: "tick" }, "no junk"),
  luremaster: two({ item: POT_ITEM }, { item: "plain-bait" }, "no bait"),
};
