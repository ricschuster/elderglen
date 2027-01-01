// A round of fishing on the water (note 168), by keys, mouse and touch: the press that starts it charges the cast, and
// after a catch, a miss, a fish that got away and a reel in the farm runs again and only a new press casts.
//   BASE_URL=http://localhost:5213/ node scripts/playtest/cast.mjs
//   MODES=keys,tap node scripts/playtest/cast.mjs     (keys, mouse, tap, buttons, onefinger)
// SIZE=1280x800 sets the window. Pictures of every step go to playtest-out/shots/cast-<mode>-<step>.png.
import { Bot, launch, finding, findings, log, sleepMs, OUT } from "./lib.mjs";

const SCHEMES = {
  tap: "tapAuto",
  buttons: "stickButtons",
  onefinger: "invisOne",
};
const modes = (process.env.MODES ?? "keys,mouse,tap").split(",");
const [width, height] = (process.env.SIZE ?? "960x540").split("x").map(Number);

async function run(mode) {
  const touch = mode in SCHEMES;
  const { b, p, errs } = await launch({
    fresh: true,
    profile: touch ? "touch" : "desktop",
    scheme: SCHEMES[mode],
    context: { viewport: { width, height }, hasTouch: touch },
  });
  const check = (name, ok, got = "") =>
    ok
      ? log(`${mode}: ok ${name}`)
      : finding(`${mode}: ${name}: ${JSON.stringify(got)}`);
  try {
    const bot = new Bot(p, errs);
    bot.skipScenes = true;
    await bot.dismissModals();
    const farm = (f, a) =>
      p.evaluate(
        ([src, a]) =>
          new Function("f", "a", `return (${src})(f, a)`)(
            window.__game.scene.getScene("farm"),
            a,
          ),
        [f.toString(), a],
      );
    await farm((f) => {
      const g = f.state;
      g.pet.arrived = true;
      g.inventory.add("hazel-rod", 1);
      g.tackle.rig("hazel-rod").bait = { id: "plain-bait", count: 2 };
      // A bank of the delta's river with no tree over it.
      f.scene.restart({ map: "delta", entry: "from_farm", x: 61, y: 32 });
    });
    await sleepMs(2500);
    await bot.dismissModals();
    const ready = () =>
      farm((f) => {
        f.select(
          f.state.inventory.save().findIndex((x) => x?.id === "hazel-rod"),
        );
        f.facing = "right";
        f.mouseAim = false;
      });
    await ready();
    // The news of the rod in the pack fades out of the pictures.
    await sleepMs(3600);
    const now = () =>
      p.evaluate(() => {
        const g = window.__game;
        const f = g.scene.getScene("fishing");
        const farm = g.scene.getScene("farm");
        const s = g.registry.get("state");
        return {
          on: g.scene.isActive("fishing"),
          farm: g.scene.isActive("farm"),
          phase: f.phase,
          charge: f.charge,
          spot: f.spot,
          said: farm.message,
          energy: s.day.energy.current,
          minutes: s.day.clock.minutes,
          total: s.fishing.total,
          teach: f.teachText?.visible ? f.teachText.text : "",
        };
      });
    const until = async (want, ms = 4000) => {
      const end = Date.now() + ms;
      let s = await now();
      while (!want(s) && Date.now() < end) {
        await sleepMs(30);
        s = await now();
      }
      return s;
    };
    const set = (src) =>
      p.evaluate(
        (src) =>
          new Function("f", src)(window.__game.scene.getScene("fishing")),
        src,
      );
    /** Nothing a round shows may cover the float or leave the window. */
    const clear = (what) =>
      p
        .evaluate(() => {
          const f = window.__game.scene.getScene("fishing");
          const box = (o) => {
            const b = o.getBounds();
            return { x: b.x, y: b.y, w: b.width, h: b.height };
          };
          const shown = [f.frame, f.teachBox].filter((o) => o.visible).map(box);
          if (f.card?.visible)
            shown.push({
              x: f.card.x,
              y: f.card.y,
              w: f.card.width,
              h: f.card.height,
            });
          const a = f.boxAt(f.float.x, f.float.y, 9, 9);
          const cam = f.cameras.main;
          const { width: w, height: h } = f.scale.gameSize;
          const v = {
            x: 480 - w / 2 / cam.zoom,
            y: 270 - h / 2 / cam.zoom,
            w: w / cam.zoom,
            h: h / cam.zoom,
          };
          return shown.filter(
            (s) =>
              (s.x < a.x + a.w &&
                a.x < s.x + s.w &&
                s.y < a.y + a.h &&
                a.y < s.y + s.h) ||
              s.x < v.x - 1 ||
              s.y < v.y - 1 ||
              s.x + s.w > v.x + v.w + 1 ||
              s.y + s.h > v.y + v.h + 1,
          );
        })
        .then((bad) =>
          check(`${what} stands clear of the float`, !bad.length, bad),
        );
    const shot = (name) =>
      p.screenshot({ path: `${OUT}/shots/cast-${mode}-${name}.png` });

    // ---- the press of this mode
    const cdp = touch ? await p.context().newCDPSession(p) : undefined;
    const finger = (type, at) =>
      cdp.send("Input.dispatchTouchEvent", {
        type,
        touchPoints: at ? [at] : [],
      });
    const spotOf = () =>
      farm((f, mode) => {
        const c = f.cameras.main;
        if (mode === "buttons") {
          const u = f.hud.objects.find(
            (o) => o.type === "Text" && o.text === "Use" && o.visible,
          );
          const b = u.getBounds();
          const z = f.uiCamera.zoom;
          return { x: (b.x + b.width / 2) * z, y: (b.y + b.height / 2) * z };
        }
        // The middle of the river, as a finger points: farther out than the bank's own tile.
        const y = Math.floor((f.pos.y - 1) / 16);
        let wet = Math.floor(f.pos.x / 16);
        while (!f.map.isWater(wet, y)) wet++;
        wet++;
        return {
          x: ((wet + 0.5) * 16 - c.worldView.x) * c.zoom + c.x,
          y: (f.pos.y - 8 - c.worldView.y) * c.zoom + c.y,
        };
      }, mode);
    const at = await spotOf();
    if (mode === "onefinger")
      Object.assign(at, { x: width * 0.7, y: height * 0.6 });
    const down = () =>
      mode === "keys"
        ? p.keyboard.down("KeyC")
        : mode === "mouse"
          ? p.mouse.move(at.x, at.y).then(() => p.mouse.down())
          : finger("touchStart", at);
    const up = () =>
      mode === "keys"
        ? p.keyboard.up("KeyC")
        : mode === "mouse"
          ? p.mouse.up()
          : finger("touchEnd");
    const press = async (ms = 60) => {
      await down();
      await sleepMs(ms);
      await up();
    };
    /** After a round: free on the farm, nothing in the water, and still so a second later. */
    const free = async (how) => {
      const s = await until((s) => s.farm && !s.on);
      check(`${how}: the farm runs again`, s.farm && !s.on, s);
      await sleepMs(1000);
      const t = await now();
      check(`${how}: nothing casts again by itself`, !t.on, t);
      check(`${how}: no energy was spent after it`, t.energy === s.energy, [
        s.energy,
        t.energy,
      ]);
    };
    const castNow = async (how, ms = 500) => {
      await ready();
      await down();
      await sleepMs(ms);
      const aim = await now();
      await up();
      const s = await until((s) => s.phase === "wait");
      check(
        `${how}: the first press charges and its release casts`,
        aim.on && aim.phase === "aim" && aim.charge > 0.1 && s.phase === "wait",
        { aim, s },
      );
      return s;
    };
    const biteNow = async () => {
      await set(
        "f.timer = 0; if (f.pending.kind !== 'fish') f.pending = { kind: 'fish', fish: f.pendingFish };",
      );
      return until((s) => s.phase === "hook");
    };
    // Trash and finds have no bar: a fish is kept from the first cast, which always has one.
    const keep =
      "f.constructor.prototype.pendingFish ??= f.pending.kind === 'fish' ? f.pending.fish : undefined;";

    // ---- the first round, with its lines, to the card
    await ready();
    await down();
    await sleepMs(700);
    await shot("1-aim");
    let s = await now();
    check("the aim is taught", /^Hold.* to cast/.test(s.teach), s);
    await clear("the aim line");
    await up();
    s = await until((s) => s.phase === "wait");
    check("the cast is in the water", s.phase === "wait" && s.spot > 0, s);
    check("the bite is taught", /when the ! shows/.test(s.teach), s);
    await set(keep);
    await sleepMs(500);
    await shot("2-wait");
    s = await biteNow();
    await shot("3-bite");
    check("the bite comes", s.phase === "hook", s);
    await press();
    s = await until((s) => s.phase === "fight");
    check("a press hooks it", s.phase === "fight", s);
    check("the bar is taught", /lift the bar/.test(s.teach), s);
    await sleepMs(400);
    await shot("4-fight");
    await clear("the bar");
    // The press that holds the bar is still down as the fish is caught.
    await down();
    await sleepMs(150);
    await set("f.fight.state = 'caught'; f.fight.perfect = true;");
    s = await until((s) => s.phase === "card");
    await sleepMs(300);
    await shot("5-card");
    check("the catch shows its card", s.phase === "card" && !s.teach, s);
    await clear("the card");
    await up();
    await sleepMs(60);
    await set("f.late = 0.8;");
    await press();
    s = await now();
    check("a press too soon leaves the card", s.phase === "card", s);
    await sleepMs(900);
    await press();
    await free("after a catch");

    // ---- a miss: the hook window passes, and a late press does nothing
    s = await castNow("after a catch");
    check("no line teaches after the first catch", !s.teach, s);
    await biteNow();
    await set("f.timer = 0;");
    s = await until((s) => s.farm && !s.on);
    await press();
    await sleepMs(150);
    const late = await now();
    check("a late press after a miss does nothing", !late.on, late);
    check("the miss is said on the farm", s.said === "It got away.", s);
    await sleepMs(250);
    await shot("6-miss");
    await free("after a miss");

    // ---- a fish that gets away while the press is down
    await castNow("after a miss");
    await biteNow();
    await press();
    await until((s) => s.phase === "fight");
    await down();
    await sleepMs(200);
    await set("f.fight.state = 'lost';");
    await sleepMs(900);
    s = await now();
    check(
      "a held press does not cast",
      s.phase !== "aim" && s.phase !== "wait",
      s,
    );
    await up();
    await free("after a fish got away");

    // ---- a reel in, and the quick tap
    s = await castNow("after a fish got away");
    await press();
    await free("after a reel in");
    await ready();
    await press(40);
    s = await until((s) => s.on && s.phase === "wait");
    check("a quick press is a short cast", s.on && s.phase === "wait", s);
    await p.keyboard.press("Escape");
    await sleepMs(600);
    s = await p.evaluate(() =>
      window.__game.scene.getScenes(true).map((s) => s.scene.key),
    );
    check("Esc takes the line in and opens nothing", s.join() === "farm", s);
  } catch (e) {
    finding(`${mode}: crashed: ${e.message}`);
  } finally {
    await b.close();
  }
  if (errs.length) finding(`${mode}: page errors: ${errs.join(" | ")}`);
}

for (const mode of modes) await run(mode);
log(findings.length ? `FINDINGS: ${findings.length}` : "FINDINGS: none");
process.exit(findings.length ? 1 : 0);
