// `npm run sim:goals -- [persona] [seed] [maxDay]`
// Proof for note 148, finish line row 4: a whole run, day 1 to the visit after the
// bridge, always has a next goal. Prints every change of the goal line, and fails on
// an evening without one.
import { seeded } from "../../src/core/rng";
import { currentGoal, openGoals, tickGoals } from "../../src/core/goals";
import { VISIT_SCENE, scenePlayed } from "../../src/core/storyscenes";
import { dateText } from "../../src/core/calendar";
import { playGame } from "./bot";
import { PERSONAS } from "./personas";

/** The bot plays by the rules and never walks a map, so the places it uses are noted for it. */
const WALKED: Record<number, string[]> = {
  1: ["hearthwell", "general-store"],
  2: ["hall"],
  5: ["mountain", "mine"],
};

export async function main(args: string[]): Promise<void> {
  const persona = PERSONAS[args[0] ?? "expert"];
  if (!persona) throw new Error(`unknown persona ${args[0]}`);
  const empty: number[] = [];
  let last = "";
  let ended = 0;
  let days = 0;
  playGame(
    persona,
    seeded(Number(args[1] ?? 1)),
    Number(args[2] ?? 336),
    (g) => {
      const day = g.day.clock.day;
      days = day;
      for (const id of WALKED[day] ?? []) g.guide.visit(id);
      const met = tickGoals(g).map((d) => d.title);
      const goal = currentGoal(g);
      const text = goal ? goal.line : "(none)";
      if (met.length) console.log(`day ${day}: met ${met.join("; ")}`);
      if (text !== last)
        console.log(
          `day ${day} (${dateText(day)}): ${text}  [${openGoals(g).length} open]${goal?.warning ? `  ! ${goal.warning}` : ""}`,
        );
      last = text;
      if (scenePlayed(g, VISIT_SCENE)) ended ||= day;
      else if (!goal) empty.push(day);
    },
  );
  console.log(
    `${days} days, the story ${ended ? `ends on day ${ended}` : "is not finished"}, evenings without a goal: ${empty.length ? empty.join(", ") : "none"}`,
  );
  if (empty.length) throw new Error("a day had no goal");
}
