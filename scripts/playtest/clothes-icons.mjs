// A look at hats and clothes as backpack items (note 169): in the backpack, in a chest and, once lost, on
// Cordelia's hat page, where one is bought back.
//   node scripts/playtest/clothes-icons.mjs
// Writes playtest-out/shots/clothes-icons.png. Exits 1 on a failed check or a page error.
import { launch, OUT, sleepMs } from "./lib.mjs";
import { touchKit } from "./visual-lib.mjs";

let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 960, height: 540 } },
});
try {
  const kit = await touchKit(p, check);
  const { ev, open } = kit;
  await ev(() => {
    const g = window.__game.registry.get("state");
    g.money = 5000;
    g.inventory.grow(36);
    const items = [
      "hat:straw-boater",
      "hat:wool-beret#210.700.800",
      "shirt:plain-shirt",
      "shirt:plain-shirt#0.800.800",
      "pants:" + "river-breeches",
      "pants:" + "river-breeches" + "#120.700.700",
    ];
    for (const id of items) g.inventory.add(id, 1);
    g.chests.load([
      ...g.chests.save(),
      {
        map: "farm",
        x: 40,
        y: 20,
        id: "big-chest",
        slots: items.map((id) => ({ id, count: 1 })),
      },
    ]);
    g.wardrobe.note("hat:feathered-cap");
  });
  const shots = [];
  const shot = async () => shots.push(await p.screenshot());
  await open("pack");
  await shot();
  await open("chest", { mapId: "farm", x: 40, y: 20 });
  await shot();
  await open("achievements");
  // The lost hats come after the badges.
  await ev(() => {
    const s = window.__game.scene.getScene("achievements");
    s.grid.cursor = s.shown.length;
    s.grid.draw();
  });
  await sleepMs(500);
  await shot();
  await p.keyboard.press("Enter");
  await sleepMs(600);
  check(
    await ev(
      () =>
        window.__game.registry
          .get("state")
          .inventory.count("hat:feathered-cap") === 1,
    ),
    "Enter on a lost hat buys it",
  );
  await p.setViewportSize({ width: 960, height: 1620 });
  await p.setContent(
    `<body style="margin:0">${shots
      .map(
        (s) =>
          `<img style="display:block;width:960px" src="data:image/png;base64,${s.toString("base64")}">`,
      )
      .join("")}</body>`,
  );
  await p.screenshot({ path: `${OUT}/shots/clothes-icons.png` });
} finally {
  await b.close();
}
if (errs.length) console.log("page errors:", errs.slice(0, 5));
process.exit(bad || errs.length ? 1 : 0);
