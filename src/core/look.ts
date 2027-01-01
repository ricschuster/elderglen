/**
 * The player's look and the choices of the new game screen (note 121, note 122 for the pet):
 * one saved record, plus the pure rules for loading, randomising and the OK gate.
 */
import petCoats from "../content/pet-coats.json";
import skinTones from "../content/skin-tones.json";
import {
  BODY_IDS,
  type BodyId,
  DEFAULT_BODY,
  type DrawnBodyId,
  parseBodyId,
} from "./body";
import {
  isSkirt,
  pieceById,
  type PieceKind,
  START_SKIRT,
  type Tint,
} from "./clothes";
import { hatById, type Wardrobe, wearId } from "./hats";

export const PET_KINDS = ["cat", "dog", "fox", "beaver"] as const;
export type PetKind = (typeof PET_KINDS)[number];
export type PetCoat = 0 | 1 | 2;

/** Coat colours, three per kind (note 122 ruling 1), from `src/content/pet-coats.json`. */
export const PET_COATS = petCoats as unknown as Record<
  PetKind,
  readonly [string, string, string]
>;

/** The four fixed boot colours (note 121 look parts). */
export const BOOT_COLOURS = ["#4a3a2a", "#2e2a28", "#7a4a2a", "#5a5a66"];

/** The hairstyles the player may wear (note 150), in the order the new game screen steps through. */
export const HAIR_STYLES: readonly { id: string; name: string }[] = [
  { id: "short", name: "Short" },
  { id: "crop", name: "Cropped" },
  { id: "side-part", name: "Side parting" },
  { id: "undercut", name: "Undercut" },
  { id: "quiff", name: "Quiff" },
  { id: "messy", name: "Messy" },
  { id: "tufts", name: "Tufts" },
  { id: "mohawk", name: "Mohawk" },
  { id: "bowl", name: "Bowl cut" },
  { id: "shaggy", name: "Shaggy" },
  { id: "curls-short", name: "Short curls" },
  { id: "curls-mop", name: "Mop of curls" },
  { id: "wild", name: "Wild" },
  { id: "bob", name: "Bob" },
  { id: "bob-fringe", name: "Bob with fringe" },
  { id: "swept", name: "Swept out" },
  { id: "shoulder", name: "Shoulder length" },
  { id: "long", name: "Long" },
  { id: "long-wavy", name: "Long waves" },
  { id: "low-tail", name: "Low ponytail" },
  { id: "ponytail", name: "High ponytail" },
  { id: "pigtails", name: "Pigtails" },
  { id: "braid", name: "One braid" },
  { id: "braids-two", name: "Two braids" },
  { id: "crown-braid", name: "Crown braid" },
  { id: "bun", name: "Bun" },
  { id: "buns", name: "Two buns" },
  { id: "bald-ring", name: "Balding" },
  { id: "bald", name: "Bald" },
];

/** The style a new farmer starts with, until the player picks one. */
export function startingHair(body: DrawnBodyId): string {
  return isFemale(body) ? "shoulder" : "short";
}

export interface PlayerLook {
  name: string;
  farmName: string;
  favourite: string;
  body: BodyId;
  skin: string;
  hair: string;
  /** An id from `HAIR_STYLES`. */
  hairStyle: string;
  eyes: string;
  shirt: string;
  pants: string;
  boots: string;
  pet: { kind: PetKind; coat: PetCoat };
}

export const NAME_MAX = 12;

/** What the home mirror changes (note 158). */
export type Face = Pick<PlayerLook, "hair" | "hairStyle" | "eyes">;

export const faceOf = ({ hair, hairStyle, eyes }: Face): Face => ({
  hair,
  hairStyle,
  eyes,
});

/** The default look: the colours of the original player (`PLAYER_LOOK` in the art). */
export const DEFAULT_LOOK: PlayerLook = {
  name: "",
  farmName: "",
  favourite: "",
  body: DEFAULT_BODY,
  skin: "#f0c8a0",
  hair: "#6a4426",
  hairStyle: "short",
  eyes: "#3a5a8a",
  shirt: "#3f6fb8",
  pants: "#5a4a3a",
  boots: "#4a3a2a",
  pet: { kind: "cat", coat: 0 },
};

export type People = "human" | "elf" | "wizard" | "halfling" | "dwarf";
export const PEOPLES: readonly People[] = [
  "human",
  "elf",
  "wizard",
  "halfling",
  "dwarf",
];

export function peopleOf(body: DrawnBodyId): People {
  return body.split("-")[0] as People;
}
export function isFemale(body: DrawnBodyId): boolean {
  return body.endsWith("-f");
}
export function bodyOf(people: People, female: boolean): BodyId {
  return parseBodyId(`${people}-${female ? "f" : "m"}`);
}

