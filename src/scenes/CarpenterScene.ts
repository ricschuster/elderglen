import { homeViewOf } from "../core/cabinhome";
import {
  CABIN_STYLES,
  CABIN_STYLE_NAMES,
  type CabinStyle,
} from "../core/cabins";
import { HARDWOOD } from "../core/items";
import { decorProblem, decorSoldBy } from "../core/decor";
import {
  STYLE_NAMES,
  catalogueProblem,
  cataloguePrice,
  catalogueItemOf,
  carpenterStock,
  type FurnitureStyle,
  furnitureProblem,
} from "../core/furniture";
import {
  BUILD_DAYS,
  HOUSE_UPGRADE_NAMES,
  RENOVATIONS,
  WAITING_ROOMS_LINE,
  nextUpgrade,
  WOOD,
} from "../core/house";
import {
  BUILDINGS,
  BUILDING_ORDER,
  type Building,
  buildingProblem,
  SILO_COST,
  isBuilt,
  nextBuildingUpgrade,
  upgradeProblem,
  IRON_BAR,
  BARN_BUILD_DAYS,
  COOP_BUILD_DAYS,
  SILO_BUILD_DAYS,
  STABLE_BUILD_DAYS,
} from "../core/animals";
import {
  moveProblem,
  orderProblem,
  refundOf,
  removeProblem,
  type Placeable,
} from "../core/placement";
import { POND_BUILD_DAYS, POND_COST, pondOrderProblem } from "../core/pond";
import {
  keeperShown,
  rowWhy,
  shortWords,
  type CounterId,
  type GoodsPrice,
} from "../core/shopkeepers";
import type { MarkName } from "../core/marks";
import { iconKey } from "./art";
import { ask } from "./ask";
import { carpenterPictures } from "./carpenter-pictures";
import { CounterScene, type CounterRow } from "./CounterScene";
import { closeWhenDone } from "./guestlive";
import { currentSession, playerNameOf } from "../net/session";
import { demolishLine } from "../core/cabinmove";
import { LOCAL_PLAYER } from "../core/players";

/**
 * The carpenter's counter at the sawmill, on the shared shop screen (note 153). It asks first:
 * goods, building work on the farm, or renovations (note 85), and shows only that. It buys
 * nothing. The sawmill is paused behind it.
 */

/** The goods of a price, as the screen shows them; the coin apart. A building's cost says "iron" for bars. */
const goodsOf = (cost: object): GoodsPrice[] =>
  Object.entries(cost).flatMap(([id, n]) =>
    id !== "coin" && typeof n === "number" && n > 0
      ? [{ id: id === "iron" ? IRON_BAR : id, n }]
      : [],
  );

const WORK_DAYS = {
  coop: COOP_BUILD_DAYS,
  barn: BARN_BUILD_DAYS,
  stable: STABLE_BUILD_DAYS,
};

const OUT_LINE =
  "The carpenter is busy with your house. New building work must wait.";

export class CarpenterScene extends CounterScene {
  /** The building the player pressed Remove on once, waiting for the second press. */
  private removing: Building | "silo" | undefined;
  /** The cabin the host pressed Demolish on once, waiting for the second press. */
  private demolishing: number | undefined;

  constructor() {
    super("carpenter");
  }

  create(): void {
    closeWhenDone(this);
    this.removing = undefined;
    this.demolishing = undefined;
    ask(
      this,
      keeperShown(this.state, "carpenter"),
      homeViewOf(this.state).build
        ? "I'm on your house. What else?"
        : "What'll it be?",
      [
        { text: "Buy goods", run: () => this.goods() },
        { text: "Building work", run: () => this.work() },
        { text: "Renovations", run: () => this.renovations() },
        { text: "Leave", run: () => this.close() },
      ],
    );
  }

  private counter(
    title: string,
    keeper: CounterId,
    rows: () => CounterRow[],
    band = false,
  ): void {
    this.openCounter({ title, keeper, rows, band });
    // The placement screen reports back here, then the counter shows the result.
    this.events.off("placed");
    this.events.on("placed", (text: string) => this.say(text));
  }

  private goods(): void {
    this.counter("Furniture and goods", "carpenter", () => this.goodsRows());
  }

