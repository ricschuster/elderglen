# 86 Interior layouts: templates from Stardew's rooms (draft)

Status: **done, every plan owner checked 2026-11-11: the general store pilot (round 2, irregular footprint), batches 1 to 3, and batch 4 (tower, Outpost and its rooms, forge, elf's house, the inn redrawn, the fisher's hut and loft)** (note 81 decision 6).
Nothing here is built. This is step 4 of the layout track
(`docs/handoffs/PRIORITIES.md`, note 81): interior layouts, with a Tiled draft of a
pilot first. The pilot is the general store, plus two more templates (the one-room
hut and the inn). All tile numbers are placeholders, tuned in play. Per ADR 0002 the
rooms follow the idea of Stardew's interiors (a shop and a home in one building, a
counter near the door, rooms off a short passage), not their art, names or exact
plans. Nothing is copied 1:1: every room below differs in shape, size and furniture.

## Why

Fourteen interiors are built as bare shells, 14 by 10 tiles or smaller, with only
`ground`, `collision` and `markers` (note 58, note 77 "Interiors built"). Note 58
settled which buildings are walked into and that three shared shells (shop-and-home,
burrow, one-room hut) carry most of the work. It did not say what is inside a shell.
Step 11 (note 85) drew the farmhouse. This note draws the rest, from the owner's
saved Stardew interior images, so the building art pass later has a plan to follow.

## What was studied (owner's saved images, 2026-11-11)

Thirteen interior images in `docs/reference/stardew/` (gitignored, reference only).
Each is a whole building, rooms and corridors in one picture. Sizes are outer, with
the walls, in 16 px tiles, and are my estimates: the images are at different scales,
and I found each scale from a known object (a bed is 2 tiles wide, a door is 1 by 2,
floor and shelf cells are 1 tile). Treat each size as about right, give or take a
tile. The scale column says how sure the scale is.

| Interior | Image size (px) | Scale | Tiles (w by h) | Scale sure? | Used for |
| --- | --- | --- | --- | --- | --- |
| Pierre's General Store | 658 by 490 | 1x | 41 by 31 | yes (door) | general store |
| Saloon | 722 by 394 | 1x | 45 by 25 | yes (bed) | inn and kitchen |
| Carpenter's Shop | 498 by 394 | 1x | 31 by 25 | yes (bed) | sawmill and carpenter |
| Marnie's Ranch | 530 by 314 | 1x | 33 by 20 | yes (bed) | farmstead keeper |
| JojaMart | 460 by 471 | 1x | 29 by 29 | likely | crowd flow in a big shop |
| Blacksmith | 480 by 640 | 2x | 15 by 20 | yes (bed) | smithy and mender, forge hut |
| Wizard's Tower | 416 by 788 | 2x | 13 by 25 | likely | hermit's tower |
| Adventurer's Guild | 420 by 628 | 2x | 13 by 20 | likely | Outpost post room |
| Harvey's Clinic, ground | 1104 by 939 | 3x | 23 by 20 | yes (floor) | healer |
| Harvey's Clinic, upstairs | 1001 by 546 | about 2.5x | about 25 by 14 | no | the home above a shop |
| Museum (library) | 1146 by 908 | 3x | 24 by 19 | yes (shelf grid) | library |
| Fish Shop | 534 by 462 | 3x | 11 by 10 | yes (door) | delta fisher |
| Sebastian's Room | 582 by 576 | 3x | 12 by 12 | yes (door) | burrows |
| Community Center, restored | 2144 by 914 | about 2x | about 67 by 29 | no | the hall (note 40, done) |

## What Stardew shows

The patterns, found in at least three images each:

1. **A shop and its home are one building.** The public room is the front, with the
   door. The household rooms sit behind or beside it, joined by a short passage.
   Pierre's, the Carpenter's, Marnie's and the Saloon all do this. The Clinic has the
   patient wing and the doctor's flat upstairs.
2. **The public room is the biggest and is nearest the door.** Pierre's shop room is
   17 wide by about 18 deep, the Carpenter's workshop about 14 by 11. The household
   rooms are 9 to 16 wide and 9 to 12 deep.
3. **Every door has a notch about 2 tiles wide.** The notch is a stub in the bottom
   wall, about 2 deep, with the real door at its end. I found it in Pierre's (2 wide),
   the Fish Shop (about 2), the Guild (about 2), the Clinic (about 2), and the
   farmhouse in note 85. The outside door on the exterior art is 1 tile. So the entry
   is always 2 wide, which fits the multiplayer rule (note 81 decision 12).
4. **The counter stands in the room, not on the wall.** Pierre's counter is 6 wide and
   stands a row off the back wall, with the keeper on the wall side and the player on
   the door side. The Fish Shop counter is the room's centre piece. Stock shelves
   stand between the counter and the door, so the player walks past the goods.
5. **Rooms are joined by passages 2 or more tiles wide, 1 to 3 deep.** The Carpenter's
   corridor and Marnie's passages are 2 wide. The Clinic's are 2 to 3. None is 1 wide.
6. **The wall is 2 to 3 rows at the top, 1 on the other sides.** Windows and wall
   pictures sit in the top wall. The back row of the floor holds shelves, a stove,
   a bed head or a hearth.
7. **Homes are a bed, a table, a kitchen strip and a rug.** Sebastian's room (12 by 12)
   and the Fish Shop (11 by 10) show the smallest useful home: one bed, one table, a
   stove or shelf and one rug.
8. **Crowd rooms are open floor with furniture on the edges.** The Saloon tap room has
   the bar on the back wall, a hearth, and tables with seats spread on open floor.
   JojaMart is the extreme: 2 wide aisles between shelf blocks, nothing narrower.
9. **Shapes are irregular.** Rooms are different widths and heights, they sit at
   different offsets, and the building outline is stepped, not a rectangle.

## What we change

1. **The home sits behind the shop, as in Stardew (owner, 2026-11-11).** The shop is
   at the front with the door; the household's rooms are behind it, off a living
   area. I first drew shop and home side by side to fit one 30 by 17 screen, and the
   owner chose Stardew's layout instead. The general store is 31 by 31 and scrolls
   both ways. Other buildings have their own layouts (owner), so each building keeps
   its own plan and this is not a rule for all of them. Only the hall and the
   buildings taller than 17 scroll.
