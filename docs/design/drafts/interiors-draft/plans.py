"""Interior plans (note 86). Batch 1: sawmill, healer, smithy. Batch 2: library, hatter,
farmstead keeper. Batch 3: the three burrows. Batch 4: tower, Outpost, forge, elf's house, inn. Then the fisher hut.

Coordinates are plan tiles with no walls (gen.py adds them). Each building has its
own shape: a public room at the front with the 2 wide door notch, the household
behind it off a living area, bedrooms behind gates.
"""
from pathlib import Path

from gen import Plan

HERE = Path(__file__).parent


def room(p, label, x0, y0, x1, y1, shop=False):
    """Name a room for the P1 review sheet (plan coordinates; shop rooms are greyed)."""
    p.__dict__.setdefault("rooms", []).append((label, x0, y0, x1, y1, shop))


def general_store_v2():
    """Chain: shop, stockroom, kitchen-diner. Shop part is read from general-store.txt."""
    p = Plan("general-store-v2", "general store v2, chain plan: shop, stockroom, kitchen-diner")
    rows = (HERE / "general-store.txt").read_text().split("\n")
    for y in range(16, 29):
        for x, ch in enumerate(rows[y]):
            if ch in ".rSCXLTWKHQB":
                p.cells[(x, y)] = ch
    p.door(9, 29, 28)
    room(p, "store floor", 3, 16, 20, 26, True)
    room(p, "", 9, 27, 10, 28, True)
    # home: passage north, stockroom, Fitch's room west, kitchen-diner east, parents north of it
    p.floor(15, 14, 16, 15)           # passage from the shop
    p.floor(10, 8, 21, 13)            # stockroom
    p.floor(3, 8, 8, 13)              # Fitch's room
    p.floor(22, 10, 22, 11)           # opening to the kitchen-diner
    p.floor(23, 4, 36, 13)            # kitchen-diner
    p.floor(28, -4, 35, 2)            # Odette and Dorrie's room
    p.gate("child", 9, 10, 9, 11)
    p.gate("parents", 31, 3, 32, 3)
    # stockroom
    p.put("S", 10, 8, 13, 8)
    p.put("S", 17, 8, 21, 8)
    p.put("X", 11, 12, 12, 13)
    p.put("X", 20, 12, 21, 13)
    p.put("T", 17, 10, 19, 11)        # packing table
    # Fitch's room
    p.put("B", 3, 8, 4, 9)
    p.put("T", 7, 8, 8, 8)
    p.put("X", 3, 12, 4, 13)
    p.put("r", 5, 10, 7, 12)
    # kitchen-diner: one long table, benches both sides, a small hearth, no living room
    p.put("K", 24, 4, 29, 4)
    p.put("H", 33, 4, 35, 4)
    p.put("r", 33, 6, 35, 7)
    p.put("Q", 36, 6, 36, 7)
    p.put("T", 25, 8, 32, 9)
    p.put("Q", 25, 7, 32, 7)
    p.put("Q", 25, 10, 32, 10)
    p.put("S", 36, 10, 36, 12)
    # parents' room
    p.put("B", 33, -4, 35, -3)
    p.put("S", 28, -4, 30, -4)
    p.put("r", 29, -1, 33, 0)
    p.put("X", 28, 1, 29, 2)
    room(p, "stockroom", 10, 8, 21, 13)
    room(p, "Fitch's room", 3, 8, 8, 13)
    room(p, "kitchen-diner", 23, 4, 36, 13)
    room(p, "Odette and Dorrie", 28, -4, 35, 2)
    # marks: shop marks as in the pilot
    for n, x, y in (("service-shop-1", 6, 19), ("service-shop-2", 7, 19), ("spot-counter-serve", 6, 17),
                    ("spot-counter-stock", 12, 17), ("spot-home-sit", 34, 6), ("spot-home-cook", 26, 5),
                    ("door-kitchen-1", 22, 10), ("door-kitchen-2", 22, 11),
                    ("bed-parents", 32, -3), ("bed-child", 5, 9)):
        p.mark(n, x, y)
    return p


def sawmill():
    p = Plan("sawmill", "sawmill and carpenter, one timbered hall and a gallery up")
    # shop and workshop stay as drawn in batch 1
    p.floor(3, 14, 14, 21)            # shop
    p.floor(16, 13, 28, 22)           # workshop
    p.floor(15, 17, 15, 18)           # opening shop to workshop
    p.floor(6, 22, 7, 23)             # door notch
    p.door(6, 24, 23)
    p.put("S", 3, 14, 8, 14)
    p.put("C", 5, 16, 9, 16)
    p.put("r", 4, 18, 8, 19)
    p.put("S", 9, 19, 12, 20)
    p.put("L", 12, 17, 13, 17)
    p.put("X", 3, 18, 3, 20)
    p.put("X", 13, 20, 14, 21)
    p.put("S", 16, 13, 27, 13)
    p.put("W", 19, 15, 22, 16)
    p.put("W", 25, 19, 26, 20)
    p.put("X", 27, 15, 28, 18)
    p.put("T", 18, 20, 20, 21)
    p.put("r", 21, 18, 23, 19)
    room(p, "shop", 3, 14, 14, 23, True)
    room(p, "workshop", 16, 13, 28, 22, True)
    # home: one big timbered hall, stairs up to a gallery with a bedroom at each end
    p.floor(3, 6, 24, 11)             # the hall
    p.floor(9, 12, 10, 13)            # passage from the shop
    p.floor(11, 4, 12, 5)             # the step up (stairs)
    p.floor(8, 0, 17, 3)              # gallery
    p.floor(1, -2, 6, 3)              # Tilda and Rufus
    p.floor(19, -2, 24, 3)            # Wren
    p.gate("parents", 7, 1, 7, 2)
    p.gate("child", 18, 1, 18, 2)
    # hall: carved hearth, sitting, long table, kitchen run, all one room
    p.put("S", 3, 6, 8, 6)
    p.put("H", 14, 6, 18, 6)
    p.put("Q", 14, 8, 15, 8)
    p.put("Q", 17, 8, 18, 8)
    p.put("r", 14, 9, 18, 10)
    p.put("K", 20, 6, 24, 6)
    p.put("T", 20, 9, 23, 10)
    p.put("Q", 19, 9, 19, 10)
    p.put("Q", 24, 9, 24, 10)
    p.put("X", 3, 9, 4, 10)
    # gallery and bedrooms
    p.put("L", 9, 0, 10, 0)
    p.put("L", 15, 0, 16, 0)
    p.put("B", 1, -2, 2, -1)
    p.put("S", 4, -2, 5, -2)
    p.put("r", 2, 1, 4, 2)
    p.put("X", 1, 2, 2, 3)
    p.put("B", 23, -2, 24, -1)
    p.put("T", 19, -2, 20, -2)
    p.put("X", 19, 2, 20, 3)
    p.put("r", 21, 1, 23, 2)
    room(p, "hall: hearth, table, kitchen", 3, 6, 24, 11)
    room(p, "the step up", 11, 4, 12, 5)
    room(p, "gallery", 8, 0, 17, 3)
    room(p, "Tilda and Rufus", 1, -2, 6, 3)
    room(p, "Wren", 19, -2, 24, 3)
    # marks
    p.mark("service-sawmill-1", 6, 17)
    p.mark("service-sawmill-2", 7, 17)
    p.mark("spot-counter-serve", 6, 15)
    p.mark("spot-counter-stock", 10, 15)
    p.mark("spot-workshop-saw", 20, 17)
    p.mark("spot-home-sit", 16, 8)
    p.mark("spot-home-cook", 22, 7)
    p.mark("bed-parents", 3, -1)
    p.mark("bed-child", 22, -1)
    return p


