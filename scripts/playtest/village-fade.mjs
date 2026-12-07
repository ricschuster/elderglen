// Building fade check (note 127 F1): the player stands on walkable tiles behind (north of) the
// tall pictures (hall, Outpost) and an ordinary one (inn, control); prints each picture's alpha
// and the hall wing's alpha, with a small crop per spot.
//   node scripts/playtest/village-fade.mjs <out dir> [hall]
// Give `hall` as the second argument for the restored hall. Spring, Hearthwell.
import { launch, sleepMs } from "./lib.mjs";

const out = process.argv[2];
const restored = process.argv[3] === "hall";
const LOTS = restored ? ["hall"] : ["hall", "outpost", "inn"];
const { b, p } = await launch({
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
await p.evaluate(
  ({ restored }) => {
    window.__game.registry.set("worldZoom", 70);
    const rooms = restored
      ? window.__game.scene.getScene("farm").state.hall.rooms.map((r) => r.id)
      : undefined;
    window.farmState({
      map: "hearthwell",
      minutes: 600,
      season: "spring",
      ...(rooms ? { hallRooms: rooms } : {}),
    });
  },
  { restored },
);
await sleepMs(6000);
// Plan the spots in the page: candidates whose feet are inside the picture's fade box.
const plan = await p.evaluate((lots) => {
  const s = window.__game.scene.getScene("farm");
  const blocked = new Set(window.farmBlocked());
  const imgs = s.children.list.filter(
    (o) => o.type === "Image" && o.data?.get("fadeAlone") === true,
  );
  const wings = s.children.list.filter(
    (o) => o.type === "Image" && /wing/.test(o.texture.key),
  );
  const res = [];
  for (const id of lots) {
    const lot = s.map.regions.find((r) => r.id === `lot-${id}`);
    const footY = (lot.y + lot.h) * 16;
    const cxLot = (lot.x + lot.w / 2) * 16;
    const img = imgs
      .filter((o) => Math.abs(o.y - footY) < 1.5 && o.height > 40)
      .sort((a, b) => Math.abs(a.x - cxLot) - Math.abs(b.x - cxLot))[0];
    if (!img) {
      res.push({ id, error: "no picture" });
      continue;
    }
    const box = (o) => ({
      left: o.x - o.width / 2,
      right: o.x + o.width / 2,
      top: o.y - o.height,
      bottom: o.y - 4,
    });
    const r = box(img);
    const wing = wings.find(
      (o) => Math.abs(o.y - footY) < 1.5 && Math.abs(o.x - img.x) < 300,
    );
    const w = wing ? box(wing) : undefined;
    const cand = (rr, ok) => {
      const c = [];
      for (let ty = 0; ty < 130; ty++)
        for (let tx = 0; tx < 130; tx++) {
          const fx = (tx + 0.5) * 16;
          const fy = (ty + 1) * 16 - 2;
          if (blocked.has(`${tx},${ty}`)) continue;
          if (fx - 6 < rr.left || fx + 6 > rr.right) continue;
          if (fy < rr.top || fy >= rr.bottom) continue;
          if (ok && !ok(fx)) continue;
          c.push({ tx, ty, fx, fy });
        }
      return c;
    };
    const near = (c, ty) =>
      c.sort(
        (a, b) =>
          Math.abs(a.ty - ty) - Math.abs(b.ty - ty) ||
          Math.abs(a.fx - img.x) - Math.abs(b.fx - img.x),
      )[0];
    const all = cand(r);
    const spots = [];
    if (all.length) {
      spots.push({ name: "near", ...near([...all], lot.y - 1) });
      spots.push({
        name: "top",
        ...near([...all], Math.floor(r.top / 16) + 1),
      });
    }
    if (w) {
      const wc = cand(w, (fx) => fx + 6 < r.left);
      if (wc.length) spots.push({ name: "wing", ...near([...wc], lot.y - 1) });
    }
    res.push({
      id,
      pic: { key: img.texture.key, w: img.width, h: img.height, ...r },
      wing: wing ? { key: wing.texture.key, ...w } : null,
      lotTop: lot.y,
      candidates: all.length,
      spots,
    });
  }
  return res;
}, LOTS);
for (const lot of plan) {
  if (lot.error) {
    console.log(JSON.stringify(lot));
    continue;
  }
  const picks = [{ name: "away" }, ...lot.spots];
  for (const sp of picks) {
    const r = await p.evaluate(
      ({ id, sp, lot }) => {
        const s = window.__game.scene.getScene("farm");
        if (sp.name === "away")
          s.pos = { x: lot.pic.left - 60, y: lot.pic.bottom + 60 };
        else s.pos = { x: sp.fx, y: sp.fy };
        return new Promise((res) =>
          setTimeout(() => {
            const at = (o) => Math.abs(o.y - (lot.pic.bottom + 4)) < 1.5;
            const near = (o) =>
              Math.abs(o.x - (lot.pic.left + lot.pic.right) / 2) < 300;
            const kids = s.children.list.filter((o) => o.type === "Image");
            const pic = kids.find(
              (o) => o.texture.key === lot.pic.key && at(o) && near(o),
            );
            const wing = lot.wing
              ? kids.find((o) => o.texture.key === lot.wing.key && at(o))
              : undefined;
            const cam = s.cameras.main;
            cam.stopFollow();
            cam.centerOn(
              (lot.pic.left + lot.pic.right) / 2,
              (lot.pic.top + lot.pic.bottom) / 2,
            );
            setTimeout(() => {
              const rect = document
                .querySelector("canvas")
                .getBoundingClientRect();
              const z = cam.zoom * (rect.width / cam.width);
              res({
                pos: s.pos,
                alpha: pic?.alpha,
                wingAlpha: wing?.alpha,
                x: rect.left + (lot.pic.left - 10 - cam.worldView.x) * z,
                y: rect.top + (lot.pic.top - 10 - cam.worldView.y) * z,
                w: (lot.pic.right - lot.pic.left + 20) * z,
                h: (lot.pic.bottom - lot.pic.top + 30) * z,
              });
            }, 300);
          }, 400),
        );
      },
      { id: lot.id, sp, lot },
    );
    const name = `${lot.id}${restored ? "-restored" : ""}-${sp.name}`;
    const { x, y, w, h, ...rest } = r;
    console.log(
      JSON.stringify({
        name,
        tile: sp.tx === undefined ? null : [sp.tx, sp.ty],
        pic: [lot.pic.key, lot.pic.w, lot.pic.h],
        wing: lot.wing?.key ?? null,
        ...rest,
      }),
    );
    const cx = Math.max(0, x);
    const cy = Math.max(0, y);
    await p.screenshot({
      path: `${out}/${name}.png`,
      clip: {
        x: cx,
        y: cy,
        width: Math.max(10, Math.min(w, 1600 - cx)),
        height: Math.max(10, Math.min(h, 1000 - cy)),
      },
    });
  }
}
await b.close();
