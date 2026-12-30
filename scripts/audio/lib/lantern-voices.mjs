// The two voices of the lantern box: a music box tine and a hammered dulcimer string. Partials are summed
// by hand, each with its own decay, so the high ones die first and nothing rings harshly.
import { SR, secs, zeros, declick, midiHz } from "./dsp.mjs";

function partials(midi, dur, rng, list, attack) {
  const f = midiHz(midi);
  const n = secs(dur);
  const out = zeros(n);
  const a = Math.max(1, Math.round(attack * SR));
  for (const [ratio, amp, tau, detune = 0] of list) {
    const fr = f * ratio * (1 + detune);
    if (fr > 9000) continue;
    const ph = rng() * 0.2;
    for (let i = 0; i < n; i++)
      out[i] +=
        amp *
        Math.min(1, i / a) *
        Math.exp(-i / (tau * SR)) *
        Math.sin(2 * Math.PI * ((fr * i) / SR + ph));
  }
  return declick(out, 0.5, Math.min(60, dur * 250));
}

/** Music box: a clear tone, a soft octave and a very short metal "ting". */
export const tine = (midi, dur, rng) =>
  partials(
    midi,
    dur,
    rng,
    [
      [1, 0.8, 0.55],
      [1, 0.15, 0.4, 0.0022],
      [2, 0.12, 0.2],
      [3, 0.05, 0.09],
      [6.27, 0.08, 0.018],
    ],
    0.002,
  );

/** Hammered dulcimer: two strings a hair apart and a few harmonics. */
export const dulcimer = (midi, dur, rng) =>
  partials(
    midi,
    dur,
    rng,
    [
      [1, 0.45, 0.7, -0.0012],
      [1, 0.4, 0.6, 0.0012],
      [2, 0.28, 0.32],
      [3, 0.16, 0.2],
      [4, 0.08, 0.12],
      [5, 0.05, 0.08],
    ],
    0.0025,
  );
