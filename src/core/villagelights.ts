import type { Glow } from "./lights";
import type { FarmMap } from "./map";

/**
 * The light of Hearthwell's houses in the evening (note 147 W2): where each building's lit
 * windows, wall lamps and fires lift the night. The pictures are `<building>-lit` over the building
 * (`art-village.ts`); they and these pools go on and off with the village lamps (note 129).
 * Pure: no Phaser here.
 */
interface House {
  /** The door's foot in the building's picture, in px (the export's anchor). */
  anchor: readonly [number, number];
  /** The middle of each light in the picture, in px, and its radius in tiles. */
  lights: readonly (readonly [number, number, number])[];
}

/** By the id of the door's exit. */
const HOUSES: Readonly<Record<string, House>> = {
  inn: {
    anchor: [120, 203],
    lights: [
      // The burrow behind, the guest rooms, the common room, the porch lamps.
      [38, 92, 1],
      [112, 94, 1],
      [170, 90, 1],
      [216, 92, 1],
      [39, 143, 1.5],
      [95, 143, 1.5],
      [151, 143, 1.5],
      [207, 143, 1.5],
      [28, 183, 2],
      [206, 183, 2],
      [96, 180, 2.5],
      [142, 180, 2.5],
    ],
  },
  hatter: {
    anchor: [88, 167],
    lights: [
      [88, 62, 1],
      [44, 89, 1],
      [132, 89, 1],
      [40, 149, 2.2],
      [88, 143, 1.2],
    ],
  },
  "general-store": {
    anchor: [88, 167],
    lights: [
      [56, 89, 1],
      [120, 89, 1],
      [47, 148, 2.2],
      [88, 143, 1.2],
    ],
  },
  smithy: {
    anchor: [88, 167],
    lights: [
      [30, 92, 1],
      [146, 92, 1],
      // The forge.
      [60, 152, 2.5],
    ],
  },
  sawmill: {
    anchor: [120, 207],
    lights: [
      [38, 112, 1.2],
      [178, 112, 1.2],
    ],
  },
  healer: {
    anchor: [88, 179],
    lights: [
      [50, 147, 1.8],
      [126, 147, 1.8],
    ],
  },
  library: {
    anchor: [88, 175],
    lights: [
      [88, 52, 1.2],
      [43, 120, 1.4],
      [136, 120, 1.4],
      // The lamp by the door.
      [121, 145, 2.5],
    ],
  },
  outpost: {
    anchor: [104, 223],
    lights: [
      [170, 116, 1.3],
      [138, 178, 1.6],
      // The lantern by the door.
      [64, 192, 2.5],
    ],
  },
  "burrow-young": {
    anchor: [72, 127],
    lights: [
      [48, 99, 1.2],
      [100, 96, 1.2],
    ],
  },
  "burrow-retired": { anchor: [72, 127], lights: [[32, 100, 1.4]] },
  "burrow-gardener": {
    anchor: [72, 127],
    lights: [
      [44, 100, 1.2],
      [100, 100, 1.2],
      [50, 115, 1.2],
      [95, 115, 1.2],
    ],
  },
  hall: {
    anchor: [144, 211],
    lights: [
      [40, 155, 2],
      [92, 155, 2],
      [196, 155, 2],
      [248, 155, 2],
    ],
  },
};

/** The homes that stand alone on the wild maps (note 147 W2b), by map and the door's exit. */
const OUTLYING: Readonly<Record<string, Readonly<Record<string, House>>>> = {
  forest: {
    farmstead: {
      anchor: [72, 159],
      lights: [
        [39, 127, 1.6],
        [105, 127, 1.6],
      ],
    },
    hermit: {
      anchor: [56, 199],
      lights: [
        [70, 100, 1.4],
        [57, 132, 1.2],
      ],
    },
  },
  mountain: {
    forge: {
      anchor: [56, 149],
      lights: [
        // The fire inside and the lamp on the wall.
        [40, 144, 3],
        [126, 92, 2],
      ],
    },
  },
  delta: {
    fisher: {
      anchor: [72, 143],
      lights: [
        [30, 78, 1],
        [34, 111, 1.8],
        [116, 111, 1.8],
      ],
    },
    elf: {
      anchor: [56, 127],
      lights: [
        [28, 101, 1.6],
        [84, 101, 1.6],
      ],
    },
  },
};

/**
 * The square on an ordinary evening: the lanterns hung on the well and the stall, and the faint
 * light all its lamps together leave in the middle, where no lamp may stand.
 */
const SQUARE: readonly Glow[] = [
  { x: 66.6, y: 66, radius: 3, onlyAtNight: true, soft: true },
  { x: 82.4, y: 65.6, radius: 2.5, onlyAtNight: true, soft: true },
];
const SQUARE_MIDDLE: Glow = {
  x: 74.5,
  y: 69.5,
  radius: 9,
  onlyAtNight: true,
  soft: true,
  strength: 0.24,
};

/**
 * The glows of the houses on a map, by their doors. The hall is dark until it is restored, and the
 * middle of the square brings its own light when a festival stands there (`festive`).
 */
export function houseGlows(
  map: Pick<FarmMap, "exits">,
  mapId: string,
  hallRestored: boolean,
  festive = false,
): Glow[] {
  const village = mapId === "hearthwell";
  const houses = village ? HOUSES : OUTLYING[mapId];
  if (!houses) return [];
  const square = village
    ? [...SQUARE, ...(festive ? [] : [SQUARE_MIDDLE])]
    : [];
  const homes = map.exits.flatMap((door) => {
    const house = houses[door.id];
    if (!house || (door.id === "hall" && !hallRestored)) return [];
    const [ax, ay] = house.anchor;
    return house.lights.map(([px, py, radius]) => ({
      x: door.x + (px - ax) / 16,
      y: door.y + 0.5 + (py - ay) / 16,
      radius,
      onlyAtNight: true,
      soft: true,
    }));
  });
  return [...homes, ...square];
}