def healer():
    p = Plan("healer", "healer's clinic and flat, Stardew sized")
    p.floor(2, 12, 11, 17)            # waiting room and counter
    p.floor(12, 14, 12, 15)           # opening to the ward
    p.floor(13, 10, 21, 17)           # ward
    p.floor(9, 11, 10, 11)            # passage north
    p.floor(3, 6, 11, 10)             # living area
    p.floor(2, 1, 8, 4)               # kitchen
    p.floor(5, 5, 6, 5)               # kitchen opening
    p.floor(10, 1, 12, 4)             # herb pantry
    p.floor(9, 2, 9, 3)               # pantry opening
    p.floor(13, 3, 19, 7)             # healer's bedroom
    p.floor(6, 18, 7, 19)             # door notch
    p.door(6, 20, 19)
    # waiting room
    p.put("S", 3, 12, 8, 12)          # medicine shelves
    p.put("C", 4, 14, 7, 14)          # counter, 4 wide
    p.put("Q", 3, 17, 4, 17)
    p.put("Q", 9, 17, 10, 17)
    p.put("L", 10, 14, 10, 15)        # tank of pale tonics
    p.put("r", 5, 16, 8, 16)
    # ward
    p.put("S", 13, 10, 21, 10)        # linen and supplies
    p.put("B", 14, 11, 15, 12)
    p.put("B", 19, 11, 20, 12)
    p.put("S", 17, 11, 17, 12)        # screen
    p.put("B", 14, 16, 15, 17)
    p.put("B", 19, 16, 20, 17)
    p.put("S", 17, 16, 17, 17)        # screen
    p.put("r", 16, 14, 18, 15)
    # flat
    p.put("H", 6, 6, 8, 6)
    p.put("Q", 4, 8, 7, 8)
    p.put("r", 5, 9, 8, 10)
    p.put("K", 2, 1, 8, 1)
    p.put("T", 2, 3, 3, 4)
    p.put("S", 10, 1, 12, 1)
    p.put("S", 12, 2, 12, 4)
    p.gate("healer", 12, 6, 12, 7)
    p.put("B", 14, 3, 15, 4)
    p.put("S", 18, 3, 19, 3)
    p.put("r", 16, 5, 18, 6)
    # marks
    p.mark("service-healer-1", 5, 15)
    p.mark("service-healer-2", 6, 15)
    p.mark("spot-counter-serve", 5, 13)
    p.mark("spot-counter-stock", 8, 13)
    p.mark("spot-ward-round", 16, 13)
    p.mark("spot-home-sit", 9, 9)
    p.mark("spot-home-cook", 5, 2)
    p.mark("bed-healer", 16, 5)
    p.mark("bed-patient-1", 14, 13)
    p.mark("bed-patient-2", 19, 13)
    return p


def smithy():
    p = Plan("smithy", "smithy and mender, one room against the forge wall")
    p.floor(2, 14, 11, 20)            # shop room
    p.floor(12, 12, 17, 18)           # forge wing
    p.floor(12, 14, 12, 15)
    p.floor(5, 21, 6, 22)             # door notch
    p.door(5, 23, 22)
    p.put("S", 2, 14, 4, 14)
    p.put("S", 7, 14, 8, 14)
    p.put("C", 3, 16, 7, 16)
    p.put("r", 3, 18, 7, 19)
    p.put("X", 9, 15, 11, 15)
    p.put("X", 2, 18, 2, 20)
    p.put("L", 10, 18, 11, 19)
    p.put("H", 14, 12, 16, 12)
    p.put("W", 14, 15, 15, 15)
    p.put("X", 17, 14, 17, 17)
    p.put("W", 13, 17, 14, 17)
    p.put("r", 15, 17, 16, 18)
    room(p, "shop", 2, 14, 11, 22, True)
    room(p, "forge", 12, 12, 17, 18, True)
    # home: one room on the forge's north wall, kitchen run and hearth share its chimney
    p.floor(5, 11, 6, 13)             # stair from the shop
    p.floor(2, 3, 16, 10)             # the room
    p.floor(-2, 5, 0, 8)              # box-bed alcove
    p.gate("smith", 1, 6, 1, 7)
    p.put("S", 3, 3, 6, 3)
    p.put("X", 15, 3, 16, 4)
    p.put("T", 7, 5, 9, 6)
    p.put("Q", 6, 5, 6, 6)
    p.put("Q", 10, 5, 10, 6)
    p.put("K", 8, 10, 11, 10)
    p.put("H", 13, 10, 16, 10)
    p.put("r", 14, 8, 15, 9)
    p.put("Q", 13, 8, 13, 8)
    p.put("Q", 16, 8, 16, 8)
    p.put("B", -2, 5, -1, 6)
    p.put("X", -2, 8, -1, 8)
    room(p, "kitchen, table and hearth corner", 2, 3, 16, 10)
    room(p, "bed", -2, 5, 0, 8)
    p.mark("service-smithy-1", 4, 17)
    p.mark("service-smithy-2", 5, 17)
    p.mark("spot-counter-serve", 4, 15)
    p.mark("spot-counter-stock", 9, 16)
    p.mark("spot-forge", 15, 16)
    p.mark("spot-home-sit", 14, 9)
    p.mark("spot-home-cook", 9, 9)
    p.mark("bed-smith", -1, 7)
    return p


