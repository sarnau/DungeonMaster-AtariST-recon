# Fake walls

A fake wall is the only square type in the game with **no artwork of its own**. There is no
fake-wall bitmap anywhere in GRAPHICS.DAT and no `case C06_ELEMENT_FAKEWALL` in any of the
twelve `DrawSquare` functions. It borrows the wall, or it borrows the corridor.

There are 87 of them, and exactly 3 start open.

## The whole trick

```c
/* F172_awzz_DUNGEON_SetSquareAspect */
case C06_ELEMENT_FAKEWALL:
        if (!M07_GET(Square, MASK0x0004_FAKEWALL_OPEN)) {
                SquareAspect[C0_ELEMENT] = C00_ELEMENT_WALL;
                LeftAllowed = RightAllowed = FrontAllowed =
                        M07_GET(Square, MASK0x0008_FAKEWALL_RANDOM_ORNAMENT_OR_FOOTPRINTS_ALLOWED);
                SquareIsFakeWall = TRUE;
                goto T172_010_ClosedFakeWall;
        }
        SquareAspect[C0_ELEMENT] = C01_ELEMENT_CORRIDOR;
        FootprintsAllowed = M07_GET(Square, MASK0x0008_FAKEWALL_RANDOM_ORNAMENT_OR_FOOTPRINTS_ALLOWED) ? 8 : 0;
case C01_ELEMENT_CORRIDOR:
```

Closed, it rewrites its own element to `C00_ELEMENT_WALL` and jumps into the middle of the
wall case - random ornaments, inscriptions, champion portraits and all. Open, it rewrites
itself to `C01_ELEMENT_CORRIDOR` and falls through into the corridor case, picking up random
floor ornaments and footprints on the way.

Rendering a corridor with a real wall one square ahead and the same corridor with a closed
fake wall one square ahead produces **the same image, pixel for pixel: 0 differ.**

## Three bits

```c
#define MASK0x0001_FAKEWALL_IMAGINARY                             0x0001
#define MASK0x0004_FAKEWALL_OPEN                                  0x0004
#define MASK0x0008_FAKEWALL_RANDOM_ORNAMENT_OR_FOOTPRINTS_ALLOWED 0x0008
```

The third bit does two unrelated jobs depending on the first: closed, it enables random wall
ornaments on all three visible faces **at once**; open, it enables footprints on the floor.
A normal wall has four separate per-face ornament bits (`MASK0x0001_WALL_WEST_...` through
`MASK0x0008_WALL_NORTH_...`); a fake wall has one bit for all of them.

## Random ornaments on a wall that is not there

A closed fake wall reaches the ornament generator like any other wall, with one extra
argument:

```c
/* F171_xxxx_DUNGEON_SetSquareAspectRandomWallOrnamentOrdinals */
if (P316_B_SquareIsFakeWall || (MapX < 0) || (MapX >= G273_i_CurrentMapWidth)
                            || (MapY < 0) || (MapY >= G274_i_CurrentMapHeight)) {
        /* Loop to remove any random ornament that is an alcove */
        for (SideIndex = C2_RIGHT_WALL_ORNAMENT_ORDINAL; SideIndex <= C4_LEFT_WALL_ORNAMENT_ORDINAL; SideIndex++) {
                if (F149_aawz_DUNGEON_IsWallOrnamentAnAlcove(M01_ORDINAL_TO_INDEX(SquareAspect[SideIndex]))) {
                        SquareAspect[SideIndex] = 0;
                }
        }
}
```

An alcove on a wall that opens would be absurd - you would put something on the shelf and
then walk through it - so `F171` deletes it, treating a fake wall exactly like a square
outside the map.

Running the generator (`F169`/`F170`, seed 99, all arithmetic in 16-bit unsigned) over the
whole shipped dungeon:

| | random ornaments generated | of which alcoves |
|---|---|---|
| real wall faces | 460 | **22** |
| fake wall faces | 10 | **0** |

The 22 reproduces the random-alcove count from the alcoves work exactly, which validates the
generator. And **the guard never fires**: no fake wall in Dungeon Master is ever handed an
alcove. It joins imaginary pits, the projectile-on-stairs rule and floor sensor type 5 as a
mechanism the engine carries and the shipped dungeon never exercises.

The ten faces that do get an ornament:

| level | position | face | wall ornament | |
|---|---|---|---|---|
| 3 | (13,21) | 3 | 37 | imaginary |
| 4 | (9,10) | 1 | **35** | imaginary |
| 4 | (10,8) | 2 | 36 | imaginary |
| 5 | (5,22) | 1 | 11 | |
| 5 | (8,4) | 1 | 4 | |
| 7 | (10,18) | 3 | 37 | |
| 7 | (11,24) | 1 | 37 | |
| 8 | (15,26) | 1 | 11 | |
| 9 | (16,26) | 3 | 11 | imaginary |
| 10 | (22,27) | 3 | 11 | imaginary |

Ornament 35 is the fountain. Level 4 (9,10) is an **imaginary** fake wall - so somewhere on
level 4 there is a fountain you can fill a waterskin at and then walk straight through.

