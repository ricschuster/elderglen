import hatData from "../content/hats.json";
import { clampTint, pieceById, type PieceKind, type Tint } from "./clothes";

/**
 * Hats (`docs/design/10_customisation.md`): cosmetic only, drawn on the player.
 * Content lives in `src/content/hats.json`. A hat comes from a festival, as a
 * gift or from its counter (`festivals.ts`).
 */
export interface HatDef {
  id: string;
  name: string;
  /** Placeholder colour for the world sprite, as `#rrggbb`. */
  color: string;
  /** The slayer goal whose completion hands this hat over (note 22): worn gear, no stat (placeholder). */
  slayer?: string;
  /** What Maren charges for it in her reward shop (note 22). */
  rebuy?: number;
}

export const HATS = hatData as HatDef[];

export function hatById(id: string): HatDef | undefined {
  return HATS.find((h) => h.id === id);
}

/** Where a hat the player was just given is (note 169, ruling 3). True with room in the pack and without. */
export const HAT_HOW =
  "It is in your backpack, or comes by post if that is full.";

/** What a wearable piece of this note is: a hat, a shirt or trousers. */
export type WearKind = "hat" | PieceKind;
export const WEAR_KINDS: readonly WearKind[] = ["hat", "shirt", "pants"];

export const isWearKind = (v: unknown): v is WearKind =>
  WEAR_KINDS.includes(v as WearKind);

/** The data row of a piece, by its own id (`straw-boater`, not the item id). */
export const wearDef = (kind: WearKind, id: string) =>
  kind === "hat" ? hatById(id) : pieceById(kind, id);

/**
 * The item id of a piece (note 169): `hat:straw-boater`, and `hat:straw-boater#210.500.800` when dyed (hue in
 * degrees, strength and light in thousandths). The kind in front keeps it apart from every other item, and no
 * part is an `@`, which is a good's quality. One look has one id, so equal ids are equal pieces.
 */
export function wearId(kind: WearKind, id: string, tint?: Tint): string {
  const base = `${kind}:${id}`;
  if (!tint) return base;
  const t = clampTint(tint);
  return `${base}#${t.h}.${Math.round(t.s * 1000)}.${Math.round(t.v * 1000)}`;
}

export interface WearParts {
  kind: WearKind;
  /** The piece's own id. */
  id: string;
  tint?: Tint;
}

