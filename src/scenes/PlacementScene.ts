import { audio } from "../audio/engine";
import Phaser from "phaser";
import { menuZoom, MENU_H, MENU_W } from "../core/view";
import { UI_SIZE_KEY } from "./panel";
import { mapFiles, maps } from "../content/maps";
import {
  BUILDINGS,
  FOOTPRINTS,
  SILO_FOOTPRINT,
  SILO_SITES,
} from "../core/animals";
import { farmTypeById } from "../core/farmtypes";
import { cabinBlockers } from "../core/cabinmove";
import { cabinDoorTile, cabinRect } from "../core/cabins";
import { layersAtTier } from "../core/map";
import {
  doorAt,
  footprintAt,
  placedFootprint,
  placementBlockers,
  type Placeable,
} from "../core/placement";
import {
  POND_BUILD_DAYS,
  POND_FOOTPRINT,
  pondBlockers,
  pondsOf,
  pondOrderProblem,
} from "../core/pond";
import type { GameState } from "../core/save";
import { STATE_KEY } from "./state";
import type { Intent } from "../core/protocol";
import { dispatch } from "./guestlive";
import { TILES_KEY, TILESET_NAME } from "./placeholder-textures";
import { COLOR, INK, TEXT, button, panel, type UiButton } from "./ui-kit";

/** What the screen places: a building, the fish pond (note 93), or a guest's cabin to move (note 110). */
type Thing = Placeable | "pond" | "cabin";

export interface PlacementData {
  building: Thing;
  /** The cabin to move (`building` "cabin" only; always a move). */
  cabinId?: number;
  /** Order a new building on the spot, or move the one that stands. */
  mode: "order" | "move";
  /** Where the ghost was, when the window changed size and the screen is drawn again. */
  at?: { x: number; y: number };
}

const PANEL_W = 230;
const ROOF: Record<Thing, number> = {
  pond: 0x3f7fbf,
  cabin: 0x5a3a1c,
  coop: 0xb5563c,
  barn: 0x8f3b2e,
  stable: 0x7a5a3a,
  greenhouse: 0x4f8f6a,
};

/** The words for a placeable: the carpenter's sign and the noun in a sentence. */
function wordsOf(b: Thing): { name: string; noun: string } {
  if (b === "pond") return { name: "Fish pond", noun: "pond" };
  if (b === "cabin") return { name: "Cabin", noun: "cabin" };
  return b === "greenhouse"
    ? { name: "Greenhouse", noun: "greenhouse" }
    : BUILDINGS[b];
}

/** The footprint a thing covers with its top left on a tile (the pond is 5 by 5, no door). */
function footprint(b: Thing, x: number, y: number) {
  return b === "pond"
    ? { x, y, w: POND_FOOTPRINT.w, h: POND_FOOTPRINT.h }
    : b === "cabin"
      ? cabinRect({ x, y })
      : footprintAt(b, x, y);
}

/**
 * The carpenter's placement screen (`docs/design/60_building_placement.md`).
 * A ghost footprint over the farm: green where the building may stand, red
 * where it may not, with the things in the way outlined. Touch drags the ghost
 * and presses Confirm; the mouse clicks to put the ghost down and clicks it
 * again, or presses Enter, to confirm.
 */
export class PlacementScene extends Phaser.Scene {
  private state!: GameState;
  private building: Thing = "coop";
  private mode: PlacementData["mode"] = "order";
  private cabinId = 0;
  private mapId = "";
  private gx = 0;
  private gy = 0;
  private gfx!: Phaser.GameObjects.Graphics;
  private info!: Phaser.GameObjects.Text;
  private confirmBox!: UiButton;
  private free = false;
  private data0!: PlacementData;
  /** The farm's scale and top left, and the side panel's left edge, in menu units. */
  private layout = { scale: 1, x: 0, y: 0, panel: 730 };

  constructor() {
    super("placement");
  }

  init(data: PlacementData): void {
    this.state = this.registry.get(STATE_KEY) as GameState;
    this.building = data.building;
    this.mode = data.mode;
    this.cabinId = data.cabinId ?? 0;
    this.mapId = farmTypeById(this.state.farmType).map;
    this.data0 = data;
  }

