// Hats, shirts and trousers in the Pack's own slots (note 169): each is worn, swapped and taken off by finger
// and by keyboard, and a wrong item is refused. A screenshot goes to playtest-out/pack-wear.png.
//   BASE_URL=http://localhost:5181/ node scripts/playtest/pack-wear.mjs
// Exits 1 on a failed check or a page error.
import { mkdirSync } from "node:fs";
import { launch, sleepMs, waitHooks, OUT } from "./lib.mjs";
import { touchKit } from "./visual-lib.mjs";

let bad = 0;
const check = (ok, what) => {
  console.log(ok ? "ok  " : "FAIL", what);
  if (!ok) bad++;
};

const PIECES = {
  hat: ["hat:straw-boater", "hat:straw-boater#210.500.800"],
  shirt: ["shirt:linen", "shirt:linen#20.700.700"],
  pants: ["pants:canvas", "pants:canvas#120.600.600"],
};

const { b, p, errs } = await launch({
  fresh: true,
  profile: "touch",
  scheme: "tap",
  context: { viewport: { width: 960, height: 540 }, hasTouch: true },
});
try {
  await waitHooks(p);
  const kit = await touchKit(p, check);
  const { ev, open, tap, closeAll } = kit;
  await kit.toFarm();
  const ids = await ev(async () => {
    const { SHIRTS, PANTS } = await import("/src/core/clothes.ts");
    return { shirt: SHIRTS[0].id, pants: PANTS[0].id };
  });
  for (const kind of ["shirt", "pants"])
    PIECES[kind] = PIECES[kind].map((i) =>
      i.replace(/:[^#]+/, `:${ids[kind]}`),
    );

  /** The middle of a pack cell or of a slot beside the farmer, in page coordinates. */
  const point = (what) =>
    ev((what) => {
      const s = window.__game.scene.getScene("pack");
      const hit =
        typeof what.cell === "number"
          ? s.cells[what.cell].slot.hit
          : s.worn.slots.find((w) => w.key === what.key).hit;
      const r = hit.getBounds();
      const c = s.cameras.main;
      const box = window.__game.canvas.getBoundingClientRect();
      const k = box.width / window.__game.canvas.width;
      return [
        box.x + (c.x + (r.centerX - c.scrollX)) * k,
        box.y + (c.y + (r.centerY - c.scrollY)) * k,
      ];
    }, what);
  const state = (kind) =>
    ev((kind) => {
      const g = window.__game.registry.get("state");
      const s = window.__game.scene.getScene("pack");
      return {
        worn: g.wardrobe.wornItem(kind) ?? null,
        pack: g.inventory.save().map((x) => x?.id ?? null),
        held: s.selected ?? null,
        said: s.note.text,
        scenes: window.__game.scene.getScenes(true).map((x) => x.scene.key),
      };
    }, kind);
  const give = () =>
    ev((list) => {
      const g = window.__game.registry.get("state");
      g.inventory.grow(36);
      for (const id of list) g.inventory.add(id, 1);
    }, Object.values(PIECES).flat());
  const openPack = () => open("menu", { tab: "pack" }, "pack");
  await give();

  // By finger.
  await openPack();
  for (const [kind, [plain, dyed]] of Object.entries(PIECES)) {
    let s = await state(kind);
    const a = s.pack.indexOf(plain);
    const c = s.pack.indexOf(dyed);
    await tap(point({ cell: a }));
    await tap(point({ key: kind }));
    s = await state(kind);
    check(
      s.worn === plain && s.pack[a] === null && s.held === null,
      `${kind}: tap, tap puts it on (${s.worn}, ${s.said})`,
    );
    await tap(point({ cell: c }));
    await tap(point({ key: kind }));
    s = await state(kind);
    check(
      s.worn === dyed && s.pack[c] === plain && s.held === c,
      `${kind}: the dyed one swaps in and the old one is in the hand`,
    );
    await tap(point({ cell: c })); // put the hand's stack down
    await tap(point({ key: kind }));
    s = await state(kind);
    check(
      s.worn === null && s.pack[s.held] === dyed,
      `${kind}: an empty hand takes it off into the hand (${s.said})`,
    );
    check(s.scenes.includes("pack"), `${kind}: the Pack stays open`);
    await tap(point({ cell: (await state(kind)).held })); // empty the hand
  }

  // A wrong item: the plain hat on the shirt slot, and a hat on a ring slot.
  let s = await state("hat");
  await tap(point({ cell: s.pack.indexOf(PIECES.hat[0]) }));
  for (const key of ["shirt", 0]) {
    await tap(point({ key }));
    const said = (await state("hat")).said;
    check(said === "That does not go there.", `a hat on slot ${key}: ${said}`);
  }

  // By a dragged finger.
  await closeAll();
  await openPack();
  const cdp = await p.context().newCDPSession(p);
  const finger = (type, at) =>
    cdp.send("Input.dispatchTouchEvent", {
      type,
      touchPoints: at ? [{ x: at[0], y: at[1] }] : [],
    });
  s = await state("hat");
  const from = await point({ cell: s.pack.indexOf(PIECES.hat[1]) });
  const to = await point({ key: "hat" });
  await finger("touchStart", from);
  for (let i = 1; i <= 5; i++) {
    await finger("touchMove", [
      from[0] + ((to[0] - from[0]) * i) / 5,
      from[1] + ((to[1] - from[1]) * i) / 5,
    ]);
    await sleepMs(80);
  }
  await finger("touchEnd");
  await sleepMs(500);
  s = await state("hat");
  check(s.worn === PIECES.hat[1], `a dragged hat goes on (${s.worn})`);

  // By keyboard: arrows to the stack, Enter, down to the slot, Enter.
  await closeAll();
  await ev(() => {
    const g = window.__game.registry.get("state");
    for (const kind of ["hat", "shirt", "pants"]) {
      const item = g.wardrobe.setWorn(kind, undefined);
      if (item) g.inventory.add(item, 1);
    }
  });
  const key = async (k, n = 1) => {
    for (let i = 0; i < n; i++) {
      await p.keyboard.press(k);
      await sleepMs(120);
    }
  };
  /** From anywhere to pack cell `i`. */
  const walk = async (i) => {
    await key("ArrowUp", 6);
    const at = await ev(() => window.__game.scene.getScene("pack").cursor);
    const d = Math.floor(i / 12) - Math.floor(at / 12);
    await key(d > 0 ? "ArrowDown" : "ArrowUp", Math.abs(d));
    const x = (i % 12) - (at % 12);
    await key(x > 0 ? "ArrowRight" : "ArrowLeft", Math.abs(x));
  };
  /** From the pack down to the hat (0), shirt (1) or trousers (2) slot. */
  const down = async (row) => {
    const at = await ev(() => window.__game.scene.getScene("pack").cursor);
    await key("ArrowDown", 3 - Math.floor(at / 12) + row);
  };
  await openPack();
  let row = 0;
  for (const [kind, [plain, dyed]] of Object.entries(PIECES)) {
    s = await state(kind);
    const a = s.pack.indexOf(plain);
    const c = s.pack.indexOf(dyed);
    await walk(a);
    await key("Enter");
    await down(row);
    await key("Enter");
    s = await state(kind);
    check(s.worn === plain, `${kind}: by keyboard it goes on (${s.said})`);
    await walk(c);
    await key("Enter");
    await down(row);
    await key("Enter");
    s = await state(kind);
    check(
      s.worn === dyed && s.pack[c] === plain && s.held === c,
      `${kind}: by keyboard it swaps`,
    );
    await walk(c);
    await key("Enter");
    await down(row);
    await key("Enter");
    s = await state(kind);
    check(
      s.worn === null && s.pack[s.held] === dyed,
      `${kind}: by keyboard it comes off (${s.said})`,
    );
    await walk(s.held);
    await key("Enter");
    row++;
  }

  // The picture: all three on, dyed, with the plain hat in the hand. Trash asks first.
  for (const [kind, [, dyed]] of Object.entries(PIECES)) {
    s = await state(kind);
    await tap(point({ cell: s.pack.indexOf(dyed) }));
    await tap(point({ key: kind }));
  }
  s = await state("hat");
  await tap(point({ cell: s.pack.indexOf(PIECES.hat[0]) }));
  await tap(kit.label("pack", "Trash"));
  s = await state("hat");
  check(
    s.pack.includes(PIECES.hat[0]) && s.said.startsWith("Destroy "),
    `Trash on a hat asks first: ${s.said}`,
  );
  mkdirSync(OUT, { recursive: true });
  await p.screenshot({
    path: `${OUT}/pack-wear.png`,
    clip: { x: 30, y: 50, width: 900, height: 450 },
  });
  check(errs.length === 0, `no page errors ${errs.join("; ")}`);
} finally {
  await b.close();
}
process.exit(bad ? 1 : 0);
