// A new player who knows nothing (note 148): one browser that is played by hand from a shell, one input at a
// time, seeing only the screen. The game stands still between inputs, so thinking costs no game time.
//
//   node scripts/playtest/fresh.mjs serve <name>     start (run it in the background; BASE_URL, TOUCH=1, STAGE=<id>, SAVE=<file>)
//   node scripts/playtest/fresh.mjs <name> <input>.. play, then print the path of a new picture
//
// Inputs, any number in a row:  key:w  key:w:800 (hold ms)  key:c+d:800 (both held)  click:x,y  rclick:x,y  move:x,y  hold:x,y:ms
//   drag:x1,y1:x2,y2  type:words  wait:ms  quit       (x and y are pixels of the last picture)
//   arrive (wait until the farmer has stopped walking)   bite:x,y (watch the line, press there when a fish bites)
import fs from "node:fs";
import http from "node:http";
import { chromium } from "playwright";
import { OUT, toStage } from "./lib.mjs";

const URL_ = process.env.BASE_URL ?? "http://localhost:5173/";
const [mode, ...rest] = process.argv.slice(2);
const dirOf = (name) => `${OUT}/fresh/${name}`;

if (mode === "serve") await serve(rest[0]);
else await send(mode, rest);

async function send(name, inputs) {
  const port = fs.readFileSync(`${dirOf(name)}/port`, "utf8");
  const res = await fetch(`http://127.0.0.1:${port}/`, {
    method: "POST",
    body: JSON.stringify(inputs),
  });
  console.log(await res.text());
}