(The three faces of a square are computed with the viewing direction folded into the hash:
`F171` calls `F170` with `MapY+1` and a multiplier of `M21_NORMALIZE(Direction + n) + 1` for
n = 1, 2, 3. Across the four viewing directions the multipliers 1-4 each identify one
physical face, so the ornament on a given face is stable however you approach it.)

## Closing on someone

```c
/* F242_xxxx_TIMELINE_ProcessEvent7_Square_FakeWall, the CLEAR branch */
if ((G272_i_CurrentMapIndex == G309_i_PartyMapIndex) && (MapX == G306_i_PartyMapX) && (MapY == G307_i_PartyMapY)) {
        Event->Map_Time++;
        F238_pzzz_TIMELINE_AddEvent_GetEventIndex(Event);
} else {
        if (((Thing = F175_gzzz_GROUP_GetThing(MapX, MapY)) != C0xFFFE_THING_ENDOFLIST)
            && !M07_GET(F144_amzz_DUNGEON_GetCreatureAttributes(Thing), MASK0x0040_NON_MATERIAL)) {
                Event->Map_Time++;
                F238_pzzz_TIMELINE_AddEvent_GetEventIndex(Event);
        } else {
                M09_CLEAR(*Square, MASK0x0004_FAKEWALL_OPEN);
        }
}
```

A fake wall will not close on the party, and it will not close on a solid creature - it
reschedules itself one tick later and keeps trying. Two things it will happily close on:

- **a non-material creature** - the `MASK0x0040_NON_MATERIAL` test means ghosts can be walled in
- **any object** - `F175_gzzz_GROUP_GetThing` looks for a group; objects are never checked

Opening is unconditional. Only closing waits.

## Closed, it is a wall to everything

| | | |
|---|---|---|
| COMMAND.C | party | blocked unless OPEN or IMAGINARY |
| GROUP1.C | creature | blocked unless OPEN, or IMAGINARY *with permission* |
| GROUP1.C | sight | `F199`/`F200`/`F201` count a closed fake wall as `C00_ELEMENT_WALL` |
| PROJEXPL.C | missile | impacts unless IMAGINARY or OPEN |

The party test is one line:

```c
MovementBlocked = (!M07_GET(Square, MASK0x0004_FAKEWALL_OPEN)
                && !M07_GET(Square, MASK0x0001_FAKEWALL_IMAGINARY));
```

Creatures need one extra permission: `P404_B_AllowMovementOverImaginaryPitsAndFakeWalls`,
which `GROUP1.C` only sets while a creature is closing on the party.

The **sight** test is the only one that does not look at the IMAGINARY bit. It asks only
whether the square is a wall or a closed fake wall - so an illusory wall is opaque to a
creature while being open to its arrows and to its feet. A monster cannot see the party
through one, then walks through it anyway once it has a reason to.

## The census

| level | fake walls | open | imaginary | ornaments allowed |
|---|---|---|---|---|
| 1 | 1 | 0 | 0 | 0 |
| 2 | 9 | 0 | 1 | 1 |
| 3 | 5 | 0 | 3 | 2 |
| 4 | 9 | 0 | 2 | 2 |
| 5 | 13 | 0 | 1 | 6 |
| 6 | 4 | 0 | 0 | 0 |
| 7 | 12 | 0 | 0 | 5 |
| 8 | 5 | 0 | 1 | 2 |
| 9 | 8 | 0 | 1 | 2 |
| 10 | 9 | 0 | 3 | 2 |
| 11 | 6 | 1 | 0 | 2 |
| 12 | 4 | 2 | 0 | 0 |
| 13 | 2 | 0 | 0 | 1 |
| **total** | **87** | **3** | **12** | **25** |

Level 0 has none. The three open ones are level 11 (24,9), level 12 (3,9) and level 12 (8,8).

**Not one fake-wall square holds a thing of any kind** - no objects waiting behind them, no
creatures, nothing: 0 things on 87 squares.

The twelve imaginary walls:

```
level  2  ( 7, 9)
level  3  ( 0, 9)
level  3  ( 7,18)   random ornaments allowed
level  3  (13,21)   random ornaments allowed
level  4  ( 9,10)   random ornaments allowed
level  4  (10, 8)   random ornaments allowed
level  5  (12, 1)   random ornaments allowed
level  8  ( 8,30)   random ornaments allowed
level  9  (16,26)   random ornaments allowed
level 10  (22,27)   random ornaments allowed
level 10  (23,26)
level 10  (23,27)
```

## Who opens them

81 sensors in the dungeon target a fake-wall square - 70 on wall squares, 11 on floor
squares:

| square | type | | count |
|---|---|---|---|
| wall | 1 | ornament click | 52 (32 set, 17 toggle, 3 clear) |
| wall | 2 | click with any object | 4 |
| wall | 3 | click with specific object | 2 |
| wall | 4 | click with specific object removed | 10 |
| wall | 5 | and/or gate | 1 |
| wall | 6 | countdown | 1 |
| floor | 1 | theron/party/creature/object | 3 |
| floor | 2 | theron/party/creature | 2 |
| floor | 3 | party | 6 |

Nearly two thirds are a plain ornament click - press the thing on the wall and the wall
beside it opens. Only eleven of the 81 are floor sensors: a fake wall in Dungeon Master is
something you press, not something you step on.
