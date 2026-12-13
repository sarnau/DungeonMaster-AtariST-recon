# Movement and falling

Every square change in *Dungeon Master* - the party walking, a creature shuffling, a thrown dagger crossing a
tile, an object dropped on the floor - goes through one function,
`F267_dzzz_MOVE_GetMoveResult_COPYPROTECTIONCE`. It is 370 lines long, it takes two coordinate pairs that
double as a mode selector, and it can relocate the same thing up to a thousand times before it comes to rest.

![movement and falling](movement.png)

---

## 1. The coordinate system

```c
int G233_ai_Graphic559_DirectionToStepEastCount[4]  = { 0, 1, 0, -1 };
int G234_ai_Graphic559_DirectionToStepNorthCount[4] = { -1, 0, 1, 0 };
```

North is `-Y`, east is `+X`, and those eight numbers are the entire geometry of the game.
`F150_wzzz_DUNGEON_UpdateMapCoordinatesAfterRelativeMovement` takes a direction, a forward count and a
right count, applies the forward step, normalizes `direction + 1` and applies the right step - one routine
used by the party, by creatures, by stairs exits and by the `CLIMB DOWN` action. Chaos Strikes Back rewrote
it in hand-written 68000 assembly (`CHANGE7_16_OPTIMIZATION`); every Dungeon Master release keeps the C.

The four movement arrows map onto it through a second pair of tables in graphic 561:

| arrow | 0 forward | 1 right | 2 backward | 3 left |
|---|---|---|---|---|
| `G465_MovementArrowToStepForwardCount` | 1 | 0 | -1 | 0 |
| `G466_MovementArrowToStepRightCount` | 0 | 1 | 0 | -1 |
| hit box | (263,289)-(125,145) | (291,318)-(147,167) | (263,289)-(147,167) | (234,261)-(147,167) |

There are no diagonal moves anywhere in the engine: both tables hold only 0 and +/-1, and every caller
passes exactly one non-zero count. Turning is free - `F365_xxxx_COMMAND_ProcessTypes1To2_TurnParty` costs no
tick and no stamina, and because `CHAMPION.Cell` is an absolute compass cell, turning changes who stands in
front without moving anybody.

## 2. Asking to move

`F366_xxxx_COMMAND_ProcessTypes3To6_MoveParty` charges before it checks:

```c
F325_bzzz_CHAMPION_DecrementStamina(i, ((Champion->Load * 3) / F309_awzz_CHAMPION_GetMaximumLoad(Champion)) + 1);
```

Between 1 and 4 stamina per champion per step, paid before the engine knows whether the move is legal.
`BUG0_50`: dead champions pay too, using the load they had when they died - which is why a champion brought
back at a Vi Altar has less stamina than he had when he fell. Chaos Strikes Back 2.1 added the health test.

Then the destination is tested, in this order:

| condition | result |
|---|---|
| stairs under you, backward arrow | `F364_xxxx_COMMAND_TakeStairs`, return |
| destination is stairs | remove from the square, then `TakeStairs`, return |
| destination is `C00_ELEMENT_WALL` | blocked |
| destination is `C04_ELEMENT_DOOR` and the state is not OPEN, not `CLOSED_ONE_FOURTH`, not `DESTROYED` | blocked |
| destination is `C06_ELEMENT_FAKEWALL`, not open, not imaginary | blocked |
| a group stands there | blocked, and the group receives event 31 *party is adjacent* |

A door one quarter closed is still walkable - that is the frame you can duck under. An imaginary fake wall
is walkable from both sides; a real one only when open. Note what is **not** in the list: an open pit is not
a barrier to the party at all. You walk in.

## 3. Walking into a wall hurts

```c
blocked = F321_AA29_CHAMPION_AddPendingDamageAndWounds_GetDamage(
              first = F286_hzzz_CHAMPION_GetTargetChampionIndex(destX, destY,
                          M21_NORMALIZE(arrowIndex += (G308_i_PartyDirection + 2))),
              1, MASK0x0008_TORSO | MASK0x0010_LEGS, C2_ATTACK_SELF);
if (first != (second = F286_hzzz_CHAMPION_GetTargetChampionIndex(destX, destY, M17_NEXT(arrowIndex))))
        blocked |= F321_...(second, 1, TORSO | LEGS, C2_ATTACK_SELF);
```

