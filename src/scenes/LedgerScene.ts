import Phaser from "phaser";
import { cancelDivorce, divorceProblem, fileDivorce } from "../core/divorce";
import { DIVORCE_FEE } from "../core/marriage";
import type { GameState } from "../core/save";
import { villagerById } from "../core/villagers";
import { ledgerRows } from "../core/marriagecard";
import {
  currentSession,
  GuestSession,
  isGuest,
  playerNameOf,
  sendWorldIntent,
} from "../net/session";
import { resumeSave } from "./storage";
import { frame, Menu, type Row } from "./panel";
import { STATE_KEY } from "./state";
import { TEXT, INK } from "./ui-kit";

/**
 * The hall's ledger (note 12, slice 4): where a divorce is filed and, before
 * the day ends, cancelled. The wedding was a ledger joining, so the ledger is
 * the one place to undo it. Placeholder text.
 */
export class LedgerScene extends Phaser.Scene {
  private state!: GameState;
  private menu!: Menu;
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
    this.add.text(24, 500, "Arrows: move   Enter: choose   Esc: close", {
      ...TEXT.body,
      color: INK.inkSoft,
    });
    this.menu = new Menu(this, {
      x: 24,
      y: 64,
      w: 912,
      title: "Joined ledgers",
      buttonsOnly: true,
    });
    this.menu.setFocus(true);
    const kb = this.input.keyboard;
    kb?.on("keydown-UP", () => this.menu.move(-1));
    kb?.on("keydown-DOWN", () => this.menu.move(1));
    kb?.on("keydown-ENTER", () => this.menu.press(0));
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
    this.money.setText(`Money ${me ? g.players.balance(me) : g.money}g`);
    const rows: Row[] = [];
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
          detail: r.detail,
          dim: r.dim,
          buttons: r.intent
            ? [{ text: "Do it", run: () => this.send(r.intent) }]
            : [],
        });
    }
    if (!m.married || !m.spouse) {
      if (rows.length) {
        this.menu.setRows(rows);
        return;
      }
      this.message.setText("PLACEHOLDER TEXT: your page is a single one.");
      rows.push({
        label: "Nothing joined",
        detail: "Only a wedded player has anything to file here",
        dim: true,
        buttons: [],
      });
    } else {
      const name = villagerById(m.spouse)?.name ?? m.spouse;
      if (m.divorcing)
        rows.push({
          label: "Cancel the divorce",
          detail: `Filed. It takes effect in the morning. The ${DIVORCE_FEE}g fee is handed back`,
          buttons: [{ text: "Cancel it", run: () => this.cancel() }],
        });
      else
        rows.push({
          label: `Divorce ${name}`,
          detail: `${DIVORCE_FEE}g. It takes effect tomorrow morning, and you can cancel until tonight. ${name} stays a friend`,
          dim: divorceProblem(g) !== "",
          buttons: [{ text: "File", run: () => this.file() }],
        });
    }
    this.menu.setRows(rows);
  }

  private send(kind: string): void {
    const net = currentSession();
    if (!net || !kind) return;
    const why = sendWorldIntent(net, { kind });
    this.message.setText(why ?? "PLACEHOLDER TEXT: the clerk writes it in.");
    this.refresh();
  }

  private file(): void {
    const problem = divorceProblem(this.state);
    // A guest asks the host, who files it against the guest's own marriage and purse (note 12).
    const net = currentSession();
    if (net instanceof GuestSession && !problem) {
      net.sendIntent({ kind: "villager-divorce" });
      this.message.setText("PLACEHOLDER TEXT: the clerk writes it in.");
      return this.refresh();
    }
    this.message.setText(
      problem ||
        (fileDivorce(this.state)
          ? "PLACEHOLDER TEXT: the clerk writes it in. It takes effect in the morning unless you cancel."
          : "It cannot be filed."),
    );
    this.refresh();
  }

  private cancel(): void {
    const net = currentSession();
    if (net instanceof GuestSession) {
      net.sendIntent({ kind: "villager-divorce-cancel" });
      this.message.setText("PLACEHOLDER TEXT: the page is struck through.");
      return this.refresh();
    }
    this.message.setText(
      cancelDivorce(this.state)
        ? "PLACEHOLDER TEXT: the page is struck through. Your fee is handed back."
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
