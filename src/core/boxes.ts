/**
 * The game boxes (notes 157 and 171): what the rest of the rules need to know about each.
 * A box's id is also its furniture piece, its service kind in the inn, the screen it opens,
 * its prize letter's trigger and the intent a guest sends. Free of Phaser and the DOM.
 */
import { CART_BOX } from "./cartbox";
import { LANTERN_BOX } from "./lanternbox";
import type { GameState } from "./save";

export interface BoxDef {
  id: string;
  /** What Action says at the box. */
  words: string;
  /** True once the local player has won on it: the box comes by letter the next morning. */
  won: (g: GameState) => boolean;
}

export const BOXES: readonly BoxDef[] = [
  {
    id: LANTERN_BOX,
    words: "Play at the lantern box",
    won: (g) => g.lanternBox.won,
  },
  {
    id: CART_BOX,
    words: "Play The Runaway Cart",
    won: (g) => g.cartBox.won,
  },
];

export const boxById = (id: string): BoxDef | undefined =>
  BOXES.find((b) => b.id === id);

export const isBox = (id: string): boolean => boxById(id) !== undefined;
