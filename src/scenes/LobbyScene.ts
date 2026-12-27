import Phaser from "phaser";
import { parseAddress } from "../net/address";
import {
  gameLabel,
  gameStatus,
  joinStep,
  visibleGames,
  type GameEntry,
  type JoinState,
} from "../net/lobby";
import { PROTOCOL_VERSION } from "../core/protocol";
import {
  DEFAULT_HOST_OPTIONS,
  nextWalletMode,
  walletModeLabel,
  type HostOptions,
} from "../net/hostoptions";
import { SocketTransport } from "../net/sockettransport";
import { makeHostStarter } from "../net/hoststarter";
import { GameRoomWorld } from "../core/roomworld";
import { newGame } from "../core/save";
import { respawnAreaForage } from "../core/areas";
import { dateOf } from "../core/calendar";
import { farmMapOf } from "../core/farmtypes";
import { resumeAt } from "../core/house";
import { makeNativePipe } from "../net/nativepipe";
import {
  hostChoiceLabel,
  hostChoices,
  planHost,
  type HostChoice,
} from "../net/hostworld";
import { GuestSession, setSession, startHostSession } from "../net/session";
import { START } from "../core/maps";
import { browserKv, loadDeviceSettings, useSlot } from "./storage";
import { STATE_KEY } from "./state";
import { fullPanel } from "./panel";
import { titleBackdrop } from "./title-flow";
import { TEXT, INK, button, inset, type UiButton } from "./ui-kit";

const OUR_VERSION = PROTOCOL_VERSION;
const LAST_HOST_KEY = "elderglen.lastHost";
const KEYS = ["1234567890", "abcdef:.-/"];

/**
 * The transport the screen uses: the real socket. Joining by typed address works
 * wherever WebSocket does. Hosting needs a Node or native host, which the shell
 * injects (the host starter is undefined in a plain browser, so canHost is false).
 * The installed Android app lists games announced on the network (UDP, ADR 0015); a
 * browser tab cannot listen, so it types the address.
 */
export const lobbyTransport = new SocketTransport(
  makeNativePipe
    ? makeHostStarter({
        makePipe: makeNativePipe,
        // Only a fallback: the Lobby hosts through `planHost` and `startHostSession` (a slot's
        // played state or a new farm saved to a slot), not through this world.
        makeWorld: (_name, o) =>
          new GameRoomWorld(newGame(undefined, o.walletMode)),
      })
    : undefined,
  "Guest",
  makeNativePipe?.(),
);
// A guest's Assist and "no creatures" settings go to the host with the join (note 109 "As built").
lobbyTransport.guestSettings = () => {
  const s = loadDeviceSettings();
  return { assist: s.combatAssist, noCreatures: s.noCreatures };
};

/**
 * Play together (note 53 step 4): host a game, or join from the list or by a
 * typed address. Touch-sized keys, so it works on a tablet with no keyboard.
 * The list fills from announcements
 * on the installed Android app; elsewhere typing is the way in.
 */
export class LobbyScene extends Phaser.Scene {
  private typed = "";
  private join: JoinState = { phase: "idle" };
  private field!: Phaser.GameObjects.Text;
  private status!: Phaser.GameObjects.Text;
  private hostText!: Phaser.GameObjects.Text;
  private listText: Phaser.GameObjects.Text[] = [];
  private games: GameEntry[] = [];
  private hostOptions: HostOptions = { ...DEFAULT_HOST_OPTIONS };
  private walletText!: Phaser.GameObjects.Text;
  private choiceText!: Phaser.GameObjects.Text;
  private choiceAt = 0;
  private stopDiscover: (() => void) | undefined;

  constructor() {
    super("lobby");
  }

  init(): void {
    this.typed = "";
    this.join = { phase: "idle" };
    this.games = [];
    try {
      this.typed = localStorage.getItem(LAST_HOST_KEY) ?? "";
    } catch {
      /* no storage */
    }
  }