def library():
    p = Plan("library", "library and librarian's flat, Stardew sized")
    p.floor(4, 10, 23, 21)            # reading hall
    p.floor(-1, 12, 2, 17)            # reading nook
    p.floor(3, 14, 3, 15)             # nook opening
    p.floor(17, 8, 18, 9)             # passage north
    p.floor(14, 3, 24, 7)             # living area
    p.floor(5, 2, 11, 6)              # kitchen
    p.floor(12, 4, 13, 5)             # kitchen opening
    p.floor(5, -2, 9, 0)              # pantry
    p.floor(7, 1, 8, 1)               # pantry opening
    p.floor(26, 2, 31, 7)             # bedroom
    p.floor(12, 22, 13, 23)           # door notch
    p.door(12, 24, 23)
    # hall: shelf blocks with 2 wide aisles
    p.put("S", 4, 10, 16, 10)
    p.put("S", 19, 10, 23, 10)
    p.put("S", 6, 13, 11, 14)
    p.put("S", 16, 13, 21, 14)
    p.put("S", 6, 17, 9, 18)
    p.put("C", 16, 18, 20, 18)        # counter
    p.put("T", 6, 20, 9, 21)          # reading table
    p.put("Q", 5, 20, 5, 21)
    p.put("Q", 10, 20, 10, 21)
    p.put("L", 22, 16, 23, 17)        # display case
    p.put("r", 12, 16, 15, 19)
    # nook
    p.put("Q", -1, 12, 0, 12)
    p.put("S", -1, 14, -1, 17)
    p.put("r", 0, 15, 2, 16)
    # living area
    p.put("H", 18, 3, 20, 3)
    p.put("Q", 15, 5, 18, 5)
    p.put("r", 16, 6, 20, 7)
    # kitchen and pantry
    p.put("K", 5, 2, 6, 2)
    p.put("K", 9, 2, 11, 2)
    p.put("T", 7, 4, 9, 5)
    p.put("S", 5, -2, 9, -2)
    p.put("X", 5, 0, 6, 0)
    # bedroom
    p.gate("librarian", 25, 4, 25, 5)
    p.put("B", 27, 2, 28, 3)
    p.put("S", 30, 2, 31, 2)
    p.put("r", 28, 5, 30, 6)
    # marks
    p.mark("service-library-1", 17, 19)
    p.mark("service-library-2", 18, 19)
    p.mark("spot-counter-serve", 17, 17)
    p.mark("spot-counter-stock", 12, 11)
    p.mark("spot-reading", 8, 19)
    p.mark("spot-nook", 1, 13)
    p.mark("spot-home-sit", 16, 6)
    p.mark("spot-home-cook", 8, 3)
    p.mark("bed-librarian", 29, 4)
    return p


def hatter():
    p = Plan("hatter", "hatter's shop and home, a corridor with the rooms off it")
    p.floor(6, 14, 17, 21)            # shop room
    p.floor(1, 16, 5, 20)             # hat bay
    p.floor(11, 22, 12, 23)           # door notch
    p.door(11, 24, 23)
    p.put("S", 6, 14, 10, 14)
    p.put("S", 13, 14, 17, 14)
    p.put("C", 8, 16, 11, 16)
    p.put("L", 14, 18, 15, 19)
    p.put("L", 7, 19, 8, 19)
    p.put("T", 15, 21, 17, 21)
    p.put("r", 10, 18, 12, 19)
    p.put("W", 1, 17, 2, 18)
    p.put("L", 4, 17, 5, 17)
    p.put("X", 1, 20, 2, 20)
    room(p, "hat shop", 6, 14, 17, 23, True)
    room(p, "hat bay", 1, 16, 5, 20, True)
    # home: the workroom between shop and home, then a hall north with a room off each side
    p.floor(11, 12, 12, 13)           # passage from the shop
    p.floor(6, 8, 17, 11)             # workroom
    p.floor(11, -1, 12, 7)            # the hall
    p.floor(14, 2, 20, 6)             # kitchen
    p.floor(13, 3, 13, 4)             # kitchen opening
    p.floor(4, 0, 9, 5)               # Cordelia's room
    p.floor(7, -8, 16, -3)            # Barnaby's room
    p.gate("cordelia", 10, 2, 10, 3)
    p.gate("barnaby", 11, -2, 12, -2)
    # workroom: hat blocks, dye pots, a stove to sit by
    p.put("S", 6, 8, 9, 8)
    p.put("H", 15, 8, 17, 8)
    p.put("W", 6, 11, 9, 11)
    p.put("L", 14, 11, 17, 11)
    p.put("r", 14, 9, 17, 9)
    p.put("Q", 15, 10, 17, 10)
    # kitchen
    p.put("K", 14, 2, 20, 2)
    p.put("T", 16, 4, 18, 5)
    # Cordelia
    p.put("B", 4, 0, 5, 1)
    p.put("S", 7, 0, 8, 0)
    p.put("r", 5, 3, 8, 4)
    p.put("X", 8, 5, 9, 5)
    # Barnaby: sketching corner under the north window
    p.put("W", 8, -8, 9, -7)
    p.put("T", 10, -8, 10, -8)
    p.put("S", 12, -8, 13, -8)
    p.put("B", 14, -8, 15, -7)
    p.put("r", 9, -6, 12, -4)
    p.put("X", 7, -4, 8, -3)
    room(p, "workroom", 6, 8, 17, 11)
    room(p, "hall", 11, -1, 12, 7)
    room(p, "kitchen", 14, 2, 20, 6)
    room(p, "Cordelia", 4, 0, 9, 5)
    room(p, "Barnaby: sketching", 7, -8, 16, -3)
    p.mark("service-hatter-1", 9, 17)
    p.mark("service-hatter-2", 10, 17)
    p.mark("spot-counter-serve", 9, 15)
    p.mark("spot-counter-stock", 15, 15)
    p.mark("spot-sewing", 3, 19)
    p.mark("spot-home-sit", 16, 9)
    p.mark("spot-home-cook", 16, 3)
    p.mark("bed-cordelia", 6, 2)
    p.mark("bed-barnaby", 14, -5)
    return p