async function serve(name) {
  const dir = dirOf(name);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const touch = process.env.TOUCH === "1";
  const browser = await chromium.launch();
  const stop = async () => {
    await browser.close().catch(() => undefined);
    process.exit(0);
  };
  process.on("SIGINT", stop);
  process.on("SIGTERM", stop);
  try {
    const ctx = await browser.newContext({
      viewport: { width: 1120, height: 630 },
      hasTouch: touch,
      isMobile: touch,
    });
    const p = await ctx.newPage();
    const log = (line) => fs.appendFileSync(`${dir}/log.txt`, `${line}\n`);
    p.on("pageerror", (e) => log(`ERROR ${e.message}`));
    // A real build has no debug button, so no player should meet one.
    await p.route(/\/src\/core\/debugtools\.ts/, (route) =>
      route.fulfill({
        contentType: "text/javascript",
        body: "export const DEBUG_TOOLS = false;",
      }),
    );
    // The game is reached only to stop it between inputs, and to note short news that is gone before the picture.
    await p.route(/\/src\/main\.ts/, async (route) => {
      const res = await route.fetch();
      const text = (await res.text()).replace(
        /new Phaser\.Game\(|new [\w$]+\.Game\(/,
        (m) => `window.freshGame = ${m}`,
      );
      await route.fulfill({ response: res, body: text });
    });
    const freeze = (on) =>
      p.evaluate((s) => {
        const loop = window.freshGame?.loop;
        if (!loop) return;
        if (s) loop.sleep();
        else loop.wake(true);
      }, on);
    /** The news lines at the bottom left now: they stay 3.5 seconds, and a player at the screen reads them. */
    const watchNews = () =>
      p.evaluate(() => {
        window.freshSaid = new Set();
        window.freshWatch ??= setInterval(() => {
          for (const l of window.freshGame?.scene.getScene("farm")?.news
            ?.lines ?? [])
            window.freshSaid.add(l.text);
        }, 200);
      });
    const goneNews = () =>
      p.evaluate(() => {
        const now = (
          window.freshGame?.scene.getScene("farm")?.news?.lines ?? []
        ).map((l) => l.text);
        return [...(window.freshSaid ?? [])].filter((t) => !now.includes(t));
      });
    let n = 0;
    const shot = async () => {
      const file = `${dir}/${String(++n).padStart(4, "0")}.png`;
      await p.screenshot({ path: file });
      return file;
    };
    const at = (s) => s.split(",").map(Number);
    // A held or dragged finger has to be a real touch: the game shows tips to a finger, not to a pressed mouse.
    const cdp = touch ? await p.context().newCDPSession(p) : undefined;
    const finger = (type, x, y) =>
      cdp.send("Input.dispatchTouchEvent", {
        type,
        touchPoints: type === "touchEnd" ? [] : [{ x, y }],
      });
    /** The picture taken while a finger or button was held: what the player sees then is gone once it is up. */
    let heldShot;
    const run = async (input) => {
      const [kind, a = "", b = ""] = input.split(/:(.*?)(?::(.*))?$/s);
      if (kind === "key") {
        const keys = a.split("+");
        for (const k of keys) await p.keyboard.down(k);
        await p.waitForTimeout(Number(b) || 90);
        for (const k of keys.reverse()) await p.keyboard.up(k);
      } else if (kind === "type")
        await p.keyboard.type(input.slice(5), { delay: 40 });
      else if (kind === "arrive") {
        // A person sees when the farmer has got there: no more of the day goes by than the walk takes.
        const spot = () =>
          p.evaluate(() => {
            const f = window.freshGame?.scene.getScene("farm");
            return f?.pos ? `${f.mapId} ${f.pos.x} ${f.pos.y}` : "";
          });
        await p.waitForTimeout(400);
        let was = "";
        for (let i = 0, still = 0; i < 100 && still < 3; i++) {
          const now = await spot();
          still = now === was ? still + 1 : 0;
          was = now;
          await p.waitForTimeout(150);
        }
      } else if (kind === "bite") {
        // At the screen a person sees the "!" come up and presses, half a second later.
        for (let i = 0; i < 100; i++) {
          const phase = await p.evaluate(
            () => window.freshGame?.scene.getScene("fishing")?.phase,
          );
          if (phase !== "wait") {
            if (phase === "hook") {
              await p.waitForTimeout(500);
              if (touch) await p.touchscreen.tap(...at(a));
              else await p.mouse.click(...at(a));
            }
            break;
          }
          await p.waitForTimeout(100);
        }
      } else if (kind === "wait")
        await p.waitForTimeout(Math.min(60000, Number(a)));
      else if (kind === "move") await p.mouse.move(...at(a));
      else if (kind === "click" && touch) await p.touchscreen.tap(...at(a));
      else if (kind === "hold" && touch) {
        await finger("touchStart", ...at(a));
        await p.waitForTimeout(Number(b) || 600);
        heldShot = await shot();
        await finger("touchEnd");
      } else if (kind === "drag" && touch) {
        const [x1, y1] = at(a);
        const [x2, y2] = at(b);
        await finger("touchStart", x1, y1);
        for (let i = 1; i <= 12; i++)
          await finger(
            "touchMove",
            x1 + ((x2 - x1) * i) / 12,
            y1 + ((y2 - y1) * i) / 12,
          );
        await finger("touchEnd");
      } else if (kind === "click" || kind === "rclick" || kind === "hold") {
        await p.mouse.move(...at(a));
        await p.waitForTimeout(80);
        await p.mouse.down({ button: kind === "rclick" ? "right" : "left" });
        await p.waitForTimeout(kind === "hold" ? Number(b) || 600 : 90);
        await p.mouse.up({ button: kind === "rclick" ? "right" : "left" });
      } else if (kind === "drag") {
        await p.mouse.move(...at(a));
        await p.mouse.down();
        await p.mouse.move(...at(b), { steps: 12 });
        await p.mouse.up();
      } else return `unknown input ${input}`;
      await p.waitForTimeout(150);
      return "";
    };
    const server = http.createServer((req, res) => {
      let body = "";
      req.on("data", (d) => (body += d));
      req.on("end", async () => {
        const notes = [];
        try {
          const inputs = JSON.parse(body);
          log(`${n + 1} ${inputs.join(" ")}`);
          if (inputs.includes("quit")) {
            res.end("bye");
            return void stop();
          }
          await freeze(false);
          await watchNews();
          for (const i of inputs) {
            const note = await run(i);
            if (note) notes.push(note);
          }
          await p.waitForTimeout(250);
          const file = await shot();
          for (const t of await goneNews())
            notes.push(`shown for a moment, bottom left: "${t}"`);
          await freeze(true);
          if (heldShot) notes.unshift(`while held: ${heldShot}`);
          heldShot = undefined;
          res.end([file, ...notes].join("\n"));
        } catch (e) {
          res.end(`failed: ${e.message}`);
        }
      });
    });
    await p.goto(URL_);
    if (process.env.SAVE) {
      // A farm the simulation played (`sim:finish`, SIM_SAVE_DAY), waiting behind Continue.
      await p.evaluate(
        (text) => {
          for (const k of Object.keys(localStorage))
            if (k !== "elderglen-settings") localStorage.removeItem(k);
          localStorage.setItem("elderglen-save", text);
        },
        fs.readFileSync(process.env.SAVE, "utf8"),
      );
      await p.goto(URL_);
    }
    await shot();
    if (process.env.STAGE) {
      await p.waitForFunction(() => window.freshGame, null, { timeout: 60000 });
      await p.goto(`${URL_}?new`);
      await p.waitForFunction(() => window.farmDebug, null, { timeout: 60000 });
      await toStage(p, process.env.STAGE);
    }
    server.listen(0, "127.0.0.1", () => {
      fs.writeFileSync(`${dir}/port`, String(server.address().port));
      console.log(`ready: ${dir}`);
    });
  } catch (e) {
    console.error(e);
    await stop();
  }
}
