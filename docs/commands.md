# Commands

Moved out of `CLAUDE.md` to keep session start small. Read when you need a command.

Node 22 and npm. Gates run in CI and a non-zero exit blocks a merge.

- `npm run dev`: run locally with hot reload.
- Gates: `format:check`, `lint`, `typecheck`, `test` (Vitest, `tests/`), `build`
  (typecheck and production build to `dist/`). `npm run format` fixes Prettier.
- `npm run overview` / `valley-map` (gates `overview:check`, `valley-map:check`): rebuild
  `docs/overview.html` and `docs/valley-map.html` from the hand-kept `docs/overview.json`
  and `docs/valley-map.json`. Update the JSON when the design changes; open the HTML from
  disk. `npm run overview:refresh` re-fetches issue states with `gh`.
- `npm run check`: all of the gates in order. Run before pushing.
- `npm run size` / `size:bundle`: largest files, files over 1,500 lines (a warning), and what the bundle is made of.
  Not a gate.
- `npm run knip`: unused files and exports (config `knip.json`). Not a gate yet; keep it at zero findings,
  and remove `export` or the code when it reports something.
- `npm run wiki` / `wiki:check`: rebuild `docs/wiki/` (the public wiki, note 100) from the data in
  `src/content/` and prose in `docs/wiki-text/`. `npm run wiki:internal` writes `docs/wiki-internal/`
  (git-ignored, adds build status and draft text; open `index.html` from disk). `npm run items:export`
  refreshes `src/content/item-table.json` after an item changes. `npm run wiki:images` re-renders item
  pictures (needs `npm run dev`).
- `npm run art:export`: the first glimpse sheets (note 119 step 2): `scripts/art/export_glimpse.py`
  (Python 3, Pillow, numpy; reuses `art-source/tools/px.py`) reads the indexed PNGs in `art-source/`
  and writes RGBA sheets and name files into `art/` on the `home` palette variant, then Prettier
  formats the name files. Deterministic; rerun after a source PNG changes and commit `art/`.
- URL parameter `?body=<id>` (for example `http://localhost:5173/?body=elf-f`): paint the player with one of
  the ten bodies (`human-m`, `human-f`, `elf-m`, ... `dwarf-f`; note 121). Unknown or absent gives `human-m`.
- Interior drafts: `python3 docs/design/drafts/interiors-draft/gen.py` (from that folder;
  Python 3 and Pillow). Design material, not a gate.
- `npm run playtest -- <expert|intermediate|casual>`, other `playtest:*` scripts: manual
  browser playthroughs, need `npm run dev`. See `scripts/playtest/README.md`.
  `playtest:sweep` always runs under a `systemd-run --user --scope` cap (`SWEEP_MEM` default 6G,
  `SWEEP_CPU` default 800 percent, `SWEEP_UNCAPPED=1` to run without), `WORKERS` default 4, writes
  `playtest-out/sweep.jsonl` per run, and `RESUME=1` continues a killed run.
- `npm run audio:build`: write `src/content/audio-manifest.json`; it renders only slots that are not recorded or
  downloaded (`scripts/audio/external.json`). New recordings: `docs/audio/README.md`. `npm run audio:verify`: clipping, true peak, loudness, silence, loop seams and total size for
  every file (exit 1 on a problem). `npm run audio:ingest -- <file> <slot> [options]`: turn a downloaded
  track into a looping music slot (`scripts/audio/ingest.mjs`, options in its header; the commands used so
  far are in `scripts/audio/ingest-downloads.sh`). `node scripts/audio/credits.mjs` rebuilds the Options
  credits from the ledger. Details: `docs/audio/README.md`. `npm run playtest:audio`: the audio
  playtest (needs `npm run dev`). Audition page: `npm run dev`, then open `/audio.html`.
- `npm run sim:finish -- [persona] [seeds, "2" or "1-12"] [maxDay]`: proof that ring 1
  plays from day 1 to its ending on the core rules (note 143 F1). Prints, per seed, the day each
  hall room is done, the Last Seat, the bridge scene and the visit, or what is still short.
  A seed takes about 1 to 2 minutes; run at most two at once. `SIM_FOREKNOWN=1` lets the bot
  know the Last Seat's list before the hall shows it. `SIM_SAVE=<file>` writes the
  save of the Last Seat day, and `SAVE_FILE=<file> node scripts/playtest/finish.mjs` (needs
  `npm run dev`) plays the ending from it in the real game.
- `npm run sim:goals -- [persona] [seed] [maxDay]`: proof that a whole run always has a next
  goal (note 148). Prints every change of the goal line; under a minute a run.
- `npm run sim`: headless sim bot. `android:sync`, `android:apk`, `android:install`: the
  Capacitor app (ADR 0008).
