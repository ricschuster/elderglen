# 117 Art direction: an old world pastoral, a palette per region

Status: **settled direction** (owner, 2026-11-30, in session). Style target version 9 is the
first draft in this direction (built 2026-11-30, see "Version 9"). This note sets what the
game should look like. Note 99 keeps how the art is made (the workflow, now locked) and the
construction rules, and the brief sets the setting (`00_project_brief.md`, ADR 0003). ADR
0019 records the decision.

## Owner decisions (2026-11-30)

1. **The look: the world of The Lord of the Rings, as an old world pastoral.** The owner wants
   the game to look very much like that world. Of the three options shown (a pastoral look
   made earthier; the misty, painterly look of the film art; keeping version 8's Stardew-like
   look (Stardew)), the owner chose the first: keep the cosy, readable warmth, pull the colours
   toward earth tones, and carry the age of the world in materials and shapes.
2. **A palette per region.** The home valley is the pastoral heart; every later region shifts
   its land palette (see "Regional palettes"). This builds on note 99's "shared core, a land
   palette per ring".
3. **Lock the workflow only.** Style targets 1 to 8 proved the workflow (ADR 0018: indexed
   PNGs, the append-only palette, px, the three passes), and it is locked. Construction rules
   1 to 14 (note 99) stay in use but are not locked; the colour rules are replaced below. The
   version 8 pictures are a workflow proof, not finished art.

## Where the look comes from

The feel and the genre, not the content (ADR 0003). We study what Tolkien drew on, not the
books' or films' own designs:

- **The English and northern European countryside:** rolling fields, hedgerows, drystone
  walls, old oaks and beeches, mill streams, stone bridges, Cotswold and Pennine villages.
- **Anglo-Saxon and Norse crafts:** timber halls, carved posts, interlace and knotwork,
  wool and linen, iron and bronze fittings.
- **The Arts and Crafts movement:** leaf and flower patterns, honest materials, hand made
  things.
- **English landscape painting and old book illustration:** golden light, deep shade
  under trees, a sky that feels wide.

**Not used:** names, maps, scripts (no Tengwar, no Cirth), heraldry or designs from the
books, the films (Weta, Alan Lee, John Howe) or the games. No round green door with a
centred brass knob, nothing a fan would point at as a copy. Film stills and concept art may
be looked at to talk about mood, never sampled, traced or kept in the repo (the same rule as
Stardew pixels, ADR 0002).

## Rules for the look (P1 to P8)

These replace note 99's colour rules where they differ (rule 2's "saturation stays high to
the darkest tone", rule 10's warm frame share and the version 3 to 5 "more saturation"
items). Rules 1 (light bends warm, shade bends cool) and 3 (the outline is the material's
own darkest step) hold.

- **P1. Land muted, life saturated.** Land ramps (grass, earth, wood, stone, water, roofs)
  sit at saturation about 35 to 60 in the mids and lower in stone. People, cloth, flowers,
  berries, items and effects keep the core ramps' saturation, so they read first.
- **P2. Earth is umber and ochre, not orange.** Path and field earth hue 28 to 40,
  saturation 35 to 55, the path's top near value 70, not 97.
- **P3. Greens are olive and sage.** Grass and leaves bend from blue green in the shade to
  yellow olive in the light; the open grass base about hue 96, saturation 55, value 56.
- **P4. Light is golden, shade is cool, and nothing is grey mud.** Shade steps lean
  blue green or violet at saturation 45 to 60, never flat grey; lights lean yellow.
- **P5. A lower key.** The ground's lightest step sits near value 90; objects keep a step of
  headroom above the ground, so a sunlit roof or stone still pops. **Changed 2026-12-05
  (note 125, S1, S2, S7):** the walkable ground is now the lightest large area and
  standing things sit darker on it; shade steps are rich, not held at saturation 45 to 60.
- **P6. Vernacular materials.** Fieldstone and limestone, stone slate and thatch, cob and
  limewash, weathered oak, wattle, drystone walls, hedgerows, iron and bronze.
- **P7. The world is old.** Every outdoor map shows age: moss and lichen, worn edges and
  steps, big old trees, standing stones, ruins older than the village, overgrown roads. In
  ring 1 this stays gentle (the brief: the shadow is not shown in ring 1).
- **P8. Ornament of our own.** Carving, signs, cloth borders and metalwork use interlace,
  spirals, cup and ring marks and leaf scrolls, drawn our own way. Lettering on signs is
  our own pixel font.

## Regional palettes

**How:** a region's palette is a **variant** of the shared palette: the same entries at the
same indices, with the land ramps recoloured (`palette/make_palette.py`, `VARIANTS`, written to
`palette/elderglen-<variant>.gpl`). The core ramps (lower case letters: skin, hair, cloth,
linen) are never overridden, so a person looks the same everywhere. A picture is drawn once on
the shared indices; a region's sheets are rendered or exported with its variant. This keeps
the palette under 256 entries (a full set of new ramps per region would not fit: the
version 9 land ramps alone are about 120 entries) and keeps the index contract append only.
Variants are drafts and are not in the lock. A picture that must look the same in every
region uses core ramps only.

Planned variants (draft; each is designed when its region is drawn):

| Variant | Region | Feel |
| --- | --- | --- |
| `home` (built) | Ring 1, the home valley and Hearthwell | Olive and sage grass, umber earth, honey oak, stone slate, slate blue water |
| `mines` | Ring 1, the Mines | Deep cool stone, warm lamp gold, ore and gem accents |
| `haven` | Ring 2, the woodland haven | Silver green leaves, pale stone, cool twilight light |
| `pass` | Ring 2, the mountain pass | Slate and snow, dark pine, bronze and forge fire |
| `marsh` | Ring 2, the river marsh | Grey green water, reed gold, peat brown |
| `coast` | Ring 2, the coast or lake | Pale sand, grey sea, salt bleached wood |
| `dark` | Ring 3, the dark lands | Ash, ember, dead grass; the shadow made visible |
| `city` | Ring 3, the white stone city | White and pale gold stone, blue banners |

**Seasons are variants too** (owner, 2026-11-30): spring, summer, fall and winter for the
home valley are palette variants (`home-fall` and so on) that recolour grass, leaves and
light. Only shapes that change by season get their own pictures: snow on roofs, bare trees,
fallen leaves, the hedge's autumn haws. Widened 2026-12-03 by note 120 (how the seasons
look): a season may get its own pictures, Stardew style; the season colours and the first
pictures are set there.

## Owner answers for version 10 (2026-11-30)

- **The cottage:** a thatch roof (straw gold, a thick rounded eave and ridge; new stamps)
  on limewashed cob walls (cream, rounded corners, a worn ochre foot).
- **The ruin:** a mossy arch first (free standing, broken, ivy and grass).
- **Trees:** the home valley's growable wild trees become oak, beech, ash and birch, in
  place of the game's oak, maple, pine and mahogany (`tapper.json`); a conifer waits for the
  `pass` region. The rules side (tapper goods, seeds, names) needs its own design note
  before it is built; the art draws the new set. Separately, maps get one or two **landmark
  oaks** as scenery: not plantable, about 5 tiles wide, very old (P7).
  **Superseded for the rules by note 118 (2026-11-30):** ring 1's trees are oak, birch,
  Scots pine and yew; beech and ash are kept for ring 2.
