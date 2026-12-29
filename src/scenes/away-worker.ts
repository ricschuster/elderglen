/**
 * The worker of `away.ts` and `paint-away.ts`: does one job after another and sends the
 * answers back.
 */
import { clearMapCaches } from "../core/mapcache";
import { runAway, type AwayJobs, type AwayKind } from "../core/awayjobs";
import { ArtStore, Missing } from "../core/paintart";
import { setAnchor } from "./art-anchors";
import { paintWhole } from "./art-terrain";
import type { FromPainter, ToPainter } from "./paint-away";

/** The arrays and pictures of an answer, handed over and not copied. */
function buffers(value: unknown, out: Transferable[] = []): Transferable[] {
  if (ArrayBuffer.isView(value)) out.push(value.buffer as ArrayBuffer);
  else if (typeof ImageBitmap !== "undefined" && value instanceof ImageBitmap)
    out.push(value);
  else if (value && typeof value === "object")
    for (const v of Object.values(value)) buffers(v, out);
  return out;
}

const here = self as unknown as Worker;
const store = new ArtStore<ImageBitmap>();

function answer(what: unknown): void {
  // The game keeps what it needs: nothing is remembered here.
  clearMapCaches();
  here.postMessage(what, [...new Set(buffers(what))]);
}

function paint(told: ToPainter): FromPainter | undefined {
  if ("names" in told) {
    store.name(told.names.map(([key]) => key));
    for (const [key, anchor] of told.names) if (anchor) setAnchor(key, anchor);
  } else if ("art" in told) {
    for (const [key, picture] of told.art) store.put(key, picture);
  } else {
    try {
      return { painted: paintWhole(store, told.paint) };
    } catch (e) {
      if (e instanceof Missing) return { need: e.key };
      return { broken: String(e) };
    }
  }
  return undefined;
}

here.onmessage = (
  e: MessageEvent<ToPainter | [AwayKind, AwayJobs[AwayKind]]>,
) => {
  const told = e.data;
  const what = Array.isArray(told) ? runAway(told[0], told[1]) : paint(told);
  if (what) answer(what);
};
