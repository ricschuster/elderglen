# Stardew reference rules

Moved out of `CLAUDE.md`. Read before asking the owner a Stardew question, adding a
checks row, or using the saved wiki pages or the Guidebook.

- Stardew checks register: `docs/design/54_stardew_checks.md` lists every
  Stardew claim that is from memory or unchecked, with how to check it (owner
  plays, saved wiki page, Guidebook). Add a row when a note makes such a claim.
  What matters is what we want for Elderglen, not what Stardew does. Ask the
  owner a Stardew fact question only when a decision hinges on it: a behaviour
  players of the genre will assume, or a number or rule we chose to copy. Close
  every other row as "ours, on purpose", and do not offer a question batch just
  because rows are open. Black box only: never reverse engineer Stardew (ADR 0002).
- Stardew wiki pages: the wiki blocks Claude's crawler, so never fetch it (no WebFetch,
  curl, Playwright). Write page URLs, one per line, to
  `docs/reference/stardew/urls_<topic>.txt`; the owner saves each page there by hand.
  Read the saved files, then delete the list. Reference only, never copied into the repo
  (ADR 0002).
- Other sources (owner, 2026-11-24): only the official wiki (stardewvalleywiki.com) is off limits.
  Fan guides, forums, Steam threads and the fandom wiki (stardewvalley.fandom.com, old and thin) may be
  searched or opened in Chrome, as long as the site does not block it. Say in the checks row that the
  answer is from a fan source, and name it.
- Fan wiki before playing (owner, 2026-12-20f): when a Stardew look or fact is needed, check the fandom
  wiki first, in Chrome (its pages sit behind a Cloudflare check, so no curl or API calls around it).
  Only what the fan wiki does not have is found by playing the game (screenshots, owner drives).
- Stardew Valley Guidebook: the owner's PDF in `docs/reference/stardew/` is the free
  supplement only; the wiki stays the main source. Read on demand with
  `pdftotext -layout -f <page> -l <page>`, check table numbers against the page image,
  flag conflicts with the wiki, cite by printed page, never quote. Do not build an
  extraction pipeline.

## Season screenshot method (2026-12-03)

Used to measure how Stardew's look changes by season (first for note 117 seasons). Reuse it
for any "same place, different state" study (time of day, weather).

1. Owner picks a well played save (2026-12-03: `Seppal_355928575`, spring 17, year 4). Saves
   are in `~/.config/StardewValley/Saves/<name>/`: the save file has the folder's name, plus
   `SaveGameInfo`. Back the folder up first (`cp -r` to `~/stardew-backup-<name>`).
2. Eight spots, the same tile each season, 3x zoom, same window size (2050 by 1210), a sunny
   morning before 5 pm: `yard`, `trees`, `grass`, `path`, `town`, `farm_ground`,
   `water_edge`, `woods_floor`. Saved as `<Season>_<spot>.png` in the git-ignored
   `docs/reference/stardew/screenshots/seasons/`.
3. Change the season by editing the copy with the game closed: `<currentSeason>` (spring,
   summer, fall, winter) in the save file and `<seasonForSaveGame>` (0 to 3) in both files,
   for example
   `sed -i 's|<currentSeason>spring</currentSeason>|<currentSeason>summer</currentSeason>|; s|<seasonForSaveGame>0</seasonForSaveGame>|<seasonForSaveGame>1</seasonForSaveGame>|' <name> SaveGameInfo`.
   Load, shoot, quit without sleeping. Restore the backup at the end. Editing our own save
   file is not reverse engineering (ADR 0002); never touch the game's files.
4. Measure with `python3 scripts/art/season_shift.py`: hue, saturation and value per colour
   group and a green hue histogram per spot and season, plus side by side sheets in
   `art-source/build/review/season-<spot>.png`. Use only the size and direction of the
   shift; never sample colours into a palette.