  create(): void {
    const t = lobbyTransport;
    titleBackdrop(this);
    fullPanel(this);
    this.add.text(480, 62, "Play together", TEXT.title).setOrigin(0.5);

    // Host side.
    inset(this, 44, 88, 412, 330);
    this.add.text(250, 108, "Host a game", TEXT.body).setOrigin(0.5);
    this.hostText = this.add
      .text(
        250,
        t.canHost ? 350 : 200,
        t.canHost
          ? "Start a game others can join."
          : "A browser tab cannot host. Use the desktop or tablet app.",
        {
          ...TEXT.body,
          align: "center",
          wordWrap: { width: 372 },
        },
      )
      .setOrigin(0.5);
    if (t.canHost) {
      this.hostOptions = { ...DEFAULT_HOST_OPTIONS };
      this.choiceAt = 0;
      const choice = this.button(250, 150, 330, 40, "", () => {
        this.choiceAt = (this.choiceAt + 1) % hostChoices(browserKv).length;
        this.refreshChoice();
      });
      this.choiceText = choice.label;
      const wallet = this.button(
        250,
        232,
        330,
        40,
        walletModeLabel(this.hostOptions.walletMode),
        () => {
          this.hostOptions.walletMode = nextWalletMode(
            this.hostOptions.walletMode,
          );
          this.walletText.setText(walletModeLabel(this.hostOptions.walletMode));
        },
      );
      this.walletText = wallet.label;
      // After both texts exist: it reads the wallet text too.
      this.refreshChoice();
    }
    if (t.canHost)
      this.button(250, 290, 280, 52, "Host this farm", () => void this.host());

    // Join side.
    inset(this, 504, 88, 412, 330);
    this.add.text(710, 108, "Join a game", TEXT.body).setOrigin(0.5);
    for (let i = 0; i < 3; i++)
      this.listText.push(
        this.add
          .text(520, 140 + i * 36, "", {
            ...TEXT.body,
            wordWrap: { width: 372 },
          })
          .setOrigin(0, 0.5),
      );
    inset(this, 516, 242, 296, 40);
    this.field = this.add.text(528, 262, "", TEXT.body).setOrigin(0, 0.5);
    this.button(822, 262, 84, 40, "Join", () => void this.connect());
    KEYS.forEach((row, r) =>
      [...row].forEach((ch, i) =>
        this.button(534 + i * 40, 310 + r * 42, 36, 36, ch, () =>
          this.press(ch),
        ),
      ),
    );
    this.button(
      590,
      394,
      120,
      36,
      "Delete",
      () => this.press("Backspace"),
      true,
    );
    this.button(730, 394, 120, 36, "Clear", () => {
      this.typed = "";
      this.refresh();
    });

    this.status = this.add
      .text(480, 436, "", {
        ...TEXT.body,
        color: INK.danger,
        align: "center",
        wordWrap: { width: 840 },
      })
      .setOrigin(0.5);
    this.button(480, 474, 200, 36, "Back", () => this.back());

    const kb = this.input.keyboard;
    kb?.on("keydown", (e: KeyboardEvent) => {
      if (e.key === "Enter") return void this.connect();
      if (e.key === "Escape") return this.back();
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      this.press(e.key);
    });
    this.stopDiscover = t.canDiscover
      ? t.discover((g) => {
          this.games = g;
          this.refresh();
        })
      : undefined;
    this.events.once("shutdown", () => this.stopDiscover?.());
    this.refresh();
  }

  update(): void {
    this.refresh();
  }

  private press(key: string): void {
    if (key === "Backspace") this.typed = this.typed.slice(0, -1);
    else if (
      key.length === 1 &&
      /[a-z0-9:.\-/]/i.test(key) &&
      this.typed.length < 60
    )
      this.typed += key;
    this.refresh();
  }

