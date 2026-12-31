// The drawn portraits in their boxes (note 15, decision 1): the shop and the smithy (144 units), a line of talk (80),
// a question (112), the Social list (40, met and unmet) and a person's page (120).
//   [TALK=pim,toby] STILL=1 node scripts/playtest/portraits.mjs
// Ten people talk in one run, others each day (TALK picks them), so it stays under a minute.
// Picture: art-source/build/review/portraits-in-game.png (python3 with PIL). Exits 1 on a missing portrait or a page error.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { Bot, launch, sleepMs, waitHooks } from "./lib.mjs";

const OUT = "art-source/build/review/portraits-in-game.png";
fs.mkdirSync(path.dirname(OUT), { recursive: true });
const IDS = ["odette", "bramwell", "dunmar", "thalwen"];
// Everyone else, each with a line of talk to show.
const KEEPERS = {
  aurelle: "May I see your hands? Good.",
  dilly: "The goats think you got taller.",
  korvi: "If it's not on the shelf, it's not ready!",
  maren: "Count the steps you go down.",
  rosmarin: "My friend Badger says he's an owl.",
  rundahl: "A stranger is just a friend who hasn't had tea yet.",
  rushie: "Dry boots again? Ha!",
  tilda: "Measure twice, cut once.",
  dorrie: "Mind the flour.",
  fitch: "I shall have to think about it.",
  alder: "Give it a week. Plants do.",
  hattie: "In you come, sit, sit!",
  podge: "Too much salt?",
  pim: "Bet you can't catch me.",
  rufus: "So there I was, up the ladder!",
  wren: "There's a beetle on your boot.",
  cuthbert: "It is all in the letter.",
  cordelia: "That sleeve wants taking in.",
  barnaby: "Has anyone seen my pencil?",
  linnet: "Can't stop, sorry!",
  thistle: "Hm? Oh. One more page.",
  hester: "I know what you did, dear.",
  walter: "I was not asleep.",
  toby: "Is it safe?",
  marl: "Rain later.",
  aldreth: "Parcel for you.",
};
IDS.push(...Object.keys(KEEPERS));
const NAMES = { aldreth: "Lane" };
// The people of the first list have a line too, so TALK can name them.
const LINES = {
  ...KEEPERS,
  odette: "Fresh seed came in this morning.",
  bramwell: "Mind the sparks.",
  dunmar: "Good timber takes its time.",
};
const others = Object.keys(KEEPERS);
const turn = (Math.floor(Date.now() / 864e5) * 10) % others.length;
const talkers =
  process.env.TALK?.split(",") ?? [...others, ...others].slice(turn, turn + 10);
// A talk with no line stops the game loop, and every screen after it stays blank.
const unknown = talkers.filter((id) => !LINES[id]);
if (unknown.length) throw new Error(`TALK: no line for ${unknown}`);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "portraits-"));
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 960, height: 540 }, deviceScaleFactor: 2 },
});
const shots = [];
const ev = (f, a) => p.evaluate(f, a);
const shot = async (name) => {
  await sleepMs(500);
  shots.push(path.join(tmp, `${name}.png`));
  await p.screenshot({ path: shots.at(-1) });
};
const shut = async (key) => {
  await ev((k) => {
    window.__game.scene.stop(k);
    window.__game.scene.resume("farm");
  }, key);
  await sleepMs(200);
};
try {
  await waitHooks(p);
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  await ev(() =>
    window.farmState({ day: 2, minutes: 720, weather: "sunny", map: "farm" }),
  );
  await sleepMs(1500);
  await bot.dismissModals();
  const missing = await ev(
    (ids) =>
      ids.filter((id) => !window.__game.textures.exists(`portrait-${id}`)),
    IDS,
  );
  check(missing.length === 0, `portraits loaded ${missing}`);
  // Everyone here is met but Thalwen, whose row shows the dark shape.
  await ev((ids) => {
    const g = window.__game.registry.get("state");
    for (const id of ids) if (id !== "thalwen") g.friendship.meet?.(id);
  }, IDS);
  for (const key of ["shop", "smithy"]) {
    await ev((k) => void window.__game.scene.getScene("farm").open(k), key);
    await sleepMs(500);
    check(await ev((k) => window.__game.scene.isActive(k), key), `${key} open`);
    await shot(key);
    await shut(key);
  }
  for (const [id, name, text] of [
    ["thalwen", "Thalwen", "Before I go, may I ask about cows?"],
    ...talkers.map((id) => [
      id,
      NAMES[id] ?? id[0].toUpperCase() + id.slice(1),
      LINES[id],
    ]),
  ]) {
    await ev(
      (d) => {
        window.__game.scene.getScene("farm").scene.launch("dialogue", d);
      },
      { name, text, portrait: id, notes: [] },
    );
    await sleepMs(1500);
    await shot(`talk-${id}`);
    await shut("dialogue");
  }
  await ev(async () => {
    const { ask } = await import("/src/scenes/ask.ts");
    const farm = window.__game.scene.getScene("farm");
    farm.scene.launch("menu", { tab: "social" });
    window.__ask = ask;
  });
  await sleepMs(1200);
  /** The list with a person's row at the top, or their page. */
  const social = (id, page) =>
    ev(
      ([who, open]) => {
        const s = window.__game.scene.getScene("social");
        const row = s.rows.find((r) => r.id === who);
        if (open) s.openDetail(window.__game.registry.get("state"), row);
        return s.rows.map((r) => r.id).join();
      },
      [id, page],
    );
  console.log("rows", await social("odette", false));
  await shot("social");
  await ev(() => window.__game.scene.getScene("social").scrollTo(1e6));
  await shot("social-end");
  await social("bramwell", true);
  await shot("page");
  await ev(() =>
    window.__ask(
      window.__game.scene.getScene("social"),
      { name: "Thalwen", portrait: "thalwen" },
      "Will you have a cup before I go?",
      [
        { text: "Yes", run() {} },
        { text: "No", run() {} },
      ],
    ),
  );
  await shot("ask");
} catch (e) {
  check(false, e.stack);
} finally {
  // A page error is often the cause of the failure above, so it is reported either way.
  check(errs.length === 0, `no page errors ${errs}`);
  await b.close();
}
execFileSync("python3", [
  "-c",
  `import sys
from PIL import Image
pics = [Image.open(f).convert("RGB") for f in sys.argv[2:]]
w, h = pics[0].size
out = Image.new("RGB", (w * 2, h * ((len(pics) + 1) // 2)))
for n, im in enumerate(pics):
    out.paste(im, (n % 2 * w, n // 2 * h))
out.save(sys.argv[1])`,
  OUT,
  ...shots,
]);
fs.rmSync(tmp, { recursive: true });
console.log(OUT);
process.exit(bad ? 1 : 0);
