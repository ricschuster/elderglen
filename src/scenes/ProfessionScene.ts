import Phaser from "phaser";
import {
  choose,
  optionsFor,
  pendingChoice,
  pendingLevel,
} from "../core/professions";
import type { GameState } from "../core/save";
import { STATE_KEY } from "./state";
import { fullPanel, hintLine } from "./panel";
import { markImage } from "./keyhelp";
import { picture } from "./pixel-marks";
import { CARDS } from "./profession-badge";
import { itemIcon } from "./ui-items";
import { button, COLOR, TEXT, INK } from "./ui-kit";

const SKILL_NAMES = {
  farming: "Farming",
  foraging: "Foraging",
  mining: "Mining",
  fishing: "Fishing",
  combat: "Combat",
} as const;

/**
 * Asked when a skill reaches level 5 (or 10, under the first pick): pick one of two professions. There is no
 * way to skip it. The farm is paused behind it and resumes once one is chosen.
 */
export class ProfessionScene extends Phaser.Scene {
  constructor() {
    super("profession");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    const skill = pendingChoice(g.skills);
    if (!skill) return this.done();
    fullPanel(this);
    this.add
      .text(
        480,
        90,
        `${SKILL_NAMES[skill]} level ${pendingLevel(g.skills, skill)}`,
        {
          ...TEXT.title,
          color: INK.gold,
        },
      )
      .setOrigin(0.5);
    this.add
      .text(480, 140, "Choose a profession. It cannot be changed.", {
        ...TEXT.body,
        color: INK.ink,
      })
      .setOrigin(0.5);
    optionsFor(skill, g.skills).forEach((p, i) => {
      const x = 280 + i * 400;
      button(this, x - 170, 176, 340, 272, "", () => this.pick(g, skill, p.id));
      this.drawPictures(x, 240, p.id);
      this.add
        .text(x, 308, CARDS[p.id]?.number ?? "", {
          ...TEXT.title,
          color: INK.gold,
        })
        .setOrigin(0.5);
      this.add
        .text(x, 346, p.name, { ...TEXT.title, color: INK.ink })
        .setOrigin(0.5);
      this.add
        .text(x, 396, p.text, {
          ...TEXT.small,
          align: "center",
          wordWrap: { width: 310 },
        })
        .setOrigin(0.5);
      hintLine(this, `${i + 1}: ${p.name}`, { x, y: 462, centre: true });
      this.input.keyboard?.on(`keydown-${i === 0 ? "ONE" : "TWO"}`, () =>
        this.pick(g, skill, p.id),
      );
    });
  }

  /** One or two big pictures of what the profession changes, centred on (x, y). */
  private drawPictures(x: number, y: number, id: string): void {
    const card = CARDS[id];
    if (!card) return;
    const two = card.pics.length > 1;
    card.pics.forEach((pic, i) => {
      const at = two ? x + (i === 0 ? -70 : 70) : x;
      if ("item" in pic) itemIcon(this, at, y, pic.item, 64);
      else if (pic.mark === "coin" || pic.mark === "star")
        this.add
          .image(at, y, picture(this, `mark-${pic.mark}`))
          .setScale(pic.mark === "coin" ? 6 : 7);
      else markImage(this, at, y, pic.mark, 64);
    });
    if (card.join === "arrow") {
      this.add.rectangle(x - 8, y, 28, 8, COLOR.ink);
      this.add.triangle(x + 14, y, 0, 0, 0, 24, 16, 12, COLOR.ink);
    } else if (card.join) {
      this.add.rectangle(x, y, 20, 8, COLOR.ink);
      this.add.rectangle(x, y, 8, 20, COLOR.ink);
    }
  }

  private pick(
    g: GameState,
    skill: Parameters<typeof choose>[1],
    id: string,
  ): void {
    if (choose(g.skills, skill, id)) this.done();
  }

  private done(): void {
    this.scene.stop();
    this.scene.resume("farm");
  }
}
