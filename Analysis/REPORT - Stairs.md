# Stairs

A staircase is a square type (`C03_ELEMENT_STAIRS`) with two flag bits and no thing of its
own. There are 58 of them, 29 up and 29 down.

```c
#define MASK0x0004_STAIRS_UP                      0x0004
#define MASK0x0008_STAIRS_NORTH_SOUTH_ORIENTATION 0x0008
```

Note what is **not** stored: which way the staircase faces. That is recomputed from the
surrounding walls every time it is needed.

## Eighteen bitmaps, loaded backwards

```c
GraphicIndex = &G079_ai_StairsNativeBitmapIndices[C17_STAIRS_BITMAP_UP_FRONT_D3L];
Counter = (G269_ps_CurrentMap->D.WallSet * C018_STAIRS_GRAPHIC_COUNT) + C090_GRAPHIC_FIRST_STAIRS;
GraphicIndexEnd = Counter + C018_STAIRS_GRAPHIC_COUNT;
while (Counter < GraphicIndexEnd) {
        ...
        *(GraphicIndex--) = Counter++;
}
```

The loop walks the graphics **forwards** and the array **backwards**, so graphic 90 lands in
slot 17 and graphic 107 in slot 0.

| graphic | G079[] | constant | size |
|---|---|---|---|
| 90 | 17 | C17_STAIRS_BITMAP_UP_FRONT_D3L | 80 x 46 |
| 91 | 16 | C16_STAIRS_BITMAP_UP_FRONT_D3C | 96 x 46 |
| 92 | 15 | C15_STAIRS_BITMAP_UP_FRONT_D2L | 64 x 62 |
| 93 | 14 | C14_STAIRS_BITMAP_UP_FRONT_D2C | 96 x 62 |
| 94 | 13 | C13_STAIRS_BITMAP_UP_FRONT_D1L | 32 x 100 |
| 95 | 12 | C12_STAIRS_BITMAP_UP_FRONT_D1C | 160 x 100 |
| 96 | 11 | C11_STAIRS_BITMAP_UP_FRONT_D0C_LEFT | 32 x 44 |
| 97 | 10 | C10_STAIRS_BITMAP_DOWN_FRONT_D3L | 80 x 41 |
| 98 | 9 | C09_STAIRS_BITMAP_DOWN_FRONT_D3C | 96 x 43 |
| 99 | 8 | C08_STAIRS_BITMAP_DOWN_FRONT_D2L | 64 x 62 |
| 100 | 7 | C07_STAIRS_BITMAP_DOWN_FRONT_D2C | 96 x 62 |
| 101 | 6 | C06_STAIRS_BITMAP_DOWN_FRONT_D1L | 32 x 91 |
| 102 | 5 | C05_STAIRS_BITMAP_DOWN_FRONT_D1C | 160 x 91 |
| 103 | 4 | C04_STAIRS_BITMAP_DOWN_FRONT_D0C_LEFT | 32 x 60 |
| 104 | 3 | C03_STAIRS_BITMAP_SIDE_D2L | 16 x 5 |
| 105 | 2 | C02_STAIRS_BITMAP_UP_SIDE_D1L | 32 x 43 |
| 106 | 1 | C01_STAIRS_BITMAP_DOWN_SIDE_D1L | 32 x 39 |
| 107 | 0 | C00_STAIRS_BITMAP_SIDE_D0L | 16 x 13 |

The set is chosen by the map's `WallSet` field. **Every map in Dungeon Master has WallSet 0
and FloorSet 0**, so graphics 90-107 are the only stairs in the game; the next set would
begin at 108, which is where the door sets already live. (Chaos Strikes Back uses the extra
sets.)

Thirty `FRAME`s (`G110`..`G139`) drive these eighteen bitmaps, at graphic 558 offsets 4692
down to 4460 - the array is laid out in reverse declaration order, so `G110` sits at the
highest offset. `G139` at 4460 is immediately followed by `G140_s_Graphic558_Frame_FloorPit_D3L`
at 4452, and `G110`+8 = 4700 = the start of `G109_Box_ChampionPortraitOnWall`, which closes
the chain of anchors through the whole blob.

Every right-hand frame reuses the left-hand bitmap through
`F105_xxxx_DUNGEONVIEW_DrawFloorPitOrStairsBitmapFlippedHorizontally`.

### Two absences and one trick

