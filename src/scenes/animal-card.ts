import type Phaser from "phaser";
import {
  type Animal,
  animalSheet,
  type mealOf,
  FRIENDSHIP_PER_HEART,
  hearts as heartsOf,
  isAdult,
  MAX_FRIENDSHIP,
  moodWord,
  SPECIES,
} from "../core/animals";
import type { MarkName } from "../core/marks";
import { animalCell, animalTexture } from "./art-animal";
import { hearts, mark } from "./marks";
import { button, portraitWell, TEXT } from "./ui-kit";

/** The size of a card's inside, for a caller that lays out more than one. */
export const ANIMAL_CARD = { w: 372, h: 144 } as const;

const WELL = 144;
/** The picture's well of the smaller card, for a page of them (the Animals tab). */
export const ANIMAL_CARD_SMALL = 112;

/** The mood's face. */
export const moodMark = (a: Animal): MarkName =>
  a.mood >= 150
    ? "mood-good"
    : moodWord(a) === "low"
      ? "mood-low"
      : "mood-fine";

type Meal = ReturnType<typeof mealOf>;

const MEAL_WORDS: Record<Meal, string> = {
  eaten: "Has eaten today",
  waiting: "Hay is on the bench",
  hungry: "Hungry",
};

/** What kind of animal it is: "Hen", or "Young chicken". */
export function kindWords(a: Animal): string {
  const s = isAdult(a)
    ? SPECIES[a.species].grown
    : `young ${SPECIES[a.species].name.toLowerCase()}`;
  return s.charAt(0).toUpperCase() + s.slice(1);
}

/** The card's words in one piece, for the key cursor. */
export function animalWords(a: Animal, meal: Meal): string {
  return [
    `${a.name}, ${kindWords(a).toLowerCase()}`,
    `${heartsOf(a)} of ${MAX_FRIENDSHIP / FRIENDSHIP_PER_HEART} hearts`,
    `Mood: ${moodWord(a)}`,
    MEAL_WORDS[meal],
    a.petted ? "Petted today" : "Not petted today",
  ].join("\n");
}

/**
 * The inside of an animal's card (note 167): its picture, its name, its hearts, and marks for its mood, whether it has
 * eaten and whether it was petted today, each with its words on hover. With `onName` there is a Name button under them.
 * `well` is the picture's side: `ANIMAL_CARD_SMALL` for the smaller card, which has no room for the button.
 * Returns everything drawn, for a screen that redraws.
 */
export function drawAnimalCard(
  scene: Phaser.Scene,
  x: number,
  y: number,
  a: Animal,
  meal: Meal,
  onName?: () => void,
  well = WELL,
): Phaser.GameObjects.GameObject[] {
  const before = scene.children.length;
  const { inner } = portraitWell(scene, x, y, well);
  // Whole multiples only, so the pixels stay square.
  const cell = animalCell(animalSheet(a));
  scene.add
    .image(x + well / 2, y + well / 2, animalTexture(scene, a), "down-0")
    .setScale(Math.max(1, Math.floor(inner / cell)));
  const at = x + well + 20;
  scene.add.text(at, y - 6, a.name, TEXT.title);
  const total = MAX_FRIENDSHIP / FRIENDSHIP_PER_HEART;
  const full = heartsOf(a);
  hearts(scene, at, y + 36, full, total, {
    unit: 4,
    part: (a.friendship % FRIENDSHIP_PER_HEART) / FRIENDSHIP_PER_HEART,
    words: `${kindWords(a)}, ${full} of ${total} hearts`,
  });
  const mood = moodWord(a);
  mark(scene, at, y + 72, moodMark(a), `Mood: ${mood}`);
  mark(
    scene,
    at + 44,
    y + 72,
    meal === "hungry" ? "hungry" : "fed",
    MEAL_WORDS[meal],
  );
  mark(
    scene,
    at + 88,
    y + 72,
    a.petted ? "petted" : "unpetted",
    a.petted ? "Petted today" : "Not petted today",
  );
  if (onName) button(scene, at, y + well - 32, 120, 36, "Name", onName);
  return scene.children.list.slice(before);
}
