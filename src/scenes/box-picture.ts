import Phaser from "phaser";

/**
 * Keep a game box's picture blended at its pixel edges while it is drawn at a fraction
 * (`setSmoothPixelArt` in the box's layout). Every `refresh` of a canvas texture sets its filter
 * back to nearest, so it is put right again before each frame is drawn.
 */
export function keepBlended(
  scene: Phaser.Scene,
  picture: Phaser.GameObjects.Image,
): void {
  const blend = () => {
    if (picture.texture.smoothPixelArt)
      picture.texture.setFilter(Phaser.Textures.FilterMode.LINEAR);
  };
  scene.events.on(Phaser.Scenes.Events.PRE_RENDER, blend);
  scene.events.once(Phaser.Scenes.Events.SHUTDOWN, () =>
    scene.events.off(Phaser.Scenes.Events.PRE_RENDER, blend),
  );
}
