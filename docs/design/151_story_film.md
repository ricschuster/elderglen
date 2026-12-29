# 151 Story film: The Twelfth Lamp

Status: goal agreed with the owner on 2026-12-28. The plan was written twice: the first copy was lost in a freeze that day.

A film of a little over four minutes that shows the whole arc of Elderglen, ending included. **It is for the owner only:** it gives
away everything. It changes nothing in the game.

## The idea

One flame. Twelve lamps on a road, eleven go dark, and the valley's own never goes out. Following that flame ties 500 years and
three rings together. The story follows "The true story of ring 1" in note 09 and the ring 2 and 3 lore in note 149 (the newer
copy on `docs/lore-talk`).

## Owner's answers (2026-12-28)

- **Stop at the rough cut** for the owner's look. After that, decisions and pull requests are Claude's.
- **A narrator, if we can.** If not: short plain captions, one line on some shots.
- **Quiet and sad, then warm.** Dark windows, snow, empty chairs, tired soldiers. No fighting on screen.
- **The ending combines two pictures:** the gates of Highsill open, then the whole road is seen lit, twelve lamps from Highsill to
  the valley.

- **After the first two paintings:** the quality and resolution of `art-source/film/pictures/doorsill.png` are right and set the bar for every
  shot. The close-up of Highsill, cut out of the wide land and enlarged about three times, was "much too pixely". So every
  picture is painted at 640x360 or larger and shown at the same pixel size; none is ever enlarged. Highsill gets its own picture.
- **Then:** draft the whole film without further stops, keep the review steps, and show it when it is at least 80% polished, 90% if
  that can be reached with confidence.
- **After the rough cut:** the story and scenes are good. **The lamps are never in a row.** The valley is the west end and Highsill
  the east end; the other ten are spread over the land between, on roads that branch and meet. Not one spoke for each lamp either.
- **The narrator is George** (`bm_george`), unblended and calm: each sentence spoken whole at a normal pace, with silence between
  sentences. Never stretched or shifted in pitch, which sounded artificial. Style only: no real person's voice is copied.

## Rules

- Surt is never shown or named. Only lamps going out.
- The farmer's face is never seen: from behind, or hands only.
- Nobody the player knows dies, and the war does not end.
- Evenglade and Highsill looks are concept art, not decisions.
- Video and voice files stay out of git (`art-source/build/film/`). Scripts and pictures are committed.

## State

- 2026-12-28: rough cut made, 3 min 59 s. The owner likes the story and scenes.
- 2026-12-28, later: all 28 shots painted, each reviewed by somebody who did not paint it, and fixed. The film is 4 min 21 s.
- **Fresh viewer test:** an agent that saw only stills of the film and the narrator's words retold the whole story correctly. Some
  project notes reached it by itself, so it was not fully fresh. It asked where the queen came from, why the bridge came down and who
  carried the flame; four lines were made clearer for that. Why the lamps died and who the enemy is stay unanswered on purpose.
- Make it again with `voice.py`, then `cut.py`, in `art-source/film/`. `cut.py draft` is a quick look at 12 frames a second.

## Steps

1. This note and the shot list.
2. Rough cut: full length, simple sketches, voice and music. **Stop for the owner.**
3. Pictures in the title screen's style, part by part, each with a shape pass and an independent review.
4. Final cut: movement, sound, credits, full HD.

**Done when** the film plays from start to finish, every shot has passed review, and a fresh viewer who sees only the film can
retell the story.

## Shots

Printed from `art-source/film/shots.py`, which is the source for words and timing.

