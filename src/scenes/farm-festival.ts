import { audio } from "../audio/engine";
import { lanternTile } from "../core/feastexchange";
import { festivalPropsOn } from "../core/festivalprops";
import Phaser from "phaser";
import {
  awardHuntPrize,
  finishHunt,
  huntEndLine,
  huntLine,
  pickUp as pickUpPacket,
  tickHunt,
} from "../core/seedhunt";
import { cakeProblem } from "../core/cakeday";
import {
  buyLantern,
  lanternBuyProblem,
  launchLantern,
  launchProblem,
} from "../core/lanterns";
import {
  PARADE_FESTIVAL,
  PARADE_MAP,
  finishParade,
  joinParade,
  paradeJoin,
  playerMarchAt,
} from "../core/parade";
import { dateOf } from "../core/calendar";
import {
  festivalOfMap,
  festivalDayToday,
  festivalSignLine,
  festivalToday,
  isFestivalMap,
  sightLine,
} from "../core/festivals";
import { chestOpened, openChest } from "../core/maze";
import { chestLidKey, drawChest, setChestLid } from "./chest-lids";
import {
  PIER_LINES,
  buyPermit,
  floatLantern,
  floatProblem,
  permitProblem,
} from "../core/marketpier";
import { GuestSession } from "../net/session";
import { inPlaceHere, inPlaceOn } from "../core/festivalclock";
import { resolveMapId } from "../core/farmtypes";
import type { Exit } from "../core/map";
import {
  festivalAsk,
  festivalView,
  goHomeFromFestival,
} from "./farm-festival-net";
import { clearHunt, drawPackets, huntClock } from "./hunt-packets";
import { LOCAL_PLAYER } from "../core/players";
import { sceneryKey } from "../core/scenery";
import { POOL_KEY, poolTexture } from "./night-pool";
import { DEPTH, sortDepth, tileDepth } from "./depth";
import { chestKey, chestOpenKey } from "./art";
import { footShadow } from "./shadows";
import { tileOf } from "../core/movement";
import { hallRestored } from "../core/bundles";
import { hatById } from "../core/hats";
import { DEV_SPEED, PLAYER } from "./farm-consts";
import { TICK_MINUTES, TICK_MS } from "./farm-consts";
import type { FarmScene } from "./FarmScene";

// Festival activities and the parade of the farm scene, moved out of
// FarmScene.ts (note 106, step 7). Each function takes the scene first.

/** The game minute, run on between clock ticks on a festival day so the march moves a tile a minute. */
export function festivalMinutes(farm: FarmScene): number {
  const clock = farm.state.day.clock;
  const smooth = !!festivalToday(clock.day) && !isFestivalMap(farm.mapId);
  return smooth
    ? clock.minutes +
        Math.min(1, (farm.time.now - farm.tickAt) / (TICK_MS / DEV_SPEED)) *
          TICK_MINUTES
    : clock.minutes;
}

/** How long a contest's result line shows before the player is sent home (ms). */
const HOME_AFTER_CONTEST_MS = 3000;

/**
 * A contest that ends its festival (the hunt, the ice judging) sends the player home after its result line, as
 * Stardew does (note 14, owner 2026-11-29). Alone only: in a session the host ends it for everyone.
 */
export function homeAfterContest(farm: FarmScene): void {
  if (farm.net) return;
  farm.time.delayedCall(HOME_AFTER_CONTEST_MS, () =>
    goHomeFromFestival(farm, LOCAL_PLAYER),
  );
}

/**
 * Walking out of a festival held in place asks first, as the way home on a festival map does (note 111, owner
 * 2026-11-29: the clock stands still until the festival ends, so leaving is a choice). True when it asked.
 */
export function askLeavePlace(farm: FarmScene, exit: Exit): boolean {
  const target = resolveMapId(exit.map, farm.state.farmType);
  if (target === farm.mapId || isFestivalMap(farm.mapId)) return false;
  const hall = hallRestored(farm.state.hall);
  const view = farm.net
    ? festivalView(farm.net, farm.state.day.clock.day)
    : undefined;
  const on = farm.net
    ? !!view &&
      view.ahead &&
      !view.ended &&
      view.entered.includes(farm.net.localId) &&
      inPlaceHere(farm.state, farm.mapId, hall)
    : inPlaceOn(farm.state, farm.mapId, hall);
  if (!on) return false;
  farm.open("festival", { mode: "leave" });
  return true;
}