def farmstead():
    p = Plan("forest-farmstead", "farmstead keeper's shop, pen and house")
    p.floor(2, 9, 13, 16)             # shop room
    p.floor(15, 8, 25, 16)            # young animal pen
    p.floor(14, 11, 14, 12)           # pen opening
    p.floor(6, 7, 7, 8)               # passage north
    p.floor(2, 2, 11, 6)              # living area
    p.floor(13, 1, 19, 5)             # kitchen
    p.floor(12, 3, 12, 4)             # kitchen opening
    p.floor(21, 1, 24, 4)             # pantry
    p.floor(20, 2, 20, 3)             # pantry opening
    p.floor(-4, 1, 0, 6)              # bedroom
    p.floor(1, 4, 1, 5)               # bedroom gate cells
    p.floor(7, 17, 8, 18)             # door notch
    p.door(7, 19, 18)
    # shop
    p.put("S", 2, 9, 5, 9)
    p.put("S", 9, 9, 13, 9)
    p.put("C", 3, 12, 7, 12)
    p.put("X", 2, 14, 3, 16)          # hay
    p.put("X", 11, 14, 13, 16)        # feed sacks
    p.put("L", 9, 14, 10, 14)         # egg display
    p.put("r", 4, 14, 8, 15)
    # pen
    p.put("X", 16, 8, 25, 8)          # hay bales along the back wall
    p.put("L", 22, 12, 24, 13)        # water trough
    p.put("X", 16, 15, 17, 16)
    p.put("r", 18, 13, 21, 16)
    # living
    p.put("H", 5, 2, 7, 2)
    p.put("Q", 4, 4, 7, 4)
    p.put("r", 3, 5, 6, 6)
    # kitchen and pantry
    p.put("K", 13, 1, 19, 1)
    p.put("T", 15, 3, 17, 4)
    p.put("S", 21, 1, 24, 1)
    p.put("X", 24, 3, 24, 4)
    # bedroom
    p.gate("keeper", 1, 4, 1, 5)
    p.put("B", -4, 1, -3, 2)
    p.put("S", -1, 1, 0, 1)
    p.put("r", -3, 4, -1, 5)
    # marks
    p.mark("service-farmstead-1", 4, 13)
    p.mark("service-farmstead-2", 5, 13)
    p.mark("spot-counter-serve", 4, 11)
    p.mark("spot-counter-stock", 10, 11)
    p.mark("spot-pen", 19, 11)
    p.mark("spot-home-sit", 6, 5)
    p.mark("spot-home-cook", 16, 2)
    p.mark("bed-keeper", -2, 3)
    return p


def burrow_gardener():
    p = Plan("burrow-gardener", "gardener's burrow, east to west: garden room, kitchen-sitting, bedroom")
    p.floor(13, 9, 27, 15)            # garden room (entry)
    p.floor(20, 16, 21, 17)           # door notch
    p.door(20, 18, 17)
    p.floor(11, 12, 12, 13)           # opening west
    p.floor(5, 10, 10, 15)            # kitchen and sitting, one small room
    p.floor(-3, 7, 3, 12)             # bedroom
    p.gate("gardener", 4, 11, 4, 12)
    # garden room: the window run along the north wall, potting bench, seed shelves
    p.put("L", 14, 9, 25, 9)
    p.put("W", 22, 11, 25, 12)
    p.put("S", 27, 10, 27, 12)
    p.put("X", 26, 14, 27, 15)
    p.put("L", 14, 14, 15, 15)
    p.put("r", 17, 12, 20, 13)
    # kitchen and sitting
    p.put("K", 5, 10, 8, 10)
    p.put("H", 9, 10, 10, 10)
    p.put("T", 6, 12, 7, 13)
    p.put("Q", 5, 12, 5, 13)
    p.put("Q", 8, 12, 8, 13)
    p.put("r", 6, 14, 9, 15)
    # bedroom
    p.put("B", -3, 7, -2, 8)
    p.put("S", 0, 7, 1, 7)
    p.put("r", -2, 10, 0, 11)
    p.put("X", 2, 10, 3, 11)
    room(p, "garden room (potting)", 13, 9, 27, 15)
    room(p, "kitchen + sitting", 5, 10, 10, 15)
    room(p, "bedroom", -3, 7, 3, 12)
    p.mark("spot-home-sit", 9, 13)
    p.mark("spot-home-cook", 6, 11)
    p.mark("spot-potting", 21, 12)
    p.mark("bed-gardener", -1, 9)
    return p


