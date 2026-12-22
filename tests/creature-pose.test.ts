import { describe, expect, it } from "vitest";
import {
  creaturePose,
  type PoseInput,
  type PoseMemory,
} from "../src/core/creature-pose";

const at = (over: Partial<PoseInput> = {}): PoseInput => ({
  kind: "pebbleback",
  state: "chase",
  x: 100,
  y: 100,
  face: Math.PI / 2,
  ...over,
});

/** Move a creature by (dx, dy) a frame, `n` times, 16 ms apart. */
function walk(
  over: Partial<PoseInput>,
  dx: number,
  dy: number,
  n: number,
  memory?: PoseMemory,
  now = 0,
) {
  let c = at({ ...over, x: memory?.x ?? 100, y: memory?.y ?? 100 });
  let pose = creaturePose(c, memory, now);
  for (let i = 1; i <= n; i++) {
    c = { ...c, x: c.x + dx, y: c.y + dy };
    pose = creaturePose(c, pose.memory, now + i * 16);
  }
  return { ...pose, c, now: now + n * 16 };
}

describe("walkers", () => {
  it("face the way they move, left mirrored from right", () => {
    expect(walk({}, 0, 1, 1).pose).toBe("down-0");
    expect(walk({}, 0, -1, 1).pose).toBe("up-0");
    expect(walk({}, 1, 0, 1)).toMatchObject({ pose: "right-0", flip: false });
    expect(walk({}, -1, 0, 1)).toMatchObject({ pose: "right-0", flip: true });
  });

  it("take the facing from the movement, not from where the player is", () => {
    expect(walk({ face: 0 }, 0, -1, 1).pose).toBe("up-0");
  });

  it("do not flicker on a diagonal", () => {
    const right = walk({}, 1, 0, 2);
    const near = walk({}, 1, 1.1, 1, right.memory, right.now);
    expect(near.pose.startsWith("right")).toBe(true);
    const down = walk({}, 1, 2, 1, near.memory, near.now);
    expect(down.pose.startsWith("down")).toBe(true);
    const still = walk({}, 1.1, 1, 1, down.memory, down.now);
    expect(still.pose.startsWith("down")).toBe(true);
  });

  it("step through frames with the distance and stand on frame 0", () => {
    const seen = [1, 3, 5, 7, 9].map((n) => walk({}, 2, 0, n).pose);
    expect(seen).toEqual([
      "right-0",
      "right-1",
      "right-2",
      "right-3",
      "right-0",
    ]);
    const moved = walk({}, 2, 0, 3);
    expect(creaturePose(moved.c, moved.memory, moved.now + 500).pose).toBe(
      "right-0",
    );
  });

  it("face the player in a wind up", () => {
    const up = walk({}, 0, -2, 3);
    const c = { ...up.c, state: "windup" as const, face: Math.PI };
    expect(creaturePose(c, up.memory, up.now + 16)).toMatchObject({
      pose: "right-0",
      flip: true,
    });
  });

  it("keep their facing in the step back after a hit", () => {
    const right = walk({}, 2, 0, 3);
    const back = walk({ state: "recover" }, -2, 0, 3, right.memory, right.now);
    expect(back.pose.startsWith("right")).toBe(true);
    expect(back.flip).toBe(false);
  });

  it("run a hopper's four frames over one hop", () => {
    const speed = 0.3 * 45;
    const poses = new Set<string>();
    for (let n = 1; n <= 8; n++)
      poses.add(walk({ kind: "icicle-hopper" }, speed / 9, 0, n).pose);
    expect([...poses]).toContain("right-3");
    expect(poses.size).toBe(4);
  });

  it("show the sleeping crab tucked in, and awake once it chases", () => {
    const asleep = creaturePose(
      at({ kind: "rock-crab", state: "wander" }),
      undefined,
      0,
    );
    expect(asleep).toMatchObject({ pose: "sleep-0", flip: false });
    const awake = creaturePose(at({ kind: "rock-crab" }), asleep.memory, 16);
    expect(awake.pose).toBe("down-0");
  });
});

describe("loopers", () => {
  it("flap on a clock even with no speed, faster in a chase", () => {
    const bat = (state: "wander" | "chase", now: number) =>
      creaturePose(at({ kind: "cave-bat", state }), undefined, now).pose;
    expect([0, 160, 320, 480].map((t) => bat("wander", t))).toEqual([
      "loop-0",
      "loop-1",
      "loop-2",
      "loop-3",
    ]);
    expect(bat("chase", 90)).toBe("loop-1");
  });

  it("rest a Gloop on frame 0 and hop while it moves", () => {
    const rest = creaturePose(at({ kind: "gloop" }), undefined, 1234);
    expect(rest.pose).toBe("loop-0");
    const poses = [1, 6, 11, 16].map(
      (n) => walk({ kind: "gloop" }, 1, 0, n).pose,
    );
    expect(poses).toEqual(["loop-0", "loop-1", "loop-2", "loop-3"]);
  });

  it("mirror to the player's side, and keep it when straight above", () => {
    const left = creaturePose(
      at({ kind: "gloop", face: Math.PI }),
      undefined,
      0,
    );
    expect(left.flip).toBe(true);
    const above = creaturePose(at({ kind: "gloop" }), left.memory, 16);
    expect(above.flip).toBe(true);
    const right = creaturePose(
      at({ kind: "gloop", face: 0 }),
      above.memory,
      32,
    );
    expect(right.flip).toBe(false);
  });
});
