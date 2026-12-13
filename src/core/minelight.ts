import { BANDS, bandOf } from "./mines";

/**
 * Mine light per band, with a darker variant on each band's last ten floors minus one
 * (31 to 39, 71 to 79, 111 to 119: fixed themes, as the Stardew wiki's Mines page lists;
 * note 129, ruling 11). The colour multiplies the whole floor at full strength; lamp and
 * ring pools lift it. Placeholders (`mine-bands.json`).
 */

type Rgb = [number, number, number];

/** The multiply colour for a mine floor. */
export function mineLight(floor: number): Rgb {
  const band = bandOf(floor) ?? BANDS[0]!;
  const [lo, hi] = band.late.floors;
  return [...(floor >= lo && floor <= hi ? band.late.light : band.light)];
}