One point of `C2_ATTACK_SELF` damage - the attack type whose wound defence is halved before it is applied -
and it can wound the torso or the legs. `F286` does not simply look at the front cell: it asks
`F229_hzzz_GROUP_SetOrderedCellsToAttack` for the four cells in attack order and returns the first holding a
*living* champion, so the bump always lands on somebody. The two calls start from different cells and
usually resolve to two different champions; when they resolve to the same one the second hit is skipped.

The damage return value is then reused as the blocked flag. A party of **zero** champions - the hall of
champions before anyone is recruited - takes the empty branch instead and keeps the square-type verdict, so
it is stopped by the wall but never hurt by it. Being blocked also flushes the command queue with
`F357_qzzz_COMMAND_DiscardAllInput`, which is why holding down a direction against a wall does not queue up
a burst of steps that fire the moment the wall opens.

## 4. Speed

```c
if (maximumLoad > load) {                       /* BUG0_72: should be >= */
        ticks = 2;
        if (((long)load << 3) > ((long)maximumLoad * 5)) ticks++;      /* above 62.5 % */
        woundTicks = 1;
} else {
        ticks = 4 + (((load - maximumLoad) << 2) / maximumLoad);
        woundTicks = 2;
}
if (Wounds & MASK0x0020_FEET)          ticks += woundTicks;
if (feet == C194_ICON_ARMOUR_BOOT_OF_SPEED) ticks--;
```

| load / max | ticks | real time |
|---|---|---|
| 30% | 2 | 0.44 s |
| 60% | 2 | 0.44 s |
| 63% | 3 | 0.66 s |
| 90% | 3 | 0.66 s |
| 100% | 4 | 0.88 s |
| 125% | 5 | 1.10 s |
| 150% | 6 | 1.32 s |
| 200% | 8 | 1.76 s |

`F366` takes the **maximum** of these across every living champion and stores it in
`G310_i_DisabledMovementTicks`; the main loop decrements it once per tick and
`F380_xzzz_COMMAND_ProcessQueue` refuses to dequeue another move command while it is non-zero. One
overloaded champion slows the whole party, and `BOOT OF SPEED` only helps if the champion wearing it was
the slowest. `BUG0_72` is the `>` on the first line: at exactly the maximum load the interface still draws
the Load figure in yellow while the engine has already switched to the overloaded formula.

Maximum load is `(STRENGTH * 8) + 100`, stamina-adjusted by `F306`, minus a quarter if the legs are wounded
or an eighth for any other wound, plus a sixteenth for `ELVEN BOOTS`, rounded up to a multiple of ten.
Being tired makes you weaker, which makes you slower - the only feedback loop in the movement code.

## 5. Throwing something also stops you

```c
G311_i_ProjectileDisabledMovementTicks = 4;
G312_i_LastProjectileDisabledMovementDirection = G308_i_PartyDirection;
```

`F380` refuses a move command if `G310` is non-zero, **or** if `G311` is non-zero and the requested
direction equals the direction the last object was thrown in. Four ticks, just under a second, so the party
cannot chase its own dagger and be hit by it.

`BUG0_46`: only `F328_nzzz_CHAMPION_IsObjectThrown` sets it. Shooting a bow, casting a projectile spell,
`Lightning`, `Dispell`, `Fireball`, `Spit` and `Invoke` all leave `G311` at zero, so you can run into your
own fireball. Chaos Strikes Back 2.1 added the same two lines to `F326_ozzz_CHAMPION_ShootProjectile`.

## 6. F267 - one function that relocates anything

```c
BOOLEAN F267_dzzz_MOVE_GetMoveResult_COPYPROTECTIONCE(
        THING thing, int sourceMapX, int sourceMapY, int destMapX, int destMapY)
```

| source | destination | meaning |
|---|---|---|
| >= 0 | >= 0 | move from one square to another |
| < 0 (`CM1_MAPX_NOT_ON_A_SQUARE`) | >= 0 | place on the destination square |
| >= 0 | < 0 | remove from the source square |
| `CM2_MAPX_PROJECTILE_ASSOCIATED_OBJECT` | >= 0 | place, but ignore absolute teleporter rotation |

It returns FALSE when the thing was moved. A non-zero return means the caller's `GROUP` is gone or its
`ACTIVE_GROUP` index has changed - killed by a projectile on the way, killed by the fall, not allowed on the
destination map, blocked by the party, or teleported on or off the party map. Every group caller has to
check it; the party never does, because for the party it is always FALSE.

