# Audio licence ledger

Every third party audio file shipped in `public/audio/` has a row here. Licence bar: CC0 or CC-BY. A
CC-BY file is also named in the Options credits (`src/content/audio-credits.json`, written by
`scripts/audio/credits.mjs`). No Stardew audio (ADR 0002 and ADR 0017).

Nobody has listened to these files before they were built in: they were chosen from the source's own
title and description, measured, and looked at as waveforms and spectrograms. Audition them with
`audio.html` and swap any that do not fit.

## Music

The CC0 tracks came from OpenGameArt pages (2026-11-21). The CC-BY tracks are by Kevin MacLeod; the
licence page <https://incompetech.com/music/royalty-free/licenses/> gives the Creative Commons
Attribution 4.0 choice (read 2026-12-25). All tracks are cut to a loop and levelled.

| File | Title | Author | Licence | Source URL |
| --- | --- | --- | --- | --- |
| music/summer.ogg | RPG Overworld (2 Whimsical RPG Themes) | KarateStudios | CC0 | <https://opengameart.org/content/2-whimsical-rpg-themes> |
| music/interior.ogg | A Small Fire Will Do (calming loop) | Trex0n | CC0 | <https://opengameart.org/content/a-small-fire-will-do-calming-loop> |
| music/village.ogg | RPG Town (2 Whimsical RPG Themes) | KarateStudios | CC0 | <https://opengameart.org/content/2-whimsical-rpg-themes> |
| music/woods.ogg | Beautiful Forest (Orchestra) | nene | CC0 | <https://opengameart.org/content/beautiful-forest-orchestra> |
| music/fall.ogg | Apple Cider (loop) | Zane Little Music | CC0 | <https://opengameart.org/content/apple-cider-juiced> |
| music/beach.ogg | Bossa Town | KarateStudios | CC0 | <https://opengameart.org/content/bossa-town> |
| music/winter.ogg | Bluebonnet in B Major (looped) | Kistol | CC0 | <https://opengameart.org/content/bluebonnet> |
| music/spring.ogg | Daisy | Kistol | CC0 | <https://opengameart.org/content/daisy> |
| music/title.ogg | Catmint in C Major (looped) | Kistol | CC0 | <https://opengameart.org/content/catmint> |
| music/rain.ogg | Vaporware (Calm Piano 1) | cynicmusic | CC0 | <https://opengameart.org/content/calm-piano-1-vaporware> |
| music/night.ogg | Another August | cynicmusic | CC0 | <https://opengameart.org/content/another-august> |
| music/bundle.ogg | Victory (Apple Cider Juiced) | Zane Little Music | CC0 | <https://opengameart.org/content/apple-cider-juiced> |
| music/mines.ogg | Night Cave | Kevin MacLeod (incompetech.com) | CC-BY 4.0 | <https://incompetech.com/music/royalty-free/mp3-royaltyfree/Night%20Cave.mp3> |
| music/festival.ogg | Thatched Villagers | Kevin MacLeod (incompetech.com) | CC-BY 4.0 | <https://incompetech.com/music/royalty-free/mp3-royaltyfree/Thatched%20Villagers.mp3> |
| music/night-market.ogg | Enchanted Valley | Kevin MacLeod (incompetech.com) | CC-BY 4.0 | <https://incompetech.com/music/royalty-free/mp3-royaltyfree/Enchanted%20Valley.mp3> |
| music/heart-event.ogg | Midnight Tale | Kevin MacLeod (incompetech.com) | CC-BY 4.0 | <https://incompetech.com/music/royalty-free/mp3-royaltyfree/Midnight%20Tale.mp3> |
| music/wedding.ogg | Canon in D for Two Renaissance Harps | Kevin MacLeod (incompetech.com) | CC-BY 4.0 | <https://incompetech.com/music/royalty-free/mp3-royaltyfree/Canon%20in%20D%20for%20Two%20Renaissance%20Harps.mp3> |
| music/fishing.ogg | Morning | Kevin MacLeod (incompetech.com) | CC-BY 4.0 | <https://incompetech.com/music/royalty-free/mp3-royaltyfree/Morning.mp3> |

## Recordings: effects, ambience and sampled instruments

All sources below are Freesound recordings, taken from FSD50K (Fonseca et al., "FSD50K: an Open Dataset
of Human-Labeled Sound Events", <https://zenodo.org/records/4060432>, the collection as a whole CC-BY
4.0). Title, author and licence are copied from the clip list in that dataset (read 2026-12-25), which
names the licence of every clip; the Freesound pages themselves were not opened, because Freesound does
not allow automated clients. CC-BY 3.0: <https://creativecommons.org/licenses/by/3.0/>. Every recording
is changed: cut, filtered, levelled, and most are mixed with others (`scripts/audio/recorded.mjs`).
Harp, marimba, glockenspiel, recorder and log drum are single notes that play our own short tunes.

