# 03 Milestones

Status: live. This is the one place the overall order of work lives. Live
tasks and open questions are GitHub issues, grouped by the GitHub milestones
named below. Filter by label `next-payoff` for the few items that matter most
right now.

How to pick a payoff: choose the item that gets something playable sooner, or
settles a decision that many other items wait on. Review this list at the start
and end of each session, and update the status column.

Order of work (ADR 0020, 2026-12-22): M3, M3b, M3c, M4, M3d, M5, M6. The letters
split the old "vertical slice" into the rest of ring 1; M3c and M3d build on a
multiplayer base.

Ranking from the project brief: home valley is Must, the regions are Should,
the dark edge is Could.

| # | Milestone | Payoff (done when) | Status | Main blocker |
| --- | --- | --- | --- | --- |
| M1 | Define the first playable | The first playable's scope and done list are written (`03b_first_playable_history.md`), and the audience, identity, core loop of a day and multiplayer questions are answered. | Done | None |
| M2 | First playable | Day and energy cycle, farming, selling and a small centre 1 run in the home valley, with rough art. Engine chosen in an ADR. | Done (2026-11-07) | None |
| M3 | Vertical slice | Slice 1 and the work pulled forward from later slices (`33_build_order.md`). Done when the owner has played the coop, barn, machines and cooking by hand and the open issues are closed or moved. | Built (GitHub milestone closed). The play is part of #951 | The owner's play (#951) |
| M3b | Ring 1 systems | Fishing and the Water room (slice 2), combat and the deeper mines (slice 3), friendship, the cast, gifts and heart events (slice 4), the horse, the cask and cellar, the dye vat and the greenhouse, and the map areas of the home valley (Forest, Secret Woods, River delta with the Beach, Mountain, Quarry, Lake cove, then Hearthwell with #599; notes 71 to 78). Bundles 1 to 26 can be filled. | Built (2026-12-23, note 143): every system and map area, the festivals, marriage, all 150 heart events with written scenes, and bundles 1 to 26 can be filled. The simulation plays from day 1 to the ending. Left: the owner's hands-on play (#951, `docs/play-checklist.md`) and the full playtest run (note 143, F3) | The owner's play (the exit test) |
| M3c | Ring 1 story and ending | The story spine, the Last Seat (slice 5) and its numbers, the year two rules. The Forest and Mountain maps moved to M3b on 2026-11-08 (owner, note 71) and take tree types with them. Ring 1 plays from start to ending. | Built 2026-12-22 and 23 (note 143): the story pieces (note 113), the lore (note 144), the bridge scene, the letter and the ending. No open issues; the GitHub milestone closes after the play | The owner's play (`docs/play-checklist.md`, section 12) |
| M4 | Multiplayer | Up to 8 players share one valley on one network, designed in `53_multiplayer.md` (ADR 0007, `docs/decisions/0007-multiplayer-milestone.md`). Follows M3c (ADR 0020). | A first working level is built (notes 53, 108 to 112). Paused until M3c is played. Open: #973, #1161, #1193 | The owner's play of ring 1, then native tablet hosting (#973) |
| M3d | Ring 1 polish | Art, audio, onboarding, balance, minigames, packaging and the name register check. Ring 1 is releasable as a full game. | Started early: the new art, audio (note 107, ADR 0017) and the new player's first days (note 148) are largely in | The owner's looks and ears |
| M5 | Ring 2 prototype | Evenglade and about 2 of its five lands reachable from the home valley, the river marsh first. Centre 2, the crossroads outside Evenglade, starts to fill up (outline in `149_ring2_and_3_lore.md`). | Not started | M3d, ring 2 shape (#20) |
| M6 | Ring 3 and centre 3 | The lamps of the old road's houses and the alliance coming back; the war does not end and the player never fights in it (outline in `149_ring2_and_3_lore.md`, how it plays is open). Optional, late. Only if M1 to M5 prove fun. | Not started | M5, centre 3 (#5) |

## CI and the build check

The `build` job in `.github/workflows/ci.yml` runs format, lint, typecheck,
tests and the production build. Until 2026-11-02 the `main` branch protection
required only `repo-hygiene`, so auto-merge did not wait for `build`.

Decision (owner, 2026-11-02): `build` is a required check on `main`, next to
`repo-hygiene`, and a PR must be up to date with `main`. Auto-merge is on for
every PR, so this is the only automatic stop for a failing format, lint,
typecheck, test or production build. The cost is that a cancelled or flaky
`build` run blocks a merge until it is re-run. If that happens often, revisit
this. Still run `npm run check` before pushing.

## Scope control

- New ideas become issues, not scope.
- Each feature gets a time box with a cut, iterate or ship decision at the end.
- Keep a short log of how long things really take, so estimates improve.
- The vertical slice often feels nearly done but is about 20% of the total
  work. Fix its scope before building.
