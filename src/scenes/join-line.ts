// The host's address, for a guest who types it in (note 53). The first time it is to be read, so it
// opens the box; every later map the host walks into only lists it with the news, or the box would
// stop the host, and the animals they run for a guest (note 140 A4e), at each door.

const told = new WeakSet<object>();

/** How to show the address on the map just entered; undefined when there is none. */
export function joinLine(session: {
  host: { address?: string; port: number };
}): { text: string; first: boolean } | undefined {
  const { address, port } = session.host;
  if (!address) return undefined;
  const first = !told.has(session);
  told.add(session);
  return { text: `Others can join at ${address}:${port}`, first };
}
