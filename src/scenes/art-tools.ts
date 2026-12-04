/**
 * Tool icon keys (note 103, decision 5). The pictures live in `art/items/items-tools`
 * (note 115); the code painters were deleted in step 2.
 */

/** How many metal tiers a tool has, basic to Hearthsilver. */
const TIERS = 5;

/** The texture key for a tool at a tier; tier 0 (and any tool without tiers) is `base`. */
export function toolTierKey(base: string, tier: number): string {
  const t = Math.max(0, Math.min(TIERS - 1, Math.floor(tier || 0)));
  return t === 0 ? base : `${base}-t${t}`;
}
