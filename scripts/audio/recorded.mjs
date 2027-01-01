// Recipes for the recorded effects and ambient loops (note 107). Data only: which part of which source
// recording makes each file. `ingest-recorded.mjs` renders them. A source is a Freesound id; its title,
// author and licence are in `recorded-sources.json`.
//
// Layer: [source, at (s), length (s), { g dB, t start in the mix, hp, lp Hz, r playback rate, fi, fo ms }].
// Every layer is set to the same peak first, so `g` is the balance between layers.
// Note: ["note", instrument, midi, { g, t, d length }], played from real harp, marimba, glockenspiel and
// recorder samples, so the short tunes are composed, not synthesised.
// `db` is the level in the game at full volume (loudest 100 ms, ear weighted), so the numbers compare
// directly: steps -37, menus about -30, tools about -23, the rare big moments -20 to -17.

const n = (inst, midi, t, g = 0, d = 2.5) => ["note", inst, midi, { t, g, d }];
/** Notes one after another, `gap` seconds apart; a chord is an inner list. */
const run = (inst, notes, gap, { t = 0, g = 0, d = 2.5 } = {}) =>
  notes.flatMap((m, i) => [m].flat().map((k) => n(inst, k, t + i * gap, g, d)));

/** Sampled instruments: source id by midi note (measured, not read from the titles). */
// prettier-ignore
export const INSTRUMENTS = {
  harp: {
    45: 373555, 48: 373562, 52: 373567,
    55: 373572, 59: 373559, 62: 373565, 65: 373570, 69: 373556, 72: 373563,
    76: 373568, 79: 373573, 83: 373560, 
  },
  marimba: { 59: 373577, 65: 373583, 72: 373580, 79: 373586, },
  glock: { 84: 373364, 91: 373368, 96: 373365, },
  recorder: { 83: 242024, 86: 242027 },
  // The same alto recorder an octave down, for the cart.
  alto: { 67: 242035, 72: 242030, 83: 242024, 86: 242027 },
};

const swish = (src, o = {}) => [src, 0, 0.45, { hp: 110, lp: 5000, ...o }];
const boot = (at, o = {}) => [353799, at, 0.34, { lp: 3200, ...o }];
const thud = (o = {}) => [389999, 0.85, 0.3, { lp: 700, ...o }];