  private work(): void {
    this.counter(
      "Building work",
      "carpenter-work",
      () => this.workRows(),
      true,
    );
    if (homeViewOf(this.state).build) this.say(OUT_LINE);
  }

  private renovations(): void {
    this.counter("Renovations", "carpenter-reno", () => this.renovationRows());
  }

  /** One row: a price in coin and goods, and why it cannot be done now. */
  private row(
    name: string,
    run: () => void,
    o: {
      about: string;
      item?: string;
      icon?: string;
      /** A building's own picture (a texture key), in place of `icon`. */
      picture?: string | undefined;
      big?: string | undefined;
      badge?: MarkName;
      have?: number;
      coin?: number;
      goods?: readonly GoodsPrice[];
      problem?: string | undefined;
    },
  ): CounterRow {
    const { about, problem, icon, picture, ...rest } = o;
    return {
      name,
      run,
      ...rest,
      ...(rest.item ? {} : { icon: picture ?? iconKey(icon ?? "wood") ?? "" }),
      ...rowWhy(this.state, problem, about, o.coin, o.goods),
    };
  }

  private goodsRows(): CounterRow[] {
    const g = this.state;
    const h = homeViewOf(g);
    const rows: CounterRow[] = [];
    const have = (id: string) => g.inventory.count(id);
    // Brimmer is the carpenter's own; the other peoples' catalogues are sold at their sellers (note 132).
    if (
      !h.build &&
      h.tier >= 1 &&
      catalogueProblem(g, "brimmer") !== "You already own that catalog."
    )
      rows.push(
        this.row(
          `${STYLE_NAMES.brimmer} Catalog`,
          () => this.buyCat("brimmer"),
          {
            about: `Every ${STYLE_NAMES.brimmer} piece, free to copy once placed.`,
            item: catalogueItemOf("brimmer"),
            coin: cataloguePrice("brimmer"),
            problem: catalogueProblem(g, "brimmer"),
          },
        ),
      );
    // While the house is being worked on the counter sells no goods.
    const out = h.build ? "The carpenter is busy with your house." : undefined;
    const sell = (
      name: string,
      id: string,
      price: number,
      about: string,
      problem: string | undefined,
      buy: () => void,
    ) =>
      rows.push(
        this.row(name, out ? () => this.refuse(out) : buy, {
          about,
          item: id,
          have: have(id),
          coin: price,
          problem: out ?? problem,
        }),
      );
    // Stations, the Brimmer core set, then today's random pick.
    for (const f of carpenterStock(g.day.clock.day))
      sell(
        f.name,
        f.id,
        f.price,
        f.rug ? "A rug, for the floor of your house." : "For your house.",
        furnitureProblem(g, f.id),
        () => this.buyPiece(f.id),
      );
    for (const d of decorSoldBy("carpenter"))
      sell(
        d.name,
        d.id,
        d.price,
        d.kind === "floor"
          ? "Covers a room's floor."
          : "Covers a room's walls.",
        decorProblem(g, d.id),
        () => this.buyCovering(d.id),
      );
    return rows;
  }

