import Phaser from "phaser";
import { ELDERFRUIT_TOTAL } from "../core/elderfruit";
import { MAX_HOUSE_TIER } from "../core/house";
import { skillExtras } from "../core/menupages";
import { POT_ITEM } from "../core/pots";
import { professionById } from "../core/professions";
import type { GameState } from "../core/save";
import {
  MAX_LEVEL,
  skillRows,
  skillTitle,
  totalLevels,
  type Skill,
} from "../core/skills";
import type { MarkName } from "../core/marks";
import { carpenterPictures } from "./carpenter-pictures";
import { markImage } from "./keyhelp";
import { mark, progressBar, tipOn, type Tip } from "./marks";
import { closeWindow, frame, hintLine } from "./panel";
import { STATE_KEY } from "./state";
import { INK, TEXT } from "./ui-kit";
import { itemCell, itemIcon } from "./ui-items";

/** What raises each skill and what it gives, in words on its mark. */
const WORDS: Record<Skill, string> = {
  farming:
    "Farming\nGrows when you harvest crops and care for animals. Hoeing, planting and watering give no XP.\nBetter farming means better crops. Tools cost less energy as you improve.",
  foraging:
    "Foraging\nBetter foraging means better forage. Tools cost less energy as you improve.",
  mining:
    "Mining\nBetter mining means more ore. Tools cost less energy as you improve.",
  fishing:
    "Fishing\nBetter fishing means bigger fish. Tools cost less energy as you improve.",
  combat: "Combat\nBetter combat means more health.",
};

/** The picture of each profession: an item, or a mark where no item says it. */
const BADGES: Record<string, { item: string } | { mark: MarkName }> = {
  tiller: { item: "parsnip" },
  rancher: { item: "milk" },
  agriculturist: { item: "parsnip-seed" },
  artisan: { item: "grape-jam" },
  coopmaster: { item: "egg" },
  shepherd: { item: "wool" },
  forester: { item: "wood" },
  gatherer: { item: "wild-garlic" },
  lumberjack: { item: "hardwood" },
  tapmaster: { item: "oak-resin" },
  botanist: { item: "chanterelle" },
  tracker: { mark: "pin" },
  prospector: { item: "copper-ore" },
  rockhound: { item: "geode" },
  barwright: { item: "copper-bar" },
  coalseeker: { item: "coal" },
  geodehunter: { item: "omni-geode" },
  gemcutter: { item: "gem-mid-a" },
  steady: { mark: "shield" },
  nimble: { mark: "clock" },
  bulwark: { mark: "shield" },
  heavyhand: { mark: "damage" },
  quickstep: { mark: "clock" },
  luckystrike: { mark: "damage" },
  fisher: { item: "carp" },
  trapper: { item: POT_ITEM },
  angler: { item: "catfish" },
  pirate: { item: "pearl" },
  mariner: { item: "shell" },
  luremaster: { item: "plain-bait" },
};

const ROW_Y = 100;
const ROW_STEP = 66;

/** The skills screen, drawn over the paused farm: levels and progress. */
export class SkillsScene extends Phaser.Scene {
  constructor() {
    super("skills");
  }

