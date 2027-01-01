import { describe, expect, it } from "vitest";
import { joinLine } from "../src/scenes/join-line";

describe("the host's address line", () => {
  it("opens the box once a session, and only news on later maps", () => {
    const session = { host: { address: "10.0.0.2", port: 4242 } };
    const text = "Others can join at 10.0.0.2:4242";
    expect(joinLine(session)).toEqual({ text, first: true });
    expect(joinLine(session)).toEqual({ text, first: false });
    // Hosting again is a new session.
    expect(joinLine({ ...session })).toEqual({ text, first: true });
  });

  it("says nothing without an address", () => {
    expect(joinLine({ host: { address: "", port: 1 } })).toBeUndefined();
  });
});
