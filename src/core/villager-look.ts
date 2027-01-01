/**
 * Villagers on the shared bodies (note 121, villager rulings 19 and 20): the looks in
 * `src/content/villager-looks.json` resolved to a body id and colours. Pure, so it is
 * unit tested; the compositing is in `src/scenes/art-body.ts`.
 */
import looksData from "../content/villager-looks.json";
import { childBodyOf, type DrawnBodyId, parseBodyId } from "./body";
import { skinTonesFor } from "./look";

/** The colours the layered body takes. */
export interface BodyColours {
  skin: string;
  hair: string;
  shirt: string;
  pants: string;
  /** The trousers under a skirt worn in `pants`. */
  legs?: string;
  boots: string;
  /** Eye colour (the eye layer); the default look's when absent. */
  eyes?: string;
}

/**
 * The face items of note 121 (package A1): drawn under the hair front layer (on the skin)
 * or over it (worn on top of the hair). Fixed colours, sheets `people-<body>-acc-<id>`, not
 * loaded at boot.
 */
export const FACE_ITEMS = {
  freckles: "under",
  blush: "under",
  scar: "under",
  "glasses-round": "over",
  "glasses-square": "over",
  monocle: "over",
  earring: "over",
  "earring-stud": "over",
  "freckles-few": "under",
  flower: "over",
  eyepatch: "over",
} as const;
export type FaceItem = keyof typeof FACE_ITEMS;

/**
 * The facial hair of note 121 (package A2): its own slot beside the face item, drawn in the
 * hair colour (sheets `people-<body>-acc-<id>` on the hair ramp, not loaded at boot). Over the
 * shirt and the under-hair face items, under the hair front layer.
 */
export const FACIAL_HAIR = [
  "stubble",
  "moustache",
  "beard-short",
  "beard-long",
  "beard-braided",
  "sideburns",
  "sideburns-thin",
] as const;
export type FacialHair = (typeof FACIAL_HAIR)[number];

/** What a person wears beyond the base layers. */
export interface BodyExtras {
  faceItems?: readonly FaceItem[];
  /** Drawn in this order, in the hair colour. */
  facialHair?: readonly FacialHair[];
  /** The garment layer (`people-<body>-outfit-<name>`) and its cloth colour. */
  outfit?: { name: string; colour: string };
  /** One colour for a whole face item (gold spectacles). */
  tints?: Partial<Record<FaceItem, string>>;
}

/** Garments with a `-cut` sheet, which erases the base layers' shape before the garment. */
export const CUT_OUTFITS: readonly string[] = ["overalls"];

export interface VillagerLook {
  id: string;
  /** The body drawn (see `villagerBody`). */
  body: DrawnBodyId;
  /** Hairstyle id, as in `art/people/<body>/people-<body>-hair-<id>-*`. */
  hairStyle: string;
  eyes: string;
  child: boolean;
  outfit: string;
  colours: BodyColours;
  extras?: BodyExtras;
}

interface RawLook {
  body: string;
  child?: boolean;
  skin: number;
  hair: string;
  hairColour: string;
  eyes: string;
  shirt: string;
  pants: string;
  boots: string;
  outfit?: string;
  /** Draws the `outfit` garment in this colour; without it only shirt and trousers show. */
  outfitColour?: string;
  faceItems?: FaceItem[];
  facialHair?: FacialHair[];
  tints?: Partial<Record<FaceItem, string>>;
}

function extrasOf(raw: RawLook): BodyExtras | undefined {
  const { faceItems, facialHair, tints, outfit, outfitColour } = raw;
  const garment =
    outfit && outfitColour ? { name: outfit, colour: outfitColour } : undefined;
  if (!faceItems && !facialHair && !garment) return undefined;
  return {
    ...(faceItems && { faceItems }),
    ...(facialHair && { facialHair }),
    ...(garment && { outfit: garment }),
    ...(tints && { tints }),
  };
}

const RAW = (looksData as unknown as { looks: Record<string, RawLook> }).looks;

/**
 * The one place the drawn body is chosen. Child villagers draw their people's child body
 * (ruling 19); a people with none draws the adult body.
 */
export function villagerBody(raw: {
  body: string;
  child?: boolean;
}): DrawnBodyId {
  const adult = parseBodyId(raw.body);
  return (raw.child === true && childBodyOf(adult)) || adult;
}

export function resolveVillagerLook(id: string, raw: RawLook): VillagerLook {
  const body = villagerBody(raw);
  const tones = skinTonesFor(body);
  const extras = extrasOf(raw);
  return {
    ...(extras && { extras }),
    id,
    body,
    hairStyle: raw.hair,
    eyes: raw.eyes,
    child: raw.child === true,
    outfit: raw.outfit ?? "shirt",
    colours: {
      skin: tones[raw.skin] ?? tones[0] ?? "#f0c8a0",
      hair: raw.hairColour,
      shirt: raw.shirt,
      pants: raw.pants,
      boots: raw.boots,
      eyes: raw.eyes,
    },
  };
}

export const VILLAGER_IDS: readonly string[] = Object.keys(RAW);

/** Every villager's look, resolved. */
export function villagerLooks(): VillagerLook[] {
  return VILLAGER_IDS.map((id) => resolveVillagerLook(id, RAW[id]!));
}

export function villagerLook(id: string): VillagerLook | undefined {
  const raw = RAW[id];
  return raw ? resolveVillagerLook(id, raw) : undefined;
}

/** The body and hairstyle pairs the villagers wear (for loading the sheets). */
export function villagerHairPairs(): { body: DrawnBodyId; style: string }[] {
  const seen = new Set<string>();
  const out: { body: DrawnBodyId; style: string }[] = [];
  for (const l of villagerLooks()) {
    const k = `${l.body}/${l.hairStyle}`;
    if (seen.has(k)) continue;
    seen.add(k);
    out.push({ body: l.body, style: l.hairStyle });
  }
  return out;
}

/** A garment's layers, back to front. */
export function outfitLayers(name: string): string[] {
  const cut = CUT_OUTFITS.includes(name) ? [`outfit-${name}-cut`] : [];
  return [...cut, `outfit-${name}`];
}

/** The garment and accessory sheets the villagers wear, once each (for loading). */
export function villagerExtraLayers(): {
  body: DrawnBodyId;
  layer: string;
}[] {
  const out = new Map<string, { body: DrawnBodyId; layer: string }>();
  for (const { body, extras } of villagerLooks()) {
    const layers = [
      ...(extras?.faceItems ?? []).map((i) => `acc-${i}`),
      ...(extras?.facialHair ?? []).map((i) => `acc-${i}`),
      ...(extras?.outfit ? outfitLayers(extras.outfit.name) : []),
    ];
    for (const layer of layers) out.set(`${body}/${layer}`, { body, layer });
  }
  return [...out.values()];
}
