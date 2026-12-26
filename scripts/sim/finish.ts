// `npm run sim:finish -- [persona] [seeds, "3" or "1-12"] [maxDay]`
// Proof that ring 1 can be played from day 1 to its ending on the game's own
// rules (note 16, note 143 F1). For each seed: the day each hall room is done,
// the Last Seat, the bridge scene and the stage 3 visit, and for a run that
// falls short, which hall slots are still empty.
// SIM_SAVE=<file> writes the save of the first seed that finishes the Last
// Seat, as it stands that evening, for `scripts/playtest/finish.mjs`. With
// SIM_SAVE_DAY=<day> it is the first seed's farm on that day instead, for a
// fresh player who starts later (`scripts/playtest/fresh.mjs`, note 148).
import { writeFileSync } from "node:fs";
import { BUNDLES, HALL_ROOMS, LAST_ROOM } from "../../src/core/bundles";
import { seeded } from "../../src/core/rng";
import { serialize } from "../../src/core/save";
import {
  BRIDGE_SCENE,
  LAST_SEAT_SCENE,
  VISIT_SCENE,
} from "../../src/core/storyscenes";
import { playGame } from "./bot";
import { PERSONAS } from "./personas";

const env = (
  globalThis as unknown as {
    process: { env: Record<string, string | undefined> };
  }
).process.env;

export async function main(args: string[]): Promise<void> {
  const persona = PERSONAS[args[0] ?? "expert"];
  if (!persona) throw new Error(`unknown persona ${args[0]}`);
  const [from, to = from] = (args[1] ?? "1").split("-").map(Number);
  const maxDay = Number(args[2] ?? 336);
  let saved = false;
  for (let seed = from as number; seed <= (to as number); seed++) {
    const scenes: Record<string, number> = {};
    let opened = 0;
    let done = 0;
    let summary = "";
    const r = playGame(persona, seeded(seed), maxDay, (g) => {
      const day = g.day.clock.day;
      for (const id of g.story.played) scenes[id] ??= day;
      if (env.SIM_SAVE && !saved && day === Number(env.SIM_SAVE_DAY)) {
        writeFileSync(env.SIM_SAVE, serialize(g));
        saved = true;
      }
      if (!opened && g.hall.roomOpen(LAST_ROOM)) opened = day;
      if (!done && g.hall.roomComplete(LAST_ROOM)) {
        done = day;
        if (env.SIM_SAVE && !env.SIM_SAVE_DAY && !saved) {
          writeFileSync(env.SIM_SAVE, serialize(g));
          saved = true;
        }
      }
      const empty = BUNDLES.filter((b) => !g.hall.complete(b.id)).map(
        (b) =>
          `${b.id}[${b.items
            .filter((i) => g.hall.have(b.id, i.id) < i.count)
            .map((i) => `${i.id} ${g.hall.have(b.id, i.id)}/${i.count}`)
            .join(", ")}]`,
      );
      const s = g.skills;
      summary = empty.length
        ? `      short: ${empty.join(" ")}\n      farming ${s.level("farming")}, foraging ${s.level("foraging")}, money ${g.money}, house tier ${g.houseTier}, animals ${g.animals.animals.map((a) => a.species).join(" ") || "none"}\n      pack ${g.inventory
            .save()
            .flatMap((x) => (x ? [`${x.id}:${x.count}`] : []))
            .join(
              " ",
            )} of ${g.inventory.size}; furnace ${g.furnace.job?.bar ?? "idle"}`
        : "";
    });
    const rooms = HALL_ROOMS.map((room) => {
      const days = BUNDLES.filter((b) => b.room === room.id).map(
        (b) => r.bundleDays[b.id],
      );
      return `${room.id} ${days.every((d) => d !== undefined) ? Math.max(...(days as number[])) : "-"}`;
    });
    console.log(
      `seed ${seed}: ${rooms.join(", ")}; Last Seat opens ${opened || "-"}, done ${done || "-"}, hall scene ${scenes[LAST_SEAT_SCENE] ?? "-"}, bridge ${scenes[BRIDGE_SCENE] ?? "-"}, visit ${scenes[VISIT_SCENE] ?? "-"}`,
    );
    const ends = Object.values(r.bundleDays).sort((a, b) => a - b);
    console.log(`      bundles ${ends.length}, on days ${ends.join(" ")}`);
    if (summary) console.log(summary);
  }
}