<!-- recordings: written by scripts/audio/ledger.mjs -->

| Files | Title | Author | Licence | Source URL |
| --- | --- | --- | --- | --- |
| sfx/craft.tap\_1.ogg, sfx/craft.tap\_2.ogg, sfx/craft.tap\_3.ogg, sfx/craft.done.ogg | hammering 2.wav | cognito perceptu | CC0 | <https://freesound.org/s/17012/> |
| sfx/animal.baa\_1.ogg | sheep\_1-2.aif | ftha | CC0 | <https://freesound.org/s/28326/> |
| sfx/fish.cast.ogg, sfx/combat.swing\_1.ogg | swish Bamboo pole w insect net 04.wav | ra\_gun | CC0 | <https://freesound.org/s/75536/> |
| sfx/tool.swing\_1.ogg | swish Bamboo pole w insect net 08.wav | ra\_gun | CC0 | <https://freesound.org/s/75540/> |
| sfx/tool.swing\_2.ogg | swish Bamboo pole w insect net 09.wav | ra\_gun | CC0 | <https://freesound.org/s/75541/> |
| sfx/tool.swing\_3.ogg | swish Bamboo pole w insect net 10.wav | ra\_gun | CC0 | <https://freesound.org/s/75542/> |
| sfx/clock.chime.ogg | clockchime2.aif | slumbermonkey | CC0 | <https://freesound.org/s/84461/> |
| sfx/cart.goat\_3.ogg | Goat 1 (C).wav | confusion\_music | CC-BY 3.0 | <https://freesound.org/s/103410/> |
| sfx/animal.baa\_2.ogg | Goat 2 (D).wav | confusion\_music | CC-BY 3.0 | <https://freesound.org/s/103411/> |
| sfx/animal.baa\_3.ogg | Goat 3 (C).wav | confusion\_music | CC-BY 3.0 | <https://freesound.org/s/103412/> |
| sfx/cart.goat\_1.ogg | Goat 4 (C).wav | confusion\_music | CC-BY 3.0 | <https://freesound.org/s/103413/> |
| sfx/cart.goat\_2.ogg | Goat 5 (C).wav | confusion\_music | CC-BY 3.0 | <https://freesound.org/s/103414/> |
| sfx/door.close\_1.ogg | Door close.wav | soundmary | CC0 | <https://freesound.org/s/117614/> |
| sfx/lantern.moth.ogg | Bird Wings.aif | TOC1 | CC0 | <https://freesound.org/s/120107/> |
| sfx/animal.cluck\_3.ogg | 20110503\_clucking.00.wav | dobroide | CC-BY 3.0 | <https://freesound.org/s/120582/> |
| sfx/festival.cheer\_1.ogg | Small Crowd Applause 1 | snakebarney | CC0 | <https://freesound.org/s/138113/> |
| sfx/bomb.fuse.ogg | fuse2.wav | j1987 | CC0 | <https://freesound.org/s/140715/> |
| sfx/enemy.hurt\_1.ogg, sfx/enemy.hurt\_2.ogg, sfx/enemy.hurt\_3.ogg | Squelch\_4.wav | Adam\_N | CC0 | <https://freesound.org/s/148972/> |
| sfx/door.open\_2.ogg, sfx/door.close\_2.ogg, sfx/door.shop.ogg | Light Hollow Wooden Door Open Close.wav | SpliceSound | CC0 | <https://freesound.org/s/153558/> |
| sfx/festival.cheer\_2.ogg | Cheerful clapping, laughing crowd's applause | qubodup | CC-BY 3.0 | <https://freesound.org/s/160512/> |
| sfx/fish.cast.ogg, sfx/fish.reel\_1.ogg, sfx/fish.reel\_2.ogg, sfx/machine.start.ogg | Wind-up4.aif | timgormly | CC0 | <https://freesound.org/s/162804/> |
| sfx/fish.reel\_3.ogg, sfx/lantern.lever.ogg, sfx/cart.track-swing.ogg, sfx/cart.post.ogg | Wind-up3.aif | timgormly | CC0 | <https://freesound.org/s/162807/> |
| sfx/mine.geode.ogg, sfx/lantern.crack\_1.ogg, sfx/lantern.crack\_2.ogg, sfx/cart.chain-snap.ogg | Crack of branch 3.wav | Adam\_N | CC0 | <https://freesound.org/s/164472/> |
| sfx/tool.fill.ogg | Water\_drop\_3.wav | Adam\_N | CC0 | <https://freesound.org/s/166315/> |
| sfx/fish.bite.ogg | Water\_drop\_2.wav | Adam\_N | CC0 | <https://freesound.org/s/166316/> |
| sfx/fish.cast.ogg, sfx/lantern.oil\_1.ogg, sfx/lantern.oil\_2.ogg | Water\_drop\_1.wav | Adam\_N | CC0 | <https://freesound.org/s/166317/> |
| sfx/mine.rock\_1.ogg, sfx/mine.rock\_2.ogg, sfx/mine.rock\_3.ogg | concrete footstep 1 | Yoyodaman234 | CC0 | <https://freesound.org/s/166509/> |
| sfx/money.sell\_3.ogg | coin2.wav | Skirox | CC0 | <https://freesound.org/s/167564/> |
| sfx/crop.harvest\_1.ogg, sfx/crop.harvest\_2.ogg, sfx/crop.harvest\_3.ogg | Snapping Carrot.wav | ABouch | CC0 | <https://freesound.org/s/174941/> |
| sfx/animal.moo\_1.ogg, sfx/animal.moo\_2.ogg | Cow moos | josephsardin | CC0 | <https://freesound.org/s/177253/> |
| sfx/animal.chirp\_1.ogg, sfx/animal.chirp\_2.ogg | bird chirps5.wav | keweldog | CC0 | <https://freesound.org/s/184870/> |
| sfx/step.sand\_1.ogg, sfx/step.sand\_2.ogg, sfx/step.sand\_3.ogg, sfx/step.sand\_4.ogg | Foley Snow Footsteps .wav | jamesrodavidson | CC0 | <https://freesound.org/s/187381/> |
| sfx/weather.thunder\_1.ogg | 6th May 2013 distant thunder | csengeri | CC0 | <https://freesound.org/s/187772/> |
| sfx/lantern.lamp.ogg | match strike.wav | vedas | CC0 | <https://freesound.org/s/189299/> |
| sfx/combat.swing\_2.ogg | MXL993\_Yarstick\_Swoosh\_1.wav | Wdfourtee | CC0 | <https://freesound.org/s/192053/> |
| sfx/combat.swing\_3.ogg | MXL993\_Yarstick\_Swoosh\_6.wav | Wdfourtee | CC0 | <https://freesound.org/s/192054/> |
| sfx/weather.thunder\_2.ogg | Distant Thunder.wav | sarson | CC0 | <https://freesound.org/s/195522/> |
| ambient/crickets.ogg | Soft, Chilled Crickets Field Recording | rayjensen | CC0 | <https://freesound.org/s/202749/> |
| sfx/step.water\_1.ogg | Footsteps\_Water\_Light\_002.wav | duckduckpony | CC-BY 3.0 | <https://freesound.org/s/204013/> |
| sfx/step.water\_2.ogg | Footsteps\_Water\_Light\_001.wav | duckduckpony | CC-BY 3.0 | <https://freesound.org/s/204014/> |
| sfx/step.water\_3.ogg | Footsteps\_Water\_Light\_004.wav | duckduckpony | CC-BY 3.0 | <https://freesound.org/s/204017/> |
| sfx/tool.water\_1.ogg, sfx/tool.water\_3.ogg | Water Splash 2 | qubodup | CC-BY 3.0 | <https://freesound.org/s/210427/> |
| sfx/tool.water\_2.ogg, sfx/sprinkler.run.ogg | Water Splash 1 | qubodup | CC-BY 3.0 | <https://freesound.org/s/210428/> |
| sfx/wedding.bells.ogg | Church Clock Strikes 1.wav | JarredGibb | CC0 | <https://freesound.org/s/219047/> |
| sfx/mine.stairs.ogg | Stairs.wav | LukeUPF | CC0 | <https://freesound.org/s/233065/> |
| sfx/animal.cluck\_1.ogg | Chicken - Buck - 96kHz.wav | JarredGibb | CC0 | <https://freesound.org/s/233093/> |
| sfx/animal.cluck\_2.ogg | Chicken - Buck 2 - 96kHz.wav | JarredGibb | CC0 | <https://freesound.org/s/233097/> |
| sfx/animal.moo\_3.ogg | Cow - Moan 1 - 96kHz.wav | JarredGibb | CC0 | <https://freesound.org/s/233141/> |
| sfx/animal.oink\_2.ogg | Pig - Snort 1 - 96kHz.wav | JarredGibb | CC0 | <https://freesound.org/s/233147/> |
| sfx/animal.oink\_1.ogg, sfx/animal.oink\_3.ogg | Pig - Multiple Snorts 2 (2 pigs) - 96kHz.wav | JarredGibb | CC0 | <https://freesound.org/s/233183/> |
| sfx/lantern.oil\_1.ogg, sfx/lantern.oil\_2.ogg | glass jar\_tap\_knuckle.wav | ekfink | CC0 | <https://freesound.org/s/235496/> |
| sfx/forage.pick\_1.ogg, sfx/forage.pick\_3.ogg, sfx/enemy.die\_1.ogg, sfx/cart.win.ogg | Crumple Dry Leaf 2 | elliotlp | CC0 | <https://freesound.org/s/235754/> |
| sfx/forage.pick\_2.ogg, sfx/enemy.die\_2.ogg | Crumple Dry Leaf 1 | elliotlp | CC0 | <https://freesound.org/s/235755/> |
| sfx/bomb.boom.ogg | Thunder Powerful (mono) | Samulis | CC0 | <https://freesound.org/s/242013/> |
| sfx/festival.start.ogg, sfx/cart.life.ogg, sfx/cart.win.ogg, sfx/cart.cellar.ogg, music/runaway-cart.ogg | Alto Recorder B5 | Samulis | CC0 | <https://freesound.org/s/242024/> |
| sfx/festival.start.ogg, sfx/cart.win.ogg, music/runaway-cart.ogg | Alto Recorder D6 | Samulis | CC0 | <https://freesound.org/s/242027/> |
| sfx/cart.life.ogg, sfx/cart.over.ogg, music/runaway-cart.ogg | Alto Recorder C5 | Samulis | CC0 | <https://freesound.org/s/242030/> |
| sfx/cart.over.ogg | Alto Recorder G4 | Samulis | CC0 | <https://freesound.org/s/242035/> |
| sfx/enemy.die\_1.ogg, sfx/enemy.die\_2.ogg, sfx/lantern.flame-out.ogg | blowing out candle.wav | Reitanna | CC0 | <https://freesound.org/s/242867/> |
| sfx/weather.thunder\_3.ogg | Rain Distant Thunder | GeronimoGeronimo | CC0 | <https://freesound.org/s/243757/> |
| sfx/tool.scythe\_1.ogg, sfx/tool.scythe\_2.ogg, sfx/tool.scythe\_3.ogg | swish twig.wav | blukotek | CC0 | <https://freesound.org/s/254866/> |
| sfx/tree.fall.ogg | Tree stump breaks and falls.wav | speedygonzo | CC-BY 3.0 | <https://freesound.org/s/257650/> |
| sfx/day.start.ogg | Rooster - single cry.wav | luckylittleraven | CC0 | <https://freesound.org/s/268018/> |
| ambient/waves.ogg | sea waves beach Poland Sopot | blukotek | CC0 | <https://freesound.org/s/276535/> |
| sfx/cart.chain-snap.ogg | Metallic\_Chain\_Dropping\_Onto\_Wood.wav | mickyman5000 | CC0 | <https://freesound.org/s/340534/> |
| sfx/item.drop.ogg, sfx/world.place\_1.ogg, sfx/world.place\_2.ogg, sfx/world.place\_3.ogg, sfx/money.bin.ogg, sfx/machine.start.ogg, sfx/bundle.item.ogg, sfx/lantern.lever.ogg, sfx/cart.track-swing.ogg, sfx/cart.chain\_1.ogg, sfx/cart.chain\_2.ogg, sfx/cart.crash.ogg | Hollow\_Thuds\_Many.wav | mickyman5000 | CC0 | <https://freesound.org/s/340567/> |
| sfx/cart.goat-offended.ogg | goat bleat 01.wav | klankbeeld | CC-BY 3.0 | <https://freesound.org/s/343025/> |
| sfx/gift.give.ogg, sfx/mail.ogg | Opening\_Letter.wav | kmyers1316 | CC0 | <https://freesound.org/s/344597/> |
| sfx/combat.hit\_2.ogg, sfx/player.hurt\_1.ogg, sfx/player.hurt\_2.ogg, sfx/player.hurt\_3.ogg, sfx/player.die.ogg | Body fall\_04.wav | Adam\_N | CC0 | <https://freesound.org/s/346692/> |
| sfx/combat.hit\_1.ogg | PUNCH-BOXING-02.wav | newagesoup | CC0 | <https://freesound.org/s/348243/> |
| sfx/cart.land-hard.ogg, sfx/cart.crash.ogg | Clatter wood\_07.wav | Adam\_N | CC0 | <https://freesound.org/s/349268/> |
| sfx/cart.crash.ogg | Clatter wood\_11.wav | Adam\_N | CC0 | <https://freesound.org/s/349273/> |
| sfx/tool.hoe\_1.ogg, sfx/tool.hoe\_2.ogg, sfx/tool.hoe\_3.ogg, sfx/crop.plant\_1.ogg, sfx/crop.plant\_2.ogg, sfx/crop.plant\_3.ogg, sfx/step.dirt\_1.ogg, sfx/step.dirt\_2.ogg, sfx/step.dirt\_3.ogg, sfx/step.dirt\_4.ogg, sfx/lantern.land\_1.ogg, sfx/lantern.land\_2.ogg, sfx/lantern.land\_3.ogg | Footsteps\_6\_Dirt\_shoe.wav | monte32 | CC0 | <https://freesound.org/s/353799/> |
| sfx/ui.close.ogg, sfx/ui.error.ogg, sfx/fish.bite.ogg, sfx/chest.close.ogg, sfx/lantern.lever.ogg, sfx/cart.hop\_1.ogg, sfx/cart.hop\_2.ogg, sfx/cart.land\_1.ogg, sfx/cart.land\_2.ogg, sfx/cart.land\_3.ogg, sfx/cart.land-smooth.ogg, sfx/cart.track-swing.ogg, sfx/cart.wheel-water\_1.ogg, sfx/cart.wheel-water\_2.ogg, sfx/cart.crash.ogg, music/runaway-cart.ogg | Wood Knock | Mrguff | CC0 | <https://freesound.org/s/369710/> |
| sfx/door.locked.ogg | door\_rattle\_04.mp3 | smokenweewALT | CC0 | <https://freesound.org/s/370732/> |
| sfx/machine.done.ogg, sfx/lantern.moth.ogg, sfx/lantern.life.ogg, sfx/lantern.lamp.ogg, sfx/lantern.all-lamps.ogg, music/lantern-box.ogg | Glockenspiel - C5 (glock\_medium\_C5.wav) | Samulis | CC0 | <https://freesound.org/s/373364/> |
| sfx/ui.levelup.ogg, sfx/mine.geode.ogg, sfx/bundle.complete.ogg | Glockenspiel - C6 (glock\_medium\_C6.wav) | Samulis | CC0 | <https://freesound.org/s/373365/> |
| sfx/mine.geode.ogg, sfx/bundle.complete.ogg, sfx/gift.loved.ogg, sfx/heart.up.ogg, sfx/marriage.accept.ogg, sfx/lantern.moth.ogg, sfx/lantern.lamp.ogg, sfx/lantern.all-lamps.ogg, sfx/achievement.ogg, music/lantern-box.ogg | Glockenspiel - F#5 (glock\_medium\_G5.wav) | Samulis | CC0 | <https://freesound.org/s/373368/> |
| sfx/event.start.ogg, music/lantern-box.ogg | Harp - A2 (KSHarp\_A2\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373555/> |
| sfx/bundle.complete.ogg, sfx/gift.loved.ogg, sfx/heart.up.ogg, sfx/event.start.ogg, sfx/marriage.accept.ogg, sfx/lantern.life.ogg, sfx/lantern.lamp.ogg, sfx/lantern.out-of-lives.ogg, sfx/lantern.all-lamps.ogg, music/lantern-box.ogg | Harp - A4 (KSHarp\_A4\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373556/> |
| sfx/ui.levelup.ogg, sfx/player.die.ogg, sfx/bundle.complete.ogg, sfx/event.start.ogg, sfx/marriage.accept.ogg, sfx/day.end.ogg, sfx/festival.start.ogg, music/lantern-box.ogg | Harp - B3 (KSHarp\_B3\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373559/> |
| sfx/ui.levelup.ogg, sfx/bundle.complete.ogg | Harp - B5 (KSHarp\_B5\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373560/> |
| sfx/bundle.complete.ogg, sfx/lantern.lamp.ogg, sfx/lantern.out-of-lives.ogg, sfx/lantern.all-lamps.ogg, music/lantern-box.ogg | Harp - C3 (KSHarp\_C3\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373562/> |
| sfx/ui.levelup.ogg, sfx/fish.catch.ogg, sfx/craft.done.ogg, sfx/bundle.item.ogg, sfx/bundle.complete.ogg, sfx/gift.loved.ogg, sfx/event.start.ogg, sfx/marriage.accept.ogg, sfx/day.start.ogg, sfx/day.end.ogg, sfx/festival.start.ogg, sfx/lantern.life.ogg, sfx/lantern.lamp.ogg, sfx/lantern.all-lamps.ogg, sfx/achievement.ogg, music/lantern-box.ogg | Harp - C5 (KSHarp\_C5\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373563/> |
| sfx/day.start.ogg, sfx/day.end.ogg, sfx/lantern.life.ogg, sfx/lantern.lamp.ogg, sfx/lantern.out-of-lives.ogg, sfx/lantern.all-lamps.ogg, music/lantern-box.ogg | Harp - D4 (KSHarp\_D4\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373565/> |
| sfx/player.die.ogg, sfx/bundle.complete.ogg, sfx/event.start.ogg, sfx/marriage.accept.ogg, music/lantern-box.ogg | Harp - E3 (KSHarp\_E3\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373567/> |
| sfx/ui.levelup.ogg, sfx/craft.done.ogg, sfx/bundle.complete.ogg, sfx/gift.loved.ogg, sfx/heart.up.ogg, sfx/marriage.accept.ogg, sfx/lantern.all-lamps.ogg, music/lantern-box.ogg | Harp - E5 (KSHarp\_E5\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373568/> |
| sfx/ui.levelup.ogg, sfx/fish.catch.ogg, sfx/player.die.ogg, sfx/craft.done.ogg, sfx/bundle.complete.ogg, sfx/gift.loved.ogg, sfx/event.start.ogg, sfx/marriage.accept.ogg, sfx/day.start.ogg, sfx/day.end.ogg, sfx/festival.start.ogg, sfx/lantern.life.ogg, sfx/lantern.lamp.ogg, sfx/lantern.out-of-lives.ogg, sfx/lantern.all-lamps.ogg, sfx/achievement.ogg, music/lantern-box.ogg | Harp - E#4 (KSHarp\_F4\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373570/> |
| sfx/player.die.ogg, sfx/bundle.complete.ogg, sfx/event.start.ogg, sfx/day.start.ogg, sfx/day.end.ogg, sfx/festival.start.ogg, sfx/lantern.lamp.ogg, sfx/lantern.out-of-lives.ogg, sfx/lantern.all-lamps.ogg, music/lantern-box.ogg | Harp - F#3 (KSHarp\_G3\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373572/> |
| sfx/ui.levelup.ogg, sfx/fish.catch.ogg, sfx/bundle.item.ogg, sfx/bundle.complete.ogg, sfx/gift.loved.ogg, sfx/day.start.ogg, sfx/lantern.life.ogg, sfx/lantern.all-lamps.ogg, sfx/achievement.ogg, music/lantern-box.ogg | Harp - F#5 (KSHarp\_G5\_mf.wav) | Samulis | CC0 | <https://freesound.org/s/373573/> |
| sfx/fish.lost.ogg, sfx/cart.over.ogg, sfx/cart.win.ogg, sfx/cart.cellar.ogg, music/runaway-cart.ogg | Marimba - B3 (Marimba\_hit\_Outrigger\_B2\_loud\_01.wav) | Samulis | CC0 | <https://freesound.org/s/373577/> |
| sfx/ui.notify.ogg, sfx/cook.done.ogg, sfx/cart.pie.ogg, sfx/cart.life.ogg, sfx/cart.post.ogg, sfx/cart.win.ogg, sfx/cart.cellar.ogg, music/runaway-cart.ogg | Marimba - C5 (Marimba\_hit\_Outrigger\_C4\_loud\_01.wav) | Samulis | CC0 | <https://freesound.org/s/373580/> |
| sfx/fish.lost.ogg, sfx/cook.done.ogg, sfx/cart.pie.ogg, sfx/cart.life.ogg, sfx/cart.win.ogg, sfx/cart.cellar.ogg, music/runaway-cart.ogg | Marimba - E#4 (Marimba\_hit\_Outrigger\_F3\_loud\_01.wav) | Samulis | CC0 | <https://freesound.org/s/373583/> |
| sfx/ui.notify.ogg, sfx/cook.done.ogg, sfx/cart.land-smooth.ogg, sfx/cart.pie.ogg, sfx/cart.life.ogg, sfx/cart.win.ogg, sfx/cart.cellar.ogg, music/runaway-cart.ogg | Marimba - F#5 (Marimba\_hit\_Outrigger\_G4\_loud\_01.wav) | Samulis | CC0 | <https://freesound.org/s/373586/> |
| sfx/festival.start.ogg, music/runaway-cart.ogg | Log Drum (slitdrum3\_mp\_3.wav) | Samulis | CC0 | <https://freesound.org/s/375696/> |
| sfx/door.shop.ogg | 2. Small\_bells.WAV | 13GPanska\_Jirova\_Tereza | CC0 | <https://freesound.org/s/378274/> |
| sfx/eat\_1.ogg, sfx/eat\_2.ogg, sfx/eat\_3.ogg, sfx/cart.carrot\_1.ogg, sfx/cart.carrot\_2.ogg, sfx/cart.carrot\_3.ogg, sfx/cart.carrot\_4.ogg | Carrot Crunching.wav | Leafs67 | CC0 | <https://freesound.org/s/379343/> |
| sfx/tool.pickaxe\_1.ogg, sfx/tool.pickaxe\_2.ogg, sfx/tool.pickaxe\_3.ogg, sfx/bomb.boom.ogg, sfx/mine.rock\_1.ogg, sfx/mine.rock\_2.ogg, sfx/mine.rock\_3.ogg, sfx/mine.ore\_1.ogg, sfx/mine.ore\_2.ogg, sfx/mine.ore\_3.ogg, sfx/lantern.crack\_1.ogg, sfx/lantern.crack\_2.ogg | Rock drop (edited).wav | 16coreyn | CC0 | <https://freesound.org/s/381156/> |
| sfx/animal.pet\_1.ogg, sfx/animal.pet\_2.ogg | HandRubbed\_FrotadoManos.wav | rimolvo | CC-BY 3.0 | <https://freesound.org/s/381324/> |
| sfx/door.open\_1.ogg, sfx/cart.track-swing.ogg, sfx/cart.cellar.ogg | Door Opening (Wooden) | moviebuffgavin | CC0 | <https://freesound.org/s/381865/> |
| sfx/cart.chain\_1.ogg, sfx/cart.chain\_2.ogg | Chain pulley 750kg - Pulled down 1 short | ldezem | CC0 | <https://freesound.org/s/386173/> |
| sfx/cart.chain-snap.ogg | Steel - Chain drop | ldezem | CC0 | <https://freesound.org/s/386213/> |
| sfx/tool.axe\_1.ogg, sfx/tool.axe\_2.ogg, sfx/tool.axe\_3.ogg | Wood - Chopping 4 | ldezem | CC0 | <https://freesound.org/s/386222/> |
| sfx/mine.ladder.ogg | climbing steps.wav | tommy\_mooney | CC0 | <https://freesound.org/s/386695/> |
| sfx/item.pickup\_1.ogg, sfx/item.pickup\_2.ogg, sfx/item.pickup\_3.ogg, sfx/money.buy.ogg, sfx/player.hurt\_1.ogg, sfx/player.hurt\_2.ogg, sfx/player.hurt\_3.ogg, sfx/gift.give.ogg, sfx/lantern.jump\_1.ogg, sfx/lantern.jump\_2.ogg, sfx/lantern.jump\_3.ogg | Fabric Flap.wav | akennedybrewer | CC0 | <https://freesound.org/s/389170/> |
| sfx/tool.pickaxe\_1.ogg, sfx/tool.pickaxe\_2.ogg, sfx/tool.pickaxe\_3.ogg, sfx/mine.ore\_1.ogg, sfx/mine.ore\_2.ogg, sfx/mine.ore\_3.ogg | Tiny Hammer on Stone.wav | meggiepie | CC0 | <https://freesound.org/s/389692/> |
| sfx/tool.hoe\_1.ogg, sfx/tool.hoe\_2.ogg, sfx/tool.hoe\_3.ogg, sfx/tool.axe\_1.ogg, sfx/tool.axe\_2.ogg, sfx/tool.axe\_3.ogg, sfx/tree.fall.ogg, sfx/combat.hit\_3.ogg, sfx/enemy.hurt\_1.ogg, sfx/enemy.hurt\_2.ogg, sfx/enemy.hurt\_3.ogg, sfx/enemy.die\_1.ogg, sfx/enemy.die\_2.ogg, sfx/bomb.boom.ogg, sfx/mine.ore\_1.ogg, sfx/mine.ore\_2.ogg, sfx/mine.ore\_3.ogg, sfx/bed.sleep.ogg, sfx/lantern.land\_1.ogg, sfx/lantern.land\_2.ogg, sfx/lantern.land\_3.ogg, sfx/cart.land\_1.ogg, sfx/cart.land\_2.ogg, sfx/cart.land\_3.ogg, sfx/cart.land-hard.ogg, sfx/cart.pie.ogg, sfx/cart.crash.ogg, sfx/cart.win.ogg | thump- cloth | morganveilleux | CC0 | <https://freesound.org/s/389999/> |
| sfx/fish.splash\_3.ogg, sfx/cart.wheel-water\_1.ogg, sfx/cart.wheel-water\_2.ogg | water splash- small | morganveilleux | CC0 | <https://freesound.org/s/390005/> |
| ambient/drip.ogg | Ambience INT water drip dropping cave grotto spooky (quinta da regaleira portugal).flac | corkob | CC0 | <https://freesound.org/s/392668/> |
| sfx/animal.chirp\_3.ogg | Bird Chirp.wav | hmoosher | CC0 | <https://freesound.org/s/393655/> |
| sfx/cart.bell.ogg | Copper Bell.WAV | Joedozer | CC0 | <https://freesound.org/s/396420/> |
| sfx/bed.sleep.ogg | ClothingEquip.mp3 | SoundEffEcks | CC0 | <https://freesound.org/s/396429/> |
| sfx/animal.horse\_1.ogg, sfx/animal.horse\_2.ogg | Horse Snort.wav | black\_trillium | CC0 | <https://freesound.org/s/397236/> |
| sfx/fish.splash\_1.ogg, sfx/fish.catch.ogg, sfx/cart.wheel-water\_1.ogg, sfx/cart.wheel-water\_2.ogg | water splash 1 | swordofkings128 | CC0 | <https://freesound.org/s/398038/> |
| sfx/fish.bite.ogg, sfx/fish.splash\_2.ogg, sfx/fish.lost.ogg | water splash 2 | swordofkings128 | CC0 | <https://freesound.org/s/398039/> |
| ambient/rain.ogg | rain - outside window.wav | Anthousai | CC0 | <https://freesound.org/s/398741/> |
| sfx/money.sell\_1.ogg | Natural Metal Coin Sound 4.wav | shnur\_ | CC0 | <https://freesound.org/s/400112/> |
| sfx/money.sell\_2.ogg | Natural Metal Coin Sound 3.wav | shnur\_ | CC0 | <https://freesound.org/s/400113/> |
| ambient/cart.roll.ogg | Horsewagon steady wheel.wav | lefthandwinnie | CC-BY 3.0 | <https://freesound.org/s/403159/> |
| sfx/step.wood\_1.ogg, sfx/step.wood\_2.ogg, sfx/step.wood\_3.ogg, sfx/step.wood\_4.ogg | WoodType\_1\_Footstep\_Sneakers.wav | monte32 | CC0 | <https://freesound.org/s/405114/> |
| sfx/cook.sizzle.ogg | sizzle2-water-into-hot-pan.wav | davidh4976 | CC0 | <https://freesound.org/s/405755/> |
| sfx/ui.click.ogg, sfx/ui.move.ogg, sfx/ui.open.ogg, sfx/ui.confirm.ogg, sfx/ui.toggle.ogg, sfx/item.pickup\_1.ogg, sfx/item.pickup\_2.ogg, sfx/item.pickup\_3.ogg, sfx/world.place\_1.ogg, sfx/world.place\_2.ogg, sfx/world.place\_3.ogg, sfx/chest.open.ogg, sfx/mine.ladder.ogg, sfx/cook.done.ogg, sfx/machine.done.ogg, sfx/mail.ogg, sfx/lantern.lever.ogg, sfx/cart.post.ogg, music/lantern-box.ogg | hit - wooden 04.wav | Anthousai | CC0 | <https://freesound.org/s/406270/> |
| sfx/money.buy.ogg | Putting coins in wallet.wav | contadordehistoriascast | CC0 | <https://freesound.org/s/407143/> |
| sfx/tool.scythe\_1.ogg, sfx/tool.scythe\_2.ogg, sfx/tool.scythe\_3.ogg, sfx/crop.harvest\_1.ogg, sfx/crop.harvest\_2.ogg, sfx/crop.harvest\_3.ogg, sfx/money.bin.ogg, sfx/step.grass\_1.ogg, sfx/step.grass\_2.ogg, sfx/step.grass\_3.ogg, sfx/step.grass\_4.ogg, sfx/lantern.jump\_1.ogg, sfx/lantern.jump\_2.ogg, sfx/lantern.jump\_3.ogg, sfx/cart.hop\_1.ogg, sfx/cart.hop\_2.ogg | running in grass | ETM654 | CC0 | <https://freesound.org/s/411148/> |
| sfx/door.close\_3.ogg | Door Close | Timmeh515 | CC0 | <https://freesound.org/s/413272/> |
| sfx/chest.open.ogg, sfx/chest.close.ogg | Drawer Open and Close | Timmeh515 | CC0 | <https://freesound.org/s/413284/> |
| ambient/hearth.ogg | Fire\_Wood\_Crackle\_Dry.WAV | 29chaza | CC0 | <https://freesound.org/s/418274/> |
| sfx/drink\_1.ogg, sfx/drink\_2.ogg, sfx/drink\_3.ogg | clean wet gulps.wav | Wizage | CC0 | <https://freesound.org/s/418853/> |
| sfx/tool.pickaxe\_1.ogg, sfx/tool.pickaxe\_3.ogg, sfx/step.stone\_1.ogg, sfx/step.stone\_3.ogg | Footsteps\_Stone\_2.wav | KieranKeegan | CC0 | <https://freesound.org/s/422756/> |
| sfx/tool.pickaxe\_2.ogg, sfx/step.stone\_2.ogg | Footsteps\_Stone\_4.wav | KieranKeegan | CC0 | <https://freesound.org/s/422762/> |
| sfx/tool.fill.ogg | pouring water 1.wav | swordofkings128 | CC0 | <https://freesound.org/s/423488/> |
| sfx/lantern.wind\_1.ogg, sfx/lantern.wind\_2.ogg, ambient/wind.ogg | Wind on grass | Joaofmms | CC0 | <https://freesound.org/s/424740/> |
| ambient/birds.ogg | Forest Birds singing | Maxyspb | CC0 | <https://freesound.org/s/427085/> |
| sfx/ui.open.ogg, sfx/ui.close.ogg, sfx/ui.tab.ogg | Underlining Stroke on Paper | zembacraftworks | CC0 | <https://freesound.org/s/428338/> |

<!-- recordings end -->

## Our own: the lantern box tune

`music/lantern-box.ogg` is this project's own tune (design 157), written note by note in
`scripts/audio/music/lantern.mjs` and played with the CC0 harp and glockenspiel samples and the wooden
click listed under Recordings. Its effects are recordings like all the others.
