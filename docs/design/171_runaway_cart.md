# 171 The Runaway Cart

Status: built, 2027-01-01. The rulings below are settled by the owner. The rest was Claude's proposal; the owner made it the goal
(below) and played the prototype the same day. Their comments still change it. This is the second lantern box promised in note 157, and it follows the rules for small games in note 11:
cozy, optional, short, playable by touch, and losing costs nothing.

## Settled with the owner (2027-01-01)

- **Jump only (Stardew).** One button, held longer to jump higher. Slopes change the speed by themselves.
- **Levels in a row (Stardew),** with lives, a level that only some runs see, and an endless mode.
- **Lives, and the run starts over when they are gone (Stardew).**
- **It stands in the inn with the first box (Stardew).**
- **No tie to The Lamplighter.** No shared story, goal or hero. The aim is an independent, fun game (owner, same day).

The Stardew side is from the saved wiki page on its cart game. We take the shape, not its levels, names, creatures or art (ADR 0002).

## What makes it its own game

**Speed is the game.** The cart gains speed downhill and loses it uphill, and a faster cart jumps further. Coming down on a
downhill slope keeps the speed; a hard landing on the flat loses some. The player learns to read the hill before a gap. The cart never stops, so nobody can get stuck.

**The hero is a goat.** It climbed into a mine cart at the top of the mountain and ate the brake rope. Now it is on its way down,
and it does not mind at all. A goat in a cart reads at a glance, and jumping is what goats do. Told in pictures, without words. At the
foot the cart lands in a hay wagon, and the goat eats the hay.

**Carrots and pies.** Carrots lie along the track. Two pies on each ride cool on ledges and window sills, reachable but harder: catch
both for one more life. A run is won by arriving, pies or not.

## The rides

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

- **Carrots.** 200 give one more life. With a hundred, a clean run of six rides without pies ended with nine lives; with 200 it ends with six (2027-01-01).
- **Signal posts.** Two on each ride. A crash goes back to the last one passed.
- **Lives.** 3 to start, and three lives are three tries: 0 shows only on the card that ends the run, after the third crash. Filled up to at least 3 after each ride. The easier setting has 5, a slower cart and wider
  landings, and wins the same prize.
- **The endless line.** One life, no easier setting, speed rising slowly. Score is distance plus carrots and pies, with the
  villagers' best scores to beat.
  As built: 24 short pieces in three steps, picked by a seed for each run, with a calm one after two hard ones and a carrot
  breather every seventh. The physics stays as on the rides; the clock runs faster, up to 1.5 times at 2000 tiles, so every
  jump arc still fits. A point a tile, 5 a carrot, 50 a pie. Open from the start.
- **Lessons and tips.** Ride 2 opens with a wide gap over a lower road, so a short jump costs nothing. The first carrot, pie and
  lost life each show one line, one at a time. Falling just short twice at the same gap gives a tip.
- **Leaving.** On the ground it is free and the run waits at the last post. In the air it counts as the fall, as in the first box.
- **No enemies.** Only the track, the hills and the machinery.

## The machinery, as built

- **Shelves.** A second stretch of track hung above the first, reached by a good jump.
- **Water wheels.** A level bucket carries the cart up or down while it rolls across, and the wheel always turns the same way. Where
  the cart leaves the bucket decides how high it gets.
- **Bells.** Hopping into a bell swings a better road into place. Ringing is never harder than missing, and always gives more
  carrots; tests hold both for every ride and endless piece with a bell. This was wrong at first: on The Bell Line the road after a rung bell was
  much harder than the one after a missed bell, because only the missed road was tested.
- **Hanging track.** It starts to sink when the cart first touches it, faster and faster, and drops away once it has sunk too far.
- **Quiet stretches.** No more than about 4 seconds without something to do, on either road.

## In the world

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

## The goal (set by the owner, 2027-01-01)

**The goal is reached when this game is as polished as The Lamplighter.** Two stages, at most three sub-agents at a time. The
owner can play the prototype as soon as it is ready. Stage 2 does not wait for that; the owner's comments are worked in as they come.

### Stage 1: the prototype

A standalone page with plain shapes: rides 1, 2 and 4 and a debug screen. Finished when:

- a test bot finishes each ride, with and without the bells and on both settings, and can catch every pie;
- keys, mouse and touch work in the page, checked in a browser;
- a fresh tester who has read nothing can say after one run that speed makes the jump longer, and what carrots and pies do;
- no single spot takes most of the lives.

