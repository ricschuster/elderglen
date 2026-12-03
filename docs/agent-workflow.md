# Agent workflow

How Claude works through a list of build items with sub-agents. Set by the owner on
2026-12-02. `CLAUDE.md` points here; read it before starting the first sub-agent of a
session.

## Shape

- **Claude coordinates; sub-agents build.**
  - Claude settles the design with the owner and writes the rulings into the design note.
  - Claude briefs one sub-agent per work package and checks its result: the report and
    the review image.
  - Claude does the handoff and the pull request.
- **One sub-agent at a time, one work package each.** The next one starts only after
  Claude has checked the last one.
- **One branch and one pull request per session** (`CLAUDE.md` working rules). Sub-agents
  commit on that branch, one commit per logical step, and never push or open a pull
  request.

## Model and effort (owner, 2026-12-02)

- **Effort:** every sub-agent runs at medium effort.
- **Sonnet** for well-specified packages: the files, rulings and finish line are in the brief,
  and the work follows an existing pattern (small art items, a look tweak that copies an
  earlier step, a camera or layout change already worked out on another map).
- **Opus** for packages that need art judgement across the whole look (a new season, a full
  set of growth stages), renderer or engine debugging, or a design call the brief cannot pin
  down.
- **The coordinator** checks every Sonnet package's review sheet as strictly as an Opus one.
  If a Sonnet package needs a rerun for a miss Opus would likely have caught, the next
  package of that kind goes to Opus.
- The brief or the coordinator's note on each package names the model chosen.

## Sizing a work package

- **About 150k tokens per sub-agent.** This is a sizing target, not a hard cap, because an
  agent cannot see its own count.
- One item with a clear finish line, and the files it should read named in the brief.
- **Pair small related items** in one package so the agent pays its reading cost (about
  30k to 50k tokens) once; keep large items alone, since an overrun or rerun costs most.
- **Keep briefs' reading narrow:** name note sections and line ranges, not whole notes. Long
  built logs live in their own file (for example `119_first_glimpse_built.md`); the agent reads
  only the entries the brief names.
- **Time box:** about 45 to 60 minutes and at most one rerun of a failing check. If the
  work grows past the item, the agent stops, commits what works and lists the rest as
  follow-ups.
- **Final report** under about 40 lines: what changed, check results with exact pass and
  fail, the review image path, and judgement calls.
- Claude notes each agent's token use. If packages keep running over, Claude makes them
  smaller.

## Checks, in tiers

The full suite and the bot playtests run once per pull request, not once per sub-agent.

- **Sub-agent, every item:**
  - `npm run format:check`, `npm run lint`, `npm run typecheck`;
  - `npx markdownlint-cli <changed .md files>` when it edits docs (CI's repo-hygiene job
    runs it; `npm run check` does not);
  - only the test files for the item: its new tests and the few existing test files the
    brief names, `npx vitest run <files> --maxWorkers=4`. Not `vitest related`: a change to
    a shared file such as `src/core/map.ts` or a map JSON pulls in nearly the whole suite;
  - the item's look run (review images in `art-source/build/review/`).
- **Sub-agent, only when the item changes rules or map markers:** one targeted playtest,
  which the brief names. No full suite, no build, no sims, not even a short one.
- **Claude, before the pull request:**
  - the full `npx vitest run --maxWorkers=4` and `npm run build`;
  - smoke, farmstead, pond and a short expert run (`MAX_DAY=3`), about three at a time in
    the background, not a big parallel sweep (the machine has frozen under heavy load);
  - one fix commit per failure; the commit per step history shows which item caused it.
- **Overnight or after the pull request:** the full 84 day expert playtest and sim sweeps,
  in the background. Their results go into the next handoff.

CI runs the gates again on the pull request.

## Brief checklist

Every sub-agent brief:

- tells it to read `CLAUDE.md` first;
- names the note section and the owner's rulings, which it must not change;
- lists the deliverables;
- names its checks from the tiers above, and the targeted playtest if one is needed;
- gives the review image path;
- says what to add under Built in the note;
- names the branch, says to commit per step with the attribution lines, and not to push
  or open a pull request;
- says to wrap every long command in `timeout` and to leave no background job it does not
  wait on;
- says to reuse a running dev server on port 5173 and not kill it;
- gives the time box and the token target;
- says to leave untracked files it did not make alone;
- says never to commit Stardew pixels (ADR 0002).

## Watching agents

When a sub-agent starts, Claude runs a background watchdog. It fires if the agent's
output file has not changed for about 25 minutes. Claude stops the watchdog when the agent
reports.

The output file does not change while the agent waits on a long foreground command, so a
playtest or sim under `timeout` also sets the watchdog off. When it fires, Claude checks
what the agent is running (`ps`, with elapsed time) and the latest commits:

- a live command under `timeout` is fine; Claude waits, without restarting the watchdog;
- a dead or hung job is stopped.