/**
 * The Hat Parade, the player's part (note 82): a hatted player on the square
 * between 14:00 and 14:30 falls in at the tail and the script walks them out
 * to the turn and back with input off. Returns true while the script holds them.
 */
export function updateParade(farm: FarmScene, dt: number): boolean {
  const clock = farm.state.day.clock;
  if (
    farm.mapId !== PARADE_MAP ||
    festivalDayToday(clock.day)?.id !== PARADE_FESTIVAL
  ) {
    farm.marching = false;
    return false;
  }
  const ts = farm.map.tileSize;
  let join = paradeJoin(farm.state);
  if (!join && !farm.leaving) {
    const at = tileOf(farm.pos, PLAYER, ts);
    if (!joinParade(farm.state, farm.mapId, at.x, at.y)) {
      // A guest's own record is on the host: it files the march for them (note 111 rule 9). The host's is the state.
      if (farm.net instanceof GuestSession)
        farm.net.sendIntent({
          kind: "parade-join",
          map: farm.mapId,
          x: at.x,
          y: at.y,
        });
      join = paradeJoin(farm.state);
      farm.villagerStamp = -1;
      farm.message = "The march forms. You fall in at the tail of the line.";
      farm.render();
    }
  }
  if (!join) return false;
  const at = playerMarchAt(join, festivalMinutes(farm));
  if (at.state === "done") {
    if (farm.marching) {
      farm.marching = false;
      farm.tell(finishParade(farm.state));
      if (farm.net instanceof GuestSession)
        farm.net.sendIntent({ kind: "parade-done" });
      audio.sfx("festival.cheer");
      farm.render();
    }
    return false;
  }
  farm.marching = true;
  const k = Math.min(1, dt * 8);
  const goal = { x: (at.tile[0] + 0.5) * ts, y: (at.tile[1] + 1) * ts - 2 };
  farm.pos = {
    x: farm.pos.x + (goal.x - farm.pos.x) * k,
    y: farm.pos.y + (goal.y - farm.pos.y) * k,
  };
  return true;
}

/**
 * A service on a festival map: the display table and counters open their
 * panel, the way home asks first, villagers and decorations speak, and the
 * hedge chest and cart finish the maze.
 */
export function festivalAction(
  farm: FarmScene,
  service: { id: string; kind: string; x: number; y: number },
): void {
  if (service.kind === "cake-table") return cakeTable(farm);
  if (service.id === "lantern-stall") return lanternStall(farm);
  const f =
    festivalOfMap(farm.mapId) ?? festivalDayToday(farm.state.day.clock.day);
  if (!f) return;
  switch (service.kind) {
    case "showing":
      return farm.open("festival", {
        mode: "panel",
        panel: "showing",
        ref: { kind: "showing", map: farm.mapId, x: service.x, y: service.y },
      });
    case "festival-counter":
      return farm.open("festival", { mode: "panel", panel: "counter" });
    case "festival-leave":
      return farm.open("festival", { mode: "leave" });
    case "hedge-chest":
      if (farm.net)
        return festivalAsk(farm.net, { kind: "maze-chest" }, (why) => {
          if (why === undefined) return;
          farm.message = why;
          farm.render();
        });
      if (!chestOpened(farm.state)) {
        farm.message = openChest(farm.state);
        const key = chestLidKey(farm.mapId, service.x, service.y);
        if (chestOpened(farm.state)) setChestLid(farm, key, true);
      } else farm.message = openChest(farm.state);
      return farm.render();
    case "hedge-cart":
      return farm.travel(farm.mapId, "door");
    case "sight":
      farm.tell(
        sightLine(f, service.id, dateOf(farm.state.day.clock.day).year) ?? "",
      );
      return farm.render();
  }
}

/**
 * Ask the host to do a festival action as this player (note 111 rule 9): it answers with a refusal, or its line
 * for the player arrives as a festival line. `ok` runs when it was accepted (the drifting lantern).
 */
function askSay(
  farm: FarmScene,
  intent: { kind: string },
  ok?: () => void,
): void {
  festivalAsk(farm.net, intent, (why) => {
    if (why === undefined) return ok?.();
    farm.tell(why);
    farm.render();
  });
}

