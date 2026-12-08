# Tool icon redraw scripts (note 115, RT1 to RT5)

The scripts that drew the tool icons by the icon drawing rules (note 115, "Icon drawing rules:
redraw for solid, lit items"). Each family is a hand-placed map of roles (outline, shadow, mid,
light, shine, handle sides, gem), written per tier through the palette ramps. They rebuild the
committed PNGs byte for byte (checked 2026-12-07).

The PNGs in `art-source/icons-tools/` stay the source. A script writes only with `--write`; a
later hand edit with `px` is lost if a script is rerun with `--write` over it, so edit the map
and rerun, or edit the PNG and stop using the script for that icon.

- `draw_main.py`: axe, hoe, pickaxe, can (all tiers), scythe, tappers. Maps in
  `maps_main.py`, overridden by `maps_main_rt4.py` (RT4 and RT4c).
- `draw_fishing.py`: rods, baits, floats, lures, hook, tangled line (RT2a).
- `draw_weapons.py`: slings, rolling pins, switches (RT2b); maps in `maps_weapons.py`, helpers
  `weapons_switch.py` and `weapons_compose.py`.
- `recolour_azure.py` (RT5) and `rock_hearthsilver_azure.py`: the one-off Hearthsilver move
  from `sage` to `azure`; already applied, kept as a record.

Review renders go to `art-source/build/review/` (git ignored), e.g.
`python3 art-source/icons-tools/redraw/draw_main.py` writes `redraw-main-3x.png`. Hearthsilver
is `azure` in every script.
