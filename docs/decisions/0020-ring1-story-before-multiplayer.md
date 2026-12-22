# Build the ring 1 story and ending before multiplayer

## Status

Accepted (owner, 2026-12-22). Amends ADR 0012: the order of M4 and M3c changes, their content does not.

## Context

ADR 0012 put multiplayer (M4) between the ring 1 systems (M3b) and the story and ending (M3c). Much of
M4 is built and tested over real sockets. What is left needs a real router, tablets and two players.

## Decision

Order of work: M3, M3b, M3c, M4, M3d, M5, M6. The story and the ending are built now, on the existing
multiplayer base. No new multiplayer features are built until then, and the M4 tests keep passing.

## Consequences

- Ring 1 can be played from start to ending sooner, alone.
- New story state must say whether it belongs to the world or to one player, so M4 needs no retrofit.
- How guests see the new scenes is decided when M4 resumes.
