// Every hat in the running game (note 170): on all ten bodies, in every direction, walk step and hairstyle, measured
// on the pictures the game's own painters make, then worn for real: the Pack, the dresser, a save and a reload, tool
// swings, fishing, sitting, bed, riding and another player. Needs the dev server.
//   BASE_URL=http://localhost:5191/ node scripts/playtest/hats-all.mjs
// Writes hats-in-game.png and hats-whole-head-in-game.png to art-source/build/review/ (REVIEW=<folder> for another
// place), hats-worn.png to playtest-out/shots/ and every measured fault to playtest-out/hats-all.json.
// Restart a dev server that runs in a git worktree after a change or a merge: it may serve the old files.
// FAIL is a fault of the code or a missing picture, and exits 1, as a page error does. LOOK is for the eye: eyes
// covered, hair or ears outside, bare scalp. Those lines do not fail the run.
import fs from "node:fs";
import {
  launch,
  OUT,
  sleepMs,
  waitHooks,
  waitTitle,
  clickText,
} from "./lib.mjs";
import { touchKit } from "./visual-lib.mjs";

const REVIEW =
  process.env.REVIEW ??
  new URL("../../art-source/build/review", import.meta.url).pathname;
fs.mkdirSync(REVIEW, { recursive: true });
const WHOLE_HEAD = [
  "fur-lined-hood",
  "mine-mouth-hood",
  "tailored-hood",
  "hen-mask",
  "lantern-hood",
  "linen-bonnet",
  "sun-bonnet",
  "skull-mask-hat",
  "icewarden-cap",
  "snowbound-hall-cap",
  "oilskin-hat",
];
const THREE = [
  "hat:mine-mouth-hood",
  "hat:wide-leather-hat#210.500.800",
  "hat:alder-ribbon",
];
let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};
const look = (list, what) =>
  console.log(list.length ? "LOOK" : "ok  ", `${what}: ${list.length}`);

const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 960, height: 540 }, hasTouch: true },
});
const warned = [];
p.on("console", (m) => {
  if (m.type() === "error" || m.text().startsWith("art:"))
    warned.push(m.text());
});

/** The measuring tools, put on the page as `window.lab`. */
async function makeLab() {
  const art = await import("/src/scenes/art.ts");
  const { wornHat, clothIconKey } = await import("/src/scenes/art-hats.ts");
  const { paintBody } = await import("/src/scenes/art-body.ts");
  const L = await import("/src/core/look.ts");
  const B = await import("/src/core/body.ts");
  const H = await import("/src/core/hats.ts");
  const { isGiftRibbon } = await import("/src/scenes/art-ribbons.ts");
  const HAIR = "#ff00ff";
  const hairTones = new Set(
    B.lookTones(HAIR, undefined).map((t) => parseInt(t.slice(1), 16)),
  );
  const tm = () => window.__game.textures;
  const grab = (src) => {
    const c = document.createElement("canvas");
    c.width = src.width;
    c.height = src.height;
    const x = c.getContext("2d", { willReadFrequently: true });
    x.drawImage(src, 0, 0);
    return x.getImageData(0, 0, c.width, c.height);
  };
  const colourAt = (im, x, y) => {
    const i = (y * im.width + x) * 4;
    return im.data[i + 3]
      ? (im.data[i] << 16) | (im.data[i + 1] << 8) | im.data[i + 2]
      : -1;
  };
  /** The pixels of a frame as a map from "x,y" in its untrimmed cell, mirrored when it is drawn so. */
  const pixelsOf = (key, name, flip) => {
    const f = tm().getFrame(key, name);
    const im = grab(f.source.image);
    const out = new Map();
    for (let y = 0; y < f.cutHeight; y++)
      for (let x = 0; x < f.cutWidth; x++) {
        const c = colourAt(im, f.cutX + x, f.cutY + y);
        if (c < 0) continue;
        const px = f.x + x;
        out.set(`${flip ? f.realWidth - 1 - px : px},${f.y + y}`, c);
      }
    return out;
  };
  const xy = (k) => k.split(",").map(Number);
  const box = (m) => {
    const r = { x0: 99, y0: 99, x1: -99, y1: -99 };
    for (const k of m.keys()) {
      const [x, y] = xy(k);
      r.x0 = Math.min(r.x0, x);
      r.x1 = Math.max(r.x1, x);
      r.y0 = Math.min(r.y0, y);
      r.y1 = Math.max(r.y1, y);
    }
    return r;
  };
  const hatCache = new Map();
  const hatPixels = (scene, id, colour, body, dir, frame) => {
    const h = wornHat(scene, id, colour, body, dir, frame);
    const k = `${h.key}/${h.flip}`;
    if (!hatCache.has(k))
      hatCache.set(k, { ...h, px: pixelsOf(h.key, "__BASE", h.flip) });
    return hatCache.get(k);
  };
  const headCache = new Map();
  /** A layer's own pixels, mirrored for left. */
  const layer = (body, name, dir, frame) => {
    const c = B.sheetCell({ dir, frame, name: "" }, name, body);
    const k = `${c.key}/${c.flip}`;
    if (!headCache.has(k))
      headCache.set(
        k,
        tm().exists(c.key) ? pixelsOf(c.key, "__BASE", c.flip) : new Map(),
      );
    return headCache.get(k);
  };
  const DIRS = ["down", "right", "up", "left"];
  /** All 16 cells of a painted figure. */
  const figure = (key) => {
    const im = grab(tm().get(key).getSourceImage());
    return (dir, frame) => {
      const m = new Map();
      const [ox, oy] = [frame * 16, DIRS.indexOf(dir) * 36];
      for (let y = 0; y < 36; y++)
        for (let x = 0; x < 16; x++) {
          const c = colourAt(im, ox + x, oy + y);
          if (c >= 0) m.set(`${x},${y}`, c);
        }
      return m;
    };
  };
  const lookFor = (body, hairStyle) => ({
    ...L.DEFAULT_LOOK,
    body,
    hairStyle,
    hair: HAIR,
  });
  /** Rows of the head below its top: down to the chin. */
  const HEAD_ROWS = 10;
  /** Does a hat meet the figure, with no row of air between. Both are pixel maps in one space. */
  const sits = (fig, hat) => {
    let touch = 0;
    const cols = new Map();
    const top = box(fig).y0;
    for (const k of hat.keys()) {
      const [x, y] = xy(k);
      if (fig.has(k)) touch++;
      cols.set(x, Math.max(cols.get(x) ?? -99, y));
    }
    let air = 0;
    for (const [x, y] of cols) {
      let n = 0;
      let yy = y + 1;
      while (yy < top + HEAD_ROWS && !fig.has(`${x},${yy}`)) (n++, yy++);
      if (yy < top + HEAD_ROWS && n && x > 4 && x < 11) air++;
    }
    return { touch, air };
  };
  window.lab = {
    art,
    wornHat,
    clothIconKey,
    paintBody,
    L,
    B,
    H,
    isGiftRibbon,
    hairTones,
    pixelsOf,
    xy,
    box,
    hatPixels,
    layer,
    figure,
    lookFor,
    sits,
    grab,
    colourAt,
    DIRS,
    HEAD_ROWS,
    HAIR,
    fits: hatFits(),
  };
  function hatFits() {
    return fetch("/art/people/people-hats.json")
      .then((r) => r.text())
      .then((t) => JSON.parse(t).fit);
  }
  window.lab.fits = await window.lab.fits;
}

