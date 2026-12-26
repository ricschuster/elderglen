/** A way out of the map on screen: where it leads, and how far off it is, in tiles. */
export interface WayOut {
  map: string;
  dx: number;
  dy: number;
}

/**
 * The way out the player most likely takes: the nearest, those ahead of `heading` counted
 * nearer and those behind farther.
 */
export function rankWays(
  ways: readonly WayOut[],
  heading: { x: number; y: number },
): WayOut[] {
  const speed = Math.hypot(heading.x, heading.y);
  const cost = ({ dx, dy }: WayOut) => {
    const far = Math.hypot(dx, dy);
    if (far === 0 || speed === 0) return far;
    const ahead = (dx * heading.x + dy * heading.y) / (far * speed);
    return far * (1 - 0.7 * ahead * Math.min(1, speed));
  };
  return [...ways].sort((a, b) => cost(a) - cost(b));
}