- **No side view at D3.** A staircase seen edge-on three squares away draws nothing.
- **No centre frame at D0.** Standing on a staircase, the engine draws the `D0C_LEFT`
  bitmap into the `D0L` box and the same bitmap flipped into the `D0R` box - which is why
  the stairwell around you is perfectly symmetric.
- At **D2 and D0** the edge-on view uses one bitmap for up and down alike (graphics 104 and
  107). Only **D1** has a separate up/down pair.

Front or side is decided per frame:

```c
/* DUNGEON.C:1164 */
SquareAspect[C0_ELEMENT] =
   ((Square & MASK0x0008_STAIRS_NORTH_SOUTH_ORIENTATION) >> 3) == M16_IS_ORIENTED_WEST_EAST(Direction)
   ? C18_ELEMENT_STAIRS_SIDE : C19_ELEMENT_STAIRS_FRONT;
```

Footprints are explicitly disabled on stairs squares in the same branch.

## Which way is out?

```c
int F155_ahzz_DUNGEON_GetStairsExitDirection(MapX, MapY)
{
        if (b = !M07_GET(GetSquare(MapX, MapY), MASK0x0008_STAIRS_NORTH_SOUTH_ORIENTATION)) {
                MapX += G233_ai_Graphic559_DirectionToStepEastCount[C1_DIRECTION_EAST];
        } else {
                MapY += G234_ai_Graphic559_DirectionToStepNorthCount[C0_DIRECTION_NORTH];
        }
        t = M34_SQUARE_TYPE(GetSquare(MapX, MapY));
        return (((t == C00_ELEMENT_WALL) || (t == C03_ELEMENT_STAIRS)) << 1) + b;
}
```

Probe one of the two axis neighbours; if it is solid, the exit is the other way. Four lines,
no stored facing, and it produces a direction in the same 0 = north, 1 = east, 2 = south,
3 = west encoding the party uses.

The step tables it leans on live in the **last sixteen bytes of graphic 559** - they are the
first two globals declared in `DUNGEON.C` and therefore the last two in a blob laid out in
reverse:

```
G234_ai_Graphic559_DirectionToStepNorthCount = {-1, 0, 1, 0}   offset 3070
G233_ai_Graphic559_DirectionToStepEastCount  = { 0, 1, 0, -1}  offset 3078
```

## Taking them

```c
VOID F364_xxxx_COMMAND_TakeStairs(P733_B_StairsGoDown)
{
        F267_dzzz_MOVE_GetMoveResult(C0xFFFF_THING_PARTY, G306_i_PartyMapX, G307_i_PartyMapY,
                                     CM1_MAPX_NOT_ON_A_SQUARE, 0);
        G327_i_NewPartyMapIndex = F154_afzz_DUNGEON_GetLocationAfterLevelChange(
                G309_i_PartyMapIndex, P733_B_StairsGoDown ? -1 : 1, &G306_i_PartyMapX, &G307_i_PartyMapY);
        F173_gzzz_DUNGEON_SetCurrentMap(G327_i_NewPartyMapIndex);
        F284_czzz_CHAMPION_SetPartyDirection(
                F155_ahzz_DUNGEON_GetStairsExitDirection(G306_i_PartyMapX, G307_i_PartyMapY));
        F173_gzzz_DUNGEON_SetCurrentMap(G309_i_PartyMapIndex);
}
```

Both call sites pass `M07_GET(Square, MASK0x0004_STAIRS_UP)` as the argument, and the level
delta is `-1` when it is set - a lower map index means nearer the surface. The parameter's
name in the reconstruction reads the opposite way round.

**Three separate things take the stairs, and only one of them is walking onto them:**

| trigger | where |
|---|---|
| moving onto a stairs square | `F366_xxxx_COMMAND_ProcessTypes3To6_MoveParty` spots the destination type and calls `TakeStairs` at once |
| turning left or right while on one | `F365_xxxx_COMMAND_ProcessTypes1To2_TurnParty` checks the square before it even turns |
| moving backward while on one | `F366`, movement arrow index 2, checked before the step is computed |

So the party never really stands on a staircase and looks around: any turn takes it to the
other end, and its facing on arrival is whatever `GetStairsExitDirection` returns. You cannot
walk up stairs backwards.

Sensor processing has a documented special case: moving from a normal square onto stairs
fires the departure sensors on the source but no arrival sensors on the stairs; then the
stairs square's departure sensors fire and the arrival sensors fire on the matching stairs
square on the destination map.