def burrow_retired():
    p = Plan("burrow-retired", "retired couple's burrow, a round parlour with every room off it")
    # the round parlour, rows widening to the middle
    p.floor(12, 8, 17, 8)
    p.floor(10, 9, 19, 9)
    p.floor(8, 10, 21, 15)
    p.floor(10, 16, 19, 16)
    p.floor(12, 17, 17, 17)
    p.floor(14, 18, 15, 19)           # door notch
    p.door(14, 20, 19)
    # spokes
    p.floor(12, 6, 13, 7)             # to the kitchen
    p.floor(5, 0, 14, 5)              # kitchen
    p.floor(16, 6, 17, 7)             # to the pantry
    p.floor(16, 0, 22, 5)             # pantry
    p.floor(0, 9, 6, 14)              # couple's room
    p.gate("couple", 7, 11, 7, 12)
    p.floor(23, 6, 29, 12)            # Toby's room
    p.gate("grandchild", 22, 11, 22, 12)
    p.floor(22, 14, 22, 15)           # to the sunroom
    p.floor(23, 14, 29, 19)           # sunroom
    # the parlour: a round stove in the middle, seats and rug round it
    p.put("r", 12, 10, 17, 13)
    p.put("H", 14, 11, 15, 12)
    p.put("Q", 12, 11, 12, 12)
    p.put("Q", 17, 11, 17, 12)
    p.put("Q", 13, 13, 13, 13)
    p.put("S", 10, 9, 11, 9)
    p.put("L", 18, 9, 19, 9)
    # kitchen, pantry
    p.put("K", 5, 0, 10, 0)
    p.put("T", 7, 3, 9, 4)
    p.put("S", 12, 0, 14, 0)
    p.put("S", 16, 0, 22, 0)
    p.put("S", 22, 1, 22, 3)
    p.put("X", 19, 3, 20, 4)
    # couple's room
    p.put("B", 0, 9, 2, 10)
    p.put("S", 4, 9, 5, 9)
    p.put("r", 1, 12, 3, 13)
    p.put("X", 3, 14, 4, 14)
    # Toby's room
    p.put("B", 23, 6, 24, 7)
    p.put("T", 28, 6, 29, 6)
    p.put("X", 28, 11, 29, 12)
    p.put("r", 25, 9, 27, 10)
    # sunroom
    p.put("S", 23, 19, 24, 19)
    p.put("L", 28, 14, 29, 15)
    p.put("Q", 25, 16, 26, 16)
    p.put("r", 24, 17, 27, 18)
    p.put("X", 29, 19)
    room(p, "round parlour", 8, 8, 21, 17)
    room(p, "kitchen", 5, 0, 14, 5)
    room(p, "pantry", 16, 0, 22, 5)
    room(p, "couple's room", 0, 9, 6, 14)
    room(p, "Toby's room", 23, 6, 29, 12)
    room(p, "sunroom", 23, 14, 29, 19)
    p.mark("spot-home-sit", 14, 14)
    p.mark("spot-home-cook", 7, 1)
    p.mark("spot-sunroom", 25, 17)
    p.mark("bed-couple", 2, 12)
    p.mark("bed-grandchild", 25, 8)
    return p


def burrow_young():
    p = Plan("burrow-young", "young adults' burrow, a winding warren from the kitchen")
    p.floor(3, 12, 10, 17)            # kitchen (entry)
    p.floor(5, 18, 6, 19)             # door notch
    p.door(5, 20, 19)
    p.floor(11, 13, 16, 14)           # passage east
    p.floor(13, 9, 14, 12)            # passage north, the crook
    p.floor(9, 3, 17, 8)              # shared nook
    p.floor(2, 2, 7, 8)               # Linnet's room
    p.floor(18, 11, 23, 17)           # Thistle's room
    p.gate("young-a", 8, 5, 8, 6)
    p.gate("young-b", 17, 13, 17, 14)
    # kitchen: Thistle cooks, a small table
    p.put("K", 3, 12, 10, 12)
    p.put("T", 7, 15, 9, 16)
    p.put("S", 3, 14, 3, 16)
    p.put("X", 3, 17, 4, 17)
    # nook
    p.put("S", 10, 3, 12, 3)
    p.put("L", 15, 3, 16, 3)
    p.put("Q", 10, 4, 11, 4)
    p.put("Q", 16, 7, 16, 8)
    p.put("r", 11, 5, 15, 7)
    # Linnet
    p.put("B", 2, 2, 3, 3)
    p.put("T", 6, 2, 7, 2)
    p.put("X", 2, 7, 3, 8)
    p.put("r", 4, 5, 6, 7)
    # Thistle
    p.put("B", 22, 11, 23, 12)
    p.put("S", 19, 11, 20, 11)
    p.put("T", 22, 16, 23, 16)
    p.put("r", 19, 15, 21, 16)
    room(p, "kitchen", 3, 12, 10, 17)
    room(p, "crooked passage", 11, 9, 16, 14)
    room(p, "shared nook", 9, 3, 17, 8)
    room(p, "Linnet", 2, 2, 7, 8)
    room(p, "Thistle", 18, 11, 23, 17)
    p.mark("spot-home-sit", 13, 6)
    p.mark("spot-home-cook", 5, 13)
    p.mark("bed-young-a", 4, 4)
    p.mark("bed-young-b", 20, 13)
    return p


def rows(p, y0, spans):
    """A rounded or uneven room: one (first, last) floor span a row, from y0 down."""
    for i, (a, b) in enumerate(spans):
        p.floor(a, y0 + i, b, y0 + i)