- **The arch:** a broken gateway about 2 by 3 tiles that the player walks under, one side
  taller where it broke off, ivy and grass at its foot.
- **Thatch through the seasons:** one straw colour all year; the season variants change the
  light, and winter snow is shape art.
- **Grass:** sparse wildflower clumps (white and yellow, core ramps, placed by hash).
- **Fences:** the silver oak split rail stays the cheap player fence, with a woven wattle
  hurdle as a craftable variant. Drystone walls and hedgerows are map boundaries for now.
- **The standing stone:** its shape pass swaps the cup and ring mark (it reads like an eye)
  for a small offset spiral partly under lichen.

## Version 9 (built 2026-11-30)

`art-source/style-target/make_target_v9.py` builds version 8's scene with the `home` variant
and one new object. Outputs beside it: `target-v9-1x.png` (indexed, the home palette
embedded), `target-v9-4x.png`, `target-v9-closeups.png` and `target-v8-v9-4x.png` (version 8
beside version 9); review crops in `art-source/build/review/` (git ignored), with
`standing-stone-10x.png` and the two palette tries `v9-colour-try1-4x.png` and
`v9-colour-try2-4x.png`.

- **Palette `home`:** 22 land ramps recoloured (P1 to P5). Grass base hue 96, saturation 55,
  value 56; path saturation 43, value 65; walls weathered honey oak; the red shingle roof is
  now a grey green stone slate; door and shutters oxblood; fence silver oak; water slate
  blue. Core ramps unchanged, so the villagers' rose red now leads the eye (P1).
- **Standing stone** (`objects/standing-stone.png`, 16 by 32, stone with lichen and moss on
  leaf, a cup and ring mark; structure pass only): on tile (10, 1), above the fence (P7, P8).
- **Weak spots:** the cottage is still version 8's red wood house, recoloured; its shape
  (plank walls, a porch deck) does not read as old world. The open grass is a little flat
  and its light speckle even. The cup and ring mark reads a little like an eye. The roof's
  slate grey sits close to the stone and the fence.

## Version 10 (built 2026-11-30)

`art-source/style-target/make_target_v10.py` (a copy of version 9's builder) adds the field
boundaries (P6, P7), structure pass only, on existing ramps: a drystone wall
(`objects/drystone-wall*.png`, 16 by 24, two middle pieces and two ends: flat fieldstones in
irregular courses, a cock and hen coping of upright stones, moss and lichen) takes cols 11
to 14 of the fence's row, the fence keeping posts 9 and 10 and running into the wall's end;
a laid hawthorn hedgerow (`objects/hedgerow*.png`, 16 by 32, two middle pieces and two
ends, mass maps beside them, laid stems at the foot, a few blossoms) runs along row 1 from
col 13, behind the old tree. Outputs `target-v10-1x.png`, `target-v10-4x.png`,
`target-v10-closeups.png`, `target-v9-v10-4x.png`; review crops `build/review/v10-*`. Weak
spots: the wall is dark heavy (the gap tone is about 40 percent of its pixels) and its
coping slabs are blocky; the lichen dots read as yellow speckle; the hedge's leaf lattice
and blossoms repeat every 16 px and its top edge is a little spiky; no corner or up and down
pieces for either yet; both want a shape pass (sub-agent).

**Wall and hedgerow shape pass** (2026-11-30, sub-agent, PNGs edited by a one off script;
the seed stays frozen): the wall's joints are now a shadow step (stone 1 under a stone, 2 in
the upright joints), stone 0 only in a few deep gaps and the foot (stone 0 from about 40 to
7 percent of pixels); the coping is a band of tilted cock and hen uprights of varied width
and height with notched tops; the lichen dots became two or three soft patches per piece
on light meadow steps. The hedge's top is rounded lumps with a shallow crease between them
and one sprig on each middle piece; `hedgerow-v2` has its body shifted 6 px, another top
profile and other blossom spots, so a run no longer repeats every 16 px; the foot hatch is
gone, a dark shaded base with three uneven laid stems per piece in its place; mass maps
follow the new silhouette. Seams (x 14, 15, 0, 1) still join in any order. Review:
`build/review/v10-shape-boundaries-before-after-8x.png`, `-drystone-wall-run-8x.png`,
`-hedgerow-run-8x.png`, `-scene-4x.png`. Left: the wall's lichen still reads a little
yellow green at 4x and the few stone 0 gaps read as dots; the courses repeat every 32 px
in a long run (only two middle pieces); the hedge's middle body is still the stamped leaf
lattice (a leaf level pass); the laid stems are faint at 1x; no corner or up and down pieces.

**The cottage** ("Next" item 1, structure pass, built 2026-11-30): `objects/cottage.png`
(118 by 70, anchor bottom centre (59, 69), top left at scene (0, 0)) replaces version 8's
wooden house in the scene; `house.png` stays as the record. Seeded once by
`objects/legacy/cottage-seed.py`. Two land ramps appended, `thatch` (letter `t`, entries 167
to 174, straw gold; home variant muted to saturation 36 to 50 in the mids) and `limewash`
(`w`, 175 to 181, cream with a cool lilac grey shade); upper case letters had run out, so land
ramps now take lower case letters too and the core ramps are the four named ones. A rounded
hip thatch roof (courses following the eave, straw strokes fanning out on the hips, a thick
eave lip of butt ends that lifts in an eyebrow over the door and casts a deep shadow, a ridge
with a scalloped edge held by two hazel liggers, a little moss on the shaded side), cob walls
with battered sides, soft bulges and rounded corners, worn to ochre at the foot, two small
deep set windows, a deep set oak plank door with iron strap hinges ending in a leaf and a
ring pull (no centred knob, P8), a stone doorstep, a fieldstone chimney, a climbing rose.
Review: `build/review/v10-cottage-8x.png` (alone), `v10-cottage-scene-8x.png`,
`v10-cottage-v9-vs-v10-4x.png`. At game zoom it reads as a thatched cob cottage, not a
shingle or hay roof. Weak spots: the thatch's course lines read as even horizontal stripes
at 1x and 2x, a little busy; the ridge is subtle and its ends do not curl down into the hips;
the chimney is a small grey block, plainer than the roof; the walls are flat cream with little
to look at besides the rose, and the cottage is lower than the house; the right wall's eave
shadow is a strong lilac. All for a shape pass (sub-agent).