// prettier-ignore
export const SFX = {
  // Menus: quiet wood and paper.
  "ui.click": { db: -29, pitch: 0.04, v: [[[406270, 0, 0.12, { lp: 3500 }]]] },
  "ui.move": { db: -36, pitch: 0.06, v: [[[406270, 0, 0.07, { lp: 2200, r: 1.25 }]]] },
  "ui.open": { db: -30, v: [[[428338, 1.36, 0.36, { hp: 250, lp: 4500 }], [406270, 0, 0.12, { lp: 2500, g: -10, t: 0.16 }]]] },
  "ui.close": { db: -31, v: [[[428338, 0.2, 0.28, { hp: 250, lp: 4500 }], [369710, 0, 0.16, { lp: 1200, g: -7, t: 0.14 }]]] },
  "ui.confirm": { db: -27, v: [[[406270, 0, 0.16, { lp: 3000 }], [406270, 0, 0.22, { lp: 3500, r: 1.26, t: 0.09 }]]] },
  "ui.error": { db: -28, v: [[[369710, 0, 0.16, { lp: 900, r: 0.8 }], [369710, 0, 0.2, { lp: 800, r: 0.7, t: 0.13, g: -2 }]]] },
  "ui.notify": { db: -25, v: [run("marimba", [72, 76], 0.13, { d: 0.9 })] },
  "ui.tab": { db: -32, pitch: 0.05, v: [[[428338, 1.42, 0.24, { hp: 300, lp: 4500, r: 1.1 }]]] },
  "ui.toggle": { db: -30, pitch: 0.02, v: [[[406270, 0, 0.12, { lp: 2800, r: 1.12 }]]] },
  "ui.levelup": { db: -20, v: [[...run("harp", [60, 64, 67, 72, 76, 79], 0.11), ...run("harp", [[72, 84]], 1, { t: 0.78, d: 2.4 }), n("glock", 96, 0.8, -14, 2)]] },

  // Tools.
  "tool.hoe": { db: -23, pitch: 0.06, v: [0.3, 1.28, 2.24].map((at) => [boot(at, { r: 0.8 }), thud({ g: -3 })]) },
  "tool.water": { db: -26, pitch: 0.05, v: [[[210427, 0.02, 0.62, { hp: 200, lp: 7000, fo: 220 }]], [[210428, 0.35, 0.62, { hp: 200, lp: 7000, fo: 220 }]], [[210427, 0.7, 0.62, { hp: 200, lp: 7000, fo: 220 }]]] },
  "tool.fill": { db: -25, v: [[[423488, 5, 1.05, { hp: 150, lp: 7000, fi: 60, fo: 260 }], [166315, 0, 0.4, { g: -5, t: 0.75 }]]] },
  "tool.axe": { db: -22, pitch: 0.05, v: [0.36, 5.96, 12.02].map((at) => [[386222, at, 0.5, { lp: 6000, fo: 200 }], thud({ g: -6, t: 0.03 })]) },
  "tool.pickaxe": { db: -23, pitch: 0.05, v: [[422756, 0.02], [422762, 0.02], [422756, 0.5]].map(([s, at], i) => [[s, at, 0.1, { hp: 120 }], [389692, [1.07, 2.17, 2.9][i], 0.12, { lp: 6000, r: 0.55, g: -7 }], [381156, 0.3 + i * 0.08, 0.22, { lp: 4000, g: -12, t: 0.05, fo: 120 }]]) },
  "tool.scythe": { db: -25, pitch: 0.06, v: [[254866, 2.52, 0.12], [254866, 3.72, 0.55], [254866, 6.6, 1.2]].map(([s, at, leaf]) => [[s, at, 0.32, { hp: 200, lp: 6000 }], [411148, leaf, 0.26, { hp: 300, lp: 6000, g: -5, t: 0.08 }]]) },
  "tool.swing": { db: -29, pitch: 0.08, v: [[swish(75540)], [swish(75541)], [swish(75542)]] },

  // Fishing.
  "fish.cast": { db: -25, v: [[swish(75536), [162804, 0.05, 0.5, { lp: 5000, g: -15, t: 0.14 }], [166317, 0, 0.5, { g: -4, t: 0.72 }]]] },
  "fish.reel": { db: -34, pitch: 0.06, v: [[162804, 0.05], [162804, 0.15], [162807, 0.04]].map(([s, at]) => [[s, at, 0.11, { lp: 5000 }]]) },
  "fish.bite": { db: -19, v: [[[166316, 0.09, 0.26, {}], [398039, 0.1, 0.4, { g: -5, t: 0.08 }], [369710, 0, 0.14, { lp: 1200, g: -6, t: 0.02 }]]] },
  "fish.splash": { db: -26, pitch: 0.08, v: [[[398038, 0.14, 0.55, { fo: 250 }]], [[398039, 0.1, 0.55, { fo: 250 }]], [[390005, 0.2, 0.55, { fo: 250, lp: 7000 }]]] },
  "fish.catch": { db: -21, v: [[[398038, 0.14, 0.5, { g: -8, fo: 250 }], ...run("harp", [67, 71, 74, 79], 0.1, { t: 0.18, d: 2 })]] },
  "fish.lost": { db: -26, v: [[[398039, 0.1, 0.4, { g: -8, fo: 200 }], ...run("marimba", [64, 60], 0.17, { t: 0.1, d: 0.8 })]] },

  // Farm and items.
  "crop.plant": { db: -26, pitch: 0.07, v: [0.68, 3.18, 4.17].map((at) => [boot(at, { lp: 2400, r: 0.9 })]) },
  "crop.harvest": { db: -24, pitch: 0.06, v: [[0.1, 0.1], [1.59, 0.5], [2.45, 1.1]].map(([at, leaf]) => [[174941, at, 0.14, { hp: 200, lp: 5000 }], [411148, leaf, 0.28, { hp: 300, lp: 6500, g: -4, t: 0.03 }]]) },
  "forage.pick": { db: -26, pitch: 0.07, v: [[[235754, 0.05, 0.36, { lp: 6000 }]], [[235755, 0.12, 0.36, { lp: 6000 }]], [[235754, 0.42, 0.36, { lp: 6000 }]]] },
  "item.pickup": { db: -29, pitch: 0.06, v: [[1, 1], [1.12, 1.1], [0.9, 1.2]].map(([a, b]) => [[389170, 0.12, 0.2, { hp: 120, r: a }], [406270, 0, 0.09, { lp: 2500, r: b, g: -6, t: 0.05 }]]) },
  "item.drop": { db: -30, pitch: 0.06, v: [[[340567, 0.02, 0.18, { lp: 1500, hp: 90 }]]] },
  "world.place": { db: -25, pitch: 0.05, v: [0.02, 0.43, 1.26].map((at) => [[340567, at, 0.26, { lp: 2500, hp: 70 }], [406270, 0, 0.14, { lp: 2500, r: 0.8, g: -6 }]]) },
  "chest.open": { db: -25, v: [[[413284, 1.24, 0.55, { hp: 90, lp: 5000, fo: 200 }], [406270, 0, 0.16, { lp: 1800, r: 0.75, g: -8, t: 0.3 }]]] },
  "chest.close": { db: -25, v: [[[413284, 5.56, 0.32, { hp: 60, lp: 4000 }], [369710, 0, 0.18, { lp: 900, r: 0.75, g: -5 }]]] },
  "tree.fall": { db: -19, v: [[[257650, 1.5, 0.7, { lp: 6000 }], [257650, 3.39, 2.1, { lp: 6000, t: 0.45, fo: 700 }], thud({ r: 0.7, g: -1, t: 1.35 })]] },
  "sprinkler.run": { db: -30, v: [[[210428, 0.2, 0.95, { hp: 700, lp: 6500, fi: 120, fo: 450 }]]] },

  // Money: a few real coins, not a till.
  "money.sell": { db: -25, pitch: 0.04, v: [[[400112, 0.02, 0.48, { lp: 7000 }]], [[400113, 0.08, 0.6, { lp: 7000 }]], [[167564, 0, 0.36, { lp: 6000 }]]] },
  "money.bin": { db: -25, v: [[[340567, 0.84, 0.3, { lp: 1800, hp: 60 }], [411148, 0.5, 0.25, { lp: 4000, g: -10, t: 0.02 }]]] },
  "money.buy": { db: -26, v: [[[407143, 0.45, 0.75, { lp: 7000, fo: 250 }], [389170, 0.12, 0.25, { hp: 120, g: -6, t: 0.3 }]]] },

  // Footsteps: very quiet, short, dull.
  "step.grass": { db: -30, pitch: 0.08, gainJitter: 0.12, v: [0.07, 0.33, 0.58, 0.84].map((at) => [[411148, at, 0.2, { hp: 120, lp: 4200, fi: 15, fo: 90 }]]) },
  "step.dirt": { db: -30, pitch: 0.08, gainJitter: 0.12, v: [0.3, 1.28, 3.18, 4.14].map((at) => [boot(at, { lp: 2600 })].map(([s, a, , o]) => [s, a, 0.2, { ...o, fo: 90 }])) },
  "step.wood": { db: -30, pitch: 0.06, gainJitter: 0.12, v: [0.05, 0.97, 2.35, 3.47].map((at) => [[405114, at, 0.2, { hp: 60, lp: 3000, fo: 90 }]]) },
  "step.stone": { db: -30, pitch: 0.06, gainJitter: 0.12, v: [[422756, 0.02], [422762, 0.02], [422756, 0.5]].map(([s, at]) => [[s, at, 0.1, { hp: 90, lp: 3500, fo: 50 }]]) },
  "step.sand": { db: -31, pitch: 0.08, gainJitter: 0.12, v: [0.26, 0.72, 1.23, 2.33].map((at) => [[187381, at, 0.24, { hp: 150, lp: 3500, fi: 20, fo: 110 }]]) },
  "step.water": { db: -30, pitch: 0.08, gainJitter: 0.12, v: [204013, 204014, 204017].map((s) => [[s, 0, 0.32, { lp: 5000, fo: 160 }]]) },

  // Doors.
  "door.open": { db: -25, pitch: 0.04, v: [[[381865, 1.25, 0.95, { lp: 5000, fo: 250 }]], [[153558, 0.38, 0.6, { lp: 5000, fo: 200 }]]] },
  "door.close": { db: -25, pitch: 0.04, v: [[[117614, 0.24, 0.55, { lp: 4000, fo: 250 }]], [[153558, 2.36, 0.6, { lp: 4000, fo: 250 }]], [[413272, 0.63, 0.55, { lp: 4000, fo: 250 }]]] },
  "door.locked": { db: -25, v: [[[370732, 0.33, 0.6, { hp: 90, lp: 5000, fo: 250 }]]] },
  "door.shop": { db: -26, v: [[[378274, 1.82, 1.3, { hp: 400, lp: 4500, r: 0.75, fo: 700 }], [153558, 0.38, 0.4, { lp: 3000, g: -5 }]]] },

  // Combat and mines: thumps and puffs, no shouts.
  "combat.swing": { db: -27, pitch: 0.08, v: [[swish(75536)], [swish(192053)], [swish(192054)]] },
  "combat.hit": { db: -22, pitch: 0.07, v: [[[348243, 0, 0.22, { lp: 3500 }]], [[346692, 0.47, 0.26, { lp: 3500 }]], [[389999, 0.86, 0.26, { lp: 2500 }]]] },
  "enemy.hurt": { db: -24, pitch: 0.1, v: [[1, 0.17], [0.86, 0.17], [1.15, 0.2]].map(([r, at]) => [[148972, at, 0.24, { hp: 200, lp: 5000, r }], thud({ g: -4 })]) },
  "enemy.die": { db: -23, pitch: 0.07, v: [[1, 235754], [0.88, 235755]].map(([r, leaf]) => [[242867, 0.24, 0.32, { hp: 150, lp: 5000, r }], [leaf, 0.1, 0.4, { lp: 5000, g: -7, t: 0.08 }], thud({ g: -4 })]) },
  "player.hurt": { db: -22, pitch: 0.05, v: [1.1, 1, 1.22].map((r) => [[346692, 0.47, 0.26, { lp: 2000, r }], [389170, 0.1, 0.3, { hp: 120, g: -5, t: 0.04 }]]) },
  "player.die": { db: -21, v: [[[346692, 0.47, 0.4, { lp: 1500, r: 0.85, g: -2 }], ...run("harp", [64, 60, 57, 52], 0.34, { t: 0.35, d: 2.8 })]] },
  "bomb.fuse": { db: -28, v: [[[140715, 0.12, 1.1, { hp: 400, lp: 6000, fo: 250 }]]] },
  "bomb.boom": { db: -18, v: [[[242013, 0, 1.9, { hp: 35, lp: 2500, fi: 2, fo: 1100 }], [381156, 0.15, 0.6, { lp: 3000, g: -14, t: 0.2, fo: 300 }], thud({ r: 0.6 })]] },
  "mine.stairs": { db: -26, v: [[[233065, 3.4, 1.35, { hp: 90, lp: 4500, fo: 250 }]]] },
  "mine.rock": { db: -23, pitch: 0.06, v: [[0.16, 1], [0.3, 0.85], [0.46, 0.75]].map(([at, r]) => [[381156, at, 0.36, { lp: 4500, r, fo: 200 }], [166509, 0, 0.14, { hp: 60, lp: 1800, g: -1 }]]) },
  "mine.ladder": { db: -26, v: [[[386695, 0.3, 1, { hp: 60, lp: 4000, fo: 200 }], [406270, 0, 0.14, { lp: 1800, r: 0.8, g: -1 }], [406270, 0, 0.14, { lp: 1800, r: 0.72, g: -2, t: 0.54 }]]] },
  "mine.ore": { db: -23, pitch: 0.05, v: [0.39, 1.48, 2.56].map((at, i) => [[389692, at, 0.2, { lp: 7000, r: 0.7 }], [381156, 0.3 + i * 0.07, 0.24, { lp: 4000, g: -8, t: 0.03, fo: 120 }], thud({ g: -6 })]) },
  "mine.geode": { db: -22, v: [[[164472, 0.15, 0.4, { lp: 5000 }], ...run("glock", [91, 96], 0.12, { t: 0.2, g: -13, d: 1.2 })]] },

  // Animals: calm ones.
  "animal.cluck": { db: -27, pitch: 0.08, v: [[[233093, 0.31, 0.42, { hp: 200, lp: 5000 }]], [[233097, 1.14, 0.42, { hp: 200, lp: 5000 }]], [[120582, 0.3, 0.5, { hp: 200, lp: 5000 }]]] },
  "animal.moo": { db: -26, pitch: 0.06, v: [[[177253, 1.25, 1.05, { hp: 70, lp: 3500, fi: 60, fo: 150 }]], [[177253, 3.7, 1.45, { hp: 70, lp: 3500, fi: 60, fo: 150 }]], [[233141, 0.35, 0.9, { hp: 70, lp: 3500, fi: 40, fo: 200 }]]] },
  "animal.baa": { db: -27, pitch: 0.07, v: [[[28326, 0.1, 1.05, { hp: 200, lp: 4500, fi: 40, fo: 200 }]], [[103411, 0.05, 0.9, { hp: 250, lp: 4500, fi: 40, fo: 200 }]], [[103412, 0.05, 0.82, { hp: 250, lp: 4500, fi: 40, fo: 200 }]]] },
  "animal.chirp": { db: -31, pitch: 0.1, v: [[184870, 0.42, 0.3], [184870, 0.98, 0.34], [393655, 0.02, 0.34]].map(([s, at, d]) => [[s, at, d, { hp: 1500, lp: 7000, fi: 15, fo: 80 }]]) },
  "animal.oink": { db: -27, pitch: 0.08, v: [[[233183, 0.3, 0.2, { hp: 120, lp: 4500 }]], [[233147, 0.32, 0.22, { hp: 120, lp: 4500 }]], [[233183, 1.36, 0.22, { hp: 120, lp: 4500 }]]] },
  "animal.horse": { db: -26, pitch: 0.05, v: [[[397236, 0.42, 0.55, { hp: 90, lp: 4500, fi: 30, fo: 180 }]], [[397236, 1.94, 0.5, { hp: 90, lp: 4500, fi: 30, fo: 180 }]]] },
  "animal.pet": { db: -30, pitch: 0.06, v: [[[381324, 0.05, 0.6, { hp: 200, lp: 3500, fi: 40, fo: 200 }]], [[381324, 0.18, 0.55, { hp: 200, lp: 3500, r: 0.9, fi: 40, fo: 200 }]]] },

  // Cooking, crafting, eating.
  "cook.sizzle": { db: -28, v: [[[405755, 1.4, 1.4, { hp: 200, lp: 7000, fo: 600 }]]] },
  "cook.done": { db: -22, v: [[[406270, 0, 0.14, { lp: 2500, g: -4 }], ...run("marimba", [67, 72, 76], 0.11, { t: 0.05, d: 1.1 })]] },
  "craft.tap": { db: -25, pitch: 0.06, v: [0, 0.32, 0.61].map((at) => [[17012, at, 0.24, { hp: 100, lp: 4000, fo: 120 }]]) },
  "craft.done": { db: -21, v: [[[17012, 0.91, 0.24, { hp: 100, lp: 3500, g: -4 }], ...run("harp", [67, 72, 76], 0.1, { t: 0.14, d: 1.8 })]] },
  "machine.start": { db: -27, v: [[[340567, 0.43, 0.24, { lp: 2000, hp: 70 }], [162804, 0.05, 0.5, { lp: 4000, g: -8, t: 0.12 }]]] },
  "machine.done": { db: -25, v: [[[406270, 0, 0.14, { lp: 2500, g: -4 }], n("glock", 84, 0.05, -5, 1.4)]] },
  eat: { db: -27, pitch: 0.07, v: [1.17, 1.95, 2.79].map((at) => [[379343, at, 0.3, { hp: 150, lp: 4500, fo: 120 }]]) },
  drink: { db: -27, pitch: 0.06, v: [0.1, 0.99, 1.93].map((at) => [[418853, at, 0.36, { hp: 80, lp: 4000, fo: 100 }]]) },

  // Hall and people: real harp, a little glockenspiel, bells.
  "bundle.item": { db: -22, v: [[[340567, 0.02, 0.22, { lp: 1800, hp: 70, g: -5 }], ...run("harp", [72, 79], 0.11, { t: 0.05, d: 1.4 })]] },
  "bundle.complete": { db: -17.5, v: [[...run("harp", [48, 55, 60, 64, 67, 72, 76, 79], 0.1, { d: 3 }), ...run("harp", [[53, 69, 77], [55, 71, 79], [48, 64, 72, 84]], 0.42, { t: 1.0, d: 3 }), ...run("glock", [89, 91, 96], 0.42, { t: 1.0, g: -13 })]] },
  "gift.give": { db: -25, v: [[[344597, 1.86, 0.5, { hp: 150, lp: 6000 }], [389170, 0.12, 0.26, { hp: 120, g: -6, t: 0.3 }]]] },
  "gift.loved": { db: -19.5, v: [[...run("harp", [65, 69, 72, 76, 81], 0.13, { d: 2.6 }), n("harp", 77, 0.8, -1, 2.4), n("glock", 93, 0.82, -14, 1.8)]] },
  "heart.up": { db: -21, v: [[...run("harp", [69, 76], 0.16, { d: 1.8 }), n("glock", 88, 0.32, -13, 1.4)]] },
  "event.start": { db: -21, v: [run("harp", [45, 52, 57, 60, 64, [69, 72]], 0.34, { d: 3.2 })] },
  "marriage.accept": { db: -18, v: [[...run("harp", [53, 60, 65, 69, 72, 77], 0.16, { d: 3 }), ...run("harp", [[58, 65, 74], [60, 67, 76], [53, 65, 69, 77]], 0.55, { t: 1.2, d: 3.2 }), n("glock", 89, 2.32, -13, 2.4)]] },
  "wedding.bells": { db: -21, v: [[1.335, 1.189, 1.06, 1, 1.335, 1.189, 1.06, 1].map((r, i) => [219047, 0.09, 2.4, { hp: 150, lp: 5000, r, t: i * 0.38, fo: 1500, g: i % 4 ? -2 : 0 }])] },
  mail: { db: -25, v: [[[344597, 2.86, 0.3, { hp: 150, lp: 6000 }], [406270, 0, 0.16, { lp: 2000, r: 0.8, g: -5, t: 0.24 }]]] },

  // The day.
  "day.start": { db: -22, v: [[[268018, 0.72, 1.75, { hp: 300, lp: 3000, g: -13, fi: 60, fo: 300 }], ...run("harp", [55, 62, 67, 71, 74], 0.3, { t: 1.1, d: 3.2 }), n("harp", 79, 2.75, -3, 3)]] },
  "day.end": { db: -23, v: [run("harp", [74, 71, 67, 62, [55, 59]], 0.42, { d: 3.4 })] },
  "bed.sleep": { db: -27, v: [[[396429, 0.78, 0.6, { hp: 90, lp: 3000, fi: 60, fo: 250 }], thud({ g: -7, t: 0.35 })]] },
  "clock.chime": { db: -29, v: [[[84461, 12.15, 2.6, { hp: 150, lp: 5000, fo: 1500 }]]] },
  "festival.start": { db: -19, v: [[...run("recorder", [79, 83, 86], 0.17, { d: 0.24 }), n("recorder", 91, 0.51, 0, 0.7), ...run("harp", [[55, 67], [59, 71], [55, 67, 74]], 0.255, { g: -3, d: 1.8 }), ...[0, 0.17, 0.34, 0.51].map((t) => [375696, 0.01, 0.3, { g: -8, t }])]] },
  "festival.cheer": { db: -26, v: [[[138113, 0.1, 1.9, { hp: 150, lp: 5500, fi: 40, fo: 900 }]], [[160512, 0.6, 2, { hp: 150, lp: 5500, fi: 150, fo: 900 }]]] },
  "weather.thunder": { db: -21, v: [[187772, 9.4, 5], [195522, 5.3, 5], [243757, 4.4, 5]].map(([s, at, d]) => [[s, at, d, { hp: 30, lp: 1800, fi: 30, fo: 2600 }]]) },
  // The lantern box (note 157): The Lamplighter. Its tune is D major, and so are the notes here.
  // These ids have no synthesised fallback, so each names its own `cooldownMs`.
  "lantern.jump": { db: -34, pitch: 0.05, gainJitter: 0.1, cooldownMs: 60, v: [[0.6, 1.15], [0.9, 1.25], [1.3, 1.05]].map(([leaf, r]) => [[389170, 0.14, 0.18, { hp: 150, lp: 3000, r, fi: 12, fo: 90 }], [411148, leaf, 0.14, { hp: 250, lp: 3500, g: -9, fi: 10, fo: 80 }]]) },
  "lantern.land": { db: -36, pitch: 0.06, gainJitter: 0.1, cooldownMs: 60, v: [2.3, 3.22, 4.2].map((at) => [[353799, at, 0.18, { lp: 2000, r: 0.95, fo: 90 }], thud({ g: -8 })]) },
  "lantern.oil": { db: -28, pitch: 0.03, cooldownMs: 60, v: [[1.45, 1.3], [0.43, 1.5]].map(([at, r]) => [[235496, at, 0.3, { hp: 300, lp: 6000, r, fo: 160 }], [166317, 0.2, 0.12, { lp: 4000, g: -7, t: 0.06 }]]) },
  "lantern.moth": { db: -26, cooldownMs: 60, v: [[[120107, 0.3, 0.45, { hp: 500, lp: 5000, g: -9, fi: 60, fo: 200 }], n("glock", 86, 0.05, -3, 1.2), n("glock", 93, 0.17, -7, 1.1)]] },
  "lantern.life": { db: -21, cooldownMs: 500, v: [[...run("harp", [62, 66, 69, 74], 0.11, { d: 1.8 }), n("harp", 78, 0.48, 0, 2), n("glock", 86, 0.5, -11, 1.6)]] },
  // The best moment: a match, then the light opens as a rolled D chord.
  "lantern.lamp": { db: -19, cooldownMs: 500, v: [[[189299, 0.76, 0.8, { hp: 300, lp: 5500, g: -13, fi: 10, fo: 350 }], ...run("harp", [50, 57, 62, 66, 69, 74], 0.075, { t: 0.14, d: 2.8 }), n("glock", 86, 0.62, -12, 2), n("glock", 93, 0.8, -16, 1.8)]] },
  "lantern.flame-out": { db: -26, cooldownMs: 300, v: [[[242867, 0.24, 0.42, { hp: 90, lp: 3500, fi: 25, fo: 220 }]]] },
  "lantern.out-of-lives": { db: -23, cooldownMs: 1000, v: [[...run("harp", [69, 66, 62], 0.38, { d: 2 }), ...run("harp", [[50, 57, 66]], 1, { t: 1.22, g: -3, d: 2.6 })]] },
  "lantern.all-lamps": { db: -18, cooldownMs: 2000, v: [[...run("harp", [62, 66, 69, 74, 66, 69, 74, 78], 0.1, { d: 1.6 }), ...run("harp", [[55, 67, 71, 74], [57, 69, 73, 76]], 0.42, { t: 0.86, d: 2.2 }), ...run("harp", [[50, 62, 69, 74, 78]], 1, { t: 1.72, d: 3 }), ...run("glock", [91, 88, 86], 0.42, { t: 0.86, g: -12, d: 1.8 }), n("glock", 93, 1.9, -16, 1.6)]] },
  "lantern.wind": { db: -30, pitch: 0.04, cooldownMs: 800, v: [0.9, 6.2].map((at) => [[424740, at, 1.8, { hp: 120, lp: 3000, fi: 600, fo: 900 }]]) },
  "lantern.crack": { db: -26, pitch: 0.05, cooldownMs: 200, v: [[1, 0.9], [0.86, 1.05]].map(([r, r2]) => [[164472, 0.06, 0.24, { hp: 120, lp: 5500, r }], [164472, 0.06, 0.2, { hp: 120, lp: 4500, r: r2, g: -5, t: 0.16 }], [381156, 0.14, 0.5, { lp: 2500, r: 0.7, g: -6, t: 0.2, fo: 250 }]]) },
  "lantern.lever": { db: -24, cooldownMs: 300, v: [[[406270, 0, 0.16, { lp: 2000, r: 0.7, g: -3 }], [162807, 0.06, 0.26, { hp: 200, lp: 3500, r: 0.8, g: -10, t: 0.12 }], [369710, 0, 0.3, { lp: 1500, r: 0.65, t: 0.42 }], [340567, 0.02, 0.24, { lp: 1200, hp: 60, g: -4, t: 0.43 }]]] },
  // The Runaway Cart (note 171): light and wooden, its pitched notes in G major.
  "cart.hop": { db: -33, pitch: 0.06, gainJitter: 0.1, cooldownMs: 60, v: [[1.35, 0.5], [1.5, 1.3]].map(([r, leaf]) => [[369710, 0, 0.14, { hp: 200, lp: 2800, r, fo: 60 }], [411148, leaf, 0.12, { hp: 400, lp: 3500, g: -11, t: 0.01, fi: 10, fo: 70 }]]) },
  "cart.land": { db: -35, pitch: 0.06, gainJitter: 0.1, cooldownMs: 60, v: [0.85, 0.95, 1.05].map((r) => [[369710, 0, 0.16, { lp: 1600, r, fo: 80 }], thud({ g: -6 })]) },
  "cart.land-smooth": { db: -30, cooldownMs: 120, v: [[[369710, 0, 0.16, { lp: 1600, g: -4, fo: 80 }], n("marimba", 79, 0.03, 0, 0.6), n("marimba", 83, 0.11, -2, 0.7)]] },
  "cart.land-hard": { db: -26, pitch: 0.05, cooldownMs: 200, v: [[[349268, 0.29, 0.6, { hp: 90, lp: 4500, fo: 200 }], thud({ g: -2 })]] },
  "cart.carrot": { db: -33, pitch: 0.08, gainJitter: 0.12, cooldownMs: 40, v: [[0.08, 0.13], [1.18, 0.11], [1.96, 0.1], [3.62, 0.08]].map(([at, len]) => [[379343, at, len, { hp: 350, lp: 5500, fi: 3, fo: 40 }]]) },
  "cart.pie": { db: -26, cooldownMs: 200, v: [[thud({ g: -10 }), ...run("marimba", [67, 71, 74], 0.07, { d: 0.7 }), n("marimba", 79, 0.24, -1, 0.9)]] },
  "cart.life": { db: -21, cooldownMs: 500, v: [[...run("marimba", [67, 71, 74, 79], 0.09, { g: -3, d: 1 }), ...run("alto", [74, 79], 0.16, { t: 0.36, d: 0.22 }), n("alto", 83, 0.68, 0, 0.8), n("marimba", 67, 0.68, -3, 1.6)]] },
  "cart.bell": { db: -23, cooldownMs: 300, v: [[[396420, 0.34, 1.3, { hp: 300, lp: 6500, r: 0.972, fo: 800 }]]] },
  "cart.track-swing": { db: -27, cooldownMs: 300, v: [[[162807, 0.06, 0.28, { hp: 200, lp: 3500, r: 0.75, g: -6 }], [381865, 1.3, 0.5, { hp: 150, lp: 3000, g: -8, t: 0.08, fi: 40, fo: 180 }], [369710, 0, 0.3, { lp: 1800, r: 0.75, t: 0.5 }], [340567, 1.72, 0.22, { hp: 60, lp: 1200, g: -6, t: 0.5 }]]] },
  "cart.wheel-water": { db: -28, pitch: 0.05, cooldownMs: 250, v: [[398038, 0.02, 390005], [390005, 0.22, 398038]].map(([a, at, b]) => [[a, at, 0.55, { hp: 200, lp: 4500, fo: 250 }], [369710, 0, 0.2, { lp: 1200, r: 0.8, g: -7 }], [b, 0.25, 0.3, { hp: 500, lp: 4000, g: -12, t: 0.18, fi: 30, fo: 150 }]]) },
  "cart.chain": { db: -30, pitch: 0.05, cooldownMs: 250, v: [0.9, 0.8].map((r) => [[386173, 0.04, 0.46, { hp: 200, lp: 4500, r, fo: 160 }], [340567, 1.26, 0.18, { lp: 900, g: -9 }]]) },
  "cart.chain-snap": { db: -24, cooldownMs: 400, v: [[[164472, 0.06, 0.16, { hp: 150, lp: 5000 }], [340534, 0.12, 0.3, { hp: 250, lp: 5000, g: -3, t: 0.05, fo: 140 }], [386213, 0, 0.5, { hp: 200, lp: 4500, r: 0.85, g: -9, t: 0.14, fo: 200 }]]] },
  "cart.post": { db: -26, cooldownMs: 300, v: [[[162807, 0.06, 0.18, { hp: 300, lp: 3500, r: 1.1, g: -6 }], [406270, 0, 0.14, { lp: 3000, t: 0.16 }], n("marimba", 74, 0.2, -8, 0.6)]] },
  "cart.crash": { db: -19, cooldownMs: 600, v: [[[389999, 0.85, 0.3, { lp: 900 }], [349273, 0.44, 0.75, { hp: 80, lp: 5000, fo: 250 }], [349268, 0.29, 0.6, { hp: 100, lp: 4500, g: -5, t: 0.28, fo: 200 }], [340567, 0.42, 0.24, { lp: 1500, g: -6, t: 0.62 }], [369710, 0, 0.3, { lp: 2000, r: 1.2, g: -11, t: 0.86 }]]] },
  "cart.goat": { db: -24, pitch: 0.05, cooldownMs: 400, v: [[103413, 0, 0.62, 1.05], [103414, 0, 0.6, 1.1], [103410, 0, 0.5, 1.08]].map(([src, at, len, r]) => [[src, at, len, { hp: 220, lp: 5500, r, fi: 15, fo: 120 }]]) },
  // After a crash: one long, sliding complaint.
  "cart.goat-offended": { db: -23, cooldownMs: 800, v: [[[343025, 0.08, 0.92, { hp: 180, lp: 5000, r: 0.9, fi: 15, fo: 150 }]]] },
  "cart.over": { db: -23, cooldownMs: 1500, v: [[...run("alto", [74, 71], 0.34, { d: 0.32 }), n("alto", 67, 0.68, 0, 1), ...run("marimba", [62, 59], 0.34, { g: -4, d: 1 }), n("marimba", 55, 0.68, -2, 1.8), n("marimba", 59, 0.68, -6, 1.8)]] },
  // Into the hay: a soft rustle, then home on the key's own chord.
  "cart.win": { db: -19, cooldownMs: 2000, v: [[[235754, 0.06, 0.8, { hp: 300, lp: 4500, g: -8, fi: 20, fo: 300 }], thud({ g: -8 }), ...run("marimba", [67, 71, 74, 79, 74, 79], 0.11, { t: 0.18, g: -3, d: 1 }), ...run("alto", [79, 81, 83], 0.14, { t: 0.86, g: -2, d: 0.2 }), n("alto", 86, 1.3, 0, 1.1), ...run("marimba", [[55, 67, 71, 74]], 1, { t: 1.3, g: -4, d: 2 })]] },
  "cart.cellar": { db: -21, cooldownMs: 2000, v: [[[381865, 1.26, 0.86, { hp: 120, lp: 3500, g: -6, fi: 40, fo: 250 }], ...run("marimba", [62, 67, 69, 71, 74, 78], 0.12, { t: 0.55, g: -2, d: 1.1 }), n("alto", 79, 1.3, -2, 1.3), n("marimba", 55, 1.3, -5, 2), n("marimba", 83, 1.46, -6, 1)]] },
  achievement: { db: -19, v: [[...run("harp", [67, 71, 74], 0.1, { d: 2 }), n("harp", 79, 0.36, 0, 2.2), n("harp", 67, 0.36, -4, 2.2), n("glock", 91, 0.38, -13, 1.8)]] },
};

