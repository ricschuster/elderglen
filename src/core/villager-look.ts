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
  boots: string;
  /** Eye colour (the eye layer); the default look's when absent. */
  eyes?: string;
}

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
  return {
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
