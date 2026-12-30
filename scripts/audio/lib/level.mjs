// How effect levels are measured (note 107): the loudest 100 ms, ear weighted. Shared by the recorded
// and the synthesised recipes, so their `db` numbers compare directly.
import { SR } from "./dsp.mjs";

/** Every effect file is set to this level, and `gain` in the manifest brings it down to its `db`. */
export const LEVEL_DB = -17;
export const PEAK_DB = -1;

export const peakAbs = (x) =>
  x.reduce((a, v) => Math.max(a, Math.abs(v)), 1e-9);

/** Second order Butterworth low or high pass (stable up to half the sample rate). */
export function biquad(x, fc, mode) {
  const w = (2 * Math.PI * fc) / SR;
  const c = Math.cos(w);
  const al = Math.sin(w) / Math.SQRT2;
  const k = mode === "lp" ? 1 - c : 1 + c;
  const b0 = k / 2 / (1 + al);
  const b1 = (mode === "lp" ? k : -k) / (1 + al);
  const a1 = (-2 * c) / (1 + al);
  const a2 = (1 - al) / (1 + al);
  const y = new Float32Array(x.length);
  let z1 = 0;
  let z2 = 0;
  for (let i = 0; i < x.length; i++) {
    y[i] = b0 * x[i] + z1;
    z1 = b1 * x[i] - a1 * y[i] + z2;
    z2 = b0 * x[i] - a2 * y[i];
  }
  return y;
}

/** Loudest 100 ms in dB, with the low end taken down roughly as the ear does (A curve). */
export function level(x) {
  const y = biquad(x, 400, "hp");
  const w = Math.round(0.1 * SR);
  let s = 0;
  let best = 0;
  for (let i = 0; i < y.length; i++) {
    s += y[i] ** 2 - (i >= w ? y[i - w] ** 2 : 0);
    best = Math.max(best, s);
  }
  return 10 * Math.log10(best / w + 1e-12);
}
