/** Foot points from the name files' `anchors`, by texture key, in the cell's pixels. */
const anchors = new Map<string, [number, number]>();

/** Notes a key's foot point; a painter in a worker has no name files and is told them. */
export function setAnchor(key: string, at: [number, number]): void {
  anchors.set(key, at);
}

/** A sheet key's anchor (a trunk base, a wall's foot centre), if its name file gives one. */
export function artAnchor(key: string): [number, number] | undefined {
  return anchors.get(key);
}