  /**
   * The whole farm fits the window left of the panel, whatever its size: a tile is a whole number of
   * screen pixels, and the map is centred in the room there is.
   */
  private fitFarm(width: number, height: number, tileSize: number) {
    const { width: w, height: h } = this.scale.gameSize;
    const ui = (this.registry.get(UI_SIZE_KEY) as number | undefined) ?? 100;
    const zoom = menuZoom(ui, w, h);
    const left = MENU_W / 2 - w / zoom / 2;
    const top = MENU_H / 2 - h / zoom / 2;
    const panelX = left + w / zoom - PANEL_W;
    const room = { w: panelX - left, h: h / zoom };
    const fit = Math.min(room.w / width, room.h / height);
    const px = Math.max(1, Math.floor(fit * zoom * tileSize));
    const scale = px / zoom / tileSize;
    return {
      scale,
      x: left + (room.w - (width / tileSize) * (px / zoom)) / 2,
      y: top + (room.h - (height / tileSize) * (px / zoom)) / 2,
      panel: panelX,
    };
  }

  create(): void {
    const map = maps.get(this.mapId);
    const json = mapFiles[this.mapId]!;
    this.add
      .rectangle(480, 270, 20000, 20000, COLOR.outline, 1)
      .setInteractive();
    if (!this.cache.tilemap.exists(this.mapId))
      this.cache.tilemap.add(this.mapId, {
        format: Phaser.Tilemaps.Formats.TILED_JSON,
        data: json,
      });
    const tilemap = this.make.tilemap({ key: this.mapId });
    const tileset = tilemap.addTilesetImage(TILESET_NAME, TILES_KEY)!;
    const ts = map.tileSize;
    this.layout = this.fitFarm(map.width * ts, map.height * ts, ts);
    const { scale, x: ox, y: oy, panel: panelX } = this.layout;
    for (const layer of layersAtTier(json, 0)) {
      if (layer.type !== "tilelayer" || layer.visible === false) continue;
      tilemap.createLayer(layer.name, tileset, ox, oy)?.setScale(scale);
    }
    this.gfx = this.add.graphics().setPosition(ox, oy).setScale(scale);

    const info = wordsOf(this.building);
    // The side panel: oak and vellum over the right of the screen, content inside its border.
    panel(this, panelX, 0, PANEL_W, MENU_H).setInteractive();
    const x = panelX + 40;
    const wrap = { wordWrap: { width: PANEL_W - 80 } };
    this.add.text(x, 50, this.mode === "order" ? "Place" : "Move", TEXT.title);
    this.add.text(x, 86, info.name, { ...TEXT.body, color: INK.gold, ...wrap });
    this.add.text(
      x,
      118,
      "Drag, or click, to put it down.\nArrows nudge it.\nGreen means it fits.",
      { ...TEXT.small, ...wrap },
    );
    this.info = this.add.text(x, 290, "", {
      ...TEXT.body,
      color: INK.gold,
      ...wrap,
    });
    this.confirmBox = button(this, x, 392, 150, 40, "Confirm", () =>
      this.confirm(),
    );
    button(this, x, 444, 150, 40, "Cancel", () => this.finish(""));

    // Start where the building stands, or in the middle of the farm.
    const cabin = this.state.cabins?.cabins.find((c) => c.id === this.cabinId);
    const at =
      this.building === "pond"
        ? undefined
        : this.building === "cabin"
          ? cabin && cabinRect(cabin)
          : placedFootprint(this.state, this.building, this.mapId);
    const fp = footprint(this.building, 0, 0);
    const start = this.data0.at
      ? this.data0.at
      : this.mode === "move" && at
        ? at
        : {
            x: Math.floor((map.width - fp.w) / 2),
            y: Math.floor((map.height - fp.h) / 2),
          };
    this.gx = start.x;
    this.gy = start.y;

    this.input.on("pointerdown", (p: Phaser.Input.Pointer) =>
      this.point(p, true),
    );
    this.input.on("pointermove", (p: Phaser.Input.Pointer) => {
      if (p.isDown) this.point(p, false);
    });
    const kb = this.input.keyboard;
    kb?.on("keydown-LEFT", () => this.nudge(-1, 0));
    kb?.on("keydown-RIGHT", () => this.nudge(1, 0));
    kb?.on("keydown-UP", () => this.nudge(0, -1));
    kb?.on("keydown-DOWN", () => this.nudge(0, 1));
    kb?.on("keydown-ENTER", () => this.confirm());
    kb?.on("keydown-ESC", () => this.finish(""));
    this.redraw();
    const again = () =>
      this.scene.restart({
        ...this.data0,
        at: { x: this.gx, y: this.gy },
      });
    this.scale.on(Phaser.Scale.Events.RESIZE, again);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () =>
      this.scale.off(Phaser.Scale.Events.RESIZE, again),
    );
  }

  /** Put the ghost's centre under a pointer on the map. A mouse click on a free ghost confirms. */
  private point(p: Phaser.Input.Pointer, down: boolean): void {
    if (p.worldX >= this.layout.panel) return;
    const ts = maps.get(this.mapId).tileSize * this.layout.scale;
    const tx = Math.floor((p.worldX - this.layout.x) / ts);
    const ty = Math.floor((p.worldY - this.layout.y) / ts);
    const fp = footprint(this.building, 0, 0);
    if (
      down &&
      !p.wasTouch &&
      this.free &&
      tx >= this.gx &&
      tx < this.gx + fp.w &&
      ty >= this.gy &&
      ty < this.gy + fp.h
    )
      return this.confirm();
    this.moveTo(tx - Math.floor(fp.w / 2), ty - Math.floor(fp.h / 2));
  }

  private nudge(dx: number, dy: number): void {
    this.moveTo(this.gx + dx, this.gy + dy);
  }

  private moveTo(x: number, y: number): void {
    const map = maps.get(this.mapId);
    const fp = footprint(this.building, 0, 0);
    this.gx = Math.min(Math.max(x, 0), map.width - fp.w);
    this.gy = Math.min(Math.max(y, 0), map.height - fp.h - 1);
    this.redraw();
  }

  private confirm(): void {
    if (!this.free) return;
    const b = this.building;
    const noun = wordsOf(b).noun;
    const at = { x: this.gx, y: this.gy };
    // The host judges every order and move (note 108 group 5); a guest's answer comes later.
    const send = (intent: Intent, done: string): void => {
      const why = dispatch(this.state, intent);
      audio.sfx(why && why !== "sent" ? "ui.error" : "world.place");
      this.finish(why === "sent" ? "Sent to the host." : (why ?? done));
    };
    if (b === "cabin")
      return send(
        { kind: "carp-cabin-move", id: this.cabinId, ...at },
        "The cabin now stands in its new place.",
      );
    if (b === "pond")
      return send(
        { kind: "carp-pond", ...at },
        `Ordered. The carpenter starts digging now and takes ${POND_BUILD_DAYS} days.`,
      );
    // The greenhouse is only ever moved: it is repaired, not ordered.
    if (this.mode === "order" && b !== "greenhouse")
      return send(
        { kind: "carp-build", building: b, ...at },
        `Ordered. The carpenter starts tomorrow and takes ${BUILDINGS[b].days} days.`,
      );
    send(
      { kind: "carp-move", building: b, ...at },
      `Your ${noun} now stands in its new place.`,
    );
  }

  private finish(message: string): void {
    const carpenter = this.scene.get("carpenter");
    this.scene.stop();
    this.scene.resume("carpenter");
    carpenter.events.emit("placed", message);
  }

  private redraw(): void {
    const g = this.state;
    const map = maps.get(this.mapId);
    const ts = map.tileSize;
    const gfx = this.gfx;
    const tile = (x: number, y: number, colour: number, a = 1) =>
      gfx.fillStyle(colour, a).fillRect(x * ts, y * ts, ts, ts);
    gfx.clear();
    // Things on the farm, as coloured tiles: enough to see what is in the way.
    for (const r of g.rocks.each()) tile(r.x, r.y, 0x8c8c8c, 0.9);
    for (const t of g.trees.each())
      tile(t.x, t.y, t.stump ? 0x6b4a2b : 0x2f7a3a);
    for (const t of g.fruitTrees.each()) tile(t.x, t.y, 0x3f9a4a);
    for (const w of g.weeds.each()) tile(w.x, w.y, 0x6aa84f, 0.8);
    for (const t of g.twigs.each()) tile(t.x, t.y, 0x8a6a45, 0.8);
    for (const p of g.farm.each()) tile(p.x, p.y, 0x7a5230, 0.7);
    for (const s of g.sprinklers.each()) tile(s.x, s.y, 0x5fa8d3);
    for (const m of g.machines.each()) tile(m.x, m.y, 0xd9a441);
    for (const c of g.chests.each(this.mapId)) tile(c.x, c.y, 0xb8793a);
    for (const f of g.forage.each()) tile(f.x, f.y, 0xe8d36a, 0.9);
    for (const p of g.ground.each()) tile(p.x, p.y, 0xe8d36a, 0.9);
    for (const e of map.exits) {
      if (e.id === "coop" || e.id === "barn" || e.id === "greenhouse") continue;
      gfx
        .fillStyle(0xffffff, 0.25)
        .fillRect(e.x * ts, e.y * ts, e.w * ts, e.h * ts);
    }
    // The other buildings stand where they are.
    for (const p of pondsOf(g)) {
      const r = footprint("pond", p.x, p.y);
      gfx
        .fillStyle(ROOF.pond, 0.9)
        .fillRect(r.x * ts, r.y * ts, r.w * ts, r.h * ts);
    }
    for (const c of g.cabins?.cabins ?? []) {
      if (c.id === this.cabinId && this.building === "cabin") continue;
      const r = cabinRect(c);
      gfx
        .fillStyle(ROOF.cabin, 0.9)
        .fillRect(r.x * ts, r.y * ts, r.w * ts, r.h * ts);
    }
    for (const b of ["coop", "barn", "stable", "greenhouse"] as const) {
      if (b === this.building) continue;
      const r = placedFootprint(g, b, this.mapId);
      if (r) this.drawBuilding(b, r.x, r.y, 0.9);
    }
    const silo = SILO_SITES[this.mapId];
    if (silo && g.animals.silo)
      gfx
        .fillStyle(0x9aa0a6, 0.9)
        .fillRect(
          silo.x * ts,
          silo.y * ts,
          SILO_FOOTPRINT.w * ts,
          SILO_FOOTPRINT.h * ts,
        );
    // The ghost.
    const blockers =
      this.building === "pond"
        ? pondBlockers(g, map, this.mapId, this.gx, this.gy)
        : this.building === "cabin"
          ? cabinBlockers(g, map, this.mapId, this.cabinId, this.gx, this.gy)
          : placementBlockers(
              g,
              map,
              this.mapId,
              this.building,
              this.gx,
              this.gy,
            );
    const pondWhy = this.building === "pond" ? pondOrderProblem(g) : undefined;
    // A pond also needs its price in hand, so a spot is not free without it.
    this.free = blockers.length === 0 && pondWhy === undefined;
    const fp = footprint(this.building, this.gx, this.gy);
    const door =
      this.building === "pond"
        ? { x: -1, y: -2 }
        : this.building === "cabin"
          ? cabinDoorTile({ x: this.gx, y: this.gy })
          : doorAt(this.building, this.gx, this.gy);
    const bad = new Set(blockers.map((b) => `${b.x},${b.y}`));
    const cells = [
      ...Array.from({ length: fp.w * fp.h }, (_, i) => ({
        x: fp.x + (i % fp.w),
        y: fp.y + Math.floor(i / fp.w),
      })),
      ...(this.building === "pond" ? [] : [{ x: door.x, y: door.y + 1 }]),
    ];
    for (const c of cells) {
      const isBad = bad.has(`${c.x},${c.y}`);
      tile(c.x, c.y, isBad ? 0xd9362b : 0x3fbf5a, 0.55);
      if (isBad)
        gfx
          .lineStyle(2, 0xff2a1a, 1)
          .strokeRect(c.x * ts + 1, c.y * ts + 1, ts - 2, ts - 2);
    }
    if (
      this.building !== "pond" &&
      (this.building === "cabin" ||
        this.building === "greenhouse" ||
        FOOTPRINTS[this.building].door)
    )
      gfx
        .fillStyle(0x4a3220, 0.9)
        .fillRect(door.x * ts + 3, door.y * ts + 2, ts - 6, ts - 2);
    const first = blockers[0];
    this.info.setText(
      this.free
        ? "This spot is free."
        : first === undefined
          ? (pondWhy ?? "")
          : `Blocked: ${first.why}.${blockers.length > 1 ? ` And ${blockers.length - 1} more tile${blockers.length > 2 ? "s" : ""}.` : ""}`,
    );
    this.confirmBox.setDisabled(!this.free);
  }

  private drawBuilding(b: Placeable, x: number, y: number, a: number): void {
    const ts = maps.get(this.mapId).tileSize;
    const f = footprintAt(b, x, y);
    this.gfx.fillStyle(ROOF[b], a).fillRect(f.x * ts, f.y * ts, f.w * ts, ts);
    this.gfx
      .fillStyle(0xc9a26b, a)
      .fillRect(f.x * ts, (f.y + 1) * ts, f.w * ts, (f.h - 1) * ts);
  }
}
