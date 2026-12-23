// One night ends once (note 134). The clock can strike 2:00, or a second sleep be asked for, while the
// first is still on its way; only the first may run the night. Free of Phaser and the DOM.

export class NightGate {
  private shut = false;

  /**
   * Whether the night of `night` (its day number) may be ended now, on day `day`. True once: not again
   * until `open`, and never for a night that has already passed.
   */
  take(night: number, day: number): boolean {
    if (this.shut || night !== day) return false;
    this.shut = true;
    return true;
  }

  /** The night's screens are closed, or a game is being started: the next night may end. */
  open(): void {
    this.shut = false;
  }
}
