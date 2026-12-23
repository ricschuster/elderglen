# 145 Heart event voices

Status: written 2026-12-22 (run note 143, block D, package D1). The voice sheet for all 30 people, the arc of their
five heart events, and the rules every batch of scenes follows. All thirty have finished scenes: Rosmarin, Old
Greencoat, Dilly, Korvi, Marl, Maren (batch one), Odette, Dorrie, Fitch, Alder, Bramwell, Hattie (batch two), Podge,
Pim, Aurelle, Dunmar, Tilda and Rufus (batch three), Wren, Cuthbert, Cordelia, Barnaby, Linnet and Thistle (batch
four), Hester, Walter, Toby, Rushie, Thalwen and Aldreth (batch five).

It builds on notes 62 (rules, seeds, rewards), 61 and 90 (temperament and tastes), 12 (courtship), 09 and 144
(story, lore, songs). Heart numbers in bold are the events. _Built_ marks a finished set.

## Writing rules

1. **Something happens.** Two people standing and talking is not a scene. Somebody carries, drops, waits, runs, counts
   or gets it wrong, and it would still make a little sense with the words off.
2. **It turns.** What the scene seems to be about in the first lines is not what it is about at the end.
3. **It ends on a picture or a joke.** Never on a lesson, a thank you or a summary. If the last line explains the
   scene, cut it.
4. **Length.** 8 to 16 spoken lines on one path at 2 and 4 hearts, up to about 22 at 8 and 10. Most lines under 110
   characters. A line over 180 wants to be two.
5. **The player's two answers are both honest and both right.** They are two ways to be kind, or one blunt and one
   gentle. Each changes at least the next two lines, then the paths meet. The player says nothing else, and nobody
   repeats the player's words back as praise.
6. **The player has no name, gender or past** in these lines (no name token works here yet). "You" and "the farm" are enough.
7. **Plain words.** No modern idiom, no talk of feelings by name ("I feel", "it means a lot", "I trust you"), no speeches.
   A person who is moved talks about something else.
8. **2 hearts** is a stranger being odd. **4** is a neighbour with a job for you. **6** shows a thing or a place that is
   theirs. **8** is what they would rather not say, said sideways. **10** is what they do about it.
9. **Candidates.** Up to 8 hearts nothing is said that a friend could not hear. The 10 heart scene of a candidate
   plays only after the bouquet, so it may be a love scene: shy, adult, one touch at most, and never a proposal. It must
   also hold on replay years later, married or not.
10. **Rewards are part of the scene.** 2 a small gift, 4 a dish, 6 something useful, 8 a keepsake, 10 a ribbon for a
    hat. The person says where the thing comes from in one line. A dish is never eaten without a joke about it.
11. **Time.** A scene can play in any year and any season, before or after the bridge. Do not say what day or season it
    is, that the hall is a ruin, or that the bridge is down. "This morning" is safe. "In spring" is only safe as a memory.
12. **Lore.** Ring 1 only (note 144). Nobody knows what the plate, the lamp or the stone mean, and nobody guesses right.
    No dread, no enemy, no "they say something is coming". Old Greencoat and Lane speak of the road and of carrying,
    never of a company that guards it.
13. **Nobody quotes another person's catch phrase.** The running details below belong to one person each.
14. **Read it aloud, then cut a tenth.** Cut first: greetings, "well", "you know", and any line that says what the
    sprites are already doing.
15. No em dashes. Sounds are written as words only when a person says them.

### Blocking rules

- **Move before the first line and after the last.** At least one `walk` a scene, and one thing moved by hand.
- **Tile names.** New marks and paths are named by tile: `yard_at_30_20`, `yard_from_23_20_to_28_20`, with
  `_by_25_19` for a bend. Outdoors they start with the place, so the area test finds them. A path starts where the
  walker stands, so it can be checked. The old names (`centre`, `door`) still work.
- **Never through a thing.** `tests/heartstage.test.ts` walks every scene, every answer, tile by tile, and fails on a wall,
  a table, water, or two people on one tile at rest.
- **Stand things beside people, not on them.** `put` with the place's `centre` mark and `dx`, `dy` in pixels.
- **Keep the action in the upper half.** The talk box covers everything more than four tiles below the middle of the
  screen. `pan` to a person or a mark, so the pair stands just above the middle.
