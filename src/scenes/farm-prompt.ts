import { keyLabel, type Settings } from "../core/bindings";
import { partsFor } from "../core/controlschemes";
import { worldTip } from "../core/croptip";
import { tileOf, type Vec } from "../core/movement";
import { promptLine, settled, touchMode, type Settling } from "../core/prompt";
import { tileScreenRect } from "../core/tipanchor";
import { isWeapon } from "../core/combat";
import { heldAt } from "../core/toolbar";
import { PLAYER } from "./farm-consts";
import { personPointed, tapActs, tileAtPointer } from "./farm-tap";
import { loadDeviceSettings } from "./storage";
import type { FarmScene } from "./FarmScene";

/**
 * Reading the world (note 148): the tip over a chest, crop or machine (mouse
 * hover, a held finger, or on desktop the faced tile after standing a while),
 * and the line that names what Action does.
 */

/** A touch held this long shows the tile's tip. */
const PRESS_MS = 450;
/** The prompt waits this long on one thing, so walking past shows nothing. */
const PROMPT_MS = 250;
/** The faced tile's tip waits longer: working a row must not raise it. */
const FACED_MS = 900;

interface Spot {
  x: number;
  y: number;
}

export function initReading(farm: FarmScene): (now: number) => void {
  let settings: Settings = loadDeviceSettings();
  let hovering = false;
  /** When the mouse last moved or clicked: a tip waits for it to rest, so it stays out of the way of work. */
  let busy = 0;
  let press: { x: number; y: number; at: number } | undefined;
  const prompt: Settling = { key: "", since: 0 };
  const faced: Settling = { key: "", since: 0 };
  let tipShown = "";

  const onMove = (p: Phaser.Input.Pointer): void => {
    if (!p.wasTouch) {
      hovering = true;
      busy = farm.time.now;
    } else if (press && Math.hypot(p.x - press.x, p.y - press.y) > 12)
      press = undefined;
  };
  const onDown = (p: Phaser.Input.Pointer): void => {
    if (p.wasTouch && farm.hud.onPrompt(p.x, p.y)) return farm.action();
    busy = farm.time.now;
    // A finger resting on the stick's half counts too: the stick walks only once it is pushed.
    if (p.wasTouch) press = { x: p.x, y: p.y, at: farm.time.now };
  };
  const onUp = (): void => void (press = undefined);
  const onKey = (): void => void (hovering = false);
  const onOut = (): void => void (hovering = false);
  const hide = (): void => {
    tipShown = "";
    press = undefined;
    prompt.key = faced.key = "";
    farm.hud.hideTip();
    farm.hud.hidePrompt();
  };
  const onResume = (): void => void (settings = loadDeviceSettings());

  farm.input.on("pointermove", onMove);
  farm.input.on("pointerdown", onDown);
  farm.input.on("pointerup", onUp);
  farm.input.on("gameout", onOut);
  farm.input.keyboard?.on("keydown", onKey);
  farm.events.on("pause", hide);
  farm.events.on("resume", onResume);
  farm.events.once("shutdown", () => {
    farm.input.off("pointermove", onMove);
    farm.input.off("pointerdown", onDown);
    farm.input.off("pointerup", onUp);
    farm.input.off("gameout", onOut);
    farm.input.keyboard?.off("keydown", onKey);
    farm.events.off("pause", hide);
    farm.events.off("resume", onResume);
  });

  const screen = (t: Spot) => {
    const cam = farm.cameras.main;
    const r = tileScreenRect(
      t.x,
      t.y,
      farm.map.tileSize,
      cam.worldView,
      cam.zoom,
    );
    return { ...r, x: r.x + cam.x, y: r.y + cam.y };
  };

  /** The tile whose tip to show now, by pointer. */
  const pointed = (now: number): Vec | undefined => {
    const p = farm.input.activePointer;
    const over = press
      ? now - press.at >= PRESS_MS
      : hovering && !p.wasTouch && !p.isDown && now - busy >= PRESS_MS;
    if (!over || farm.hud.covers(p.x, p.y)) return undefined;
    return tileAtPointer(farm, p);
  };

  return (now: number): void => {
    if (farm.leaving || farm.scene.isPaused()) return hide();
    const touch = farm.controls.profile === "touch";
    farm.wantedId = personPointed(farm);
    const offer = farm.actionPrompt();
    const tipAt = (t: Spot) =>
      worldTip(farm.state, farm.map, farm.mapId, t.x, t.y);

    let tile: Spot | undefined = pointed(now);
    // The box over a bed beside a farmer at work hides both.
    if (tile && !touch && farm.heldSoilTool()) {
      const me = tileOf(farm.pos, PLAYER, farm.map.tileSize);
      if (Math.max(Math.abs(tile.x - me.x), Math.abs(tile.y - me.y)) <= 2)
        tile = undefined;
    }
    let tip = tile && tipAt(tile);
    if (!tip) {
      // Desktop, no mouse: the faced tile, once the player has stood a while. Not with the can, the hoe or seeds in hand:
      // the box covered the farmer and the row being worked (note 148, player m21).
      const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
      const at = farm.aimTile();
      const key =
        touch || hovering || offer || farm.heldSoilTool()
          ? ""
          : `${farm.mapId}:${here.x},${here.y}>${at.x},${at.y}`;
      if (settled(faced, key, now, FACED_MS)) {
        tile = at;
        tip = tipAt(at);
      }
    }
    if (tip && tile) {
      const box = screen(tile);
      const key = `${tip.name}|${tip.text}|${box.x},${box.y}`;
      if (key !== tipShown) {
        tipShown = key;
        farm.hud.showTipOver(tip, box, !!press);
      }
    } else if (tipShown) {
      tipShown = "";
      farm.hud.hideTip();
    }

    let line = "";
    let cap = "";
    let words = "";
    let at: Spot | undefined;
    if (offer && settings.prompts) {
      at = offer.tile;
      const held = heldAt(farm.state, farm.selected);
      const weapon = held.kind === "item" && isWeapon(held.id);
      const mode = touch ? touchMode(partsFor(farm.scheme, weapon)) : "key";
      const covered = tip && tile && tile.x === at.x && tile.y === at.y;
      if (!covered && (mode !== "tap" || tapActs(farm, at))) {
        const label = keyLabel(settings.bindings.action ?? "KeyX");
        line = promptLine(offer.words, mode, label);
        // With a key, it is drawn as a key cap beside the words.
        cap = mode === "key" ? label : "";
        words = cap ? offer.words : line;
      }
    }
    const key = line && at ? `${line}|${farm.mapId}:${at.x},${at.y}` : "";
    if (settled(prompt, key, now, PROMPT_MS) && at) {
      const here = tileOf(farm.pos, PLAYER, farm.map.tileSize);
      const under = at.y > here.y;
      const box = screen(at);
      // Things stand a tile taller than their tile; a person has a name above that.
      const tall = offer?.person ? 1.75 : 1;
      farm.hud.showPrompt(
        words,
        under
          ? box
          : { ...box, y: box.y - tall * box.h, h: box.h * (1 + tall) },
        under,
        cap,
      );
    } else farm.hud.hidePrompt();
  };
}
