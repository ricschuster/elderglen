# 146: The owner's play comments, round 1

The owner played sections 1 and 2 of `docs/play-checklist.md` on the desktop in a browser, up to 2026-12-25. The comments
stand below in the owner's own words. Rulings, status and what was built come after them, by number: G1 to G32 are
section 1, S1 to S6 are section 2. The tablet was not checked.

## The comments, as written

### Section 1, first days (`new-game`), with general comments

1. Sounds are terrible. Need to work on them a lot.
2. For tool use: need animations.
3. HUD/menu does look only 40% there in terms of polished and good looking.
4. Crafting and other such things in the menu: currently text only. Make more visual with icons like in Stardew.
5. I don't understand this "Hold a finger on a chest, then drag its list. Expect the tip, then a smooth scroll."
6. Need doors to the rooms of people. Currently nothing there, just the small test that the room can't be entered yet.
7. About that text: its hard to see and easy to miss in general. Lets rethink how this is displayed.
8. The section with the clock looks only about 50-60% good. Needs improvement.
9. Sway of trees looks awkward.
10. Backpack. Lets do like Stardew and make it available at a dedicated location in the store so its easy to find
    (currently burries in the shop menu)
11. Building transparency is off. Shows transparent when close to the houses already, before its needed.
12. Houses in town: can't walk behind them effectively. Only at the tip right now.
13. Social: everyone shows as 'friend' as soon as we meet them. How come? We are not friends right after meeting I assume.
14. Walking the arced bridges is off. Can look like we are walking on water. Either fix walk or flatten the bridges.
15. Giving a second gift in a day shows the following for Aldreth: "Lane has had a gift ...". Wrong name.
16. Going to River delta from town needs a path on the River delta side to look right.
17. Shipping works, so does start the day. As with HUB/menu before: make more visual with icons of items.
18. Watered dirt looks too dark.
19. Felling trees: items that come from the tree (wood, sap, seed) should fall on the ground and then be picked up by the
    player if close enough (as Stardew)
20. Don't allow the player to walk over small wood pieces on the farm.
21. I think Stardew on desktop: "Tab" switches packpack row. Need an easier way to switch rows. I don't know how to yet.
22. The fill bar from the watering can shows green on main screen and blue in the menu. Make them the same.
23. When walking into the farmhouse, the watering can bar shows at the bottom of the screen even though the backpack draws
    up top. It jumps after a few seconds to be in the right place.
24. Walking up to doors lets the player walk too far. Just tried with the farmhouse and the player dissapears without
    entering the house yet.
25. Don't remember what we called it, but the TV replacement in the farmhouse should get a little menu or something as we
    don't just want the weather, but also get a chance to learn something new and recipies. Maybe we need to design how
    this will work.
26. The farm cave shows "It is shut". We should allow the player to walk in there from the beginning. Just an empty cave
    to start with just as in Stardew.
27. Ancestors' Shrine still needs art
28. Guide in the menu needs updating. So does the Wiki in general.
29. Lets update the design on the "debug menu". Make it easier to navigate and use. As an example: Items - 'Artisan goods'
    has 111 items. Its hard to find what I am looking for. Maybe a search function. Also, use icons, not just text.
30. "debug menu" again: I don't see tools in there. Are they there? If not, lets add them. Lets figure out what else should
    be part of the menu and add it.
31. In the menu where ring slots and such are, there is text overlap right now. Hard to see but some text I see is
    "PageUp, PageDown".
32. In the menu, lets add the character and slots for clothes and items as in Stardew.

### Section 2, saves and controls (`new-game`, `late-game-100`)

1. Working: "Quit in the middle of a day and Continue. Expect the same day"
2. Restart this day works as expected.
3. Export and import works but is very rudementary and 'current game' is hard to figure out. Need to build out that
   functionality to make it more user friendly as well as comprehensive.
4. How do I move with the mouse? I use the 'normal' controls with key and mouse combination and everything works well.
5. "Controls for this device" and details should get its own sub-menu that shows once 'Controls for this device' is
   selected.
6. I did not check things on the tablet.

## Owner rulings (2026-12-25)

1. **Sounds (G1):** replace the scripted effects, the ambience and the six scripted music tracks with real recordings under
   CC0 or CC-BY. The downloaded music stays.
2. **UI look (G3, G8):** keep the old book of oak and vellum (note 124), redrawn finer: a calm thin rim, icon tabs, better
   spacing, a smaller clock panel, item icons everywhere.
3. **Messages (G7):** split by kind. What stops you, or is to be read, opens the dialogue box. Small news slides in at the
   bottom left with an icon.
4. **House glass (G25):** the glass opens a small menu: tomorrow's weather, the day's luck, a tip on some days, and a weekly
   recipe from a villager, learned by reading it.
