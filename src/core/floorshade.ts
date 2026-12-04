/**
 * The woodland floor's shade by season (note 120 package 3): the multiply colour laid over
 * the grass pieces under the edge woods and the cliff's top band. Spring is the shade the
 * floor was built with; summer keeps it; fall is near neutral so the tawny pasture goes
 * dark brown, not olive or red; winter is a light lilac blue so the snow reads as shaded snow
 * (about the winter shadow's tone or lighter), not a grey blue band. Pure, no Phaser.
 */
import type { Season } from "./calendar";

export const FLOOR_SHADES: Readonly<Record<Season, string>> = {
  spring: "rgb(92, 104, 96)",
  summer: "rgb(92, 104, 96)",
  fall: "rgb(104, 104, 108)",
  winter: "rgb(205, 212, 235)",
};

/** The multiply colour of the woodland floor in `season`. */
export function floorShade(season: Season): string {
  return FLOOR_SHADES[season];
}