2. **Irregular footprints (owner, 2026-11-11: "don't make it a square").** A building
   is a set of rooms of different sizes at different offsets, joined by passages 2
   wide, with a stepped outline and void between the wings. The drafts are made from
   the floor shape: every void tile next to a floor tile becomes wall, with 2 rows
   along a top edge. The contract still holds (every floor tile reachable, doors and
   marks on floor). Rooms may share no wall at all, so a corner of the building can
   be a courtyard or empty void; the art pass decides what fills it.
3. **2 wide entry notch everywhere (owner accepted, 2026-11-11, SC-145).** Note 81 decision 5 says a
   door is 1 tile wide and 2 for barns and the hall. Stardew's notch is 2 in every
   interior I measured, and decision 12 asks for crowd doors 2 wide. This note uses
   2 wide for every interior, huts included, so one player in the doorway never shuts
   a hut. The exterior door on the map stays 1 tile. Note 81
   decision 5 now says interior entry 2 wide.
   **Superseded 2026-11-12 (owner, after play):** the door exit is 1 tile inside and
   outside, with one arrival tile in front of it; the vestibule before it stays 2 wide.
   Walking onto the door leaves. Note 81 decision 5 is updated to match.
4. **Counters reachable from more than one tile** (decision 12): at least two player
   tiles in front of a counter and the keeper's tile reachable from two sides.
5. **8 players can pass.** Every public aisle is 2 wide, except the produce wall's
   1 wide strip, which is never the only way through.
6. **Our household.** The general store holds three people (the store keeper, her
   partner, their child), so it has a double bed and a child's bed. The inn holds the
   innkeeper's pair and eight guest beds. Stardew's households differ.
7. **Marks match note 80's spots.** `store/counter` (serve and stock) and
   `store/home` (cook, sit, bed) are named marks, so the routes find them.

## The pilot: the general store

Draft: `docs/design/drafts/interiors-draft/general-store.tmj`, with the picture
`general-store-preview.png` and the plan `general-store.txt`. The plan is 31 wide by
31 tall, including the walls and the door notch, with an irregular outline. The owner
asked for a store area, a living area, a kitchen and two bedrooms, and for a layout
that is not a square (2026-11-11). Coordinates below are the plan's tile columns and
rows, counted from 0 at the top left. Round 1 drew it as one rectangle in three bands,
and the owner asked for something more creative.

```text
             #######           
            #########          
            #B..TT..#          
            #B......#          
   ######   #.......#          
  ########  #.....XX#   ###### 
  #SS.BB.####.....XX###########
  #...BB.######GG#######.KKKKK#
  #......#........HHH..#......#
  #......G.............#......#
  #.rrr..G..QQQQ..........TTT.#
  #.rrr..#.rrrrrr..TTT....TTT.#
  #......#.........TTT.#......#
  #############..##############
   ############..##            
  #############..###           
  #.SSSSSS.SSS.....#           
  #................#           
  #.CCCCCC.........#           
  #................####        
  #X...............#####       
  #X................LL.#       
  #X...SSSSSS..........#       
  #X...SSSSSS..........#       
  #X.................TT#       
  #......rrrr....XX....#       
  #......rrrr....XX....#       
  #######..#############       
        #..#                   
        #DD#                   
        ####                   
```

Key: `#` wall, `.` floor, `r` rug (walkable), `D` door, `G` gated door (a bedroom
door, open from 2 hearts), `C` counter, `S` shelf, `B` bed, `T` table, `K` kitchen,
`X` crate or bin, `W` workstation, `H` hearth, `Q` seat, `L` display or tank. A blank
is void. Fixtures block movement. Marks are points on `markers`.

- **The shape.** A big shop in the south-west with a display bay stepping out of its
  east side, a narrow passage going north from the shop's top edge, and the home
  spread above it: the living area at the middle, the parents' bedroom stepping out to
  the west, the child's room standing up to the north, and the kitchen as a wing to the
  east. No two rooms have the same width or the same top edge.
- **Shop (x 3 to 18, y 16 to 26) and its bay (x 19 to 22, y 21 to 26).** The counter is
  6 wide at x 4 to 9, y 18, one row off the keeper's aisle (y 17). The player serves
  from (6, 19) and (7, 19), with four more floor tiles along the front, so the counter
  has six player tiles and the keeper tile (6, 17) is open from both sides. Stock
  shelves on the back wall (x 4 to 9 and x 11 to 13, y 16), a shelf island 6 wide
  (x 7 to 12, y 22 to 23) and a produce wall (x 3, y 20 to 24) put the goods between
  the door and the counter. The bay holds a display (x 20 to 21, y 21) and a table
  (x 21 to 22, y 24) for the season's goods, and crates (x 17 to 18, y 25 to 26). Every
  aisle is 2 wide.
- **The passage to the home** (x 15 to 16, y 13 to 15) is 2 wide and 3 deep, from the
  shop's top edge to the living area (owner: a 2 wide opening is fine for the general
  store).
- **Living area (x 10 to 22, y 8 to 12).** A hearth on the back wall (x 18 to 20), a sofa
  (x 12 to 15, y 10), a rug and a dining table (x 19 to 21, y 11 to 12). It is the hub:
  the passage comes in at its bottom, the parents' bedroom on its west side, the
  child's room on its north side and the kitchen on its east side.
- **Parents' bedroom (x 3 to 8, y 6 to 12).** A double bed (x 6 to 7, y 6 to 7), a
  dresser and a rug. It sticks out west of the living area, with a gated door at
  x 9, y 9 to 10.
- **Child's bedroom (x 13 to 19, y 2 to 6).** A bed (x 13, y 2 to 3), a desk and a toy
  crate. It stands north of the living area with a gated door at x 15 to 16, y 7.
- **Kitchen (x 24 to 29, y 7 to 12).** A kitchen strip along the back wall (x 25 to 29)
  and a table (x 26 to 28, y 10 to 11), open from the living area through a gap at
  x 23, y 10 to 11.
