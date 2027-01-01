// A look at hats, shirts and trousers with a picture of their own (note 170), drawn by the game's own
// painters: each piece on three bodies from the front, side, back and left, the Pack with a dyed shared
// hat and with a dyed one of its own, and a tool swing in a vest. Needs the dev server.
//   node scripts/playtest/wear-look.mjs
// Writes playtest-out/shots/clothes-in-game.png. Exits 1 on a failed check or a page error.
import { launch, OUT, sleepMs } from "./lib.mjs";
import { touchKit } from "./visual-lib.mjs";

let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const PAGES = [
  ["hat:wide-leather-hat", "hat:tailored-tricorn", "hat:jesters-cap"],
  ["hat:lantern-hood", "shirt:stripe-shirt", "shirt:rose-vest"],
  ["pants:cream-breeches", "hat:jesters-cap#200.600.700", "pants:plain-skirt"],
];

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 960, height: 540 } },
});
try {
  const { ev, open, closeAll } = await touchKit(p, check);
  const shots = [];
  const shot = async (clip) => shots.push(await p.screenshot({ clip }));
  await closeAll();
  for (const [n, page] of PAGES.entries()) {
    await ev(
      async ([n, page]) => {
        const art = await import("/src/scenes/art.ts");
        const { wornHat } = await import("/src/scenes/art-hats.ts");
        const { DEFAULT_LOOK, tintHex, tryOn } =
          await import("/src/core/look.ts");
        const { wearDef, wearParts } = await import("/src/core/hats.ts");
        const bodies = [
          ["human-f", "long"],
          ["elf-m", "short"],
          ["dwarf-f", "braids-two"],
        ];
        const game = window.__game;
        if (n === 0) game.scene.getScene("farm").scene.pause();
        game.scene.stop("wear-look" + (n - 1));
        const create = function () {
          this.add.rectangle(0, 0, 960, 540, 0x6c944e).setOrigin(0);
          page.forEach((item, row) => {
            const [kind, id] = item.split(/[:#]/);
            const tint = wearParts(item)?.tint;
            const colour = tint
              ? tintHex(tint)
              : (wearDef(kind, id)?.color ?? "#3f7f6a");
            bodies.forEach(([body, hairStyle], i) => {
              let look = { ...DEFAULT_LOOK, body, hairStyle };
              if (kind !== "hat") look = tryOn(look, kind, id, colour);
              const key = `look-${item}-${body}`;
              art.paintFigure(this, key, look, kind === "hat" ? id : false);
              ["down", "right", "up", "left"].forEach((dir, d) => {
                const x = 46 + (i * 4 + d) * 78;
                const y = 168 + row * 175;
                const f = d; // a different walk step in each view
                this.add
                  .image(x, y, key, `${dir}-${f}`)
                  .setOrigin(0.5, 34 / 36)
                  .setScale(3.5);
                if (kind !== "hat") return;
                const h = wornHat(this, id, colour, body, dir, f);
                this.add
                  .image(x, y, h.key, "__BASE")
                  .setOrigin(0.5, 34 / 36)
                  .setScale(3.5)
                  .setFlipX(h.flip)
                  .setTint(h.tint);
              });
            });
          });
        };
        game.scene.add("wear-look" + n, { create }, true);
      },
      [n, page],
    );
    await sleepMs(1500);
    await shot();
  }
  await ev(
    (n) => void window.__game.scene.stop("wear-look" + n),
    PAGES.length - 1,
  );

  const wear = (items, body) =>
    ev(
      ([items, body]) => {
        const g = window.__game.registry.get("state");
        g.look.body = body;
        for (const i of items) g.wardrobe.setWorn(i.split(":")[0], i);
      },
      [items, body],
    );
  await ev(() => void window.__game.scene.getScene("farm").scene.resume());
  for (const items of [
    ["hat:straw-boater#210.500.800", "shirt:rose-vest"],
    ["hat:jesters-cap#210.500.800", "pants:cream-breeches#120.500.600"],
  ]) {
    await wear(items, items[0].includes("jester") ? "elf-f" : "human-m");
    await open("pack");
    await shot({ x: 30, y: 270, width: 480, height: 200 });
  }
  await closeAll();
  // The swing: the vest's own sleeves come off with the working arms.
  for (const facing of ["down", "right", "up", "left"])
    for (const at of [90, 250]) {
      const r = await ev(
        ([facing, at]) => {
          const f = window.__game.scene.getScene("farm");
          if (f.scene.isActive()) f.scene.pause();
          f.cameras.main.resetFX();
          f.facing = facing;
          f.bodyName = `${facing}-0`;
          f.player.setTexture("player-body", `${facing}-0`);
          f.drawHat();
          f.toolSwing.start("chop", "icon-hoe", facing);
          f.toolSwing.now.ms = at;
          f.toolSwing.update(0, true, false, 0);
          const cam = f.cameras.main;
          return {
            tex: f.player.texture.key,
            x: (f.player.x - cam.worldView.x - 26) * cam.zoom,
            y: (f.player.y - cam.worldView.y - 52) * cam.zoom,
            zoom: cam.zoom,
          };
        },
        [facing, at],
      );
      await sleepMs(150);
      check(r.tex.startsWith("swing:"), `a swing facing ${facing} is drawn`);
      await shot({ x: r.x, y: r.y, width: 52 * r.zoom, height: 64 * r.zoom });
    }
  const html = shots
    .map(
      (s, i) =>
        `<img style="zoom:${i > 4 ? 0.7 : 1};display:${i < 3 ? "block" : "inline-block"}" src="data:image/png;base64,${s.toString("base64")}">`,
    )
    .join("");
  await p.setViewportSize({ width: 960, height: 3 * 540 + 420 });
  await p.setContent(
    `<body style="margin:0;line-height:0;background:#222">${html}</body>`,
  );
  await p.screenshot({ path: `${OUT}/shots/clothes-in-game.png` });
} finally {
  await b.close();
}
if (errs.length) console.log("page errors:", errs.slice(0, 5));
process.exit(bad || errs.length ? 1 : 0);
