// Bundles the standalone page of The Runaway Cart (note 171) into one HTML file
// that opens from disk. The rules and rides are the game's own; the drawing is
// plain shapes. Not part of the game build.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "vite";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "../../..");
const out = resolve(
  process.env.RUNAWAY_CART_OUT ??
    join(root, "art-source/build/review/runaway-cart.html"),
);

const font = {
  name: "cart-font",
  resolveId(source) {
    if (source === "virtual:cart-font") return `\0${source}`;
  },
  load(id) {
    if (id !== "\0virtual:cart-font") return;
    const data = readFileSync(join(root, "public/fonts/Jersey10-Regular.ttf"));
    return `export const FONT_URL = "data:font/ttf;base64,${data.toString("base64")}";`;
  },
};

const result = await build({
  configFile: false,
  root,
  logLevel: "warn",
  publicDir: false,
  plugins: [font],
  build: {
    write: false,
    lib: {
      entry: join(here, "game.ts"),
      formats: ["iife"],
      name: "RunawayCart",
    },
  },
});
const chunk = [result].flat()[0].output.find((o) => o.type === "chunk");
const code = chunk.code.replaceAll("</script", "<\\/script");
const page = readFileSync(join(here, "page.html"), "utf8");
mkdirSync(dirname(out), { recursive: true });
writeFileSync(
  out,
  page.replace("/*GAME*/", () => code),
);
console.log(`Wrote ${out}`);
