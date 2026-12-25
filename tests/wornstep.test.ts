import { describe, expect, it } from "vitest";
import { wornStep } from "../src/core/wornslots";

describe("arrow keys on the slots round the farmer", () => {
  it("walk both columns and stop at the edges", () => {
    expect(wornStep(0, 0, 1)).toBe(1);
    expect(wornStep(1, 0, 1)).toBe("boots");
    expect(wornStep("boots", 0, 1)).toBe("boots");
    expect(wornStep("boots", 1, 0)).toBe("pants");
    expect(wornStep("pants", 1, 0)).toBe("pants");
    expect(wornStep("shirt", -1, 0)).toBe(1);
  });

  it("go back to the pack above the first row", () => {
    expect(wornStep(0, 0, -1)).toBeUndefined();
    expect(wornStep("hat", 0, -1)).toBeUndefined();
  });
});