- **Drawn things only.** The prop list is `src/scenes/story-props.ts`. What has no picture stays off screen and makes a
  noise (`animal.baa`), or is under a blanket.
- **People turn.** They face where they walk, and whoever has just arrived looks at the other one at the next spoken
  line. So `face` is only needed for the rest: `toward` a person, or `up`, `down`, `left`, `right` (to the anvil, the
  shelf, the bed of kale). Put it before the first line of a scene, or a person starts by looking at the camera.
- **The talk box leaves** for a walk, a moving prop, a fade and any `wait` of 900 or more. A pause that matters is 900.
- **Only the `heart` emote has a picture.** The other five still show as a word, so do not use them.
- **On a table or a counter** a prop needs `up`, its height above the foot tile in pixels, or the furniture hides it:
  store counter and kitchen table 16, inn bar 16, inn tables 21, anvils 25.
- **A `put` with an id in use only moves that prop.** To change its picture, `remove` it and put a new id.
- **Outdoor stages are bare.** The game does not draw the stack of numbered stones, the fairy ring or a camp fire in a
  scene, so a scene puts down what it needs.

## The thirty

### Rosmarin, the hermit _(built)_

- **Wants, hides:** somebody to carry on the old customs. Hides how much of them has already gone, and that she knows.
- **Talks:** starts in the middle, in short runs, and corrects herself. Addresses animals by the wrong name. "Goose
  feathers." Never says "I forgot": a thing is "in the stew somewhere" or has been "put down".
- **With the player:** a heron at the fence, then a pair of hands, then a page in her book, then the one she tells.
- **Runs through:** Badger, never seen, who says he is an owl. Counting that will not come out.
- **Arc:** **2** a test at the fence about a borrowed spade. **4** the fairy ring has one toadstool over. **6** a brew
  for remembering, and she cannot say if the honey is in. **8** she takes the player for a girl of long ago, and splits a
  tally stick so that it need not matter. **10** she had nine customs and has three and a half. She hands them on.

### Rundahl, called Old Greencoat _(built)_

- **Wants, hides:** stories that somebody else will finish. Hides how old he is, and how much he knows about Oriel.
- **Talks:** courteous, a long sentence that wanders and then a short one that lands. Answers a question with tea. Never
  says how he knows a thing, never says "must", never pushes.
- **With the player:** a guest, then a listener, then a neighbour of Oriel's, then the one who tells.
- **Runs through:** two cups always out. The coat: its pockets, its hem, the square missing from it (it is on Lane's
  elbow, note 144, and he does not say so).
- **Arc:** **2** dreadful tea, and he asks nothing. **4** he turns out his pockets for a needle, and a hazelnut has
  sprouted in one. **6** the road told with plates on the grass. **8** he pours a third cup by mistake: it was Oriel's.
  **10** he is out of stories, and at last asks a question.

### Dilly, the animal keeper _(built, candidate)_

- **Wants, hides:** to say a whole sentence to a person. Hides that she practises.
- **Talks:** to people, short and unfinished, trailing off. To animals, fluent, bossy and funny. Says "the goats think"
  for "I think". Never says "I want".
- **With the player:** talks to the lamb about them, then at them, then gives orders, then talks to them.
- **Runs through:** Thursday, a lamb in a red blanket, who grows but does not give up the blanket. The Reeve, a hen.
- **Arc:** **2** the player holds the lamb. **4** she is caught ordering a sack of oats from a hen. **6** a goat falls ill
  and she shouts, very well. **8** Thursday has to go up to the hill flock. **10** she has shut all the animals in, so that
  there is nobody else to say it to.

### Korvi, the smith dwarf _(built, candidate)_

- **Wants, hides:** to make one thing nobody ordered. Hides that she would like to be told it is good.
- **Talks:** flat, short, orders and verdicts. Measures time in heats. Never says thank you or sorry. Makes something.
- **With the player:** a customer on the wrong side of the door, then hands, then a witness, then a measured height.
- **Runs through:** "That will do", her mother's words and the best praise there is. The first hammer over her shelf.
- **Arc:** **2** sparks, and a choice of two bars. **4** a hinge with a leaf on it that nobody asked for. **6** a thirteenth
  lamp of the warm metal. **8** she has shouted down the deep stair for the year and has no voice left. **10** she banks the
  fire early and has built a second stool, by eye.

