/** Which picture a placed furniture piece draws (note 130, FW1). Pure: the scene says which frames exist. */

/** The frame a piece draws at a turn, and whether it is flipped sideways and is the lit picture. */
export interface FurnitureFrame {
  key: string;
  flipX: boolean;
  lit: boolean;
}

/** The sheet cell name of a piece at a turn, and of its lit picture. */
export const furnitureFrameKey = (id: string, rot: number, lit = false) =>
  `${id}-${rot}${lit ? "-lit" : ""}`;

/**
 * The picture for a piece at a turn, or undefined when it draws its placeholder block. Turn 3 with no
 * picture of its own uses turn 1 flipped; a turn with no picture and no mirror gives undefined. When
 * `wantLit` is set the lit picture is used if there is one, else the plain picture.
 */
export function furnitureFrame(
  id: string,
  rot: number,
  has: (key: string) => boolean,
  wantLit = false,
): FurnitureFrame | undefined {
  const find = (r: number, flipX: boolean): FurnitureFrame | undefined => {
    const plain = furnitureFrameKey(id, r);
    if (!has(plain)) return undefined;
    const litKey = furnitureFrameKey(id, r, true);
    if (wantLit && has(litKey)) return { key: litKey, flipX, lit: true };
    return { key: plain, flipX, lit: false };
  };
  const own = find(rot, false);
  if (own) return own;
  return rot === 3 ? find(1, true) : undefined;
}
