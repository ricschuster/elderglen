import {
  type Animal,
  BUILDINGS,
  BUILDING_ORDER,
  HAY_PRICE,
  SPECIES,
  type Species,
  animalProblem,
  animalsIn,
  capacityOf,
  coatName,
  defaultName,
  isBuilt,
  rollCoat,
  speciesOf,
  tierOf,
} from "../core/animals";
import { cleanName } from "../core/guards";
import { farmDecorForSale, farmDecorProblem } from "../core/farmdecor";
import {
  ANIMAL_CATALOGUE,
  ANIMAL_CATALOGUE_PRICE,
  COOP_HEATER,
  HEATER_PRICE,
  itemById,
} from "../core/items";
import { catalogueProblem, rowOpen } from "../core/yeartwo";
import { placeableById } from "../core/placeables";
import type { Intent } from "../core/protocol";
import { keeperAdvice } from "../core/forestfolk";
import { keeperShown } from "../core/shopkeepers";
import { animalTexture } from "./art-animal";
import { ask } from "./ask";
import { CounterScene, type CounterRow } from "./CounterScene";
import { closeWhenDone } from "./guestlive";
import type { NameAsk } from "./NameScene";

/**
 * The animal keeper's counter in the Forest farmstead (notes 72, 23 and 153): young
 * animals for the coop and barn the player has built, and hay and other goods. The
 * carpenter builds and upgrades the buildings. She asks first which of the two; each
 * opens the shared shop screen. Opens from the keeper's house.
 */
export class KeeperScene extends CounterScene {
  /** The animal offered but not yet paid for: its coat is rolled and named first (note 140 ruling 9). */
  private offer?: { species: Species; coat: number; name: string };

  constructor() {
    super("keeper");
  }

  init(): void {
    super.init();
    this.offer = undefined;
  }

  create(): void {
    closeWhenDone(this);
    ask(
      this,
      keeperShown(this.state, "farm-supplies"),
      "Animals, or things for them?",
      [
        { text: "Hay and goods", run: () => this.supplies() },
        { text: "Young animals", run: () => this.youngAnimals() },
        { text: "Leave", run: () => super.close() },
      ],
    );
  }

  private supplies(): void {
    this.counter("Hay and goods", "farm-supplies", () => this.supplyRows());
  }

  private youngAnimals(): void {
    this.counter("Young animals", "farm-animals", () =>
      this.offer ? this.offerRows(this.offer) : this.animalRows(),
    );
  }

  private counter(
    title: string,
    keeper: "farm-supplies" | "farm-animals",
    rows: () => CounterRow[],
  ): void {
    this.openCounter({ title, keeper, rows });
    this.say(keeperAdvice(this.state.day.clock.day));
  }

  /** The rules' own reason, unless the price is short too: the screen says that. */
  private why(problem: string | undefined, price: number): { why?: string } {
    return problem && this.state.money >= price
      ? { why: problem.replace(/\.$/, "") }
      : {};
  }

  private animalRows(): CounterRow[] {
    const g = this.state;
    const rows: CounterRow[] = [];
    for (const id of BUILDING_ORDER) {
      if (!isBuilt(g.animals, id)) continue;
      const info = BUILDINGS[id];
      for (const sp of speciesOf(id)) {
        const { price, name } = SPECIES[sp];
        rows.push({
          name: `Young ${name.toLowerCase()}`,
          icon: this.youngPicture(sp, 0),
          coin: price,
          ...this.why(animalProblem(g, sp), price),
          about: `It grows up in a few days. ${animalsIn(g, id).length} of ${capacityOf(id, tierOf(g.animals, id))} places in the ${info.noun} are taken.`,
          run: () => this.buyAnimal(sp),
        });
      }
    }
    if (rows.length > 0) return rows;
    const why = "The carpenter builds them";
    return [
      {
        name: "No coop or barn yet",
        why,
        about: "Come back with a coop or a barn standing.",
        run: () => this.refuse(`${why}.`),
      },
    ];
  }

  private supplyRows(): CounterRow[] {
    const g = this.state;
    const rows: CounterRow[] = [];
    if (g.animals.coopBuilt || g.animals.barnBuilt) {
      rows.push({
        name: "Hay, 10 bales",
        item: "hay",
        have: g.inventory.count("hay"),
        coin: HAY_PRICE * 10,
        about: "Ten bales of hay, into your pack.",
        run: () => this.buyHay(),
      });
      rows.push({
        name: "Heater",
        item: COOP_HEATER,
        have: g.inventory.count(COOP_HEATER),
        coin: HEATER_PRICE,
        about: "One for the coop or the barn, placed from the building's menu.",
        run: () => this.buyHeater(),
      });
    }
    if (rowOpen(ANIMAL_CATALOGUE, g.day.clock.day))
      rows.push({
        name: "Animal Catalog",
        item: ANIMAL_CATALOGUE,
        have: g.inventory.count(ANIMAL_CATALOGUE),
        coin: ANIMAL_CATALOGUE_PRICE,
        ...this.why(catalogueProblem(g), ANIMAL_CATALOGUE_PRICE),
        about: "Animal Catalog: bought once.",
        run: () => this.buyCatalogue(),
      });
    for (const id of farmDecorForSale()) {
      const price = placeableById(id)!.price ?? 0;
      const name = itemById(id)?.name ?? id;
      rows.push({
        name,
        item: id,
        have: g.inventory.count(id),
        coin: price,
        ...this.why(farmDecorProblem(g, id), price),
        about: `${name}: a farm decoration.`,
        run: () => this.buyDecor(id),
      });
    }
    return rows;
  }