def hermit_tower():
    p = Plan("hermit-tower", "hermit's tower, three round rooms and the lean-to plant room (note 142)")
    p.top_rows = 3
    # each storey sits a little further right, as the tower leans outside
    rows(p, 20, [(2, 8), (1, 9), (0, 10), (0, 10), (0, 10), (0, 10), (1, 9), (3, 7)])   # entrance hall
    p.floor(4, 28, 5, 29)
    p.door(4, 30, 29)
    p.floor(6, 17, 7, 19)             # stair to the study
    rows(p, 9, [(4, 10), (3, 11), (2, 12), (2, 12), (2, 12), (2, 12), (3, 11), (5, 9)])  # study
    p.floor(8, 6, 9, 8)               # stair to the bedroom
    rows(p, -1, [(6, 10), (5, 11), (4, 12), (4, 12), (4, 12), (5, 11), (6, 10)])         # bedroom
    p.floor(-1, 23, -1, 24)           # opening to the plant room
    p.floor(-8, 21, -2, 26)           # plant room, the lean-to outside
    # entrance hall
    p.put("S", 2, 20, 4, 20)
    p.put("S", 8, 20)
    p.put("C", 2, 23, 5, 23)          # counter, 4 wide
    p.put("L", 9, 23, 10, 24)         # perch
    p.put("X", 1, 26)
    p.put("r", 3, 25, 6, 26)
    # plant room
    p.put("X", -8, 21, -3, 21)        # planters
    p.put("L", -5, 23, -4, 23)        # basin
    p.put("T", -8, 25, -7, 26)        # wizard furniture stand (note 132)
    p.put("X", -3, 26, -2, 26)        # hay for the animals
    # study
    p.put("S", 4, 9, 6, 9)
    p.put("S", 10, 9)
    p.put("W", 7, 12, 8, 13)          # cauldron
    p.put("T", 2, 12, 3, 13)          # book table
    p.put("K", 10, 15, 11, 15)        # stove
    # bedroom
    p.gate("hermit", 8, 8, 9, 8)
    p.put("B", 5, 0, 6, 1)
    p.put("S", 8, -1, 10, -1)
    p.put("T", 11, 2, 12, 2)
    p.put("X", 4, 3)                  # chest
    p.put("r", 7, 2, 9, 3)
    # marks
    p.mark("service-hermit-1", 3, 24)
    p.mark("service-hermit-2", 4, 24)
    p.mark("service-furn-stand", -6, 25)
    p.mark("spot-counter-serve", 3, 22)
    p.mark("spot-counter-stock", 6, 22)
    p.mark("spot-study", 6, 12)
    p.mark("spot-conservatory", -4, 24)
    p.mark("bed-hermit", 7, 1)
    return p


def mine_room():
    p = Plan("mine-room", "Maren's room, a trainer's room cut into the rock (note 142)")
    p.top_rows = 3
    rows(p, 0, [(1, 9), (0, 11), (0, 11), (0, 11), (0, 10), (1, 11), (1, 11), (3, 10)])
    p.floor(5, 8, 6, 9)
    p.door(5, 10, 9)
    p.put("B", 0, 1, 1, 2)
    p.put("S", 3, 0, 5, 0)            # rack: practice swords, shield, coiled rope
    p.put("K", 7, 0, 9, 0)            # stove, bench, larder
    p.put("T", 10, 2, 11, 3)          # table
    p.put("X", 0, 4)                  # chest
    p.put("X", 1, 6)                  # lifting stones
    p.put("W", 11, 6)                 # practice post
    p.put("r", 7, 5, 10, 6)           # training mat
    p.put("r", 3, 2, 5, 3)
    p.mark("bed-maren", 2, 2)
    p.mark("spot-home-cook", 8, 1)
    p.mark("spot-home-sit", 9, 3)
    return p


def quarry_tent():
    p = Plan("quarry-tent", "Marl's tent, canvas over dry stone with a peaked back (note 142)")
    p.top_rows = 3
    rows(p, 0, [(3, 6), (2, 7), (1, 8), (0, 9), (0, 9), (0, 9)])
    p.floor(4, 6, 5, 7)
    p.door(4, 8, 7)
    p.put("S", 4, 0, 5, 0)            # shelf of named stones under the peak
    p.put("W", 2, 1)                  # stone block with chisels
    p.put("K", 7, 1)                  # small iron stove
    p.put("K", 8, 2)                  # larder box
    p.put("B", 0, 3, 1, 4)
    p.put("T", 8, 4, 9, 4)
    p.put("X", 0, 5)                  # tool crate
    p.put("r", 4, 3, 5, 4)
    p.mark("bed-marl", 2, 3)
    p.mark("spot-home-cook", 7, 2)
    p.mark("spot-home-sit", 7, 4)
    return p


def outpost():
    p = Plan("outpost", "Outpost post room, tall hall")
    p.floor(0, 15, 15, 21)            # lobby
    p.floor(3, 6, 12, 14)             # counter room, narrower, stepping north
    p.floor(7, 22, 8, 23)             # door notch
    p.door(7, 24, 23)
    for x in (7, 8):                  # door to the steward's rooms in the top wall
        p.cells[(x, 5)] = "D"
        p.mark(f"door-rooms-{x - 6}", x, 5)
    # counter room
    p.put("S", 3, 6, 6, 6)
    p.put("S", 9, 6, 12, 6)
    p.put("C", 4, 10, 9, 10)          # counter, 6 wide
    p.put("X", 3, 8, 4, 9)            # parcels
    p.put("X", 11, 8, 12, 9)
    p.put("r", 5, 12, 10, 13)
    # lobby: notice walls, benches, a display for the trader's days
    p.put("S", 0, 15, 2, 15)
    p.put("S", 13, 15, 15, 15)
    p.put("S", 0, 17, 0, 19)
    p.put("Q", 3, 17, 6, 17)
    p.put("Q", 9, 17, 12, 17)
    p.put("L", 14, 19, 15, 20)
    p.put("X", 14, 17, 15, 17)
    # marks
    p.mark("service-outpost-1", 6, 11)
    p.mark("service-outpost-2", 7, 11)
    p.mark("spot-counter-serve", 6, 9)
    p.mark("spot-counter-stock", 5, 8)
    p.mark("spot-lobby-sit", 4, 18)
    p.mark("spot-courier", 12, 19)
    return p


