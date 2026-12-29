import type Phaser from "phaser";
import { WAIT, type Work } from "../core/work";
import { artAnchor } from "./art-anchors";
import type { Painted } from "./art-terrain";
import type { MapArtOptions } from "./mapart";

/**
 * Paints whole maps in workers of their own (note 150), so a map next door costs the game's
 * thread neither long steps nor garbage. A painter keeps the pictures it was given. Without
 * workers, or when a map is wanted before it is there, the game paints it itself.
 */

/** What the game tells a painter, and what it hears back. */
export type ToPainter =
  | { names: [key: string, anchor?: [number, number]][] }
  | { art: [key: string, picture: ImageBitmap][] }
  | { paint: MapArtOptions };
export type FromPainter =
  { need: string } | { painted: Painted | undefined } | { broken: string };

interface Ticket {
  options: MapArtOptions;
  painter?: Painter;
  over?: boolean;
  painted?: Painted;
}

interface Painter {
  worker: Worker;
  names: Set<string>;
  sent: Set<string>;
  /** Pictures on their way to it. */
  coming: number;
  job?: Ticket;
}

/** The pictures most maps are painted with: sent ahead, the others when they are missed. */
const USUAL = /^(ground-|tree-.*-grown-)/;
const SEASON = /spring|summer|fall|winter/;
/** How many pictures are sent in one step. */
const LOT = 24;

let makeWorker: (() => Worker) | undefined;
let painters: Painter[] | undefined;
const tickets = new WeakMap<object, Ticket>();

/** Where the painters come from. A worker is not told, so it makes no workers itself. */
export function setPainters(make: () => Worker): void {
  makeWorker = make;
}

function lose(painter: Painter): void {
  painter.worker.terminate();
  painters = painters?.filter((p) => p !== painter);
  if (painter.job) painter.job.over = true;
}

function hire(textures: Phaser.Textures.TextureManager): Painter[] {
  if (painters) return painters;
  painters = [];
  if (!makeWorker || typeof OffscreenCanvas === "undefined") return painters;
  const n = (navigator.hardwareConcurrency || 2) >= 6 ? 2 : 1;
  try {
    while (painters.length < n) {
      const worker = makeWorker();
      const painter: Painter = {
        worker,
        names: new Set(),
        sent: new Set(),
        coming: 0,
      };
      worker.onerror = () => lose(painter);
      worker.onmessage = (e: MessageEvent<FromPainter>) => {
        const said = e.data;
        const job = painter.job;
        if ("need" in said) {
          void send(painter, textures, [said.need]).then(
            () => {
              if (job) tell(painter, { paint: job.options });
            },
            () => lose(painter),
          );
          return;
        }
        painter.job = undefined;
        if (!job) return;
        job.over = true;
        if ("painted" in said) job.painted = said.painted;
      };
      painters.push(painter);
    }
  } catch {
    // No workers here: the game paints every map itself.
  }
  return painters;
}

function tell(painter: Painter, what: ToPainter, give?: Transferable[]): void {
  painter.worker.postMessage(what, give ?? []);
}

async function send(
  painter: Painter,
  textures: Phaser.Textures.TextureManager,
  keys: string[],
): Promise<void> {
  for (const key of keys) painter.sent.add(key);
  painter.coming += keys.length;
  try {
    const art = await Promise.all(
      keys.map(async (key): Promise<[string, ImageBitmap]> => {
        const source = textures.get(key).getSourceImage() as HTMLCanvasElement;
        return [key, await createImageBitmap(source)];
      }),
    );
    tell(
      painter,
      { art },
      art.map(([, picture]) => picture),
    );
  } finally {
    painter.coming -= keys.length;
  }
}

/**
 * The bake of `owner`'s map, painted by a worker, or undefined when the game must paint it:
 * there is no time to wait, or no worker. The map asked for first in a frame goes first.
 */
export function* paintAway(
  owner: object,
  textures: Phaser.Textures.TextureManager,
  options: MapArtOptions,
): Work<Painted | undefined> {
  let ticket = tickets.get(owner);
  if (!ticket) {
    if ((yield) === true) return undefined;
    if (hire(textures).length === 0) return undefined;
    tickets.set(owner, (ticket = { options }));
  }
  while (!ticket.over) {
    const free = ticket.painter ? undefined : painters?.find((p) => !p.job);
    if (free) {
      if (!(yield* prepare(free, textures, options.season))) break;
      // Taken only now: whoever gives up while preparing holds nobody up.
      if (free.job || !painters?.includes(free)) continue;
      free.job = ticket;
      ticket.painter = free;
      tell(free, { paint: options });
    }
    if (painters?.length === 0 || (yield WAIT) === true) break;
  }
  tickets.delete(owner);
  ticket.over = true;
  return ticket.painted;
}

/** Gives a painter the names and the usual pictures it lacks. False when there is no time. */
function* prepare(
  painter: Painter,
  textures: Phaser.Textures.TextureManager,
  season: string,
): Work<boolean> {
  const fresh = textures
    .getTextureKeys()
    .filter((k) => !painter.names.has(k) && !k.startsWith("mapart-"));
  if (fresh.length > 0) {
    for (const key of fresh) painter.names.add(key);
    tell(painter, { names: fresh.map((k) => [k, artAnchor(k)]) });
  }
  const lacks = [...painter.names].filter(
    (k) =>
      USUAL.test(k) &&
      (SEASON.exec(k)?.[0] ?? season) === season &&
      !painter.sent.has(k) &&
      textures.exists(k),
  );
  for (let i = 0; i < lacks.length; i += LOT) {
    if ((yield) === true) return false;
    // One that cannot be sent is missed later, and asked for by name.
    void send(painter, textures, lacks.slice(i, i + LOT)).catch(() => {});
  }
  while (painter.coming > 0) if ((yield WAIT) === true) return false;
  return (yield) !== true;
}
