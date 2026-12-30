declare module "virtual:box" {
  import type { LanternEvent } from "../../../src/core/lanterngame";
  export const SOUNDS: Partial<Record<LanternEvent, string>>;
  export const SOFTER: Partial<Record<LanternEvent, number>>;
  export const HOW_TO: string[];
  export const CARD_GUARD: number;
}

declare module "virtual:assets" {
  export const SHEET_URL: string;
  export const SHEET: {
    cell: [number, number];
    names: string[];
    sizes?: Record<string, number[]>;
  };
  export const FONT_URL: string;
  export const MUSIC_ID: string;
  export const AUDIO: Record<string, string>;
}