def outpost_rooms():
    p = Plan("outpost-rooms", "the steward's rooms, one bedroom")
    p.floor(0, 9, 9, 14)              # sitting room
    p.floor(4, 15, 5, 16)             # door notch
    p.door(4, 17, 16)
    p.floor(4, 7, 5, 8)               # passage north
    p.floor(0, 2, 9, 6)               # kitchen
    p.floor(11, 2, 15, 6)             # pantry
    p.floor(10, 3, 10, 4)             # pantry opening
    p.floor(11, 9, 16, 14)            # bedroom
    # sitting room
    p.put("S", 0, 9, 2, 9)
    p.put("H", 6, 9, 8, 9)
    p.put("T", 1, 11, 2, 12)          # ledger desk
    p.put("Q", 6, 12, 8, 12)
    p.put("r", 3, 13, 6, 14)
    # kitchen and pantry
    p.put("K", 0, 2, 9, 2)
    p.put("T", 1, 4, 3, 5)
    p.put("S", 11, 2, 15, 2)
    p.put("X", 14, 4, 15, 5)
    # bedroom
    p.gate("steward", 10, 11, 10, 12)
    p.put("B", 15, 9, 16, 10)
    p.put("S", 12, 9, 13, 9)
    p.put("r", 12, 12, 14, 13)
    # marks
    p.mark("spot-home-sit", 4, 12)
    p.mark("spot-home-cook", 5, 3)
    p.mark("bed-steward", 14, 11)
    return p


def forge():
    p = Plan("forge", "forge hut, L shape, workshop, counter and Korvi's nook (note 142)")
    p.top_rows = 3
    p.floor(0, 5, 9, 11)              # counter room
    p.floor(4, 12, 5, 13)             # door notch
    p.door(4, 14, 13)
    p.floor(10, 7, 10, 8)             # opening east
    p.floor(11, 2, 17, 11)            # forge wing
    # counter room
    p.put("S", 0, 5, 3, 5)            # tools
    p.put("X", 6, 5, 9, 5)            # ore bins
    p.put("C", 2, 7, 5, 7)            # counter, 4 wide
    p.put("L", 8, 9, 9, 10)           # display of tools
    p.put("r", 3, 9, 6, 10)
    # forge wing
    p.put("H", 12, 2, 14, 2)          # furnace
    p.put("X", 17, 2, 17, 5)          # coal
    p.put("W", 14, 6, 15, 6)          # anvil
    p.put("W", 12, 10, 13, 10)        # grindstone
    p.put("X", 16, 10, 17, 11)
    p.put("r", 14, 8, 16, 9)
    # Korvi's nook, cut into the slope behind the shop (note 142 proposal 4)
    p.floor(0, -2, 7, 1)
    p.floor(4, 2, 5, 3)               # passage through the shop's back wall
    p.gate("korvi", 4, 4, 5, 4)
    p.put("B", 0, -2, 1, -1)
    p.put("S", 2, -2, 3, -2)
    p.put("K", 5, -2, 7, -2)          # stone stove and larder
    p.put("T", 7, 0, 7, 1)
    p.put("X", 0, 1, 0, 1)            # chest
    p.put("r", 2, 0, 4, 1)
    p.mark("bed-forge", 2, -1)
    p.mark("spot-home-cook", 5, -1)
    p.mark("spot-home-sit", 6, 0)
    # marks
    p.mark("service-smith-1", 3, 8)
    p.mark("service-smith-2", 4, 8)
    p.mark("spot-counter-serve", 3, 6)
    p.mark("spot-counter-stock", 6, 6)
    p.mark("spot-forge", 14, 7)
    return p


def elf_house():
    p = Plan("beach-elf-house", "the elf's house, a round room with a sea window")
    rows = {0: (3, 8), 1: (1, 10), 2: (0, 11), 3: (0, 11), 4: (0, 11), 5: (0, 11),
            6: (0, 11), 7: (1, 10), 8: (3, 8)}
    for y, (a, b) in rows.items():
        p.floor(a, y, b, y)
    p.floor(5, 9, 6, 10)              # door notch
    p.door(5, 11, 10)
    p.put("L", 5, 1, 6, 1)            # the Homeward pin on show
    p.put("C", 4, 3, 7, 3)            # pin stall, 4 wide
    p.put("S", 0, 2, 0, 3)
    p.put("B", 0, 5, 1, 6)
    p.put("X", 10, 5, 11, 6)          # the half packed trunk
    p.put("T", 10, 2, 11, 3)          # table at the sea window
    p.put("r", 4, 5, 7, 6)
    p.mark("service-pin-1", 5, 4)
    p.mark("service-pin-2", 6, 4)
    p.mark("spot-counter-serve", 5, 2)
    p.mark("spot-counter-stock", 8, 2)
    p.mark("spot-window", 9, 4)
    p.mark("bed-elf", 2, 5)
    return p


