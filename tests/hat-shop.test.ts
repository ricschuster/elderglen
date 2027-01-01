import { describe, expect, it } from "vitest";
import { buyHat, LOST_HAT_PRICE, lostHats } from "../src/core/achievements";
import { LOCAL_PLAYER } from "../src/core/players";
import { applyScreenIntent, screenNeed } from "../src/core/screenintents";
import { newGame } from "../src/core/save";
import { buyWear, giveWear } from "../src/core/wear";
import { TAILORING_OPEN } from "../src/core/tailoring";
import { setFlag } from "../src/core/worldflags";

/** Cordelia's lost hats, and a guest's turn at buying and getting hats (note 169). */
const HAT = "hat:straw-boater";
function mk() {
  const g = newGame("standard", "separate");
  g.players.add("g2", 5000);
  g.money = 5000;
  return g;
}
const buy = (g: ReturnType<typeof mk>, by: string) =>
  applyScreenIntent(g, by, { kind: "hat-buy", hat: "straw-boater" });

describe("a lost hat", () => {
  it("is listed once it is in none of the player's places, and can be bought", () => {
    const g = mk();
    buyWear(g, HAT);
    expect(lostHats(g)).toEqual([]);
    g.inventory.remove(HAT, 1);
    expect(lostHats(g).map((h) => h.id)).toEqual(["straw-boater"]);
    expect(buyHat(g, "straw-boater")).toBeUndefined();
    expect(g.inventory.count(HAT)).toBe(1);
    expect(g.money).toBe(5000 - LOST_HAT_PRICE);
    expect(lostHats(g)).toEqual([]);
  });

  it("is refused with a full backpack, and nothing is spent", () => {
    const g = mk();
    g.wardrobe.note(HAT);
    while (g.inventory.add("hat:wool-beret", 1));
    expect(buy(g, LOCAL_PLAYER)).toBe("Your pack is full.");
    expect(g.money).toBe(5000);
  });

  it("goes to the guest who buys it, out of the guest's purse", () => {
    const g = mk();
    const guest = g.players.get("g2");
    guest.wardrobe.note(HAT);
    // A guest needs no screen open: the hatter's page opens anywhere.
    expect(screenNeed({ kind: "hat-buy" })).toBeUndefined();
    // The host never had it, so the host cannot buy it.
    expect(buy(g, LOCAL_PLAYER)).toBe("The hatter does not have that.");
    expect(buy(g, "g2")).toBeUndefined();
    expect(guest.inventory.count(HAT)).toBe(1);
    expect(guest.money).toBe(5000 - LOST_HAT_PRICE);
    expect(g.money).toBe(5000);
    expect(g.inventory.count(HAT)).toBe(0);
    expect(g.wardrobe.has("straw-boater")).toBe(false);
  });
});

describe("a guest's sewing", () => {
  it("uses the guest's cloth and gives the guest the piece", () => {
    const g = mk();
    const guest = g.players.get("g2");
    setFlag(g, TAILORING_OPEN);
    guest.inventory.add("cloth", 1);
    guest.inventory.add("wool", 1);
    const sent = { kind: "tailor-sew", item: "wool" };
    expect(applyScreenIntent(g, "g2", sent)).toBeUndefined();
    expect(guest.inventory.count("shirt:plain-shirt")).toBe(1);
    expect(guest.inventory.count("cloth")).toBe(0);
    expect(guest.wardrobe.hasPiece("shirt", "plain-shirt")).toBe(true);
    expect(g.inventory.count("shirt:plain-shirt")).toBe(0);
    expect(g.wardrobe.hasPiece("shirt", "plain-shirt")).toBe(false);
  });
});

describe("a guest's prize", () => {
  it("is posted to the guest when their backpack is full", () => {
    const g = mk();
    const guest = g.players.get("g2");
    while (guest.inventory.add("hat:wool-beret", 1));
    g.players.localId = "g2";
    expect(giveWear(g, HAT)).toBe("post");
    g.players.localId = LOCAL_PLAYER;
    expect(guest.mail.has("wear-gift-1")).toBe(true);
    expect(guest.wardrobe.has("straw-boater")).toBe(true);
    expect(g.mail.has("wear-gift-1")).toBe(false);
    expect(g.wardrobe.has("straw-boater")).toBe(false);
  });
});
