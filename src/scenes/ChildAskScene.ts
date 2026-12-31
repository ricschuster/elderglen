import Phaser from "phaser";
import { answerAsk, askText } from "../core/children";
import type { GameState } from "../core/save";
import type { SleepReport } from "../core/sleep";
import { shownNameOf } from "../core/villagers";
import { nightSave } from "./storage";
import { ask } from "./ask";
import { STATE_KEY } from "./state";

/**
 * The spouse's question after the player goes to bed (note 12, slice 5): would
 * you like a child, yes or not now. Never pressed: either answer is fine and
 * "not now" only waits a few days. Shown before the morning report, which it
 * hands on to, along with what the spouse says to the answer.
 */
export class ChildAskScene extends Phaser.Scene {
  private state!: GameState;
  private report!: SleepReport;
  private shipping = false;

  constructor() {
    super("childask");
  }

  init(data: { report: SleepReport; shipping: boolean }): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.report = data.report;
    this.shipping = data.shipping;
  }

  create(): void {
    const id = this.state.marriage.spouse ?? "";
    const name = shownNameOf(id) ?? id;
    ask(this, { name, portrait: id }, askText(id, name), [
      {
        text: "Yes. A child will join you in a few days.",
        run: () => this.answer(true, name),
      },
      {
        text: "Not now. You can be asked again another time.",
        run: () => this.answer(false, name),
      },
    ]);
  }

  private answer(yes: boolean, name: string): void {
    const reply = answerAsk(this.state, yes, name);
    if (reply) this.report.childReply = reply;
    nightSave(this.state);
    this.scene.stop();
    // The farm is still paused: the report opens over it as it would have.
    this.scene.launch(this.shipping ? "shipping" : "report", {
      report: this.report,
    });
  }
}
