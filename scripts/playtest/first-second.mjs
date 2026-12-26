// Row 1 of note 148 on the production build: how soon something is on the screen and moving. Serve the build first
// (npm run build; npx vite preview --port 5214). The connection is held to a home line's speed.
//   BASE_URL=http://localhost:5214/ node scripts/playtest/first-second.mjs
import { chromium } from "playwright";
import { GAME_URL, OUT, finding, findings, log } from "./lib.mjs";

const b = await chromium.launch();
try {
  for (const [name, mbit] of [
    ["fast", 0],
    ["25 Mbit", 25],
  ]) {
    const ctx = await b.newContext({ viewport: { width: 1120, height: 630 } });
    const p = await ctx.newPage();
    p.on("pageerror", (e) => finding(`${name}: ${e.message}`));
    if (mbit) {
      const cdp = await ctx.newCDPSession(p);
      await cdp.send("Network.emulateNetworkConditions", {
        offline: false,
        latency: 30,
        downloadThroughput: (mbit * 1e6) / 8,
        uploadThroughput: 1e6,
      });
    }
    await p.addInitScript(() => {
      window.barMoves = [];
      let last = "";
      const look = () => {
        if (
          document.getAnimations().some((a) => a.animationName === "boot-run")
        )
          window.lightRan ??= performance.now();
        const w = document.getElementById("boot-fill")?.style.width ?? "";
        if (w !== last) window.barMoves.push([performance.now(), (last = w)]);
        if (performance.now() < 60000) requestAnimationFrame(look);
      };
      requestAnimationFrame(look);
    });
    await p.goto(GAME_URL, { waitUntil: "commit" });
    await p.waitForSelector("#boot", { state: "detached", timeout: 120000 });
    const r = await p.evaluate(() => ({
      paint: performance.getEntriesByName("first-contentful-paint")[0]
        ?.startTime,
      moves: window.barMoves,
      up: performance.now(),
      light: window.lightRan,
    }));
    const moved = r.moves[0]?.[0];
    log(`${name}: the light runs along the bar from ${Math.round(r.light)} ms`);
    if (!(r.light < 500)) finding(`${name}: the light on the bar is late`);
    log(
      `${name}: first picture ${Math.round(r.paint)} ms, bar first moves ${Math.round(moved)} ms, ${r.moves.length} moves, title ${Math.round(r.up)} ms`,
    );
    if (!(r.paint < 1000)) finding(`${name}: first picture after 1 s`);
    if (!(moved < 1000) && !r.light)
      finding(`${name}: nothing moves within 1 s`);
    await p.screenshot({ path: `${OUT}/shots/first-${mbit}.png` });
    await ctx.close();
  }
} finally {
  await b.close();
}
log("FINDINGS:", findings.length ? findings : "none");
process.exit(findings.length ? 1 : 0);