/** The Night Market pier keeper sells the evening's fishing permit (note 14, placeholder price). */
export function pierKeeper(farm: FarmScene): void {
  if (farm.net) return askSay(farm, { kind: "pier-permit" });
  const problem = permitProblem(farm.state);
  if (problem) farm.tell(problem);
  else farm.message = buyPermit(farm.state) ? PIER_LINES.sold : "";
  farm.render();
}

/** Float a lantern from the pier tip: a short cosmetic scene, a line and a small luck buff until morning. */
export function pierFloat(farm: FarmScene): void {
  if (farm.net)
    return askSay(farm, { kind: "pier-float" }, () => driftLantern(farm));
  const problem = floatProblem(farm.state);
  if (problem) {
    farm.tell(problem);
    return farm.render();
  }
  const line = floatLantern(farm.state);
  if (line) driftLantern(farm);
  farm.message = line ?? "";
  farm.render();
}

/** Lamplight Evening stall: buys a paper lantern (placeholder price). */
export function lanternStall(farm: FarmScene): void {
  if (farm.net) return askSay(farm, { kind: "lantern-buy" });
  const problem = lanternBuyProblem(farm.state);
  if (problem) farm.tell(problem);
  else
    farm.message = buyLantern(farm.state)
      ? "You buy a paper lantern. Set it afloat from the shore."
      : "";
  farm.render();
}

/** True when the player stands on, or faces, a tile of the launch line (Beach, Lamplight Evening). */
export function onLaunchLine(
  farm: FarmScene,
  front: { x: number; y: number },
): boolean {
  const line = farm.map.regions.find((r) => r.id === "launch-line");
  if (!line) return false;
  const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
  const inside = (t: { x: number; y: number }) =>
    t.x >= line.x &&
    t.x < line.x + line.w &&
    t.y >= line.y &&
    t.y < line.y + line.h;
  return inside(here) || inside(front);
}

/** How long a drifting lantern is seen, and how far it goes, in tiles. */
const DRIFT_MS = 5000;
const DRIFT_TILES = 5;

/**
 * A lantern that drifts away from the player over the water and fades: up the river at the Night
 * Market, out to the sea (`down`) on Lamplight Evening, where it is the painted one (note 147 M4).
 */
export function driftLantern(farm: FarmScene, down = false): void {
  const ts = farm.map.tileSize;
  const x = farm.pos.x + ts / 2;
  const from = down ? farm.pos.y + 1.6 * ts : farm.pos.y;
  const frame = (n: number) => sceneryKey("float-lantern-a", "summer", n % 4);
  const painted = down && farm.textures.exists(frame(0));
  const light = painted
    ? farm.add.image(x, from, frame(0)).setOrigin(0.5, 1)
    : farm.add.circle(x, from, 5, 0xffc860, 1);
  // The painted lantern shines through the night, in a small light of its own.
  light.setDepth(painted ? DEPTH.glow : DEPTH.above);
  farm.uiCamera.ignore(light);
  let glow: Phaser.GameObjects.Image | undefined;
  if (painted) {
    poolTexture(farm);
    glow = farm.add
      .image(x, from, POOL_KEY)
      .setBlendMode(Phaser.BlendModes.ADD)
      .setDepth(DEPTH.glow);
    glow.setDisplaySize(3 * ts, 3 * ts).setAlpha(0);
    farm.uiCamera.ignore(glow);
  }
  farm.tweens.add({
    targets: light,
    x: x + Phaser.Math.Between(-3, 3) * ts,
    y: from + (down ? DRIFT_TILES : -DRIFT_TILES) * ts,
    alpha: { value: 0, ease: "Cubic.easeIn" },
    duration: DRIFT_MS,
    ease: "Sine.easeInOut",
    onUpdate: () => {
      if (light instanceof Phaser.GameObjects.Image)
        light.setTexture(frame(Math.floor(farm.time.now / 160)));
      glow?.setPosition(light.x, light.y - 6).setAlpha(0.3 * light.alpha);
    },
    onComplete: () => {
      light.destroy();
      glow?.destroy();
    },
  });
}

/** Sets the held lantern afloat and lets it drift off. */
export function launchLanternAt(farm: FarmScene): void {
  if (farm.net)
    return askSay(farm, { kind: "lantern-launch" }, () =>
      driftLantern(farm, true),
    );
  const problem = launchProblem(farm.state);
  if (problem) {
    farm.tell(problem);
    return farm.render();
  }
  const r = launchLantern(farm.state);
  if (r) driftLantern(farm, true);
  farm.message = r
    ? `Your lantern drifts out with the rest. They like you a little more.${r.keepsake ? " You keep a small lantern." : ""}`
    : "";
  farm.render();
}

