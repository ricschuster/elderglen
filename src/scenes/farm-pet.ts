import { deckLift } from "../core/decklift";
import type Phaser from "phaser";
import { boxOverlaps } from "../core/creature-block";
import { asideTiles } from "../core/creature-block";
import { isFarmMap } from "../core/farmtypes";
import { dateOf } from "../core/calendar";
import { PET_IN_DEPTH, depthMinute, nightDepth } from "../core/clock";
import { HOUSE_MAP } from "../core/house";
import { bowlTile, petArrivesNow, petPet } from "../core/pet";
import { isRaining } from "../core/weather";
import arrival from "../content/pet-arrival.json";
import { PLAYER_ORIGIN_Y } from "./art-body";
import { PLAYER } from "./farm-consts";
import { VILLAGER_IDLE_FRAME, villagerKey } from "./art-people";
import { BOWL_KEY, PET_SHEET_KEY, paintBowl, paintPet } from "./art-pet";
import { FollowShadow } from "./shadows";
import { sortDepth, liftFigure } from "./depth";
import type { FarmScene } from "./FarmScene";

// The pet on the farm (note 122): wanders by day in fair weather, sleeps in the house at night and
// in the rain, can be petted, and arrives with the animal keeper on the first dry morning from day 3.

const WALK_SPEED = 22; // pixels per second
const WANDER_RADIUS = 4;

/** True once the night is `PET_IN_DEPTH` deep, so the pet goes in with the sky (note 129, ruling 10). */
export function petNight(g: FarmScene["state"]): boolean {
  const { day } = g;
  return (
    nightDepth(dateOf(day.clock.day).season, day.clock.minutes) >= PET_IN_DEPTH
  );
}

export interface PetActor {
  sprite: Phaser.GameObjects.Image;
  /** The soft ground shadow under it (note 125 step 3). */
  shadow?: FollowShadow;
  /** Where it was drawn, in pixels (feet). */
  x: number;
  y: number;
  /** Where it is walking to, as the pixel points still to pass. */
  route: { x: number; y: number }[];
  dir: "down" | "right" | "up" | "left";
  /** The scene time (ms) the current rest ends. */
  until: number;
  rest: "sit-down" | "sit-right" | "down-0";
  /** A place found indoors, once. */
  indoor?: { x: number; y: number };
  /** True when drawn in the house. */
  inHouse: boolean;
}

type PetWhere = "farm" | "house" | "away";

/** Where the pet is right now, for this map. */
function whereNow(farm: FarmScene): PetWhere {
  const g = farm.state;
  if (!g.pet.arrived || farm.net) return "away";
  const indoors = isRaining(g.weather) || petNight(g);
  if (indoors) return farm.mapId === HOUSE_MAP ? "house" : "away";
  return isFarmMap(farm.mapId) ? "farm" : "away";
}

function tileAtPx(farm: FarmScene, x: number, y: number) {
  const ts = farm.map.tileSize;
  return { x: Math.floor(x / ts), y: Math.floor((y - 1) / ts) };
}

/** The pet's current tile, when it is on this map and in sight. */
export function petTile(farm: FarmScene): { x: number; y: number } | undefined {
  const a = farm.petActor;
  return a ? tileAtPx(farm, a.x, a.y) : undefined;
}

/** What the pet holds for the player: its tile, and the one it is walking to. */
export function petTiles(farm: FarmScene): { x: number; y: number }[] {
  const a = farm.petActor;
  if (!a || farm.petScene) return [];
  const out = [tileAtPx(farm, a.x, a.y)];
  const n = a.route[0];
  if (n) {
    const t = tileAtPx(farm, n.x, n.y);
    if (t.x !== out[0]!.x || t.y !== out[0]!.y) out.push(t);
  }
  return out;
}

/**
 * Ask the pet to step one tile aside from `from` (the player's tile), as the player pushes it
 * (note 140 ruling 11). It also does so when it sits or sleeps in the house, and stays at the new
 * spot. `taken` marks tiles held by animals. "moving" while it walks, "stuck" with nowhere to go.
 */
export function movePetAside(
  farm: FarmScene,
  from: { x: number; y: number },
  taken: (x: number, y: number) => boolean,
): "ok" | "moving" | "stuck" {
  const a = farm.petActor;
  if (!a || farm.petScene) return "stuck";
  if (a.route.length > 0) return "moving";
  const at = tileAtPx(farm, a.x, a.y);
  const best = asideTiles(at, from).find(
    (t) =>
      freeFor(farm, t.x, t.y) &&
      !farm.tileBlockedNoHorse(t.x, t.y) &&
      !(t.x === from.x && t.y === from.y) &&
      !taken(t.x, t.y),
  );
  if (!best) return "stuck";
  const ts = farm.map.tileSize;
  a.route = [{ x: (best.x + 0.5) * ts, y: (best.y + 1) * ts - 1 }];
  if (a.inHouse) a.indoor = { ...best };
  a.until = farm.time.now + 3000;
  return "ok";
}

