import Phaser from "phaser";
import { dressedLook } from "../core/look";
import { playerLook } from "../core/mirror";
import { cancelDivorce, divorceProblem, fileDivorce } from "../core/divorce";
import { DIVORCE_FEE } from "../core/marriage";
import type { GameState } from "../core/save";
import { shownNameOf } from "../core/villagers";
import { ledgerRows } from "../core/marriagecard";
import {
  currentSession,
  GuestSession,
  isGuest,
  playerNameOf,
  sendWorldIntent,
} from "../net/session";
import { resumeSave } from "./storage";
import { paintFigure } from "./art";
import { mark, tipOn, type Tip } from "./marks";
import { frame, hintLine } from "./panel";
import { picture } from "./pixel-marks";
import { addPortrait } from "./portrait";
import { STATE_KEY } from "./state";
import { button, COLOR, INK, inset, portraitWell, TEXT } from "./ui-kit";

const FARMER_KEY = "ledger-farmer";

interface Line {
  /** The one line on screen. */
  label: string;
  /** The whole sentence, on hover. */
  words: string;
  spouse?: string;
  fee?: number;
  dim?: boolean;
  act?: { text: string; run: () => void };
}

/**
 * The hall's ledger (note 12, slice 4): where a divorce is filed and, before
 * the day ends, cancelled. The wedding was a ledger joining, so the ledger is
 * the one place to undo it.
 */
export class LedgerScene extends Phaser.Scene {
  private state!: GameState;
  private lines: Line[] = [];
  private parts: { destroy(): void }[] = [];
  private tips: Tip[] = [];
  private cursor = 0;
  private ring?: Phaser.GameObjects.Rectangle;
  private drawn = "";
  private money!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;

  constructor() {
    super("ledger");
  }