### Marl, the stonekeeper dwarf _(built, candidate)_

- **Wants, hides:** to build a bridge of his own. Hides that he never has. All he has ever done is keep up other people's.
- **Talks:** few words, long gaps, one clause at a time. "So." Speaks of stones as relations. Never says "finished", never
  hurries, never explains a joke.
- **With the player:** somebody who can stand still, then a second pair of hands, then the first to see the drawing.
- **Runs through:** he taps twice and listens. Humming (`song-stone`, all of it at 6).
- **Arc:** **2** he listens to a stone until it opens. **4** a small arch, up in the morning, down by night. **6** the song. **8**
  the smallest bridge in the valley gets its first customer, a snail. **10** he shows how two stones lean, and cannot then stand up.

### Maren, the trainer _(built, candidate)_

- **Wants, hides:** everybody back up the stairs. Hides the crossing where one was missing.
- **Talks:** numbers and orders, cheerful, fast. Counts things that are not exercises. Never says "try" or "be careful".
- **With the player:** a spare pair of hands, a taster, a sparring partner, a mark on her board, the one who spoils her count.
- **Runs through:** the count. The practice dummy, who is unbeaten and gets the first slice of everything.
- **Arc:** **2** she lifts, the player spots. **4** the twelfth pie. **6** a bout, which the dummy wins twice. **8** by her board
  the player never came up from the mine. **10** she cannot count past thirty-one while the player is in the room.

### Odette, the store keeper _(built)_

- **Wants, hides:** to be thought sharp. Hides a column of debts she has never sent out.
- **Talks:** brisk, prices first, half her sentences are sums. Never says a thing is free: it is "short weight".
- **With the player:** a customer, a lodger in the rain, an honest supplier, a co-owner of a secret.
- **Runs through:** a pencil she licks, and loses in her own hair.
- **Arc:** **2** a late order and coins that will not add up (built seed). **4** rain and no customers, so she sells the player
  the same melon three times. **6** the oldest ledger, and the first jar she ever sold, bought back. **8** the column she never
  sent, and who is in it. **10** Dorrie sends her out of her own shop for an afternoon, and she has no idea what to do.

### Dorrie, Odette's partner _(built)_

- **Wants, hides:** a quiet house at one in the morning, and company in it. Hides that she sleeps badly and bakes.
- **Talks:** neat, full sentences, lists of three. Never interrupts. Corrects a sum with her eyebrows.
- **With the player:** a crop report, a tasting, a confederate against a ledger, a light in a window.
- **Runs through:** flour on one cuff, always the left.
- **Arc:** **2** she walks the green and asks what is growing, and writes it down. **4** peaches, and one bowl too many for the
  number of people. **6** a mistake in the books that is Odette's, being kind. **8** why the kitchen lamp is on at night.
  **10** the player comes at the wrong hour, and there is a second chair.

### Fitch, their son _(built)_

- **Wants, hides:** the best thing in the valley. Hides that he cannot remember where he put half of it.
- **Talks:** bargains. "What would you give for it?" Small, exact, very serious. Never admits a thing is a button.
- **With the player:** a customer, a rival, a banker, a friend he pays badly.
- **Runs through:** a pocket that rattles. The paper crown of the bridge scene is his.
- **Arc:** **2** a shiny find for a shiny find. **4** he opens a shop on the grass, one egg wide. **6** the hoard, and one thing
  hidden for the player. **8** he has traded away something of Odette's and wants it back before supper. **10** he gives a
  thing away, and it nearly kills him.

### Alder, the gardener _(built, candidate)_

- **Wants, hides:** to plant something that will outlive him. Hides that he only ever sows what is done by winter.
- **Talks:** slow, warm, wandering, stops to look at the ground. Hums to seedlings. Never hurries, never says "weed".
- **With the player:** a fellow slug hater, then a namer of plants, then the person he asks where.
- **Runs through:** earth on his knees, and one seedling carried about in his hat.
- **Arc:** **2** a long quarrel with a slug. **4** kale, honey and a bean row that will not go straight. **6** a seedling at the store
  that wants a name. **8** a stone he brought from the best plum he ever ate, nine years in a pocket. **10** he plants it, and has
  to think where they will both be standing when it fruits.

