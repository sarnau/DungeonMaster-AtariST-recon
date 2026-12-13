# Creature groups and line of sight (DM v1.2 English)

Code references are to the ReDMCSB reconstruction under
`decomp/reference/ReDMCSB/SOURCE/ENGINE/` — `GROUP1.C`, `GROUP2.C`, `DUNGEON.C`,
`STARTND2.C`. Data module: [groups_data.py](groups_data.py). Renderer:
[render_groups.py](render_groups.py).

This is the layer underneath [REPORT - Creature AI.md](REPORT%20-%20Creature%20AI.md): not what a
monster decides, but what it *is* — four creatures sharing one square and one byte — and what it
can actually see.

![creature groups and line of sight](creature_groups.png)

## One byte with two meanings

```c
typedef struct {                        typedef struct {
        THING Next;                             int  GroupThingIndex;   /* -1 = free slot */
        THING Slot;                             unsigned char Directions;  /* 2 bits x 4 */
        unsigned char Type;                     unsigned char Cells;       /* 2 bits x 4 */
        unsigned char Cells;                    unsigned char LastMoveTime;
#define ActiveGroupIndex Cells                  unsigned char DelayFleeingFromTarget;
        unsigned int  Health[4];                unsigned char TargetMapX, TargetMapY;
        unsigned int  Behavior     :4;          unsigned char PriorMapX, PriorMapY;
        unsigned int  Count        :2;          unsigned char HomeMapX, HomeMapY;
        unsigned int  Direction    :2;          unsigned char Aspect[4];
        unsigned int  DoNotDiscard :1;  } ACTIVE_GROUP;   /* 16 bytes, never saved */
} GROUP;   /* 16 bytes, saved */
```

`GROUP.Cells` is the packed cell of each creature — *unless* the group is on the party's map, in
which case the same byte is an index into the `ACTIVE_GROUP` pool and the real cells live there.
Four functions know this, and nothing else does:

```c
unsigned int F145_rzzz_DUNGEON_GetGroupCells(group, mapIndex) {
        cells = group->Cells;
        if (mapIndex == G309_i_PartyMapIndex)
                cells = G375_ps_ActiveGroups[cells].Cells;    /* it was an index all along */
        return cells; }
```

`Directions` is overloaded the other way round. Off the party's map a group stores a single 2-bit
`Direction` and `F147` expands it through a four-byte table in graphic 559:

```
G258_auc_Graphic559_GroupDirections = { 0x00, 0x55, 0xAA, 0xFF }
```

