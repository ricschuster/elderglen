import type { Cmd } from "./heartevents";
import { hatById } from "./hats";
import { SUMMIT_SCENE } from "./summit";

export const SUMMIT_ID = "summit";

/**
 * The summit scene's script (`docs/design/39_completion_total.md`, step 4).
 * Pure: the scene reads the beats and draws them. Order: the steward's toast,
 * Old Greencoat, each household head, the player's one choice, the steward's
 * answer, then the steward's closing line.
 */
export type SummitBeat =
  | { kind: "line"; speaker: string; hat: string; text: string }
  | { kind: "choice"; options: { id: string; label: string }[] };

export function summitChoiceIds(): string[] {
  return SUMMIT_SCENE.choices.map((c) => c.id);
}

/** Beats up to and including the choice prompt. */
export function summitBeatsBeforeChoice(): SummitBeat[] {
  const s = SUMMIT_SCENE;
  const beats: SummitBeat[] = [];
  for (const text of s.toast) {
    beats.push({
      kind: "line",
      speaker: s.steward.name,
      hat: s.steward.hat,
      text,
    });
  }
  beats.push({
    kind: "line",
    speaker: s.greencoat.name,
    hat: s.greencoat.hat,
    text: s.greencoat.line,
  });
  for (const g of s.guests) {
    beats.push({ kind: "line", speaker: g.name, hat: g.hat, text: g.line });
  }
  beats.push({
    kind: "choice",
    options: s.choices.map((c) => ({ id: c.id, label: c.label })),
  });
  return beats;
}

/**
 * Beats after the player's choice: the steward's reply to it, then the closing
 * line. An unknown choice id gets the closing line alone.
 */
export function summitBeatsAfterChoice(choiceId: string): SummitBeat[] {
  const s = SUMMIT_SCENE;
  const beats: SummitBeat[] = [];
  const choice = s.choices.find((c) => c.id === choiceId);
  if (choice) {
    beats.push({
      kind: "line",
      speaker: s.steward.name,
      hat: s.steward.hat,
      text: choice.reply,
    });
  }
  beats.push({
    kind: "line",
    speaker: s.steward.name,
    hat: s.steward.hat,
    text: s.closing,
  });
  return beats;
}

/** Placeholder colour of a hat id, or a plain grey for an unknown id. */
export function hatColor(hatId: string): string {
  return hatById(hatId)?.color ?? "#888888";
}

/** Every person at the table, steward and Old Greencoat first. */
export function summitCast(): { name: string; hat: string }[] {
  const s = SUMMIT_SCENE;
  return [
    { name: s.steward.name, hat: s.steward.hat },
    { name: s.greencoat.name, hat: s.greencoat.hat },
    ...s.guests.map((g) => ({ name: g.name, hat: g.hat })),
  ];
}

/** Where the Long Table's two sides run in the hall (tiles). */
const SIDES = [11, 14] as const;
const HEAD_X = 27;

/**
 * The same script as a scene at the hall (note 39): everyone along both sides of
 * the Long Table in their usual hats, the camera going to whoever speaks. The
 * player sits by the steward. Seats are named `@x,y`, so the map needs no marks.
 */
export function stageLongTable(): {
  lines: Record<string, string>;
  hats: Record<string, string>;
  scene: Cmd[];
} {
  const s = SUMMIT_SCENE;
  const lines: Record<string, string> = {};
  const hats: Record<string, string> = {};
  const cast = [s.steward, s.greencoat, ...s.guests];
  const scene: Cmd[] = [{ cmd: "fade", to: "black" }];
  const at = new Map<string, number>();
  cast.forEach((p, i) => {
    const side = i % 2;
    const seat = Math.floor(i / 2);
    // Small knots along the bench: a gap after every third.
    const x = HEAD_X + seat + Math.floor(seat / 3);
    hats[p.id] = hatColor(p.hat);
    at.set(p.id, side);
    scene.push(
      { cmd: "place", who: p.id, mark: `@${x},${SIDES[side]}` },
      { cmd: "face", who: p.id, toward: `@${x},${SIDES[1 - side]}` },
    );
  });
  scene.push(
    { cmd: "place", who: "player", mark: `@${HEAD_X - 1},${SIDES[1]}` },
    { cmd: "face", who: "player", toward: s.steward.id },
    { cmd: "pan", to: s.steward.id, ms: 1 },
    { cmd: "fade", to: "clear" },
  );
  let n = 0;
  const line = (text: string): string => {
    const id = `${SUMMIT_ID}.${n++}`;
    lines[id] = text;
    return id;
  };
  const say = (who: string, text: string): void => {
    scene.push(
      { cmd: "pan", to: who, ms: 350 },
      { cmd: "say", who, line: line(text) },
    );
  };
  for (const t of s.toast) say(s.steward.id, t);
  say(s.greencoat.id, s.greencoat.line);
  for (const g of s.guests) say(g.id, g.line);
  scene.push({
    cmd: "choose",
    answers: s.choices.map((c) => ({ line: line(c.label), goto: c.id })),
  });
  for (const c of s.choices) {
    scene.push({ cmd: "label", name: c.id });
    say(s.steward.id, c.reply);
    scene.push({ cmd: "jump", to: "close" });
  }
  scene.push({ cmd: "label", name: "close" });
  say(s.steward.id, s.closing);
  scene.push({ cmd: "end" });
  return { lines, hats, scene };
}
