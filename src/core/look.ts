/**
 * The player's look and the choices of the new game screen (note 121, note 122 for the pet):
 * one saved record, plus the pure rules for loading, randomising and the OK gate.
 */
import skinTones from "../content/skin-tones.json";
import { BODY_IDS, type BodyId, DEFAULT_BODY, parseBodyId } from "./body";

export const PET_KINDS = ["cat", "dog", "fox", "beaver"] as const;
export type PetKind = (typeof PET_KINDS)[number];
export type PetCoat = 0 | 1 | 2;

/** Placeholder coat colours, three per kind (note 122 ruling 1). */
export const PET_COATS: Record<PetKind, readonly [string, string, string]> = {
  cat: ["#d9a05b", "#4a4a52", "#e8e2d0"],
  dog: ["#a8794a", "#2f2a28", "#d8c8a0"],
  fox: ["#d4702a", "#8a8a92", "#f0e8d8"],
  beaver: ["#7a5230", "#5a4636", "#a98a62"],
};

/** The four fixed boot colours (note 121 look parts). */
export const BOOT_COLOURS = ["#4a3a2a", "#2e2a28", "#7a4a2a", "#5a5a66"];

export interface PlayerLook {
  name: string;
  farmName: string;
  favourite: string;
  body: BodyId;
  skin: string;
  hair: string;
  eyes: string;
  shirt: string;
  pants: string;
  boots: string;
  pet: { kind: PetKind; coat: PetCoat };
}

export const NAME_MAX = 12;

/** The default look: the colours of the original player (`PLAYER_LOOK` in the art). */
export const DEFAULT_LOOK: PlayerLook = {
  name: "",
  farmName: "",
  favourite: "",
  body: DEFAULT_BODY,
  skin: "#f0c8a0",
  hair: "#6a4426",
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

export function peopleOf(body: BodyId): People {
  return body.split("-")[0] as People;
}
export function isFemale(body: BodyId): boolean {
  return body.endsWith("-f");
}
export function bodyOf(people: People, female: boolean): BodyId {
  return parseBodyId(`${people}-${female ? "f" : "m"}`);
}

/** The eight skin tones of a body's people. */
export function skinTonesFor(body: BodyId): readonly string[] {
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
    eyes: colour(0.3, 0.8, 0.35, 0.8),
    shirt: colour(0.35, 0.8, 0.4, 0.9),
    pants: colour(0.2, 0.6, 0.25, 0.7),
    boots: pick(BOOT_COLOURS),
  };
}
