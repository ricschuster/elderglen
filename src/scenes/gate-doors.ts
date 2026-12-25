import type Phaser from "phaser";
import { audio } from "../audio/engine";
import {
  DOOR_OPEN_FRAME,
  doorHeld,
  type DoorPasser,
  doorPlace,
  type GateDoorLook,
  gateDoorLook,
} from "../core/gate-doors";
import type { GateRect } from "../core/map";
import { sortDepth } from "./depth";

/** Milliseconds a frame of the swing shows. */
const FRAME_MS = 60;

interface Door {
  gate: GateRect;
  look: GateDoorLook;
  image: Phaser.GameObjects.Image;
  frame: number;
  ms: number;
}

/** The doors of a map's private rooms (note 146 G6): shut, and swung open for whoever may pass. */
export class GateDoors {
  private readonly doors: Door[] = [];

  constructor(scene: Phaser.Scene, mapId: string, gates: readonly GateRect[]) {
    for (const gate of gates) {
      const look = gateDoorLook(mapId, gate.rule);
      if (!look || !scene.textures.exists(`int-door-${look.look}-0`)) continue;
      const image = scene.add
        .image(0, 0, `int-door-${look.look}-0`)
        .setOrigin(0, 0)
        .setFlipX(look.swing === "west");
      const door = { gate, look, image, frame: 0, ms: 0 };
      this.doors.push(door);
      this.draw(door);
    }
  }

  get images(): Phaser.GameObjects.Image[] {
    return this.doors.map((d) => d.image);
  }

  private draw(d: Door): void {
    const key = `int-door-${d.look.look}-${d.frame}`;
    const at = doorPlace(d.look.look, d.gate, d.frame);
    // The hatch has no open picture: drawn back, it is out of sight.
    const has = d.image.scene.textures.exists(key);
    if (has) d.image.setTexture(key);
    d.image
      .setVisible(has)
      .setPosition(at.x, at.y)
      .setDepth(sortDepth(at.sortY));
  }

  /**
   * One step. `me` counts only at a gate that lets this player in (`shut` is the rule that blocks
   * them); `others`, the residents and the other players, always open the door they walk through.
   */
  update(
    delta: number,
    me: DoorPasser,
    shut: (gate: GateRect) => boolean,
    others: readonly DoorPasser[],
  ): void {
    for (const d of this.doors) {
      const open = d.frame > 0;
      const mine = !shut(d.gate) && doorHeld(d.gate, me, open);
      const want =
        mine || others.some((p) => doorHeld(d.gate, p, open))
          ? DOOR_OPEN_FRAME
          : 0;
      if (want === d.frame) {
        d.ms = 0;
        continue;
      }
      if (mine && d.frame === 0 && d.ms === 0) audio.sfx("door.open");
      d.ms += delta;
      if (d.ms < FRAME_MS && d.frame !== 0) continue;
      d.ms = 0;
      d.frame += Math.sign(want - d.frame);
      this.draw(d);
    }
  }
}