### Bramwell, the village smith _(built, candidate)_

- **Wants, hides:** nobody to notice his eyes. The work close up has gone soft at the edges.
- **Talks:** gruff, three or four words, grunts that mean different things. Never says he cannot see. "Bad light."
- **With the player:** a pair of tongs, a taster of soup, eyes, then something to look at.
- **Runs through:** he holds things at arm's length. Korvi comes on Saturdays and says nothing about it, loudly.
- **Arc:** **2** hold this, do not let go. **4** iron in the pot, his mother's cure. **6** the first blade he made, very bad, kept
  sharp. **8** a hinge gone in upside down, and he says it aloud. **10** spectacles, Korvi's frames, and he looks at the player
  for a good while.

### Hattie, the inn keeper _(built)_

- **Wants, hides:** a full room. Hides that she has not sat down in it for years.
- **Talks:** loud, warm, over her shoulder, to three people at once. Never says no. "Have you eaten?"
- **With the player:** a wet guest, a stray, a carrier of trays, family with a key to the back door.
- **Runs through:** she counts plates and is always one over (note 144).
- **Arc:** **2** rain, and a towel (built seed). **4** her own supper, which she never gets to eat hot. **6** the kitchen is short of
  hands, and the player carries. **8** the winter the inn stood empty, and she laid the tables anyway. **10** the player puts her
  in a chair and serves her, and the room holds its breath.

### Podge, Hattie's partner _(built)_

- **Wants, hides:** one more good dish. Hides that since a winter cold he can taste very little.
- **Talks:** easy, rolling, everything compared to food. Never says a thing is bad. "It has ambitions."
- **With the player:** a spoon held out, every time, and later a real question behind it.
- **Runs through:** the spoon in his apron. He watches Hattie's face, not the pot.
- **Arc:** **2** he tastes the stalls on the square and offers a turn. **4** he asks what this needs, twice. **6** a stew taught by
  sound and colour. **8** he tells the player why he asks. Hattie has known for a year. **10** something very burnt, and he can
  taste it.

### Pim, their daughter _(built)_

- **Wants, hides:** to go first. Hides that she cannot swim.
- **Talks:** loud, breathless, in dares and rules made up on the spot. Never says please in time.
- **With the player:** a big slow person to beat, then a judge, then the one who holds the other end of the rope.
- **Runs through:** "that doesn't count". She is first over the bridge in note 144.
- **Arc:** **2** a game with one rule more each turn (built seed). **4** a plate of kale as a dare. **6** the stepping stones, and
  she sends the player first. **8** why. **10** she puts her face in the water, for nobody, and the player sees it by luck.

### Aurelle, the healer _(built, candidate)_

- **Wants, hides:** to be quick enough. An elf forgets how short a while is, and she has been late once.
- **Talks:** low, exact, no word wasted. Says when a thing will heal to the day. Never says "soon".
- **With the player:** a patient, a gatherer, a colleague, somebody whose years she has begun to count.
- **Runs through:** she looks at hands before faces.
- **Arc:** **2** an evening herb on the bank. **4** rain, a cough and a waiting room of people who only want to talk. **6** a broth
  that needs one thing more. **8** the drawer of notes on people, and the ones that end. **10** she says "today" and has never
  said it before.

### Dunmar, the librarian _(built, candidate)_

- **Wants, hides:** every book on its shelf. Hides that the longest overdue book in the valley is his.
- **Talks:** dry, whole sentences, footnotes. Precise to the point of comedy. Never guesses: he "has not established".
- **With the player:** a suspect, a witness, a name in good standing, an accomplice.
- **Runs through:** the fines tin. The pages of note 144.
- **Arc:** **2** a book is missing and he suspects a thief. **4** rain through the roof, and the order in which he saves things. **6**
  the favour ledger, and where the player stands. **8** the missing book is under his own pillow, nineteen years, because he
  took out its last leaf, which is bad. **10** he pays the fine, in small coin, and asks for company while he reads.

### Tilda, the carpenter _(built)_

