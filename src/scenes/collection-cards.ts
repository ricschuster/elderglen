/**
 * The collections that are not lists of items, as cards of pictures (note 167): the hall's
 * bundles, the slayer goals, the skills, the elderfruit and the valley's people.
 */
import Phaser from "phaser";
import { BUNDLES } from "../core/bundles";
import { slayerKills, SLAYER_GOALS } from "../core/creatures";
import { WALKERS } from "../core/creature-pose";
import { ELDERFRUIT_TOTAL } from "../core/elderfruit";
import { socialRows } from "../core/menupages";
import type { GameState } from "../core/save";
import { MAX_LEVEL, SKILLS } from "../core/skills";
import { creatureTexture } from "./art-creatures";
import { bundleIcon } from "./HallScene";
import { fitIcon } from "./icon-fit";
import { markImage } from "./keyhelp";
import { picture } from "./pixel-marks";
import { addPortrait } from "./portrait";
import { COLOR, icon, TEXT } from "./ui-kit";
import { itemIcon } from "./ui-items";

export interface CollectionCard {
  name: string;
  done: boolean;
  /** Not reached yet: the cell is faded. */
  faded?: boolean;
  /** One line for the detail panel. */
  about: string;
  /** How far along, for a bar. */
  bar?: { value: number; max: number };
  hearts?: { filled: number; total: number };
  /** The picture, centred on (x, y) in a box of `size`. */
  art: (x: number, y: number, size: number) => Phaser.GameObjects.Image;
}

/** One object of several parts, which a grid cell can fade and destroy as its picture. */
function group(
  scene: Phaser.Scene,
  parts: Phaser.GameObjects.GameObject[],
): Phaser.GameObjects.Image {
  return scene.add.container(
    0,
    0,
    parts,
  ) as unknown as Phaser.GameObjects.Image;
}

function bundles(scene: Phaser.Scene, g: GameState): CollectionCard[] {
  return BUNDLES.map((b) => {
    const done = g.hall.complete(b.id);
    const given = done ? b.required : g.hall.handedIn(b.id).length;
    return {
      name: b.name,
      done,
      faded: !done,
      about: done ? "Done" : `${given} of ${b.required} brought to the hall`,
      bar: { value: given, max: b.required },
      art: (x, y, size) => {
        const key = bundleIcon(scene, b);
        const mark = fitIcon(scene.add.image(x, y, key), key, size);
        if (!done) return mark;
        const tick = scene.add
          .image(x + size / 2, y + size / 2, picture(scene, "mark-tick"))
          .setScale(2);
        return group(scene, [mark, tick]);
      },
    };
  });
}

function slayer(scene: Phaser.Scene, g: GameState): CollectionCard[] {
  return SLAYER_GOALS.map((s) => {
    const kills = slayerKills(s, g.combat.kills);
    const kind = s.kinds[0]!;
    return {
      name: s.name,
      done: kills >= s.goal,
      about: `${Math.min(kills, s.goal)} of ${s.goal} beaten`,
      bar: { value: Math.min(kills, s.goal), max: s.goal },
      art: (x, y, size) => {
        const pose = WALKERS.has(kind) ? "down-0" : "loop-0";
        const key = creatureTexture(scene, kind, pose);
        const image = fitIcon(scene.add.image(x, y, key), key, size);
        // Dark until one is beaten.
        if (kills === 0)
          image
            .setTint(COLOR.ink)
            .setTintMode(Phaser.TintModes.FILL)
            .setAlpha(0.6);
        return image;
      },
    };
  });
}

function skills(scene: Phaser.Scene, g: GameState): CollectionCard[] {
  return SKILLS.map((s) => {
    const level = Math.min(g.skills.level(s), MAX_LEVEL);
    return {
      name: s[0]!.toUpperCase() + s.slice(1),
      done: level >= MAX_LEVEL,
      about: `Level ${level} of ${MAX_LEVEL}`,
      bar: { value: level, max: MAX_LEVEL },
      art: (x, y, size) =>
        markImage(scene, x, y, `skill-${s}`, size) as Phaser.GameObjects.Image,
    };
  });
}

function elderfruit(scene: Phaser.Scene, g: GameState): CollectionCard[] {
  const eaten = Math.min(g.elderfruit, ELDERFRUIT_TOTAL);
  return [
    {
      name: "Elderfruit",
      done: eaten >= ELDERFRUIT_TOTAL,
      about: `${eaten} of ${ELDERFRUIT_TOTAL} eaten`,
      bar: { value: eaten, max: ELDERFRUIT_TOTAL },
      art: (x, y, size) => itemIcon(scene, x, y, "elderfruit", size)!,
    },
  ];
}

/** Faces, dark if unmet, with their hearts. They do not count toward the total yet. */
function friends(scene: Phaser.Scene, g: GameState): CollectionCard[] {
  return socialRows(g).map((r) => ({
    name: r.name,
    done: r.met && r.hearts >= r.maxHearts,
    about: r.met ? `${r.hearts} hearts` : "Not met yet",
    ...(r.met
      ? { hearts: { filled: r.hearts, total: r.maxHearts } }
      : undefined),
    art: (x, y, size) => {
      const box = size + 8;
      const parts = addPortrait(
        scene,
        r.id,
        x - box / 2,
        y - box / 2,
        box,
        r.met,
      );
      if (r.met)
        parts.push(
          icon(scene, x + 6, y + 10, "ui-heart-full", 2),
          scene.add
            .text(x + 14, y + 17, String(r.hearts), {
              ...TEXT.number,
              stroke: "#fff6e0",
              strokeThickness: 4,
            })
            .setOrigin(0.5),
        );
      return group(scene, parts);
    },
  }));
}

export const CARD_KINDS: Record<
  string,
  (scene: Phaser.Scene, g: GameState) => CollectionCard[]
> = { bundles, slayer, skills, elderfruit, friends };