**Cottage shape pass** (2026-11-30, sub-agent; the PNG rewritten by a one off copy of the
frozen seed, same size and anchor): the thatch has three soft course lines instead of five,
each sagging a little between the hips, lifting along the rounded hips and with the
eyebrow, broken in long runs, a lit belly above each, quiet straw tone between (dither only
near the middle of a step, about a third of the straw strokes); darker weathered patches in
the lower courses and lighter, newer straw toward the ridge. The ridge is a step lighter and
stronger, its scalloped edge darker over a two row shadow, and its ends curl down the hips,
tapering, the liggers following into the curl. The chimney is a battered fieldstone stack
(hand laid stones, half warm ochre and half grey, on a dark cob mortar), 4 rows longer (it rises from lower on the front slope) up to
a thick overhanging capping stone and a clay pot. The walls show the limewash
worn thin to ochre cob at both corners and a soft drip stain under each sill; the right
wall's eave shadow is a step softer (no bench: too crowded by the door). Review:
`build/review/v10-shape-cottage-before-after-8x.png`, `-roof-before-after-8x.png`,
`-walls-before-after-8x.png`, `-before-after-1x-2x.png`, `-scene-4x.png`. Left: the chimney
rises only about 5 rows above the ridge (more height needs a taller picture, which the
scene would clip at its top edge) and its pot is a small stub; the drip stains are faint at
1x; the cob patches read a little as round spots; a few dithered patches remain in the
thatch's mids; `stamps/cottage-thatch.list` still records the seed's straw placements.

**The landmark oak** ("Next" item 3, structure pass, built 2026-11-30):
`objects/oak-landmark.png` (96 by 88, anchor bottom centre of the trunk base (48, 87)), map
scenery, not plantable. Seeded once by `objects/legacy/oak-seed.py` by the common tree's
method (wood layer `oak-landmark-wood.png`, mass map `oak-landmark-mass.png`, the crown
stamped from `stamps/oak-landmark.list` with new lobed clump stamps `oak-a`, `oak-b`,
`oak-c`, then the outline), on the existing `bark` and `leaf` ramps. A short thick trunk
with deep fissures, a hollow, a burr and moss on its shaded side; four buttress roots with
ground between them; two heavy limbs running out nearly level, dipping then lifting, moss on
their tops; three upper limbs; a pale dead stag head limb out of the crown's top right. The
crown is about 92 px wide and 56 tall, seven clumps along the limbs, each a lit dome with
shade pockets cast under the clumps in front, the limb ends hanging low, sky gaps between
the limb masses. In the scene it takes the common tree's spot (trunk base at (280, 90), the
crown's right end 8 px off the edge, its left end over the drystone wall's end, mushrooms
moved among its roots); the hedgerow now stops at col 15 with its right end running into the
crown (a hedgerow oak), because the crown merged with the hedge behind it (one leaf ramp).
Review: `build/review/v10-oak-8x.png` (alone), `v10-oak-scene-4x.png`,
`v10-oak-vs-tree-4x.png` (beside the common tree). It reads as an old spreading oak, broader
than tall, clearly older and grander than the common tree, not a ball or a lollipop. Weak
spots: the leaf texture at stamp scale is still close to the common tree's even scales (the
clumpy read comes from the mass domes, not the stamps); the clump rims are a regular
cauliflower edge; the limbs are smooth tubes with an even taper and no collar at the joints;
the trunk's fissures read as parallel stripes; the stag head is a straight stick with one
fork; the moss on the limbs reads a little like grass bits; the hollow is a plain oval and
the root tips are sharp. All for a shape pass (sub-agent).

**The growable oak, grown stage** ("Next" item 3, structure pass, built 2026-11-30):
`objects/oak.png` (48 by 72, anchor bottom centre of the trunk base (24, 71), a one tile
base, inside note 99's 48 by 80), the home valley's growable oak as a normal map tree, the
landmark oak's species but young. Seeded once by `objects/legacy/oak-grown-seed.py` by the
landmark oak's method (wood layer `oak-wood.png`, mass map `oak-mass.png`, crown from
`stamps/oak.list`), on `bark` and `leaf`. A stout straight-ish trunk leaning a little left,
shallow fissures, a short root flare; three limbs forking low under the crown and a twig, a
few showing through gaps at the crown's foot; a rounded broad crown about 46 wide and 46
tall (wider than an ash or birch would be) of eight clumps, each a lit dome with shade
pockets under the clumps in front. New lobed stamps `oak-d`, `oak-e`, `oak-f` (two or three
round lobes split by a notch into a dark pocket), applied as steps relative to the mass
zone, not as fixed tones, so they carve lobes into the domes; this answers the landmark
oak's weak spot (its stamps made an even scale texture). In the scene it stands in the open
grass between the arch and the pond, trunk base at (213, 137), the crown under the drystone
wall and clear of the landmark oak's; the tall grass on (12, 5) went (under the crown) and
the pond's first reed clump moved one tile right, off the trunk. Review:
`build/review/v10-tree-oak-8x.png` (alone), `v10-tree-oak-scene-4x.png`,
`v10-tree-oak-vs-landmark-tree-4x.png` (beside the common tree and the landmark oak). One
fix round: the first try's crown was a step lighter and yellower than the landmark oak's
and sat a little hard on the arch and the path, so the zones went down half a step and the
tree moved right and up. It reads as an oak: broad, rounded, clumpy, lower and wider than
the common tree's tall egg, with a stouter trunk, and kin to the landmark oak by colour and
clump domes, but young (no hollow, burr, buttresses or stag head, a closed crown). Weak
spots: the limbs are a near symmetric Y of smooth tubes, and the lean barely shows; the
crown's rim is a regular cauliflower edge like the landmark oak's; the outline round the
small low gaps makes a few dark rings and short lines in the crown's foot; the lit lobe
tops are a touch brighter than the landmark oak's; the relative stamps are only in this
seed, px has no relative stamp mode. Shape pass (sub-agent) and the growth stages left.

**Oak shape pass** (2026-11-30, sub-agent; both PNGs and their `-mass` and `-wood` layers
rewritten by one off copies of the frozen seeds, same sizes and anchors, the stamp lists
unchanged): the limbs are polylines now, so they kink at elbows and where a branch was lost
(a snapped stub under each heavy limb of the landmark oak), thin in steps and swell into a
collar at the trunk; the growable oak's Y is broken (the left limb leaves low and runs out
long with an elbow, the right one higher, shorter and steeper, the leader follows the
trunk's lean, which is stronger, then bends back). Crown rims: each clump's lobes vary (a
few big, some small, a flat run or two, one pushed out, small hanging lobes underneath).
Landmark trunk: hand placed wandering fissures that fork and join, deeper, each with a
lit lip, ridges rounded between them, no ordered dither on the bark; the hollow is a torn
opening with a tear up to the right and a lit lower and left lip; the root tips are round
and run on under the ground line; the stag head bends and has a second fork; the moss is
soft patches hugging the limb and root tops with a dark green top edge. Growable oak: the
two tiny crown gaps that outlined into dark rings are gone (enclosed gaps of 6 px or less
are filled), and the lit tops are a step down (L6 from 6 to 2 percent). Review:
`build/review/v10-shape-oaks-landmark-before-after-8x.png`, `-landmark-trunk-before-after-8x.png`,
`-growable-before-after-8x.png`, `-lineup-4x.png`. Left: the rims still read as lumpy domes
at 4x (better varied, not yet drawn); the landmark trunk's top, where the limbs join, is a
broad plain area; the inner limbs show less through the closed crown middle; the moss's
top row reads a little as a green stripe at 8x; the growable oak's right limb is only a
short elbow under the crown.

