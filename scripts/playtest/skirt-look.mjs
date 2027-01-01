// A look at skirts (note 170): a farmer from an old save on each body that had a skirt, before (the shared cut the
// villagers still use) and after (the skirt as a piece), compared pixel by pixel in every walk step, then each skirt
// on a man and a woman, and a farmer with the skirt off. Needs the dev server.
//   node scripts/playtest/skirt-look.mjs
// Writes playtest-out/shots/skirts-in-game.png. Exits 1 on a failed check or a page error.
import { launch, OUT, sleepMs } from "./lib.mjs";
import { touchKit } from "./visual-lib.mjs";

let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};
const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1060, height: 800 } },
});
try {
  const { ev, closeAll } = await touchKit(p, check);
  await closeAll();
  const draw = () =>
    ev(async () => {
      const art = await import("/src/scenes/art.ts");
      const { paintBody } = await import("/src/scenes/art-body.ts");
      const L = await import("/src/core/look.ts");
      const S = await import("/src/core/save.ts");
      const { PANTS } = await import("/src/core/clothes.ts");
      const game = window.__game;
      if (game.scene.isActive("farm")) game.scene.pause("farm");
      game.scene.stop("skirt-look");
      game.scene.remove("skirt-look");
      const off = {};
      const create = function () {
        this.add.rectangle(0, 0, 1060, 800, 0x6c944e).setOrigin(0);
        const put = (key, x, y, dirs = ["down", "right", "up", "left"]) =>
          dirs.forEach((d, i) =>
            this.add
              .image(x + i * 58, y, key, `${d}-${i % 2}`)
              .setOrigin(0.5, 34 / 36)
              .setScale(3),
          );
        const text = (x, y, t) =>
          this.add.text(x, y, t, { fontSize: "13px", color: "#fff" });
        const px = (key) => {
          const s = this.textures.get(key).getSourceImage();
          return s.getContext("2d").getImageData(0, 0, s.width, s.height).data;
        };
        ["human-f", "elf-f", "wizard-f", "halfling-f", "dwarf-f"].forEach(
          (body, n) => {
            const look = {
              ...L.DEFAULT_LOOK,
              body,
              hairStyle: "short",
              shirt: "#a8486c",
              pants: "#3c5a80",
            };
            const raw = JSON.parse(
              S.serialize(S.newGame(undefined, "shared", look)),
            );
            raw.version = 4;
            raw.wardrobe = {};
            const g = S.deserialize(JSON.stringify(raw));
            const y = 125 + n * 118;
            paintBody(
              this,
              `b-${body}`,
              body,
              art.personLookOf(g.look),
              "short",
            );
            const now = L.dressedLook(g.look, g.wardrobe);
            art.paintFigure(this, `a-${body}`, now);
            art.paintFigure(this, `o-${body}`, g.look);
            put(`b-${body}`, 40, y);
            put(`a-${body}`, 290, y);
            put(`o-${body}`, 540, y, ["down", "right"]);
            const [m, k] = [px(`b-${body}`), px(`a-${body}`)];
            let most = 0;
            for (let i = 0; i < m.length; i++)
              most = Math.max(most, Math.abs(m[i] - k[i]));
            off[body] = most;
          },
        );
        text(40, 4, "before");
        text(290, 4, "after: old save loaded");
        text(540, 4, "skirt off");
        PANTS.filter((s) => s.skirt).forEach((s, n) => {
          const y = 125 + n * 118;
          text(680, y - 118, s.name);
          ["human-m", "human-f"].forEach((body, i) => {
            const key = `s-${s.id}-${body}`;
            const base = { ...L.DEFAULT_LOOK, body };
            art.paintFigure(this, key, L.tryOn(base, "pants", s.id, s.color));
            put(key, 690 + i * 180, y, ["down", "right", "up"]);
          });
        });
      };
      game.scene.add("skirt-look", { create }, true);
      return off;
    });
  await draw();
  await sleepMs(2500);
  const off = await draw();
  await sleepMs(500);
  for (const [body, d] of Object.entries(off))
    check(d <= 3, `${body}: old and new differ by at most 3 of 255 (${d})`);
  await p.screenshot({ path: `${OUT}/shots/skirts-in-game.png` });
} finally {
  await b.close();
}
if (errs.length) console.log("page errors:", errs.slice(0, 5));
process.exit(bad || errs.length ? 1 : 0);
