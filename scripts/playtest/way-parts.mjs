// The beach has a direction inside the delta, and a tap in the farmhouse does not lead over the bed (note 148).
//   BASE_URL=http://localhost:5213/ node scripts/playtest/way-parts.mjs
import { launch, log, finding, findings, sleepMs, OUT } from "./lib.mjs";

const { b, p, errs } = await launch({ fresh: true });
try {
  const farm = (fn, arg) =>
    p.evaluate(
      ([src, arg]) => {
        const f = window.__game.scene.getScene("farm");
        return new Function("f", "arg", src)(f, arg);
      },
      [`return (${fn.toString()})(f, arg)`, arg],
    );
  const go = async (map, x, y) => {
    await p.evaluate(() => {
      const g = window.__game;
      g.registry.get("state").pet.arrived = true;
      for (const s of g.scene.getScenes(true))
        if (s.scene.key !== "farm") s.scene.stop();
      g.scene.resume("farm");
    });
    await farm(
      (f, a) => void f.travel(a[0], "door", { x: a[1], y: a[2] }),
      [map, x, y],
    );
    await sleepMs(1800);
  };
  // From the west half, the middle and the east bank of the delta.
  for (const [x, y] of [
    [30, 20],
    [40, 24],
    [52, 26],
    [66, 30],
  ]) {
    await go("delta", x, y);
    const r = await farm((f) => ({
      map: f.mapId,
      at: `${Math.floor(f.pos.x / 16)},${Math.floor(f.pos.y / 16)}`,
      way: f.wayToArea("beach"),
      spot: f.partSpot(62),
    }));
    log(`delta ${x},${y}:`, JSON.stringify(r));
    if (!r.way.length && x < 62) finding(`no way to the beach from ${x},${y}`);
  }
  await go("house", 5, 7);
  const beds = await farm((f) => {
    const out = [];
    for (let y = 0; y < f.map.height; y++)
      for (let x = 0; x < f.map.width; x++)
        if (f.bedTile({ x, y })) out.push({ x, y });
    return out;
  });
  log("map", await farm((f) => f.mapId), "bed tiles", JSON.stringify(beds));
  if (!beds.length) finding("no bed tile found in the farmhouse");
  // The plan of a tap on every tile of the room: it may end on a bed, never cross one.
  const crossed = await p.evaluate(async () => {
    const { planAt } = await import("/src/scenes/farm-tap.ts");
    const f = window.__game.scene.getScene("farm");
    const out = [];
    for (let y = 0; y < f.map.height; y++)
      for (let x = 0; x < f.map.width; x++) {
        if (f.bedTile({ x, y })) continue;
        const plan = planAt(f, { x, y });
        if (plan?.path.slice(1).some((t) => f.bedTile(t)))
          out.push(`${x},${y}`);
      }
    return out;
  });
  if (crossed.length) finding(`taps lead over the bed: ${crossed.join(" ")}`);
  await p.screenshot({ path: `${OUT}/shots/way-parts.png` });
  for (const e of errs) finding(`console: ${e}`);
  log(findings.length ? `FINDINGS:\n${findings.join("\n")}` : "FINDINGS: none");
} finally {
  await b.close();
}