**The growable beech, grown stage** ("Next" item 3, structure pass, built 2026-11-30):
`objects/beech.png` (48 by 80, anchor bottom centre of the trunk base (24, 79), a one tile
base, inside note 99's 48 by 80), seeded once by `objects/legacy/beech-seed.py` by the
growable oak's method (wood layer `beech-wood.png`, mass map `beech-mass.png`, crown from
`stamps/beech.list` with new flat spray stamps `beech-a`, `beech-b`, `beech-c` read as
relative steps). One land ramp appended, `silver` (letter `v`, entries 185 to 190; home
variant a cool blue grey shade, a faintly olive mid, a pale warm top at value 80): `bark` is
brown and `stone` is the rocks' and the arch's warm grey, so the beech's bark has its own.
A tall straight smooth bole, no fissures, a few short wrinkles under the limbs (elephant
skin), a little root flare; limbs sweep up then out, the low ones droop at the tips. The
crown is a high dome about 46 wide and 55 tall (the tree is 79 tall, against the oak's 72 by
46): flat topped sprays in horizontal tiers, each lit along its top edge against the dark
underside of the tier above, the tier ends drooping more toward the skirt; a fresher green
than the oak (lit tops on `L5` and `L6`, P3 still). In the scene it stands at the bottom in
the grass between the beds and the path, trunk base at (133, 191), its crown's top just
under the arch's left foot; the rock on (7, 10) moved to (1, 5), the tall grass on (8, 11) to
(10, 11) and the one on (9, 8) went (it muddled the crown's edge). Review:
`build/review/v10-tree-beech-8x.png` (alone), `v10-tree-beech-scene-4x.png`,
`v10-tree-beech-vs-oaks-4x.png` (beside the growable and landmark oaks, feet on one line).
One fix round: the first try's crown was closed and dark, the limbs' sweep hidden, and the
pale bark dithered like a birch's; two sky gaps now show the limbs between the tiers, the
lit edges went up a step and the bark lost its dither. It reads as a beech beside the oaks:
taller than broad, a smooth grey trunk, layered sprays, not clumps. Weak spots: the tiers are
regular and stack like scalloped shelves, so the sides hint at a conifer at a glance; the
dome's top is a little flat; the stamps' texture is near even across the tiers; the limbs
show only as short stubs in two gaps and the low drooping limbs as dark ticks under the
skirt; the crown's skirt touches the beet column on the left and its top the arch's left
foot (the scene has no clear 3 by 5 tile spot left). Shape pass (sub-agent) and the growth
stages left.

**Beech shape pass** (2026-11-30, sub-agent; the PNG and its `-mass` and `-wood` layers
rewritten by a one off copy of the frozen seed, same size and anchor, the stamps and
`beech.list` unchanged): the crown is now one high dome of four large soft masses, each
rounded under the upper left light, with thirteen flat sprays of uneven widths and offsets
layered inside them instead of nineteen in even tiers; the top rounds up (a narrower cap
spray), and the low sprays sweep out past the dome and hang at their tips, so the skirt is
the widest, softest part. A spray's lit top edge and dark underside are strong near the
outline and fade inward, and the stamps' lit steps are cut back in the shaded inside, so the
rims carry the texture and the middle is calm. Limbs: the up sweeping limbs are longer and
show their smooth grey in two sky gaps that open wider toward their tops (lit left side, an
outline on the shaded right only); the low limbs are thinner, shaded arcs that rise from
the bole under the skirt and droop into its hanging ends, keeping their lit top (so `lint`
counts 44 edge pixels that are not outline, on purpose). The scene spot is unchanged (the
skirt reaches the beets no more than before). Review:
`build/review/v10-shape-beech-before-after-8x.png`, `-scene-before-after-4x.png`,
`-lineup-4x.png`. Left: the crown's middle is a little plain and dark now (the calm inside
went far); the two limb gaps read a little as a pair of eyes at lineup size; the left and
right edges still run near straight down the canvas sides for a stretch; the hanging skirt
tips are blocky; the sprays inside the masses are faint, so the layering reads mostly at
the rims.

**The growable ash, grown stage** ("Next" item 3, structure pass, built 2026-11-30):
`objects/ash.png` (48 by 80, anchor bottom centre of the trunk base (24, 79), a one tile
base, inside note 99's 48 by 80), seeded once by `objects/legacy/ash-seed.py` by the
growable oak's method (wood layer `ash-wood.png`, mass map `ash-mass.png`, crown from
`stamps/ash.list` with new pinnate frond stamps `ash-a`, `ash-b`, `ash-c` read as relative
steps). No ramp appended: the bark is on `stone`, whose warm grey reads as the ash's pale
grey brown and sits a step darker and browner than the beech's `silver` (group `stone,leaf`
already exists). A tall straight bole clear of leaves for its lower 30 px, a fine diamond
net of fissures on its lower part (two wavy lines crossing on the axis, short outer
fissures, no speckle), a small root flare; limbs leave steeply, run out a little and turn up
at their tips (a candelabra), with a side shoot. The crown is seven loose masses at the limb
ends (48 wide and 48 tall, the tree 79 tall), each a small core with thin drooping fronds
radiating from it, so the rims fringe and sky shows between the masses, the limbs showing
in the gaps; the zones sit a step lighter than the beech's. **Not in the scene** (it is
full): `make_target_v10.py` now also writes `style-target/target-v10-trees-4x.png`, a
labelled lineup on the home grass with feet on one line (the old common tree, the growable
oak, the beech, the ash, the landmark oak); the other v10 outputs rebuild unchanged. Review:
`build/review/v10-tree-ash-8x.png` (alone). One fix round: the first try's crown was small
and low beside the beech and its bark close to the beech's pale silver, so two loose masses
went on at the top (the crown is fuller and taller, its lower half still open) and the bark
went down a step. In the lineup it reads as an ash: the tallest bole, an open crown of
separate leaf masses with the upturned limbs between them, a fringed rim, no dome, clumps
or tiers. Weak spots: each mass still has a solid body and reads more as a fringed puff
than as pinnate leaves; the fringe is the outline tone, so the rims read dark and a little
spiky; the green is lighter but not greyer (the `leaf` ramp has no grey olive step; a home
variant shift or a small ramp could give it); the limbs' upturned tips hide inside the masses,
so the candelabra shows mainly in the lower limbs; the diamond net is regular and reads a
little like a lattice at 8x; the root flare is a plain triangle. Shape pass (sub-agent) and
the growth stages left.

