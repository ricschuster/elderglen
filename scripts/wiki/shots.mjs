// Wiki pictures, part two (note 100): whole-map views of the places, one sprite per person and
// the growth stages of each crop, written under docs/wiki/img/{places,people,crops}/.
// Needs `npm run dev` (set BASE_URL if it is not on port 5173). Run by hand when the art or the
// maps change, then `npm run wiki` and commit the PNGs. Not a gate. `npm run wiki:images` does
// the item pictures.
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { launch, log, sleepMs } from "../playtest/lib.mjs";

const root = fileURLToPath(new URL("../../", import.meta.url));
const read = (p) => JSON.parse(fs.readFileSync(`${root}${p}`, "utf8"));
const out = `${root}docs/wiki/img`;
for (const d of ["places", "people", "crops", "rooms"]) {
  fs.rmSync(`${out}/${d}`, { recursive: true, force: true });
  fs.mkdirSync(`${out}/${d}`, { recursive: true });
}
const places = Object.keys(read("docs/wiki-text/places.json"));
const people = read("src/content/villagers.json").villagers.map((v) => v.id);
const crops = read("src/content/crops.json").map((c) => c.id);

const entryOf = (map) => {
  const m = read(`src/content/maps/${map}.json`);
  for (const l of m.layers)
    for (const o of l.objects ?? [])
      if (o.class === "entry")
        return { entry: o.name, w: m.width, h: m.height };
};

const { b, p } = await launch({
  fresh: true,
  context: { viewport: { width: 1000, height: 800 } },
});
for (let i = 0; i < 40; i++) {
  const ok = await p.evaluate(() =>
    window.__game?.scene.getScenes(true).some((s) => s.scene.key === "farm"),
  );
  if (ok) break;
  await p.keyboard.press("Enter");
  await sleepMs(300);
}

// People and crops: read the painted textures straight out of the game.
const sprites = await p.evaluate(
  async ({ people, crops }) => {
    const { villagerKey } = await import("/src/scenes/art-people.ts");
    const { ALL_CROPS } = await import("/src/core/crops.ts");
    const { BODY_W, BODY_H } = await import("/src/scenes/art-body.ts");
    const tm = window.__game.textures;
    const png = (imgs) => {
      const c = document.createElement("canvas");
      // Each picture keeps its own size (people and tall crops are 16 by 32), feet level.
      c.width = imgs.reduce((n, im) => n + im.width, 0);
      c.height = Math.max(...imgs.map((im) => im.height));
      const g = c.getContext("2d");
      let x = 0;
      for (const im of imgs) {
        g.drawImage(im, x, c.height - im.height);
        x += im.width;
      }
      return c.toDataURL("image/png");
    };
    const src = (k) => (tm.exists(k) ? tm.get(k).getSourceImage() : null);
    const result = { people: {}, crops: {} };
    // Each sheet's first frame (standing, facing the viewer), all cut to one height so they
    // line up: the empty rows above the tallest head are left out.
    const frames = [];
    let top = BODY_H;
    for (const id of people) {
      const im = src(villagerKey(id));
      if (!im) continue;
      const c = document.createElement("canvas");
      c.width = BODY_W;
      c.height = BODY_H;
      const g = c.getContext("2d");
      g.drawImage(im, 0, 0);
      const data = g.getImageData(0, 0, BODY_W, BODY_H).data;
      const first = data.findIndex((v, i) => i % 4 === 3 && v > 0);
      if (first >= 0) top = Math.min(top, Math.floor(first / 4 / BODY_W));
      frames.push([id, c]);
    }
    for (const [id, c] of frames) {
      const cut = document.createElement("canvas");
      cut.width = BODY_W;
      cut.height = BODY_H - top;
      cut.getContext("2d").drawImage(c, 0, -top);
      result.people[id] = cut.toDataURL("image/png");
    }
    for (const id of crops) {
      const stages = ALL_CROPS.find((c) => c.id === id)?.stages;
      if (tm.exists(`crop-${id}-ripe`) && stages) {
        // Own pictures (note 123): sown, each growth stage, ripe; cells are 16 by 32.
        const keys = [
          "crop-sown",
          ...Array.from({ length: stages }, (_, k) => `crop-${id}-g${k + 1}`),
          `crop-${id}-ripe`,
        ];
        const c = document.createElement("canvas");
        c.width = 16 * keys.length;
        c.height = 32;
        const g = c.getContext("2d");
        keys.forEach((k, i) => g.drawImage(src(k), 16 * i, 0));
        result.crops[id] = c.toDataURL("image/png");
      }
    }
    return result;
  },
  { people, crops },
);
const save = (path, url) =>
  fs.writeFileSync(path, Buffer.from(url.split(",")[1], "base64"));
