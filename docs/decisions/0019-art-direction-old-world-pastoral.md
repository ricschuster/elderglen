# Art direction: an old world pastoral, a palette per region

## Status

Accepted (2026-11-30, owner, in session). Design: `docs/design/117_art_direction.md`.

## Context

Style targets 1 to 8 (note 99) were built to prove the art workflow (ADR 0018), and their look
followed the owner's Stardew screenshots: saturated, warm, cartoon bright. The setting is
Middle-earth style (ADR 0003), and the owner wants the game to look very much like the world
of The Lord of the Rings. Three directions were shown: a pastoral look made earthier, the
misty, painterly look of the film art, and keeping version 8's look (Stardew).

## Decision

- **The look is an old world pastoral.** Cosy and readable, with earthy land colours (olive,
  sage, umber, ochre, stone), golden light, vernacular materials and visible age. Land is
  muted and life is saturated. Rules P1 to P8 in note 117.
- **A palette per region, as palette variants.** Each region recolours the land ramps at the
  same palette indices; the core ramps (people, cloth) never change. The home valley's
  variant `home` is the first.
- **The workflow is locked** (ADR 0018). Note 99's construction rules stay in use but are not
  locked; its colour rules are replaced by note 117 where they differ. The version 8
  pictures are a workflow proof, not finished art.
- **Sources:** what Tolkien drew on (the English and northern European countryside,
  Anglo-Saxon and Norse crafts, Arts and Crafts, English landscape painting). Nothing from
  the books', films' or games' own designs (ADR 0003); film art may be looked at, never
  sampled or kept.

## Consequences

- `make_palette.py` writes variant palettes beside the shared one (`elderglen-<variant>.gpl`),
  and `px render --palette <variant>` renders with one. Variants are not locked.
- Style target version 9 recolours version 8 with `home` and adds a standing stone. The
  cottage, boundaries, trees and grass get new shapes in later rounds (note 117, "Next").
- The note 115 loader will need to choose a sheet's palette variant by region.