/** The eight skin tones of a body's people. */
export function skinTonesFor(body: DrawnBodyId): readonly string[] {
  return (skinTones as Record<string, string[]>)[peopleOf(body)] ?? [];
}

/** Move to another body: the skin snaps to the same index in the new people's list. */
export function withBody(look: PlayerLook, body: BodyId): PlayerLook {
  const from = skinTonesFor(look.body);
  const to = skinTonesFor(body);
  const at = Math.max(0, from.indexOf(look.skin));
  return { ...look, body, skin: to[at] ?? to[0] ?? look.skin };
}

const HEX = /^#[0-9a-f]{6}$/i;
const hexOr = (v: unknown, d: string): string =>
  typeof v === "string" && HEX.test(v) ? v.toLowerCase() : d;

/** A name trimmed to 1 to 12 characters; empty text stays empty (the OK gate refuses it). */
export function cleanName(v: unknown, d = ""): string {
  if (typeof v !== "string") return d;
  return v.replace(/\s+/g, " ").trim().slice(0, NAME_MAX).trim();
}

/** A whole face from loaded or sent data; undefined when any part is bad. */
export function parseFace(raw: unknown): Face | undefined {
  const r = (typeof raw === "object" && raw !== null ? raw : {}) as Record<
    string,
    unknown
  >;
  const hair = hexOr(r.hair, "");
  const eyes = hexOr(r.eyes, "");
  const hairStyle = HAIR_STYLES.find((s) => s.id === r.hairStyle)?.id;
  return hair && eyes && hairStyle ? { hair, hairStyle, eyes } : undefined;
}

/** A look from loaded data: every bad or missing field falls back to the default. */
export function parseLook(raw: unknown): PlayerLook {
  const r = (typeof raw === "object" && raw !== null ? raw : {}) as Record<
    string,
    unknown
  >;
  const d = DEFAULT_LOOK;
  const body = parseBodyId(typeof r.body === "string" ? r.body : undefined);
  const tones = skinTonesFor(body);
  const skin = hexOr(r.skin, d.skin);
  const pet = (typeof r.pet === "object" && r.pet !== null ? r.pet : {}) as {
    kind?: unknown;
    coat?: unknown;
  };
  const kind = PET_KINDS.find((k) => k === pet.kind) ?? d.pet.kind;
  const coat = pet.coat === 1 || pet.coat === 2 ? pet.coat : 0;
  return {
    name: cleanName(r.name),
    farmName: cleanName(r.farmName),
    favourite: cleanName(r.favourite),
    body,
    skin: tones.includes(skin) ? skin : (tones[0] ?? d.skin),
    hair: hexOr(r.hair, d.hair),
    hairStyle: HAIR_STYLES.find((s) => s.id === r.hairStyle)?.id ?? d.hairStyle,
    eyes: hexOr(r.eyes, d.eyes),
    shirt: hexOr(r.shirt, d.shirt),
    pants: hexOr(r.pants, d.pants),
    boots: hexOr(r.boots, d.boots),
    pet: { kind, coat },
  };
}

/** OK needs a name and a farm name (the favourite thing may stay empty). */
export function canStart(look: PlayerLook): boolean {
  return cleanName(look.name) !== "" && cleanName(look.farmName) !== "";
}

export interface Hsv {
  h: number; // 0 to 360
  s: number; // 0 to 1
  v: number; // 0 to 1
}