**Ash shape pass** (2026-11-30, sub-agent; the PNG and its `-mass` and `-wood` layers
rewritten by a one off copy of the frozen seed, same size and anchor, the stamps and
`ash.list` unchanged): each crown mass is now built of separate pinnate leaves instead of a
solid core with fronds: a few long rachises per mass, arching out and drooping at the tip,
with paired leaflets every 2 px (the upper ones a step lit, the lower ones a step down), drawn
back to front over a small dark core, each front leaf casting a one pixel shade on the
leaves behind it; so the mass is a bunch of leaflet combs with sky and dark depth between
them. The `ash.list` stamps now add only their dark notches (the leaflets carry the lit
steps). Rims: the outline is `L0` only on the shaded lower right, `L1` on the lit upper left,
and a lone leaflet tip keeps a mid green, so the fringe is leaflets, not dark spikes (`lint`
counts 46 edge pixels that are not outline, on purpose). The masses sit about 4 px above
the limb tips, so the upturned candelabra ends of all four side limbs show below them; the
zones went up half a step after the first try came out darker than the beech. Bark: the
cosine net is gone; three walkers climb the lower bole, running diagonally a few rows and
turning at random, so the fissures cross at uneven heights, break off and fade upward, with
a faint lit lip right of each. Root flare: the bole swells only in its last 5 px (concave),
and three humped roots of uneven length (a long left buttress, a shorter right one, a small
lit front root) run on under the ground line, the low rows filled solid so it reads as one
foot. Review: `build/review/v10-shape-ash-before-after-8x.png`, `v10-shape-ash-lineup-4x.png`.
In the lineup it is the airiest crown, the only one with leaflet texture and a visible
candelabra. Left: the crown reads as leafy scatter more than distinct fronds at 8x (the
leaves overlap too much to show single combs); the two low limbs are long bare arcs and look
a little wiry at 4x; the foot is now a rounded mound, a little bell shaped; the green is
still not greyer (no ramp added); the masses' bottom edges are flat in places where the
droop is clipped by the next mass. Limbs fix (2026-11-30, sub-agent): the two low limbs are no longer
single quadratic arcs but kinked polylines (one Chaikin pass, so the elbows stay stiff):
each leaves the trunk almost flat with a thick base (radius 2.3 and 2.1, tapering fast to
0.6, so the base swells into the bole), bends up at an elbow about 12 px out and climbs in
a straight upturned run that ends inside the low mass above it, so the candelabra reads as
an elbow, not a hoop, and no limb hangs bare in the air. A short side shoot off each elbow
carries a small leaf tuft (two small masses added); crown, bark and root flare unchanged. Crown fix (2026-11-30, sub-agent): in the lineup the crown read thin and underfed
beside the oak and beech, so the masses grew (the top and side masses about a tenth, the low
ones and the low tufts by a third), each mass has a slightly larger dark core and three
longer hanging leaves on its underside (so mass bottoms droop in a ragged fringe instead of
ending flat), and two small new masses sit over the middles of the two upper side limbs, so
the lower crown where four limbs meet the bole is calmer (the limbs' bases and the low
elbows still show). The leaf drawing method, bark, limbs and root flare are unchanged. A
first try with larger masses closed into a dome; the fix round pulled them apart again, so
sky shows between the top, the sides and the centre and the limbs show in those gaps.
Review: `build/review/v10-shape-ash-crown-before-after-8x.png`,
`v10-shape-ash-crown-lineup-4x.png` (before above, after below). It now carries about the
beech's weight and still reads open. Left: the side masses now touch the canvas edges, so
the crown has straight vertical sides for about 25 rows (a wider canvas or masses pulled in
a pixel or two); the lower side masses are dark and busy at 8x; frond legibility and the
root flare are still the separate later passes. Silhouette fix (2026-11-30, sub-agent): the
crown no longer reads as a box. The side masses moved in 2 to 4 px (a little larger, so the
weight stays) and the crown is clipped to an irregular, slightly oval envelope whose radius
wobbles with angle and with a per row noise of its own on each side, so the side edges step
in and out, unevenly left vs right, with no straight run of more than about 3 rows, and sit
1 to 3 px off the canvas edges. The top rises in two uneven bumps (a lower left one, a
higher right one) with a dip over the leader, whose mass dropped 2 px and shrank a little,
so limb-u shows through the upper crown again. The two leafy side shoots end 2 px further in
under the pulled in tufts. Leaf drawing, bark and root flare are unchanged. Review:
`build/review/v10-shape-ash-silhouette-before-after-8x.png`,
`v10-shape-ash-silhouette-lineup-4x.png` (before above, after below). Left: the crown is
now about a tenth lighter in leaf pixels than after the crown fix and reads a touch
lighter than the beech; the upper crown is denser than the lower one (fewer sky gaps up
there); the lower side masses are still dark and busy at 8x; frond legibility and the root
flare are still the separate later passes.
Fronds fix (2026-11-30, sub-agent): each mass is now a calm shaded body (steps 2 to 3,
lit upper left, darker lower right, a small dark core) with a few clear pinnate fronds over
it, drawn in whole px runs the way a pixel artist would (a short rise on top fronds, a flat
run outward, a diagonal down, a hanging tip and a terminal leaflet): a lit rachis with
paired leaflets on every second px, the upper ones one px and lit, the lower ones hanging
two px as a fringe under flat runs. Only the fronds facing out of the crown are drawn (the
inner ones merge into the body), each casts a dark one px halo on the body round it, so the
lit comb stands on a darker body, and a frond against the sky keeps its own steps (lit
spine and leaflets at 5, the fringe at 2 or 3, never the grass's own mid green) with no
outline. The bodies grew a little, so leaf pixels rose about 5% (1251 to 1319, now near the
beech) with the silhouette, sky gaps and limbs kept; the lower side masses are calm dark
clumps. Bark and root flare unchanged. Review:
`build/review/v10-shape-ash-fronds-before-after-8x.png`,
`v10-shape-ash-fronds-lineup-4x.png` (before above, after below). At 4x it reads as dark
clumps with lit feathery fronds, the airiest crown in the lineup. Left: at 8x only some
fronds read as single combs, the rest as lit speckle where fronds cross; the rim has lost
most of its dark outline, so the crown edge is soft (feathery, but a little fuzzy against
the grass); the lit steps may be a touch bright on the top masses; the root flare is still
the separate later pass.
Rim fix (2026-11-30, sub-agent): the fronds at the crown rim take the outline again, the
same as the bodies (`L0` on the shaded lower right and underside, `L1` on the lit upper
left), so the edge is a clear dark rim like the other trees'; only a lone frond tip on the
lit or upper side keeps its own step (28 such edge pixels, down from 46). The lit leaflets
no longer sit on every second px: they come in pairs (two on, one off) along the rachis,
mostly at step 5 on a step 4 to 5 rachis, the px between two leaflets keeps the body's value
instead of the dark halo, and the brightest step is kept for the upper left tips of the top
masses, so the lit fronds read as short runs, not a checkerboard of pale speckle. The
fronds reach a touch further past the bodies, so leaf pixels hold (1319 to 1325);
silhouette, sky gaps, limbs, bark and root flare unchanged. Review:
`build/review/v10-shape-ash-rim-before-after-8x.png`, `v10-shape-ash-rim-lineup-4x.png`
(before above, after below). Left: the crown reads a little darker and less lit than
before; at 8x the top left mass still shows a few diagonal crossings where fronds overlap;
the root flare is still the separate later pass.
Roots fix (2026-11-30, sub-agent): the foot read as a plain symmetric bell, a lamp base.
It is now drawn by hand over the generated bole (rows 72 to 79): the bole swells a px over
its last four rows (concave, not a cone), then three roots of uneven size break out: a long
low left buttress with a flat lit top whose round tip noses into the ground 10 px left of
the anchor, a small lit front root and a short steep right root reaching 7 px right. A
shaded hollow runs between each pair and opens into a ground notch at the foot (two rows
deep on the left, one on the right); each root is lit upper left and shaded lower right,
the outline matches the trunk's and a fissure runs down into the left hollow. The foot is
18 px wide (was 16 px of bell) and the anchor and one tile base are unchanged; crown,
limbs and upper trunk unchanged. Review: `build/review/v10-shape-ash-roots-before-after-8x.png`,
`v10-shape-ash-roots-lineup-4x.png` (before above, after below). Left: the right root and
its hollow are small and read mostly at 8x; the foot is hand drawn, so a later change to
the trunk's width or fissures needs the grid redrawn to match.
Review: `build/review/v10-shape-ash-limbs-before-after-8x.png`,
`v10-shape-ash-limbs-lineup-4x.png` (before above, after below). Left: the two tufts are
small and a little flat bottomed at 4x, and the low limbs now run near parallel to the
upper side limbs, so the lower crown reads a little busy where four limbs meet the bole.

**The growable birch, grown stage** ("Next" item 3, structure pass, built 2026-11-30):
`objects/birch.png` (36 by 80, anchor bottom centre of the trunk base (18, 79), a one tile
base, inside note 99's 48 by 80), seeded once by `objects/legacy/birch-seed.py` by the
growable oak's method (wood layer `birch-wood.png`, mass map `birch-mass.png`, crown from
`stamps/birch.list` with new small leaf dab stamps `birch-a`, `birch-b`, `birch-c` read as
relative steps). No ramp appended: the white bark is on `limewash`, whose cream lit steps
and cool lilac grey shade read as birch white (the lit side on `w4` and `w5`, a step under
the objects' top, P5; the palest trunk of the set), and the cottage's material group
already holds `limewash` with `leaf`. A slim main stem leaning a little left with a slimmer
second stem out of its foot; short dark horizontal lenticel dashes on `w1` and `w0` (a row
hash, every two or three rows), dark rough patches at the foot. The crown is the narrowest
of the set (36 wide, the full sprite width, against 46 to 48; 58 tall): a soft oval, widest a little below its
middle, with a fringe of fine branchlets that arch out past the rim and hang, longer on the
skirt, so its lower edge weeps; three small sky gaps beside the limbs; the lightest and
yellowest canopy (zones half a step over the ash's, many lit dabs on `L5` and `L6`). Not in
the scene (it is full): it stands in `target-v10-trees-4x.png` between the ash and the
landmark oak; the other v10 outputs rebuild unchanged. Review:
`build/review/v10-tree-birch-8x.png` (alone). One fix round: the first try's one pixel sky
holes took the outline and read as dark specks, its branchlets fell inside the body and did
not show, and its lenticels were too rare to read; the gaps became three larger ones beside
the limbs (the rest dark pockets), the branchlets now arch out and hang, and the lenticels
are placed by row. In the lineup it reads as a birch: slim, the white trunk with dark dashes
the clearest mark, a light yellow green crown with a weeping skirt, apart from the ash's
grey trunk and separate masses and the beech's dark tiers. Weak spots: the hanging
branchlets take the outline tone, so the skirt is a net of dark loops at 8x (busy, a little
scraggly) rather than fine falling tips; the crown's upper half is a plain lumpy oval, the
weeping shows only below the middle; the trunk is short under the crown (about 25 px clear)
and its white is a small share of the sprite; the dark foot patches are blotches, not
fissured bark; the second stem merges with the main one under the crown; the twig limbs
hardly show. Shape pass (sub-agent) and the growth stages left.

**Birch shape pass** (2026-11-30, sub-agent; the PNG and its `-mass` and `-wood` layers
rewritten by a one off copy of the frozen seed, same size and anchor, the stamps and
`birch.list` unchanged): the crown is no longer one oval with a fringe but ten hanging
sprays at the limb ends, each a small lit cap that widens into a curtain and breaks into
fine strands at its ragged lower edge, every other column, falling near straight down. They
are drawn bottom up, so the upper sprays hang over the lower ones and cast a one pixel shade
on them (a cascade layered down, the weeping now from the top); the low sprays are the
widest, so the outline steps out as it falls, and the top is uneven (the right upper spray
sits higher than the left). A strand lightens toward its tip (`L1` at the root, `L2`, `L3` at
the tip, the grass being near `L4`), with a lone side leaf now and then, so the skirt is fine
falling tips, not dark loops; small sky holes inside the crown became dark pockets. Trunk:
the crown's lower middle is open, so the main stem reads white from the foot up to about
y 23 (the skirt's tips end at y 51, 28 px clear at the sides) and white is 29
percent of the sprite (15 before); the second stem is wider, leans further out and stands
apart from the main one by a sky gap from the foot up into the crown, with its top showing
white in a small gap on the right; a second gap on the left shows a grey white limb, and the
two low limbs show under the sprays (limbs now `w3` and `w4`, not dark twigs). Lenticels are
sparser on the slim upper stem and always leave a white pixel in the row. Foot: vertical
fissures rise from the ground line, wander a pixel, break up and fade (`w0`, `w1`, then `w2`)
into the white, the lowest rows dark. `lint` counts 84 edge pixels that are not outline, on
purpose: 79 strand tips and side leaves, 5 lit limb tops. Review:
`build/review/v10-shape-birch-before-after-8x.png`, `v10-shape-birch-lineup-4x.png`. In the
lineup it reads as a birch: two white stems, the lightest crown, weeping tips all round.
Left: the crown is smaller and sparser than before and looks a little underfed beside the
ash; the big lit caps on the left read as soft puffs more than leaf sprays; the curtain
streaks inside the crown are regular (every other column); the foot is so slim that the
fissures read mainly as a dark base with a few cracks; the upper limb gaps are small and
the left limb shows only faintly at lineup size.

**The Scots pine, grown stage** (note 118, structure pass, built 2026-12-01):
`objects/pine.png` (48 by 80, anchor bottom centre of the trunk base (24, 79), a one tile
base), seeded once by `objects/legacy/pine-seed.py` by the birch's method (wood layer
`pine-wood.png`, mass map `pine-mass.png`, crown from `stamps/pine.list` with needle brush
stamps `pine-a`, `pine-b`, `pine-c` read as relative steps). New ramp `needle` (letter `e`,
entries 191 to 197, with a `home` variant): conifer foliage, a cool blue green apart from the
broadleaf `leaf`, shared with the yew. The bole's foot is grey brown plated `bark` that breaks
up over twelve rows into the thin orange red of `roof` (the fox red stem and limbs), with two
dead stubs; the crown is only the top half, flat uneven pads in three tiers at the ends of
near level limbs, each a lit top over a dark flat underside, the upper pads casting shade on
the lower, sky between the tiers, the top flattened and pushed right (windswept). Two fix
rounds: the first try's pads were thin lenses with a comb of bristles (a bonsai) and its limbs
all outline; the pads became lobed cushions with rare tufts and the limbs thicker; then the
plated foot changed to orange in one hard line and the bole was 3 px inside its outline, so the
blend widened and the bole thickened. Weak spots: at lineup size it is a little slight beside
the oak and birch (thin bole, small pads); the pads are soft cushions with an even speckle;
the thin limbs are mostly outline; the bark change still reads as a band. Shape pass
(sub-agent) and the growth stages left.

**Scots pine shape pass** (2026-12-01, sub-agent; the PNG and its `-mass` and `-wood` layers
rewritten by a one off copy of the frozen seed, same size and anchor, the stamps and
`pine.list` unchanged but no longer used by the copy): the bole is sturdier (about 9 px, a wider
root flare); the crown is six pads and one behind the leader, each about 10 px tall and of
varied size, the top plate streaming right from x 12 to 45, left and right pads at different
heights so sky shows between the tiers. Each pad is built of tufts: a flat top cut by notches
into 2 to 5 px tufts lit on `e5` and `e6`, a cleft on each tuft's shaded side, a flat dark
underside (two rows of `e1` and `e2` over the outline), and outer ends that taper and break off
into a separate brush tuft on a twig; the even speckle is gone. Limbs are kinked polylines
about 4 px wide, so the orange red shows, and the leader shows between the top plate and the
middle right pad. Bark: grey plates 3 px wide and 4 to 7 px tall with wandering fissures and lit
lips turn orange one by one at random heights, rising about 8 px higher on the shaded right;
two dead stubs kept. `lint`: no edge pixel off the outline. Review:
`build/review/v10-shape-pine-before-after-8x.png`, `v10-shape-pine-lineup-4x.png`. Left: the
crown is lighter than the oak's at 4x; the gaps between the tiers are thin on the left, where
the top left back pad nearly bridges to the middle tier; the 2 px tufts on the top edges are a
little regular (crenellations, little ears); `e4` is only 4 percent, so the light tops step
abruptly to the mid; the far left of the bark change still reads a little as a line.

**The yew, grown stage** (note 118, structure pass, built 2026-12-01): `objects/yew.png`
(48 by 64, anchor bottom centre of the trunk base (24, 63), a one tile base, the squattest of
the set), seeded once by `objects/legacy/yew-seed.py` (wood layer `yew-wood.png`, mass map
`yew-mass.png`, crown from `stamps/yew.list` with flat spray stamps `yew-a`, `yew-b`, `yew-c`
read as relative steps). A short thick fluted bole of fused stems in dark `bark` with wine red
flakes (`roof` 1 and 2); a broad dense dome of lobes, the darkest crown of the set (`needle`
1 to 3, lit spray tips on 4), a skirt that sweeps down low at the sides and a narrow dark arch
over the bole; seven single red arils (`cloth` 4) on the lit side. Material group
`bark,roof,needle,cloth`. Two fix rounds: the first try read as a teal oak (too light, a long
bare trunk, the arils as dashes); the crown went a step darker, the skirt down to y 52, the
arch narrower and the arils single pixels; then the skirt hung loose under a sky line, and
joining lobes went in. Weak spots: the crown is an even speckle with no spray structure; the
silhouette is a near regular rounded box; two small sky notches where the skirt meets the
crown; the arils are always on (a season question for later). Shape pass (sub-agent) and the
growth stages left.

**Yew shape pass** (2026-12-01, sub-agent; the PNG and its `-mass` and `-wood` layers
rewritten by a one off copy of the frozen seed, same size and anchor, the stamps and
`yew.list` unchanged): the stamp speckle became flat drooping sprays in staggered rows, a
shingled rhythm down the dome, each spray a lit top edge (`e4`, a little `e5` upper left, `e3`
on the shaded right) over a dark underside, each lower row in front, deep `e1` and `e0` pockets
between them. The silhouette is a lopsided dome, higher on the left with a lower flatter right
shoulder, the sides stepping in between spray ends, a ragged hem of hanging tips, the skirt to
about y 52 to 55; the sky notches are filled. Bole about 12 px wide: four rounded flutes, two
deep seams between the fused stems, a buttress larger on the left, the red flakes four vertical
peeled strips, deep shade under the arch. Seven single arils. `lint`: no edge pixel off the
outline. Review: `build/review/v10-shape-yew-before-after-8x.png`, `v10-shape-yew-lineup-4x.png`.
In the lineup it is clearly the darkest and densest tree, apart from the oak and the pine. Left:
it lost the structure pass's broad low dome: the crown is about 44 wide by 53 tall and reads a
little like a haystack; the right hem trails down as a dark `e0` drip; the scale rhythm is even
and the sprays alike in size; the arch's inner edges are plain diagonals; the flutes are fairly
straight stripes; `yew-mass.png` now holds the finished shading, not coarse zones.

**The gateway arch** ("Next" item 3, structure pass, built 2026-11-30): `objects/arch.png`
(40 by 48, anchor bottom centre (20, 47)) and `objects/arch-block.png` (12 by 8, anchor
(6, 7), the fallen voussoir, flat), seeded once by `objects/legacy/arch-seed.py`, on the
existing `stone`, `leaf` and `meadow` ramps. Dressed masonry, not drystone: two piers of big
squared blocks in courses, a round ring of wedge voussoirs with radial joints and a keystone
standing a row proud (a worn cup mark), a worn spiral on the left pier's long block (P8). The
left pier runs on above the ring as a broken stub with a jagged top (the tall side); the right
side broke off at the haunch in a jagged slope down to the right pier; ivy climbs the left
pier and trails over the ring with a strand hanging into the opening, moss on the broken tops
and in the foot joints, grass tufts at both feet. The opening is 18 px wide with 34 px under
the crown. One sprite sorted by its feet (no split: drawn face on with no depth, the feet sort
is right on both sides, an always on top span would cover a figure in front; the README has
the rule). In the scene the opening stands over the diagonal path at cell (10, 7), where the
path leaves the farm for the pond, the block in the grass to its right. Review:
`build/review/v10-arch-8x.png` (alone with the block), `v10-arch-scene-4x.png`,
`v10-arch-villager-8x.png` (the villager a few rows behind, then in front). It reads as an old
broken gateway on a path, not a live doorway, a horseshoe or a tombstone. Weak spots: the
opening is tight (a person nearly fills it, about the owner's 2 by 3 tiles); the voussoir
joints are faint and the ring reads as a smooth band at 1x; the left stub and ring meet in a
plain notch; the ivy is a column of dots rather than trailing growth; the spiral and cup mark
are too small to read at 1x; the fallen block is close to the rocks in tone. All for a shape
pass (sub-agent).

**Arch shape pass** (2026-12-03, sub-agent, note 119 step 12.7; `objects/arch.png` and
`arch-block.png` rewritten by a one-off copy of the seed, `objects/legacy/arch-shape-pass.py`,
same sizes, anchors and ramps; the arch stays off the farm, shape only, not in the export
lists). Opening: 21 px wide (piers 10 px, ring radii 10.5 and 17.5), 36 px under the crown,
so a 16 by 32 figure no longer fills it. Joints: each radial joint is a dark line with a
shadow step on one side and a lit edge on the other, the ring's back has a two row lit band.
Join: the left stub steps down in four stairs to the ring (a broken join, not a notch).
Ivy: a stem up the pier's inner edge and along the ring's back with leaf clusters on
alternate sides, a long strand and a short one hang into the opening. Spiral: 7 by 5 square
spiral on a taller long block (clear of the ivy); the cup mark is a 2 by 2 pit with a lit
lip. Block: dressed faces (lit margin, shaded flank, chiselled joint) and a moss top. Review:
`build/review/v10-arch-shape-8x.png` (before and after) and `v10-arch-shape-1x2x.png`. Left:
the right haunch is thin where it broke off, the strands read as leaf blobs at 1x, the cup
mark is still tiny, and the leaf-level hand pass is open.

**The grass** ("Next" item 4, shape pass, built 2026-11-30): the grass swatch
(`terrain/grass-spring-swatch.png`) reseeded once by `terrain/legacy/grass-tuft-seed.py`:
soft tufts in loose groups of 2 to 4, each a ragged ellipse 7 to 11 px wide with a lit dome
on its sunny top left (broken into upright strokes at the edge), a broken cool contact
shadow under its bottom right and the lit blade tips clustered on the sunny rim (one U6, so
I6 in the scene, the golden top), with calm open patches between the groups. Seamless:
`px wrap` worst ratio 0.63 (each tuft inside one 16 px window; compose moves the `full`
windows off the grid). Wildflowers: one core ramp appended, `bloom` (letter `y`, entries 182
to 184, buttercup yellow; no existing step fitted, `hair` 5 is ochre and the old pot gold is
land); six clump stamps `stamps/flowers-*.png` (daisies on `linen` with a `y1` eye,
buttercups on `bloom`, one mixed, a rare pink on `cloth`, 2 to 5 flowers each with a meadow
stem shade). They are placed by hash as a decor layer, not in the pieces: the rules' new
`decor` block (one clump at most per 28 px square, kept at chance 0.6, anywhere in the
square, only 5 px or more inside the grass), drawn by `px dualgrid` after the ground, so
preview and scene share it and the game's painter can draw the same pixels. In the scene
that is 26 clumps on 153 grass cells, about one per six tiles (some under objects). Review: `build/review/v10-grass-open-8x-v9-vs-v10.png`,
`v10-grass-field-4x-v9-vs-v10.png`. At 3x and 4x the open grass reads as a tufted meadow
in warm light, the light gathered in tufts instead of an even speckle, and no lattice shows;
the flowers read as small white and yellow clumps, sparse, not confetti. Weak spots: at 8x
some lit domes end in short horizontal bars and the tufts read more as soft mottling than
as grass; the swatch has 12 tuft groups in 64 px, so a large open field may show its
repeat; the edge pieces keep version 9's evenly spread `tip-a` lit tips; cast shadows do not
darken the flowers (the lip table steps land ramps only); the yellow is the brightest
accent in the field, a touch loud next to the olive grass; no blue flower yet.

**The standing stone** ("Next" item 5, shape pass, built 2026-11-30):
`objects/standing-stone.png` (16 by 32, anchor bottom centre (8, 31), same spot) redrawn
through px. The cup and ring mark is gone (it read like an eye); in its place a small offset
spiral, 6 px across, in the upper left of the face: a groove on `K1` with a lit `K4` lower
lip, about one and a quarter turns with an open inner end, its outer turn's lower left half
under a lichen patch. The silhouette leans a little to the right with a sheared, broken top
(a lit top plane falling to the left, a break line under it), a waist dent on the left and a
notch on the right, a wider foot. Three flaked facets with a lit edge and a shadow under it
(top right under the break, a ledge over the right notch, a chip low on the face). Lichen in
three soft patches on the light `meadow` steps (`I5` to `I7`, pale yellow green; the
`stone,leaf,meadow` group covers it): over the spiral, on the top plane, low on the lit
left. Moss (`L1` to `L3`) on the shaded right edge and round the foot; grass tufts (`I2` to
`I5`) in three clumps over the foot. Review: `build/review/v10-stone-8x-v9-vs-v10.png`,
`v10-stone-4x.png`, `v10-stone-scene-4x-v9-vs-v10.png`, `v10-stone-scene-8x.png`. One fix
round: the first try's flake scar sat level with the spiral and the pair hinted at a face, so
it moved up under the top break. It reads as an old weathered stone with a worn carving, not
an eye, a face, a gravestone or a tooth. Weak spots: at 1x the spiral is a small grey swirl,
legible only as "something carved"; the lichen's light steps are the grass's light tips, so
the foot patch and the tufts merge a little; the facets are short straight lines; 18 edge
pixels (tufts and lichen on the rim) are off step 0 on purpose.

## Next (version 10 and on)

1. **The cottage:** a new house in the direction: limewashed cob walls, a thatch roof, a deep
   set door and small windows (owner answers above). Structure and shape passes built in
   version 10.
2. **Boundaries:** a drystone wall and a hedgerow beside or instead of the fence (structure
   and shape passes built in version 10; corner pieces left).
3. **Age:** a landmark oak (scenery), the growable oak, beech, ash and birch, and a mossy
   gateway arch. The landmark oak's and the arch's structure passes are built in version 10
   (shape passes left); of the growable trees the oak's grown stage is built (structure
   pass), and so are the beech's (structure pass, the `silver` bark ramp), the ash's
   (structure pass, on `stone`; a labelled tree lineup, `target-v10-trees-4x.png`) and the
   birch's (structure pass, white bark on `limewash`): all four grown stages are built. Shape
   passes built for the landmark oak, the growable oak, the beech and the ash (the ash with
   six follow up fixes: limbs, crown fullness, silhouette, fronds, rim, roots) and the
   birch (hanging sprays, two white stems). Ring 1's tree set (note 118) adds the Scots pine
   and the yew (structure and shape passes built 2026-12-01, the `needle` ramp). Left: the
   arch's shape pass, the growth stages
   (seed, sprout, sapling, bush), and a greyer ash green (needs a ramp or a `home` variant shift, an owner call).
4. **The grass:** a shape pass on the swatch for clumps and sparse wildflower clumps in the
   `home` light. Built in version 10 (tufts, the `bloom` ramp, flower clumps by the rules'
   `decor` hash); left: the edge pieces' tips, flowers under cast shadows, a second swatch
   or more tuft groups for large fields.
5. **Shape pass** (sub-agent) on the standing stone: an offset spiral for the cup and ring.
   Built in version 10 (spiral under lichen, leaning broken top, facets, tufts at the foot).
6. **Fences:** a wattle hurdle beside the split rail.
7. **The game:** the note 115 loader must pick a sheet's palette variant by region; nothing
   in `src/` reads the palette yet.