  private workRows(): CounterRow[] {
    const g = this.state;
    const h = homeViewOf(g);
    const cost = nextUpgrade(h.tier);
    const rows: CounterRow[] = [];
    const pictures = carpenterPictures(this, g);
    const large = carpenterPictures(this, g, 80);
    // A building's row icon and the band's picture.
    const both = (
      of: (p: typeof pictures) => string | undefined,
      plain = iconKey("wood") ?? "",
    ) => ({ picture: of(pictures) ?? plain, big: of(large) });
    const bothIcon = (of: (p: typeof pictures) => string | undefined) => ({
      icon: of(pictures) ?? iconKey("wood") ?? "",
      big: of(large),
    });
    // A guest's house is their cabin.
    const style = h.cabin?.style;
    const house = (tier: number) => (p: typeof pictures) =>
      style ? p.cabin(style, tier) : p.house(tier);
    const home = style ? "Cabin" : "House";
    if (h.build) {
      const days = `Ready in ${h.build.daysLeft} day${h.build.daysLeft === 1 ? "" : "s"}`;
      rows.push({
        name: "Work on your house",
        ...bothIcon(house(h.tier + 1)),
        why: days,
        days: { left: h.build.daysLeft, total: BUILD_DAYS },
        about: OUT_LINE,
        run: () => this.refuse(`${days}.`),
      });
    } else if (!cost) {
      rows.push({
        name: "No more house upgrades yet",
        ...bothIcon(house(h.tier)),
        why: "All done",
        about: "Your house is as big as it gets.",
        run: () => this.refuse("Your house is as big as it gets."),
      });
    } else {
      const goods = goodsOf({ [HARDWOOD]: cost.hardwood, [WOOD]: cost.wood });
      rows.push(
        this.row(
          `${home}: ${HOUSE_UPGRADE_NAMES[h.tier] ?? "upgrade"}`,
          () => this.order(),
          {
            about: `Work on your own ${home.toLowerCase()}, which stays where it is. Three days.`,
            ...both(house(h.tier + 1)),
            coin: cost.coin,
            goods,
            problem: h.upgradeProblem(),
          },
        ),
      );
    }
    // A guest's cabin has an outside look of its own, changed here (note 110 rule 2).
    if (h.cabin)
      for (const style of CABIN_STYLES) {
        const worn = h.cabin.style === style;
        rows.push(
          this.row(
            `Cabin outside: ${CABIN_STYLE_NAMES[style]}`,
            () => this.restyle(style),
            {
              ...both((p) => p.cabin(style, h.tier)),
              about: worn
                ? "How your cabin looks now."
                : "Free, changed at once.",
              problem: worn ? "Yours now" : undefined,
            },
          ),
        );
      }
    // Any cabin is moved here by anyone, free; only the host demolishes one (note 110).
    for (const c of g.cabins?.cabins ?? []) {
      const who =
        c.ownerKey === null
          ? undefined
          : playerNameOf(currentSession(), c.ownerKey);
      const noun = who === undefined ? "empty cabin" : `${who}'s cabin`;
      const look = both((p) => p.cabin(c.style, c.tier));
      rows.push(
        this.row(`Move the ${noun}`, () => this.placeCabin(c.id), {
          ...look,
          badge: "move",
          about: "Free, and everything in it comes along.",
        }),
      );
      if (g.players.localId === LOCAL_PLAYER)
        rows.push(
          this.row(
            `${this.demolishing === c.id ? "Sure? " : ""}Demolish the ${noun}`,
            () => this.demolish(c.id, who),
            {
              ...look,
              badge: "take-down",
              about:
                who === undefined
                  ? "Free to take down."
                  : `${who} loses it, and their things except tools go to the lost and found.`,
            },
          ),
        );
    }
    // The coop and barn stand at the carpenter's. Young animals and hay are
    // the Forest farmstead keeper's (note 72).
    const look = (id: Building, tier: number) => (p: typeof pictures) =>
      id === "coop" ? p.coop(tier) : id === "barn" ? p.barn(tier) : p.stable();
    const tierNow = (id: Building) =>
      id === "coop" ? g.animals.tier : id === "barn" ? g.animals.barnTier : 1;
    if (g.animals.build) {
      const b = g.animals.build;
      const days = `Ready in ${b.daysLeft} day${b.daysLeft === 1 ? "" : "s"}`;
      rows.push({
        name: `${BUILDINGS[b.building].name} work under way`,
        ...bothIcon(look(b.building, b.tier)),
        why: days,
        days: { left: b.daysLeft, total: WORK_DAYS[b.building] },
        about: "The carpenter is at work on it.",
        run: () => this.refuse(`${days}.`),
      });
    }
    for (const id of [...BUILDING_ORDER, "stable" as const]) {
      const info = BUILDINGS[id];
      if (!isBuilt(g.animals, id)) {
        if (g.animals.build?.building === id) continue;
        const goods = goodsOf(info.cost);
        rows.push(
          this.row(info.name, () => this.orderBuilding(id), {
            about:
              id === "stable"
                ? "Comes with a horse. You choose where it stands."
                : "You choose where it stands.",
            ...both(look(id, 1)),
            coin: info.cost.coin,
            goods,
            problem: buildingProblem(g, id),
          }),
        );
        continue;
      }
      const gone = removeProblem(g, id);
      const back = refundOf(g, id);
      const stands = both(look(id, tierNow(id)));
      rows.push(
        this.row(`Move the ${info.noun}`, () => this.place(id, "move"), {
          ...stands,
          badge: "move",
          about: "Free, and everything in it comes along.",
          problem: moveProblem(g, id),
        }),
      );
      rows.push(
        this.row(
          `${this.removing === id ? "Sure? " : ""}Take down the ${info.noun}`,
          () => this.remove(id),
          {
            ...stands,
            badge: "take-down",
            about:
              id === "stable"
                ? `You get back ${back.coin}g, ${back.hardwood} hardwood and ${back.iron} iron bars, and the horse leaves.`
                : `You get back ${back.coin}g, ${back.wood} wood and ${back.stone} stone.`,
            problem: gone,
          },
        ),
      );
      const up = nextBuildingUpgrade(g, id);
      if (up && g.animals.build?.building !== id)
        rows.push(
          this.row(up.name, () => this.orderUpgrade(id), {
            about: "More room and more animals.",
            ...both(look(id, tierNow(id) + 1)),
            coin: up.coin,
            goods: goodsOf({ wood: up.wood, stone: up.stone }),
            problem: upgradeProblem(g, id),
          }),
        );
    }
    // The repaired greenhouse can be moved too, never removed (note 31).
    if (moveProblem(g, "greenhouse") === undefined)
      rows.push(
        this.row(
          "Move the greenhouse",
          () => this.place("greenhouse", "move"),
          {
            ...both((p) => p.greenhouse()),
            badge: "move",
            about:
              "Free, and its soil, crops, sprinklers and trees come along.",
          },
        ),
      );
    this.siloRows(
      rows,
      both((p) => p.silo(), iconKey("stone") ?? ""),
    );
    // The fish pond (note 93): any number, each placed on the farm.
    rows.push(
      this.row("Fish pond", () => this.placePond(), {
        about: `Dug in ${POND_BUILD_DAYS} days. You choose where it stands.`,
        icon: "stone",
        ...both((p) => p.pond()),
        coin: POND_COST.coin,
        goods: goodsOf(POND_COST),
        problem: pondOrderProblem(g),
      }),
    );
    return rows;
  }