  private refresh(): void {
    this.field.setText(this.typed || "address, such as 192.168.1.20");
    this.field.setAlpha(this.typed ? 1 : 0.5);
    const shown = visibleGames(this.games, Date.now());
    this.listText.forEach((tx, i) => {
      const g = shown[i];
      tx.setText(
        g
          ? gameLabel(g, OUR_VERSION)
          : i === 0
            ? lobbyTransport.canDiscover
              ? "No games found yet."
              : "Finding games on the network is not ready yet. Type the address."
            : "",
      );
      tx.removeAllListeners();
      if (g && gameStatus(g, OUR_VERSION) === "open")
        tx.setInteractive({ useHandCursor: true }).on("pointerdown", () => {
          this.typed = `${g.host}:${g.port}`;
          void this.connect();
        });
    });
    const j = this.join;
    this.status.setText(
      j.phase === "connecting"
        ? `Connecting to ${j.target}...`
        : j.phase === "failed"
          ? j.message
          : j.phase === "joined"
            ? "Joined. Loading the farm..."
            : "",
    );
  }

  private choice(): HostChoice {
    const all = hostChoices(browserKv);
    return all[this.choiceAt % all.length] ?? { kind: "new" };
  }

  private refreshChoice(): void {
    const c = this.choice();
    this.choiceText.setText(hostChoiceLabel(c));
    // The wallet mode only shapes a new farm; a saved farm keeps its own.
    this.walletText.setAlpha(c.kind === "new" ? 1 : 0.4);
  }

  /** Host the chosen farm: the host plays the same state the room judges, in the same slot. */
  private async host(): Promise<void> {
    if (!makeNativePipe) return;
    const plan = planHost(browserKv, this.choice(), this.hostOptions);
    if (!plan.ok) return void this.hostText.setText(plan.message);
    this.hostText.setText("Starting the host...");
    try {
      const session = await startHostSession(plan.state, {
        makePipe: makeNativePipe,
        announceName: plan.announceName,
      });
      setSession(session);
      useSlot(plan.slot);
      const g = plan.state;
      if (!g.forage.loaded)
        g.forage.respawn(
          dateOf(g.day.clock.day).season,
          farmMapOf(g).forageSpots,
          Math.random,
        );
      respawnAreaForage(g, Math.random, true);
      this.registry.set(STATE_KEY, g);
      this.scene.start("farm", resumeAt(g));
    } catch {
      this.hostText.setText(
        "Could not start hosting. Is another host running?",
      );
    }
  }

  private async connect(): Promise<void> {
    const address = parseAddress(this.typed);
    this.join = joinStep(this.join, { type: "start", address });
    this.refresh();
    if (this.join.phase !== "connecting" || !address.ok) return;
    try {
      localStorage.setItem(LAST_HOST_KEY, this.typed.trim());
    } catch {
      /* no storage */
    }
    const r = await lobbyTransport.connect(address);
    this.join = joinStep(
      this.join,
      r.ok ? { type: "connected" } : { type: "fail", kind: r.kind },
    );
    this.refresh();
    if (r.ok) this.enterGuestFarm();
  }

  /** Take the farm the host sent, make the guest session, and start the farm scene. */
  private enterGuestFarm(): void {
    const client = lobbyTransport.client;
    const session = client ? new GuestSession(client) : undefined;
    const g = session?.loadFarm();
    if (!session || !g) {
      client?.leave();
      this.join = { phase: "idle" };
      this.status.setText("The host's farm could not be read.");
      return;
    }
    this.registry.set(STATE_KEY, g);
    setSession(session);
    const at = session.spawnTile();
    this.scene.start("farm", { map: START.map, entry: START.entry, ...at });
  }

  private back(): void {
    lobbyTransport.stopHosting();
    this.scene.start("title");
  }

  /** A kit button centred on (x, y). */
  private button(
    x: number,
    y: number,
    w: number,
    h: number,
    text: string,
    run: () => void,
    danger = false,
  ): UiButton {
    return button(this, x - w / 2, y - h / 2, w, h, text, run, { danger });
  }
}