/** A page of figures with hats, and a check that the renderer shows the pixels that were measured. */
const sheet = (name, rows, cols, cellW, cellH, compare) =>
  p.evaluate(
    async ([name, rows, cols, cellW, cellH, compare]) => {
      const { art, L, wornHat, H } = window.lab;
      const game = window.__game;
      const S = 3;
      const spots = [];
      await new Promise((done) => {
        const create = function () {
          this.add.rectangle(0, 0, 4000, 4000, 0x6c944e).setOrigin(0);
          rows.forEach((r, n) => {
            const x0 = (n % cols) * cellW;
            const y0 = Math.floor(n / cols) * cellH;
            if (r.label)
              this.add.text(x0 + 4, y0 + 2, r.label, {
                fontSize: "13px",
                color: "#ffffff",
              });
            const key = `${name}-${n}`;
            art.paintFigure(
              this,
              key,
              { ...L.DEFAULT_LOOK, body: r.body, hairStyle: r.hair },
              r.hat,
            );
            ["down", "right", "up"].forEach((dir, d) => {
              const x = x0 + 36 + d * 72;
              const y = y0 + cellH - 9;
              const h = wornHat(
                this,
                r.hat,
                H.hatById(r.hat).color,
                r.body,
                dir,
                0,
              );
              const put = (k, f) =>
                this.add
                  .image(x, y, k, f)
                  .setOrigin(0.5, 34 / 36)
                  .setScale(S);
              put(key, `${dir}-0`);
              put(h.key, "__BASE").setFlipX(h.flip).setTint(h.tint);
              spots.push({
                key,
                dir,
                hat: h,
                x: x - 24,
                y: y - 102,
                id: r.hat,
              });
            });
          });
          done();
        };
        game.scene.add(name, { create }, true);
      });
      window.lab.spots = compare ? spots : [];
    },
    [name, rows, cols, cellW, cellH, compare],
  );

