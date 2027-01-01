# 168 Fishing on the water

Status: settled by the owner 2027-01-01, being built. Changes the screen of note 21 and replaces the
fishing part of V9 in note 167. The rules of fishing (wait, bite, fight, odds, quality, spend) stay.

## Why

The owner, 2027-01-01: "Maybe even less text. Stardew has pretty much no text or dialog box. Also, new
cast for every time we fish." The panel of note 167 still stood beside the water from the cast to the
catch and stayed open for the next one.

## The round

| Step | On the screen | Press |
| --- | --- | --- |
| Aim | The farmer on the bank, a small power bar over them, the landing ring on the water | Hold to charge, let go to cast. Esc puts the rod down |
| Wait | Line and float on the water. No panel, no words | A press reels in and ends the round |
| Bite | "!" over the farmer, the float dips, the bite sound | A press hooks it |
| Fight | The narrow upright catch bar beside the farmer, with its meter, and the chest when there is one | As now |
| Caught | A small card over the farmer: the fish, its name, size and quality stars, a mark for a new kind or a perfect catch | Any press closes it |
| Missed or got away | The line comes back, with one short line in the farm's message place | None needed |

1. **Every round is one cast.** After a catch, a miss, a fish that got away or a reel in, the player stands
   on the bank with the rod in hand, free to walk. The next round is a new press on the water. Nothing
   casts again by itself, and the press that closes the card does not cast.
2. **The first press counts.** Holding the use key, the mouse button or a finger on the water starts the
   charge at once. There is no screen to open first.
3. **Bait and lures go on the rod in the Pack** (Stardew, from memory, not checked). Pick up bait or a lure and
   press the rod: it goes on, and what was there comes back into the hand. A press on a rod with an empty hand
   picks the rod up as now; the second action (right click, or a held finger) with an empty hand takes off the
   last lure, then the bait. Each rod keeps its own rig. The rod's cell shows what it carries as small
   pictures, and its tooltip names the bait with its count and each lure with its casts left. A rod without
   room for it says so in one line.
4. **Bait used up or a lure worn out** is told once, as a farm message with the item's picture.
5. **Teaching:** until the first fish is caught, one short line stands at the foot of the screen for the step
   the player is in ("Hold to cast, let go to throw.", "Press when the ! shows.", "Hold to lift the bar. Keep
   it on the fish."), in the words of the input in use. After the first catch it never shows again.
6. **Warnings before a cast** stay, as one farm message, and spend no bait: nothing bites here now and from
   when, the lake opens at noon, the pier permit.

### Built: the round on the water

Built 2027-01-01 in `src/scenes/FishingScene.ts`, `cast()` in `src/scenes/farm-combat.ts` and
`src/core/besidefarmer.ts` (where the bar and card stand). The press that starts a round charges it, and a press let
go early is a short cast. A round ends only once the press that ended it is up, so it cannot cast again. The farm is
still paused during a round and runs between rounds. Warnings before a cast, and the news after it, are farm messages.
At an hour when nothing bites the cast is refused, so the old "Wait for the fish" button is gone. The fishing tune
holds for 12 seconds between rounds.

Not built: other players do not see the rod and line. They never did: the position message carries no such field, so
it needs a protocol change. A guest's copy of the catch log is refreshed only on joining and each morning, so "New!"
and the teaching line can show again to a guest until the next day.

### Built: bait and lures in the Pack

Ruling 3 is built (`src/core/rodfit.ts`, the Pack). Press or drop bait or a lure on a rod to fit it; right
click the rod with an empty hand, or keep a finger on it past the words, to take off. Decided while building:
a lure pressed on a rod with full lure room replaces the last one, and a worn one of its own kind; a split stack of bait
goes on whole; a guest still fishes without bait or lures.

**Changed by the owner, 2027-01-01 (Stardew), built the same day:** a used lure is no longer thrown away. Taken off or replaced, it comes
back to the backpack with the casts it has left, one to a slot, and can go on again. Its item id is `<lure>#<casts left>`
(`src/core/tackleid.ts`); an unused one keeps the plain id. With a full backpack it stays on the rod, and one line says so.

## Kept from play (note 148)

- A bite waits 2 seconds, and for 0.8 seconds after a miss a press does nothing.
- A full cast that would fall on dry ground drops in the nearest water.
- The water stays in view: the bar and the card never cover the float.
- A held finger charges the cast, and a tap on the middle of a pond with the rod fishes from its bank.
- The wider bar and calmer fish options work as before.
- The clock does what it does now while fishing.
- A guest in a shared game fishes the same way, by the host's word, and other players see the rod and line.

## Not in this note

New fish, odds, prices or rods, and new art for the catch bar.
