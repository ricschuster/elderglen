# 09 Story and lore (draft)

Status: draft, in discussion. Written from the design talk of 2026-10-26 on
issues #16 (the player's story and ending) and #17 (emphasis between farming,
relationships and expeditions). Nothing here is final. Anything marked "open"
still needs a decision.

All of this must stay original. The feel comes from the fantasy tradition; the
names, characters, places and lore are our own. See
`docs/decisions/0003-middle-earth-style-setting.md` and
`docs/decisions/0002-stardew-valley-inspired.md`.

## Emphasis (issue #17)

Decided order of weight:

1. Farming and crafting depth. The core loop.
2. Expeditions. The hook of the setting; they feed back into the farm.
3. Relationships. They start small but matter from the first week, as in
   Stardew Valley, and grow into a heart-level system.

Relationships timing:

- From M3: every villager has a friendship value that is saved. Daily talk,
  gifts (loved, liked, disliked), a heart display, at least one early event per
  villager, and small rewards such as recipes, discounts and requests.
- Later, in the ring 2 era: more villagers, schedules, deeper events and a
  closer bond. Ring 2 adds people; it does not gate the system.
- Villagers are data, so adding one never means reworking the system.

Cast size:

- Ring 1 (the home valley and Hearthwell) aims at about the size of Stardew
  Valley's cast (roughly 30 named villagers). Decided 2026-10-27. This is a
  destination, not the first playable, which keeps "a few simple villagers"
  (see the brief). Reader 1 thought 10 to 20 was right and 40 too many; we keep
  closer to Stardew and treat that as a cap on how the cast is shown, not a
  target to shrink to.
- Rings 2 and 3 add more people, but only a few in each get the full
  relationship treatment (hearts, events, gifts, marriage). The rest are
  traders, quest givers and passers-by.
- Open: how to phase it. Writing and art cost for a solo developer at 5 to 10
  hours a week is large. Candidate: a few full villagers first, with more added
  in layers.

Marriage:

- To be built eventually, in the Stardew Valley manner: marriage candidates, a
  courtship that gates on hearts, a wedding, and a spouse who lives on the
  farm. It is not in the first playable or M3.
- Needs its own design note before building: who can marry (and whom), what a
  spouse does day to day, children or not, and how it fits the favour-ledger
  and hat customs of the Brimmers.
- See `12_marriage.md` for the working design.
- Villager data should leave room for it now: a marriage-candidate flag and a
  heart cap that a courtship raises.

## The story (issue #16)

### The premise

The player inherits a neglected farm from an eccentric relative who has
vanished down the road. The valley is quiet and warm. The village hall is the
remains of an old waystation, and finishing the hall bundles restores it.

### The lore so far

- (Order of events replaced 2026-12-26, see "Kestrey and the rings".) A kingdom once stood along the old road. A dark lord broke it and was in turn
  driven back, then banished far away. He is not in the game as a physical
  presence. His influence can leak back in.
- The valley was the kingdom's kitchen garden. It fed the road. It survived
  because it was too small and dull for the dark lord to bother with.
- The valley folk descend from the kingdom's servants. They keep the old
  customs (hospitality, the favour ledgers, hats) without remembering why. They
  are the "forgetful caretakers".
- The waystation was an inn and granary on the road, where travellers rested,
  ate and were seen on their way. That is what the hall bundles (crops, goods,
  cooking) literally restore.
- Secret wardens still watch the road. They pass as ordinary carriers and
  couriers, under the name the Dawn Carriers, moving post and parcels between towns. They are cheerful in cover
  and quietly dutiful underneath. They must not read as Tolkien's Rangers.
- Reveal (decided 2026-10-27): the Dawn Carriers are not mentioned in ring 1.
  At the start of ring 2 they reveal themselves to the player, and one of them
  helps the player reach the elves. Before then they are only ordinary
  couriers. Changed 2026-10-28 for their leader only: she appears early and is
  revealed bit by bit (see the warden head under Other peoples). The group
  stays unnamed and unexplained in ring 1.

### The dark lord

- Wants what a dark lord wants: rule from the darkness. This is a general
  fantasy trope.
- Off limits: a ring, an eye, a tower, "one thing that must be
  destroyed", and any name close to a Tolkien name. Orcs were on this list until
  2026-12-26: they are general fantasy and allowed, with a look, names and ways of
  our own (`149_ring2_and_3_lore.md`).
- Direction: the Hollow Crown, an empty crown and robes that rule without a
  body, with shadow and a great voice mixed in. Working title only.
- Seen or unseen (decided 2026-10-27, after a reader could not tell): he is
  never seen directly. The player meets his effects: shadow, a voice, the
  creatures at the edges of the regions. The empty crown shows only at the end,
  if at all. The lore note and any packet text should say this plainly.
- How he shows (decided 2026-10-27): in small things going wrong, never in
  scares. Crops grow a little odd, lamps gutter, hats go grey, a voice hums
  near the road at night. Eerie or funny at most, in line with the tone rules.
  Ring 2 creatures and visuals follow the same register. None of it appears in
  ring 1 (see Method below).
- Name and element (decided 2026-10-27): his name is Surt, from the Norse fire
  giant Surtr, and folk call him "the Smoulderer". Norse myth is old and
  shared, but Tolkien also mined it, so we avoid the Norse dwarf-name list and
  any wizard names from it. The element is embers and ash, kept subtle: a
  banked fire that never quite went out. No volcano, lava, fire eye or fiery
  demon, since those are Tolkien's pictures. The small wrongs fit it: grey
  hats are ash, lamps flicker, bread scorches, a smudge of smoke on the horizon.
  It is the dark mirror of the Hearthwell hearth.
- Tone: the game is lighthearted. The dark parts are very minor and stay in the
  background. The empty crown remains his emblem and the Hollow Crown is an
  old-book title for him. The Hollow Crown stays as an old-book name (decided 2026-10-27): folk say
  "the Smoulderer", while old books and the elves say "the Hollow Crown". Two
  names also show how the valley folk forgot.
