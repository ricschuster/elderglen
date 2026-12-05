import type { CropDef } from "./crops";

/** What a planted crop shows (note 123 rulings 4 and 5). */
export type GrowthPicture =
  { kind: "sown" } | { kind: "grow"; k: number } | { kind: "ripe" };

/** The stage count the grow days give: up to 4 days 3, 5 to 8 days 4, 9 or more 5. */
export const stagesFor = (growDays: number): 3 | 4 | 5 =>
  growDays <= 4 ? 3 : growDays <= 8 ? 4 : 5;

/**
 * The picture for a crop `daysGrown` days after sowing. Day 0 is the sown picture, then
 * stage `min(stages, 1 + floor(d * stages / growDays))`. A regrowing crop after its first
 * harvest (`regrown`) shows its last stage until ripe again. The farm state does not say
 * whether a crop was picked before (picking sets `daysGrown` to `growDays - regrowDays`,
 * which a first growth also passes through), so the callers pass `false`.
 */
export function growthPicture(
  def: Pick<CropDef, "growDays" | "stages">,
  daysGrown: number,
  ripe: boolean,
  regrown = false,
): GrowthPicture {
  if (ripe) return { kind: "ripe" };
  if (regrown) return { kind: "grow", k: def.stages };
  if (daysGrown <= 0) return { kind: "sown" };
  const k = Math.min(
    def.stages,
    1 + Math.floor((daysGrown * def.stages) / def.growDays),
  );
  return { kind: "grow", k };
}
