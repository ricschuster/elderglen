import { describe, expect, it } from "vitest";
import { NightGate } from "../src/core/onenight";

describe("NightGate (note 134)", () => {
  it("lets a night end once", () => {
    const gate = new NightGate();
    expect(gate.take(4, 4)).toBe(true);
    // The clock and the fade both ask, before the morning's screens are closed.
    expect(gate.take(4, 5)).toBe(false);
    expect(gate.take(5, 5)).toBe(false);
  });

  it("refuses a late call for a night that has passed", () => {
    const gate = new NightGate();
    gate.take(4, 4);
    gate.open();
    expect(gate.take(4, 5)).toBe(false);
    expect(gate.take(5, 5)).toBe(true);
  });
});