- Method (decided 2026-10-27): his power and his story fade together. In the
  old days he was a known terror. Since then the truth has slipped from memory
  to story, from story to myth, from myth to a whisper, and in ring 1 to
  nothing at all. Nobody in the valley remembers him, and the game does not
  mention him there. His distinctiveness is that he is almost forgotten, and
  that forgetting is part of how he survives. Only the Dawn Carriers still
  remember. The owner described him as like Sauron in many ways. That is
  shorthand for the feel only. Under ADR 0003 his image and method stay our
  own (see the off limits list above).

### The relative

- A gardener who went adventuring, a keeper of rare seeds who left to find more.
- Quiet and shrewd, with a deep curiosity about the world and its history. Did
  go on a long adventure in the past.
- The player and the relative share one family name. The family name is
  Thimblemoss. The relative's first name is Oriel (decided 2026-10-27, an owl-like name for age
  and wisdom): Oriel Thimblemoss.
- Why they left (decided 2026-10-27): ring 2 is a place the relative knew
  from their adventuring days, and they loved the company of its elves. When
  they felt it was time to leave the farm, they went there to retire. The
  player does not learn this at the start. It is answered later, as a gentle
  push toward ring 2. It is a warm reason, not a danger: the relative is not
  lost, only far away and happy. Ring 2 is therefore a haven in the lore, not
  only a frontier (see `03_milestones.md`, M5).
- Naming: the ring 2 haven is a placeholder idea modelled on an elven refuge.
  Its name must be our own and not close to any Tolkien place name (ADR 0003).
  Its name is Evenglade (decided 2026-10-27).
- Legacy is a light steer only: a trunk of odd seeds and one note, a plain
  welcome. For example "The soil is good, the neighbours are better, do come and
  meet them." Nothing tells the player what to do.
- The hint toward the hall comes from a villager, the way the mayor does in
  Stardew Valley. Not from the note.
- The player's freedom matters more than a forced path.

### The ending

No real ending. A celebration (a village feast and a short scene) when the last
bundle of centre 1 is done, and play goes on afterwards.

Decided 2026-10-27: the feast is a thank-you scene, then play goes on. The
village gathers and the hats are worn. It sets up ring 2 and, where it fits,
hints at the answer about the relative. No credits and no end state.

Restoring The Long Table (decided 2026-10-27) makes the valley visibly warmer.
Each finished bundle brings a visible change: lit windows, travellers on the
road, a new stall. The hall's restoration is the progress bar, and it is also
the quiet counter to the shadow's small wrongs.

### When rings 2 and 3 open

- Ring 2 opens when the last room of the hall is finished (decided 2026-10-28):
  that room mends the bridge, with one gate and no second room behind it. It is
  the hardest and latest thing in ring 1. Individual regions are then gated by
  their own tool or bridge upgrade. See `16_bundles.md`.
- Ring 2 regions (decided 2026-12-26, `149_ring2_and_3_lore.md`, replaces the four
  kinds of 2026-10-27): Evenglade, where the relative retired, and five lands around
  it. North are the dwarves' (a mountain road, then their city, which is also the
  mines), south the elves' (the river marsh, then the coast), and the plains are the
  humans'. The marsh opens first. How each is gated is for the ring 2 design (#20).
- Ring 3 stays behind centre 2, optional and late. It opens when all three branches
  (dwarves, elves, humans) are solved, because the road east needs all three peoples.
- The last room opens the road by mending the old bridge. This ties to the
  bridge-upgrade gating and is easy to read on the map. Its last bundle, The
  Long Road, gives a letter to the elves from Old Greencoat.
- Bundles (decided 2026-10-27): each bundle unlocks one thing. Stonekeeper
  dwarves relate to the bridges and smith dwarves to the tools. The mapping to
  unlocks is now set per room (decided 2026-10-28): see `16_bundles.md`.
- Wardens (decided 2026-10-27): the Dawn Carriers reveal themselves when the
  road opens, as below.
- First signs of the shadow: a courier breaks cover to warn that the road is
  not as safe as it was, which reveals the wardens as a story beat. After that,
  strange creatures appear at the edges of the new regions as the player
  travels.
- Method (decided 2026-10-27): spark-borne rot, and very gentle. Cinders drift
  on the wind from the far edge and settle on things: a grey fleck on a hat, a
  scorch on bread, a crop that ripens too fast and thin. Each is a tiny wrong
  the player can brush off or fix. Ring 1 has none of it and stays very cozy.
  Ring 1 does not mention him at all, even as a whisper (see the Method note
  above). The player's real awareness of Surt begins only when ring 2 opens.
- Ring 1 is peaceful. The shadow first appears when the road opens. Before that,
  the lore reaches the player through customs and the relative's note, not
  through danger.

## The valley folk

Not hobbits. An invented small, homely people. Working traits:

- Look: elaborate hats, a hat for each occasion and trade.
- Habit: favour ledgers. Neighbours keep ledgers of favours given and owed.
- Nature: hospitable to a fault.
- Idea to test: a hat shows standing in the ledger. A new neighbour wears a
  plain cap, a respected host wears something elaborate, and the player's own
  hat grows as they do favours. This ties hats, ledgers, hospitality and
  friendship together.
- Decided 2026-10-27: hat standing is a light mechanic that rides on the
  friendship system. A hat is a visible readout of the player's overall
  standing among the Brimmers, a cosmetic tier. There is no separate favour
  currency and no ledger screen. Ledgers stay as flavour in dialogue and
  decoration. This works with the M3 plan of hats shown in a portrait only
  (`13_m3_scope.md`).
- Avoid anything specific to hobbits: hairy feet, pipe-weed, second breakfast.
  Hillside burrows are allowed: every Brimmer home is a burrow (decided
  2026-10-31, `41_house.md`).
- They are called Brimmers (from the brim of a hat).
- Type (decided 2026-10-27): in plain words the Brimmers are halflings, in the
  way that other peoples are elves or dwarves (see Other peoples). Brimmers
  stays their own name. The type word is general fantasy, but the traits above
  are what make them ours, so keep them (hats, ledgers, long ears, no hobbit
  habits).
- Small, with long ears that poke through or around the hats. This keeps them
  clearly apart from hobbits.