try {
  await waitHooks(p);
  const kit = await touchKit(p, check);
  const { ev, open, tap, closeAll } = kit;
  await kit.toFarm();
  await ev(makeLab);
  const info = await ev(async () => {
    const { H, B, L } = window.lab;
    window.__game.scene.getScene("farm").scene.pause();
    return {
      hats: H.HATS.map((h) => h.id),
      bodies: [...B.BODY_IDS],
      styles: L.HAIR_STYLES.map((s) => s.id),
    };
  });
  check(info.hats.length === 88, `${info.hats.length} hats in hats.json`);

  // Every hairstyle's sheets, on every body, before anything is measured.
  const missing = await ev(async () => {
    const { B, L, art, lookFor } = window.lab;
    const farm = window.__game.scene.getScene("farm");
    const t = window.__game.textures;
    const want = [];
    for (const body of B.BODY_IDS)
      for (const { id } of L.HAIR_STYLES) {
        art.paintFigure(farm, `load-${body}-${id}`, lookFor(body, id));
        if (id !== "short") want.push(`people-${body}-hair-${id}-front-down-0`);
      }
    for (let i = 0; i < 240 && !want.every((k) => t.exists(k)); i++)
      await new Promise((r) => setTimeout(r, 250));
    return want.filter((k) => !t.exists(k));
  });
  check(missing.length === 0, `hairstyle sheets load ${missing.slice(0, 3)}`);

  const all = {
    shared: [],
    empty: [],
    off: [],
    headTop: [],
    eyes: [],
    hairOut: [],
    earOut: [],
    bald: [],
  };
  let cells = 0;
  let painted = 0;
  // QUICK=1 measures one body, to try the later parts.
  for (const body of process.env.QUICK ? ["human-m"] : info.bodies) {
    const r = await ev((body) => {
      const lab = window.lab;
      const { H, L, art, xy } = lab;
      const farm = window.__game.scene.getScene("farm");
      const out = {
        shared: [],
        empty: [],
        off: [],
        headTop: [],
        eyes: [],
        hairOut: [],
        earOut: [],
        bald: [],
      };
      let cells = 0;
      let painted = 0;
      const top = lab.fits.head_top[body];
      for (const dir of lab.DIRS)
        for (let f = 0; f < 4; f++) {
          const y = lab.box(lab.layer(body, "body", dir, f)).y0;
          if (y !== top + (f % 2))
            out.headTop.push(
              `${body} ${dir} ${f}: head row ${y}, hats at ${top + (f % 2)}`,
            );
        }
      const bare = new Map();
      for (const { id } of L.HAIR_STYLES) {
        art.paintFigure(farm, "lab-bare", lab.lookFor(body, id));
        const fig = lab.figure("lab-bare");
        for (const dir of lab.DIRS)
          for (let f = 0; f < 4; f++)
            bare.set(`${id}/${dir}/${f}`, fig(dir, f));
      }
      for (const { id, color } of H.HATS) {
        const ribbon = lab.isGiftRibbon(id);
        const tuck = lab.fits.tuck[id];
        const styles = ribbon ? [{ id: "short" }] : L.HAIR_STYLES;
        const bald = {};
        const hairOut = {};
        let eyes = 0;
        let eyesOf = 0;
        let ear = 0;
        for (const { id: style } of styles) {
          art.paintFigure(farm, "lab-hat", lab.lookFor(body, style), id);
          painted++;
          const fig = lab.figure("lab-hat");
          for (const dir of lab.DIRS)
            for (let f = 0; f < 4; f++) {
              const at = `${id} ${body} ${dir} ${f}`;
              const hat = lab.hatPixels(farm, id, color, body, dir, f);
              const on = fig(dir, f);
              if (style === "short") {
                cells++;
                const want = `worn-hat-${ribbon ? "parade-ribbon" : id}-`;
                if (!hat.key.startsWith(want) || !hat.key.includes(color))
                  out.shared.push(`${at}: ${hat.key}`);
                if (hat.px.size < 8)
                  out.empty.push(`${at}: ${hat.px.size} pixels`);
                const s = lab.sits(on, hat.px);
                if (!s.touch || s.air)
                  out.off.push(`${at}: touch ${s.touch}, air ${s.air}`);
                if (dir === "down" && f === 0) {
                  const eye = lab.layer(body, "eyes", dir, f);
                  eyesOf = eye.size;
                  for (const k of eye.keys()) if (hat.px.has(k)) eyes++;
                }
              }
              // The hat's left and right edge in each row, and its top in each column.
              const rows = new Map();
              const tops = new Map();
              let last = -99;
              for (const k of hat.px.keys()) {
                const [x, y] = xy(k);
                const r = rows.get(y) ?? [99, -99];
                rows.set(y, [Math.min(r[0], x), Math.max(r[1], x)]);
                tops.set(x, Math.min(tops.get(x) ?? 99, y));
                last = Math.max(last, y);
              }
              const brimless =
                lab.fits.brim[ribbon ? "parade-ribbon" : id] === 0;
              const before = bare.get(`${style}/${dir}/${f}`);
              const facing = dir === "down" || dir === "up";
              const inside = (x, y) => {
                const r = rows.get(y);
                if (!r) return false;
                const l = x > r[0];
                const g = x < r[1];
                return facing ? l && g : dir === "right" ? l : g;
              };
              for (const [k, c] of on) {
                if (hat.px.has(k)) continue;
                const [x, y] = xy(k);
                const hair = lab.hairTones.has(c);
                if (
                  hair &&
                  !brimless &&
                  !inside(x, y) &&
                  (tuck || y < (tops.get(x) ?? -99))
                )
                  (hairOut[style] ??= {})[`${dir} ${f}`] =
                    (hairOut[style][`${dir} ${f}`] ?? 0) + 1;
                // An ear beside a hood: head pixels out of its rows.
                if (
                  !hair &&
                  tuck &&
                  style === "short" &&
                  y >= top &&
                  y < top + 9 &&
                  !inside(x, y) &&
                  lab.layer(body, "body", dir, f).has(k) &&
                  y <= last &&
                  (facing ||
                    (rows.has(y) &&
                      (dir === "right"
                        ? x < rows.get(y)[0]
                        : x > rows.get(y)[1])))
                )
                  ear++;
                if (
                  !hair &&
                  (!tuck || y < top + 4) &&
                  lab.hairTones.has(before.get(k)) &&
                  lab.layer(body, "body", dir, f).has(k)
                )
                  bald[`${style} ${dir}`] =
                    (bald[`${style} ${dir}`] ?? 0) + 1 / 4;
              }
            }
        }
        if (eyes) out.eyes.push({ hat: id, body, covered: eyes, of: eyesOf });
        if (ear) out.earOut.push({ hat: id, body, px: ear });
        if (Object.keys(hairOut).length)
          out.hairOut.push({ hat: id, body, hairOut });
        if (Object.keys(bald).length) out.bald.push({ hat: id, body, bald });
      }
      return { out, cells, painted };
    }, body);
    for (const k in all) all[k].push(...r.out[k]);
    cells += r.cells;
    painted += r.painted;
    console.log(`     ${body} measured`);
  }
  const first = (l) => l.slice(0, 4).join("; ");
  check(
    all.shared.length === 0,
    `own picture in ${cells} cells ${first(all.shared)}`,
  );
  check(all.empty.length === 0, `no empty picture ${first(all.empty)}`);
  check(
    all.off.length === 0,
    `on the head, no air under it: ${all.off.length} off ${first(all.off)}`,
  );
  check(
    all.headTop.length === 0,
    `the head rows of hats.json are the drawn ones ${first(all.headTop)}`,
  );
  console.log(
    `     ${painted} figures painted, ${info.styles.length} hairstyles`,
  );
  const tell = (list, what, say) => {
    look(list, what);
    const by = {};
    for (const e of list) (by[e.hat] ??= []).push(say(e));
    for (const [hat, s] of Object.entries(by))
      console.log(`       ${hat}: ${s.join(", ")}`);
  };
  tell(
    all.eyes,
    "eye pixels covered from the front",
    (e) => `${e.body} ${e.covered}/${e.of}`,
  );
  tell(
    all.hairOut,
    "hair above or outside the hat",
    (e) => `${e.body} ${Object.keys(e.hairOut).length} styles`,
  );
  tell(all.earOut, "head outside a hood", (e) => `${e.body} ${e.px}`);
  const baldest = (e) => Object.entries(e.bald).sort((a, b) => b[1] - a[1])[0];
  tell(
    all.bald.filter(
      (e) => baldest(e)[1] >= (WHOLE_HEAD.includes(e.hat) ? 1 : 3),
    ),
    "skin where the hair was, 3 pixels or more, 1 on a whole-head hat",
    (e) => `${e.body} ${baldest(e).join(" ")}`,
  );
  fs.writeFileSync(`${OUT}/hats-all.json`, JSON.stringify(all, null, 1));

  // Bearded villagers under the hats that take the hair in.
  const beards = await ev(async () => {
    const lab = window.lab;
    const farm = window.__game.scene.getScene("farm");
    const { villagerLooks } = await import("/src/core/villager-look.ts");
    const out = [];
    let n = 0;
    for (const v of villagerLooks().filter((v) => v.extras?.facialHair?.length))
      for (const id of Object.keys(lab.fits.tuck)) {
        n++;
        const c = { ...v.colours, hair: lab.HAIR };
        lab.paintBody(
          farm,
          "lab-beard",
          v.body,
          c,
          v.hairStyle,
          undefined,
          { hat: id },
          v.extras,
        );
        const fig = lab.figure("lab-beard")("down", 0);
        const hat = lab.hatPixels(farm, id, "#886644", v.body, "down", 0).px;
        const b = lab.box(hat);
        const px = [...fig].filter(([k, t]) => {
          const [x, y] = lab.xy(k);
          return (
            lab.hairTones.has(t) &&
            !hat.has(k) &&
            (y < b.y0 || ((x < b.x0 || x > b.x1) && y <= b.y1))
          );
        }).length;
        if (px) out.push(`${v.id} ${id} ${px}`);
      }
    return { n, out };
  });
  check(
    beards.out.length === 0 && beards.n > 0,
    `${beards.n} bearded heads in hoods, no hair outside ${first(beards.out)}`,
  );

  // Dye and icons.
  const dye = await ev(async () => {
    const lab = window.lab;
    const farm = window.__game.scene.getScene("farm");
    const { hatPicture } = await import("/src/scenes/wear-art.ts");
    const { iconKey } = lab.art;
    const blue = { h: 210, s: 0.5, v: 0.8 };
    const colour = lab.L.tintHex(blue);
    const names = await (await fetch("/art/people/people-hats.json")).json();
    const ramp = new Set(names.tones.map((t) => parseInt(t.slice(1), 16)));
    const out = {
      same: [],
      trim: [],
      icon: [],
      iconDye: [],
      grid: [],
      plain: [],
    };
    const px = (key) => lab.pixelsOf(key, "__BASE", false);
    for (const { id, color } of lab.H.HATS) {
      const a = lab.hatPixels(farm, id, color, "human-m", "down", 0).px;
      const d = lab.hatPixels(farm, id, colour, "human-m", "down", 0).px;
      let changed = 0;
      let kept = 0;
      for (const [k, c] of a) c === d.get(k) ? kept++ : changed++;
      if (changed < 5) out.same.push(`${id} ${changed}`);
      if (!kept) out.plain.push(id);
      const plain = iconKey(lab.H.wearId("hat", id));
      const dyed = iconKey(lab.H.wearId("hat", id, blue));
      if (!plain || px(plain).size < 12) out.icon.push(id);
      const [i, j] = [plain && px(plain), dyed && px(dyed)];
      if (!i || !j || ![...i].some(([k, c]) => j.get(k) !== c))
        out.iconDye.push(id);
      // The dyed icon is in the dyed hat's own tones.
      const tones = new Set(
        lab.B.lookTones(colour, names.ramp).map((t) =>
          parseInt(t.slice(1), 16),
        ),
      );
      if (j && ![...j.values()].some((c) => tones.has(c))) out.grid.push(id);
      // The shop's picture and the pack's are the same one.
      const g = hatPicture(farm, id, color, "human-m");
      const drawn = lab.isGiftRibbon(id)
        ? `icon-${id}`
        : `icon-hat-${id}-${color}`;
      if (g.key !== drawn) out.icon.push(`${id} grid`);
      // A trim on no ramp keeps its colours.
      const own = [...a.values()].filter((c) => ramp.has(c)).length;
      if (own && color !== "#bd2d32") out.trim.push(`${id} ${own}`);
    }
    return out;
  });
  check(!dye.same.length, `a dye changes every hat ${dye.same}`);
  check(
    !dye.trim.length,
    `no cloth is left in the drawn colour ${first(dye.trim)}`,
  );
  check(!dye.icon.length, `every hat has an icon ${dye.icon}`);
  check(!dye.iconDye.length, `a dye changes every icon ${dye.iconDye}`);
  check(!dye.grid.length, `the dyed icon has the dyed hat's tones ${dye.grid}`);
  console.log(
    `     no trim at all (all one cloth): ${dye.plain.filter((i) => !i.endsWith("-ribbon")).join(" ")}`,
  );

  // The sheets, drawn by the game.
  const pages = { "hats-in-game": [], "hats-whole-head-in-game": [] };
  const shoot = async (file, rows, cols, cellW, cellH, perPage, compare) => {
    for (let i = 0; i < rows.length; i += perPage) {
      const part = rows.slice(i, i + perPage);
      const size = {
        width: cols * cellW,
        height: Math.ceil(part.length / cols) * cellH,
      };
      await p.setViewportSize(size);
      await sleepMs(500);
      const name = `hats-${file}-${i}`;
      await sheet(name, part, cols, cellW, cellH, compare);
      await sleepMs(1200);
      const png = await p.screenshot();
      pages[file].push({ png, ...size });
      if (compare) {
        const off = await ev(async (b64) => {
          const { spots, pixelsOf, figure, colourAt, grab } = window.lab;
          const img = new Image();
          img.src = `data:image/png;base64,${b64}`;
          await img.decode();
          const im = grab(img);
          const out = [];
          for (const s of spots) {
            const px = new Map([
              ...figure(s.key)(s.dir, 0),
              ...pixelsOf(s.hat.key, "__BASE", s.hat.flip),
            ]);
            let wrong = 0;
            for (const [k, c] of px) {
              const [x, y] = k.split(",").map(Number);
              const got = colourAt(im, s.x + x * 3 + 1, s.y + y * 3 + 1);
              if (
                [16, 8, 0].some(
                  (n) => Math.abs(((got >> n) & 255) - ((c >> n) & 255)) > 3,
                )
              )
                wrong++;
            }
            if (wrong) out.push(`${s.id} ${s.dir} ${wrong}/${px.size}`);
          }
          return { n: spots.length, out };
        }, png.toString("base64"));
        check(
          !off.out.length,
          `the screen shows the measured pixels in ${off.n} views ${first(off.out)}`,
        );
      }
      await ev((n) => void window.__game.scene.stop(n), name);
    }
  };
  await shoot(
    "hats-in-game",
    info.hats.map((hat) => ({
      hat,
      label: hat,
      body: "human-m",
      hair: "short",
    })),
    6,
    222,
    168,
    30,
    true,
  );
  await shoot(
    "hats-whole-head-in-game",
    WHOLE_HEAD.flatMap((hat) =>
      info.bodies.map((body) => ({
        hat,
        body,
        label: `${hat} ${body}`,
        hair: body.endsWith("-f") ? "long" : "short",
      })),
    ),
    10,
    222,
    168,
    50,
    false,
  );
  const stitch = await p.context().browser().newPage();
  const join = async (list, path) => {
    await stitch.setViewportSize({
      width: Math.max(...list.map((s) => s.width)),
      height: list.reduce((n, s) => n + s.height, 0),
    });
    await stitch.setContent(
      `<body style="margin:0;line-height:0;background:#222">${list
        .map(
          (s) =>
            `<img style="display:block" src="data:image/png;base64,${s.png.toString("base64")}">`,
        )
        .join("")}</body>`,
    );
    await stitch.screenshot({ path });
  };
  for (const [name, list] of Object.entries(pages))
    await join(list, `${REVIEW}/${name}.png`);
  await p.setViewportSize({ width: 960, height: 540 });
  await sleepMs(500);

  // Worn for real. A farmer with long hair, one body per hat.
  const shots = [];
  const shot = async (clip) => {
    const size = clip ?? { width: 960, height: 540 };
    shots.push({
      png: await p.screenshot(clip ? { clip } : {}),
      width: size.width,
      height: size.height,
    });
  };
  const point = (what) =>
    ev((what) => {
      const s = window.__game.scene.getScene("pack");
      const hit =
        typeof what === "number"
          ? s.cells[what].slot.hit
          : s.worn.slots.find((w) => w.key === what).hit;
      const r = hit.getBounds();
      const c = s.cameras.main;
      const box = window.__game.canvas.getBoundingClientRect();
      const k = box.width / window.__game.canvas.width;
      return [
        box.x + (c.x + r.centerX - c.scrollX) * k,
        box.y + (c.y + r.centerY - c.scrollY) * k,
      ];
    }, what);
  const packAt = (item) =>
    ev(
      (item) =>
        window.__game.registry
          .get("state")
          .inventory.save()
          .findIndex((s) => s?.id === item),
      item,
    );
  const worn = () =>
    ev(
      () =>
        window.__game.registry.get("state").wardrobe.wornItem("hat") ?? null,
    );
  /** Every sprite on a screen that shows a hat as it is worn. */
  const hatsOn = (key) =>
    ev(
      (key) =>
        window.__game.scene
          .getScene(key)
          .children.list.flatMap((o) => (o.list ? o.list : [o]))
          .filter(
            (o) =>
              o.visible &&
              o.texture?.key.startsWith("worn-hat-") &&
              o.frame.name === "__BASE",
          )
          .map((o) => o.texture.key),
      key,
    );
  /** One frame of the paused farm in a pose, and whether the hat is on the head in it. */
  const pose = (what) =>
    ev((what) => {
      const { pixelsOf, sits, xy } = window.lab;
      const f = window.__game.scene.getScene("farm");
      if (f.scene.isActive()) f.scene.pause();
      f.cameras.main.resetFX();
      f.facing = what.facing;
      if (what.swing) f.toolSwing.start(what.swing, what.icon, what.facing);
      if (what.rod) f.showRod("bamboo-rod", what.rod);
      if (what.swing) f.toolSwing.now.ms = what.ms;
      f.update(performance.now(), 0);
      const world = (o) => {
        const left = Math.round(o.x - o.originX * o.frame.realWidth);
        const top = Math.round(o.y - o.originY * o.frame.realHeight);
        return new Map(
          [...pixelsOf(o.texture.key, o.frame.name, o.flipX)].map(([k, c]) => {
            const [x, y] = xy(k);
            return [`${x + left - Math.round(f.pos.x) + 8},${y + top}`, c];
          }),
        );
      };
      const s = sits(world(f.player), world(f.hat));
      const r = {
        ...s,
        body: f.player.texture.key,
        hat: f.hat.texture.key,
        shown: f.hat.visible,
        above: f.hat.depth >= f.player.depth,
      };
      return r;
    }, what);
  /** The farmer's place on the page, once the camera has followed. */
  const around = () =>
    ev(() => {
      const f = window.__game.scene.getScene("farm");
      const cam = f.cameras.main;
      cam.centerOn(f.player.x, f.player.y - 12);
      cam.preRender();
      return {
        x: cam.x + (f.player.x - cam.worldView.x - 26) * cam.zoom,
        y: cam.y + (f.player.y - cam.worldView.y - 52) * cam.zoom,
        width: 52 * cam.zoom,
        height: 64 * cam.zoom,
      };
    });
  const good = (r) =>
    r.shown &&
    r.above &&
    r.touch > 0 &&
    !r.air &&
    r.hat.startsWith("worn-hat-");
  const openPack = () => open("menu", { tab: "pack" }, "pack");
  const bodies = ["elf-f", "human-m", "dwarf-f"];

  for (const [n, item] of THREE.entries()) {
    const body = bodies[n];
    await closeAll();
    await ev(
      ([item, body]) => {
        const g = window.__game.registry.get("state");
        // A tone of that people: a load puts another one right.
        const skin = window.lab.L.skinTonesFor(body)[2];
        Object.assign(g.look, { body, skin, hairStyle: "long" });
        g.inventory.grow(36);
        g.inventory.add(item, 1);
      },
      [item, body],
    );
    await openPack();
    await tap(point(await packAt(item)));
    await tap(point("hat"));
    check((await worn()) === item, `${item}: on in the Pack`);
    check(
      (await hatsOn("pack")).length === 1,
      `${item}: the Pack's farmer wears it`,
    );
    await shot({ x: 30, y: 270, width: 480, height: 200 });
    await tap(point("hat"));
    check(
      (await worn()) === null && (await hatsOn("pack")).length === 0,
      `${item}: off in the Pack`,
    );
    await tap(point(await packAt(item)));
    await closeAll();

    // The dresser, by its own buttons' calls.
    await ev(() => window.farmState({ map: "house", minutes: 600 }));
    await sleepMs(1500);
    const at = await ev(async () => {
      const { homeDresser } = await import("/src/core/dresser.ts");
      const g = window.__game.registry.get("state");
      const d = homeDresser(g, g.players.localId);
      return { mapId: "house", x: d.x, y: d.y };
    });
    await open("dresser", at);
    const pick = async (own) => {
      await ev(
        async ([own, item]) => {
          const s = window.__game.scene.getScene("dresser");
          s.setTab(own);
          // The screen fills its list a moment later.
          await new Promise((r) => setTimeout(r, 300));
          const i = s.entries.findIndex((e) => e.item === item);
          s.grid.cursor = i;
          s.grid.hover = undefined;
          s.grid.draw();
        },
        [own, item],
      );
      await sleepMs(300);
    };
    await pick(true);
    await p.keyboard.press("Enter");
    await sleepMs(400);
    const put = await ev(() => {
      const s = window.__game.scene.getScene("dresser");
      return `${s.own} ${s.entries.map((e) => e.item)} ${s.grid.cursor} ${s.message.text}`;
    });
    check(
      (await packAt(item)) < 0,
      `${item}: put away in the dresser (${put})`,
    );
    await pick(false);
    check(
      (await hatsOn("dresser")).length === 1,
      `${item}: the dresser's farmer tries it on`,
    );
    await shot();
    await p.keyboard.press("Enter");
    await sleepMs(400);
    check((await worn()) === item, `${item}: worn from the dresser`);
    await closeAll();

    // Poses on the farm.
    await sleepMs(400);
    const faults = [];
    let count = 0;
    const tryPose = async (name, what, picture) => {
      const r = await pose(what);
      count++;
      if (!good(r)) faults.push(`${name}: ${JSON.stringify(r)}`);
      if (picture) {
        const clip = await around();
        await sleepMs(120);
        await shot(clip);
      }
    };
    await ev(() => window.farmState({ map: "farm" }));
    await sleepMs(1800);
    for (const facing of ["down", "right", "up", "left"]) {
      for (const [swing, icon] of [
        ["chop", "icon-hoe"],
        ["sweep", "icon-scythe"],
        ["pour", "icon-can"],
      ])
        for (const ms of [0, 90, 170, 250])
          await tryPose(
            `${swing} ${facing} ${ms}`,
            { facing, swing, icon, ms },
            swing === "chop" && ms === 90,
          );
      for (const rod of ["back", "out"])
        await tryPose(`rod ${rod} ${facing}`, { facing, rod }, rod === "out");
      await ev(() => window.__game.scene.getScene("farm").toolSwing.end());
    }
    for (const facing of ["down", "right", "up", "left"]) {
      await ev((facing) => {
        const f = window.__game.scene.getScene("farm");
        const t = f.map.tileSize;
        f.sitDown({
          x: Math.floor(f.pos.x / t),
          y: Math.floor((f.pos.y - 1) / t),
          facing,
        });
      }, facing);
      await tryPose(`sit ${facing}`, { facing }, facing === "down");
    }
    await ev(() => {
      const f = window.__game.scene.getScene("farm");
      f.sitting = undefined;
      f.state.animals.mounted = true;
    });
    for (const facing of ["down", "right", "up", "left"])
      await tryPose(`ride ${facing}`, { facing }, facing === "right");
    await ev(() => {
      const f = window.__game.scene.getScene("farm");
      f.state.animals.mounted = false;
      f.scene.resume();
      window.farmState({ map: "house" });
    });
    await sleepMs(1800);
    const bed = await ev(() => {
      const f = window.__game.scene.getScene("farm");
      for (let y = 0; y < f.map.height; y++)
        for (let x = 0; x < f.map.width; x++) {
          f.pos = { x: (x + 0.5) * 16, y: (y + 1) * 16 - 2 };
          const b = f.bedUnderFeet();
          if (b) return f.lieIn(b);
        }
      return false;
    });
    check(bed, `${item}: the farmer lies in bed`);
    await tryPose("bed", { facing: "down" }, true);
    await ev(() => {
      const f = window.__game.scene.getScene("farm");
      f.riseFromBed({ x: f.pos.x + 32, y: f.pos.y + 32 });
    });
    check(
      !faults.length,
      `${item}: on the head in ${count} poses ${faults.slice(0, 3).join("; ")}`,
    );

    // Another player, by the layer that draws them.
    const other = await ev(
      async ([item, body]) => {
        const { RemotePlayerLayer } =
          await import("/src/scenes/remoteplayers.ts");
        const { art, xy, pixelsOf, sits } = window.lab;
        const f = window.__game.scene.getScene("farm");
        const g = f.state;
        if (!g.players.has("p2")) g.players.add("p2", 0);
        const rec = g.players.get("p2");
        rec.look = { ...g.look, body, hairStyle: "long" };
        rec.wardrobe.setWorn("hat", item);
        const r = {
          id: "p2",
          name: "Other",
          map: f.mapId,
          x: 100,
          y: 100,
          dir: 1,
        };
        const layer = new RemotePlayerLayer(
          f,
          { remotes: () => [r] },
          f.mapId,
          () => {},
          () => f.map,
          (id) => art.paintOther(f, g, id),
          (id, dir, n) => art.otherHat(f, g, id, dir, n),
        );
        const bad = [];
        for (let dir = 0; dir < 4; dir++) {
          r.dir = dir;
          layer.sync();
          const fig = layer.figures.get("p2");
          const px = (o) =>
            new Map(
              [...pixelsOf(o.texture.key, o.frame.name, o.flipX)].map(
                ([k, c]) => [xy(k).join(), c],
              ),
            );
          const s = fig.hat && sits(px(fig.body), px(fig.hat));
          if (
            !s?.touch ||
            s.air ||
            fig.hat.x !== fig.body.x ||
            fig.hat.y !== fig.body.y ||
            !fig.hat.texture.key.startsWith("worn-hat-")
          )
            bad.push(`${dir} ${JSON.stringify(s)}`);
        }
        layer.destroy();
        g.players.remove("p2");
        return bad;
      },
      [item, body],
    );
    check(!other.length, `${item}: on another player, four ways ${other}`);

    // The mirror shows the head without the hat.
    await open("mirror");
    check(
      (await hatsOn("mirror")).length === 0,
      `${item}: the mirror shows the hair`,
    );
    await shot();
    await closeAll();

    // Saved and loaded.
    await ev(() => window.__game.scene.getScene("farm").saveResume());
    await sleepMs(800);
    await p.reload();
    await waitTitle(p);
    await clickText(p, "Continue");
    await waitHooks(p);
    await sleepMs(1500);
    await ev(makeLab);
    check((await worn()) === item, `${item}: still worn after a reload`);
    const now = await pose({ facing: "down" });
    check(good(now), `${item}: drawn after a reload (${now.hat})`);
    await ev(() => void window.__game.scene.getScene("farm").scene.resume());
    await open("saves");
    check((await hatsOn("saves")).length >= 1, `${item}: on the save card`);
    await shot();
    await closeAll();
    await ev(() =>
      window.__game.registry.get("state").wardrobe.setWorn("hat", undefined),
    );
  }
  // The pictures of the real thing in one: small ones in rows, screens below each other.
  await stitch.setViewportSize({ width: 1440, height: 200 });
  await stitch.setContent(
    `<body style="margin:0;background:#222">${shots
      .map(
        (s) =>
          `<img style="zoom:${s.width > 900 ? 0.5 : 0.75};margin:2px" src="data:image/png;base64,${s.png.toString("base64")}">`,
      )
      .join("")}</body>`,
  );
  await stitch.screenshot({
    path: `${OUT}/shots/hats-worn.png`,
    fullPage: true,
  });
} finally {
  await b.close();
}
check(!errs.length, `no page errors ${errs.slice(0, 5).join("; ")}`);
check(
  !warned.length,
  `no console errors ${[...new Set(warned)].slice(0, 5).join("; ")}`,
);
console.log(bad ? `${bad} failed` : "all passed");
process.exit(bad ? 1 : 0);
