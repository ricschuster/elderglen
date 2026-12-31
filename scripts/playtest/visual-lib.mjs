// Finger helpers for the picture screens (visual-screens.mjs and visual-screens-two.mjs): open a screen,
// find a thing on it, tap it, or hold a finger on it and read the words that come up.
import { sleepMs } from "./lib.mjs";

/** The helpers for one page. `check` is the script's own. */
export async function touchKit(p, check) {
  const cdp = await p.context().newCDPSession(p);
  const ev = (f, a) => p.evaluate(f, a);
  const scene = (key) =>
    ev((k) => window.__game?.scene.isActive(k) ?? false, key);
  const toFarm = async () => {
    for (let i = 0; i < 40 && !(await scene("farm")); i++) {
      await p.keyboard.press("Enter");
      await sleepMs(300);
    }
    await sleepMs(800);
  };
  const closeAll = async () => {
    await ev(() => {
      for (const s of window.__game.scene.getScenes(false))
        if (
          s.scene.key !== "farm" &&
          (s.scene.isActive() || s.scene.isPaused())
        )
          s.scene.stop();
      const farm = window.__game.scene.getScene("farm");
      if (farm.scene.isPaused()) farm.scene.resume();
    });
    await sleepMs(200);
  };
  /** Open a screen over the farm; `host` is the scene that must come up. */
  const open = async (key, data, host = key) => {
    await closeAll();
    await ev(
      ([k, d]) => {
        const farm = window.__game.scene.getScene("farm");
        if (window.__game.scene.isActive("farm")) farm.scene.pause();
        farm.scene.launch(k, d);
      },
      [key, data],
    );
    for (let i = 0; i < 20 && !(await scene(host)); i++) await sleepMs(200);
    await sleepMs(600);
    if (!(await scene(host))) throw new Error(`${host} is not open`);
  };
  /** A point of a scene in page coordinates. */
  const toPage = (key, at) =>
    ev(
      ([k, at]) => {
        if (!at) return null;
        const c = window.__game.scene.getScene(k).cameras.main;
        const box = window.__game.canvas.getBoundingClientRect();
        const s = box.width / window.__game.canvas.width;
        const x =
          c.x + c.width / 2 + (at[0] - c.scrollX - c.width / 2) * c.zoom;
        const y =
          c.y + c.height / 2 + (at[1] - c.scrollY - c.height / 2) * c.zoom;
        return [box.x + x * s, box.y + y * s];
      },
      [key, at],
    );
  /**
   * The middle of the nth text that reads `words` (or starts with them). By default the last one: a
   * button is made after a title with the same word.
   */
  const label = (key, words, starts = false, nth = -1) =>
    ev(
      ([k, w, starts, nth]) => {
        const t = window.__game.scene
          .getScene(k)
          .children.list.filter(
            (o) =>
              o.type === "Text" &&
              o.visible &&
              (starts ? o.text.startsWith(w) : o.text === w),
          )
          .at(nth);
        if (!t) return null;
        const c = t.getBounds();
        return [c.centerX, c.centerY];
      },
      [key, words, starts, nth],
    ).then((at) => toPage(key, at));
  /** The middle of the nth picture whose texture key matches. */
  const pic = (key, texture, nth = 0) =>
    ev(
      ([k, t, nth]) => {
        const re = new RegExp(t);
        const hit = window.__game.scene
          .getScene(k)
          .children.list.filter((o) => o.visible && re.test(o.texture?.key))[
          nth
        ];
        if (!hit) return null;
        const c = hit.getBounds();
        return [c.centerX, c.centerY];
      },
      [key, texture, nth],
    ).then((at) => toPage(key, at));
  /** The middle of the nth cell of a screen's picture grid. */
  const cell = (key, nth) =>
    ev(
      ([k, nth]) => {
        const hit = window.__game.scene.getScene(k).grid.cells[nth]?.hit;
        return hit ? [hit.x + hit.width / 2, hit.y + hit.height / 2] : null;
      },
      [key, nth],
    ).then((at) => toPage(key, at));
  /** The slot that shows the item, the topmost one on the screen. */
  const slotWith = (key, item) =>
    ev(
      async ([k, item]) => {
        const { iconKey } = await import("/src/scenes/art.ts");
        const want = iconKey(item);
        const hits = window.__game.scene
          .getScene(k)
          .children.list.filter(
            (o) => o.visible && want && o.texture?.key === want,
          )
          .map((o) => o.getBounds())
          .sort((a, b) => a.y - b.y);
        return hits[0] ? [hits[0].centerX, hits[0].centerY] : null;
      },
      [key, item],
    ).then((at) => toPage(key, at));
  const tap = async (at) => {
    const pt = await at;
    if (!pt) throw new Error("nothing to tap");
    await p.touchscreen.tap(pt[0], pt[1]);
    await sleepMs(500);
  };
  /** Every word a screen shows, to tell whether it changed. */
  const texts = (key) =>
    ev(
      (k) =>
        window.__game.scene
          .getScene(k)
          .children.list.filter(
            (o) => o.type === "Text" && o.visible && o.depth < 1000,
          )
          .map((o) => o.text)
          .join("|"),
      key,
    );
  const message = (key) =>
    ev((k) => window.__game.scene.getScene(k).message.text, key);
  /** The words in the tip box of any open screen. */
  const tipWords = () =>
    ev(() =>
      window.__game.scene
        .getScenes(true)
        .flatMap((s) => s.children.list)
        .filter(
          (o) =>
            o.type === "Text" && o.visible && o.depth === 1000 && o.text !== "",
        )
        .map((o) => o.text)
        .join(" "),
    );
  /** Hold a finger on a point, read the tip, lift it. */
  const hold = async (at) => {
    const pt = await at;
    if (!pt) throw new Error("nothing to hold");
    const touchPoints = [{ x: pt[0], y: pt[1] }];
    await cdp.send("Input.dispatchTouchEvent", {
      type: "touchStart",
      touchPoints,
    });
    await sleepMs(900);
    const words = await tipWords();
    await cdp.send("Input.dispatchTouchEvent", {
      type: "touchEnd",
      touchPoints: [],
    });
    await sleepMs(500);
    return words;
  };
  /** A held finger shows words, and `state()` reads the same before and after. */
  const holds = async (key, at, what, state) => {
    const before = JSON.stringify(await state());
    const words = await hold(at);
    check(!!words, `${key}: a held finger on ${what} shows words (${words})`);
    const after = JSON.stringify(await state());
    check(after === before, `${key}: and does nothing else`);
  };
  return {
    ev,
    scene,
    toFarm,
    closeAll,
    open,
    toPage,
    label,
    pic,
    cell,
    slotWith,
    tap,
    hold,
    holds,
    texts,
    message,
  };
}
