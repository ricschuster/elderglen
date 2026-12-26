/** The worker of `away.ts`: does one job after another and sends the answers back. */
import { clearMapCaches } from "../core/mapcache";
import { runAway, type AwayJobs, type AwayKind } from "../core/awayjobs";

/** The arrays of an answer, handed over and not copied. */
function buffers(value: unknown, out: Transferable[] = []): Transferable[] {
  if (ArrayBuffer.isView(value)) out.push(value.buffer as ArrayBuffer);
  else if (value && typeof value === "object")
    for (const v of Object.values(value)) buffers(v, out);
  return out;
}

const here = self as unknown as Worker;
here.onmessage = (e: MessageEvent<[AwayKind, AwayJobs[AwayKind]]>) => {
  const answer = runAway(e.data[0], e.data[1]);
  // The game keeps what it needs: nothing is remembered here.
  clearMapCaches();
  here.postMessage(answer, [...new Set(buffers(answer))]);
};
