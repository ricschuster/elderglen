import Phaser from "phaser";
import { audio } from "../audio/engine";
import { loadDeviceSettings } from "./storage";
import { addPortrait } from "./portrait";
import { button, COLOR, nameplate, panel, TEXT, type UiButton } from "./ui-kit";

/**
 * A question with a list of answers in the dialogue box, over the paused farm (note 153): what a
 * counter that does more than sell asks first. Answers are pressed, or picked with the arrows and
 * Enter, or by number; Esc is the last one, so that one is always the way out.
 */

export interface Answer {
  text: string;
  /** Cannot be done now: the words are faded and say why. `run` still runs, to say so. */
  faded?: boolean;
  run: () => void;
}

const X = 40;
const W = 880;
const BOTTOM = 524;
const LINE = 52;
const WELL = 112;

export function ask(
  scene: Phaser.Scene,
  who: { name: string; portrait?: string },
  question: string,
  answers: readonly Answer[],
): void {
  // Never lower than the portrait and its plate, which one answer alone would be.
  const h = Math.max(
    84 + answers.length * LINE + 36,
    who.portrait ? 40 + WELL + 72 : 0,
  );
  const y = BOTTOM - h;
  const objs: { destroy(): void }[] = [
    scene.add.rectangle(480, 270, 960, 540, 0x000000, 0).setInteractive(),
    panel(scene, X, y, W, h, "dialogue"),
  ];
  const words = scene.add.text(X + 44, y + 44, question, {
    ...TEXT.body,
    wordWrap: { width: 620 },
    lineSpacing: -4,
    maxLines: 2,
  });
  // Two lines rise a little, to stay clear of the first answer.
  if (words.height > 30) words.setY(y + 34);
  objs.push(words);
  const right = X + W - 48;
  if (who.portrait)
    objs.push(
      ...addPortrait(scene, who.portrait, right - WELL, y + 40, WELL, true),
    );
  const plateY = who.portrait ? y + 40 + WELL + 24 : y + 56;
  objs.push(...nameplate(scene, right - WELL / 2, plateY, who.name, true));
  const touch = loadDeviceSettings().profile === "touch";
  const kb = scene.input.keyboard;
  let at = 0;
  let done = false;
  const top = (i: number) => y + 80 + i * LINE;
  const pick = (i: number): void => {
    if (done) return;
    done = true;
    kb?.off("keydown", onKey);
    for (const o of objs) o.destroy();
    answers[i]!.run();
  };
  const buttons: UiButton[] = answers.map((a, i) =>
    button(
      scene,
      X + 44,
      top(i),
      600,
      48,
      touch ? a.text : `${i + 1}. ${a.text}`,
      () => pick(i),
    ),
  );
  objs.push(...buttons);
  answers.forEach((a, i) => a.faded && buttons[i]!.label.setAlpha(0.45));
  const ring = scene.add
    .rectangle(X + 44, top(0), 600, 48, 0, 0)
    .setOrigin(0)
    .setStrokeStyle(4, COLOR.gold)
    .setVisible(!touch);
  objs.push(ring);
  const onKey = (e: KeyboardEvent): void => {
    const step = e.code === "ArrowDown" ? 1 : e.code === "ArrowUp" ? -1 : 0;
    if (step !== 0) {
      at = Phaser.Math.Clamp(at + step, 0, answers.length - 1);
      ring.setY(top(at)).setVisible(true);
      return audio.sfx("ui.move");
    }
    if (e.code === "Enter" || e.code === "Space") return pick(at);
    if (e.code === "Escape") return pick(answers.length - 1);
    const n = /^(?:Digit|Numpad)(\d)$/.exec(e.code);
    if (n && answers[Number(n[1]) - 1]) pick(Number(n[1]) - 1);
  };
  // The key that opened the counter must not also answer the question.
  scene.time.delayedCall(150, () => {
    if (!done) kb?.on("keydown", onKey);
  });
}
