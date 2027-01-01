// Every playtest that can pass or fail, one after the other (never two browsers at once), with a
// short summary: the ring 1 proof (note 143, block F). The `-look` scripts only take pictures and
// are not in it. Logs go to playtest-out/all/<name>.log.
// Run with `npm run dev` going: node scripts/playtest/all.mjs [name ...]
// (BASE_URL=http://localhost:5174/ if the dev server picked another port.)
import { spawnSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";

/** name: [script, arguments, extra environment] */
const RUNS = {
  smoke: ["smoke"],
  systems: ["systems"],
  save: ["save"],
  "restart-day": ["restart-day"],
  songs: ["songs"],
  bin: ["bin"],
  controls: ["controls"],
  mouse: ["mouse"],
  tap: ["tap"],
  touch: ["touch"],
  boxed: ["boxed"],
  forest: ["forest"],
  farmstead: ["farmstead"],
  mountain: ["mountain"],
  quarry: ["quarry"],
  forge: ["forge"],
  delta: ["delta"],
  "beach-elf": ["beach-elf"],
  cove: ["cove"],
  "secret-woods": ["secret-woods"],
  hearthwell: ["hearthwell"],
  greenhouse: ["greenhouse-smoke"],
  "animals-block": ["animals-block"],
  pond: ["pond"],
  rods: ["rods"],
  combat: ["combat"],
  "mine-floors": ["mine-floors"],
  "wall-lever": ["wall-lever"],
  shrine: ["shrine"],
  bed: ["bed"],
  "sleep-edges": ["sleep-edges"],
  marriage: ["marriage"],
  "spouse-day": ["spouse-day"],
  family: ["family", ["married"]],
  "event-move": ["event-move"],
  "heart-extras": ["heart-extras"],
  lore: ["lore"],
  "menu-fit": ["menu-fit"],
  stew: ["stew"],
  "hall-scenes": ["hall-scenes"],
  "visual-screens": ["visual-screens"],
  "visual-screens-two": ["visual-screens-two"],
  ending: ["ending"],
  bundles: ["bundles"],
  sweep: ["sweep", [], { WORKERS: "1", BRANCHES: "1" }],
  expert: ["play", ["expert"], { MAX_DAY: "10" }],
};

const out = "playtest-out/all";
mkdirSync(out, { recursive: true });
const wanted = process.argv.slice(2);
const names = wanted.length ? wanted : Object.keys(RUNS);
const failed = [];
for (const name of names) {
  const run = RUNS[name];
  if (!run) {
    console.log(`${name}: no such run`);
    failed.push(name);
    continue;
  }
  const [script, args = [], env = {}] = run;
  const start = Date.now();
  const r = spawnSync("node", [`scripts/playtest/${script}.mjs`, ...args], {
    env: { ...process.env, ...env },
    encoding: "utf8",
    timeout: 90 * 60 * 1000,
    maxBuffer: 256 * 1024 * 1024,
  });
  const text = `${r.stdout ?? ""}${r.stderr ?? ""}`;
  writeFileSync(`${out}/${name}.log`, text);
  // Some scripts print their findings and still exit 0.
  const findings = text
    .split("\n")
    .filter((l) => /FINDING: |"pass": ?false|pageerror/.test(l));
  const ok = r.status === 0 && findings.length === 0;
  if (!ok) failed.push(name);
  const secs = Math.round((Date.now() - start) / 1000);
  console.log(
    `${ok ? "pass" : "FAIL"} ${name} (exit ${r.status ?? r.signal}, ${secs} s)`,
  );
  for (const l of findings.slice(0, 6)) console.log(`     ${l.trim()}`);
}
console.log(
  failed.length ? `FAILED: ${failed.join(", ")}` : `all ${names.length} pass`,
);
process.exit(failed.length ? 1 : 0);
