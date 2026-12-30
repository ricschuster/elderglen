# Placing a building on the real farm

Status: settled by the owner on 2026-12-30. It replaces the placing screen of note 60 (the coloured map and its side panel). The
rules of note 60 on what blocks a spot, prices, moving and taking down do not change.

## Owner rulings (2026-12-30)

1. **The real farm at the zoom the player has (Stardew).** No map of coloured tiles.
2. **Squares and a see-through building.** One square for each tile of the spot, and over them a see-through picture of the
   building, so that the player sees how tall it is and what it will hide. Stardew shows only the squares.

Stardew's screen, from two press screenshots (Video Games Chronicle and GameRant): the farm as in play, a small sign at the top, green
and red squares, a cancel button at the bottom right, no side panel.

## The view

- The farm as it looks now: season, hour, trees, rocks, weeds, crops, animals and every building, drawn by the same code as in play.
- The farmer is not on it, because the farmer stands at the carpenter's. The toolbar, clock and other play buttons are hidden.
- Time stands still as it does at any counter, and nothing happens on the farm because of the view: nobody walks anywhere, no door
  opens, no scene starts, nothing is picked up, and no footprints are made.
- It opens on the building when it is moved, else in front of the farm house.
- When it closes, the player is back at the counter, on the same tile, with the counter's list open and the answer said there.

## Choosing the spot

- **Squares:** green where a tile is free, red where it is not. Clear in every season, at night and to the colour blind: a red
  square has a cross in it.
- **The building:** its own art for this season, see-through, standing where it will stand. When it is moved, the old one is not
  drawn. A pond, silo, stable, greenhouse and cabin work the same way.
- **The sign** at the top says what is placed or moved, and under it "This spot is free." or what is in the way.
- **Mouse:** the spot follows the pointer, and a click puts the building there. A click on a blocked spot says why.
- **Keys:** the arrows move the spot by one tile, Enter puts it there, Esc cancels. WASD moves the view.
- **Moving the view:** the pointer at an edge of the window, or WASD, up to the edges of the farm. The view also follows the spot.
- **Touch:** drag to move the spot; the view follows when it nears an edge. A drag that starts away from the spot moves the view.
  Then **Confirm**, as decided in note 60. A tap alone never builds.
- **Cancel** is always at the bottom right, Confirm beside it on touch.

## Shared games

A guest can do the same at the carpenter's. Others see that player standing at the counter all the time. The host judges the spot
again, as today.

## Built (2026-12-30)

- **How.** `PlacementScene` is the farm scene under its own key. It paints the farm through the same functions as play
  (`standingMap`, `paintMap`, `makeLight`, `render`, `drawGlow` in `FarmScene.ts`) and starts nothing else. The play
  scene stays paused at the counter, on its own map and tile, so the save, the clock, the music and what other players see
  still come from there. Restarting the play scene on the farm was the other way; it was dropped, because every one of
  those would have needed a rule of its own.
- **Pure part.** `src/core/placeview.ts`: the first spot, the squares and the sign's words, what a press means, and how the
  view moves and stops.
- **Squares.** A wash under the building, and over everything, the night too, a rim and the red cross. When a spot would wall
  off a way out, all its squares are red. A cabin's mailbox tile has a square of its own, since it counts.
- **At night** a second, fainter picture of the building lies over the dark, or a snowy roof could not be seen.
- **Mouse.** The first click after the arrow keys only brings the spot to the pointer; the next one builds.
- **Not shown:** the animals and the pet stand still. Villagers and other players who are on the farm are not drawn.
- **Closing.** If the counter closes, the night's report comes or the host is lost, the view goes too.
- **With other players** the farm is drawn and the spot judged again once a second. Not tried in a real shared game yet.
- **Check.** `scripts/playtest/carpenter-buildings.mjs`, by case with `ONLY=`. Pictures in `art-source/build/review/`:
  `place-view-*.png`.
