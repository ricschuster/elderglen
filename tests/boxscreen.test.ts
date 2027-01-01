import { describe, expect, it } from "vitest";
import { cardZoom, pictureScale } from "../src/core/boxscreen";

const scale = (w: number, h: number) => pictureScale(w, h, 384, 216);

describe("the picture of a game box", () => {
  it("takes a whole number where that loses little", () => {
    expect(scale(1280, 720)).toEqual({ k: 3, smooth: false });
    expect(scale(1180, 820)).toEqual({ k: 3, smooth: false });
    expect(scale(800, 450)).toEqual({ k: 2, smooth: false });
    expect(scale(820, 1180)).toEqual({ k: 2, smooth: false });
  });

  it("fills a phone with a fraction and asks for blended edges", () => {
    const phone = scale(844, 390);
    expect(phone.k).toBeCloseTo(374 / 216);
    expect(phone.smooth).toBe(true);
    const upright = scale(390, 844);
    expect(upright.k).toBeCloseTo(374 / 384);
    expect(upright.smooth).toBe(true);
  });
});

describe("a card on a game box", () => {
  const at = (w: number, h: number) => {
    const { k } = scale(w, h);
    return [
      { w, h },
      { w: 384 * k, h: 216 * k },
    ] as const;
  };

  it("keeps the menu's zoom where it fits in the picture", () => {
    expect(cardZoom({ w: 780, h: 520 }, 1, true, ...at(1180, 820))).toBe(1);
    expect(cardZoom({ w: 780, h: 520 }, 1, false, ...at(1280, 720))).toBe(1);
  });

  it("grows past the picture for buttons of 40 pixels", () => {
    const title = { w: 600, h: 390, share: 150 / 216 };
    const zoom = cardZoom(title, 390 / 540, true, ...at(844, 390));
    expect(48 * zoom).toBeCloseTo(40);
    const upright = cardZoom(title, 820 / 960, true, ...at(820, 1180));
    expect(upright).toBeCloseTo(820 / 960);
  });

  it("is never larger than the window", () => {
    const zoom = cardZoom({ w: 780, h: 520 }, 0.72, true, ...at(844, 390));
    expect(520 * zoom).toBeCloseTo(382);
  });

  it("keeps a small UI size asked for by mouse", () => {
    const card = { w: 600, h: 300 };
    expect(cardZoom(card, 0.75, false, ...at(1280, 720))).toBe(0.75);
  });
});
