import type Phaser from "phaser";
import { fitIcon } from "./icon-fit";
import { WINDOW_FILL } from "./panel";
import { COLOR, fontPx, INK, panel, TEXT } from "./ui-kit";

/**
 * The little feast for a finished bundle (note 150, comment 19): its goods fly together into a
 * parcel tied with a ribbon, sparkles burst, and a banner says which bundle is done, what it
 * gives and how far the room has come. About two and a half seconds; any press ends it.
 */

export interface PartyLook {
  title: string;
  /** Texture keys of the bundle's goods. */
  goods: string[];
  reward: { icon?: string; words: string };
  room: string;
}

const CX = 480;
const CY = 248;
const DEPTH = 100;
const LENGTH_MS = 2600;
/** A press this soon after the start is the one that finished the bundle. */
const ARM_MS = 250;

/** Start it. Returns the way to end it early; `done` runs once, however it ends. */
export function hallParty(
  scene: Phaser.Scene,
  look: PartyLook,
  done: () => void,
): () => void {
  const made: Phaser.GameObjects.GameObject[] = [];
  const add = <T extends Phaser.GameObjects.GameObject>(o: T): T => {
    made.push(o);
    (o as T & Phaser.GameObjects.Components.Depth).setDepth(DEPTH);
    return o;
  };
  let armed = false;
  let over = false;
  const end = () => {
    if (over || !armed) return;
    finish();
  };
  const finish = () => {
    if (over) return;
    over = true;
    timers.forEach((t) => t.remove());
    for (const o of made) {
      scene.tweens.killTweensOf(o);
      o.destroy();
    }
    done();
  };
  const after = (ms: number, run: () => void) =>
    scene.time.delayedCall(ms, run);

  const dim = add(
    scene.add
      .rectangle(CX, 270, WINDOW_FILL, WINDOW_FILL, COLOR.outline, 0.72)
      .setInteractive(),
  );
  dim.on("pointerdown", end);

  add(panel(scene, 140, 48, 680, 100, "dialogue"));
  const title = add(
    scene.add
      .text(CX, 98, look.title, {
        ...fontPx(5),
        color: INK.ink,
      })
      .setOrigin(0.5),
  );
  if (title.width > 620) title.setScale(620 / title.width);

  // The goods start on a ring and fly into the middle.
  look.goods.forEach((key, i) => {
    const a = (i / look.goods.length) * Math.PI * 2 - Math.PI / 2;
    const icon = add(
      scene.add.image(CX + Math.cos(a) * 300, CY + Math.sin(a) * 76, key),
    );
    fitIcon(icon, key, 56);
    scene.tweens.add({
      targets: icon,
      x: CX,
      y: CY,
      alpha: 0.2,
      delay: 250 + i * 40,
      duration: 600,
      ease: "Back.easeIn",
      onComplete: () => icon.setVisible(false),
    });
  });

  const timers = [
    after(ARM_MS, () => (armed = true)),
    after(LENGTH_MS, finish),
    after(850 + look.goods.length * 40, () => {
      parcel(scene, add);
      sparkles(scene, add);
    }),
  ];

  add(panel(scene, 180, 336, 600, 132, "panel", false));
  const words = add(
    scene.add.text(0, 376, look.reward.words, TEXT.title).setOrigin(0, 0.5),
  );
  const iconW = look.reward.icon ? 56 : 0;
  if (words.width > 540 - iconW) words.setScale((540 - iconW) / words.width);
  const left = CX - (words.displayWidth + iconW) / 2;
  words.setX(left + iconW);
  if (look.reward.icon)
    fitIcon(
      add(scene.add.image(left + 24, 376, look.reward.icon)),
      look.reward.icon,
      48,
    );
  add(
    scene.add
      .text(CX, 432, look.room, { ...TEXT.title, color: INK.good })
      .setOrigin(0.5),
  );

  scene.events.once("shutdown", () => (over = true));
  return end;
}

type Add = <T extends Phaser.GameObjects.GameObject>(o: T) => T;

/** A parcel in brown paper with a red ribbon and bow, popping into place. */
function parcel(scene: Phaser.Scene, add: Add): void {
  const g = add(scene.add.graphics()).setPosition(CX, CY);
  g.fillStyle(COLOR.outline).fillRect(-68, -44, 136, 100);
  g.fillStyle(0xc89a62).fillRect(-64, -40, 128, 92);
  g.fillStyle(0xdcb27a).fillRect(-64, -40, 128, 20);
  g.fillStyle(0xb8382a).fillRect(-12, -40, 24, 92).fillRect(-64, -4, 128, 20);
  // The bow: two loops and a knot.
  g.fillStyle(COLOR.outline)
    .fillTriangle(0, -40, -50, -72, -48, -30)
    .fillTriangle(0, -40, 50, -72, 48, -30);
  g.fillStyle(0xd8503a)
    .fillTriangle(-4, -42, -44, -66, -42, -35)
    .fillTriangle(4, -42, 44, -66, 42, -35);
  g.fillStyle(COLOR.outline).fillRect(-14, -54, 28, 24);
  g.fillStyle(0xb8382a).fillRect(-10, -50, 20, 16);
  g.setScale(0.2);
  scene.tweens.add({
    targets: g,
    scale: 1,
    duration: 320,
    ease: "Back.easeOut",
  });
}

/** Four pointed stars thrown outward from the parcel. */
function sparkles(scene: Phaser.Scene, add: Add): void {
  for (let i = 0; i < 28; i++) {
    const a = (i / 28) * Math.PI * 2;
    const far = 110 + (i % 4) * 50;
    const size = 8 + (i % 3) * 5;
    const star = add(
      scene.add.star(CX, CY, 4, size / 3, size, i % 2 ? 0xffe08a : 0xffffff),
    );
    scene.tweens.add({
      targets: star,
      x: CX + Math.cos(a) * far * 2,
      y: CY + Math.sin(a) * far * 0.6,
      angle: 180,
      alpha: 0,
      duration: 900 + (i % 5) * 120,
      ease: "Cubic.easeOut",
    });
  }
}
