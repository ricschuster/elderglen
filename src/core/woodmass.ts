/** A group of up to this many tree cells in open ground is bushes, not a wood. */
export const LONE_TREES = 3;

/**
 * Which tree cells are part of a wood: `1` for a cell of a group (touching on any of the
 * eight sides) of more than `LONE_TREES` cells or one that reaches the map's edge, `0`
 * for every other cell, a lone tree or bush included.
 */
export function woodMasses(
  width: number,
  height: number,
  isTree: (x: number, y: number) => boolean,
): Uint8Array {
  const out = new Uint8Array(width * height);
  const seen = new Uint8Array(width * height);
  for (let start = 0; start < seen.length; start++) {
    if (seen[start] || !isTree(start % width, Math.floor(start / width)))
      continue;
    seen[start] = 1;
    const group = [start];
    let edge = false;
    // The list grows while it is walked: a flood fill.
    for (const i of group) {
      const x = i % width;
      const y = (i - x) / width;
      if (x === 0 || y === 0 || x === width - 1 || y === height - 1)
        edge = true;
      for (let ny = Math.max(0, y - 1); ny <= Math.min(height - 1, y + 1); ny++)
        for (
          let nx = Math.max(0, x - 1);
          nx <= Math.min(width - 1, x + 1);
          nx++
        ) {
          const j = ny * width + nx;
          if (seen[j] || !isTree(nx, ny)) continue;
          seen[j] = 1;
          group.push(j);
        }
    }
    if (edge || group.length > LONE_TREES) for (const i of group) out[i] = 1;
  }
  return out;
}