The result is left in five globals rather than returned: `G397_i_MoveResultMapX`, `G398_i_MoveResultMapY`,
`G399_ui_MoveResultMapIndex`, `G400_i_MoveResultDirection` and `G401_ui_MoveResultCell`.

## 7. The chain

```c
L0728_i_ChainedMoveCount = 1000;   /* No more than 1000 chained moves at once
                                      (in a chain of teleporters and pits for example) */
while (--L0728_i_ChainedMoveCount) {
        square = G271_ppuc_CurrentMapData[destMapX][destMapY];
        if      (type == C05_ELEMENT_TELEPORTER) { ...; continue; }
        else if (type == C02_ELEMENT_PIT && !levitates && OPEN && !IMAGINARY) { ...; continue; }
        else if (type == C03_ELEMENT_STAIRS && thing is not party and not projectile) { ...; continue; }
        else break;
}
```

Arriving somewhere can move you again. Four things break the loop: an ordinary square; a closed teleporter
or pit; a scope that does not admit whatever is moving; and a teleporter that names its own square as its
target (`L0724_B_DestinationIsTeleporterTarget`), which applies the rotation and then stops.

The real dungeon exercises it. Of the 179 teleporters, **32 point at a square that is itself a teleporter**
and **22 name their own square**. Of the 31 open pits, two drop onto a teleporter square and one drops onto
another pit. Nothing in *Dungeon Master* loops forever, so the guard of a thousand is insurance for the
dungeons the engine expected to be given later.

Stairs are the odd case. The party never enters a stairs square through `F267` - `COMMAND` handles that -
but an object that arrives on one is bounced back off:

```c
if (!MASK0x0004_STAIRS_UP) fall one level first;
direction = F155_ahzz_DUNGEON_GetStairsExitDirection(destX, destY);
destX += G233_...StepEastCount[direction];  destY += G234_...StepNorthCount[direction];
direction = M18_OPPOSITE(direction);
cell = M21_NORMALIZE((((cell - direction + 1) & 0x0002) >> 1) + direction);
```

so it ends up on the square in front of the staircase, in one of the two cells nearest it. **Nothing can
come to rest on a staircase.** The dungeon has 58 stairs squares, 29 up and 29 down.

## 8. Impacts happen mid-step

`F266_xxxx_MOVE_IsKilledByProjectileImpact` runs *before* anything is moved, and it tests three positions,
not two: the source square, an imaginary intermediary square, and the destination square. The source comment
draws the case that forced it:

```
Party:      Projectiles on target square:   Incorrect result without the intermediary test:
00    ->    00                         00
01          P0                         P1
```

A champion in the trailing cell would slide diagonally past a projectile in the leading cell of the next
square and never touch it. The engine copies the champion into the cell he will occupy halfway through the
step - `M19_PREVIOUS(primary)` and `M17_NEXT(secondary)` - and only then scans the destination square.

The intermediary array is built only when the two squares are **adjacent**:
`abs(srcX - dstX) + abs(srcY - dstY) == 1`, so a teleport is never checked for impacts on the way. Impact
processing restarts the whole square scan with a `goto` every time a projectile is consumed, because
deleting the projectile's event mutates the list being walked.

## 9. Falling

```c
if ((destinationSquareType == C02_ELEMENT_PIT) && !thingLevitates
 && M07_GET(square, MASK0x0008_PIT_OPEN) && !M07_GET(square, MASK0x0001_PIT_IMAGINARY)) {
        if (drawDungeonViewWhileFalling && !G402_B_UseRopeToClimbDownPit)
                F128_rzzz_DUNGEONVIEW_Draw_COPYPROTECTIONF(G308_i_PartyDirection, destX, destY);
        mapIndexDestination = F154_afzz_DUNGEON_GetLocationAfterLevelChange(mapIndexDestination, 1, &destX, &destY);
        if (thing == C0xFFFF_THING_PARTY) {
                if (G402_B_UseRopeToClimbDownPit)
                        for each living champion
                                F325_bzzz_CHAMPION_DecrementStamina(i, ((Load * 25) / GetMaximumLoad(champion)) + 1);
                else if (F324_aezz_CHAMPION_DamageAll_GetDamagedChampionCount(20, MASK0x0010_LEGS | MASK0x0020_FEET, C2_ATTACK_SELF))
                        F064_aadz_SOUND_RequestPlay(C06_SOUND_SCREAM, ...);
                G402_B_UseRopeToClimbDownPit = FALSE;
        } else if (thingType == C04_THING_TYPE_GROUP)
                outcome = F191_aayz_GROUP_GetDamageAllCreaturesOutcome(group, srcX, srcY, 20, FALSE);
}
```

