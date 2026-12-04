# Elderglen

Elderglen is the game's name (ADR 0011,
`docs/decisions/0011-game-name-elderglen.md`). Beaver Valley was the working title.

A cozy farming-life game with its own setting. It is made as a desktop game
(Electron, ADR 0016) and runs on tablets (Capacitor, ADR 0008) and in the browser. The player farms, forages and hands goods in to the village hall to
finish a chain of community projects. It is a free hobby project by a solo
developer, inspired by Stardew Valley but not copied from it (see
`docs/decisions/0002-stardew-valley-inspired.md`).

## Status

The first playable (milestone M2) is done. Most of the home valley's systems and
map areas (M3 and M3b) are built, and multiplayer (M4) is built to a first
working level; both wait for hands-on play. The art is mid-change: the farm
shows the new art in all four seasons (ADRs 0018 and 0019), and the rest is
still placeholder. The roadmap is `docs/design/03_milestones.md`, the current
focus is `docs/handoffs/PRIORITIES.md`, and GitHub issues are the live tracker.

## Running it

Needs Node 22 and npm.

```sh
npm install
npm run dev
```

Then open the address Vite prints. Move with arrows or WASD, or drag on a touch
screen. `npm run electron:start` builds and opens the desktop app. `npm run check`
runs every CI gate (format, lint, typecheck, tests, build). `docs/commands.md`
lists all the commands, including the tablet build and the playtests.

## Where things are

- `src/core/`: game rules, free of Phaser and the DOM, unit tested.
- `src/content/`: data files (crops, forage, bundles, maps).
- `src/scenes/`: Phaser scenes and the on-screen interface.
- `tests/`: unit tests (Vitest). `scripts/playtest/`: browser playtests.
- `art-source/`: pixel art sources and their scripts (`art-source/README.md`).
- `electron/` and `android/`: the desktop and tablet wrappers.
- `docs/`: design notes, decision records (`docs/decisions/`) and session handoffs.
- `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`.

## License

The code is under the PolyForm Noncommercial License 1.0.0 (`LICENSE`). The
content and art are under CC BY-NC 4.0 (`LICENSE-CONTENT.md`). This is
source-available, not open source in the OSI sense: you may read, change and
share the project for non-commercial use, but not sell it. See
`docs/decisions/0006-project-licence.md`.