- **Wants, hides:** a job done once. Hides that her own roof leaks over the bed.
- **Talks:** dry, practical, in measurements. A pause before the joke. Never says a thing is pretty. "It's square."
- **With the player:** a pair of hands, a client, a person who can hold a level, somebody she lets see the bucket.
- **Runs through:** a pencil behind each ear. Rufus's joints, which she mends after he has gone to bed.
- **Arc:** **2** a beam is stuck. **4** wood in the soup, and it is Rufus's fault. **6** drafts for the player's farm, one drawn too
  well. **8** the room she drew for her own house when she was twenty. **10** she leaves a joint of Rufus's as it is.

### Rufus, her partner _(built)_

- **Wants, hides:** to make a bird that anyone can name. Hides that he knows who mends his joints.
- **Talks:** cheerful, a story in every plank, laughs at his own. Never hurt, or never says so.
- **With the player:** a guesser of birds, a fellow bad fisher, the keeper of what he knows.
- **Runs through:** shavings. The bird is never the bird you say.
- **Arc:** **2** which bird is it. **4** a pie with a peg left in it. **6** a fine account of where he caught nothing. **8** he goes back for
  his hat one night and sees Tilda's lamp in the shop. He has put bad joints in on purpose ever since. **10** a bird. It is a wren, and it could not be
  anything else.

### Wren, their daughter _(built)_

- **Wants, hides:** to be higher than everybody. Hides that getting down is the hard part.
- **Talks:** little, from above, in facts. Never explains how she got there.
- **With the player:** a ladder, a safe place for a secret, somebody to climb down to.
- **Runs through:** bits in her hair. She counts eggs, feathers and rungs.
- **Arc:** **2** up a tree and cannot get down. **4** a meal lifted on a string. **6** a nest, and it is a secret. **8** the nest is empty and
  she thinks it is because she told. **10** she has built a way up that other people can use.

### Cuthbert, the reeve _(built)_

- **Wants, hides:** to do it properly. Hides that he has never known what half of it is for.
- **Talks:** formal, "one does", small bows inside the sentence. Undone by cake. Never says "I" when "one" will do.
- **With the player:** an applicant, a colleague at lunch, a witness, somebody he takes his chain off for.
- **Runs through:** a letter in his breast pocket. The lamp, filled at dusk and dawn.
- **Arc:** **2** lunch, exactly at noon, and the hall's progress in triplicate. **4** honey and leeks, which he believes is a sauce. **6** the
  founding of the valley, by Master Plum's version, with full confidence. **8** the letter is his resignation, and he has
  written it every winter, thirteen of them. **10** it does very well to wrap a cake in.

### Cordelia, the hat-maker _(candidate, built)_

- **Wants, hides:** to be looked at. Hides that no hat in the shop was ever made for her.
- **Talks:** bright, quick, all adjectives, a finger under your chin. Never says a hat is plain. "It is waiting."
- **With the player:** a head, a customer for a machine, an opinion she asks for twice, a mirror.
- **Runs through:** pins in her mouth. She tells people's fortunes from their brims.
- **Arc:** **2** the right hat for the player's face. **4** the machine (built seed, opens tailoring). **6** a festival hat, and the player
  picks the trim. **8** she is caught bareheaded, and Barnaby's drawing of her so is on the wall. **10** she makes one for
  herself and asks the player to put it on her.

### Barnaby, her brother _(candidate, built)_

- **Wants, hides:** to be taken for a fool. Hides a book of drawings that are not jokes.
- **Talks:** in feints. Agrees with everything, wrongly. Never answers straight, until he does.
- **With the player:** a model in the wrong hat, a partner in crime, an audience, a page he has started seventeen times.
- **Runs through:** the pencil in his hatband. Cordelia always knows, and lets him.
- **Arc:** **2** the player drawn in the wrong hat. **4** a pie with wine in it, and then a pie without the pie. **6** a prank on Cordelia
  that she has already heard about. **8** the player opens the wrong book: everyone in the valley, bareheaded, as they are.
  **10** the page he cannot get right, and he puts the pencil down.

### Linnet, of the inn _(candidate, built)_

- **Wants, hides:** to have been everywhere. Hides that she has never been past the last field.
- **Talks:** fast, one sentence running into the next, already leaving. Never finishes a cup of tea.
- **With the player:** somebody to beat, to copy, to stop for.
- **Runs through:** a packed bag under the counter. Thistle, who shares the burrow, knows and has said nothing.
- **Arc:** **2** a race, and she starts early. **4** porridge eaten standing. **6** a day in the player's boots, and she is asleep by noon. **8** the
  bag, and why it is always put back. **10** she walks. The length of the
  inn, slowly, on purpose, in company.

