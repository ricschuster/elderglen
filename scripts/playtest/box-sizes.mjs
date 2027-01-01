// The two game boxes on small and large screens: how much of the window the picture uses, and
// how high the buttons and words are in CSS pixels on the title, How to play and the pause card.
// Fails below the limits. Runs its own server and one browser; about a minute. Pictures go to
// art-source/build/review/box-size-*.png.
//   node scripts/playtest/box-sizes.mjs
import fs from "node:fs";
import net from "node:net";
import { createServer } from "vite";

const SIZES = [
  { w: 844, h: 390, dsf: 3, touch: true },
  { w: 820, h: 1180, dsf: 2, touch: true },
  { w: 1180, h: 820, dsf: 2, touch: true },
  { w: 800, h: 450, dsf: 1, touch: false },
  { w: 1280, h: 720, dsf: 1, touch: false },
];
/** The picture along the window's tighter side. */
const LEAST_USED = 0.89;
const LEAST_BUTTON = 39.5;
const LEAST_TEXT = 11;

const port = await new Promise((done) => {
  const s = net.createServer().listen(0, () => {
    const { port } = s.address();
    s.close(() => done(port));
  });
});
process.env.STILL = "1";
const server = await createServer({
  server: { port, strictPort: true, hmr: false, watch: null },
  logLevel: "error",
});
await server.listen();
process.env.BASE_URL = server.resolvedUrls.local[0];
const { finding, findings, launch, log, sleepMs, toStage, waitHooks } =
  await import("./lib.mjs");

const REVIEW = new URL("../../art-source/build/review/", import.meta.url)
  .pathname;
fs.mkdirSync(REVIEW, { recursive: true });

const BOXES = {
  "cart-box": {
    title: (s) => s.show("title"),
    howto: (s) => s.show("howto"),
    play: (s) => {
      s.newRun();
      s.show("game");
    },
  },
  "lantern-box": {
    title: (s) => s.show("menu"),
    howto: (s) => s.show("howto"),
    play: (s) => s.startLamps(true),
  },
};

const measure = (p, key) =>
  p.evaluate((key) => {
    const s = window.__game.scene.getScene(key);
    const c = s.cameras.main;
    const { width, height } = s.scale.gameSize;
    const out = (o) => {
      const r = o.getBounds();
      const x = c.width / 2 + (r.x - c.scrollX - c.width / 2) * c.zoom;
      const y = c.height / 2 + (r.y - c.scrollY - c.height / 2) * c.zoom;
      return (
        x < -1 ||
        y < -1 ||
        x + r.width * c.zoom > width + 1 ||
        y + r.height * c.zoom > height + 1
      );
    };
    const texts = s.children.list.filter(
      (o) => o.type === "Text" && o.visible && o.text,
    );
    // The buttons of a card, and Pause, which is not in the list of choices.
    const areas = s.children.list.filter(
      (o) =>
        o.type === "Rectangle" &&
        o.input?.enabled &&
        o.alpha >= 0 &&
        o.width < 900,
    );
    const pic = s.picture;
    return {
      used: Math.max(
        (pic.displayWidth * c.zoom) / width,
        (pic.displayHeight * c.zoom) / height,
      ),
      area:
        (pic.displayWidth * pic.displayHeight * c.zoom * c.zoom) /
        (width * height),
      button: areas.length
        ? Math.min(...areas.map((a) => a.height * c.zoom))
        : 0,
      text: Math.min(
        ...texts.map((t) => parseFloat(t.style.fontSize) * t.scaleY * c.zoom),
      ),
      off: [...areas, ...texts].filter(out).length,
      // A picture at a fraction must be blended at its pixel edges (gl.LINEAR).
      uneven:
        !Number.isInteger(s.k) &&
        pic.texture.source[0].glTexture?.magFilter !== 9729,
    };
  }, key);

let browser;
try {
  for (const size of SIZES) {
    const name = `${size.w}x${size.h}`;
    // One browser at a time: each is closed before the next size.
    const { b, p, errs } = await launch({
      fresh: true,
      profile: size.touch ? "touch" : "desktop",
      context: {
        viewport: { width: size.w, height: size.h },
        deviceScaleFactor: size.dsf,
        hasTouch: size.touch,
        isMobile: size.touch,
      },
    });
    browser = b;
    await waitHooks(p);
    await toStage(p, "lantern-box");
    await waitHooks(p);
    for (const [key, pages] of Object.entries(BOXES)) {
      await p.evaluate((key) => {
        window.__game.scene.getScene("farm").scene.launch(key);
      }, key);
      await sleepMs(900);
      const run = (fn) =>
        p.evaluate(
          ([key, src]) =>
            new Function("s", `(${src})(s)`)(window.__game.scene.getScene(key)),
          [key, fn.toString().replace(/^(\w+)\(s\)/, "(s)")],
        );
      const shot = async (page) => {
        await p.screenshot({
          path: `${REVIEW}box-size-${key}-${name}-${page}.png`,
        });
        const m = await measure(p, key);
        const line = `${key} ${name} ${page}: picture ${(m.used * 100).toFixed(0)}% of a side, ${(m.area * 100).toFixed(0)}% of the area, button ${m.button.toFixed(1)}px, text ${m.text.toFixed(1)}px, off screen ${m.off}${m.uneven ? ", uneven pixels" : ""}`;
        log(line);
        if (
          m.used < LEAST_USED ||
          m.button < LEAST_BUTTON ||
          m.text < LEAST_TEXT ||
          m.off > 0 ||
          m.uneven
        )
          finding(line);
      };
      await run(pages.title);
      await sleepMs(400);
      await shot("title");
      await run(pages.howto);
      await sleepMs(400);
      await shot("howto");
      await run(pages.play);
      await sleepMs(900);
      await shot("game");
      await run((s) => s.pause());
      await sleepMs(400);
      await shot("pause");
      await p.evaluate((key) => {
        const s = window.__game.scene.getScene(key);
        s.leave();
      }, key);
      await sleepMs(500);
    }
    for (const e of errs) finding(`${name}: ${e}`);
    await browser.close();
  }
} finally {
  await browser?.close();
  await server.close();
}
log(findings.length ? `${findings.length} below the limits` : "all pass");
process.exit(findings.length ? 1 : 0);
