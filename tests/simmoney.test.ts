import { describe, expect, it } from "vitest";
import {
  collapse,
  incomeBucket,
  Ledger,
  purchaseSink,
  quantile,
  taskSink,
} from "../scripts/sim/money";

describe("sim money buckets", () => {
  it("sorts shipped items by their category", () => {
    expect(incomeBucket("wood")).toBe("gathered");
    expect(incomeBucket("stone")).toBe("gathered");
    expect(incomeBucket("egg")).toBe("animal");
    expect(incomeBucket("no-such-item")).toBe("other");
  });

  it("sorts purchases and tasks into sinks", () => {
    expect(purchaseSink("no-such-item")).toBe("other");
    expect(taskSink("herd")).toBe("animals");
    expect(taskSink("carpenter")).toBe("buildings");
    expect(taskSink("plant")).toBe("other (plant)");
  });

  it("takes a season's flows and starts empty ones", () => {
    const l = new Ledger();
    l.earn("crops", 10);
    l.earn("other (hall)", 5);
    l.pay("seeds", 4);
    expect(collapse(l.income)).toEqual({ crops: 10, other: 5 });
    expect(l.take().spend).toEqual({ seeds: 4 });
    expect(l.spend).toEqual({});
  });

  it("finds quantiles with the median as the lower middle", () => {
    expect(quantile([4, 1, 3, 2], 0.5)).toBe(2);
    expect(quantile([1, 2, 3, 4, 5], 0.25)).toBe(2);
    expect(quantile([1, 2, 3, 4, 5], 0.75)).toBe(4);
    expect(quantile([], 0.5)).toBeNaN();
  });
});
