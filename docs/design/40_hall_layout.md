# 40 Village hall layout: physical rooms

Status: decided with the owner on 2026-10-31 (layout and slice scope), at the
start of #180. Revised the same day: four walled rooms and two alcoves, after
the owner shared Stardew's ruined and restored screenshots. Details marked "proposed" are mine and open to change. Per ADR
0002 this follows the idea of Stardew's Community Center, not its art, text or
names.

## Why

The hall was a menu list. `16_bundles.md` already treats it as a place being
restored, and the owner wanted a layout that shows that. The Stardew wiki's
images (the saved `Bundles` page) show six separate ruined rooms, each with a
framed scroll on the floor or wall, a visible object for its reward, and a
restored look once the room is done. The wiki does not describe the hand-in
menu itself, so the scroll opening a menu is from memory.

## Decisions (2026-10-31)

1. **The hall is one walkable interior map**, with a main room and six rooms
   joined to it, one per room in `16_bundles.md`. It is a Tiled map like the
   farmhouse. Entering the hall on the farm map loads it. The map is one wide
   interior (about twice as wide as tall); the camera follows the player, with
   no screen switching. The main room is about one screen. Corridors run left
   and right from it. Stardew's layout does the same.
   - **Four walled rooms** off the corridors: Foragers' Shelf, Larder, Hearth
     and The Last Seat.
   - **Two alcoves**, not walled rooms: the Water room is a tank on the main
     room's back wall, and the Guests' Board is a board on a corridor wall.
     Each still has its scroll and its ruined and restored states. This
     matches Stardew (Pantry, Crafts, Boiler and Vault are walled; the Fish
     Tank and Bulletin Board are not).
2. **Each room has a scroll the player interacts with.** It opens the hand-in
   panel for that room's bundles (the current hall scene's list, counts and
   hint lines, scoped to one room). Touch uses the same tap-to-interact as the
   rest of the game.
3. **Restoration is the progress display.** A room starts ruined and is drawn
   restored when all its bundles are done. There is no separate progress menu
   in slice 1.
