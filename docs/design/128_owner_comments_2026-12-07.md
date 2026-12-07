# 128 Owner comments, 2026-12-07

Status: open. Comments from the owner's play, written down to act on later through a
sub-agent. Nothing here is investigated or settled yet.

## Comments

1. "Restart this day" does not let the player spawn at the farm.
2. Spawn: for something like this, the player should start next to the bed they sleep in.
3. Moving between maps takes a long time. Find the cause, then discuss with the owner how
   to speed it up before building anything.

## Built

Comments 1 and 2. Cause: the night record carried no spot (`at`), so `resumeAt` returned
nothing and a restarted day (and Continue from a night record) fell to the farm's default
start, whichever bed the player slept in. Fix: `saveNight` (`src/core/records.ts`) now
writes `at` as the home bed spot (`ownWakeSpot`, the same tile the normal morning uses), so
a restarted day starts beside the bed on its map. Older night records without `at` load as
before (the farm start). Test: `tests/records.test.ts` ("restart this day"). Playtest:
`scripts/playtest/restart-day.mjs`. Not covered: in a session a guest's night record is
never written, so guests are unchanged.

## Next

- Comments 1 and 2: one sub-agent package. Reproduce first, then fix so a restarted day
  starts next to the bed slept in.
- Comment 3: a sub-agent measures and reports the cause only. The owner and Claude discuss
  the options before any build.