### Thistle, of the inn _(candidate, built)_

- **Wants, hides:** to write one true page. Hides the book under the counter, and later that it is hers.
- **Talks:** soft, a beat late, answers the question before last. Never raises her voice: she lowers it.
- **With the player:** somebody who did not tell, a listener, a first reader.
- **Runs through:** a finger kept in a page. The novel with its last leaf gone (Dunmar has the leaf). She reads
  his own copy, from under his cushion, and thinks it belongs to nobody.
- **Arc:** **2** a book hidden under a counter. **4** rain, a kitchen, and a burnt pan at the good part. **6** a poem read to the river: verse 4
  of `song-place`. **8** she has written the missing last leaf herself. **10** a book with nothing in it yet, and the player on
  page one.

### Hester, of the retired couple

- **Wants, hides:** the news. Hides the few things she has never passed on, which are the real ones.
- **Talks:** warm, sideways, "I say nothing". Needles going. Never tells the same scandal the same way.
- **With the player:** a source, then a niece or nephew, then the keeper of one secret.
- **Runs through:** the knitting, which is always for somebody she is cross with.
- **Arc:** **2** a bench, wool to hold, and questions. **4** a plate sent to a neighbour she is not speaking to. **6** a scandal about Walter,
  and it is that he is kind. **8** what she did not tell, and whom it saved. **10** she drops a stitch on purpose, so there will
  be a reason to come back.

### Walter, her husband

- **Wants, hides:** to be asked. Hides the true stories, which are short.
- **Talks:** long, level, not a smile. Every fish has a name. Never says a tale is a tale.
- **With the player:** an audience, a net holder, a drinking companion, somebody to hold the ladder.
- **Runs through:** the knife he cuts the hall's yearly notch with, used meanwhile for string and cheese.
- **Arc:** **2** the one that got away. **4** the one that did not, and it is small. **6** a lucky lure that has never caught a thing. **8** a true story
  in four sentences, about a night on the hall roof. **10** somebody will have to hold the lamp for the notch one day, and
  he asks as if it were about fishing.

### Toby, their grandson

- **Wants, hides:** to show you. Hides that he is waiting for the post. His mother works a barge far down the river and
  writes (new here: no earlier note names his parents).
- **Talks:** whispers, then one very clear question. Never says goodbye. He is simply gone.
- **With the player:** somebody to stand near, then beside.
- **Runs through:** a pocket with something alive in it. The acorn cap.
- **Arc:** **2** a beetle. **4** a pie for the beetle. **6** a shell that nobody has seen. **8** a letter he has not opened, because then it will be read.
  **10** he shouts something across the river, and somebody on a barge shouts back.

### Rushie, the fisher _(candidate)_

- **Wants, hides:** company. Hides it by laughing. The hut has two chairs, and one is her gran's.
- **Talks:** easy, salty, teases, laughs before the end of the joke. Never says she is alone. "Plenty of gulls."
- **With the player:** a landlubber, a bad mate, a good mate, a person she can be quiet with.
- **Runs through:** the laugh. Verse 3 of `song-place` is her gran's.
- **Arc:** **2** a line in such a tangle that it has caught her. **4** mackerel, and the gull that has a share. **6** the best place in the delta, at
  dusk. **8** the first scene in which she does not laugh. It is her gran's day. **10** the second chair, moved to face the other.

### Thalwen, the sea elf _(candidate)_

- **Wants, hides:** to know what she has left to do. Hides nothing. She says so, very politely, and drifts.
- **Talks:** dreamy, courteous, old-fashioned. "Before I go." "Tomorrow, perhaps." Never notices she has stayed.
- **With the player:** an authority on trees, a guest, a listener, the reason there are two cups.
- **Runs through:** the half-packed trunk and its cups. Nothing here may settle her errand (note 09: ring 2).
- **Arc:** **2** what is a tree. **4** razor clams served as she thinks land people serve them. **6** `song-tide`, all of it, and the tide
  answers. **8** she unpacks something to show the player, and it does not go back in. **10** she unpacks the second cup, and
  says that she is leaving tomorrow, perhaps.