- **What the player may enter.** The shop, the living area and the kitchen are open
  while the door is open (to 21:00, note 79). The two bedrooms have gated doors (`G`),
  shut until 2 hearts with that person (owner, 2026-11-11, and note 61 decision 6:
  "a person's door", as in Stardew). A check on the draft with the gates shut leaves
  only the two bedrooms unreachable.
- **The door notch.** Floor at x 9 to 10 through the bottom wall and one row below,
  doors at y 29, entry marks at y 28, so the entry is 2 wide. The built door is one
  tile at x 9 (owner call 2026-11-12, after play); x 10 at y 29 is wall.
- **Marks.** `entry` and `door` (2 each), `service-shop` (2), `spot-counter-serve`,
  `spot-counter-stock`, `spot-home-cook`, `spot-home-sit`, `bed-parents` (since split into one mark per partner, see Open), `bed-child`,
  `door-gated-parents`, `door-gated-child` and `door-kitchen`. A check on the draft
  confirms every floor tile and every mark is reachable from the entry. The test that
  does this is a build task (below).
- **What differs from Stardew's Pierre's:** the counter 6 wide with no cash-register
  nook; the home has two bedrooms, a living area and a kitchen, with no exercise hall,
  sun room or shrine; the shop sits at the south-west with a bay, not in a plain
  rectangle; the bedroom gate is our hearts rule.

## Template 2: the fisher's hut and loft

