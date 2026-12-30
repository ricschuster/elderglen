import type Phaser from "phaser";
import shadowData from "../../art/placed/pond-fish.json";
import { dateOf } from "../core/calendar";
import { isFarmMap } from "../core/farmtypes";
import { FARM_STORE } from "../core/mapstore";
import { FISH_POND, pondFishAt, pondLook } from "../core/pond";
import type { PondFish } from "../core/pond";
import { iconKey } from "./art";
import { DEPTH, sortDepth } from "./depth";
import type { FarmScene } from "./FarmScene";
import { propShadow } from "./shadows";

/**
 * The farm's fish ponds (note 93, "The pond's real art"), from art/placed/pond-*.png. The water, the
 * fish and the rim lie flat on the ground, in that order, so no fish shows over the stones. The reeds, the
 * sign, the bucket with its bubble and the wish mark stand, each sorted by its own foot.
 */
const PX = 5 * 16;
/** The body pictures' rows over the pond's top tile row. */
const RISE = 20;
const FLAT = { water: 0.1, deep: 0.15, fish: 0.2, rim: 0.3 } as const;
/** Each standing part: its top left in pond pixels, and its foot row. */
const REEDS = { x: 0, y: -24, foot: 22 };
const SIGN = { x: 58, y: -18, foot: 11 };
const BUCKET = { x: 0, y: 58, foot: 77 };
const BUBBLE = { x: 0, y: 31, foot: 77.2 };
const WISH = { x: 33, y: 22, foot: 45 };
/** The item pictures: on the sign's board, and in the bubble; the count's right end and top. */
const SIGN_ICON = { x: 61, y: -11, foot: 11.2 };
const SIGN_COUNT = { x: 79, y: 0, foot: 11.4 };
const BUBBLE_ICON = { x: 3, y: 34, foot: 77.4 };

/** The pit's heap of stones: the middle of its foot, its foot row and its width. */
const HEAP_SHADOW = [66, 77, 25] as const;

const SHADOWS = shadowData.shadows as Record<string, string[]>;

/** A new pond's own pictures, from the corner of its footprint, for the placing view (note 160). */
export const pondParts = (season: string) => [
  { key: `fish-pond-water-river-${season}`, x: 0, y: -RISE },
  { key: `fish-pond-rim-${season}`, x: 0, y: -RISE },
  { ...REEDS, key: `fish-pond-reeds-${season}` },
];

interface PondView {
  x: number;
  y: number;
  fish: Phaser.GameObjects.Image[];
}
/** The ponds with fish on the map drawn now; none off the farm. */
const views = new WeakMap<FarmScene, PondView[]>();

/** The picture of a fish: nose right, up right or up; the other ways are its mirrors. */
const fishKey = (f: PondFish): string =>
  `fish-pond-fish-${f.dy === 0 ? "e" : f.dx === 0 ? "n" : "d"}-${f.tail}`;

function pose(image: Phaser.GameObjects.Image, v: PondView, f: PondFish) {
  const x = v.x + f.x;
  const y = v.y + f.y;
  if (image.x !== x || image.y !== y) image.setPosition(x, y);
  const key = fishKey(f);
  if (image.texture.key !== key) image.setTexture(key);
  image.setFlip(f.dx < 0, f.dy > 0);
}

export function drawPonds(farm: FarmScene): void {
  const drawn: PondView[] = [];
  views.set(farm, drawn);
  if (!isFarmMap(farm.mapId)) return;
  const { season } = dateOf(farm.state.day.clock.day);
  const snow = season === "winter" ? "-winter" : "";
  const ts = farm.map.tileSize;
  for (const p of farm.state.placed.each(FARM_STORE)) {
    if (p.id !== FISH_POND) continue;
    const look = pondLook(p);
    const left = p.x * ts;
    const top = p.y * ts;
    const add = (x: number, y: number, key: string, depth: number) => {
      const image = farm.add
        .image(left + x, top + y, key)
        .setOrigin(0, 0)
        .setDepth(depth);
      farm.uiCamera.ignore(image);
      farm.sprites.push(image);
      return image;
    };
    const flat = (key: string, over: number) =>
      add(0, -RISE, key, DEPTH.decal + over);
    const stand = (at: { x: number; y: number; foot: number }, key: string) =>
      add(at.x, at.y, key, sortDepth(top + at.foot));
    // A hole casts no shadow; while it is dug only the heap of stones at its near right does.
    const [cx, foot, wide] = look.building ? HEAP_SHADOW : [PX / 2, PX - 1, PX];
    const shadow = propShadow(farm, left + cx, top + foot, wide);
    shadow.setDepth(DEPTH.decal);
    farm.uiCamera.ignore(shadow);
    farm.sprites.push(shadow);
    if (look.building) {
      flat(`fish-pond-pit-${season}`, FLAT.rim);
      continue;
    }
    const water = look.water === "river" ? `river-${season}` : look.water;
    flat(`fish-pond-water-${water}`, FLAT.water);
    flat(`fish-pond-rim-${season}`, FLAT.rim);
    stand(REEDS, `fish-pond-reeds-${season}`);
    const view: PondView = { x: left, y: top, fish: [] };
    const tones = SHADOWS[water]!.map((c) => parseInt(c.slice(1), 16));
    for (let i = 0; i < look.fish; i++) {
      const f = pondFishAt(i, left, top, farm.swimMs);
      const image = add(
        f.x,
        f.y,
        fishKey(f),
        DEPTH.decal + (f.deep ? FLAT.deep : FLAT.fish),
      )
        .setOrigin(0.5, 0.5)
        .setTint(tones[f.deep ? 1 : 0]!);
      pose(image, view, f);
      view.fish.push(image);
    }
    if (view.fish.length > 0) drawn.push(view);
    const icon = look.species && iconKey(look.species);
    if (look.species) {
      stand(SIGN, `fish-pond-sign${snow}`);
      if (icon) stand(SIGN_ICON, icon);
      stand(SIGN_COUNT, `fish-pond-count-${look.count}`).setOrigin(1, 0);
    }
    stand(BUCKET, `fish-pond-bucket-${look.out ? "full" : "empty"}${snow}`);
    if (look.out) {
      stand(BUBBLE, "fish-pond-bubble");
      const good = iconKey(look.out);
      if (good) stand(BUBBLE_ICON, good);
    }
    if (look.asks) stand(WISH, "fish-pond-wish");
  }
}

/** Per frame: the fish of each pond in view drift on. Ponds out of view, and other maps, cost nothing. */
export function updatePonds(farm: FarmScene): void {
  const drawn = views.get(farm);
  if (!drawn?.length) return;
  const { left, right, top, bottom } = farm.cameras.main.worldView;
  for (const v of drawn) {
    if (v.x > right || v.x + PX < left || v.y > bottom || v.y + PX < top)
      continue;
    v.fish.forEach((image, i) =>
      pose(image, v, pondFishAt(i, v.x, v.y, farm.swimMs)),
    );
  }
}
