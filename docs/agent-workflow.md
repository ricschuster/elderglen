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

## Art: the shape pass is a standard step (owner, 2026-12-04)

Every art package that draws a picture from a seed script is followed by a shape pass: a
separate sub-agent edits the pixels with `px` and judges it crop by crop at 8x
(`art-source/README.md`, "Who does what"). Claude decides when one is due, without asking:

- **Always:** a new picture or a redrawn shape (trees, buildings, objects, creatures). The
  shape pass runs before the owner's look. After it the PNG is the source and the seed is
  frozen (it refuses to overwrite).
- **Skip:** colour-only changes (palette variants, season recolours), patterns generated over
  the map (drifts, shadows, ground fields) and one or two pixel fixes.
- The leaf-level pass in Aseprite (ADR 0018) stays optional and the owner's.

Plan the shape pass as its own package (`35b` after `35`). The generating package's brief
says a shape pass follows, so it does not polish pixels itself.

## Model and effort (owner, 2026-12-02)

- **Effort:** every sub-agent runs at medium effort.
- **Sonnet is the default** (owner: stay with Sonnet as much as possible). Write the brief
  tight enough that Sonnet can do it: files, rulings, line ranges and the finish line.
- **Opus only by exception**, when a package clearly needs it: art judgement across the whole
  look (a new season, a full set of growth stages), renderer or engine debugging, or a design
  call the brief cannot pin down. Say why in the package note.
- **The coordinator** checks every Sonnet package's review sheet as strictly as an Opus one.
  If a Sonnet package needs a rerun for a miss Opus would likely have caught, the next
  package of that kind goes to Opus.
- The brief or the coordinator's note on each package names the model chosen.

## Sizing a work package

- **About 100k tokens of context at the end, one item per package** (owner, 2026-12-03). Up to 130k
  is fine; 150k or more means the brief held two packages (owner, 2027-01-01). Cost
  grows with steps times context, faster than the package: every step re-reads the whole
  context, and cache reads were 55% of agent cost over three weeks of transcripts. Two 90k
  agents cost less than one 180k agent, even with the reading cost paid twice. An agent cannot
  see its own count, so this is a sizing target, not a hard cap.
- **Pair items only when they touch the same few files** (one reading cost covers both).
  Otherwise one item per package.
- **One deliverable per brief** (2027-01-01, 8 of 25 agents ended over 150k). A check script, the
  fixes it leads to and the picture sheets are three packages. An agent starts at about 33k, so
  about 67k is left for the work.
- **Report the sizes.** Each handoff carries the last line of `python3 scripts/agent-sizes.py`, and
  the next session sizes its packages by it. In the session of 2027-01-01 the largest agents mostly had
  the broadest briefs. It is guidance (owner): nothing stops an agent.
- **No new work for a running agent.** Changed inputs, such as new pictures to check, go to a
  fresh agent or the coordinator.
- **Keep briefs' reading narrow:** name note sections and line ranges, not whole notes. Long
  built logs live in their own file (for example `119_first_glimpse_built.md`); the agent reads
  only the entries the brief names.
- **Few, big steps** (owner, 2026-12-03). The brief tells the agent to read the named code
  in one call, plan all its edits, then make them in two or three calls, and to look and fix
  at most twice. No exploring by many small greps or `sed` reads; the brief names the
  functions and line ranges it needs, so the agent does not have to search.
- **Short tool output.** Run checks so they print only their result (for example
  `npx vitest run <files> --maxWorkers=4 --reporter=dot 2>&1 | tail -15`, lint and typecheck
  piped through `tail`); look scripts print one summary line. Large output stays in the
  context and is read again at every later step.
- **Time box:** about 45 minutes and at most one rerun of a failing check. If the
  work grows past the item, the agent stops, commits what works and lists the rest as
  follow-ups.
- **Final report** under about 40 lines: what changed, check results with exact pass and
  fail, the review image path, and judgement calls.
- Claude notes each agent's token use. If packages keep running over, Claude makes them
  smaller.

## Keeping the coordinator lean (owner, 2026-12-03)

The main session was 40% of all tokens over three weeks; long ones (200 to 330 steps) cost
as much as their agents.

- Claude crops review images to the part it must judge instead of reading whole sheets.
- Short messages to the owner; no repeated status.
- A fresh session after about four to six packages: the handoff (or a short note in the
  branch) carries the state, and the next session starts from it.

## Checks, in tiers

The full suite and the bot playtests run once per pull request, not once per sub-agent.

- **Sub-agent, every item:**
  - `npm run format:check`, `npm run lint`, `npm run typecheck`;
  - `npx markdownlint-cli <changed .md files>` when it edits docs (CI's repo-hygiene job
    runs it; `npm run check` does not);
  - only the test files for the item: its new tests and the few existing test files the
    brief names, `npx vitest run <files> --maxWorkers=4`. Not `vitest related`: a change to
    a shared file such as `src/core/map.ts` or a map JSON pulls in nearly the whole suite;
  - while fixing a playtest script's finding, run only the case or part at hand (`ONLY=<cases>`, see
    the script's header), and the whole script once at the end. A script that steps the game clock
    uses `window.simStep` from `scripts/playtest/lib.mjs`, not `game.step`: drawing is in software
    and costs 60 to 80 ms a frame (2026-12-20);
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
