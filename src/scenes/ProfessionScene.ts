import Phaser from "phaser";
import {
  choose,
  optionsFor,
  pendingChoice,
  pendingLevel,
} from "../core/professions";
import type { GameState } from "../core/save";
import { STATE_KEY } from "./state";
import { fullPanel } from "./panel";
import { button, TEXT, INK } from "./ui-kit";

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
      button(this, x - 170, 190, 340, 220, "", () => this.pick(g, skill, p.id));
      this.add
        .text(x, 250, p.name, { ...TEXT.title, color: INK.ink })
        .setOrigin(0.5);
      this.add
        .text(x, 320, p.text, {
          ...TEXT.body,
          color: INK.ink,
          align: "center",
          wordWrap: { width: 300 },
        })
        .setOrigin(0.5);
      this.add
        .text(x, 400, `Key ${i + 1}`, { ...TEXT.body, color: INK.inkSoft })
        .setOrigin(0.5);
      this.input.keyboard?.on(`keydown-${i === 0 ? "ONE" : "TWO"}`, () =>
        this.pick(g, skill, p.id),
      );
    });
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