Naming style: mixed by place. Plain, cozy names in the valley, odder ones in
the crossroads town, strange ones in ring 2 and beyond.

## Other peoples

General fantasy types, written our own way. They can use the plain words
(wizard, dwarf, elf), with our own traits for each group so that two groups of
the same kind are not alike.

- The hermit is a witch (decided 2026-10-28; she was a wizard before). A
  witch-like figure living in the woods. An absent-minded hermit who forgets
  things and gives odd requests. She does not know Oriel (decided 2026-10-27).
  The Wanderer, below, is the one who knows the relative.
  Role (decided 2026-10-27): mainly a teacher of the old customs. She explains
  why the Brimmers keep hats and ledgers, so the lore reaches the player in
  character. Secondarily, odd requests and rare items. The gentle push toward
  ring 2 belongs to the Wanderer, not to her (decided 2026-10-27). The
  game is mostly about play, and no villager pushes the player into a story
  line.
  Fairy rings (decided 2026-10-28; first called obelisks, in the way of the
  Wizard's Tower in Stardew Valley, then changed so the idea is our own). She
  teaches the player to grow rings of toadstools on the farm. Each ring
  carries the player to a matching ring far away. The player pays for them
  with gold and rare goods from the place the ring leads to (2026-12-26), and each
  is built from something local: mountain stone, beach shells, elf-garden
  moss.
  There are four, set on the farm (decided 2026-10-28): mountain (the
  dwarves' mountains), beach, island (warps to the elf part of ring 2) and one
  for ring 3. The ring 3 one has no destination until ring 3 is designed. The
  Hearth's carts already link farm, hall, town and mines (`16_bundles.md`), so
  those need no ring. A fifth is held open: if ring 2 has another region
  beyond the elves (#20), it is the natural fifth. Her home is in the woods;
  the look is open.
  Getting back (decided 2026-10-28): rings only go out from the farm, as
  Stardew Valley's obelisks do. The way home is a consumable warp totem to
  the farm, and a permanent version that a one-off seller offers, in the way
  Krobus sells the Return Scepter.
  The permanent item (decided 2026-10-28): the Homeward pin, a brooch or
  feather. It is not a hat, because hats are a feature (hat standing), and
  changing hats to go home would be awkward. It is an inventory item that
  takes a slot, like Stardew Valley's Return Scepter, so the player can select
  it on the toolbar and use it. Built 2026-12-30, with the travel charms
  (`156_travel_charms.md`); the rings are not. It could double as a ledger stamp. The name
  Homeward pin is chosen. The Stardew name must not be used (see
  `docs/decisions/0002-stardew-valley-inspired.md`).
  Price and level (decided 2026-10-29): the pin opens at 3 hearts with her, and
  the price is high, a little under Stardew's, so that year 1 is unlikely.
  Exact numbers come at tuning (`07_tuning_numbers.md`).
  Seller (decided 2026-10-28): an odd one-off elf, a woman, who is not one of
  the heads of the elves' Keepings. She sells the pin once the player reaches a friendship
  level with her, in the way of Krobus's shop. She lives by the sea in ring 1,
  so she is the first elf the player meets and the pin is available in ring 1.
  The owner likened her harbour to the one in the west in The Lord of the
  Rings. That is shorthand for feel only: the harbour, the ship and her look
  must be our own (ADR 0003). Backstory so far: she was on her way to leave by
  ship, and found she could not leave yet. That is why she stayed at the beach,
  or close to it, for now. The owner will develop the rest. Open: why she
  could not go, where the ship would have taken her, whether she knew Oriel,
  and where exactly she lives. Ring 1 has no whispers of the dark lord, so
  her reason cannot rest on him. Her name, look and why she is odd are open.
  Other ideas for the return item, in case the pin is dropped: a hearth
  lantern, a latchkey, a farm bell, a homing pigeon. None of this is needed
  for the first playable.
  Manner (decided 2026-10-27): the owner likened her to Radagast, a gentle,
  scatty woodland hermit at home with animals and plants. Shorthand for feel
  only; her name, look and habits must be our own (ADR 0003). The pencil
  drawing of a witch in `15_character_art.md` is the starting look.
- The Wanderer (decided 2026-10-27; the earlier text called him "a second
  wizard"). The Wanderer and Old Greencoat are one character: the notes say
  "the Wanderer", and valley folk say "Old Greencoat" (see Name and look
  below). He is a wandering wizard who acts as a guide
  between the rings. The owner likened this one to Gandalf. This is the figure
  most at risk of reading as Tolkien's, so he needs our own name, look, voice
  and method, and no staff-and-grey-cloak shorthand. His name, appearance and
  what he does for the player are open. Keep him light too: a guide, not a
  quest giver who pushes the player.
  Kind (decided 2026-10-27): a storytelling wizard who also carries goods,
  mostly herbs and seeds. He keeps the old stories alive, which suits the
  fading from memory to myth (see the dark lord's method), and his seeds tie
  to the farm. Role (decided 2026-10-27): he opens each road in a small way,
  and he also helps the player connect with the character. His part grows with
  the rings: a little in ring 1, more in ring 2 and more again in ring 3.
  "The character" is the player character (decided 2026-10-27): he gets to
  know the player over time, more than a trader would. He also knows Oriel
  well (decided 2026-10-27), so he can tell stories about the relative. That
  gives the player a gentle way to learn who Oriel was. He is also the one who
  knows where Oriel went (decided 2026-10-27), so he, not the hermit, can
  give the light, optional push toward ring 2 when the player is ready.
  Name and look (decided 2026-10-27): valley folk call him "Old Greencoat",
  and his true name changes with the people and place, with old names to be
  written for the other rings. Ring 1 does not talk about his age, since he is
  much older than people and that stays in the background. Look: tall and lean
  with a bushy beard, a green coat and a wide-brimmed hat. No special props
  are needed, since little of this shows in game. Keep his names tied to what
  he did for each people, not a puzzle of names to collect, so he does not
  read as Tolkien's Gandalf (ADR 0003).
- The hermit's quirk (decided 2026-10-27): she talks to the animals and mixes
  them up.
- The warden head, a Qi-type figure (decided 2026-10-28): the leader of the
  couriers, who are the secret wardens (see The crossroads town). She is a
  third person, not the Wanderer, whose part is a light guide. The owner wants
  one character with a long story arc who gives optional challenges, in the way
  of Qi in Stardew Valley, and likened her to Aragorn. Aragorn is shorthand for
  feel only: a quiet leader who has walked the road a long time and carries
  more than she shows. Her name, look, voice and method must be our own (ADR
  0003), so no ranger's cloak, no hidden crown and no sword-reforged plot. This
  keeps to the rule that the wardens must not read as Tolkien's Rangers. She
  appears early and is revealed over time (decided 2026-10-28), as Qi is in
  Stardew Valley: mysterious first, then a little more each stage. Everything
  she offers is optional. Her arc is the long one: the wardens, the Dawn
  Carriers and what is left of the dark lord's story. Her name, look and what
  she asks are open. Her gender is not fixed. She is written as a woman for now, to
  match the cast balance below, and the owner can change it.
- Dwarves in the mountains (decided 2026-10-27): two groups, so there is more
  than one dwarf NPC. Stonekeepers of the road, who built and maintain its
  bridges and stonework (and so tie to the bridge bundle). Smiths and
  lamp-makers, who make tools and the lamps the Smoulderer's ash dims (and so
  tie to tool upgrades).
- Elves (decided 2026-10-27): kept broad on purpose. An ancient people who like
  many things and act as stewards of land and creatures. Stewardship is one hook
  (not gardening, owner 2026-12-26), and the arts are another: music, weaving and decoration, which fit
  tailoring and furnishing (`10_customisation.md`). Not tied to Tolkien's
  elves; the traits are our own and get fixed when ring 1 and ring 2 are
  designed (M5). Elves live in the ring 2 haven.
  One people, four Keepings (decided 2026-12-26, replaces the "houses" of
  2026-10-27): Water, Trees, Living Things and Memory. An elf is not born into
  one; each chooses, once grown, what to be a steward of. Say Keeping, never
  house, for the elves: the twelve houses are the ones along the road. See
  `149_ring2_and_3_lore.md`.
- Tall road-folk, stout craftspeople, fey wanderers and odd one-offs also pass
  through the crossroads town.
- The valley village is mostly the hatted folk.

### The warden head's reveal (revised 2026-10-29)

Stages, each optional and each only adding to what the player knows. The
timings are placeholders, to be tuned against the seasons we have. The
mailbox note thread was dropped on 2026-10-29, so the reveal needs no mailbox. Ordinary mail has a mailbox since 2026-11-02 (`51_mail_and_letters.md`).

1. Ring 1, first year: a courier who hangs about the Outpost in Hearthwell and is a
   little too watchful. She says little and gives no name. Her only offer is
   a small, odd errand now and then. Nothing marks her as a warden.
2. Ring 1, middle: one small glimpse at the Outpost, such as a mark she
   leaves on its notice board. No ask, no new system. It sets up stage 3.
3. End of ring 1, the morning after the bridge is mended (the Last Seat): she
   comes to the farm to talk to the player. She shares a bit more about who she
   is and gives a name that is plainly an alias. No mention of the Dawn
   Carriers yet, and no dark lord (ring 1 has no whispers of him).
4. Start of ring 2: the Dawn Carriers reveal themselves, and she is shown to
   be their head. Her real name is given and the aliases make sense. Her
   optional challenges open here.
5. Ring 2 onward: her past and her tie to the old story, a little at a time.
   More Qi-type mysteries for her are to be designed (#177).
6. Ring 3: the long arc closes, in step with the ending.

Tone: no scares and no pressure. A visit declined, a glimpse missed or an errand skipped costs
nothing and she never mentions it (see Neglect).

### The warden head, owner answers (2026-11-08)

- **Her tie to the player (decided).** She knew Oriel. Oriel was once a Dawn
  Carrier, or worked with them, and left the road to garden. She watches the
  farm because of that. Stage 3 (the morning after the bridge is mended) is her
  coming to see who inherited it. This ties the relative, the wardens and the
  Last Seat letter into one thread. It does not change the hermit, who still
  does not know Oriel, or the Wanderer, who still knows where Oriel went.
- **Stage 1 errands are a note trail (decided, Stardew).** Checked on the saved
  Special Orders page: Stardew's Mr. Qi starts with notes hidden in odd places
  (a lock-box, the mayor's fridge, the sand dragon), each pointing to a small
  odd task and the next note, and only later has a board of his own in his room.
  Ours: a short trail of three or four notes found in odd spots around the
  valley, each with a small odd task, ending at the stage 2 mark. The courier at
  the Outpost is not seen leaving them. The notes are placed in the world and
  are not mail, so the dropped mailbox thread stays dropped. The trail is not
  on the town request board.
- **Her own board later (decided, Stardew).** Her ring 2 challenges sit on a
  board of her own, separate from the town request board and from Special Orders
  (note 65). Where it stands and what it pays are open.
- **Stage 3 gift (decided).** A carrier's mark, a small token with her alias on
  one side. In ring 2 it opens her board. It is a keepsake with a purpose.
- **Look (decided).** A dusty carrier's coat, mended many times, to start with.
  Her look changes over time: definitely in rings 2 and 3, and whether it
  starts in ring 1 (for example at stage 3) is open. No hood, cloak or weapon
  (ADR 0003).
- **Voice (decided).** Dry and brief, kind underneath. Short sentences,
  understatement, a dry joke now and then. She never explains herself. Her
  warmth shows in what she notices about the player.
- **Names (decided style).** The alias is a plain, courteous, blank word, such as
  Mrs. Post or Miss Verge, so the player later sees it as a joke on her trade.
  The real name is an old road name, heard at stage 4. Candidates from the
  design talk, not yet chosen: Hesper Calloway, Marrow Vane, Tamsin Wick. The
  owner may name her.
- **Name and alias (decided, 2026-11-09, ADR 0013).** Her real name is Aldreth,
  one name and no surname, heard at stage 4. Her ring 1 alias is Lane, one word
  and no title (this replaces the Mrs. Post style above). Strider is Tolkien's
  and is not used. The old candidates (Hesper Calloway, Marrow Vane, Tamsin
  Wick) are dropped.
  Until stage 4 every player-facing place reads "Lane" (debug menu: "Lane (Aldreth)"; note 146 G15).
- **Her old line (decided, 2026-11-09, ADR 0013).** She descends from the old
  ruling line of the kingdom the dark lord broke, and it matters to the ending
  (ring 3, centre 3 #5, M6). How she descends, and her part in ring 3, are settled in
  outline in `149_ring2_and_3_lore.md` (2026-12-26). It is not for ring 1. The limits stay: no hidden crown, no
  reforged sword, no claim to a throne, no heir who must take a seat. The empty
  crown is the dark lord's emblem and does not become hers. This amends the
  2026-10-28 no hidden crown line above, which now reads as no crown she uses.
- **Look in ring 1 (decided, 2026-11-09).** One small visible change at stage 3,
  when she gives the carrier's mark (for example a new mend on the coat). The
  rest of the coat's change begins at stage 4. Stardew's Qi look is unchanged
  (from memory, unchecked, SC-96).
- **Her board (decided, 2026-11-09).** Since 2026-12-26 it is the only board in ring 2, and its
  tokens the only new currency (`149_ring2_and_3_lore.md`). It stands in a room of her base in the
  ring 2 haven, opened by the carrier's mark, as Stardew's board is in Qi's room
  behind the walnut gate (checked on the saved Special Orders page). Two odd
  orders to pick from, refreshed weekly. They pay in carrier tokens, her own
  currency spent at her shop for rare things, plus some goods. Stardew's board
  also gives two orders each Monday paid in Qi gems (the pay is from memory, SC-97;
  the saved page confirms only the two weekly orders). Token prices, the shop
  stock and the order list are open.
- **The note trail's shape (decided, 2026-11-09).** Four notes. The first is
  found in the valley, in the Secret Woods, and is written to Oriel, not to the
  player, so the trail starts as something left unfinished. Each of the first
  three notes sends the player to leave an ordinary item (farm or forage goods)
  in an odd place, as Stardew's trail does with a battery pack, ten beets and a
  solar essence (checked on the saved Special Orders page). The next note is
  found where the item is left. The fourth note ends the trail at the stage 2
  mark on the Outpost board. Each task returns a small, odd gift, and the carrier's
  mark stays the stage 3 gift (the trail does not give it). Stardew's saved page
  shows only the final reward, iridium snake milk; whether early tasks pay is
  not on the page.
- **The three drops and gifts (decided, 2026-11-09, items are placeholders).**
  All three are near the village, as Stardew's include the mayor's fridge. In
  order: a fish in the inn kitchen, a jar of preserves in the library, and a
  crop on the Outpost step. The last note is found on the step, and the trail
  ends at the stage 2 mark on the Outpost board beside it. The gifts, in order,
  are a cooked dish, a rare seed and a rare ore. The drops need the Hearthwell
  interiors (#645, #646), so the trail cannot be built before them.
  Open: the exact items, counts and gift values (tuning note 07).
- **Board orders (decided, 2026-11-09, Stardew).** Odd and big, tied to existing
  systems: bring a long run of one thing, cook a set of dishes, give to the
  villagers, all against a time limit. Stardew's Qi orders are of this kind
  (crop shipping, colour collection, dishes, kindness; checked on the saved
  Special Orders page). No courier-job orders for now.
- **Token shop (decided, 2026-11-09).** Rare, one-off goods only that cannot be
  bought elsewhere (rare seeds, a carrier's coat or lantern, keepsakes). Tokens
  never buy common goods, so the main economy is untouched. Stardew's Qi shop is
  gem-priced (from memory, unchecked, SC-98).
- **Stage 5 story errands (decided, 2026-11-09).** Three or four one-off
  errands in ring 2, off the board, each followed by a short talk that tells a
  bit of her road. Stardew's Qi story is told through notes and quests (from
  memory, unchecked, SC-99).
- **The stage 5 errands (decided, 2026-11-09).** Three errands, not four. Each is
  Retrace Oriel's road: the player finds something Oriel left at an old Carrier
  stop in ring 2 (a seed tin, a pressed flower, a worn map) and brings it to her,
  then she tells one piece of her past. The order, which is a proposal the owner
  can change: (1) how she and Oriel worked together, (2) what the Smoulderer was
  and what the Carriers remember, the first real mention of him after ring 1's
  silence, and (3) why Oriel left the road to garden, which fits last because it
  leans on the other two. Each opens at a ring 2 milestone (for example reaching
  the haven, meeting the elves, the first creature at a region's edge), not at
  friendship hearts. The last find is Oriel's own old carrier's mark, which she
  gives the player to keep beside their own. It is a keepsake with no mechanical
  use and leads into ring 3's arc (stage 6). Stardew's Qi story is item drops and
  quests (from memory, unchecked, SC-99).
  Open: the exact stops, finds and milestones, and the shop list and prices
  (tuning note 07).

### The sea elf, owner answers (2026-11-09)

- **Why she stays (decided).** She does not know. She feels there is something
  left for her to do before she can leave, and cannot say what. No dark lord and
  no promise, so it fits ring 1's silence.
- **Oriel (decided).** She knew Oriel, but only slightly. A small tie and a warm
  detail, not a plot. The hermit still does not know Oriel.
- **Where the ship goes (decided).** Her old home across the sea, which is not
  the ring 2 haven. The haven is on this continent; her home is far more
  different. The sea voyage stays offscreen unless a later design opens it.
  Not Tolkien's western harbour (ADR 0003): the harbour, ship and home are our
  own.
- **Her unfinished business (decided).** It stays unnamed until late, then she
  finds it, in a small act the player may notice, in the end of ring 1 or in
  ring 2. She may sail or stay by her own choice. Not needed for slices 1 to 3.
  Stardew's Krobus story is never resolved (from memory, unchecked, SC-100).
- **Name (decided, changed 2026-11-09).** Thalwen. Invented, old and a little formal, with "thal" from the Greek for sea. It replaces Ondrel, which read too close to Oriel.
- **Oddness and look (decided).** A travelling coat she never takes off, and a
  half-packed trunk by her door that she packs and unpacks in small ways each
  season. It shows the unfinished business without a word.
- **Home (decided).** A small cottage on the dunes of the Beach, with her ship
  seen moored below. This fits the shop and home plan in note 75.
- **Her unfinished business (decided, 2026-11-09, replaces the late-reveal line
  above).** It ties to a ring 2 character: an elf of the ring 2 haven who knew
  her long ago, a slot and not yet a person. Nothing in ring 1 can resolve it.
  It follows Birdie's quest on Ginger Island, The Pirate's Wife, where an old
  woman on the beach asks the player to find a keepsake of her husband's (checked
  on the saved Special Orders page). Ours: she gives the player a small token from
  her old home to take to the haven elf, and the player brings back a keepsake
  that answers it, ending in a quiet scene. Settled 2026-12-26
  (`149_ring2_and_3_lore.md`): the haven elf is her sister Vesperine, Thalwen stays, and
  Vesperine comes to visit her. Ring 1 does not hint at it further.
- **Voice (decided).** Dreamy and courteous, with plans that slip: soft,
  old-fashioned politeness, a little drifting, and "before I go" or "tomorrow,
  perhaps" that never lands. Distinct from the warden head (dry, brief) and the
  hermit (scatty).
- **The pin (decided).** At 3 hearts she opens the half-packed trunk and sells
  the pin she had packed for the voyage, since she is not using it yet.
  Open: the keepsake and token, and the pin's exact price (tuning note 07). Who
  the haven elf is, and that Thalwen stays, are settled in `149_ring2_and_3_lore.md`.

### The hermit witch, owner answers (2026-11-09, partial, #178)

- **Home (decided).** A crooked tower of mossy stone in the Forest. This keeps
  note 58's tower and replaces the valley map's hut. Stardew's Wizard lives in a
  tower (checked on the saved Wizard's Tower page).
- **Hook (decided).** She keeps the valley's old customs like a living ledger,
  the one who remembers why hats and ledgers matter, but she tells it in a
  scatty, sideways way, through recipes and old sayings. This sets her apart
  from Radagast beyond the animal quirk.
- **Name (decided 2026-11-09).** Rosmarin (rosemary, the herb of remembrance),
  chosen from Tansy, Minna, Hesta and a title only (Stardew: the Wizard has a
  personal name too, recalled as Rasmodius, unchecked, SC-101). It carries her
  ledger hook, and herb names suit her recipes and old sayings. Villagers may
  shorten it. Norse wizard names such as Mimir or Hugin stay avoided (see the
  dark lord's name note).
- **Ring cost (decided 2026-11-09).** Gold plus rare items, as Stardew's
  obelisks do (saved Wizard's Tower page: gold plus items such as Iridium Bar,
  Clam and Coral). Each ring takes gold and a few rare goods local to its
  destination. The item from Rosmarin's odd requests is dropped (owner, 2026-12-26,
  `149_ring2_and_3_lore.md`, "One board and one currency"). Exact gold and counts
  come at tuning (note 07); the gold should sit below Stardew's, as the pin's
  price does.
- **Ring look (decided 2026-11-09).** All four are the same toadstool ring on
  the farm, each edged with its own local material: mountain stone, beach
  shells, elf-garden moss, and a plain edge for the ring 3 one until ring 3 is
  designed. Not a colour per ring, and not Stardew's standing stone obelisks.
- **Ring unlock (decided 2026-11-09).** A custom-themed quest, then the shop.
  Rosmarin half remembers an old festival dish and asks for the missing parts.
  The player gathers them by asking villagers (each knows a piece, so it makes
  the player talk to people), then cooks the dish and brings it to her. She
  then teaches the rings. It uses the cooking system (note 34) and the dish
  is a ring 1 recipe the player keeps. Stardew's shop opens after the Magic Ink
  quest (saved Wizard's Tower page, which does not say how that quest works).
- **Dish pieces (decided 2026-11-09, owner).** Each villager tells one piece of
  the dish as an old memory, about four pieces. The dish is not tied to any
  festival or season, so the quest can start at any time. The holders are the
  four ring 1 people the owner liked from the Cake Day proposal: the inn
  keeper (the base), the store keeper (the sweetener), the retired couple (the
  old spice) and the hat-maker (the decoration).
- **The dish (decided 2026-11-09, owner).** Remembrance stew, named for
  rosemary and remembering. Four parts, one per holder: cheese and potato
  (inn keeper, the base), honey (store keeper, the sweetener), a spice such as
  wild garlic or spice berry (retired couple), and a pressed flower on top
  (hat-maker). Every part must be obtainable in any season, so the quest never
  stalls; check each item against the season tables at build. The player keeps
  it as a ring 1 recipe. Open: the exact spice and flower items, energy and
  sell price (notes 24 and 07).
- **Tower look (decided 2026-11-09).** Overgrown and lived in: moss and ivy on
  the stone, drying herbs and jars at the door, a toadstool ring at the foot.
  No animal nests, to stay clear of Radagast.
  Open: the exact gold and item counts (note 07), and how she differs from
  Radagast beyond the hook.

### The true story of ring 1 (locked by the owner, 2026-12-26)

This is the settled version. Where anything else in the notes or the game text differs, this wins. Do not re-ask.

1. An age ago an evil rose to huge power and was pushed back. The world went quiet, and people slowly forgot.
2. In that quiet a kingdom grew, Kestrey, along a road with houses where any traveller was fed. Its capital was
   Highsill, far in the east.
3. The road's last and smallest house was in our valley. It fed whoever came that far. It is now the hall.
4. The ruler served the midwinter soup at a different house each year. When it was Hearthwell's turn she borrowed the
   cook's hat, and hats have stayed on ever since.
5. Guests repaid a meal by helping the next person, and one extra place was always laid for whoever was still on the
   road.
6. About 500 years ago the dark began to stir again. Lamps failed, travel grew rare and the kingdom faded. Only a few
   people saw why, and nobody believed them.
7. Those few cut his name out of the books and let small places be forgotten, to keep them safe.
8. One midwinter night a stranger knocked at the hall's back door, washed up and left. It was Queen Edony, saying
   goodbye. The next day friends took the bridge down and numbered its stones.
9. Edony went home to Highsill and kept its kitchens lit.

When the game begins, ring 1 keeps its hats, ledgers and extra plate and has no idea why; in ring 2 the elves are
starting to leave; in ring 3 Highsill is at war and thinks the valley is long gone. The player mends the hall for
ordinary, neighbourly reasons. That fills the table, which brings back the bridge, which reopens the road.

### Kestrey and the rings, owner answers (2026-12-26)

- **What ring 1 should feel like (owner).** Folk living together in peace, mostly unaware of what goes on outside
  the valley. Travel still happens (Lane's cart by the ford), but not often and not at scale. The game must feel
  good to a player who never gets into the lore. The Shire is shorthand for feel only (ADR 0003).
- **Where Kestrey was (decided).** It was the whole road (note 144). Ring 1 holds its last house, the kitchen. Ring 2,
  Evenglade, lies partway along it. Ring 3 is Highsill, the old capital, where the first lamp was hung and where the
  lamps began to fail. The owner likened ring 2 to Rivendell and ring 3 to Minas Tirith: feel only, the look and
  names must be our own.
- **Highsill now (decided).** Still lived in, but faded: a few proud people keep a city much too big for them. They
  believe the valley is lost, as the valley has forgotten them. _Considered:_ empty ruins; lost to the shadow and won
  back; no fallen capital (Stardew, from memory, unchecked).
- **How Highsill held on (decided).** Some people would not leave, so Queen Edony stayed with them. The road lamps were
  out, but they kept their kitchen fires lit and got by. Ring 1 does not tell this.
- **The valley was never important (decided).** It is a small valley in a big country. It did not feed the kingdom; its
  house was the last and smallest on the road and fed whoever came that far. This replaces "the kingdom's kitchen
  garden" above and in note 144.
- **Why it was forgotten (decided).** The evil in the East was rising again, and travel on the old road grew dangerous
  and rare. Small places like this one were hidden, or rather left to be forgotten, so as not to draw attention. It
  felt important at the time. Nobody now knows why it was done, and nothing marks this valley out from the others.
- **The bridge (decided).** Friends took it down with care, as part of that. It was not a flood and not an enemy.
- **The folk (decided).** They do not seem special either, until the story unfolds over the rings.
- **The rest of the retelling (owner: "mostly right").** The ruler served the midwinter soup at a different house each
  year, and once it was Hearthwell's turn: she borrowed the cook's hat, and hats have stayed on since. Highsill supposes
  the little places at the road's end are long gone. The valley supposes the road never went anywhere much.
- **The visit by the back door (decided, kept small).** The night before the bridge came down, a stranger in a borrowed
  post coat knocked at the hall's back door, washed up, and left. The valley never knew who she was. A careful reader
  can guess it was Edony, saying goodbye to one small place among many. The extra plate, the scattered song, the last
  page and Lane's first errand lead to it.
- **Dropped from note 144:** the valley feeding the whole road and the crowds of refugees. The
  child sent west is dropped too (decided): the visit is only a goodbye. How Aldreth descends from the old line is settled in
  `149_ring2_and_3_lore.md`: Edony's family stayed in Highsill, and in each generation one of them walks the road. Built pages, hall scenes and Lane's note trail still tell the old version. They
  are listed under "To rewrite" in note 144.
- **The long history (decided, owner's telling).** This replaces "a dark lord broke the kingdom" in "The lore so far".
  1. An age ago the evil rose to huge power and was at last pushed back.
  2. Things seemed quiet, and in that quiet the kingdom rose. The old stories passed into myth, and fewer and fewer
     people remembered them.
  3. About 500 years ago the dark began to rise again, very slowly and at first unnoticed. The kingdom faded, old
     alliances were forgotten, and the evil crept back across ring 3, hidden and mostly as whispers.
  4. As the game begins, ring 3 is at war with it again. In ring 2 elves are leaving for other shores. Ring 1 is
     blissfully unaware.
- **Who had it forgotten (decided).** A few people did notice, and nobody believed them: Queen Edony, who saw the first
  lamps fail, the stonekeeper who took down the bridge, and the carriers. The small places were quietly left off the
  maps, nobody wrote down the real reason, and it was lost within a few generations. The carriers, and so Lane, still
  know a little. Ring 1 holds no record of the reason for the player to find.
- **The ford (decided).** It is a long way round: days away by cart, and often too high to cross. A carrier can make the
  trip, a farmer with crops to water cannot. The mended bridge turns days into an afternoon. It stays off every map.
  The lines that mention it (Lane, the road news) already fit. _Considered:_ a ford that leads only to local farms.
- **The scraped-away name (decided).** It is Surt's. The few who noticed feared that naming him would draw his attention,
  so they cut the name out wherever they found it, the same thinking that hid the valley. It backfired: with no name
  left, people forgot there was anything to watch for. The player learns this in ring 2 or 3. Ring 1 shows only the
  gap (note 144). _Considered:_ no gap; someone else's name; nothing like it (Stardew, from memory, unchecked).
- **Settled since (2026-12-26, `149_ring2_and_3_lore.md`):** why his name stood in the hall's guest book (a guest wrote it as a warning);
  how the war in ring 3 fits the tone rules; why the elves leave, and what it means for Oriel and Thalwen; and the road's
  name: the Folkway of old, the Queensroad in common speech. Ring 1 uses neither name.

## Cast balance

The current state of the ring 1 cast, with races, genders and households, is in
`20_ring1_cast.md`. The tables below are the older draft.

The owner wants more women in the cast (2026-10-28). Rule of thumb for new
named characters: lean female until the cast is roughly even, and do not
change a role to fit a number. The state so far:

| Character | Gender | Note |
| --- | --- | --- |
| The hermit | Female | Changed from a wizard to a witch on 2026-10-28 |
| The Wanderer (Old Greencoat) | Male | Set, with a look (green coat, beard) |
| The warden head | Female (for now) | Leader of the couriers, Qi-type, Aragorn-like |

Open slots. The gender column is a suggestion (proposed 2026-10-28), not a
decision. With these, the named cast is about seven women and five men, plus the
mixed groups.

| Slot | Where | Suggested gender |
| --- | --- | --- |
| Smithy and mender (stout craftsperson, tool upgrades) | Hearthwell | Female |
| Inn and kitchen keeper | Hearthwell | Male |
| General store keeper | Hearthwell | Female |
| Healer | Hearthwell | Female |
| Librarian | Hearthwell | Male |
| Smith dwarf (tools and lamps) | Mountains | Female |
| Stonekeeper dwarf (bridges and stonework) | Mountains | Male |
| Heads of the elves' four Keepings | Ring 2 | Mixed |
| Odd one-off elf, sells the Homeward pin | The beach, ring 1 | Female (decided) |
| Valley Brimmers (the hatted folk) | Valley | Mixed, no list yet |
| Other couriers (the Dawn Carriers) | The road | Mixed |
| Marriage candidates | Rings 1 to 3 | Open, see `12_marriage.md` |

Two gaps need an owner decision. The valley village has no named list (#136),
and it is where most marriage candidates will come from. The number of
candidates is open, and `12_marriage.md` leaves their pairings to the cast
writing.

Fill the open slots with the balance in mind when they are named.

## The crossroads town

A mixed town on the road, in the role of a Bree-like waystation town. Its name
is Hearthwell. Stardew-like in layout. The old waystation, now the village
hall called The Long Table, stands a short way outside town on the road to the
bridge (decided 2026-10-28, see `19_valley_layout.md`). All the Brimmers live in
Hearthwell. The farm sits out in the quiet valley as a home base.

Buildings chosen:

- General store.
- The Outpost (added 2026-11-06): the carrier post, where the hall steward is
  postmaster and lives, and the couriers, the secret wardens, hang about.
- Smithy and mender (tool upgrades, run by a stout craftsperson).
- Inn and kitchen.
- Healer, library and a festival green.
- Sawmill and carpenter on the river (house upgrades and farm buildings).

Open: how big the town is and how many homes it needs (see the cast list, #136).

## Festivals

- Two festivals per season (decided 2026-10-27, from reader 1's request for
  "lots or a few"). The first playable has none; plan them from M3.
- The first seasonal festival is a hat parade: everyone shows off their best hat
  and their standing in the ledger. It shows the folk's culture and is good for
  sprites.
- A second candidate, from reader 1: a Brimmer "cake day" where everyone dresses
  in food-looking clothes. It suits the folk's hospitality and gives a reason
  for clothes and hats (see `10_customisation.md`).
- A festival can hold a minigame and a prize counter (see `11_minigames.md`).
- Calendar proposed 2026-10-27 in `14_festival_calendar.md`: Hat Parade spring
  day 10, Cake Day summer day 8, and two placeholder festivals. Extended
  2026-10-31 to eight festivals with final names.

## Tone rules

- No scares. No jump scares and no frightening creatures. Ring 2 and ring 3
  creatures are odd, funny or eerie at most.
- No lose state. Passing out means starting a new day at home with a small
  cost, as in Stardew Valley. Nothing ends the game or deletes progress.
- The dark lord is never seen (see above).
- The war in ring 3 is real and near, but the player never fights in it and sees only
  what it leaves behind (settled in outline 2026-12-26, `149_ring2_and_3_lore.md`).

## Neglect

Checked against Stardew Valley on 2026-10-27 (wiki and forum sources):

- Villagers. Stardew does decay friendship a little for each day the player does
  not talk to a villager, until a cap (about 10 hearts for friends, 8 for
  unmarried candidates, none for a full meter). It is slow, and nobody gets
  angry. A spouse and a bouquet-holder lose more.
- Animals. Stardew lowers an animal's friendship and mood if it is not fed,
  not petted, or left out at night or in bad weather. Friendship and mood only
  affect the quality of what it produces. They do not hurt the player.

Rule for this game, in the same spirit:

- Neglect costs only potential: lower quality, a slower gain, a pause in
  progress. It never removes a thing the player already has.
- No villager or animal gets angry, scolds the player or refuses to deal with
  them. No dialogue punishes absence.
- Animals: neglect lowers the quality of their products, as in Stardew.
- Villagers: no friendship decay at all (decided 2026-10-27). Skipping days
  never costs a heart. This departs from Stardew Valley on purpose, because
  reader 1 listed angry people as a chore.
- Animals: follow Stardew. Unfed, unpetted or out-at-night animals lose
  friendship and mood, which lowers the quality of their products. Nothing
  else happens to them.
- Crops wait without spoiling and animals cope for a few days of absence (see
  the absence rules in `01_system_map.md`).

## Open questions

- The exact mapping of the five bundles to unlocks (#21).
- How to phase the cast toward the long-term size.
- Marriage: the open questions in `12_marriage.md`.
- The four Keepings of the elves: their heads and looks. The Keepings themselves
  are settled in `149_ring2_and_3_lore.md`. The dwarf groups are decided above.
- The Wanderer's true name, what he gives at each road, and how he differs
  from Tolkien's Gandalf.
- The hermit witch's dish (Remembrance stew) exact spice and flower items, and exact ring prices (note 07).
- The warden head (her old line and her part in ring 3 are settled in outline in `149_ring2_and_3_lore.md`): exact
  items, counts and gift values of the stage 1 trail, the shop list and token
  prices, the board's order list, the exact stops and milestones for the stage 5 errands, and whether she should be
  a woman (stays a woman for now). Her tie to Oriel, the note trail, the mark,
  her voice, look, ring 1 look change, board place, order kind, shop kind and
  the stage 5 errand plan are decided above.
- Who fills the open named slots in the cast balance table.
- The crossroads town's full building list.
- Ring 3 in play (issue #5): what each lamp asks for, and which monsters there are
  besides orcs. In outline it is settled in `149_ring2_and_3_lore.md`: the war does not
  end, and the main thrust is the alliance coming back.
- Whether any of this needs an ADR once settled.
