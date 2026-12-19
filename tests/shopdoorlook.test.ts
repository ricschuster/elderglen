import { describe, expect, it } from "vitest";
import { doorLook } from "../src/core/shophours";

describe("doorLook (note 139 settled detail 1)", () => {
  it("closed: door shut, no props", () => {
    expect(doorLook("closed")).toEqual({ overlay: "shut", props: false });
  });
  it("door: door open, no props", () => {
    expect(doorLook("door")).toEqual({ overlay: "open", props: false });
  });
  it("open: door open, props out", () => {
    expect(doorLook("open")).toEqual({ overlay: "open", props: true });
  });
});