## Everything else is pushed off

```c
/* F267, in the chained-move loop */
if ((DestinationSquareType == C03_ELEMENT_STAIRS) && (Thing != C0xFFFF_THING_PARTY)
                                                  && (ThingType != C14_THING_TYPE_PROJECTILE)) {
        if (!M07_GET(DestinationSquare, MASK0x0004_STAIRS_UP)) {
                MapIndexDestination = GetLocationAfterLevelChange(MapIndexDestination, 1, &x, &y);
                SetCurrentMap(MapIndexDestination);
        }
        Direction = F155_ahzz_DUNGEON_GetStairsExitDirection(x, y);
        x += DirectionToStepEastCount[Direction], y += DirectionToStepNorthCount[Direction];
        Direction = M18_OPPOSITE(Direction);
        ...
} else break;
```

An object thrown at a down staircase falls to the level below and slides one square out of
the far end. Nothing ever comes to rest on a staircase - and the dungeon bears that out:
across all 58 stairs squares there is **not a single thing of any type**.

Creatures cannot enter one at all. `GROUP1.C` requires `SquareType != C03_ELEMENT_STAIRS`
before a creature may step, and `GROUP2.C`'s pathing treats a staircase exactly as it treats
a wall.

Projectiles pass over a staircase freely, except that `PROJEXPL.C:553` forces an impact when
a projectile would fly *from* a stairs square *to* another stairs square. No two stairs
squares in Dungeon Master are adjacent, so that clause never fires - and neither does the
`|| (t == C03_ELEMENT_STAIRS)` half of `GetStairsExitDirection`'s test.

## The census

| level | stairs | up | down | N-S | E-W |
|---|---|---|---|---|---|
| 0 | 1 | 0 | 1 | 0 | 1 |
| 1 | 2 | 1 | 1 | 2 | 0 |
| 2 | 2 | 1 | 1 | 1 | 1 |
| 3 | 3 | 1 | 2 | 2 | 1 |
| 4 | 4 | 2 | 2 | 2 | 2 |
| 5 | 3 | 2 | 1 | 2 | 1 |
| 6 | 3 | 1 | 2 | 1 | 2 |
| 7 | 6 | 2 | 4 | 2 | 4 |
| 8 | 8 | 4 | 4 | 5 | 3 |
| 9 | 7 | 4 | 3 | 3 | 4 |
| 10 | 6 | 3 | 3 | 3 | 3 |
| 11 | 6 | 3 | 3 | 4 | 2 |
| 12 | 5 | 3 | 2 | 3 | 2 |
| 13 | 2 | 2 | 0 | 1 | 1 |
| **total** | **58** | **29** | **29** | **31** | **27** |

Every level has at least one staircase, including level 13, which has two and both go up.

**Two invariants the data honours without exception:**

- **58 of 58** - a staircase lands on a staircase on the target level, after applying the
  per-map coordinate offsets. No staircase in Dungeon Master leads anywhere but to its
  partner.
- **58 of 58** - exactly one of the two axis neighbours is solid. Never both, never neither.
  The runtime probe in `GetStairsExitDirection` is therefore never ambiguous, and the facing
  never needed storing.

Resulting exit directions: 14 north, 15 east, 17 south, 12 west. Adjacent pairs of stairs
squares anywhere in the dungeon: 0. Things sitting on a stairs square: 0.

## BUG0_31 - the sensor that never fires

`C005_SENSOR_FLOOR_PARTY_ON_STAIRS` exists, is documented, and can never trigger:

```c
/* SENSOR.C:496 */
if ((L0771_ui_ThingType != CM1_THING_TYPE_PARTY) || (M34_SQUARE_TYPE(L0777_ui_Square) != C03_ELEMENT_STAIRS)) {
```

The wrong local is tested. `L0771` is not the thing type the surrounding code is working
with - `L0767` is, and the correct variable appears two lines later in the sibling branch.
The first half of the condition is always TRUE, so the sensor is skipped every time.

It costs nothing here. The floor sensor types actually placed in Dungeon Master are:

| type | | count |
|---|---|---|
| 1 | theron/party/creature/object | 50 |
| 2 | theron/party/creature | 13 |
| 3 | party | 172 |
| 4 | object | 1 |
| 6 | group generator | 50 |
| 8 | party possession | 7 |

Type 5 is not among them - and neither are 0, 5, 7 and 9. Four of the ten documented floor
sensor types are never used anywhere in the game.