### Aldreth, called Lane

- **Wants, hides:** one night without listening. Hides everything else, and is civil about it.
- **Talks:** dry, brief, kind. Answers what was asked and no more. Never says "we".
- **With the player:** a pair of hands, a table shared, somebody who does not ask. That is why she stays longer.
- **Runs through:** she always sits facing the door. She does not explain, and no scene may.
- **Arc:** **2** one bag of the post, and it is heavier than it looks. **4** an egg and a potato, any road, any weather. **6** what carrying costs:
  birthdays, mostly. **8** Hattie has put up a hook with her name on it, and she does not know what to hang there. **10** she is
  late. She slept. The whole inn walks on its toes.

## For the next batch

- **Left:** nobody. What follows holds for any later scene.
- **Said in batch two, so it holds:** Odette's shop opened twelve years ago, and Hester bought the first jar out of
  kindness. Oriel owes for one sack of beans. Dorrie puts her bread money in the till so that the books agree, and
  Odette does not know. Odette has always known that Dorrie gets up at one. Fitch is six. Pim had a frog. Alder came on
  the cart nine years ago. Bramwell's father made a peg of the best iron in the shop. Hester found Hattie in tears in
  her first winter and has never told it. Hattie has now sat down, once.
- **Said in batch three:** Podge lost his taste two winters ago, and at 10 he tastes something burnt. Hattie salts his
  pots. Pim went in the river, told her mother it was rain, and now does ten under water. Aurelle was fourteen years
  late to a basket maker. Dunmar's book is "The Widow's Goat"; the goat comes home on the last leaf, and he does not
  say where that leaf is. Tilda has mended Rufus's joints for sixteen years. Rufus puts the bad ones in so that she has
  something to come down for, and she does not know. Walter and Hester sit at the healer's on every wet morning.
- **Said in batch four:** Wren's tree has thirteen rungs, put there for other people. The wren's nest in the reeve's
  bucket held five. The mule was called Gerald. Cuthbert has written thirteen resignations and has nineteen keys and
  eighteen doors; he says "I" once, at 10, and nowhere else. Barnaby's real drawings are bareheaded, and Cordelia's
  hangs behind a calendar. She has a wooden block of every head in the valley. Linnet has never been past the last gate,
  and Thistle changes the apple in her bag. Thistle reads Dunmar's book from under his cushion without knowing whose it
  is, and has written sixty leaves past the end of it. Verse 4 was in the lid of the flour bin.
- **Said in batch five:** Toby's mother is Hester and Walter's daughter. She is on the barges, she signs "Love to
  Gerald", and Gerald is the reedling. Walter hooks Gerald on Toby's line every week, as he did for her, and she never
  let on. Twenty years ago Hester hid a girl with a baby by talking for four hours at the man who was looking for her;
  Walter thinks the girl was a cousin. Hester leaves a hole in everything she knits. There were seven at the table when
  Walter was six. He was on the hall roof the night it went, and his father held him by the coat. He has asked the
  player to hold the lamp for the notch. Toby reads his mother's letters one word a day. Rushie's gran never got to the
  end of the rope joke, and at 10 Rushie has the end. Thalwen's trunk no longer shuts. Lane cannot hang anything on her
  hook yet, she has missed a few birthdays, and she has slept through one night at the inn.
- **`song-tide`** is sung whole in `thalwen-shore-6`, word for word as in `songs.json`. Change both or neither.
- **Hats and height.** A scene may use `hat` (a colour, or none to take it off) and `lift` (up a tree; a pose stays up
  there). Cordelia and Barnaby wear a hat in their scenes, so that bareheaded can be seen.
- **Water.** People may `hop` onto a stepping stone: a `doorstop` prop and a mark named `<place>_stone_<x>_<y>`, which
  the stage test lets stand in the river. They come back to the bank by a `hop` too, never a `walk`.