5. **Aldreth (G15):** she stays "Lane" until the ending. Every place that shows "Aldreth" too early is a bug.
6. **Farm litter (G20):** wood and stones block the farmer. Weeds stay walkable.
7. **Saves (S3):** a full save manager: cards, files, copy, delete with a check, automatic backups to restore.
8. **Working:** four to six pull requests, auto-merge on, playtests by day, one browser at a time, up to three sub-agents.

## Design calls (Claude)

- **G2 tool use:** the farmer swings the tool in hand on all four sides (hoe, axe, pickaxe, can, scythe, weapon, rod), a few
  frames each, in step with the moment of the hit. Drawn from the approved walk cells. No rule or speed changes.
- **G4, G17, G29 icons:** one shared "item row" and "item cell" in the UI kit, used by crafting, cooking, shops, the bin, the
  morning report, collections, the guide and the debug menu. Crafting becomes a grid of icons with a detail panel.
- **G6 rooms:** a gated room gets a drawn closed door. It opens when the friendship rule lets the player in.
- **G9 sway:** #1183. The trunk stands still, the crown moves by whole pixels, little and slowly, each tree in its own time;
  if that cannot look natural, trees stand still and only loose leaves move.
- **G10 backpack:** a pack on show on its own spot in the general store. Using it offers the next size and its price; once
  both are bought it is gone. The row leaves the shop list.
- **G11, G12 houses:** a building blocks only its ground footprint, so there is a walkable strip behind it, hidden by the roof.
  It fades only when the picture really covers the farmer's body.
- **G13 social:** words follow hearts, from "Acquaintance" up to "Close friend"; only friendship earned says "Friend".
- **G14 bridges:** the farmer's feet follow the drawn deck; if an arch cannot be made to read, it is drawn flatter.
- **G19 drops:** goods from trees, stumps, rocks and litter burst out, land, and fly to a farmer who is near and has room.
  What is not taken stays under the rules of `src/core/ground.ts`.
- **G21 rows:** Tab goes to the next pack row and Shift with Tab to the one before; a click on a small row button beside the
  toolbar does the same. Number keys and the wheel pick the slot. A player's own key bindings are kept.
- **G26 cave:** open and empty from day 1. The later choice fills it as now.
- **G30 debug menu:** search box, icons, tools and their levels, and whatever else a tester needs.
- **G32 pack page:** the farmer drawn in the middle, with slots round it for hat, shirt, trousers, boots and two rings.
- **S5:** "Controls for this device" is one row that opens its own page.
- **G5 and S4** were unclear lines in the play checklist. They are reworded.

## Status

| Comment | State |
| --- | --- |
| G1 | merged (round one, #1189); the owner still has to judge the sounds by ear |
| G10, G11, G12, G13, G15, G16, G18, G20, G21, G22, G23, G24, G26 | merged (round one, #1189); touch and old saves not tried |
| G5, S4 | answered; the checklist lines are reworded |
| S1, S2 | worked in the owner's play, nothing to do |
| S6 | the owner has not checked the tablet yet |
| G2, G6, G7, G8, G14, G17, G19, G25, G29, G30, G31, G32, S3, S5 | merged (round two, #1190) |
| G9 | merged (round two, #1190); the owner still has to judge the movement (`G09-tree-sway.gif`) |
| G4 | merged (round two, #1190); pictures for the last 31 dishes, the garden pot and the refined crystal in round three |
| G3 | frame and icon tabs merged (#1190); the drawn Map tab in round three |
| G27 | round three; the owner still has to judge the look (the sprig sign can read as an anchor) |
| G28 | round three: guide with pictures, how-to, festivals and animals; wiki with a How to play page and all places |

Left over, for later packages or issues:

- The guide has no how-to for crafting, cooking, machines, the pet or marriage, and "More" there needs a click or a tap.
- The wiki names the courier by her real name; the owner has been asked whether it should.
- The old tree of note 83 does not stand on the farm map. Taking the ore from the shrine was not watched in the game.
- The Map tab's pin was not looked at indoors or in a mine (tested by unit tests).
- The delta, beach, Forest, Mountain and Secret Woods ground is still placeholder art.
- Tools show one picture for all grades, so a better hoe looks the same on the toolbar.
- The arrow keys do not reach the worn slots on the pack page.
- Multiplayer, from the code only: other players wear your clothes, their tool swings and a guest's drops do not show, and
  time played does not count in a hosted game. The doors and the message box were not tried with two players.
- Save to file in the Android app probably does not work.
- Not looked at in the game: Hearthwell's east bridge, the delta and mountain crossings, the clock panel in the mines.