  /** The silo's rows: order it, watch it built, or move it and take it down. */
  private siloRows(
    rows: CounterRow[],
    look: { picture: string; big: string | undefined },
  ): void {
    const { picture, big } = look;
    const g = this.state;
    if (g.animals.siloDays > 0) {
      const days = `Ready in ${g.animals.siloDays} day${g.animals.siloDays === 1 ? "" : "s"}`;
      rows.push({
        name: "Silo work under way",
        icon: picture,
        big,
        why: days,
        days: { left: g.animals.siloDays, total: SILO_BUILD_DAYS },
        about: "The carpenter is at work on it.",
        run: () => this.refuse(`${days}.`),
      });
    } else if (!g.animals.silo) {
      rows.push(
        this.row("Silo", () => this.orderBuilding("silo"), {
          about: "Keeps hay for the animals. You choose where it stands.",
          ...look,
          coin: SILO_COST.coin,
          goods: goodsOf(SILO_COST),
          problem: orderProblem(g, "silo"),
        }),
      );
    } else {
      const back = refundOf(g, "silo");
      rows.push(
        this.row("Move the silo", () => this.place("silo", "move"), {
          ...look,
          badge: "move",
          about: "Free, and the hay comes along.",
          problem: moveProblem(g, "silo"),
        }),
        this.row(
          `${this.removing === "silo" ? "Sure? " : ""}Take down the silo`,
          () => this.remove("silo"),
          {
            ...look,
            badge: "take-down",
            about: `You get back ${back.coin}g, ${back.stone} stone, ${back.clay} clay and ${back.copper} copper bars.`,
            problem: removeProblem(g, "silo"),
          },
        ),
      );
    }
  }

  /** The eight renovations, each ordered or taken back (note 85, "Renovations"). */
  private renovationRows(): CounterRow[] {
    const h = homeViewOf(this.state);
    return RENOVATIONS.map((r) =>
      h.renos.includes(r.id)
        ? this.row(`Take back: ${r.name}`, () => this.refundReno(r.id), {
            about: `Built. Taken back for ${r.price}g, and the area must be empty.`,
            problem: h.renoProblem(r.id, true),
          })
        : this.row(r.name, () => this.orderReno(r.id), {
            about: "Done at once.",
            coin: r.price,
            problem: h.renoProblem(r.id, false),
          }),
    );
  }