/** Cake Day table: opens the dish picker, or says why there is nothing to do. */
export function cakeTable(farm: FarmScene): void {
  const problem = cakeProblem(farm.state, "");
  if (
    problem === "There is no cake table today." ||
    problem === "Your dish is already on the table."
  ) {
    farm.tell(problem);
    return farm.render();
  }
  farm.open("cake");
}

/** The Seedswap hunt: clock, pick-up by walking, the packets and the end. */
export function updateHunt(farm: FarmScene, dt: number): void {
  const s = farm.hunt;
  if (!s) return;
  const ts = farm.map.tileSize;
  const f = festivalDayToday(farm.state.day.clock.day);
  const here = tileOf(farm.pos, PLAYER, ts);
  pickUpPacket(s, here.x, here.y);
  tickHunt(s, dt);
  drawPackets(farm, s.packets);
  huntClock(farm, huntLine(s));
  if (s.status === "running" || !f) return;
  let line = huntEndLine(f, s) ?? "";
  audio.sfx("festival.cheer");
  const won = awardHuntPrize(farm.state, s);
  if (won)
    line +=
      ` ${won.hat ? `You get the ${hatById(won.hat)?.name ?? "hat"}.` : ""}${won.packet ? " You get a rare seed packet." : ""}`.replace(
        / +/g,
        " ",
      );
  farm.tell(line);
  if (finishHunt(farm.state, f, s)) homeAfterContest(farm);
  clearHunt(farm);
  farm.hunt = undefined;
  farm.render();
}

/** The Feast gift exchange lantern prop (note 105), on the Feast's map (the square or the hall). */
export function drawFeastLantern(farm: FarmScene): void {
  farm.lanternGfx?.destroy();
  farm.lanternGfx = undefined;
  const ts = farm.map.tileSize;
  const lit = lanternTile(
    farm.state,
    farm.mapId,
    hallRestored(farm.state.hall),
  );
  if (lit) {
    const cx = lit[0] * ts + ts / 2;
    const cy = lit[1] * ts + ts / 2;
    const g = farm.add.graphics().setDepth(DEPTH.above);
    farm.uiCamera.ignore(g);
    g.fillStyle(0xffd860, 0.3)
      .fillCircle(cx, cy, ts * 0.7)
      .fillStyle(0x7a5230, 1)
      .fillRect(cx - 1, lit[1] * ts, 2, ts / 2 - 4)
      .fillStyle(0xf0a030, 1)
      .fillRoundedRect(cx - 5, cy - 5, 10, 12, 3)
      .fillStyle(0xfff2a0, 1)
      .fillRect(cx - 2, cy - 2, 4, 6);
    farm.lanternGfx = g;
  }
}

/**
 * The Midwinter Feast props, drawn as placeholders while the festival is on
 * (note 82): the long table (blocks), a lantern on each table end and the
 * bonfire with its glow (neither blocks).
 */
