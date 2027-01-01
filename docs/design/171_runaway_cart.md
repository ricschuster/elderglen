# 171 The Runaway Cart

Status: the four rulings below are settled by the owner, 2027-01-01. Everything under "Proposed" waits for the owner's yes.
Nothing is built. This is the second lantern box promised in note 157, and it follows the rules for small games in note 11:
cozy, optional, short, playable by touch, and losing costs nothing.

## Settled with the owner (2027-01-01)

- **Jump only (Stardew).** One button, held longer to jump higher. Slopes change the speed by themselves.
- **Levels in a row (Stardew),** with lives, a level that only some runs see, and an endless mode.
- **Lives, and the run starts over when they are gone (Stardew).**
- **It stands in the inn with the first box (Stardew).**
- **No tie to The Lamplighter.** No shared story, goal or hero. The aim is an independent, fun game (owner, same day).

The Stardew side is from the saved wiki page on its cart game. We take the shape, not its levels, names, creatures or art (ADR 0002).

## Proposed: what makes it its own game

**Speed is the game.** The cart gains speed downhill and loses it uphill, and a faster cart jumps further. Coming down on a
downhill slope keeps the speed; a hard landing on the flat loses some. The player learns to read the hill before a gap. The cart never stops, so nobody can get stuck.

**The hero is a goat.** It climbed into a mine cart at the top of the mountain and ate the brake rope. Now it is on its way down,
and it does not mind at all. A goat in a cart reads at a glance, and jumping is what goats do. Told in pictures, without words. At the
foot the cart lands in a hay wagon, and the goat eats the hay.

**Carrots and pies.** Carrots lie along the track. Two pies on each ride cool on ledges and window sills, reachable but harder: catch
both for one more life. A run is won by arriving, pies or not.

## Proposed: the rides

Six rides of about 60 to 75 seconds, so a clean run takes 6 to 8 minutes. Each has one idea of its own.

| Ride | Name | Its idea |
| --- | --- | --- |
| 1 | The Pit Head | Gaps and gentle hills. Teaches the jump, then the held jump |
| 2 | The Long Drop | Big hills. Teaches that speed makes a jump longer |
| 3 | The Water Wheels | Turning wheels carry the cart up or down; jump off at the right height |
| 4 | The Bell Line | Hop into a hanging bell and the track ahead swings into place. Miss it and a harder way is left |
| 5 | The Hanging Track | Track on chains that sinks under the cart. Do not linger |
| 6 | The Last Mile | Out of the mountain at sunset, with some of everything |
| Hidden | The Root Cellar | Takes the place of ride 3 when both pies of rides 1 and 2 were caught. Easy and full of carrots |

- **Carrots.** Fifty give one more life.
- **Signal posts.** Two on each ride. A crash goes back to the last one passed.
- **Lives.** 3 to start, and filled up to at least 3 after each ride. The easier setting has 5, a slower cart and wider
  landings, and wins the same prize.
- **The endless line.** One life, no easier setting, speed rising slowly. Score is distance plus carrots and pies, with the
  villagers' best scores to beat.
- **No enemies.** Only the track, the hills and the machinery.

## Proposed: in the world

- **Place.** A cabinet is two tiles wide and only one tile is free beside the first box. The two tiles on the other side of the
  hearth, (16,15) and (17,15), are free, so the boxes stand left and right of it. To check in the game: the way to the guest
  rooms at (14,15) and (15,15) and the villagers' routes stay open.
- **Look.** Its own: full colour, as if lit through painted glass. Deep blue mountain, bright carrots, a white goat. Nothing of the
  amber shadow picture of the first box.
- **Prize.** The box as furniture, by letter the day after the first win, playable at home.
- **Achievements.** Arriving, and arriving with all twelve pies in one run (secret). No hats, as with the first box. Not counted
  in the 100 percent total.
- **House rules, as for any box in the inn:** open whenever the inn is, hearts never change, leaving is always allowed and the run is
  remembered for each player, the clock rules, and a guest can play on their own.
- **Sound.** Recorded sounds and a tune of its own, no synthesised sounds.

## Build outline

1. **Prototype** with plain shapes, as a standalone page: rides 1, 2 and 4 and the debug screen. The owner plays it for feel.
   It answers one question: is reading the hills fun with one button?
2. The other rides, the hidden one and the endless line. A test bot has to finish every ride and reach every pie.
3. Art, cabinet, sounds and tune.
4. Into the game: code that both boxes can use (board, letter, saving) is shared behind the scenes first, then the inn, prize,
   achievements, wiki and guide.
5. Fresh players who have read nothing, an independent look at the art, full checks, one pull request.

"Done means" is the table of note 157, applied to this box.
