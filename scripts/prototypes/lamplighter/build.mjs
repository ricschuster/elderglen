// Bundles The Lamplighter prototype into one HTML file that opens from disk.
// Not part of the game build.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "vite";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "../../..");
const out = resolve(
  process.env.LAMPLIGHTER_OUT ??
    join(root, "art-source/build/review/lamplighter.html"),
);

const result = await build({
  configFile: false,
  root,
  logLevel: "warn",
  build: {
    write: false,
    lib: {
      entry: join(here, "game.ts"),
      formats: ["iife"],
      name: "Lamplighter",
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
