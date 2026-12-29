import { describe, expect, it, vi } from "vitest";
import { saveOut } from "../src/core/savefile";

const NAME = "elderglen-oak-spring-1-year-1.json";

describe("saveOut", () => {
  it("downloads in a browser", async () => {
    const download = vi.fn();
    await expect(saveOut({ download }, NAME, "{}")).resolves.toBe(
      `Saved to the file ${NAME}`,
    );
    expect(download).toHaveBeenCalledWith(NAME, "{}");
  });

  it("asks Android in the app, and names the file the player chose", async () => {
    const download = vi.fn();
    const app = vi.fn().mockResolvedValue({ saved: true, name: "mine.json" });
    await expect(saveOut({ app, download }, NAME, "{}")).resolves.toBe(
      "Saved to the file mine.json",
    );
    expect(app).toHaveBeenCalledWith(NAME, "{}");
    expect(download).not.toHaveBeenCalled();
  });

  it("says nothing was saved when the sheet is closed", async () => {
    const app = vi.fn().mockResolvedValue({ saved: false });
    await expect(saveOut({ app, download: vi.fn() }, NAME, "{}")).resolves.toBe(
      "Not saved: the save screen was closed.",
    );
  });

  it("says so when the save fails", async () => {
    const app = vi.fn().mockRejectedValue(new Error("no room"));
    const download = vi.fn();
    await expect(saveOut({ app, download }, NAME, "{}")).resolves.toBe(
      "Could not save the file.",
    );
    expect(download).not.toHaveBeenCalled();
  });
});
