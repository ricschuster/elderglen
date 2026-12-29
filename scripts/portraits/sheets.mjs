// Print the portrait sheets (docs/portrait-sheets/<id>.md) as one page PDFs to draw from (note 15).
//   node scripts/portraits/sheets.mjs [id ...]
// Output: art-source/build/portrait-sheets/<id>.pdf (git-ignored). Letter size.
// Made for a black and white printer: a colour is named in words, and its swatch is the grey it should be shaded at.
// No drawing or figure is ever put on a sheet.
import { mkdirSync, readdirSync, readFileSync } from "node:fs";
import { chromium } from "playwright";

const IN = "docs/portrait-sheets";
const OUT = "art-source/build/portrait-sheets";
const json = (f) => JSON.parse(readFileSync(`src/content/${f}.json`, "utf8"));
const looksFile = json("villager-looks");
const looks = looksFile.looks ?? looksFile;
const tones = json("skin-tones");

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const inline = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");

/** The sheet's parts: title, one line, and the text under each heading. */
function read(id) {
  const [head, ...parts] = readFileSync(`${IN}/${id}.md`, "utf8").split(
    /^## /m,
  );
  const [title, ...line] = head.trim().split("\n");
  const sections = {};
  for (const p of parts) {
    const at = p.indexOf("\n");
    sections[p.slice(0, at).trim()] = p.slice(at).trim();
  }
  return {
    title: title.replace(/^# /, ""),
    line: line.join(" ").replace("**In one line:**", "").trim(),
    sections,
  };
}

/** Lists and paragraphs, which is all a sheet holds beside its one table. */
function blocks(md = "") {
  return md
    .split(/\n\s*\n/)
    .map((b) =>
      b.startsWith("- ")
        ? `<ul>${b
            .split(/\n(?=- )/)
            .map((l) => `<li>${inline(l.slice(2).replace(/\s+/g, " "))}</li>`)
            .join("")}</ul>`
        : `<p>${inline(b.replace(/\s+/g, " "))}</p>`,
    )
    .join("");
}

/** How light a colour looks, as a grey. */
function grey(hex) {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
  const v = Math.round(0.299 * r + 0.587 * g + 0.114 * b);
  return `rgb(${v},${v},${v})`;
}

/** Small marks outside the drawing square, every eighth, longer at the middle. Nothing is printed inside it. */
const marks = ["top", "bottom", "left", "right"]
  .flatMap((side) =>
    [1, 2, 3, 4, 5, 6, 7].map((n) => {
      const across = side === "top" || side === "bottom";
      const long = n === 4 ? 10 : n % 2 ? 3 : 6;
      const at = `${across ? "left" : "top"}:${n * 12.5}%;${side}:-${long + 2}pt`;
      const size = across
        ? `width:.6pt;height:${long}pt`
        : `height:.6pt;width:${long}pt`;
      return `<u style="${at};${size}"></u>`;
    }),
  )
  .join("");

function fixed(md, look) {
  const skin = look && tones[look.body.split("-")[0]]?.[look.skin];
  const swatch = {
    Hair: look?.hairColour,
    Eyes: look?.eyes,
    Skin: skin,
    Clothes: look?.shirt,
  };
  return md
    .split("\n")
    .filter((l) => l.startsWith("|"))
    .slice(2)
    .map((l) =>
      l
        .split("|")
        .slice(1, -1)
        .map((c) => c.trim()),
    )
    .map(
      ([what, how]) =>
        `<tr><th>${esc(what)}</th><td class="sw">${
          swatch[what] ? `<i style="background:${grey(swatch[what])}"></i>` : ""
        }</td><td>${inline(how)}</td></tr>`,
    )
    .join("");
}

function page(id) {
  const { title, line, sections: s } = read(id);
  const [name, ...role] = title.split(", ");
  return `<!doctype html><meta charset="utf-8"><style>
  @page { size: Letter; margin: 0 }
  * { box-sizing: border-box }
  body { margin: 0; width: 8.5in; height: 11in; padding: .55in .6in .5in; color: #2b2320;
    font: 10pt/1.42 "Source Sans 3", "Noto Sans", "DejaVu Sans", sans-serif; display: flex; flex-direction: column }
  header { border-bottom: 1.5pt solid #2b2320; padding-bottom: 7pt; margin-bottom: 11pt }
  h1 { font: 600 25pt/1.1 "Source Serif 4", "Noto Serif", "DejaVu Serif", serif; margin: 0 }
  h1 span { font-size: 13pt; font-weight: 400; color: #6b5d55; margin-left: 6pt }
  header p { margin: 4pt 0 0; font-size: 11pt; font-style: italic }
  h2 { font: 600 11.5pt/1.2 "Source Serif 4", "Noto Serif", "DejaVu Serif", serif; margin: 0 0 4pt }
  h2 small { font: 400 8.5pt "Noto Sans", sans-serif; color: #6b5d55; margin-left: 4pt }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 12pt 24pt }
  p { margin: 0 0 5pt } ul { margin: 0; padding-left: 12pt } li { margin-bottom: 2.5pt }
  table { border-collapse: collapse; width: 100% }
  th { text-align: left; font-weight: 600; width: 62pt } th, td { vertical-align: top; padding: 2.5pt 0 }
  .sw { width: 20pt } .sw i { display: block; width: 13pt; height: 13pt; border: .6pt solid #2b2320 }
  .draw { flex: 1; min-height: 0; display: flex; gap: 26pt; margin: 22pt 0 8pt 8pt; align-items: stretch }
  .box u { position: absolute; background: #2b2320 }
  .box { position: relative; height: 100%; aspect-ratio: 1; border: 1.2pt solid #2b2320 }
  .tips { flex: 1 }
  </style><header><h1>${esc(name)}<span>${esc(role.join(", "))}</span></h1><p>${inline(line[0].toUpperCase() + line.slice(1))}</p></header>
  <div class="cols">
    <section><h2>Fixed <small>the game already shows it</small></h2><table>${fixed(s.Fixed, looks[id])}</table></section>
    <section><h2>Who she is</h2>${blocks(s["Who she is"] ?? s["Who he is"] ?? s["Who they are"])}</section>
    <section><h2>The face to look for</h2>${blocks(s["The face to look for"])}</section>
    <section><h2>Open <small>yours to decide</small></h2>${blocks(s.Open)}</section>
  </div>
  <div class="draw"><div class="box">${marks}</div><div class="tips"><h2>For the drawing</h2>${blocks(s["For the drawing"])}
  <p>The marks round the square are for placing the face; the long ones are the middle. The grey patches above show how
  dark each part should be.</p></div></div>`;
}

const ids = process.argv.slice(2).length
  ? process.argv.slice(2)
  : readdirSync(IN)
      .filter((f) => f.endsWith(".md") && f !== "README.md")
      .map((f) => f.slice(0, -3));
mkdirSync(OUT, { recursive: true });
const b = await chromium.launch();
try {
  const p = await b.newPage({ viewport: { width: 816, height: 1056 } });
  for (const id of ids) {
    const { sections } = read(id);
    const who = Object.keys(sections).find((k) => k.startsWith("Who "));
    await p.setContent(
      page(id).replace("<h2>Who she is</h2>", `<h2>${who}</h2>`),
    );
    const over = await p.evaluate(
      () =>
        document.body.scrollHeight > 1057 ||
        document.querySelector(".box").clientHeight < 300,
    );
    if (over) throw new Error(`${id}: the text leaves no room to draw`);
    await p.pdf({
      path: `${OUT}/${id}.pdf`,
      preferCSSPageSize: true,
      printBackground: true,
    });
    console.log(`${OUT}/${id}.pdf`);
  }
} finally {
  await b.close();
}