/** Loops: one long take each, cross faded into itself. `level` is LUFS. */
// prettier-ignore
export const AMBIENT = {
  birds: { src: 427085, at: 0.4, len: 23, hp: 900, lp: 7000, level: -31, gain: 0.5 },
  crickets: { src: 202749, at: 0.2, len: 15.8, hp: 1500, lp: 6500, level: -36, gain: 0.5 },
  rain: { src: 398741, at: 1.5, len: 20.5, hp: 120, lp: 8000, level: -29, gain: 0.6 },
  wind: { src: 424740, at: 0.6, len: 16.5, hp: 60, lp: 3500, level: -31, gain: 0.5 },
  waves: { src: 276535, at: 0.5, len: 27.5, hp: 80, lp: 6000, level: -30, gain: 0.6 },
  drip: { tame: true, src: 392668, at: 0.3, len: 19.2, hp: 200, lp: 6000, level: -34, gain: 0.55 },
  hearth: { tame: true, src: 418274, at: 0.2, len: 17.6, hp: 80, lp: 6000, level: -32, gain: 0.5 },
  // The cart's wheels (note 171): the scene plays it and sets pitch and volume by the cart's speed.
  "cart.roll": { tame: true, src: 403159, at: 3, len: 11, hp: 70, lp: 3500, level: -31, gain: 0.6 },
};
