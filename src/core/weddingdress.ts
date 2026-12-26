import type { Season } from "./calendar";
import type { SceneryName } from "./scenery";
import type { SceneryMark } from "./scenerymark";

/**
 * What the green wears at a village wedding (note 147 W2b): pictures only, drawn with the scene and
 * gone with it, so nothing here closes a tile. The pair stand on row 90 at 76 and 84, Cuthbert on
 * (80, 88) between them, the village in rows north and south (`wedding-spots.json`).
 */
type Piece = readonly [art: SceneryName, x: number, y: number];

const ALWAYS: readonly Piece[] = [
  ["wedding-runner", 80, 90],
  ["wedding-arch", 80, 88],
  // Garlands behind the north side; the south side stands with its back to us and has none.
  ["wedding-garland", 71, 86],
  ["wedding-garland", 75, 86],
  ["wedding-garland", 85, 86],
  ["wedding-garland", 89, 86],
];

/** Where the seats and the greenery at the two ends stand. */
const SEATS = [
  [71, 94],
  [74, 94],
  [79, 94],
  [83, 94],
  [87, 94],
  [91, 94],
] as const;
const ENDS = [
  [74, 90],
  [86, 90],
] as const;

export function weddingDress(season: Season): SceneryMark[] {
  const winter = season === "winter";
  const at = (
    art: SceneryName,
    spots: readonly (readonly [number, number])[],
  ): Piece[] => spots.map(([x, y]) => [art, x, y]);
  return [
    ...ALWAYS,
    ...at(winter ? "camp-bench" : "hay-seat", SEATS),
    ...at(winter ? "wedding-candles" : "flower-tub", ENDS),
  ].map(([art, x, y]) => ({ art, x, y }));
}
