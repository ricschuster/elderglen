"""The shot list of The Twelfth Lamp (note 151): the one source for words and timing.

Each shot: id, part, seconds of picture before the voice (lead), seconds after it (tail),
the narrator's words ("" for none), and what the picture shows.
`python3 art-source/film/shots.py` prints the list as the table in note 151.
"""

SHOTS = [
    ("doorsill", 1, 3.0, 1.0, "It began with a lamp.",
     "Night. A small house on a hill. A lamp takes light on the doorsill, the only one in the land."),
    ("kitchen", 1, 0.8, 1.0,
     "A carter's daughter hung it on her doorsill. By morning, nine strangers were asleep in her kitchen.",
     "Morning light. Nine sleepers in a small kitchen. Aldith stands at the pot, spoon in hand."),
    ("lamps-west", 1, 0.8, 1.6,
     "She fed them. Then she set out across the land. At every day's end, she built a house and hung a lamp. "
     "Twelve houses.",
     "The land from high up at dusk. Lamps come on one by one, spread wide between Highsill in the east and the "
     "valley in the west, on roads that branch and meet."),
    ("four-shares", 1, 0.8, 1.0,
     "Four peoples kept that road. Elves tended the wells. Dwarves lit the lamps. Humans carried the post. "
     "And the smallest folk, in the smallest house, fed whoever came.",
     "The long table in the hall, full. Elves, dwarves, humans and hatted Brimmers side by side."),
    ("extra-plate", 1, 0.8, 1.6,
     "They always laid one plate too many, for whoever was still on the road.",
     "Close on the end of the table: one laid place, an empty seat, a candle."),
    ("first-out", 2, 1.6, 1.4, "Then the first lamp went out. The oil was full. The wick was sound.",
     "The doorsill lamp of shot 1. The flame shrinks and is gone. A dwarf's hands hold it up to look."),
    ("lamps-fail", 2, 0.8, 1.6, "Then the next. And the next.",
     "The road of shot 3. The lamps go out from the far end, until only the last is left."),
    ("empty-road", 2, 0.8, 1.2,
     "The road grew dangerous, and people stopped coming. Eleven houses stood dark. The twelfth kept its lamp lit.",
     "Snow. A dark house by a drifted road, and far off one warm point of light."),
    ("back-door", 2, 2.2, 1.8,
     "One midwinter night, a stranger knocked at the back door. She came in, and did the washing up.",
     "The hall's back door in snow. A woman in a post coat too big for her. Then the stack of plates."),
    ("goodbye", 2, 0.8, 1.4, "She was the queen, from the city where the first lamp hung. She had come to say goodbye.",
     "Before dawn she walks east over the stone bridge, in the cook's hat, seen from behind."),
    ("bridge-down", 2, 0.8, 1.2,
     "In the morning, to keep the valley safe, friends took down the bridge, and numbered every stone.",
     "Frost. Dwarves and Brimmers lower stones with ropes. A chalk number on each."),
    ("forgotten", 2, 0.8, 1.8,
     "They hid the valley by letting it be forgotten. It worked too well.",
     "A map. The road fades from it, then the valley, until the paper is bare."),
    ("notches", 3, 1.2, 1.2,
     "Five hundred years went by. The valley kept its hats, and its extra plate, and forgot why.",
     "The hall's doorpost. Notches climb it while the light goes through the seasons."),
    ("arrival", 3, 1.4, 1.8, "Then somebody came to mend a farm.",
     "Spring. The post cart on the road. The farmer from behind, looking at the weeds and the farmhouse."),
    ("farm-year", 3, 9.6, 0.0, "",
     "No words. The farm through four seasons: green, gold, red, white. Real game scenes if they look good."),
    ("hall-mended", 3, 0.8, 2.0, "They mended the hall too, because the neighbors asked.",
     "The hall at evening. Roof, windows and door come good, and the windows light."),
    ("bridge-back", 3, 0.6, 1.6,
     "When the table was full again, the bridge went back up. Every stone still had its number.",
     "The bridge rises stone by stone. The village stands on the bank with hats on."),
    ("evenglade", 4, 1.8, 1.2,
     "Over the bridge, the elves were packing to leave. They believed that everyone had let go of the road.",
     "Evenglade (concept). Tall trees with lit doors, half-packed trunks, a ship's lantern."),
    ("supper", 4, 1.2, 2.6, "One house among them never had.",
     "Oriel's table at supper: elves, a dwarf, a carrier. One plate too many, as in shot 5."),
    ("three-shares", 4, 0.8, 1.2,
     "So the elves cleaned out one well. The dwarves found a job they had never finished. "
     "And the riders led out a horse they had kept saddled every night.",
     "Three panels, one after another: the well, the dwarves' lamp crew, the plains camp with one saddled horse."),
    ("crossroads", 4, 1.2, 4.4, "And the crossroads filled up.",
     "House eleven. An empty meeting place gains tents, stalls and people. Its lamp takes fire from a carried flame."),
    ("the-war", 5, 1.6, 2.6,
     "But the road ran on, toward a war. There were tired soldiers there, and empty chairs.",
     "Gray evening. Soldiers rest along a wall. A long table inside with empty chairs. Smoke far off. No fighting."),
    ("lamps-return", 5, 0.8, 1.8,
     "So a carter took the flame east, from house to house. Wherever somebody came home, a lamp came on.",
     "The road of shots 3 and 7. The lamps come back out of order, from the valley's flame."),
    ("last-lamp", 5, 1.0, 1.2,
     "The last lamp was the first one ever hung. Where, they asked, did you find the fire?",
     "The doorsill of shot 1, now deep in the great city of Highsill (concept). The flame is held up to it."),
    ("house-twelve", 5, 1.0, 2.2, "House twelve. It never went out.",
     "Aldreth in her mended coat, lit by the lamp. Faces of Highsill around her."),
    ("gates", 5, 1.2, 1.6, "The war is not over. But nobody stands alone now.",
     "Seen from the walls: the gates open. Dwarves, elves, riders, carriers and hats come up the road."),
    ("road-lit", 5, 9.0, 0.0, "",
     "No words. The picture pulls back from the gates over the whole land at night: twelve lamps, Highsill to the valley."),
    ("title", 5, 13.0, 0.0, "",
     "The doorsill of shot 1 once more, the name in its sky. Credits for music and voice."),
]

# (first shot, file in public/audio/music, level). Each runs until the next one starts.
MUSIC = [
    ("doorsill", "title", 0.5),
    ("first-out", "night", 0.5),
    ("notches", "spring", 0.5),
    ("evenglade", "night-market", 0.45),
    ("the-war", "heart-event", 0.45),
    ("gates", "wedding", 0.55),
]

if __name__ == "__main__":
    print("| # | Part | Shot | Picture | Narrator |")
    print("| --- | --- | --- | --- | --- |")
    for n, (name, part, _, _, words, picture) in enumerate(SHOTS, 1):
        print(f"| {n} | {part} | `{name}` | {picture} | {words or '(none)'} |")