A fall is attack 20 to the legs and feet at `C2_ATTACK_SELF`, so wound defence is halved. `F324` spreads it
as `17 + rnd(0..5)` per champion - 17 to 22 each. Creatures take 20 through the group damage path. Every
extra level in a chain is another full 20.

The `ROPE` turns exactly the same code into a climb: no view redraw, no damage, and instead a stamina charge
of `(Load * 25 / maximumLoad) + 1` - up to twenty-five times the cost of an ordinary step, paid by every
living champion. `F407` sets `G402_B_UseRopeToClimbDownPit` only if the square **ahead** is a pit, and the
flag is cleared inside `F267` the moment it is used, so exactly one level of a chain is climbed and any pit
below it is fallen into normally. `BUG0_56`: in versions before 1.3b French you can rope down a pit that has
a group levitating over it.

A level change is pure arithmetic on the map headers. Every `MAP` carries `OffsetMapX`, `OffsetMapY` and a
`Level`; `F154` converts local coordinates to world coordinates, adds the delta, and searches for the map
whose rectangle contains the result:

| map | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| offset | 0,0 | 0,14 | 5,10 | 0,0 | 5,0 | 5,5 | 5,5 | 20,11 | 12,5 | 10,10 | 10,10 | 20,20 | 25,30 | 25,32 |
| size | 19x19 | 32x32 | 32x32 | 32x32 | 30x31 | 32x32 | 30x31 | 32x32 | 31x32 | 31x32 | 31x32 | 32x31 | 22x20 | 26x13 |

Fall off the edge of the map below and `F154` returns `CM1_MAP_INDEX_NONE`.

## 10. Where the dungeon's pits actually go

| level | 1 | 2 | 3 | 4 | 5 | 7 | 8 | 11 | 12 | total |
|---|---|---|---|---|---|---|---|---|---|---|
| pits | 3 | 4 | 2 | 26 | 2 | 14 | 3 | 8 | 5 | 67 |
| open | 3 | 4 | 2 | 1 | 2 | 8 | 2 | 4 | 5 | 31 |

Level 4 is the pit level - 26 of them, and 25 are shut, waiting for a sensor. Level 7 is where you actually
fall: 8 of its 14 are open. Of the 31 open pits, 28 drop onto plain corridor and three do something else:

| pit | lands on | |
|---|---|---|
| level 1 (13,15) | level 2 (8,19) | teleporter |
| level 2 (6,16) | level 3 (11,26) | teleporter |
| level 7 (1,1) | level 8 (9,7) | another pit - and on down to level 9 |

That last one is the only two-level fall in the game, and the only place `BUG0_28` and `BUG0_71` can be
seen: the view is redrawn for each map traversed, but using the graphics of the map you started on, and with
no delay at all on a fast machine. `BUG0_27` is the matching one for sleep - in 1.0 and 1.1 a pit opening
under a sleeping party draws the dungeon view during the fall, without floor or ceiling; 1.2 added the
`&& !G300_B_PartyIsSleeping` that suppresses it.

Not one pit in *Dungeon Master* is imaginary, and only four are invisible - all on level 11.

## 11. The trail you leave

```c
for (i = G407_s_Party.ScentCount; i >= 24; i--) F316_aizz_CHAMPION_DeleteScent(0);
if (i) F317_adzz_CHAMPION_AddScentStrength(srcX, srcY, (int)(G313_ul_GameTime - G362_l_LastPartyMovementTime));
G362_l_LastPartyMovementTime = G313_ul_GameTime;
G407_s_Party.ScentCount++;
G407_s_Party.Scents[i].Location = { destX, destY, mapIndexDestination };
G407_s_Party.ScentStrengths[i] = 0;
F317_adzz_CHAMPION_AddScentStrength(destX, destY, MASK0x8000_MERGE_CYCLES | 24);
```

Only the party writes scents, and only on a real change of square. The ring holds 24 packed locations -
five bits of X, five of Y and six of map index - so the trail crosses levels.

`F317` is stranger than it looks. Its two coordinate parameters are never used (the whole `SCENT` it builds
from them is marked `BUG0_00` useless code), and the strength it computes from the **last** entry is then
written to **every** entry in the ring:

