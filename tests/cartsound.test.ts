import { describe, expect, it } from "vitest";
import type { CartGameEvent } from "../src/core/cartgame";
import { AMBIENT, SFX } from "../src/core/audio";
import { newCart, type Piece } from "../src/core/runawaycart";
import content from "../src/content/runaway-cart.json";
import { CartSound, rollAt, SILENT } from "../src/scenes/cart-sound";

/** One event of every kind; the type makes a new kind fail to compile here. */
const EVERY: { [K in CartGameEvent["type"]]: object } = {
  hop: {},
  land: { how: "hard", impact: 12, loss: 0.1 },
  carrot: { id: 0 },
  pie: { id: 0 },
  life: { delta: 1, why: "pies" },
  lost: {},
  bell: { id: 0 },
  swing: { id: 0 },
  wheel: { id: 0, on: true },
  sink: { chain: 0, x: 0 },
  snap: { chain: 0, x: 0 },
  post: { id: 0 },
  crash: { why: "gap" },
  restart: {},
  ridedone: {},
  cellar: {},
  over: {},
  won: {},
  save: {},
};

const track: Piece[] = [
  { x0: 0, y0: 0, x1: 99, y1: 0 },
  { x0: 0, y0: 0, x1: 99, y1: 0, wheel: 0 },
];
const rolling = () => ({
  ...newCart({ ...emptyRide }, content.tuning),
  grounded: true,
  on: 0,
  vx: 9,
});
const emptyRide = {
  track,
  posts: [],
} as unknown as Parameters<typeof newCart>[0];

const run = (more: object) => ({
  cart: { ...rolling(), ...more },
  phase: "ride" as const,
  ride: { track },
});

function rig() {
  const rec = {
    played: [] as { id: string; rate: number }[],
    roll: 0,
    stopped: false,
    now: 0,
  };
  const sound = new CartSound(
    {
      sfx: (id, _level, rate = 1) => void rec.played.push({ id, rate }),
      loop: (id) => {
        expect(AMBIENT[id]).toBeDefined();
        return {
          set: (level) => void (rec.roll = level),
          stop: () => void (rec.stopped = true),
        };
      },
      hushMusic: () => {},
    },
    () => rec.now,
  );
  return { rec, sound };
}

describe("the sounds of The Runaway Cart", () => {
  it("gives every event a sound of the manifest, or is silent on purpose", () => {
    for (const [type, more] of Object.entries(EVERY)) {
      const { rec, sound } = rig();
      sound.hear({ type, ...more } as CartGameEvent);
      for (const p of rec.played) expect(SFX[p.id], p.id).toBeDefined();
      expect(rec.played.length === 0, type).toBe(type in SILENT);
    }
  });

  it("names only sounds that exist, also those of a frame and a landing", () => {
    const { rec, sound } = rig();
    sound.hear({ type: "land", how: "smooth", impact: 3, loss: 0 });
    sound.hear({ type: "land", how: "hard", impact: 22, loss: 0.2 });
    sound.hear({ type: "crash", why: "gap" });
    rec.now = 20000;
    sound.frame(run({ grounded: false }), "game", 1);
    expect(rec.played.map((p) => p.id)).toEqual([
      "cart.land-smooth",
      "cart.land-hard",
      "cart.crash",
      "cart.goat-offended",
      "cart.goat",
    ]);
    for (const p of rec.played) expect(SFX[p.id], p.id).toBeDefined();
  });

  it("limits carrots to one in 50 ms and raises a run of them", () => {
    const { rec, sound } = rig();
    for (let ms = 0; ms < 500; ms += 10) {
      rec.now = ms;
      sound.hear({ type: "carrot", id: ms });
    }
    expect(rec.played).toHaveLength(10);
    const rates = rec.played.map((p) => p.rate);
    expect(rates[0]).toBe(1);
    expect(rates[3]).toBeGreaterThan(rates[2]!);
    expect(Math.max(...rates)).toBeLessThanOrEqual(1.17);
    rec.now = 3000;
    sound.hear({ type: "carrot", id: 1 });
    expect(rec.played.at(-1)!.rate).toBe(1);
  });

  it("rolls on the track only: not in the air, a bucket, a pause or after stop", () => {
    const { rec, sound } = rig();
    const frame = (more: object, page = "game") => {
      sound.frame(run(more), page, 0.016);
      return rec.roll;
    };
    expect(frame({})).toBeGreaterThan(0);
    expect(frame({ grounded: false })).toBe(0);
    expect(frame({ on: 1 })).toBe(0);
    expect(frame({}, "paused")).toBe(0);
    sound.stop();
    expect(rec.stopped).toBe(true);
    expect(rollAt(0).rate).toBeCloseTo(0.8);
    expect(rollAt(99).rate).toBeCloseTo(1.3);
  });
});