- **Numbers wear out.** Nine and eleven are used up (toadstools, customs, the mine board, Alder's slug). Pick others.
- **Endings used:** wanting a given thing back (Fitch), a price put on what is not for sale (Odette), asleep on somebody
  (Dilly, Dorrie), "say nothing" (Bramwell, Rufus), a catch phrase
  turned over (Pim, Tilda), a wrong answer that covers a right one (Thistle), "leave it" (Cordelia), a
  thing that floats off (Walter 2, Rushie 2, Thalwen 4 and 10). Do not end that
  way again.
- **A third person helps.** The best of batch two have somebody walk in near the end who has not understood. Any
  villager may be placed. `hide` them when they leave.

## Do they agree

- **Odette, Dorrie, Fitch:** Odette's hidden kindness (8) is the mistake Dorrie finds (6). Fitch gets it from both.
- **Hattie, Podge, Pim:** Hattie knows about his tongue before he tells (8), and says so at her own 10 with one look.
- **Tilda, Rufus, Wren:** he knows (8), she stops (10). Neither tells the other, and Wren, from above, has seen both.
- **Hester, Walter, Toby:** her scandal (6) is Gerald and the bucket, because `tale-plate` told the notch first. The
  notch comes back at his 10. The mother is in Hester's 6 and 10 and in Toby's 8 and 10, and is never seen.
- **Hattie, Aldreth:** Hattie has put up the hook (8) and laid the candle (6). Lane never says why she faces the door.
- **Cordelia, Barnaby:** the drawing at her 8 is from the book the player opens at his 8. Either may come first.
- **Dunmar, Thistle:** the last leaf he keeps (8) and the one she writes (8). They never find out in these scenes.
- **Linnet, Thistle:** friends who share a burrow. Neither scene hints at more, and both may be courted.
- **Korvi, Bramwell:** she makes his frames (his 10) and never mentions it in hers.
- **Marl, Dunmar, Korvi:** three dwarves, no shared phrase. Marl waits, Dunmar cites, Korvi decides.
- **Near twins to keep apart:** forgetting (Rosmarin) and tasting (Podge), both told sideways, but hers is long and his is
  a year old. Counting: Maren counts people, Hattie plates, Rosmarin nothing that comes out right.

## Names of the heart gifts

The names of the 8 and 10 heart gifts, as they stand in `furniture.json` (with a line of description, shown in the item
tip) and `hats.json`. Ids stay `<person>-token` and `<person>-ribbon`. A name must make sense in the pack on its own, and
agree with what the scene says about the thing.

| Person | Keepsake at 8 | Ribbon at 10 |
| --- | --- | --- |
| Rosmarin | Half a Tally Stick | Rosmarin's Hat Ribbon |
| Old Greencoat | The Third Cup | Greencoat Lining |
| Dilly | Thursday's Quiet Bell | Second Prize Ribbon |
| Korvi | Korvi's First Nail | The Hammer Cord |
| Marl | Very Small Crown Stone | First Yard of Line |
| Maren | A Peg with a Turnip | Maren's Hand Wrap |
| Odette | An Inch of Pencil | Ribbon, Forty Gold |
| Dorrie | The Night Lamp | First Apron String |
| Fitch | Thing from a Pocket | Parcel Ribbon |
| Alder | The Plum Pot | Young Tree Tie |
| Bramwell | Best Hinge This Month | Old Apron Lace |
| Hattie | The OPEN Card | Hattie's Apron String |
| Podge | The Apron Spoon | Roasting String |
| Pim | One End of a Rope | River Root Ribbon |
| Aurelle | The Right Bottle | Bandage Tie |
| Dunmar | Board from the Gap | Page 211 Marker |
| Tilda | Plan of an Unbuilt Room | Plumb Line Cord |
| Rufus | The First Chair Leg | First Knife Cord |
| Wren | Nest from the Bucket | Branch Marker |
| Cuthbert | The Nineteenth Key | The 'Urgent' Ribbon |
| Cordelia | Cordelia's Hat Block | Matching Hat Strip |
| Barnaby | Hat with Nobody in It | Barnaby's Hatband |
| Linnet | Map as Far as the Gate | Linnet's Hair Ribbon |
| Thistle | Thistle's Blotter | Thistle's Page Marker |
| Hester | A Mitten, Too Small | Edging with a Loose End |
| Walter | One Coat Button | Lamp Holder's String |
| Toby | Stamp with a Boat | Bit of Barge Rope |
| Rushie | Gran's Fishing Float | Line from the Tangle |
| Thalwen | The Trunk Key | Wrapping off a Cup |
| Aldreth | The Old Bag Strap | Post Bundle Tie |
