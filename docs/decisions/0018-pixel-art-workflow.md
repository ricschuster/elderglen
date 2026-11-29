# Pixel art workflow: indexed PNGs, the px tool, Aseprite built from source, three passes

## Status

Accepted (2026-11-29, owner, in session). Design: `docs/design/99_art_polish_and_style.md`
("How art is made from now on"), `docs/design/115_sprite_sheet_pipeline.md`. Working page:
`art-source/README.md`.

## Context

Note 99 decided that image files replace the code painters, edited in a pixel editor by the
owner, Claude or a hired artist. It left open how Claude draws, how the owner and Claude hand
work back and forth, and how the art reaches the game. The style study measured construction
rules from the owner's screenshots (rules 1 to 14); the next step was to draw objects to them.
Eight tree rounds and one house round on 2026-11-29 tested the ways of drawing.

## Decision

**The source of every picture is an indexed PNG** under `art-source/objects/` (stamps under
`art-source/stamps/`). A layered `.aseprite` file is allowed as a working file, flattened to
PNG when done.

**One palette, append-only.** `art-source/palette/elderglen.gpl` is written by
`make_palette.py` from the ramp rules and locked by `elderglen.lock`: an existing entry never
changes index or colour (a forced change needs `--allow-change`). Palette indices are the
contract between the PNGs, Aseprite and px. We chose this after a parallel palette change
shifted every entry from 30 on and broke the tree.

**Claude draws through `art-source/tools/px.py`**, a lossless text view of the PNG (two
characters a pixel: ramp letter and step) plus stamps, stamp lists with repeats, a mass map
that sets each stamp's tones, recolour, lint (palette by index, outline tone by material
group from `palette/materials.txt`), `check-all`, render and compare. Compare images that hold
reference pixels go only to the git ignored `docs/reference/stardew/` folder (ADR 0002).

**Form first:** silhouette, then a mass map of four or five light zones, then stamps, then
hand patches. Scattering leaves without a mass map lost the tree's big form (round 4).

**Three passes:**

1. Structure (Claude, px): silhouette, mass map, palette, stamps, hard surfaces, first fill.
2. Shape (Claude, a separate sub-agent): irregular outlines, bent trunks and limbs, joins.
3. Leaf-level hand pass (the owner or an artist, in Aseprite): single leaf shapes, highlight
   rhythm, bark detail. Optional.

We chose this over Claude doing everything because text grids give regular lattices and
stiff curves, and an agent hand pass on single leaves turned them into speckle (round 8).
It worked well at shape level. We chose it over the owner drawing everything (as Stardew's
artist did) because that needs an artist's hours on every object.

**Aseprite 1.3.18.6, built from source** in `~/Apps/aseprite` (the owner's preference over
buying; the licence allows a personal build, no sharing of the binary). The owner uses it by
hand; Claude only headless (`aseprite -b`). `art-source/tools/export_sheets.py` drives it to
pack the objects into an indexed sprite sheet plus the JSON atlas Phaser loads (cells a
multiple of 16, 16 to a row, bottom centre, frame name = file name), staged in the git
ignored `art-source/build/`; the game loads from `art/<family>/` (note 115).

## Consequences

- A hired artist needs their own Aseprite licence.
- Updating Aseprite is a manual rebuild; the pinned version keeps the headless scripts
  stable.
- Rejected for now: seeded scatter as the only method (drifts back to a generated look), AI
  pixel generators (out of scope), Blender paint-over bases (kept as an option for large
  buildings later).
- Open: the loader with painter fallback and the first real sheets (note 115 build order),
  after the style target lock.