const WEAR_ID = /^(hat|shirt|pants):([^#:]+)(?:#(\d+)\.(\d+)\.(\d+))?$/;

/** The kind, piece and dye of a wear item id, undefined for any other id. */
export function wearParts(item: string): WearParts | undefined {
  const m = WEAR_ID.exec(item);
  if (!m) return undefined;
  const kind = m[1] as WearKind;
  const id = m[2]!;
  if (!wearDef(kind, id)) return undefined;
  if (m[3] === undefined) return { kind, id };
  const tint = { h: +m[3], s: +m[4]! / 1000, v: +m[5]! / 1000 };
  // A dye written another way is not an id, or one look would have two.
  return wearId(kind, id, tint) === item ? { kind, id, tint } : undefined;
}

export const isWearItem = (item: string): boolean =>
  wearParts(item) !== undefined;

/** The name of a wear item: the piece's own, or "Dyed [name]". */
export function wearName(item: string): string | undefined {
  const p = wearParts(item);
  const name = p && wearDef(p.kind, p.id)!.name;
  return p?.tint ? `Dyed ${name!.toLowerCase()}` : name;
}

/**
 * What a player wears of hats and clothes, and every piece they have ever had (note 169). The pieces themselves are
 * items: in the pack, a chest, a dresser, or here in one of three slots. A worn piece is in no other place.
 */
export class Wardrobe {
  private slots: Partial<Record<WearKind, string>> = {};
  /** Undyed item ids of every piece ever had, in the order they came (ruling 6). */
  private ever = new Set<string>();
  /** Pieces an old save kept in its list, until `dresser.ts` puts them in the house. */
  private old: string[] = [];

  /** The item worn in a slot, dye included. */
  wornItem(kind: WearKind): string | undefined {
    return this.slots[kind];
  }

  /**
   * Put an item in a slot, or empty it with undefined. Returns what was there, which the caller must put
   * somewhere: this moves nothing in or out of the pack (`wear.ts` does).
   */
  setWorn(kind: WearKind, item: string | undefined): string | undefined {
    const was = this.slots[kind];
    if (item === undefined) delete this.slots[kind];
    else {
      if (wearParts(item)?.kind !== kind) throw new Error(`not a ${kind}`);
      this.slots[kind] = item;
      this.note(item);
    }
    return was;
  }

  /** The worn piece's own id, without its dye. */
  wornOf(kind: WearKind): string | undefined {
    const item = this.slots[kind];
    return item === undefined ? undefined : wearParts(item)!.id;
  }

  get worn(): string | undefined {
    return this.wornOf("hat");
  }

  get shirtWorn(): string | undefined {
    return this.wornOf("shirt");
  }

  get pantsWorn(): string | undefined {
    return this.wornOf("pants");
  }

  /** The dye on the worn piece, when `id` is the one worn. */
  tintOf(kind: WearKind, id: string): Tint | undefined {
    const item = this.slots[kind];
    const p = item === undefined ? undefined : wearParts(item);
    return p?.id === id ? p.tint : undefined;
  }

  /** Dye the worn piece, or take its dye off with undefined. False with none on. */
  dyeWorn(kind: WearKind, tint: Tint | undefined): boolean {
    const id = this.wornOf(kind);
    if (id === undefined) return false;
    this.slots[kind] = wearId(kind, id, tint);
    return true;
  }

  /** Remember that the player has had this piece. False for another item, or one already known. */
  note(item: string): boolean {
    const p = wearParts(item);
    if (!p) return false;
    const key = wearId(p.kind, p.id);
    if (this.ever.has(key)) return false;
    this.ever.add(key);
    return true;
  }

  /** True when the player has ever had the hat, whatever became of it. */
  has(id: string): boolean {
    return this.ever.has(wearId("hat", id));
  }

  hasPiece(kind: PieceKind, id: string): boolean {
    return this.ever.has(wearId(kind, id));
  }

  private everOf(kind: WearKind): string[] {
    return [...this.ever].flatMap((item) => {
      const p = wearParts(item)!;
      return p.kind === kind ? [p.id] : [];
    });
  }

  /** Every hat ever had, by its own id, in the order they came. */
  list(): string[] {
    return this.everOf("hat");
  }

  listPieces(kind: PieceKind): string[] {
    return this.everOf(kind);
  }

  /** Forget a kind: what is worn of it and the record. Only the debug menu does this. */
  clear(kind: WearKind): void {
    delete this.slots[kind];
    for (const item of this.ever)
      if (wearParts(item)!.kind === kind) this.ever.delete(item);
  }

  /** The pieces an old save had put away, handed over once. */
  takeOld(): string[] {
    return this.old.splice(0);
  }

  save(): WardrobeSave {
    return { on: { ...this.slots }, ever: [...this.ever] };
  }

  /** Restore from a save, dropping unknown pieces. A save from before note 169 is read by `loadOld`. */
  load(raw: unknown): void {
    this.slots = {};
    this.ever = new Set();
    this.old = [];
    if (typeof raw !== "object" || raw === null) return;
    const data = raw as Partial<WardrobeSave>;
    if (!Array.isArray(data.ever)) return this.loadOld(raw as OldWardrobeSave);
    for (const item of data.ever) if (typeof item === "string") this.note(item);
    const on: Record<string, unknown> =
      typeof data.on === "object" && data.on !== null ? data.on : {};
    for (const kind of WEAR_KINDS) {
      const item = on[kind];
      if (typeof item === "string" && wearParts(item)?.kind === kind)
        this.setWorn(kind, item);
    }
  }

  /** The list of notes 10 and 96: what was worn stays on, the rest waits in `old` (ruling 8). */
  private loadOld(data: OldWardrobeSave): void {
    const rows = [
      ["hat", data.owned, data.worn],
      ["shirt", data.shirts, data.shirtWorn],
      ["pants", data.pants, data.pantsWorn],
    ] as const;
    for (const [kind, ids, worn] of rows) {
      if (!Array.isArray(ids)) continue;
      for (const id of new Set<unknown>(ids)) {
        if (typeof id !== "string" || !wearDef(kind, id)) continue;
        const item = wearId(kind, id, oldTint(data.tints, `${kind}:${id}`));
        if (id === worn) this.setWorn(kind, item);
        else {
          this.note(item);
          this.old.push(item);
        }
      }
    }
  }
}

function oldTint(tints: unknown, key: string): Tint | undefined {
  if (typeof tints !== "object" || tints === null) return undefined;
  const t = (tints as Record<string, Partial<Tint> | null>)[key];
  return t && [t.h, t.s, t.v].every((n) => Number.isFinite(n))
    ? (t as Tint)
    : undefined;
}

export interface WardrobeSave {
  /** The items worn, by slot. */
  on: Partial<Record<WearKind, string>>;
  /** Every piece ever had, as undyed item ids. */
  ever: string[];
}

/** How a save kept hats and clothes before note 169. */
interface OldWardrobeSave {
  owned?: unknown;
  worn?: unknown;
  shirts?: unknown;
  pants?: unknown;
  shirtWorn?: unknown;
  pantsWorn?: unknown;
  tints?: unknown;
}