export function drawFeastProps(farm: FarmScene): void {
  for (const o of farm.propsGfx) o.destroy();
  farm.propsGfx = [];
  const ts = farm.map.tileSize;
  const set = festivalPropsOn(
    farm.state.day.clock.day,
    farm.mapId,
    hallRestored(farm.state.hall),
  );
  if (!set) return;
  const t = farm.add.graphics();
  const g = farm.add.graphics().setDepth(DEPTH.above);
  farm.uiCamera.ignore([t, g]);
  const [x0, x1, y, y2 = y] = set.table ?? [0, -1, 0];
  // Sorted like a person standing on the table's last row: the far side stands behind it.
  t.setDepth(sortDepth(y2 * ts + ts - 1));
  for (let x = x0; x <= x1; x++) {
    t.fillStyle(0x6b4423, 1)
      .fillRect(x * ts, y * ts + 3, ts, (y2 - y + 1) * ts - 6)
      .fillStyle(0x9a6a3a, 1)
      .fillRect(x * ts, y * ts + 3, ts, 4)
      .fillStyle(0x3d2812, 1)
      .fillRect(x * ts, y2 * ts + ts - 5, ts, 2);
  }
  for (const [lx, ly] of set.lanterns) {
    const cx = lx * ts + ts / 2;
    const cy = ly * ts + ts / 2;
    g.fillStyle(0xffd860, 0.25)
      .fillCircle(cx, cy - 2, ts * 0.6)
      .fillStyle(0x3d2812, 1)
      .fillRect(cx - 1, cy - 2, 2, ts / 2)
      .fillStyle(0xf0a030, 1)
      .fillRoundedRect(cx - 3, cy - 7, 6, 8, 2)
      .fillStyle(0xfff2a0, 1)
      .fillRect(cx - 1, cy - 5, 2, 4);
  }
  if (set.bonfire) {
    const cx = set.bonfire[0] * ts + ts / 2;
    const cy = set.bonfire[1] * ts + ts / 2;
    g.fillStyle(0xff9a30, 0.18)
      .fillCircle(cx, cy, ts * 1.6)
      .fillStyle(0xffc050, 0.25)
      .fillCircle(cx, cy, ts)
      .fillStyle(0x5a3a1c, 1)
      .fillRect(cx - 6, cy + 3, 12, 3)
      .fillRect(cx - 4, cy + 1, 8, 3)
      .fillStyle(0xe8501a, 1)
      .fillTriangle(cx - 5, cy + 2, cx + 5, cy + 2, cx, cy - 8)
      .fillStyle(0xffd040, 1)
      .fillTriangle(cx - 2, cy + 2, cx + 2, cy + 2, cx, cy - 4);
  }
  farm.propsGfx = [t, g];
}

const HEDGE_CHEST = "chest";
/** Px the maze's chest stands higher in its tile: the hedge south of it covers 9 (note 147 A6b). */
const CHEST_LIFT = 7;

/** The chest at the end of the maze, open once this year's prize is taken. */
function drawHedgeChest(farm: FarmScene): void {
  const s = farm.map.services.find((q) => q.kind === "hedge-chest");
  if (!s) return;
  const ts = farm.map.tileSize;
  const x = (s.x + 0.5) * ts;
  const y = (s.y + 1) * ts - CHEST_LIFT;
  const key = chestLidKey(farm.mapId, s.x, s.y);
  const taken = chestOpened(farm.state) && farm.chestLid?.key !== key;
  const put = (k: string) => {
    const image = farm.add
      .image(x, y, k)
      .setOrigin(0.5, 1)
      .setDepth(tileDepth(s.y, ts));
    farm.uiCamera.ignore(image);
    farm.sprites.push(image);
    return image;
  };
  const shadow = footShadow(farm, x, y - 1, 14);
  farm.uiCamera.ignore(shadow);
  farm.sprites.push(shadow);
  if (taken) put(chestOpenKey(HEDGE_CHEST));
  else drawChest(farm, key, HEDGE_CHEST, undefined, put, chestKey(HEDGE_CHEST));
}

/**
 * Placeholder props on a festival map: tables, booths, villagers and the chest. A map whose
 * festival has scenery markers draws those instead (note 147 W1).
 */
export function drawFestivalProps(farm: FarmScene): void {
  if (farm.map.scenery.length > 0) return drawHedgeChest(farm);
  const ts = farm.map.tileSize;
  const colour: Record<string, number> = {
    showing: 0x8b5a2b,
    "festival-counter": 0xc0463a,
    "festival-leave": 0xf0e8d0,
    "hedge-chest": 0xe8c050,
    "hedge-cart": 0x7a5230,
  };
  for (const s of farm.map.services) {
    const c =
      s.kind === "sight"
        ? s.id.startsWith("scare")
          ? 0xe8802a
          : s.id.startsWith("sign")
            ? 0xf0c860
            : 0x4a9fd8
        : colour[s.kind];
    if (c === undefined) continue;
    farm.ground
      .fillStyle(c, 1)
      .fillRect(s.x * ts + 1, s.y * ts + 2, ts - 2, ts - 4);
    if (s.kind === "showing" && s.id === "judge")
      farm.ground
        .fillStyle(0x203a8a, 1)
        .fillRect(s.x * ts + 4, s.y * ts + 4, ts - 8, ts - 8);
  }
}

/** The farm sign: says where and when today's festival is. The player walks there (note 82 decision 11). */
export function openFestival(farm: FarmScene): void {
  const clock = farm.state.day.clock;
  farm.tell(festivalSignLine(clock.day, clock.minutes));
  farm.render();
}
