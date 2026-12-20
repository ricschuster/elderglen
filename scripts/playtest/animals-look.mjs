// The farm animals in game (note 140 A4a): the coop and the barn, by day and at night, with the
// player beside the animals. Fills each building with a mixed herd through the game state.
//   node scripts/playtest/animals-look.mjs <out dir>
// Writes <building>-<day|night>.png (a crop of the building room, 4x) and prints one JSON line each.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2] ?? "playtest-out";
const HERDS = {
  coop: {
    entry: "door",
    herd: [
      ["chicken", 0, 9],
      ["chicken", 1, 9],
      ["chicken", 0, 0],
      ["duck", 0, 9],
      ["duck", 0, 1],
      ["rabbit", 0, 9],
      ["rabbit", 0, 1],
      ["chicken", 1, 1],
    ],
  },
  barn: {
    entry: "door",
    herd: [
      ["cow", 0, 9],
      ["cow", 1, 9],
      ["cow", 1, 1],
      ["goat", 0, 9],
      ["sheep", 0, 9],
      ["sheep", 0, 9, true],
      ["sheep", 0, 1],
      ["pig", 0, 9],
      ["pig", 0, 1],
      ["goat", 0, 1],
      ["cow", 0, 1],
      ["pig", 0, 9],
    ],
  },
};
const { p } = await launch({
  fresh: true,
  context: { viewport: { width: 1600, height: 1000 } },
});
for (let i = 0; i < 40; i++) {
  if (
    await p.evaluate(() =>
      window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
    )
  )
    break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}
await sleepMs(800);

for (const [building, { entry, herd }] of Object.entries(HERDS)) {
  for (const [when, minutes] of [
    ["day", 600],
    ["night", 1320],
  ]) {
    await p.evaluate(
      ({ building, entry, minutes }) => {
        window.__game.registry.set(
          "worldZoom",
          building === "coop" ? 300 : 130,
        );
        window.farmState({ map: building, entry, minutes });
      },
      { building, entry, minutes },
    );
    await sleepMs(2500);
    const info = await p.evaluate(
      ({ building, herd }) => {
        const s = window.__game.scene.getScene("farm");
        const a = s.state.animals;
        a.tier = 3;
        a.barnTier = 3;
        a.animals = herd.map(([species, coat, age, shorn], i) => ({
          id: i + 1,
          species,
          name: `A${i}`,
          age,
          friendship: 0,
          mood: 100,
          fed: true,
          petted: false,
          outside: false,
          coat,
          fresh: false,
          lay: 0,
          grazed: false,
          shorn: shorn ? true : undefined,
        }));
        // One animal is out on the grass and must not be drawn inside.
        a.animals[a.animals.length - 1].outside = true;
        s.render();
        const imgs = s.animalImages.filter(
          (o) => o.type === "Image" && o.texture.key.startsWith("animal-"),
        );
        const first = imgs[0];
        s.pos = { x: (first.x - 8) / 1, y: first.y + 14 };
        const cam = s.cameras.main;
        cam.stopFollow();
        cam.centerOn(
          imgs.reduce((t, o) => t + o.x, 0) / imgs.length,
          imgs.reduce((t, o) => t + o.y, 0) / imgs.length,
        );
        return {
          drawn: imgs.length,
          expected: herd.length - 1,
          keys: [
            ...new Set(imgs.map((o) => o.texture.key + ":" + o.frame.name)),
          ],
        };
      },
      { building, herd },
    );
    await sleepMs(700);
    await p.screenshot({ path: `${out}/${building}-${when}.png` });
    console.log(JSON.stringify({ building, when, ...info }));
  }
}
process.exit(0);