| # | Part | Shot | Picture | Narrator |
| --- | --- | --- | --- | --- |
| 1 | 1 | `doorsill` | Night. A small house on a hill. A lamp takes light on the doorsill, the only one in the land. | It began with a lamp. |
| 2 | 1 | `kitchen` | Morning light. Nine sleepers in a small kitchen. Aldith stands at the pot, spoon in hand. | A carter's daughter hung it on her doorsill. By morning, nine strangers were asleep in her kitchen. |
| 3 | 1 | `lamps-west` | The land from high up at dusk. Lamps come on one by one, spread wide between Highsill in the east and the valley in the west, on roads that branch and meet. | She fed them. Then she set out across the land. At every day's end, she built a house and hung a lamp. Twelve houses. |
| 4 | 1 | `four-shares` | The long table in the hall, full. Elves, dwarves, humans and hatted Brimmers side by side. | Four peoples kept that road. Elves tended the wells. Dwarves lit the lamps. Humans carried the post. And the smallest folk, in the smallest house, fed whoever came. |
| 5 | 1 | `extra-plate` | Close on the end of the table: one laid place, an empty seat, a candle. | They always laid one plate too many, for whoever was still on the road. |
| 6 | 2 | `first-out` | The doorsill lamp of shot 1. The flame shrinks and is gone. A dwarf's hands hold it up to look. | Then the first lamp went out. The oil was full. The wick was sound. |
| 7 | 2 | `lamps-fail` | The road of shot 3. The lamps go out from the far end, until only the last is left. | Then the next. And the next. |
| 8 | 2 | `empty-road` | Snow. A dark house by a drifted road, and far off one warm point of light. | The road grew dangerous, and people stopped coming. Eleven houses stood dark. The twelfth kept its lamp lit. |
| 9 | 2 | `back-door` | The hall's back door in snow. A woman in a post coat too big for her. Then the stack of plates. | One midwinter night, a stranger knocked at the back door. She came in, and did the washing up. |
| 10 | 2 | `goodbye` | Before dawn she walks east over the stone bridge, in the cook's hat, seen from behind. | She was the queen, from the city where the first lamp hung. She had come to say goodbye. |
| 11 | 2 | `bridge-down` | Frost. Dwarves and Brimmers lower stones with ropes. A chalk number on each. | In the morning, to keep the valley safe, friends took down the bridge, and numbered every stone. |
| 12 | 2 | `forgotten` | A map. The road fades from it, then the valley, until the paper is bare. | They hid the valley by letting it be forgotten. It worked too well. |
| 13 | 3 | `notches` | The hall's doorpost. Notches climb it while the light goes through the seasons. | Five hundred years went by. The valley kept its hats, and its extra plate, and forgot why. |
| 14 | 3 | `arrival` | Spring. The post cart on the road. The farmer from behind, looking at the weeds and the farmhouse. | Then somebody came to mend a farm. |
| 15 | 3 | `farm-year` | No words. The farm through four seasons: green, gold, red, white. Real game scenes if they look good. | (none) |
| 16 | 3 | `hall-mended` | The hall at evening. Roof, windows and door come good, and the windows light. | They mended the hall too, because the neighbors asked. |
| 17 | 3 | `bridge-back` | The bridge rises stone by stone. The village stands on the bank with hats on. | When the table was full again, the bridge went back up. Every stone still had its number. |
| 18 | 4 | `evenglade` | Evenglade (concept). Tall trees with lit doors, half-packed trunks, a ship's lantern. | Over the bridge, the elves were packing to leave. They believed that everyone had let go of the road. |
| 19 | 4 | `supper` | Oriel's table at supper: elves, a dwarf, a carrier. One plate too many, as in shot 5. | One house among them never had. |
| 20 | 4 | `three-shares` | Three panels, one after another: the well, the dwarves' lamp crew, the plains camp with one saddled horse. | So the elves cleaned out one well. The dwarves found a job they had never finished. And the riders led out a horse they had kept saddled every night. |
| 21 | 4 | `crossroads` | House eleven. An empty meeting place gains tents, stalls and people. Its lamp takes fire from a carried flame. | And the crossroads filled up. |
| 22 | 5 | `the-war` | Gray evening. Soldiers rest along a wall. A long table inside with empty chairs. Smoke far off. No fighting. | But the road ran on, toward a war. There were tired soldiers there, and empty chairs. |
| 23 | 5 | `lamps-return` | The road of shots 3 and 7. The lamps come back out of order, from the valley's flame. | So a carter took the flame east, from house to house. Wherever somebody came home, a lamp came on. |
| 24 | 5 | `last-lamp` | The doorsill of shot 1, now deep in the great city of Highsill (concept). The flame is held up to it. | The last lamp was the first one ever hung. Where, they asked, did you find the fire? |
| 25 | 5 | `house-twelve` | Aldreth in her mended coat, lit by the lamp. Faces of Highsill around her. | House twelve. It never went out. |
| 26 | 5 | `gates` | Seen from the walls: the gates open. Dwarves, elves, riders, carriers and hats come up the road. | The war is not over. But nobody stands alone now. |
| 27 | 5 | `road-lit` | No words. The picture pulls back from the gates over the whole land at night: twelve lamps, Highsill to the valley. | (none) |
| 28 | 5 | `title` | The doorsill of shot 1 once more, the name in its sky. Credits for music and voice. | (none) |

## Invented for the film

- The dwarf holding up the dead lamp (shot 6) is Ferrow of `page-13`; the moment itself is new.
- The empty map (12) is a picture for "left off the maps", not an object in the game.
- Oriel's extra plate (19) is new. Note 149 gives Oriel the table, not the plate.
- Aldreth speaks her line at the doorsill (25). Note 149 has the line, not the place where she stands.
- The words of the people of Highsill (24) are ours. Note 149 only says that they ask.

- A carter carries the flame east (23) and lights the last lamp (24): it is Aldreth, and an echo of the carter's daughter. Note 149
  has the flame going from house to house, not who carries it.
- The people, stalls and rider of the crossroads (21), and the people of Highsill around Aldreth (25), are made up for the film.

## Voice, music and credits

- Voice: Kokoro 82M, run on this machine (Apache 2.0), voice `bm_george`.
- Music: the game's own tracks (`docs/audio/LICENCES.md`). Those by Kevin MacLeod are CC-BY 4.0 and are named in the credits.
