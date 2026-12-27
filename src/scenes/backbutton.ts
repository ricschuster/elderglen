import type Phaser from "phaser";

/**
 * The tablet's Back button or gesture (note 148). The Android activity calls `elderBack`: it
 * does what Escape does, so Back closes the open panel, and in play it opens the menu. On the
 * title screen there is nothing to go back to, so it answers false and the app steps aside.
 */
export function installBackButton(game: Phaser.Game): void {
  const back = (): boolean => {
    const top = game.scene.getScenes(true).at(-1)?.scene.key;
    if (!top || top === "title" || top === "boot") return false;
    const key = { key: "Escape", code: "Escape", keyCode: 27, bubbles: true };
    window.dispatchEvent(new KeyboardEvent("keydown", key));
    window.dispatchEvent(new KeyboardEvent("keyup", key));
    return true;
  };
  (window as unknown as Record<string, unknown>).elderBack = back;
}