function freeFor(farm: FarmScene, x: number, y: number): boolean {
  const m = farm.map;
  if (x < 0 || y < 0 || x >= m.width || y >= m.height) return false;
  return !m.isBlocked(x, y) && !m.isPath(x, y) && !m.exitAt(x, y);
}

function pick(farm: FarmScene, a: PetActor): void {
  const ts = farm.map.tileSize;
  const home = bowlTile(farm.map) ?? farm.hereTile();
  const me = farm.hereTile();
  const from = tileAtPx(farm, a.x, a.y);
  for (let tries = 0; tries < 8; tries++) {
    const tx = home.x + Math.round((Math.random() * 2 - 1) * WANDER_RADIUS);
    const ty = home.y + Math.round((Math.random() * 2 - 1) * WANDER_RADIUS);
    if (!freeFor(farm, tx, ty) || (tx === me.x && ty === me.y)) continue;
    // An L route, x then y: every tile on it must be free.
    const pts: { x: number; y: number }[] = [];
    let ok = true;
    const sx = Math.sign(tx - from.x);
    for (let x = from.x + sx; sx !== 0 && x !== tx + sx; x += sx)
      pts.push({ x, y: from.y });
    const sy = Math.sign(ty - from.y);
    for (let y = from.y + sy; sy !== 0 && y !== ty + sy; y += sy)
      pts.push({ x: tx, y });
    for (const p of pts) if (!freeFor(farm, p.x, p.y)) ok = false;
    if (!ok || pts.length === 0) continue;
    a.route = pts.map((p) => ({ x: (p.x + 0.5) * ts, y: (p.y + 1) * ts - 1 }));
    return;
  }
}

function indoorSpot(farm: FarmScene): { x: number; y: number } {
  const me = farm.hereTile();
  const door = farm.map.entry("door") ?? me;
  for (let r = 2; r < 8; r++)
    for (const [dx, dy] of [
      [r, -r],
      [-r, -r],
      [r, 0],
      [-r, 0],
      [0, -r],
    ] as const) {
      const x = Math.floor(door.x) + dx;
      const y = Math.floor(door.y) + dy;
      if (x >= 0 && y >= 0 && x < farm.map.width && y < farm.map.height)
        if (!farm.map.isBlocked(x, y) && !farm.map.serviceAt(x, y))
          return { x, y };
    }
  return { x: Math.floor(door.x) + 1, y: Math.floor(door.y) - 1 };
}

function drop(farm: FarmScene): void {
  const a = farm.petActor;
  if (a) {
    a.sprite.destroy();
    a.shadow?.destroy();
  }
  farm.petActor = undefined;
}

/** Each frame: show, move and animate the pet and its bowl. */
function syncBowl(farm: FarmScene): void {
  const g = farm.state;
  const tile =
    g.pet.arrived && isFarmMap(farm.mapId) ? bowlTile(farm.map) : undefined;
  if (!tile) {
    farm.petBowl?.destroy();
    farm.petBowl = undefined;
    return;
  }
  const ts = farm.map.tileSize;
  if (!farm.petBowl) {
    paintBowl(farm);
    farm.petBowl = farm.add
      .image((tile.x + 0.5) * ts, (tile.y + 1) * ts - 1, BOWL_KEY, "empty")
      .setOrigin(0.5, 1);
    farm.uiCamera.ignore(farm.petBowl);
  }
  farm.petBowl
    .setFrame(g.pet.bowlFull ? "full" : "empty")
    .setDepth(sortDepth((tile.y + 1) * ts - 2));
}