  init(): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
  }

  create(): void {
    const { money, message } = frame(this, "The ledger", () => this.close());
    this.money = money;
    this.message = message;
    hintLine(this, "Arrows: move   Enter: choose   Esc: close");
    const coin = this.add
      .image(money.x - 18, money.y + 12, picture(this, "mark-coin"))
      .setScale(2);
    tipOn(coin, "Your money");
    paintFigure(
      this,
      FARMER_KEY,
      dressedLook(
        playerLook(this.state, this.state.players.localId),
        this.state.wardrobe,
      ),
    );
    this.parts = [];
    this.cursor = 0;
    this.drawn = "";
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.pick(-1));
    kb?.on("keydown-DOWN", () => this.pick(1));
    kb?.on("keydown-ENTER", () => this.lines[this.cursor]?.act?.run());
    kb?.on("keydown-ESC", () => this.close());
    this.refresh();
    // A guest's copy changes when the host's answer arrives, so look again now and then.
    if (currentSession())
      this.time.addEvent({
        delay: 400,
        loop: true,
        callback: () => this.refresh(),
      });
  }

  private refresh(): void {
    const g = this.state;
    const m = g.marriage;
    const me = currentSession()?.localId;
    this.money.setText(`${me ? g.players.balance(me) : g.money}g`);
    const rows: Line[] = [];
    const net = currentSession();
    if (net) {
      // Bonds with another player (note 12, two-player steps). Untested in a browser.
      for (const r of ledgerRows(
        g.playerMarriage,
        net.localId,
        g.players.balance(net.localId),
        (id) => playerNameOf(net, id),
      ))
        rows.push({
          label: r.label,
          words: r.detail,
          fee: r.intent === "file-divorce" ? DIVORCE_FEE : undefined,
          dim: r.dim,
          act: r.intent
            ? { text: "Do it", run: () => this.send(r.intent) }
            : undefined,
        });
    }
    if (!m.married || !m.spouse) {
      if (!rows.length) {
        this.message.setText(
          "The clerk looks twice. There is one name on your page, and it is yours.",
        );
        rows.push({
          label: "Nothing joined",
          words: "Only a wedded player has anything to file here",
          dim: true,
        });
      }
    } else {
      const name = shownNameOf(m.spouse) ?? m.spouse;
      if (m.divorcing)
        rows.push({
          label: "Cancel the divorce",
          words: `Filed. It takes effect in the morning. The ${DIVORCE_FEE}g fee is handed back`,
          spouse: m.spouse,
          fee: DIVORCE_FEE,
          act: { text: "Cancel it", run: () => this.cancel() },
        });
      else
        rows.push({
          label: `Divorce ${name}`,
          words: `${DIVORCE_FEE}g. It takes effect tomorrow morning, and you can cancel until tonight. ${name} stays a friend`,
          spouse: m.spouse,
          fee: DIVORCE_FEE,
          dim: divorceProblem(g) !== "",
          act: { text: "File", run: () => this.file() },
        });
    }
    this.show(rows);
  }

  /** Draw the lines; a guest looks often, so nothing is made again while they are the same. */
  private show(lines: Line[]): void {
    this.lines = lines;
    const now = JSON.stringify(lines);
    if (now === this.drawn) return;
    this.drawn = now;
    for (const o of this.parts) o.destroy();
    this.parts = [];
    this.tips = [];
    lines.forEach((line, i) => this.line(line, 92 + i * 112));
    this.cursor = Math.min(this.cursor, lines.length - 1);
    this.outline();
  }

  /** You, the coin and the other one, a short line and the button. */
  private line(line: Line, y: number): void {
    const before = this.children.length;
    inset(this, 36, y, 888, 100);
    portraitWell(this, 52, y + 10, 80);
    this.add.image(92, y + 50, FARMER_KEY, "down-0").setScale(2);
    if (line.spouse) addPortrait(this, line.spouse, 252, y + 10, 80, true);
    else {
      portraitWell(this, 252, y + 10, 80);
      if (line.label !== "Nothing joined")
        mark(this, 276, y + 34, "players", "Another player");
    }
    if (line.fee !== undefined) {
      this.add.image(192, y + 36, picture(this, "mark-coin")).setScale(2);
      this.add.text(192, y + 66, String(line.fee), TEXT.body).setOrigin(0.5);
    }
    this.add
      .text(352, y + 50, line.label, {
        ...TEXT.body,
        color: line.dim ? INK.inkSoft : INK.ink,
        wordWrap: { width: 380 },
      })
      .setOrigin(0, 0.5);
    if (line.act)
      button(this, 752, y + 26, 156, 48, line.act.text, line.act.run);
    this.parts.push(...this.children.list.slice(before));
    const over = this.add.zone(52, y + 10, 280, 80).setOrigin(0);
    this.parts.push(over);
    this.tips.push(tipOn(over, line.words));
  }

  /** A key moved the cursor: the line's sentence shows. */
  private pick(step: number): void {
    this.tips[this.cursor]?.focus(false);
    this.cursor = Phaser.Math.Clamp(
      this.cursor + step,
      0,
      this.lines.length - 1,
    );
    this.tips[this.cursor]?.focus(true);
    this.outline();
  }

  /** The gold ring round the cursor's line, when there is a choice. */
  private outline(): void {
    this.ring?.destroy();
    if (this.lines.length < 2) return;
    this.ring = this.add
      .rectangle(36, 92 + this.cursor * 112, 888, 100)
      .setOrigin(0)
      .setStrokeStyle(4, COLOR.gold);
    this.parts.push(this.ring);
  }

  private send(kind: string): void {
    const net = currentSession();
    if (!net || !kind) return;
    const why = sendWorldIntent(net, { kind });
    this.message.setText(why ?? "The clerk writes it in, and dries the ink.");
    this.refresh();
  }

  private file(): void {
    const problem = divorceProblem(this.state);
    // A guest asks the host, who files it against the guest's own marriage and purse (note 12).
    const net = currentSession();
    if (net instanceof GuestSession && !problem) {
      net.sendIntent({ kind: "villager-divorce" });
      this.message.setText("The clerk writes it in, and dries the ink.");
      return this.refresh();
    }
    this.message.setText(
      problem ||
        (fileDivorce(this.state)
          ? "The clerk writes it in. It holds from the morning, unless you cancel tonight."
          : "It cannot be filed."),
    );
    this.refresh();
  }

  private cancel(): void {
    const net = currentSession();
    if (net instanceof GuestSession) {
      net.sendIntent({ kind: "villager-divorce-cancel" });
      this.message.setText("The clerk crosses it out, using a ruler.");
      return this.refresh();
    }
    this.message.setText(
      cancelDivorce(this.state)
        ? "The clerk crosses it out, using a ruler. Your fee is handed back."
        : "Nothing is filed.",
    );
    this.refresh();
  }

  private close(): void {
    this.scene.stop();
    this.scene.resume("farm");
    if (!isGuest()) resumeSave(this.state);
  }
}