4. **The room reward is shown as an object in the room**, ruined until the room
   is done and whole after (Stardew's shelf, tank and safe do this). It is
   placeholder art. Who grants the reward is unchanged: the hall shows it and
   each system reads `Hall.completedRooms` (`16_bundles.md`, "Who grants a room
   reward").
5. **All six rooms are drawn in slice 1**, ruined and restored, though only two
   hold bundles. This is the owner's choice over drawing only the two with
   content.
6. **Ruined and restored share one footprint.** Each room is two tile layers,
   ruined and restored, plus a lighting tint. Ruined is dim, with vines, floor
   holes, cobwebs and bare walls; restored is warm, with furniture and rugs.
   The swap is the progress display (decision 3).

7. **The main room is a hub with a progress plaque** (decided 2026-10-31).
   Above the hearth on the back wall is a plaque with six marks, one lit per
   finished room. It is read-only and gives progress at a glance without a
   menu. Stardew's screenshot shows a plaque there, but what it does in
   Stardew is not checked; this use is ours. The rest is decor with no
   function. There is no hall keeper character (scope: no deep
   relationships).
8. **Floor plan follows Stardew's shape** (decided 2026-10-31; replaced by decision 9, 2026-12-16). The entrance
   is at the bottom centre of the main room. A corridor leaves the left and
   right sides. The walled rooms hang off the corridors. The Water room tank
   sits on the main room's back wall (right of the hearth) and the Guests'
   Board on a corridor wall. This is a design of function and layout only; the
   look is placeholder until #58.

## Decision 9: the Long Table plan, a T (owner, 2026-12-16)

Replaces decision 8. The old plan (hub with the door at the bottom, corridors left and right,
a walled room in each corner, tank on the back wall, plaque over the hearth) read as Stardew's
Community Center at a glance (ADR 0002), and its main room was tight for the Midwinter Feast
(note 82). The owner chose plan C from five block mockups (A nave, B long hall, C T plan,
D inner yard, E off-centre door with an apse) and refined it to C5
(`art-source/build/review/v6p-hall-plan-c5-tee.png`, not committed).

Tile numbers are from the mockup, for the map build to settle (about 56 by 37 tiles):

- **Entry hall:** the door at the bottom centre opens into an entry hall about 10 wide and 12
  long, running north. The **Water room tank** (west) and the **Guests' Board** (east) stand in
  shallow bays one tile deep in its side walls, so the hall stays 10 clear (Claude's call, open
  to the key frame look). The **Foragers' Shelf** (west) and **Larder** (east), about 9 by 8,
  open off its middle through short passages.
- **Great hall:** across the north, about 34 wide and 12 tall. The **Long Table** (about 26 by
  2, 28 seats) runs east to west about 3 rows below the north wall; the open floor south of it
  meets the top of the entry hall.
- **Hearth bay:** the great hearth with the **plaque** (decision 7) above it stands in a bay set
  back about 3 rows into the north wall, about 8 wide, centred on the door line.
- **End rooms:** the **Hearth room** (west) and **The Last Seat** (east), about 7 by 10, close
  the two ends of the great hall through short passages.
- Ruined and restored still share one footprint (decision 6); the rooms keep their scrolls and
  rewards (decisions 2 and 4). The feast seating of note 82 moves to the Long Table.

**Built (V6o1, 2026-12-16).** `src/content/maps/hall.json` is 56 by 37 tiles (tile rects are x, y, w, h):

- Great hall 10,6,34,12. Hearth bay 23,3,8,3, the hearth fire at x 25 to 28 on its back row (blocks) and the
  plaque region 24,2,6,1 in the wall row above. Entry hall 22,18,10,12, narrowing to 25,30,4,3; the
  doorway is x 25 to 28 on row 33 with a one tile exit at (27,33) (owner rule 2026-11-12, every
  interior door is one tile), the entry point (27,32).
- Water tank bay 21,19,1,5 and Guests' Board bay 32,19,1,5 (one deep, outside the 10 clear). Their
  scrolls are at (21,21) and (32,21). The six room scrolls are wall fixtures, reached from one tile like a
  sign (owner, 2026-12-16); counters keep the two tile rule of note 86.
- Foragers' Shelf 10,21,9,8 and Larder 35,21,9,8, each with a passage 3 by 2 (rows 24 to 25) to the
  entry hall. Hearth room 1,7,7,10 and The Last Seat 46,7,7,10, each with a passage 2 by 3 (rows 11 to 13).
  Room scrolls sit in the middle of each room's top edge: (14,20), (39,20), (4,6), (49,6).
- Long Table 14,11,26,2, in the base collision. 28 seats: north row y 10 and south row y 13 at x 14,
  16 to 38 (13 each), plus (13,11) and (40,12). Feast starts (23..30,16), feast props in
  `festival-spots.json` (the table entry takes an optional fourth number, the last row).
- Herb stall (17,6), lost and found (12,6) and the ledger (36,6) stand on the great hall's top row, blocking
  one tile each, reached from the row below. The table has no ground art yet (placeholder); the key
  frame comes later.

## Proposed details

- **Rooms that are not ready stay open but greyed** (decided 2026-10-31,
  owner's choice over blocked doorways and Stardew's hidden rooms). Every room
  can be walked into. A room that is locked (the soft gate in
  `src/core/bundles.ts` is not met) or has no bundles yet is drawn with a grey
  wash over the ruined look, and its scroll says "Not ready yet" with the gate
  ("finish N more bundles in the other rooms first") or "nothing to hand in for
  now". Ready rooms are dim only; finished rooms are warm. Four of the six
  rooms are not ready in slice 1. They open as later slices add bundles.
- **The Last Seat** is a walled room, drawn last and most prominent (Stardew's
  Vault). Its
  bridge reward is seen outside the hall, not in the room.
- **The end screen** is replaced by a short restored-hall moment when the last
  room is done. Its content belongs to #258's finishing scene, not here.

## Build scope (#180)

Two to three PRs: the hall map and the walk-in (#272); the scrolls, panel and
room states (built: each scroll opens its room's panel, the plaque lights one
mark per finished room, room washes show ruined, not ready and restored); then
the end screen and any touch and playtest updates left. The playtest scripts
must walk to a scroll instead of opening a menu.

## Open

- Decor in the main room (seating, rug, shelves) is placeholder art and not
  designed beyond the layout in decisions 7 and 8.
- Art for ruined and restored rooms is placeholder until the art pass (#58).
- Whether a restored room shows each finished bundle as a visible item.