for (const [id, u] of Object.entries(sprites.people))
  save(`${out}/people/${id}.png`, u);
for (const [id, u] of Object.entries(sprites.crops))
  save(`${out}/crops/${id}.png`, u);
log(
  `sprites: ${Object.keys(sprites.people).length} people, ${Object.keys(sprites.crops).length} crops`,
);

// Places: the whole map at the game's own pixel size, with the HUD and the player hidden.
for (const id of places) {
  const at = entryOf(id);
  if (!at) {
    log(`${id}: no entry, skipped`);
    continue;
  }
  const W = at.w * 16;
  const H = at.h * 16;
  await p.setViewportSize({ width: W, height: H });
  await sleepMs(300);
  await p.evaluate(
    async ({ id, entry }) => {
      const g = window.__game;
      g.scene.getScene("farm").scene.restart({ map: id, entry });
      await new Promise((r) => setTimeout(r, 1500));
      const f = g.scene.getScene("farm");
      f.uiCamera.setVisible(false);
      f.player.setVisible(false);
      // Hide the map labels, the zone tints and the tile cursor: only the ground and objects stay.
      for (const o of f.children.list)
        if (
          o.type === "Text" ||
          o.type === "Rectangle" ||
          o.type === "Graphics"
        )
          o.setVisible(false);
      const cam = f.cameras.main;
      cam.stopFollow();
      cam.removeBounds?.();
      cam.setZoom(1);
      cam.centerOn((cam.width / 2) | 0, (cam.height / 2) | 0);
    },
    { id, entry: at.entry },
  );
  await sleepMs(600);
  await p.screenshot({ path: `${out}/places/${id}.png` });
  log(`${id}: ${W}x${H}`);
}
// Hall rooms: the whole hall, then a close-up of each room's counter (its service point).
{
  const m = read("src/content/maps/hall.json");
  const W = m.width * 16;
  const H = m.height * 16;
  const entry = entryOf("hall").entry;
  await p.setViewportSize({ width: W, height: H });
  await sleepMs(300);
  await p.evaluate(
    async ({ entry }) => {
      const g = window.__game;
      g.scene.getScene("farm").scene.restart({ map: "hall", entry });
      await new Promise((r) => setTimeout(r, 1500));
      const f = g.scene.getScene("farm");
      f.uiCamera.setVisible(false);
      f.player.setVisible(false);
      for (const o of f.children.list)
        if (
          o.type === "Text" ||
          o.type === "Rectangle" ||
          o.type === "Graphics"
        )
          o.setVisible(false);
      const cam = f.cameras.main;
      cam.stopFollow();
      cam.removeBounds?.();
      cam.setZoom(1);
      cam.centerOn((cam.width / 2) | 0, (cam.height / 2) | 0);
    },
    { entry },
  );
  await sleepMs(600);
  await p.screenshot({ path: `${out}/rooms/hall.png` });
  const rooms = read("src/content/rooms.json").map((r) => r.id);
  const CW = 192;
  const CH = 128;
  for (const o of m.layers.flatMap((l) => l.objects ?? [])) {
    if (o.class !== "service" || !rooms.includes(o.name)) continue;
    const x = Math.max(0, Math.min(W - CW, Math.round(o.x - CW / 2)));
    const y = Math.max(0, Math.min(H - CH, Math.round(o.y - CH / 2)));
    await p.screenshot({
      path: `${out}/rooms/${o.name}.png`,
      clip: { x, y, width: CW, height: CH },
    });
    log(`room ${o.name}`);
  }
}
await b.close();
