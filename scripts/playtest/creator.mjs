// The new game screen (note 150): the pet turns left, each body brings its own hair until one is picked, the
// Hairstyle and Hints rows by mouse and keyboard, and the style is in the saved farm and on the farmer.
//   BASE_URL=http://localhost:5182/ node scripts/playtest/creator.mjs
// Pictures: art-source/build/review/creator.png and creator-left.png; villagers in cast-after.png.
import fs from "node:fs";
import {
  clickText,
  finding,
  findings,
  GAME_URL,
  launch,
  log,
  sleepMs,
  waitTitle,
} from "./lib.mjs";

const REVIEW = new URL("../../art-source/build/review/", import.meta.url)
  .pathname;
fs.mkdirSync(REVIEW, { recursive: true });
const { b, p, errs } = await launch({
  context: { viewport: { width: 1120, height: 630 } },
});
const check = (name, ok, got = "") =>
  ok ? log(name, "ok", got) : finding(`${name}: ${got}`);
const until = (key) =>
  p.waitForFunction((k) => window.__game.scene.isActive(k), key, {
    timeout: 90000,
  });
const now = () =>
  p.evaluate(() => {
    const s = window.__game.scene.getScene("creator");
    const own = JSON.parse(localStorage.getItem("elderglen-settings") ?? "{}");
    return {
      body: s.look.body,
      style: s.look.hairStyle,
      pet: s.pet.frame.name,
      flip: s.pet.flipX,
      dir: s.dir,
      focus: s.focus,
      hints: own.hints,
      rows: s.rows.length,
    };
  });
const turnTo = (dir) =>
  p.evaluate((d) => {
    const s = window.__game.scene.getScene("creator");
    while (s.dir !== d) s.turn();
  }, dir);
const say = async (label) => {
  await clickText(p, label);
  await sleepMs(250);
};
try {
  await p.goto(GAME_URL);
  await waitTitle(p);
  await clickText(p, "New game");
  await until("creator");
  await sleepMs(500);
  await p.keyboard.type("Wren");
  await p.keyboard.press("ArrowDown");
  await p.keyboard.type("Alderbrook");
  let s = await now();
  check("Male starts short", s.style === "short", s.style);
  await say("Female");
  s = await now();
  check("Female brings long hair", s.style === "shoulder", s.style);
  await say("Male");
  check("Male brings it back", (await now()).style === "short");
  await say("Female");
  await turnTo(0);
  await sleepMs(300);
  await p.screenshot({ path: `${REVIEW}creator.png` });
  await turnTo(3);
  s = await now();
  check("the pet faces left", s.pet === "right-0" && s.flip, JSON.stringify(s));
  await p.screenshot({ path: `${REVIEW}creator-left.png` });
  await turnTo(1);
  check("and right again", !(await now()).flip);
  await say(">");
  check("next style", (await now()).style === "long", (await now()).style);
  await say("<");
  await say("<");
  check("previous style", (await now()).style === "swept");
  await p.keyboard.press("ArrowLeft");
  check("a key steps it", (await now()).style === "bob-fringe");
  await say("Male");
  check("a picked style stays", (await now()).style === "bob-fringe");
  await say("Female");
  await say("On");
  check("Hints on is kept", (await now()).hints === true);
  await p.keyboard.press("ArrowLeft");
  check("Hints off by key", (await now()).hints === false);
  const seen = new Set();
  for (let i = 0; i < 19; i++) {
    await p.keyboard.press("ArrowDown");
    seen.add((await now()).focus);
  }
  check("the keys reach every row and button", seen.size === 19, seen.size);
  await say("OK");
  await until("intro");
  await sleepMs(3000);
  const g = await p.evaluate(() => {
    const st = window.__game.registry.get("state");
    const c = document.createElement("canvas");
    const keys = window.__game.textures
      .getTextureKeys()
      .filter((k) => /^villager-/.test(k));
    c.width = 12 * 72;
    c.height = Math.ceil(keys.length / 12) * 150;
    const x = c.getContext("2d");
    x.imageSmoothingEnabled = false;
    x.fillStyle = "#4e8f46";
    x.fillRect(0, 0, c.width, c.height);
    keys.forEach((k, i) => {
      const img = window.__game.textures.get(k).getSourceImage();
      const at = [(i % 12) * 72 + 4, Math.floor(i / 12) * 150];
      x.drawImage(img, 0, 0, 16, 36, at[0], at[1] + 4, 64, 144);
    });
    return { style: st.look.hairStyle, cast: c.toDataURL(), n: keys.length };
  });
  check("the farm has the style", g.style === "bob-fringe", g.style);
  fs.writeFileSync(
    `${REVIEW}cast-after.png`,
    Buffer.from(g.cast.split(",")[1], "base64"),
  );
  log("villagers drawn", g.n);
} catch (e) {
  finding(`crashed: ${e.message}`);
} finally {
  await b.close();
}
if (errs.length) finding(`page errors: ${errs.join(" | ")}`);
log(findings.length ? `FINDINGS: ${findings.length}` : "FINDINGS: none");
process.exit(findings.length ? 1 : 0);