def inn_home():
    p = Plan("inn", "inn and kitchen hub, the family round the big kitchen hearth")
    p.floor(0, 12, 21, 26)            # tap room
    p.floor(9, 27, 10, 28)            # door notch
    p.door(9, 29, 28)
    p.floor(13, 10, 14, 11)           # passage north to the guest wing
    p.floor(3, 1, 21, 9)              # guest wing
    p.floor(23, 2, 28, 8)             # courier's room
    p.floor(22, 4, 22, 5)             # (gate cells below)
    p.put("S", 2, 12, 10, 12)
    p.put("H", 17, 12, 19, 12)
    p.put("C", 2, 15, 10, 15)
    p.put("Q", 2, 16, 8, 16)
    for x0 in (2, 8, 14):
        p.put("Q", x0, 19, x0, 20)
        p.put("T", x0 + 1, 19, x0 + 2, 20)
        p.put("Q", x0 + 3, 19, x0 + 3, 20)
        p.put("Q", x0, 23, x0, 24)
        p.put("T", x0 + 1, 23, x0 + 2, 24)
        p.put("Q", x0 + 3, 23, x0 + 3, 24)
    p.put("r", 18, 21, 21, 22)
    for x0, y0 in ((4, 1), (10, 1), (16, 1), (4, 8)):
        p.put("B", x0, y0, x0 + 1, y0 + 1)
        p.put("B", x0 + 2, y0, x0 + 3, y0 + 1)
    p.put("X", 8, 1, 9, 2)
    p.put("X", 14, 1, 15, 2)
    p.put("r", 10, 5, 15, 6)
    p.gate("courier", 22, 4, 22, 5)
    p.put("B", 24, 2, 25, 3)
    p.put("S", 27, 2, 28, 2)
    p.put("r", 25, 5, 27, 6)
    room(p, "tap room", 0, 12, 21, 28, True)
    room(p, "guest wing", 3, 1, 21, 9, True)
    room(p, "courier (Aldreth)", 23, 2, 28, 8, True)
    # home: the big kitchen is the hub; pantry north, parents south, Pim's nook east
    p.floor(22, 15, 23, 16)           # opening to the kitchen
    p.floor(24, 13, 34, 20)           # kitchen hub
    p.floor(33, 11, 34, 12)           # passage to the pantry
    p.floor(30, 6, 36, 10)            # pantry
    p.floor(29, 22, 37, 27)           # parents' room
    p.floor(36, 15, 39, 19)           # Pim's nook
    p.gate("parents", 32, 21, 33, 21)
    p.gate("child", 35, 17, 35, 18)
    p.put("K", 24, 13, 28, 13)
    p.put("H", 30, 13, 32, 13)
    p.put("r", 30, 15, 33, 16)
    p.put("Q", 29, 15, 29, 16)
    p.put("Q", 34, 15, 34, 16)
    p.put("T", 26, 18, 30, 19)
    p.put("Q", 25, 18, 25, 19)
    p.put("Q", 31, 18, 31, 19)
    p.put("S", 30, 6, 36, 6)
    p.put("X", 35, 8, 36, 9)
    p.put("B", 35, 22, 37, 23)
    p.put("S", 29, 22, 31, 22)
    p.put("r", 31, 25, 35, 26)
    p.put("X", 36, 26, 37, 26)
    p.put("B", 36, 15, 37, 16)
    p.put("T", 39, 15, 39, 16)
    p.put("r", 37, 18, 38, 19)
    room(p, "big kitchen (hearth hub)", 24, 13, 34, 20)
    room(p, "pantry", 30, 6, 36, 10)
    room(p, "Hattie and Podge", 29, 22, 37, 27)
    room(p, "Pim's nook", 36, 15, 39, 19)
    p.mark("service-inn-1", 9, 16)
    p.mark("service-inn-2", 10, 16)
    p.mark("spot-counter-serve", 9, 14)
    p.mark("spot-counter-stock", 4, 14)
    p.mark("spot-hearth", 18, 14)
    p.mark("spot-table-1", 5, 21)
    p.mark("spot-table-2", 11, 21)
    p.mark("spot-table-3", 17, 21)
    p.mark("spot-home-cook", 26, 14)
    p.mark("spot-home-sit", 31, 16)
    p.mark("bed-parents", 36, 25)
    p.mark("bed-child", 38, 17)
    p.mark("bed-courier", 25, 6)
    p.mark("bed-guest-1", 5, 4)
    p.mark("bed-guest-2", 11, 4)
    p.mark("bed-guest-3", 17, 4)
    p.mark("bed-guest-4", 5, 6)
    return p


def hut_fisher():
    p = Plan("hut-fisher", "delta fisher's hut, counter, tank and a ladder to the loft")
    p.floor(0, 2, 9, 8)               # shop and living room
    p.floor(4, 9, 5, 10)              # door notch
    p.door(4, 11, 10)
    p.put("S", 2, 2, 3, 2)            # rods and bait
    p.put("L", 5, 2, 6, 2)            # fish tank
    p.put("K", 7, 2, 8, 2)            # stove
    p.gate("fisher-loft", 0, 2, 1, 2)  # the ladder up, gated like a bedroom door
    p.put("C", 1, 4, 4, 4)            # counter, 4 wide
    p.put("X", 0, 7, 0, 8)            # nets and crates
    p.put("X", 9, 7, 9, 8)
    p.put("r", 2, 6, 5, 7)
    p.put("T", 7, 6, 8, 7)
    p.mark("service-shop-1", 2, 5)
    p.mark("service-shop-2", 3, 5)
    p.mark("spot-counter-serve", 2, 3)
    p.mark("spot-counter-stock", 4, 3)
    p.mark("spot-home-cook", 7, 3)
    p.mark("spot-home-sit", 6, 5)
    return p


def hut_fisher_loft():
    p = Plan("hut-fisher-loft", "the fisher's loft bedroom, up the ladder")
    p.floor(0, 2, 8, 6)               # loft
    p.floor(3, 7, 4, 8)               # the ladder foot, 2 wide
    p.door(3, 9, 8)
    p.put("B", 0, 2, 1, 3)
    p.put("S", 3, 2, 4, 2)
    p.put("T", 7, 2, 8, 3)            # table at the round window
    p.put("X", 7, 5, 8, 5)            # sea chest
    p.put("r", 2, 4, 5, 5)
    p.mark("bed-fisher", 2, 3)
    p.mark("spot-loft", 5, 4)
    return p


ALL = [general_store_v2(), sawmill(), healer(), smithy(), library(), hatter(), farmstead(),
       burrow_gardener(), burrow_retired(), burrow_young(),
       hermit_tower(), outpost(), outpost_rooms(), forge(), elf_house(), inn_home(),
       hut_fisher(), hut_fisher_loft(), mine_room(), quarry_tent()]
