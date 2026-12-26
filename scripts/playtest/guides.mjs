// The guides' visits (note 148): Alder, Rushie and Tilda on both farms, Maren at the mine, Cuthbert at the hall.
// Each plays to its end at a reader's pace and gives its gift; then one press skips one and still gives it.
// Pictures go to playtest-out/shots/guides-*.png.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/guides.mjs
import {
  launch,
  OUT,
  clickText,
  finding,
  log,
  sleepMs,
  waitTitle,
  GAME_URL,
} from "./lib.mjs";

const { p, errs } = await launch({
  context: { viewport: { width: 1120, height: 630 } },
});
const shot = (name) =>
  p.screenshot({ path: `${OUT}/shots/guides-${name}.png` });
const isOn = (key) => p.evaluate((k) => window.__game.scene.isActive(k), key);
const until = (key) =>
  p.waitForFunction((k) => window.__game.scene.isActive(k), key, {
    timeout: 90000,
  });
/** A new farm from the new game screen, its opening skipped. */
const begin = async (farm) => {
  await p.evaluate(() =>
    Object.keys(localStorage).forEach(
      (k) => k !== "elderglen-settings" && localStorage.removeItem(k),
    ),
  );
  await p.goto(GAME_URL);
  await waitTitle(p);
  await clickText(p, "New game");
  await until("creator");
  await sleepMs(400);
  await p.keyboard.type("Wren");
  await p.keyboard.press("ArrowDown");
  await p.keyboard.type("Alderbrook");
  await clickText(p, farm);
  await sleepMs(200);
  await clickText(p, "OK");
  await until("intro");
  await sleepMs(700);
  await p.keyboard.press("Escape");
  await until("farm");
  await sleepMs(1200);
};
const count = (id) =>
  p.evaluate((i) => window.__game.registry.get("state").inventory.count(i), id);
/** The line on screen, or "" between lines. */
const line = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("heart-event");
    return s.awaitTap ? String(s.run.current()?.line ?? "") : "";
  });
/** Go to where a visit is due. Its day, hour, map and what the player has. */
const go = async (patch, story) => {
  await p.evaluate(
    ([pt, st]) => {
      const g = window.__game.registry.get("state");
      g.story.played = st.played;
      g.story.guides = { farmDay: 0 };
      g.story.day = 0;
      g.pet.arrived = true;
      window.farmState({ weather: "sunny", minutes: 370, ...pt });
    },
    [patch, story],
  );
  try {
    await until("heart-event");
    return true;
  } catch {
    return false;
  }
};
const visit = async (name, patch, played, gift) => {
  const had = gift ? await count(gift) : 0;
  if (!(await go(patch, { played }))) return finding(`${name}: no scene began`);
  const from = Date.now();
  let last = "";
  let n = 0;
  while ((await isOn("heart-event")) && Date.now() - from < 90000) {
    const now = await line();
    if (now && now !== last) {
      last = now;
      await sleepMs(2600);
      await shot(`${name}-${++n}`);
      for (let i = 0; i < 4 && (await line()) === now; i++) {
        await p.keyboard.press("Enter");
        await sleepMs(80);
      }
      // The gift is held up for a moment after its line.
      const held = await p.evaluate(() =>
        [...window.__game.scene.getScene("heart-event").props.values()].some(
          (q) => q.by?.who === "player",
        ),
      );
      if (held) await shot(`${name}-gift`);
    }
    await sleepMs(120);
  }
  log(name, n, "lines,", Math.round((Date.now() - from) / 1000), "s");
  await sleepMs(600);
  await shot(`${name}-after`);
  if (gift && (await count(gift)) <= had) finding(`${name}: no ${gift} given`);
};
try {
  for (const farm of ["Standard", "Woodland"]) {
    await begin(farm);
    const home = { map: "farm", entry: "from_house" };
    const a = "guide-alder";
    const r = "guide-rushie";
    await visit(`${farm}-alder`, { day: 2, ...home }, [], "potato-seed");
    await visit(`${farm}-rushie`, { day: 6, ...home }, [a], "reed-pole");
    await visit(`${farm}-tilda`, { day: 12, ...home }, [a, r], "wood");
    if (farm === "Woodland") continue;
    // The rod is owned now: Rushie brings bread.
    await visit("rod-rushie", { day: 14, ...home }, [a], "bread");
    const noon = { minutes: 600, entry: "door" };
    await visit("maren", { day: 6, map: "mine", ...noon }, []);
    await visit("cuthbert", { day: 6, map: "hall", ...noon }, []);
    const had = await count("potato-seed");
    await go({ day: 2, ...home }, { played: [] });
    await sleepMs(400);
    await p.keyboard.press("Escape");
    await sleepMs(900);
    if (await isOn("heart-event")) finding("one press did not skip the visit");
    if ((await count("potato-seed")) !== had + 4)
      finding("a skipped visit gave no gift");
    await shot("skipped");
  }
  log("errors", JSON.stringify(errs));
} finally {
  await p.context().browser().close();
}
