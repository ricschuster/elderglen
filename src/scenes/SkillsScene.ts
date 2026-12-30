import Phaser from "phaser";
import type { GameState } from "../core/save";
import { professionById } from "../core/professions";
import { skillExtras } from "../core/menupages";
import { MAX_LEVEL, skillRows, skillTitle, totalLevels } from "../core/skills";
import { closeWindow, footWords, frame } from "./panel";
import { STATE_KEY } from "./state";
import { COLOR, inset, INK, TEXT } from "./ui-kit";

const NAMES = {
  farming: "Farming",
  foraging: "Foraging",
  mining: "Mining",
  fishing: "Fishing",
  combat: "Combat",
} as const;

/** The skills screen, drawn over the paused farm: levels and progress. */
export class SkillsScene extends Phaser.Scene {
  constructor() {
    super("skills");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Skills", () => this.close());
    // Beside the panel's title, clear of the first row.
    this.add.text(
      116,
      51,
      `${skillTitle(totalLevels(g.skills))}  (levels ${totalLevels(g.skills)} of ${MAX_LEVEL * 5})`,
      { ...TEXT.body, color: INK.gold },
    );
    skillRows(g.skills).forEach((row, i) => {
      const y = 82 + i * 60;
      const pro = professionById(g.skills.professionOf(row.skill) ?? "");
      const top = professionById(g.skills.topProfessionOf(row.skill) ?? "");
      this.add.text(
        48,
        y,
        `${NAMES[row.skill]}  level ${row.level}${pro ? `  ${pro.name}` : ""}${top ? `, ${top.name}` : ""}`,
        TEXT.title,
      );
      const bar = 600;
      inset(this, 48, y + 34, bar, 20);
      const share = row.next === undefined ? 1 : Math.min(row.xp / row.next, 1);
      this.add
        .rectangle(52, y + 38, (bar - 8) * share, 12, COLOR.good, 1)
        .setOrigin(0);
      const detail =
        row.level >= MAX_LEVEL
          ? `${row.xp} XP, top level`
          : `${row.xp} of ${row.next} XP to level ${row.level + 1}`;
      this.add.text(48 + bar + 16, y + 32, detail, TEXT.small);
    });
    this.add.text(48, 386, skillExtras(g).join("     "), {
      ...TEXT.body,
      color: INK.gold,
    });
    // The footer stands in a well inside the panel's 40 unit border (ends at y 500).
    inset(this, 44, 412, 872, 84);
    this.add.text(
      56,
      418,
      footWords(
        "Farming grows when you harvest crops and care for animals. Hoeing, planting and watering give no XP. Better farming means better crops, better foraging better forage. Better mining means more ore, better fishing bigger fish, better combat more health. Tools cost less energy as you improve.   Esc: close",
      ),
      { ...TEXT.small, wordWrap: { width: 848 }, lineSpacing: 0 },
    );
  }

  private close(): void {
    closeWindow(this);
  }
}
