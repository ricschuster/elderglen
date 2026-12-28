// What the third fresh player stumbled on (note 148): Action beside a bed sleeps in it, a door and a shelf answer from
// half a step to the side, a right click out of reach walks up and does it, a room's name does not hide the player, and a visitor
// on the farm talks beside the player's own crops.
//   BASE_URL=http://localhost:5173/ node scripts/playtest/beside.mjs
import { Bot, OUT, finding, findings, launch, log, sleepMs } from "./lib.mjs";

const { b, p, errs } = await launch({
  fresh: true,
  context: { viewport: { width: 1120, height: 630 } },
});
try {
  const bot = new Bot(p, errs);
  bot.skipScenes = true;
  await bot.dismissModals();
  const shot = (n) => p.screenshot({ path: `${OUT}/shots/beside-${n}.png` });
  const check = (name, ok, more = "") => {
    log(`${name}: ${ok ? "ok" : "WRONG"} ${more}`);
    if (!ok) finding(name);
  };
  const go = async (map, x, y, minutes = 660) => {
    await p.evaluate(
      ([map, x, y, minutes]) => {
        window.__game.registry.get("state").day.clock.minutes = minutes;
        window.__game.scene
          .getScene("farm")
          .scene.restart({ map, entry: "door", x, y });
      },
      [map, x, y, minutes],
    );
    await sleepMs(2000);
  };
  // The Action key does what the prompt under the mouse says, not what the faced tile holds, and a click with the can
  // picks too (player n26).
  for (const how of ["key", "click"]) {
    await go("farm", 60, 16);
    await bot.dismissModals();
    const spot = await p.evaluate(() => {
      const f = window.__game.scene.getScene("farm");
      const t = {
        x: window.farmDebug().tile.x - 1,
        y: window.farmDebug().tile.y,
      };
      f.state.forage.lay(t.x, t.y, "daffodil");
      f.select(1);
      f.facing = "up";
      f.render();
      const c = f.cameras.main;
      const k = window.__game.scale.displayScale;
      return {
        ...t,
        px: ((t.x * 16 + 8 - c.worldView.x) * c.zoom + c.x) / k.x,
        py: ((t.y * 16 + 8 - c.worldView.y) * c.zoom + c.y) / k.y,
      };
    });
    await p.mouse.move(spot.px, spot.py);
    await sleepMs(400);
    if (how === "key") await p.keyboard.press("KeyX");
    else await p.mouse.click(spot.px, spot.py);
    await sleepMs(700);
    const left = await p.evaluate(
      ({ x, y }) =>
        window.__game.registry.get("state").forage.itemAt(x, y) ?? "",
      spot,
    );
    check(`a wild flower beside the farmer is picked by ${how}`, !left, left);
  }
  const face = (facing) =>
    p.evaluate((d) => {
      const f = window.__game.scene.getScene("farm");
      f.keyAim();
      f.facing = d;
      const o = f.actionPrompt();
      return o && { words: o.words, ...o.tile };
    }, facing);
  const scenes = async () => (await bot.snap()).scenes;
  const click = async (x, y, button) => {
    const at = await p.evaluate(
      ([x, y]) => {
        const c = window.__game.scene.getScene("farm").cameras.main;
        const k = window.__game.scale.displayScale;
        return {
          x: ((x * 16 + 8 - c.worldView.x) * c.zoom + c.x) / k.x,
          y: ((y * 16 + 8 - c.worldView.y) * c.zoom + c.y) / k.y,
        };
      },
      [x, y],
    );
    await p.mouse.move(at.x, at.y);
    await p.mouse.click(at.x, at.y, { button });
    await sleepMs(500);
  };

  // The bed, from the tile beside it.
  await go("house", undefined, undefined);
  const bed = await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    const f = window.__game.scene.getScene("farm");
    for (let y = 0; y < f.map.height; y++)
      for (let x = 0; x < f.map.width; x++)
        if (/bed/.test(g.furniture.at("house", x, y) ?? ""))
          for (const [dx, facing] of [
            [-1, "right"],
            [1, "left"],
          ])
            if (
              !/bed/.test(g.furniture.at("house", x + dx, y) ?? "") &&
              !f.walkBlocked(x + dx, y)
            )
              return { x, y, sx: x + dx, facing };
    return undefined;
  });
  if (!bed) finding("no free tile beside the bed");
  else {
    await go("house", bed.sx, bed.y);
    const offer = await face(bed.facing);
    check("the bed offers sleep", offer?.words === "Go to bed", offer?.words);
    await shot("bed");
    await click(bed.x, bed.y, "right");
    check("a right click on the bed asks", (await scenes()).includes("bed"));
    const still = await p.evaluate(
      ([x, y]) =>
        window.__game.registry.get("state").furniture.at("house", x, y),
      [bed.x, bed.y],
    );
    check("the bed stays put", !!still);
    await p.keyboard.press("Escape");
    await sleepMs(500);
    check("No does not ask again", !(await scenes()).includes("bed"));
    // The axe still takes it up.
    await go("house", bed.sx, bed.y);
    await p.evaluate(() => window.__game.scene.getScene("farm").select(2));
    await face(bed.facing);
    await p.evaluate(() => window.__game.scene.getScene("farm").use());
    await sleepMs(500);
    check(
      "the axe takes the bed up",
      !(await p.evaluate(
        ([x, y]) =>
          window.__game.registry.get("state").furniture.at("house", x, y),
        [bed.x, bed.y],
      )),
    );
  }

  // The hall: the tile below a shelf's scroll and one to its side, facing across it.
  await go("hall", 31, 22);
  const shelf = await face("right");
  check("a shelf beside the faced tile answers", !!shelf, shelf?.words);
  await shot("hall");
  await p.keyboard.press("KeyX");
  await sleepMs(700);
  check("and opens", (await scenes()).includes("hall"));
  await p.keyboard.press("Escape");
  await sleepMs(500);
  // Where the fifth player stood: head beside the scroll, two tiles under it; and a left click on it.
  await go("hall", 31, 23);
  const high = await face("right");
  check("a scroll beside the head answers", !!high, high?.words);
  await click(32, 21, "left");
  check("a left click on a scroll opens it", (await scenes()).includes("hall"));
  await p.keyboard.press("Escape");
  await sleepMs(400);
  // Where the sixth player stood: a row lower still, and a step left of the way out.
  await go("hall", 22, 24);
  const low = await face("left");
  check("a scroll beside a head a row lower answers", !!low, low?.words);
  await go("hall", 26, 30);
  await p.keyboard.down("s");
  await sleepMs(1500);
  await p.keyboard.up("s");
  await sleepMs(1200);
  const out = await p.evaluate(
    () => window.__game.scene.getScene("farm").mapId,
  );
  check("the doorstop does not bar the way out", out === "hearthwell", out);
  await go("hall", 27, 22);
  await click(32, 21, "right");
  await sleepMs(2500);
  check(
    "a right click out of reach walks up and opens it",
    (await scenes()).includes("hall"),
    (await bot.dbg()).message,
  );
  await p.keyboard.press("Escape");
  await sleepMs(500);
  await go("hall", 24, 20);
  await sleepMs(800);
  const hidden = await p.evaluate(() => {
    const f = window.__game.scene.getScene("farm");
    return f.labelTags
      .filter(
        (t) =>
          t.o.visible &&
          t.o.alpha > 0.4 &&
          t.o.getBounds().contains(f.pos.x, f.pos.y - 8),
      )
      .map((t) => t.o.text);
  });
  check("no room name hides the player", hidden.length === 0, hidden.join());
  await shot("hall-tag");

  // The inn's door from one tile to its side.
  const inn = await p.evaluate(async () => {
    const f = window.__game.scene.getScene("farm");
    f.scene.restart({ map: "hearthwell", entry: "door", x: 40, y: 40 });
    await new Promise((r) => setTimeout(r, 2500));
    const e = f.map.exits.find((e) => e.map === "inn");
    return e && { x: e.x, y: e.y, w: e.w, h: e.h };
  });
  if (!inn) finding("no inn door");
  else
    for (const [name, x, minutes] of [
      ["left, shut", inn.x - 1, 480],
      ["right, open", inn.x + inn.w, 960],
    ]) {
      await go("hearthwell", x, inn.y + inn.h, minutes);
      const offer = await face("up");
      check(`the inn's door from the ${name}`, !!offer, offer?.words);
      await shot(`inn-${name.split(",")[0]}`);
      await p.keyboard.press("KeyX");
      await sleepMs(1800);
      const d = await bot.dbg();
      const s = await scenes();
      check(
        `the door answers (${name})`,
        d.map === "inn" || s.includes("dialogue") || !!d.message,
        `${d.map} ${s.join()} ${d.message}`,
      );
      if (s.includes("dialogue")) await p.keyboard.press("Enter");
      await sleepMs(400);
    }

  // Alder's visit beside the player's own beds.
  await go("farm", undefined, undefined, 370);
  await p.evaluate(() => {
    const g = window.__game.registry.get("state");
    const { x, y } = window.farmDebug().tile;
    for (let i = -2; i < 3; i++)
      g.farm.plots.set(`${x + i},${y + 3}`, {
        tilled: true,
        wateredToday: i < 0,
        crop: { id: "parsnip", daysGrown: 1, harvests: 0 },
      });
    g.story.played = ["intro"];
    g.story.guides = { farmDay: 0 };
    g.story.day = 0;
    g.pet.arrived = true;
    window.farmState({ weather: "sunny", minutes: 370, day: 2 });
  });
  await p
    .waitForFunction(() => window.__game.scene.isActive("heart-event"), null, {
      timeout: 20000,
    })
    .catch(() => finding("Alder did not come"));
  await sleepMs(3500);
  const copied = await p.evaluate(() => {
    const keys = window.__game.scene
      .getScene("heart-event")
      .children.list.map((o) => o.texture?.key ?? "");
    return {
      crops: keys.filter((k) => /crop.*parsnip|parsnip/.test(k)).length,
      glass: keys.filter((k) => /greenhouse/.test(k)).length,
      all: keys.length,
    };
  });
  check(
    "the visit shows the crops and the greenhouse",
    copied.crops >= 5 && copied.glass >= 1,
    JSON.stringify(copied),
  );
  await shot("visit");
} finally {
  await b.close();
}
for (const e of errs) finding(`page error: ${e}`);
log(findings.length ? `${findings.length} findings` : "no findings");
process.exit(findings.length ? 1 : 0);