Drafts: `hut-fisher` and `hut-fisher-loft` (`.tmj`, `-preview.png`, `.txt`). Redrawn
2026-11-11 with the generator (`plans.py`). Owner: put a ladder in, as Stardew's Fish
Shop does, going up to the bedroom. The saved Fish Shop image shows the ladder on the
back wall at the left (the bedroom is the owner's word, from memory, not checked). So the
hut is the shop and living room (12 by 13), and the bedroom is a second small map, the
loft (11 by 11), reached by the ladder.

```text
 ##########
############
#GGSS.LLKK.#
#..........#
#.CCCC.....#
#..........#
#..rrrr.TT.#
#X.rrrr.TTX#
#X........X#
#####..#####
    #..#
    #DD#
    ####
```

```text
 #########
###########
#BB.SS..TT#
#BB.....TT#
#..rrrr...#
#..rrrr.XX#
#.........#
####..#####
   #..#
   #DD#
   ####
```

The ladder is 2 tiles wide (the 2 wide rule, note 81 decision 5) and is a gated door
like every bedroom door (2 hearts, note 61 decision 6): the `G` tiles on the back wall. The
loft's own entry is the ladder foot (2 wide, marks `entry-1` and `entry-2`). The loft's way
down, its `door` exit, is 1 tile like every interior door (owner call 2026-11-12, after
play); the hut's ladder up is not a `door` exit and stays 2 wide. The shop has
tool shelves, a fish tank and a stove on the back wall, a 4 wide counter with 4 player
tiles in front and keeper tiles on both sides, a rug, a table and nets and crates. The loft
has the bed, a shelf, a table at the round window and a sea chest. The hut is bigger than
Stardew's Fish Shop (11 by 10) so the counter and the table have clear aisles. The forge, the elf's
house, the tower and the Outpost have their own plans (batch 4).

## Template 3: the inn and kitchen

**Superseded 2026-11-11 by the inn redrawn with its home (batch 4 below, 44 by 32).** The
first draft is kept here for the history of the tap room's shape. Plan, 30 by 16:

```text
##############################
##############################
#..SSSSSSSSS..HH..#..KKKKKK..#
#............................#
#..CCCCCCCCC..........TTT....#
#..QQQQQQQ........#...TTT..BB#
#.................#........BB#
#.................############
#.QTTQ..QTTQ..QTTQ#..BB..BB..#
#....................BB..BB..#
#............................#
#.QTTQ..QTTQ......#..BB..BB..#
#.................#..BB..BB..#
########..####################
       #..#                   
       #DD#                   
```

The shape: the tap room (x 1 to 17) with a 9 wide bar along the back, 7 stools, a
hearth, and five tables with seats on open floor. The two service tiles at the bar's
right end and the keeper's aisle behind the bar are reachable from two sides. The
kitchen and the innkeeper's room (y 2 to 6) are east, through a 2 row gap behind the
bar. Below them, the guest room (y 8 to 12) holds the four pairs of guest beds that
note 77 asks for, with a 2 wide corridor down its west side, through a 2 row gap
from the tap room. The inn just fits the 30 by 17 view (30 by 16), so nothing scrolls. Its tap room fits the 8 player rule with every aisle 2 wide, like
the Saloon's open floor.

## Owner answers and plan batch 1 (2026-11-11)

Owner answers before drawing:

1. **All six Hearthwell shops get a full home** behind the shop (living area, kitchen,
   bedrooms): sawmill, healer, smithy, hatter, library and the inn. Stardew has no home
   in the museum (from memory, not checked), so the library's is our own choice.
2. **Stardew sized, scrolling allowed** (sawmill about 31 by 25, healer about 23 by 20,
   library about 24 by 19, smithy about 15 by 20). This replaces the small sizes in the
   table below.
3. **Public rooms as Stardew:** a sawmill workshop, a clinic ward, one big library hall.
   The smithy and the hatter are one shop room each, with the forge in the smithy's shop.
4. **Burrows:** a bedroom for each person who needs one, plus a living room, a kitchen
   and a pantry, so several rooms each, not one.
5. **Bedrooms:** one per person, couples share (Stardew). Hatter siblings and the young
   adults get one each. Every bedroom is gated at 2 hearts.
6. **Huts:** the hermit's tower and the Outpost post room get their own layouts (tall,
   as Stardew's tower and guild); the forge hut and the elf's house stay huts, each a
   different shape.
7. **Order:** rounds of three, checked each time. Batch 1 below. Batch 2 is the library,
   the hatter and the farmstead keeper, batch 3 the three burrows, batch 4 (drawn) the tower, Outpost, forge, elf's house and
   the inn redrawn.

The drafts come from `docs/design/drafts/interiors-draft/gen.py` (plans in `plans.py`):
rooms and passages as rectangles, walls made from the floor shape, and checks that every
floor tile and mark is reachable from the entry with the gates shut and then open, and
that each counter has player tiles in front. Run `python3 gen.py` there (needs Pillow).

### Sawmill and carpenter (31 by 27)

Tilda, Rufus and Wren live here. The shop (3 to 14, 14 to 21) has a 5 wide counter and
the door notch; a workshop (16 to 28, 13 to 22) steps out to the east, by the mill wheel,
with the saw bench, a planer and a log stack, through a 2 row opening. A passage north
leads to the living area, with the parents' bedroom to the west and Wren's room north,
both gated, and the kitchen to the east with its own pantry.

```text
          ######
         ########
         #BB..TT#
         #BB....#
 ######  #......#  #######
######## #....XX# ############
#.BB.SS###....XX###KKKKKKK#####
#.BB...#####GG#####.......#SSS#
#......#.......HHH#.......#..S#
#......G..........#..TTT.....S#
#..rrr.G.QQQQ........TTT.....S#
#..rrr.#...rrrr...........#X..#
#......#...rrrr...#.......#####
##########..###################
   #######..#####SSSSSSSSSSSS.#
   #SSSSSS......#.............#
   #............#...WWWW....XX#
   #..CCCCC.....#...WWWW....XX#
   #.........LL.............XX#
   #Xrrrrr............rrr...XX#
   #XrrrrrSSSS..#.....rrr.WW..#
   #X.....SSSSXX#..TTT....WW..#
   #..........XX#..TTT........#
   ####..########.............#
      #..#      ###############
      #DD#
      ####
```

### Healer's clinic and flat (22 by 23)

Aurelle lives here alone. The waiting room has a 4 wide counter. A ward with four beds in
pairs, with a screen between each pair, opens to its east. A short passage goes north to
the flat: living area, kitchen with a herb pantry, and the gated bedroom to the north-east.

```text
 ####### ###
#############
#KKKKKKK#SSS#######
#..........S########
#TT........S.BB..SS#
#TT.....#..S.BB....#
####..######...rrr.#
 #...HHH...G...rrr.#
 #.........G.......#
 #.QQQQ....##########
 #..rrrr...###########
 #..rrrr...#SSSSSSSSS#
########..##.BB.S.BB.#
#.SSSSSS...#.BB.S.BB.#
#..........#.........#
#..CCCC..L.....rrr...#
#........L.....rrr...#
#...rrrr...#.BB.S.BB.#
#.QQ....QQ.#.BB.S.BB.#
#####..###############
    #..#
    #DD#
    ####
```

### Smithy and mender (21 by 26)

Bramwell lives here alone. A tall plan: the shop room at the front with a 5 wide counter
and ore bins, and the forge wing stepping east (furnace on the back wall, anvil,
grindstone, coal). The home runs north through a passage: living area, a kitchen with a
pantry to its west, and the gated bedroom to the east.

```text
 ### ######
############ #######
#SSS#KKKKKK##########
#..........##.BB..SS#
#.....TTT..##.BB....#
#XX.#......##.......#
#######..####.......#
   #.....HHH#..rrrr.#
   #........G..rrrr.#
   #.QQQ....G..rrrr.#
   #..rrrr..#.......#
   #..rrrr..#########
   #........#########
   ####..#####..HHH.#
   ####..#####......#
   #SSS..SS........X#
   #.......XXX..WW.X#
   #.CCCCC.........X#
   #...........WWrrX#
   #Xrrrrr..LL...rr.#
   #Xrrrrr..LL#######
   #X.........#
   ####..######
      #..#
      #DD#
      ####
```

Checks (all pass): every floor tile and mark reachable with the gates open; with the
gates shut only the bedrooms are unreachable (60 tiles at the sawmill, 31 at the
healer's, 52 at the smithy); each counter has 4 or 5
player tiles and the same number of keeper tiles. The 1 wide spots (for example the
shop's back strip, the pantry's corner) are dead ends beside fixtures, never the only
way through.

## Plan batch 2: library, hatter, farmstead keeper (2026-11-11)

Drawn from the same answers as batch 1. Each has its own shape.

### Library and librarian's flat (35 by 30)

Dunmar lives here alone. The reading hall (4 to 23, 10 to 21) has shelf blocks with 2
wide aisles, a 5 wide counter near the door, a reading table with seats and a display
case. A reading nook with armchairs steps out to the west. A passage north from the
hall's top edge leads to the flat: living area, a kitchen to its west with a pantry
above it, and the gated bedroom to the east.

```text
       #####
      #######
      #SSSSS#
      #.....#
      #XX...##              ######
      ###..#### ###################
      #KK..KKK##############.BB.SS#
      #.......##....HHH....#.BB...#
      #..TTT...............G......#
      #..TTT.....QQQQ......G..rrr.#
      #.......##..rrrrr....#..rrr.#
      ##########..rrrrr....#......#
      #############..##############
     ##############..######
 #####SSSSSSSSSSSSS..SSSSS#
######....................#
#QQ..#....................#
#....#..SSSSSS....SSSSSS..#
#S......SSSSSS....SSSSSS..#
#Srrr.....................#
#Srrr#........rrrr......LL#
#S...#..SSSS..rrrr......LL#
######..SSSS..rrrrCCCCC...#
     #........rrrr........#
     #.QTTTTQ.............#
     #.QTTTTQ.............#
     #########..###########
             #..#
             #DD#
             ####
```

### Hatter's shop and home (27 by 27)

Cordelia and her sibling Barnaby live here. The shop room has a 4 wide counter, hat
stands and a table, and a bay on its west side holds the sewing table. The home runs
north: a living area with a gated bedroom on each side (Cordelia west, Barnaby east),
and a kitchen above with a pantry.

```text
          ######## #####
         ################
         #KKKKKKKK#SSSSS#
         #..............#
         #....TTT.....XX#
 ######  #....TTT.#...XX##
############..#############
#.BB.SS#####..######TT..BB#
#.BB...#.....HHH...#....BB#
#......G...........G......#
#..rrr.G.QQQQ.rrrr.G.rrr..#
#..rrr.#......rrrr.#.rrr..#
########...........########
       #####..######
      ######..######
  #####SSSSS..SSSSS#
 ######............#
 #.......CCCC......#
 #WW.LL............#
 #WW.......rrr.LL..#
 #......LL.rrr.LL..#
 #XX...............#
 ######.........TTT#
      ######..######
           #..#
           #DD#
           ####
```

### Farmstead keeper's house (32 by 22)

Dilly lives here alone. A wide, low plan: the shop room with a 5 wide counter, hay and
feed, opens east into the young animal pen (hay bales on the back wall, a water trough,
a straw rug). The house sits above the shop: living area, a kitchen with a pantry, and
the gated bedroom to the west.

```text
 #####            ####### ####
###############################
#BB.SS############KKKKKKK#SSSS#
#BB...#...HHH....#............#
#.....#.............TTT......X#
#.rrr.G..QQQQ.......TTT..#...X#
#.rrr.G.rrrr.....#.......######
#.....#.rrrr.....##############
###########..###################
      #####..#######.XXXXXXXXXX#
      #SSSS...SSSSS#...........#
      #............#...........#
      #........................#
      #.CCCCC..............LLL.#
      #............#...rrrrLLL.#
      #XXrrrrrLLXXX#...rrrr....#
      #XXrrrrr..XXX#.XXrrrr....#
      #XX.......XXX#.XXrrrr....#
      ######..##################
           #..#
           #DD#
           ####
```

Checks (all pass): every floor tile and mark is reachable with the gates open; with the
gates shut only the bedrooms are cut off (32 tiles at the library, 52 at the hatter's,
26 at the farmstead); each counter has 4 or 5 player tiles. The farmstead is not a
Hearthwell shop, but it gets a home like the others (the table below said "shop and
keeper's home").

## Plan batch 3: the three burrows (2026-11-11)

Each burrow is a household's whole home, so no counter and no shop. The entry opens on
the living room (public while the door is open, as SC-146), with the kitchen and pantry
north through a 2 wide passage and each person's bedroom behind a gate (2 hearts, note
61 decision 6). Bedrooms are one per person and couples share (owner, 2026-11-11), so
the sizes follow the household. Burrows are smaller than the shops: Stardew's one-person
and family homes are not measured here, and a bedroom is about Sebastian's room (6 by 6
floor, 12 by 12 outer). Drafts: `burrow-gardener`, `burrow-retired`, `burrow-young` in
`docs/design/drafts/interiors-draft/`.

### Gardener's burrow (30 by 20)

One person, so one bedroom. The theme is a potting room east of the living room, through
a 2 row opening, with seed shelves, a potting bench, soil bags and seedling trays (the
gardener gives crop hints, note 20).

```text
        ######## #####
       ################
       #KKKKKKKK#SSSSS#
       #..............#
       #.TTT........XX#
       #.TTT....#...XX#
       #........#.....#
 ##########..##########
###########..################
#BB.SS.#....HHH.....##########
#BB....#.........LL.#SSSSSSSS#
#......G..QQQQ...LL.#........#
#.rrr..G...............WWWW..#
#.rrr..#...rrrrr.......WWWW..#
#......#...rrrrr....#......XX#
########............#.LL...XX#
       ######..###############
            #..#
            #DD#
            ####
```

### Retired couple's burrow (32 by 21)

Two retirees and the grandchild: a double bed in the couple's room (west, gated), the
grandchild's own room (north-east, gated, reached from the sunroom) and a sunroom east of
the living room with armchairs and keepsakes. The pantry is west of the kitchen.

```text
   ###### ##########
  ###################   #######
  #SSSSSS#KKKKKKKKKK#  #########
  #S................#  #BB...TT#
  #S.........TTTT...#  #BB.....#
  #S...XX#...TTTT...#  #.......#
  #S...XX#..........#  #..rrr..#
 #############..###### #..rrrXX#
##############..########.....XX#
#BBB.SS#SSSS.....HHH..####GG####
#BBB...#..............##SS..SSS#
#......G..QQQQ........##.......#
#......G.........TTTQ........LL#
#..rrr.#...rrrrr.TTTQ.....QQ.LL#
#..rrr.#...rrrrr......##.rrrr..#
#....XX#..............##.rrrr..#
########..............##.....X.#
       #######..################
             #..#
             #DD#
             ####
```

### Young adults' burrow (28 by 20)

Two people who each get a bedroom, one west and one east of the living room, both gated
(owner, 2026-11-11: young adults get one each). The living room is the shared space, with
shelves, a hearth and a display; the kitchen and pantry are north.

```text
        ######## #####
       ################
       #KKKKKKKK#SSSSS#
       #..............#
       #..TTT.......XX#
       #..TTT...#...XX#
       #........#.....#
 ##########..##############
###########..###############
#BB..TT#SSS...HHH...#.SS.BB#
#BB....#............#....BB#
#......G............G......#
#......G..QQQQ......G......#
#..rrr.#..rrrrr...LL#.rrr..#
#XXrrr.#..rrrrr...LL#.rrrTT#
#XX....#............#......#
#############..#############
            #..#
            #DD#
            ####
```

Checks (all pass): every floor tile and mark is reachable with the gates open; with the
gates shut only the bedrooms are cut off (32 tiles at the gardener's, 68 at the retired
couple's, 70 at the young adults'); every public aisle is 2 wide. Each has the 2 wide
door notch to the south.

## Plan batch 4: tower, Outpost, forge, elf's house, inn (2026-11-11)

Owner checked batches 2 and 3 ("look great"). Batch 4 follows owner answer 6: the
hermit's tower and the Outpost get their own tall layouts, and the forge hut and the
elf's house are huts of different shapes, so the one-room hut template (above) now stands
only for the delta fisher (`hut-fisher`, unchanged, still to be checked). The inn is
redrawn with a full home (owner answer 1). Drafts in `docs/design/drafts/interiors-draft/`.

### Hermit's tower (19 by 28)

Tall, as Stardew's Wizard's Tower (13 by 25, about 2x taller than wide), widened so every
aisle is 2 wide. Four rooms up a 2 wide stair of passages: the entrance hall with the
counter (the hermit sells her elderfruit here, note 39) and a perch, the study with the
cauldron, a book table and a stove, a conservatory west of the study for the animals and
plants she lives with, and her bedroom at the top, gated at 2 hearts.

```text
         #########
        ###########
        #BB....SSS#
        #BB.......#
        #.......TT#
        #...rrrr..#
        #...rrrr..#
        #.........#
 ###########GG#####
############..#####
#XXXXXX.#SSS..SSSS#
#.......#.........#
#..LLL....TT..WW..#
#..LLL....TT..WW..#
#XX.....#.......KK#
#XX.rrr.#.........#
############..#####
        ####..#####
        #SSS..SSSS#
        #.........#
        #.CCCC..LL#
        #.......LL#
        #X..rrrr..#
        #X..rrrr..#
        #####..####
            #..#
            #DD#
            ####
```

### Outpost post room (18 by 23) and the steward's rooms (19 by 19)

The post room is a tall hall, narrower at the north (Stardew's Adventurer's Guild is
13 by 20): a lobby with notice walls, two benches and a display for the trader's days,
then a counter room with a 6 wide counter, parcel crates and pigeonholes. The door to the
steward's rooms is in the top wall (note 57). Nothing here is gated. The steward's rooms
are his whole home: a sitting room with a ledger desk, a kitchen, a pantry and one
bedroom, gated. The courier lodges at the inn, so there is one bed.

```text
        ##
    ##########
   #####DD#####
   #SSSS..SSSS#
   #..........#
   #XX......XX#
   #XX......XX#
   #.CCCCCC...#
   #..........#
   #..rrrrrr..#
 ###..rrrrrr..###
####..........####
#SSS..........SSS#
#................#
#S..QQQQ..QQQQ.XX#
#S...............#
#S.............LL#
#..............LL#
#................#
########..########
       #..#
       #DD#
       ####
```

```text
 ########## #####
##################
#KKKKKKKKKK#SSSSS#
#................#
#.TTT..........XX#
#.TTT......#...XX#
#..........#.....#
#####..###########
#####..############
#SSS...HHH.#.SS.BB#
#..........#....BB#
#.TT.......G......#
#.TT...QQQ.G.rrr..#
#...rrrr...#.rrr..#
#...rrrr...#......#
#####..############
    #..#
    #DD#
    ####
```

### Forge hut (20 by 16)

An L: a counter room with a 4 wide counter, tool shelves and ore bins, and a forge wing
stepping north-east through a 2 row opening, with the furnace, anvil, grindstone and coal.
No home (the forge is a workshop, not a household).

```text
            #######
           #########
           #.HHH..X#
 ###########......X#
############......X#
#SSSS..XXXX#......X#
#..........#...WW..#
#..CCCC............#
#..............rrr.#
#...rrrr.LL#...rrr.#
#...rrrr.LL#.WW..XX#
#..........#.....XX#
#####..#############
    #..#
    #DD#
    ####
```

### Elf's house (14 by 15)

A rounded room, so it reads as the one house on the Beach: a 4 wide pin stall with the
Homeward pin on show behind it, a bed, a shelf, the half-packed trunk (note 09) and a table
at the sea window. She has no gated bedroom: it is one room.

```text
    ######
  ##########
 ###......###
##....LL....##
#S.........TT#
#S...CCCC..TT#
#............#
#BB..rrrr..XX#
#BB..rrrr..XX#
##..........##
 ###......###
   ###..###
     #..#
     #DD#
     ####
```

### The inn, redrawn (44 by 32)

The 30 by 16 draft above is replaced. The tap room (22 by 15, a 9 wide bar, 7 stools, a
hearth, six tables with seats) opens east to the kitchen and north to the guest wing (four
pairs of guest beds, note 77) through 2 wide passages. East of the kitchen is the keeper's
family home: a living room, the parents' room (one double bed) and the child's room, both
gated, and a pantry north of the kitchen. The courier's room is off the guest wing, gated.
It is bigger than the Saloon (45 by 25) in height because it carries a full home and a
guest wing. It scrolls.

```text
    ###################
   ###########################
   #.BBBBXXBBBBXXBBBB..########
   #.BBBBXXBBBBXXBBBB..#.BB.SS#
   #...................#.BB...#
   #...................G......########
   #.......rrrrrr......G..rrr.#########
   #.......rrrrrr......#..rrr.#SSSSSSS#
   #...................#......#.......#
   #.BBBB..............#......#.....XX#
   #.BBBB..............########.....XX#
 #############..########      #.......#
##############..######## ######..#######
#..SSSSSSSSS......HHH..########..########
#......................##KKKKKK..#.BB.TT#
#......................##........#.BB...#
#..CCCCCCCCC...............TTTT..G......#
#..QQQQQQQ.................TTTT..G..rrr.#
#......................##........#..rrr.#
#......................##........#......#
#..QTTQ..QTTQ..QTTQ....#####..#############
#..QTTQ..QTTQ..QTTQ....#####..##############
#..................rrrr##......HHH.#.BBB.SS#
#..................rrrr##..........#.BBB...#
#..QTTQ..QTTQ..QTTQ....##.QQQQ.....G.......#
#..QTTQ..QTTQ..QTTQ....##..........G.......#
#......................##..rrrrrr..#.rrrr..#
#......................##..rrrrrr..#.rrrr..#
##########..#############..........#.......#
         #..#           ####################
         #DD#
         ####
```

Checks (all pass): every floor tile and mark is reachable with the gates open; with the
gates shut only the bedrooms are cut off (47 tiles at the tower, 32 at the steward's, 113
at the inn); each counter has 2 or more player tiles and keeper tiles from both sides.
The bar's player tiles are the 2 service tiles at its right end, as before, since the
stools fill the rest of the front.

## Tooling: the draft generator

The plans from batch 1 on are code, not hand drawn: `docs/design/drafts/interiors-draft/plans.py`
(one function per plan) and `gen.py` (the builder and the checks). Run it from that folder:

```text
python3 gen.py              # every plan
python3 gen.py inn forge    # only the named plans
```

It needs Python 3 and Pillow (`pip install pillow`), and nothing else. It is not an npm
script and not a CI gate: the drafts are design material, and nothing reads them at build time.

**Writing a plan.** A plan is a `Plan(name, title)` filled with floor rectangles in plan
coordinates (negative numbers are fine, and there are no walls in the plan):

| Call | Does |
| --- | --- |
| `p.floor(x0, y0, x1, y1)` | A room, a passage or an opening. Rooms joined edge to edge are one space. |
| `p.put(ch, x0, y0, x1, y1)` | A fixture or rug on floor tiles already laid. |
| `p.door(x, y, entry_y)` | The 2 wide door notch: floor at `entry_y`, door tiles at `y`, and the `entry-1`, `entry-2`, `door-1`, `door-2` marks. Lay the notch floor above it first. The built maps narrow the door to 1 tile (owner call 2026-11-12). |
| `p.gate(name, x0, y0, x1, y1)` | A gated door (a bedroom or a ladder): `G` tiles and `door-gated-<name>-n` marks. Walkable only with the gates open. |
| `p.mark(name, x, y)` | A point for the routes: `service-*`, `spot-*`, `bed-*`. Never on a fixture. |

Plan characters: `.` floor, `r` rug, `D` door, `G` gate, `C` counter, `S` shelf, `B` bed,
`T` table, `K` kitchen strip, `X` crate or bin, `W` workstation, `H` hearth, `Q` seat, `L`
display or tank, `#` wall. A void tile next to any floor tile becomes wall (8 ways), and a
floor tile with void to the north gets two wall rows.

**What it writes** for each plan: `<name>.txt` (the plan), `<name>.tmj` (Tiled, layers
`ground`, `fixtures`, `markers`, flat colour swatches from `tiles.png`) and
`<name>-preview.png` (20 px a tile, a 5 tile grid, marks in yellow).

**What it checks** and prints for each plan:

- Every floor tile and every mark is reachable from the entry marks with the gates open;
  with the gates shut it lists how many tiles are behind gates (only bedrooms should be).
- No mark is on a fixture.
- Each counter's player tiles (in front) and keeper tiles (behind), so the counter can be
  served from the front and reached from the back.
- Tiles in no 2 by 2 free block, a hint that an aisle is narrower than 2. It is advisory:
  wall corners and fixture edges always show up, so read it as a list to look at.

**Limits.** The generator reads `general-store.tmj` as its Tiled template (the tileset and
the map properties), so keep that file. `general-store` itself came from an earlier script
that was not kept, so `python3 gen.py` does not rebuild it. Colours are swatches, not art
(final art waits for M3d, ADR 0012). An internal door that is not the entry (the Outpost's
door to the steward's rooms) is set by hand in the plan function (`p.cells`), as `outpost()` does.

## Every plan, by batch

Sizes are outer, with the walls and the door notch, from the generator. Files are in
`docs/design/drafts/interiors-draft/` (a `.txt` plan, a `.tmj` for Tiled and a `-preview.png`
each). All were owner checked on 2026-11-11.

| Batch | Plan files | Size | Counter or station | What is different |
| --- | --- | --- | --- | --- |
| Pilot | `general-store` | 31 by 31 | `shop` | Irregular footprint, home behind the shop, two gated bedrooms. From an earlier script, not `plans.py`. |
| 1 | `sawmill` | 31 by 27 | `counter-sawmill` | Shop, a workshop by the mill wheel, home behind. |
| 1 | `healer` | 22 by 23 | `counter-healer` | Waiting room, a ward of four patient beds with screens, the flat. |
| 1 | `smithy` | 21 by 26 | `counter-smithy` | Shop, a forge wing with furnace and anvil, home above. |
| 2 | `library` | 35 by 30 | `counter-library` | One big hall of shelf blocks with 2 wide aisles, a nook, the home. |
| 2 | `hatter` | 27 by 27 | `counter-hatter` | Shop, a hat bay with a sewing table, two gated bedrooms. |
| 2 | `forest-farmstead` | 32 by 22 | the animal counter | Shop, a young animal pen, the keeper's home. |
| 3 | `burrow-gardener` | 30 by 20 | none | Potting room, one gated bedroom. |
| 3 | `burrow-retired` | 32 by 21 | none | Sunroom, a double bed room and the grandchild's room, both gated. |
| 3 | `burrow-young` | 28 by 20 | none | A gated bedroom each. |
| 4 | `hermit-tower` | 19 by 28 | the hermit's counter | Tall, four rooms, gated bedroom at the top. |
| 4 | `outpost`, `outpost-rooms` | 18 by 23, 19 by 19 | `counter-outpost` | A tall post hall, and the steward's home through a top wall door. |
| 4 | `forge` | 20 by 16 | `smith` | An L, no home. |
| 4 | `beach-elf-house` | 14 by 15 | `pin-stall` | A rounded single room. |
| 4 | `inn` | 44 by 32 | `counter-inn` | Tap room, kitchen, the keeper's home, a guest wing, the courier's room. Replaces the first 30 by 16 draft. |
| 4 | `hut-fisher`, `hut-fisher-loft` | 12 by 13, 11 by 11 | `shop` | A ladder (2 wide, gated) up to the bedroom, as Stardew's Fish Shop. |
| not here | `hall` | 48 by 20 | the Long Table | Done: note 40. This note adds only the crowd rules. |
| not here | `greenhouse`, `coop`, `barn` | per note 58 | none | Not shop-and-home. Not changed here. |
| not here | `house`, cabin, `cellar` | note 85 | none | The farm layout work. |

## Tile list for the interior theme (note 81 decision 3)

The interior tileset is one image with a stable tile order. These are the fixture
kinds this note uses, appended to the existing list, never inserted: wall, floor,
rug, door, counter, shelf, bed, table, kitchen strip, crate or bin, workstation,
hearth, seat, display or tank. The draft swatches (`tiles.png`) use this order.
Final art waits for M3d (ADR 0012).

## Status per map (note 81 decision 7)

| Map | Layout done | Art done | Notes |
| --- | --- | --- | --- |
| `general-store` | Done, owner checked 2026-11-11 | No | The pilot |
| `fisher-hut`, `fisher-loft` | Done, owner checked 2026-11-11 (redrawn with a ladder to a loft bedroom) | No | The other huts have their own plans |
| `hermit-tower`, `outpost`, `outpost-rooms`, `forge`, `beach-elf-house`, `inn` (redrawn) | Done, owner checked 2026-11-11 (batch 4) | No | |
| `sawmill`, `healer`, `smithy` | Done, owner checked 2026-11-11 (batch 1) | No | |
| `library`, `hatter`, `forest-farmstead` | Done, owner checked 2026-11-11 (batch 2) | No | |
| `burrow-*` | Done, owner checked 2026-11-11 (batch 3) | No | |
| `mine-room`, `quarry-tent` | Placeholder built 2026-11-23 (#992), not owner checked | No | Maren and Marl homes, no draft |
| `hall` | Done, note 40 | No | Crowd rules only |

## Build work (issues #853 to #860, house is #832 to #838)

1. **The pilot map (built, #853).** Rebuild `general-store.json` from the draft: 31 by 31, the
   `ground`, `collision` and `markers` layers, the 2 wide entry, the marks above, and
   the two gated bedroom doors (a `gate` property read from friendship, note 61).
   Change the Hearthwell lot's `from_general-store` entry name only if the notch
   moves. Tests: every floor tile and mark reachable from the entry; the counter
   has at least two player tiles; the contract checks in note 05 pass.
2. **A shared interior reachability test (built, #854).** One test over every interior map:
   every mark is reachable from the entry, every counter has two player tiles, every
   public aisle is at least 2 wide.
3. **The other maps (built, #856 to #860)** from the checked drafts (batches 1 to 4 and the fisher's loft). The
   fisher's ladder and every bedroom door use the `gate` property. Each new interior adds a
   door pair or a ladder to its building's lot; the loft and the steward's rooms are new
   maps (the loft is a map the hut links to, as the Outpost links to its rooms).
4. **Interior door 1 tile (built, #855)** across the built shells. It was 2 wide (owner
   accepted, SC-145) until the owner call of 2026-11-12, after play: every interior door is 1
   tile, like the door outside, and walking onto it leaves. The drafts still draw 2 wide doors;
   the maps are the source (ADR 0014), and `tests/interior-reach.test.ts` checks every door is
   one walkable tile.
   The pilot is built with `scripts/interiors/tmj-to-map.mjs <id>`, which the later maps reuse.
   A `gate` object (`friendship:<name>:2`) covers the door tiles; `src/core/gates.ts` reads it.
   **Every gate has a drawn door since 2026-12-25 (note 146 G6):** shut until this player has the hearts, then it
   swings open as they step up and shuts behind them; residents and other players always open it to walk through.
   Pictures per gate in `src/content/gate-doors.json`, drawn in `art-source/interiors/doors/`.
5. **Fold the generator into the build** if the layout page (step 5) wants to read `plans.py`
   rather than the `.tmj` files. Until then the `.tmj` files are the hand off.

## Open

- Built 2026-11-23 (#992, note 80 item 6): two small placeholder interiors with no
  drafts, `mine-room` (10 by 8, Maren's back room off the mine hall, east door) and
  `quarry-tent` (10 by 8, Marl's tent on the quarry camp). Each has a door, a bed,
  a crate and a table, the marks `spot-home-sit`, `spot-home-cook` and `bed-maren` or
  `bed-marl`. The double-bed marks `bed-parents` and `bed-couple` became one mark per
  partner (`bed-odette`, `bed-dorrie`, `bed-hattie`, `bed-podge`, `bed-tilda`,
  `bed-rufus`, `bed-hester`, `bed-walter`), on the open tiles beside the bed.
- Built (batch 4): the hall's six counters each have a second player tile. Each counter
  keeps its one tile footprint in the wall; two wall tiles beside it are opened (the
  approach is 2 wide) and the corridors and rooms are unchanged. `PENDING` in
  `tests/interior-reach.test.ts` is now empty.
- Every rebuilt map lists its one tile wide spots in `AISLE_EXCEPTIONS`
  (`tests/helpers/interior.ts`). Some are by design (gated doors, bedside nooks); the
  keeper's aisles and the kitchen table rings are the owner's call.
- `scripts/drafts/gen-delta-map.mjs` still writes the old `fisher-hut.json`; do not rerun it.

- Whether the gated bedroom needs a heart level other than 2 per person, and how a
  closed bedroom door looks (note 61 decision 6 says 2, as in Stardew).
- The widths and sizes are my sums from images at different scales, so the shop
  room's size is "about"; the owner can confirm in play.
- The looks (cut corners, walls, windows) wait for the art pass (note 15).
- SC-147 (does the museum or the blacksmith have a home in Stardew) and SC-148 (does the Fish Shop ladder lead to a bedroom) are still open in note 54.

- Settled 2026-11-20: a route stop on a building with its own interior map resolves to
  that map's marks, not to one shared tile for every building. `spotMarks` in
  `src/content/villagers.json` names, per spot (`counter`, `home`, `room`, `common`,
  `yard`), the marks to try in order (`spot-counter-serve`, `spot-home-sit`, the work
  marks); `resolvePlace` (`src/core/villagers.ts`) then moves any tile that is solid
  or cut off from the door to the nearest open one, indoors and out. The old shared
  tile (3,7) was a wall in the young burrow (tablet play: Linnet drawn in the wall).
  `tests/villager-tiles.test.ts` walks every villager's stops and the spouse spots.
  Spouse routes (note 84) use the same place ids, so they get the fix too.
- Settled 2026-11-20: two villagers never share a tile (`villagersOn` spreads the later one to the nearest free open tile, in list order), and Action talks to the person on the faced tile, else the nearest beside it, ties to the last talked to, then id (`talkTarget`).