If reading the hills is not fun or not understood, the rules change here, before any art.

**Played by the owner, 2027-01-01: "prototype plays well."** Speeds, jump, hills and camera stay as they are from here. New rides
are built on the same tuning. The goat, carrots and pies were in what the owner played.

### Stage 2: the finished game

Order: the other rides, the hidden one and the endless line; art, cabinet, sounds and tune; then into the game (the code both boxes
can use is shared first, then the inn, prize, achievements, wiki and guide). Each line needs proof, not a feeling.

| Area | Finished when |
| --- | --- |
| Found | The box stands in the inn, blocks no route or seat, and the use hint names it |
| Played | Keys, mouse and touch work in the game itself; Esc and the back button leave; the farm carries on where it was |
| Understood | Two fresh testers, one after the other, can explain the rules after one run; what confused the first is fixed for the second |
| Fair | Every ride, pie and endless piece can be done at the shipped speed; difficulty rises without a spike |
| Kind | The easier setting wins the same prize; nothing in the main game asks for it; losing costs nothing |
| Remembered | Ride, lives, carrots, pies and best score are saved for each player; old saves load |
| Rewarded | The box comes by letter the next day, once, can be placed and played at home; both achievements work |
| Together | A guest can play while the host carries on, and gets their own prize |
| Looks | Own art in full colour, every picture hand finished, passed by a reviewer who did not draw it |
| Moves | The goat reacts to jumps, landings, crashes and pies; wheels, sparks and scenery move |
| Sounds | Own recorded sounds and tune, under the game's volume settings |
| Reads | Plain, clear text in the game's style and lettering; wiki and guide pages updated |
| Its own | Played side by side, nobody would call it The Lamplighter on wheels |
| Level with the first box | An independent reviewer compares both boxes line by line on this table and finds this one no weaker on any |
| Safe | All checks pass, The Lamplighter still passes its own, and a playtest script covers the new box |

What only the owner can confirm: how it feels under the thumb, and whether it is fun. That is asked for at the end of each stage.

## First fresh player (2027-01-01, prototype with three rides)

An AI player that had read nothing. It pressed the button through a script, so it says nothing about feel. It got to ride 2.

| Found | What we do |
| --- | --- |
| "Go on" after a finished ride started that ride again | Fixed: the run moves on as soon as a ride is finished |
| "Lives 0" while still playing looks dead; 4 lives lost after starting with 3 | Fixed: three lives are three tries, and none left is the end |
| What carrots and pies give was only clear from How to play | Fixed: said on the picture at the first catch |
| It never used speed on purpose, and fell often at ride 2's first wide gap | Built: an easy wide gap with a road underneath, and a tip after falling short twice. The second tester judges if it teaches |
| The life lost is written over the hint | Fixed: lines wait for each other, the life lost stands below |
| Gap marks and carrots are close in colour | To check with the finished art |
| Long and much alike in ride 1, same backdrop in ride 2 | Scenery of its own for each ride; more variety in the rides |
| Losing all lives means ride 1 again | Stays: the owner's ruling (Stardew) |

## Second fresh player and the comparison (2027-01-01, the real game)

An AI player that had read nothing started at the inn door. It played from pictures alone and with exact timing, so it says nothing about
feel or difficulty. It finished ride 1 and tried the endless line. Its scores: fun 8, fairness 8, clarity 7, tablet 8, phone 3 of 10. A reviewer who had built none of it compared both boxes line by line.

| Found | What we did |
| --- | --- |
| On a phone the picture fills about half the width, and the text is too small to read | One size rule for both boxes (`src/core/boxscreen.ts`) |
| The prize is not named before it is won | How to play names it first |
| Scoring and the villagers' scores of the endless line are shown only after the run | On the card before the start |
| How to play does not say that lives are filled up after a ride, or what losing them all means | Said there |
| Leaving in the air costs a life without a word | The pause card says it, only while it is true |
| "No lives left" with a 1 in the top bar | Shows 0 |
| The name "signal post" is used only in How to play | The first post passed says it |
| A guest's clock stands still on the title | Moves |
| Passed posts turned red in the top bar at the finish; the newcomer's line stayed after a win; a practice ride from the debug page stuck to the box in the inn | Fixed |
| No picture of the prize on the win card, no mark for a win on the title | Added |
| Nobody had played it as a guest | `BOX=cart-box` with `scripts/playtest/lantern-box-two.mjs` |