export function syncPet(farm: FarmScene, dt: number): void {
  syncBowl(farm);
  const where = whereNow(farm);
  if (where === "away" || farm.petScene) {
    // The arrival scene draws its own pet until the name is given.
    if (where === "away") drop(farm);
    return;
  }
  const g = farm.state;
  const ts = farm.map.tileSize;
  let a = farm.petActor;
  if (a && a.inHouse !== (where === "house")) {
    drop(farm);
    a = undefined;
  }
  if (!a) {
    paintPet(farm, g.look.pet);
    paintBowl(farm);
    const sprite = farm.add
      .image(0, 0, PET_SHEET_KEY, "down-0")
      .setOrigin(0.5, 1);
    farm.uiCamera.ignore(sprite);
    a = {
      sprite,
      shadow: new FollowShadow(farm, 9, farm.uiCamera),
      x: 0,
      y: 0,
      route: [],
      dir: "down",
      until: 0,
      rest: "sit-down",
      inHouse: where === "house",
    };
    if (where === "house") {
      a.indoor = indoorSpot(farm);
      a.x = (a.indoor.x + 0.5) * ts;
      a.y = (a.indoor.y + 1) * ts - 1;
    } else {
      const b = bowlTile(farm.map) ?? farm.hereTile();
      const s = farm.petStart ?? { x: b.x, y: b.y + 1 };
      farm.petStart = undefined;
      a.x = (s.x + 0.5) * ts;
      a.y = (s.y + 1) * ts - 1;
    }
    farm.petActor = a;
  }
  const now = farm.time.now;
  const frame = Math.floor(now / 160) % 4;
  if (where === "house" && a.route.length === 0) {
    const night = petNight(g);
    a.sprite.setFlipX(false);
    a.sprite.setFrame(
      night
        ? Math.floor(now / 1200) % 2 === 0
          ? "sleep-0"
          : "sleep-1"
        : "sit-down",
    );
  } else if (a.route.length > 0) {
    // It never steps onto the player's tile: it turns back to the middle of the tile it is on.
    const me = farm.hereTile();
    const here = tileAtPx(farm, a.x, a.y);
    const next = tileAtPx(farm, a.route[0]!.x, a.route[0]!.y);
    if (
      (next.x === me.x && next.y === me.y) ||
      boxOverlaps(farm.pos, PLAYER, ts, next.x, next.y)
    )
      if (here.x !== next.x || here.y !== next.y)
        a.route = [{ x: (here.x + 0.5) * ts, y: (here.y + 1) * ts - 1 }];
    const t = a.route[0]!;
    const dx = t.x - a.x;
    const dy = t.y - a.y;
    const d = Math.hypot(dx, dy);
    const step = WALK_SPEED * dt;
    if (d <= step) {
      a.x = t.x;
      a.y = t.y;
      a.route.shift();
      if (a.route.length === 0) {
        a.until = now + 2500 + Math.random() * 5000;
        a.rest = (["sit-down", "sit-right", "down-0"] as const)[
          Math.floor(Math.random() * 3)
        ]!;
      }
    } else {
      a.x += (dx / d) * step;
      a.y += (dy / d) * step;
    }
    a.dir =
      Math.abs(dx) > Math.abs(dy)
        ? dx > 0
          ? "right"
          : "left"
        : dy > 0
          ? "down"
          : "up";
    a.sprite.setFlipX(a.dir === "left");
    a.sprite.setFrame(`${a.dir === "left" ? "right" : a.dir}-${frame}`);
  } else {
    a.sprite.setFrame(a.rest);
    if (now >= a.until) pick(farm, a);
  }
  a.sprite.setPosition(a.x, a.y).setDepth(sortDepth(a.y));
  const lift = deckLift(farm.map, a.x, a.y);
  liftFigure(a.sprite, 1, lift);
  a.shadow?.place(a.x, a.y - lift, true, 1);
}

/** A small heart over a spot, rising and fading (placeholder, painted in code). */
export function heartAt(farm: FarmScene, x: number, y: number): void {
  const g = farm.add.graphics().setDepth(9500);
  g.fillStyle(0xe0405a, 1);
  for (const [dx, dy, w] of [
    [-3, -3, 2],
    [1, -3, 2],
    [-4, -2, 8],
    [-4, -1, 8],
    [-3, 0, 6],
    [-2, 1, 4],
    [-1, 2, 2],
  ] as const)
    g.fillRect(dx, dy, w, 1);
  g.setPosition(x, y);
  farm.uiCamera.ignore(g);
  farm.tweens.add({
    targets: g,
    y: y - 14,
    alpha: 0,
    duration: 1100,
    onComplete: () => g.destroy(),
  });
}

/** Action on the pet: the player is beside it and faces it. True when it was petted. */
/** True when the Action button on this tile is for the pet. Changes nothing. */
export function petFaced(
  farm: FarmScene,
  front: { x: number; y: number },
): boolean {
  const at = petTile(farm);
  if (!farm.petActor || !at || farm.petScene || !farm.state.pet.arrived)
    return false;
  const me = farm.hereTile();
  const near = Math.max(Math.abs(at.x - me.x), Math.abs(at.y - me.y)) <= 1;
  return (
    Math.max(Math.abs(at.x - front.x), Math.abs(at.y - front.y)) <=
    (near ? 1 : 0)
  );
}