— "all four creatures facing north / east / south / west". Individual facings exist only while the
party is on the same level, and `F184` collapses them back to one on the way out
(`M21_NORMALIZE(directions)` keeps creature 0's and throws the other three away).

## Packing four creatures into eight bits

```c
#define M50_CREATURE_VALUE(groupvalue, creatureindex) \
                (((groupvalue) >> ((creatureindex) << 1)) & 0x0003)
```

Cells and Directions share the format, and `F178_GROUP_GetGroupValueUpdatedWithCreatureValue` is the
only writer. `C255_SINGLE_CENTERED_CREATURE` (255) is the escape hatch: one creature filling the
square, present in every cell, which is why `F176` returns "creature 1" immediately for any cell.

Half-square creatures — **Pain Rat, Ruster, Magenta Worm** — occupy two adjacent cells, and `F176`
rounds the query down to the pair before searching:

```c
if ((F147_aawz_DUNGEON_GetGroupDirections(group, map) & 1) == (cell & 1))
        cell = M20_PREVIOUS(cell);
do { creatureCell = M50_CREATURE_VALUE(groupCells, i);
     if ((creatureCell == cell) || (creatureCell == M17_NEXT(cell)))
             return M00_INDEX_TO_ORDINAL(i); } while (i--);
```

`F205` pairs them again when they turn: setting creature *i*'s direction also sets creature *i^1*,
and a static `(time, activeGroup)` pair stops that happening twice in one tick.

## The pool is 60 slots, and nothing checks twice

`F196` allocates 60 `ACTIVE_GROUP` structures once, permanently, and marks them free with
`GroupThingIndex = -1`. `F183` linear-searches for the first free one:

```c
while (activeGroup->GroupThingIndex >= 0) {
        if (++index >= G376_ui_MaximumActiveGroupCount) return;      /* BUG0_11 */
        activeGroup++; }
```

That early return avoids an out-of-bounds write into the pool — and leaves the group with no slot at
all, which every other function assumes exists. The `Cells` byte is then used as a pool index anyway,
and writes land in `G370_ps_Events` and `G371_pi_Timeline`, allocated immediately before it.

Three things keep the shipped dungeons safe: `F185` refuses to generate a group on the party map with
fewer than five slots left, a creature will not walk onto an open pit, and no cross-map teleporter in
Dungeon Master can carry a group to a map that allows it.

**Measured on the real dungeon: the busiest level holds 23 groups. The margin is 37.**

## Every group the designers placed

182 `GROUP` things holding 303 creatures, across 14 levels:

| | |
|---|---|
| creatures per group | 1: **114**  2: 37  3: 9  4: 22 |
| `Cells` = 255 (one centred creature) | 114 — exactly the single-creature groups |
| stored `Behavior` | wander, all 182 |
| stored `Direction` | north 170, west 6, east 3, south 3 |
| `DoNotDiscard` | set on all 182 |

Behaviour and facing are effectively not authored at all: both are overwritten by the engine the
moment the party arrives, through `F195 → F183 → F180`.

## Arriving on a level, and leaving it

`F003_MAIN_ProcessNewPartyMap` does the swap in one breath:

```c
F194_hzzz_GROUP_RemoveAllActiveGroups();      /* write Cells and Direction back */
F174_aozz_DUNGEON_SetCurrentMapAndPartyMap(mapIndex);
...
F195_akzz_GROUP_AddAllActiveGroups();         /* scan every square of the new map */
```

`F195` walks the whole map column by column and, for each `GROUP` it finds, calls `F181` to delete
stale events, `F183` to hand out a pool slot and `F180` to schedule the first behaviour update one
tick later. **That is BUG0_63**: because `F195` always runs, a group's directions and active state
are reinitialised even when they came straight out of a saved game.

---

# Line of sight

## The cone: one test, rotated by exchanging registers

```c
BOOLEAN F227_qzzz_GROUP_IsDestinationVisibleFromSource(dir, sx, sy, dx, dy)
{
        switch (dir) {                    /* rotate the problem onto the west case */
           case SOUTH: asm { exg sx,dy   exg dx,sy }  break;
           case EAST:  asm { exg sx,dx   exg sy,dy }  break;
           case NORTH: asm { exg sx,sy   exg dx,dy }        }
        return ((sx -= (dx - 1)) > 0) && (abs(sy - dy) <= sx);
}
```

There is exactly one visibility rule in Dungeon Master, and rotating it costs three instructions.

The shape is a 45° cone **plus one square of slack**: at distance *d* it is `2d + 3` wide, so a
creature also sees the two squares directly beside it. That slack makes the four cones overlap along
both diagonals, and the overlap is total — of the 169 offsets within six squares, 100 belong to
exactly one cone, 64 to two, 4 to three, and only the creature's own square to all four. **There is
no offset outside all four cones.** Turning never blinds a creature; it only moves the blind spot.

That property is load-bearing, because `F228`'s scan has no bound:

```c
        direction = NORTH;
        do { if (F227(direction, sx,sy, dx,dy)) {
                     ...
                     return direction; }
             direction++; } while ();        /* no exit test - the cones always cover */
```

`F228_GROUP_GetDirectionsWhereDestinationIsVisibleFromSource` returns a **primary** direction and
leaves a **secondary** one in `G363_i_SecondaryDirectionToOrFromParty`. On a shared row or column the
primary is exact and the secondary is a coin flip between the two perpendiculars. Off-axis, the
target sits inside two adjacent cones and a single `M05_RANDOM(2)` decides which is called primary —
that one coin flip is why a creature approaching diagonally weaves instead of stair-stepping.

The previous-direction test inside the loop is guarded by `(direction != NORTH)` because for any
later direction the loop has already tested and rejected the one before it.

## Range is Manhattan, and it shrinks when you put your torch out

`F200_GROUP_GetDistanceToVisibleParty` applies the filters in this order:

1. party invisible and the creature lacks `MASK0x0800_SEE_INVISIBLE` → nothing;
2. `MASK0x0004_SIDE_ATTACK` → **skip the cone entirely**, this creature sees in all directions;
3. otherwise `F227` for each *distinct* facing among the creatures in the group;
4. sight range;
5. `F199` — the ray.

```c
sightRange = M54_SIGHT_RANGE(creatureInfo->Ranges);
if (!M07_GET(creatureInfo->Attributes, MASK0x1000_NIGHT_VISION))
        sightRange -= G304_i_DungeonViewPaletteIndex >> 1;
if (G381_ui_CurrentGroupDistanceToParty > F025_GetMaximumValue(1, sightRange))
        return 0;
```

`G304_i_DungeonViewPaletteIndex` is set by `F337_INVENTORY_SetDungeonViewPalette` from the party's
**own** light: 0 with torches blazing, 5 in the dark (and forced to 0 on difficulty-0 maps). So the
subtraction runs the direction players do not expect — **walking around lit lets every ordinary
monster see you up to two squares further than walking in the dark does.** The ten night-vision
creatures are unaffected either way.

Distance is Manhattan (`F226_GROUP_GetDistanceBetweenSquares`, `M38_DISTANCE`), never Euclidean, and
it is tested *before* the ray — so a creature two squares away round a corner is out of range before
it is out of view.

Five creatures ignore the cone entirely: **Wizard Eye, Screamer, Ghost, Black Flame, Water
Elemental**. A Ghost with sight 3 therefore sees all 24 squares within three; a Skeleton with the
same 3 sees eleven.

The cone's share of the diamond falls as range grows:

| sight range | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 |
|---|---|---|---|---|---|---|---|---|
| squares in Manhattan range | 4 | 12 | 24 | 40 | 60 | 84 | 144 | 220 |
| of those, inside the cone | 3 | 6 | 11 | 16 | 23 | 30 | 48 | 70 |
| | 75% | 50% | 46% | 40% | 38% | 36% | 33% | 32% |

## The ray

```c
C = ((dominantAxisDelta) << 6) / otherAxisDelta;      /* the ideal slope, x64 */
A = |slope(step in x) - C| ;  B = |slope(step in y) - C| ;
if (A < B) pathX += xstep; else pathY += ystep;
if (blocked(pathX,pathY) && ((A != B) || blocked(pathX += xstep, pathY -= ystep)))
        return 0;
```

`F199_GROUP_GetDistanceBetweenUnblockedSquares` walks the line **backwards, from the party towards
the creature**, one square at a time, until the remaining distance is 1. It never tests either
endpoint. Fixed point with six fractional bits, no multiplication in the inner test.

Two details give creatures more sight than a strict Bresenham line would:

- **A tie means the line runs exactly between two squares**, and the sight squeezes through if
  *either* is open — that is the `(A != B) || blocked(...)` clause, which un-does the step it just
  took and tries the other one.
- **On an exact diagonal** a different branch runs, and *both* orthogonal neighbours must be blocked
  to stop the ray. Creatures see, and shoot, through a doorway corner.

The callback is the whole difference between the two senses:

| | blocks |
|---|---|
| `F197_GROUP_IsViewPartyBlocked` | wall; unopened fake wall; a door closed ¾ or fully — unless its `DOOR_INFO` has `MASK0x0001_CREATURES_CAN_SEE_THROUGH` |
| `F198_GROUP_IsSmellPartyBlocked` | wall; unopened fake wall. **A door never blocks a smell.** |

## What a monster actually sees

Running the whole pipeline over every directional group actually placed in the dungeon, on its own
level, with the real geometry:

| | squares | |
|---|---|---|
| within Manhattan sight range | 4,392 | 100% |
| inside the facing cone | 1,823 | 42% |
| still visible once the walls are traced | **539** | **12%** |

The **median directional group in Dungeon Master can see three squares.** Half the monsters in the
game see three or fewer.

The poster works one case through: the Giggler on level 7 at (24,9), sight 6, facing north. Its
Manhattan diamond holds 84 squares; the cone keeps 30; two of those are wall and two more are open
floor whose ray dies on a single corner, leaving 26.

## Which cell gets hit

Once a creature and a champion are adjacent, `F229_GROUP_SetOrderedCellsToAttack` turns "where is the
attacker" into a search order over the four cells of the target square:

```c
index = F228_GetDirectionsWhereDestinationIsVisibleFromSource(target, attacker) << 1;
if (!(index & 2)) championCell++;                    /* north / south */
index += (championCell >> 1) & 1;
F007_CopyBytes(G023_aac_Graphic562_OrderedCellsToAttack[index], out, 4);
```

`G023` is 32 bytes in graphic 562 — eight rows of four:

| index | direction | | order |
|---|---|---|---|
| 0 | from the north | near cell A | 0 1 3 2 |
| 1 | from the north | near cell B | 1 0 2 3 |
| 2 | from the east | near cell A | 1 2 0 3 |
| 3 | from the east | near cell B | 2 1 3 0 |
| 4 | from the south | near cell A | 3 2 0 1 |
| 5 | from the south | near cell B | 2 3 1 0 |
| 6 | from the west | near cell A | 0 3 1 2 |
| 7 | from the west | near cell B | 3 0 2 1 |

`F177_GROUP_GetMeleeTargetCreatureOrdinal` walks that list through `F176` and returns the first cell
holding a creature, so a blow always lands on whatever is nearest the champion who threw it. A single
centred creature answers on the very first probe — which is why big monsters are never missed.

## Four different ways to be stopped

`F202_GROUP_IsMovementPossible` returns one boolean and sets four globals saying *why*, which is how
`F209` decides what to do instead of moving:

```
G387_B_GroupMovementBlockedByWallStairsPitFakeWallFluxcageTeleporter
G388_T_GroupMovementBlockedByGroupThing
G389_B_GroupMovementBlockedByDoor
G390_B_GroupMovementBlockedByParty
```

The tests, in order: `MovementTicks == C255_IMMOBILE` (only the **Black Flame**); off the map, a
wall, stairs, an open pit unless the creature has `MASK0x0020_LEVITATION`, an unopened fake wall; a
Fluxcage, but only for an archenemy; an open teleporter whose scope includes creatures and whose
target map does not allow this one — but only if `M59_WARINESS >= 10`; the party's own square; a door
closed higher than `M51_HEIGHT` unless the creature is `MASK0x0040_NON_MATERIAL`; and finally another
group already standing there.

Wariness ≥ 10 is met by **Vexirk, Materializer, Demon, Lord Chaos, Red Dragon, Lord Order, Grey
Lord** — the only creatures in the game that will not walk into a teleporter that would strand them.

`G384_ac_GroupMovementTestedDirections` caches which of the four have already been tried this tick,
so `F203_GetFirstPossibleMovementDirectionOrdinal` never tests the same one twice.
`F204_IsArchenemyDoubleMovementPossible` checks the square *two* steps away — Lord Chaos and his kin
move two squares at a time — and `F209` escalates through the directions as the trap closes:

```c
if (F204(..., direction = primaryDirectionToParty) ||
    F204(..., direction = G363_i_SecondaryDirectionToOrFromParty) ||
    (G386_ui_FluxCageCount     && F204(..., direction = M18_OPPOSITE(direction))) ||
    ((G386_ui_FluxCageCount>=2) && F204(..., direction = M18_OPPOSITE(primaryDirectionToParty))))
```

The more Fluxcages he has bumped into this tick, the more escape directions he will consider. And the
`F203` call immediately above it is **BUG0_00 — its result is discarded**, so nothing checks the
square he passes *over*: when Lord Chaos jumps two squares he jumps straight through walls.

## Turning

```c
if (M21_NORMALIZE(M50_CREATURE_VALUE(directions, i) - newDirection) == 2)
        newDirection = M17_NEXT((M06_RANDOM(65536) & 2) + newDirection);
```

If the new facing is the opposite of the current one it is replaced by one of the two perpendiculars
at random, so a full about-face always takes two updates. `F206_SetDirectionGroup` then walks the
group giving each creature a 50/50 chance of following — except creature 0, which always does — so a
group turning to face you visibly ripples rather than snapping.

## Fluxcage, and the only way to win

| | |
|---|---|
| `F221_GROUP_IsFluxcageOnSquare` | an `EXPLOSION` thing of type `C050_EXPLOSION_FLUXCAGE` |
| `F222_GROUP_IsLordChaosOnSquare` | a `GROUP` thing whose `Type` is `C23_CREATURE_LORD_CHAOS` |
| `F224_GROUP_FluxCageAction` | creates one, and counts the cages around Lord Chaos |
| `F225_GROUP_FuseAction` | the endgame |

A Fluxcage is an explosion that lives 100 ticks and blocks movement — but only for the three
creatures carrying `MASK0x2000_ARCHENEMY`: **Lord Chaos, Lord Order, Grey Lord**. `F202` tests the
flag *before* it even looks at the square's thing list, so every other creature walks straight
through one.

`F225` creates a `HARM_NON_MATERIAL` explosion at the target square with no bounds check at all —
**BUG0_17**: casting Fuse while facing a wall on the edge of the map writes an explosion thing off the
end of the square array and crashes the game. A bounds test was added for 1.3 FR and CSB
(`CHANGE5_02_FIX`), not for 1.2. It then counts the cages on the
four squares around Lord Chaos. While fewer than four, it picks a **random** missing side, and if
that square is a corridor, teleporter, pit or door it moves him there and returns — he escapes. Only
when all four sides are cages, and every escape square is a wall or stairs, does it fall through to
`F446_zzzz_STARTEND_FuseSequence`.

`F224` also fires the alarm. After placing a cage adjacent to him, if exactly two of the three cages
that would complete a corner are already present, it raises `EVENT 29 DANGER ON SQUARE` — the
creature reaction that makes Lord Chaos bolt one move before the trap closes.

The Fuse sequence itself is a hand-rolled game loop:

```c
VOID F445_xxxx_STARTEND_FuseSequenceUpdate()
{
        F261_hzzz_TIMELINE_Process_COPYPROTECTIONEF();
        F128_rzzz_DUNGEONVIEW_Draw_COPYPROTECTIONF(...);
        F065_aanz_SOUND_PlayPendingSound_COPYPROTECTIOND();
        G313_ul_GameTime++;      /* BUG0_71 nothing limits the speed */
}
```

`F446` sets `G302_B_GameWon`, gives the party `MagicalLightAmount = 200` and all three shields 100 so
they survive what follows, forces Lord Chaos to `Health[0] = 10000`, a single centred creature and a
facing opposite the party, then fires fireballs at attack 55 → 255 in steps of 40, flips the creature
type to `C25_CREATURE_LORD_ORDER`, alternates the two types twenty times with a shortening delay,
becomes `C26_CREATURE_GREY_LORD`, deletes every other group on the level, and prints the ending text.

That text is stored as ordinary `TEXT` things sitting on square (0,0) of the map, ordered by a first
character `'A'`, `'B'`, `'C'`… which is replaced by a newline before printing. `BUG0_71` is why the
whole sequence plays too fast on anything quicker than a 8 MHz ST: the loop above is the only clock.

## Output

- `creature_groups.png` — the poster
- [groups_data.py](groups_data.py) — `visible()` (F227), `primary_directions()` (F228),
  `ray_path()` (F199), `ordered_cells()` (F229), the cone geometry, and the census of every group
  placed in `DUNGEON.DAT`
- [render_groups.py](render_groups.py) — the renderer