export function hexToHsv(hex: string): Hsv {
  const n = parseInt(hexOr(hex, "#000000").slice(1), 16);
  const r = ((n >> 16) & 255) / 255;
  const g = ((n >> 8) & 255) / 255;
  const b = (n & 255) / 255;
  const max = Math.max(r, g, b);
  const d = max - Math.min(r, g, b);
  let h = 0;
  if (d > 0) {
    if (max === r) h = ((g - b) / d) % 6;
    else if (max === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h = (h * 60 + 360) % 360;
  }
  return { h, s: max === 0 ? 0 : d / max, v: max };
}

/**
 * One key step on a colour: the hue, or with Shift the value and with Alt the saturation.
 * `d` is -1 or 1.
 */
export function stepColour(
  hex: string,
  d: number,
  shift: boolean,
  alt: boolean,
): string {
  const hsv = hexToHsv(hex);
  const unit = (v: number) => Math.min(1, Math.max(0, v + d * 0.05));
  if (shift) hsv.v = unit(hsv.v);
  else if (alt) hsv.s = unit(hsv.s);
  else hsv.h = (hsv.h + d * 10 + 360) % 360;
  return hsvToHex(hsv);
}

export function hsvToHex({ h, s, v }: Hsv): string {
  const hh = (((h % 360) + 360) % 360) / 60;
  const c = v * s;
  const x = c * (1 - Math.abs((hh % 2) - 1));
  const [r, g, b] = [
    [c, x, 0],
    [x, c, 0],
    [0, c, x],
    [0, x, c],
    [x, 0, c],
    [c, 0, x],
  ][Math.min(5, Math.floor(hh))] as [number, number, number];
  const m = v - c;
  const to = (f: number) =>
    Math.round((f + m) * 255)
      .toString(16)
      .padStart(2, "0");
  return `#${to(r)}${to(g)}${to(b)}`;
}

/**
 * A random look: body (and so the people), skin from that people's list, and the hair, eye,
 * shirt and trouser colours. Names, the favourite thing and the pet are kept.
 */
export function randomLook(look: PlayerLook, rand: () => number): PlayerLook {
  const pick = <T>(list: readonly T[]): T =>
    list[Math.min(list.length - 1, Math.floor(rand() * list.length))]!;
  const body = pick(BODY_IDS);
  const colour = (smin: number, smax: number, vmin: number, vmax: number) =>
    hsvToHex({
      h: rand() * 360,
      s: smin + rand() * (smax - smin),
      v: vmin + rand() * (vmax - vmin),
    });
  return {
    ...look,
    body,
    skin: pick(skinTonesFor(body)),
    hair: colour(0.2, 0.85, 0.2, 0.9),
    hairStyle: pick(HAIR_STYLES).id,
    eyes: colour(0.3, 0.8, 0.35, 0.8),
    shirt: colour(0.35, 0.8, 0.4, 0.9),
    pants: colour(0.2, 0.6, 0.25, 0.7),
    boots: pick(BOOT_COLOURS),
  };
}

export function tintHex({ h, s, v }: Tint): string {
  const part = (n: number): string => {
    const k = (n + h / 60) % 6;
    const value = v - v * s * Math.max(0, Math.min(k, 4 - k, 1));
    return Math.round(value * 255)
      .toString(16)
      .padStart(2, "0");
  };
  return `#${part(5)}${part(3)}${part(1)}`;
}

/** The colour of the hat, shirt or trousers worn from the wardrobe, dye included; undefined when none is. */
export function wornColour(
  wardrobe: Wardrobe,
  kind: "hat" | PieceKind,
): string | undefined {
  const id = wardrobe.wornOf(kind);
  if (id === undefined) return undefined;
  const tint = wardrobe.tintOf(kind, id);
  if (tint) return tintHex(tint);
  return (kind === "hat" ? hatById(id) : pieceById(kind, id))?.color;
}

/** A look to paint, with the ids of the shirt and trousers that are on: each may have its own cut (note 170). */
export interface DressedLook extends PlayerLook {
  cut?: { shirt?: string; pants?: string };
  /** The creator's trousers colour, which shows on the legs under a skirt. */
  legs?: string;
}

/** The same look with one shirt or pair of trousers on, in a colour: to try a piece. */
export function tryOn(
  look: DressedLook,
  kind: PieceKind,
  id: string,
  colour: string,
): DressedLook {
  return {
    ...look,
    ...(kind === "pants" ? { legs: look.legs ?? look.pants } : {}),
    [kind]: colour,
    cut: { ...look.cut, [kind]: id },
  };
}

/** The look to paint: a worn shirt or trousers replaces the creator's colour (note 146 G32). */
export function dressedLook(look: PlayerLook, wardrobe: Wardrobe): DressedLook {
  const shirt = wardrobe.wornOf("shirt");
  const pants = wardrobe.wornOf("pants");
  return {
    ...look,
    ...(shirt || pants
      ? { cut: { ...(shirt && { shirt }), ...(pants && { pants }) } }
      : {}),
    ...(isSkirt(pants) ? { legs: look.pants } : {}),
    shirt: wornColour(wardrobe, "shirt") ?? look.shirt,
    pants: wornColour(wardrobe, "pants") ?? look.pants,
  };
}

/** A new farmer as the creator shows them: a body with a skirt has one on, in the shirt's colour (note 170). */
export const startingLook = (look: PlayerLook): DressedLook =>
  isFemale(look.body) ? tryOn(look, "pants", START_SKIRT, look.shirt) : look;

/**
 * Put the starting skirt on a farmer whose body was drawn with one, in the shirt colour seen now (note 170). Nothing
 * is given when the trousers slot is taken. For a new farmer, and once for an old save.
 */
export function giveStartSkirt(look: PlayerLook, wardrobe: Wardrobe): void {
  if (!isFemale(look.body) || wardrobe.pantsWorn !== undefined) return;
  const colour = wornColour(wardrobe, "shirt") ?? look.shirt;
  wardrobe.setWorn("pants", wearId("pants", START_SKIRT, hexToHsv(colour)));
}