export function petAction(
  farm: FarmScene,
  front: { x: number; y: number },
): boolean {
  if (!petFaced(farm, front)) return false;
  const a = farm.petActor!;
  const at = petTile(farm)!;
  const r = petPet(farm.state, Math.random);
  if (!r) return false;
  const name = farm.state.pet.name;
  if (r.first) {
    heartAt(farm, a.x, a.y - 14);
    if (r.gift) farm.state.ground.drop(at.x, at.y, r.gift, 1);
    farm.speakLine(name, arrival.petFirst.replace("{name}", name));
  } else farm.speakLine(name, arrival.petAgain.replace("{name}", name));
  a.route = [];
  a.until = farm.time.now + 3000;
  farm.render();
  return true;
}

/** True when a tap on this tile is a tap on the pet. */
export function petAtTile(
  farm: FarmScene,
  tile: { x: number; y: number },
): boolean {
  const at = petTile(farm);
  return !!at && at.x === tile.x && at.y === tile.y;
}

/**
 * The arrival (ruling 4): the keeper walks up from the open side of the farm with the pet beside her,
 * says her lines, the name modal opens; on done the pet stays and she walks back.
 */
export function maybeStartArrival(farm: FarmScene): void {
  const g = farm.state;
  if (farm.net || !isFarmMap(farm.mapId) || !petArrivesNow(g)) return;
  const season = dateOf(g.day.clock.day).season;
  if (g.day.clock.minutes >= depthMinute(season, PET_IN_DEPTH) - 120) return;
  const ts = farm.map.tileSize;
  const me = farm.hereTile();
  // Walk along the player's row from the side with the longer open run.
  const run = (sx: number): number => {
    let n = 0;
    while (n < 8 && freeFor(farm, me.x + sx * (n + 1), me.y)) n++;
    return n;
  };
  const sx = run(-1) >= run(1) ? -1 : 1;
  const n = run(sx);
  if (n < 2) return;
  paintPet(farm, g.look.pet);
  farm.petScene = true;
  const fy = (me.y + 1) * ts - 1;
  const fx = (t: number): number => (me.x + sx * t + 0.5) * ts;
  const dilly = farm.add
    .image(fx(n), fy, villagerKey(arrival.keeper), VILLAGER_IDLE_FRAME)
    .setOrigin(0.5, PLAYER_ORIGIN_Y);
  const pet = farm.add
    .image(fx(n + 1), fy, PET_SHEET_KEY, "right-0")
    .setOrigin(0.5, 1);
  farm.uiCamera.ignore([dilly, pet]);
  pet.setFlipX(sx > 0);
  dilly.setFlipX(sx > 0);
  const place = (): void => {
    dilly.setDepth(sortDepth(dilly.y));
    pet.setDepth(sortDepth(pet.y));
  };
  place();
  const goTile = Math.max(1, Math.floor(n / 2));
  const dist = (n - goTile) * ts;
  let stage = 0;
  const walk = farm.tweens.addCounter({
    from: 0,
    to: 1,
    duration: (n - goTile) * 420,
    onUpdate: (tw) => {
      const p = tw.getValue() ?? 0;
      dilly.x = fx(n) - sx * dist * p;
      dilly.y = fy - Math.abs(Math.sin(p * Math.PI * 2 * (n - goTile))) * 1.5;
      pet.x = dilly.x + sx * ts;
      pet.setFrame(`right-${Math.floor(farm.time.now / 140) % 4}`);
      place();
    },
    onComplete: () => {
      void walk;
      pet.setFrame("sit-right");
      dilly.y = fy;
      const lines = arrival.lines;
      const say = (): void => {
        if (stage < lines.length) {
          // Each line waits in the box; the next follows when it is closed (note 146 G7).
          farm.events.once("resume", () => farm.time.delayedCall(300, say));
          farm.speakLine("Dilly", lines[stage++]!);
        } else {
          farm.petStart = { x: Math.floor(pet.x / ts), y: me.y };
          farm.petNaming = {
            finish: (): void => {
              farm.petNaming = undefined;
              farm.speakLine(
                "Dilly",
                arrival.named.replace("{name}", farm.state.pet.name),
              );
              pet.destroy();
              farm.petScene = false;
              farm.render();
              farm.tweens.add({
                targets: dilly,
                x: fx(n + 6),
                duration: 3200,
                onUpdate: () => place(),
                onComplete: () => dilly.destroy(),
              });
            },
          };
          farm.open("name-horse", { pet: true });
        }
      };
      say();
    },
  });
}
