// Bundles the standalone page of The Lamplighter into one HTML file that opens from
// disk. The game, the drawing and the sound are the game's own code; the pictures,
// the font and the audio are embedded. Not part of the game build.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import ts from "typescript";
import { build } from "vite";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "../../..");
const out = resolve(
  process.env.LAMPLIGHTER_OUT ??
    join(root, "art-source/build/review/lamplighter.html"),
);
const read = (path) => readFileSync(join(root, path), "utf8");
const base64 = (path) => readFileSync(join(root, path)).toString("base64");

/** The named constants of a source file, without what it imports. Fails when one is gone. */
function constants(path, names) {
  const file = ts.createSourceFile(
    path,
    read(path),
    ts.ScriptTarget.Latest,
    true,
  );
  return names.map((name) => {
    const found = file.statements.find(
      (s) =>
        ts.isVariableStatement(s) &&
        s.declarationList.declarations.some((d) => d.name.getText() === name),
    );
    if (!found) throw new Error(`${name} is no longer in ${path}`);
    return `export ${found.getText().replace(/^export\s+/, "")}`;
  });
}

const ts2js = (code) =>
  ts.transpileModule(code, {
    compilerOptions: {
      target: ts.ScriptTarget.ES2022,
      module: ts.ModuleKind.ESNext,
    },
  }).outputText;

const scene = constants("src/scenes/LanternBoxScene.ts", [
  "SOUNDS",
  "SOFTER",
  "HOW_TO",
  "CARD_GUARD",
]).join("\n");

function assets() {
  const manifest = JSON.parse(read("src/content/audio-manifest.json"));
  const rules = JSON.parse(read("src/content/audio-rules.json"));
  const music = rules.sceneMusic["lantern-box"];
  const ids = new Set([
    ...Object.keys(manifest.sfx).filter((id) => id.startsWith("lantern.")),
    ...[...scene.matchAll(/"([a-z]+\.[a-z0-9.-]+)"/g)].map((m) => m[1]),
    "ui.click",
    "ui.move",
  ]);
  const files = [...ids].flatMap((id) => manifest.sfx[id]?.files ?? []);
  files.push(manifest.music[music].file);
  return {
    SHEET_URL: `data:image/png;base64,${base64("art/lantern/lantern-play.png")}`,
    SHEET: JSON.parse(read("art/lantern/lantern-play.json")),
    FONT_URL: `data:font/ttf;base64,${base64("public/fonts/Jersey10-Regular.ttf")}`,
    MUSIC_ID: music,
    AUDIO: Object.fromEntries(
      files.map((f) => [f, base64(`public/audio/${f}`)]),
    ),
  };
}

/** The scene's sounds and texts, the assets, and the font name in place of the UI kit. */
const box = {
  name: "lantern-box",
  enforce: "pre",
  resolveId(source, importer) {
    if (source === "virtual:box" || source === "virtual:assets")
      return `\0${source}`;
    if (source === "./ui-kit" && importer?.endsWith("lantern-art.ts"))
      return "\0ui-kit";
  },
  load(id) {
    if (id === "\0ui-kit")
      return ts2js(constants("src/scenes/ui-kit.ts", ["FONT"]).join("\n"));
    if (id === "\0virtual:box") {
      const content = join(root, "src/content/lamplighter.json");
      return ts2js(
        `import content from ${JSON.stringify(content)};\nconst { rules } = content;\n${scene}`,
      );
    }
    if (id === "\0virtual:assets")
      return Object.entries(assets())
        .map(([k, v]) => `export const ${k} = ${JSON.stringify(v)};`)
        .join("\n");
  },
};

const result = await build({
  configFile: false,
  root,
  logLevel: "warn",
  publicDir: false,
  plugins: [box],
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