  create(): void {
    const g = this.registry.get(STATE_KEY) as GameState;
    frame(this, "Skills", () => this.close());
    const total = totalLevels(g.skills);
    const title = this.add.text(48, 60, skillTitle(total), {
      ...TEXT.title,
      color: INK.gold,
    });
    const sum = this.add.text(
      title.x + title.width + 24,
      66,
      `${total} / ${MAX_LEVEL * 5}`,
      TEXT.body,
    );
    tipOn(sum, `Skill levels: ${total} of ${MAX_LEVEL * 5}`);
    /** The words the arrow keys step through: a line a skill, then the foot. */
    const lines: Tip[][] = [];
    skillRows(g.skills).forEach((row, i) => {
      const y = ROW_Y + i * ROW_STEP;
      const tips: Tip[] = [
        mark(this, 48, y, `skill-${row.skill}`, WORDS[row.skill], 48).tip,
      ];
      this.add.text(128, y + 24, String(row.level), TEXT.title).setOrigin(0.5);
      const full = row.next === undefined || row.level >= MAX_LEVEL;
      const bar = progressBar(
        this,
        160,
        y + 14,
        480,
        full ? 1 : row.xp,
        full ? 1 : row.next!,
        { label: full ? "top" : `${row.xp} / ${row.next}` },
      );
      tips.push(
        tipOn(
          bar.objects[0]!,
          full
            ? `Level ${row.level}: ${row.xp} XP, top level`
            : `Level ${row.level}: ${row.xp} of ${row.next} XP to level ${row.level + 1}`,
        ),
      );
      [
        g.skills.professionOf(row.skill),
        g.skills.topProfessionOf(row.skill),
      ].forEach((id, n) => {
        const pro = professionById(id ?? "");
        if (pro)
          tips.push(
            this.badge(808 + n * 54, y, pro.id, `${pro.name}\n${pro.text}`),
          );
      });
      lines.push(tips);
    });
    lines.push(this.foot(g));
    this.keys(lines);
    hintLine(this, "Esc: close", { x: 780, y: 64 });
  }

  private badge(x: number, y: number, id: string, words: string): Tip {
    const look = BADGES[id];
    const cell = itemCell(
      this,
      x,
      y,
      look && "mark" in look
        ? {
            art: (cx, cy) =>
              markImage(
                this,
                cx,
                cy,
                look.mark,
                32,
              ) as Phaser.GameObjects.Image,
          }
        : { item: look?.item },
      3,
    );
    return tipOn(cell.hit, words);
  }

  /** The farm house, the deepest mine floor and the elderfruit, each a picture and a number. */
  private foot(g: GameState): Tip[] {
    const y = 436;
    const words = skillExtras(g);
    let next = 0;
    let x = 48;
    const tips: Tip[] = [];
    const add = (
      picture:
        Phaser.GameObjects.Image | Phaser.GameObjects.Rectangle | undefined,
      count: string,
    ) => {
      const say = words[next++] ?? "";
      if (picture) tips.push(tipOn(picture, say));
      const text = this.add.text(x + 60, y + 24, count, TEXT.title);
      text.setOrigin(0, 0.5);
      tipOn(text, say);
      x += 60 + text.width + 56;
    };
    const key = carpenterPictures(this, g).house(g.houseTier);
    const house = key ? this.add.image(x + 24, y + 24, key) : undefined;
    house?.setScale(52 / Math.max(house.width, house.height));
    add(house, `${g.houseTier} / ${MAX_HOUSE_TIER}`);
    if (g.mines.deepest > 0)
      add(markImage(this, x + 24, y + 24, "mine", 48), String(g.mines.deepest));
    if (g.elderfruit > 0)
      add(
        itemIcon(this, x + 24, y + 24, "elderfruit", 48),
        `${g.elderfruit} / ${ELDERFRUIT_TOTAL}`,
      );
    return tips;
  }

  /** Arrows step through the pictures and show each one's words. */
  private keys(lines: Tip[][]): void {
    let row = 0;
    let col = 0;
    let on: Tip | undefined;
    const go = (dx: number, dy: number) => {
      if (on) {
        row = Math.max(0, Math.min(lines.length - 1, row + dy));
        col = Math.max(0, Math.min(lines[row]!.length - 1, col + dx));
      }
      on?.focus(false);
      on = lines[row]?.[col];
      on?.focus(true);
    };
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => go(-1, 0));
    kb?.on("keydown-RIGHT", () => go(1, 0));
    kb?.on("keydown-UP", () => go(0, -1));
    kb?.on("keydown-DOWN", () => go(0, 1));
  }

  private close(): void {
    closeWindow(this);
  }
}