  private restyle(style: CabinStyle): void {
    this.act(
      { kind: "carp-style", style },
      `Done. Your cabin is ${CABIN_STYLE_NAMES[style].toLowerCase()} now.`,
    );
  }

  private orderReno(id: string): void {
    this.act(
      { kind: "carp-reno", id },
      "Done. The carpenter has finished already.",
    );
  }

  private refundReno(id: string): void {
    this.act(
      { kind: "carp-reno", id, refund: true },
      "The carpenter took it back and paid you in full.",
    );
  }

  /** Open the placement screen to put a new building down, or move the one that stands. */
  private place(id: Placeable, mode: "order" | "move"): void {
    this.removing = undefined;
    this.demolishing = undefined;
    if (mode === "move") {
      const problem = moveProblem(this.state, id);
      if (problem !== undefined) {
        return this.refuse(problem);
      }
    }
    this.scene.launch("placement", { building: id, mode });
    this.scene.pause();
  }

  private placeCabin(id: number): void {
    this.removing = undefined;
    this.demolishing = undefined;
    this.scene.launch("placement", {
      building: "cabin",
      cabinId: id,
      mode: "move",
    });
    this.scene.pause();
  }

  /** Two presses, the first naming who loses the cabin; the second takes it down. */
  private demolish(id: number, who: string | undefined): void {
    if (this.demolishing !== id) {
      this.demolishing = id;
      this.removing = undefined;
      return this.say(demolishLine(who));
    }
    this.demolishing = undefined;
    this.act(
      { kind: "carp-cabin-demolish", id },
      who === undefined
        ? "The empty cabin is down."
        : `The cabin is down. ${who}'s things are in the lost and found at the village hall.`,
    );
  }

  private placePond(): void {
    this.removing = undefined;
    const problem = pondOrderProblem(this.state);
    if (problem !== undefined) {
      return this.refuseSpot(problem, POND_COST);
    }
    this.scene.launch("placement", { building: "pond", mode: "order" });
    this.scene.pause();
  }

  /** Say no to a building that gets a spot; a missing price also says when the spot is chosen. */
  private refuseSpot(problem: string, cost: { coin: number }): void {
    const short = shortWords(this.state, cost.coin, goodsOf(cost));
    this.refuse(
      short && problem.startsWith("You need")
        ? `${short}. You choose the spot once you have it all.`
        : problem,
    );
  }

  private orderBuilding(id: Building | "silo"): void {
    const problem = orderProblem(this.state, id);
    if (problem !== undefined) {
      return this.refuseSpot(
        problem,
        id === "silo" ? SILO_COST : BUILDINGS[id].cost,
      );
    }
    this.place(id, "order");
  }

  /** Two presses: the first asks, the second takes the building down and pays the refund. */
  private remove(id: Building | "silo"): void {
    const noun = id === "silo" ? id : BUILDINGS[id].noun;
    const problem = removeProblem(this.state, id);
    if (problem !== undefined) return this.refuse(problem);
    if (this.removing !== id) {
      this.removing = id;
      return this.say(`Click again to take down your ${noun}.`);
    }
    this.removing = undefined;
    this.act(
      { kind: "carp-remove", building: id },
      `The ${noun} is down. The carpenter paid you back.`,
    );
  }

  private orderUpgrade(id: Building): void {
    this.act(
      { kind: "carp-upgrade", building: id },
      `Ordered. The carpenter starts tomorrow and takes three days. The ${BUILDINGS[id].noun} stays as it is until then.`,
    );
  }

  private buyCovering(id: string): void {
    this.act(
      { kind: "carp-decor", id },
      "Bought. Hold it in the house and press Use facing a room.",
    );
  }

  private buyCat(style: FurnitureStyle): void {
    this.act(
      { kind: "carp-catalogue", style },
      "Bought. Place it in the house, then press Action on it for copies.",
    );
  }

  private buyPiece(id: string): void {
    this.act(
      { kind: "carp-furniture", id },
      "Bought. Hold it in the house and press Use to place it.",
    );
  }

  private order(): void {
    this.act(
      { kind: "carp-house" },
      homeViewOf(this.state).tier === 1
        ? `Ordered for your house. ${WAITING_ROOMS_LINE}`
        : "Ordered. Work on your house starts tomorrow and takes three days.",
    );
  }
}