```c
while (L0954_i_ScentIndex--) {
        if (!L0956_B_CycleCountDefined) {
                L0956_B_CycleCountDefined = TRUE;
                P659_i_CycleCount = merge ? max(ScentStrengths[i], cycles) : min(80, ScentStrengths[i] + cycles);
        }
        G407_s_Party.ScentStrengths[L0954_i_ScentIndex] = P659_i_CycleCount;
}
```

So after each step the entire trail carries the same number, 24, and `F331` decays all of them except the
newest by one per call. **The trail a creature smells has no gradient**: every square the party has visited
in the last 24 moves smells exactly as strong as every other, until it ages out. The first
`AddScentStrength` call - the one carrying the elapsed time since the last move - is overwritten a few lines
later by the second and changes nothing at all.

## 12. Departure and arrival

```c
F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval(x, y, thing, partySquare, addThing)
```

A move ends with two sensor calls - one on the source square with `addThing = FALSE`, one on the destination
with `TRUE`. That pair is what makes pressure pads work, and the order is what makes a stepped-off pad
release before the stepped-on pad fires.

Levitating things skip it entirely: `F163_amzz_DUNGEON_LinkThingToList` and
`F164_dzzz_DUNGEON_UnlinkThingFromList` move them without ever touching a sensor, which is why a levitating
creature crosses a pressure pad unnoticed.

```c
BOOLEAN F264_avzz_MOVE_IsLevitating(THING thing) {
        if (type == C04_THING_TYPE_GROUP) return GET(CreatureAttributes, MASK0x0020_LEVITATION);
        if (type == C14_THING_TYPE_PROJECTILE) return TRUE;
        return FALSE;
}
```

`BUG0_26` and `BUG0_29` are both this function: explosions are not projectiles, so they are not levitating.
An explosion falls into a pit opened under it, and an explosion moved by a teleporter or a pit triggers
floor sensors on its destination square.

If the party lands on a square holding a creature group, `F188_aozz_GROUP_DropGroupPossessions` and
`F189_awzz_GROUP_Delete` simply erase it. If a `GROUP` tries to move onto the party or onto another group it
is removed from the dungeon and `F265_xxxx_MOVE_CreateEvent60To61_MoveGroup` books a
`C60_EVENT_MOVE_GROUP_SILENT` or `C61_EVENT_MOVE_GROUP_AUDIBLE` five ticks later to try again - which is how
a creature teleported into an occupied square eventually appears. `BUG0_24` is the famous consequence: Lord
Chaos can teleport into a Black Flame and stay invisible until the Black Flame is killed.

## 13. Bugs on this path

| bug | effect |
|---|---|
| `BUG0_26` | an explosion falls into a pit opened under it - `F264` should return TRUE for explosions |
| `BUG0_27` | 1.0/1.1 draw the dungeon view while a sleeping party falls, without floor or ceiling |
| `BUG0_28` | falling through several maps draws each one with the graphics of the map you started on |
| `BUG0_29` | an explosion moved by a teleporter or a pit triggers floor sensors on arrival |
| `BUG0_46` | movement is only disabled after *throwing*, not after shooting or casting - you can run into your own fireball |
| `BUG0_50` | dead champions pay movement stamina, using the load they carried when they died |
| `BUG0_56` | you can rope down a pit that has a group levitating over it |
| `BUG0_71` | on a fast machine the falling animation has no delay at all |
| `BUG0_72` | `>` instead of `>=`: at exactly maximum load the party already moves at overloaded speed while the Load figure is still yellow |
| `BUG0_22` | two things on a closed teleporter or pit that end up on the same square when it opens make `F249` loop forever |

---

Data: [pit_landings.csv](pit_landings.csv) - all 67 pit squares with the square each one drops onto.

Sources: `MOVE.C` `F262`-`F267`, `COMMAND.C` `F364` / `F365` / `F366` / `F380`, `CHAMPION.C` `F285` / `F286` /
`F309` / `F310` / `F317` / `F325`, `DUNGEON.C` `F150` / `F154` / `F155`, `SENSOR.C` `F276`, `TIMELINE.C`
`F249` / `F251` / `F252`, `GROUP1.C` `F202`, `MENUS.C` `C010_ACTION_CLIMB_DOWN`.
Data: graphic 559 (direction step tables at 3070 and 3078), graphic 561 (arrow step tables and hit boxes),
graphic 562 (`G002` arrow box), graphic 13, `DUNGEON.DAT` map headers and square bytes.
