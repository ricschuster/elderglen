// The lantern box (design 157): the effects of The Lamplighter. They are synthesised here, not cut from
// recordings, so they live apart from `recorded.mjs`. `db` is the level in the game, as there
// (`../lib/level.mjs`). Everything with a pitch is in the tune's key, D major, so it sits on the music.
import {
  secs,
  zeros,
  osc,
  decayEnv,
  adsr,
  mulEnv,
  lp,
  hp,
  bp,
  svf,
  whiteNoise,
  addInto,
  midiHz,
} from "./kit.mjs";
import { tine, dulcimer } from "../lib/lantern-voices.mjs";
import { pad } from "../lib/voices.mjs";

function place(total, parts) {
  const out = zeros(secs(total));
  for (const [t, buf, g = 1] of parts) addInto(out, buf, secs(t), g);
  return out;
}

/** Noise through a band that slides from f0 to f1, with a soft rise and fall: cloth, air, breath. */
function air(rng, dur, f0, f1, q = 0.9, rise = 0.3) {
  const n = secs(dur);
  const y = svf(whiteNoise(n, rng), (i) => f0 * (f1 / f0) ** (i / n), q, "bp");
  for (let i = 0; i < n; i++) {
    const t = i / n;
    y[i] *= Math.sin((Math.PI / 2) * Math.min(1, t / rise)) ** 2;
    if (t > rise)
      y[i] *= Math.cos((Math.PI / 2) * ((t - rise) / (1 - rise))) ** 2;
  }
  return y;
}

/** A small thump with a rounded front, so it never clicks. */
function thud(f0, f1, tau) {
  const n = secs(tau * 6);
  return mulEnv(osc(n, f0, f1, "sine"), decayEnv(n, tau, 0.004));
}

/** A struck piece of wood: a short band of noise and two dull modes. */
function knock(rng, f, tau = 0.02) {
  const n = secs(tau * 6);
  const out = bp(whiteNoise(n, rng), f * 1.9, 2.5);
  mulEnv(out, decayEnv(n, tau * 0.5, 0.001));
  for (const [r, g] of [
    [1, 0.8],
    [2.4, 0.3],
  ])
    addInto(
      out,
      mulEnv(osc(n, f * r, f * r, "sine"), decayEnv(n, tau, 0.001)),
      0,
      g,
    );
  return out;
}

const rolled = (voice, notes, gap, rng, dur, t = 0, g = 1) =>
  notes.map((m, i) => [t + i * gap, voice(m, dur, rng), g]);

const swell = (notes, dur, rng, t, g) =>
  notes.map((m) => [t, pad(m, dur, rng, { attack: 0.35, release: 0.8 }), g]);

const def = (id, db, variants, extra, render) => ({
  id: `lantern.${id}`,
  db,
  variants,
  pitch: 0,
  gainJitter: 0,
  cooldownMs: 60,
  ...extra,
  render,
});