  /** A young animal's own picture, cut from its sheet for the list. */
  private youngPicture(species: Species, coat: number): string {
    const key = `shop-young-${species}-${coat}`;
    if (this.textures.exists(key)) return key;
    const sheet = animalTexture(this, { species, coat, age: 0 } as Animal);
    const f = this.textures.getFrame(sheet, "down-0");
    const w = f.cutWidth;
    const h = f.cutHeight;
    const cell = document.createElement("canvas");
    cell.width = w;
    cell.height = h;
    const ctx = cell.getContext("2d")!;
    const source = f.source.image as CanvasImageSource;
    ctx.drawImage(source, f.cutX, f.cutY, w, h, 0, 0, w, h);
    // Cut to the animal itself: its cell has empty room round it, and it would look tiny.
    const { data } = ctx.getImageData(0, 0, w, h);
    let [left, top, right, bottom] = [w, h, 0, 0];
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++)
        if (data[(y * w + x) * 4 + 3]! > 0) {
          left = Math.min(left, x);
          top = Math.min(top, y);
          right = Math.max(right, x + 1);
          bottom = Math.max(bottom, y + 1);
        }
    const cw = Math.max(1, right - left);
    const ch = Math.max(1, bottom - top);
    const tex = this.textures.createCanvas(key, cw, ch)!;
    tex.getContext().drawImage(cell, left, top, cw, ch, 0, 0, cw, ch);
    tex.refresh();
    return key;
  }

  /** Send a buy through the dispatcher. `done` is the line for a bought item; a guest's answer comes later. */
  private sendBuy(intent: Record<string, unknown>, done: string): void {
    this.act({ kind: "keeper-buy", ...intent } as Intent, done);
  }

  private buyDecor(id: string): void {
    this.sendBuy({ what: "decor", id }, "She wraps it up. It is in your pack.");
  }

  private buyCatalogue(): void {
    this.sendBuy(
      { what: "catalogue" },
      "She hands you the catalog. It is in your pack.",
    );
  }

  private buyHeater(): void {
    this.sendBuy(
      { what: "heater" },
      "She wraps a heater for you. It is in your pack.",
    );
  }

  private buyAnimal(species: Species): void {
    const problem = animalProblem(this.state, species);
    if (problem !== undefined) return this.refuse(problem);
    // The coat is rolled now and shown before paying; going back and pressing Buy again rolls anew.
    this.offer = {
      species,
      coat: rollCoat(species, Math.random),
      name: defaultName(this.state),
    };
    this.firstRow();
    this.say(`She leads out a young ${this.offerNoun(this.offer)}.`);
  }

  private offerNoun(o: { species: Species; coat: number }): string {
    const coat = coatName(o.species, o.coat);
    return `${coat ? `${coat} ` : ""}${SPECIES[o.species].name.toLowerCase()}`;
  }

  /** The offered animal: buy it, name it, or go back without paying. */
  private offerRows(o: {
    species: Species;
    coat: number;
    name: string;
  }): CounterRow[] {
    const icon = this.youngPicture(o.species, o.coat);
    const about = `Young ${this.offerNoun(o)}, called ${o.name}.`;
    return [
      {
        name: "Buy it",
        icon,
        coin: SPECIES[o.species].price,
        about,
        run: () => this.takeOffer(),
      },
      { name: `Name it (${o.name})`, icon, about, run: () => this.nameOffer() },
      { name: "Back", about, run: () => this.back() },
    ];
  }

  /** Ask on the game's naming screen. Cancel or an empty name keeps the name as it is. */
  private nameOffer(): void {
    const o = this.offer;
    if (!o) return;
    const ask: NameAsk = {
      title: `Name your new ${this.offerNoun(o)}`,
      value: o.name,
      back: this.scene.key,
      done: (asked) => {
        const name = cleanName(asked ?? "");
        if (name) o.name = name;
        this.say(`She leads out a young ${this.offerNoun(o)}.`);
      },
    };
    this.scene.launch("name-horse", { ask });
    this.scene.pause();
  }

  private takeOffer(): void {
    const o = this.offer;
    if (!o) return;
    this.offer = undefined;
    this.firstRow();
    this.sendBuy(
      { what: "animal", species: o.species, name: o.name, coat: o.coat },
      `${o.name} is in the ${BUILDINGS[SPECIES[o.species].building].noun}. It needs no hay on the first day.`,
    );
  }

  private back(): void {
    this.offer = undefined;
    this.firstRow();
    this.say("Another time, then.");
  }

  private buyHay(): void {
    this.sendBuy({ what: "hay", n: 10 }, "Bought 10 hay. It is in your pack.");
  }

  /** Esc and Close leave the offer first, as Back does. */
  protected close(): void {
    if (this.offer) this.back();
    else super.close();
  }
}