export const LANTERN_SFX = [
  // Heard hundreds of times: quiet, short, three takes.
  def("jump", -34, 3, { pitch: 0.04, gainJitter: 0.08 }, ({ rng, v }) =>
    place(0.15, [
      [0, air(rng, 0.13, 420 + v * 50, 1200 + v * 90, 0.9, 0.35), 0.9],
      [
        0,
        mulEnv(
          osc(secs(0.1), 190 + v * 12, 300 + v * 18, "sine"),
          adsr(secs(0.1), 0.02, 0.04, 0.3, 0.04),
        ),
        0.22,
      ],
    ]),
  ),
  def("land", -36, 3, { pitch: 0.05, gainJitter: 0.1 }, ({ rng, v }) => {
    const dust = lp(whiteNoise(secs(0.09), rng), 1100 - v * 120);
    mulEnv(dust, decayEnv(dust.length, 0.018, 0.004));
    return place(0.14, [
      [0, thud(150 - v * 10, 75, 0.022), 0.7],
      [0, dust, 0.8],
    ]);
  }),
  def("oil", -28, 2, { pitch: 0.02 }, ({ rng, v }) =>
    place(0.55, [
      [
        0,
        mulEnv(
          osc(secs(0.07), 420, 780, "sine"),
          adsr(secs(0.07), 0.008, 0.03, 0.5, 0.03),
        ),
        0.5,
      ],
      [0.045, tine([81, 83][v], 0.45, rng), 0.8],
      [0.11, tine([86, 90][v], 0.4, rng), 0.5],
    ]),
  ),
  def("moth", -26, 1, {}, ({ rng }) => {
    const wings = air(rng, 0.4, 1800, 2600, 1.2, 0.4);
    for (let i = 0; i < wings.length; i++)
      wings[i] *= 0.5 + 0.5 * Math.sin((2 * Math.PI * 24 * i) / 44100);
    return place(1.1, [
      [0, wings, 0.35],
      ...rolled(tine, [81, 86, 90], 0.085, rng, 0.8, 0.04, 0.7),
    ]);
  }),
  def("life", -21, 1, { cooldownMs: 500 }, ({ rng }) =>
    place(1.8, [
      ...rolled(tine, [74, 78, 81, 86], 0.11, rng, 1, 0, 0.7),
      [0.5, tine(90, 1.2, rng), 0.6],
      [0.5, dulcimer(62, 1.2, rng), 0.6],
    ]),
  ),
  // The best moment: the wick takes, then the light opens as a warm D chord.
  def("lamp", -19, 1, { cooldownMs: 500 }, ({ rng }) =>
    place(2.6, [
      [0, air(rng, 0.45, 350, 1500, 0.8, 0.55), 0.3],
      ...rolled(dulcimer, [50, 57, 62, 66, 69], 0.065, rng, 2.2, 0.16, 0.5),
      ...swell([62, 66, 69], 1.3, rng, 0.2, 0.22),
      [0.55, tine(81, 1.6, rng), 0.45],
      [0.7, tine(86, 1.6, rng), 0.4],
      [0.9, tine(90, 1.6, rng), 0.25],
    ]),
  ),
  def("flame-out", -25, 1, { cooldownMs: 300 }, ({ rng }) => {
    const n = secs(0.45);
    const puff = lp(
      svf(whiteNoise(n, rng), (i) => 1400 * 0.2 ** (i / n), 0.7, "lp"),
      2400,
    );
    mulEnv(puff, decayEnv(n, 0.11, 0.035));
    return place(0.5, [
      [0, puff, 1],
      [0.02, thud(150, 90, 0.05), 0.25],
    ]);
  }),
  def("out-of-lives", -23, 1, { cooldownMs: 1000 }, ({ rng }) =>
    place(3, [
      [0, tine(81, 1.2, rng), 0.55],
      [0.36, tine(78, 1.2, rng), 0.55],
      [0.76, tine(74, 1.4, rng), 0.55],
      [1.24, dulcimer(50, 1.6, rng), 0.6],
      [1.24, dulcimer(57, 1.6, rng), 0.35],
      ...swell([62, 66], 0.9, rng, 1.24, 0.14),
    ]),
  ),
  def("all-lamps", -18, 1, { cooldownMs: 2000 }, ({ rng }) => {
    const chord = (t, notes, g = 0.45) =>
      rolled(dulcimer, notes, 0.025, rng, 1.8, t, g);
    return place(3.8, [
      ...rolled(tine, [74, 78, 81, 86, 78, 81, 86, 90], 0.1, rng, 0.8, 0, 0.45),
      ...chord(0, [50, 57, 62]),
      ...chord(0.84, [55, 62, 67, 71]),
      [0.84, tine(91, 0.8, rng), 0.35],
      ...chord(1.24, [57, 61, 64, 69]),
      [1.24, tine(88, 0.8, rng), 0.35],
      ...chord(1.66, [50, 57, 62, 66, 69, 74], 0.4),
      [1.66, tine(86, 2, rng), 0.55],
      [1.8, tine(90, 1.8, rng), 0.35],
      [1.96, tine(93, 1.6, rng), 0.22],
      ...swell([62, 66, 69], 1.2, rng, 1.66, 0.2),
    ]);
  }),
  def("wind", -30, 2, { cooldownMs: 800, pitch: 0.04 }, ({ rng, v }) => {
    const a = air(rng, 1.6, 320 + v * 60, 760 + v * 90, 1.1, 0.45);
    const b = air(rng, 1.3, 900, 520 - v * 40, 2.2, 0.55);
    return place(1.65, [
      [0, a, 1],
      [0.3, b, 0.4],
    ]);
  }),
  def("crack", -26, 2, { cooldownMs: 200, pitch: 0.05 }, ({ rng, v }) => {
    const times = [
      [0, 0.09, 0.15, 0.27, 0.32],
      [0, 0.06, 0.17, 0.22, 0.34],
    ][v];
    const rumble = hp(lp(whiteNoise(secs(0.5), rng), 320), 60);
    mulEnv(rumble, decayEnv(rumble.length, 0.14, 0.02));
    return place(0.55, [
      ...times.map((t, i) => [
        t,
        knock(rng, 310 - i * 28 + v * 20, 0.012),
        0.9 - i * 0.11,
      ]),
      [0, rumble, 1.1],
    ]);
  }),
  def("lever", -24, 1, { cooldownMs: 300 }, ({ rng }) =>
    place(1.2, [
      [0, knock(rng, 190, 0.03), 0.9],
      ...[0.1, 0.17, 0.235, 0.295].map((t, i) => [
        t,
        knock(rng, 520 + i * 40, 0.008),
        0.35,
      ]),
      [0.38, knock(rng, 140, 0.04), 1],
      [0.38, thud(120, 70, 0.05), 0.5],
      [0.5, tine(74, 0.7, rng), 0.25],
      [0.62, tine(81, 0.6, rng), 0.2],
    ]),
  ),
];
