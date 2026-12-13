# Pits

A pit is a square type (`C02_ELEMENT_PIT`) with three flag bits and no thing of its own.
There are 67 of them in the dungeon, 31 open.

## Three flags in one square byte

```c
#define MASK0x0001_PIT_IMAGINARY 0x0001  /* looks like a pit, is not one */
#define MASK0x0004_PIT_INVISIBLE 0x0004  /* drawn with the faint bitmaps, or not at all */
#define MASK0x0008_PIT_OPEN      0x0008  /* the only bit that makes anything fall */
```

**Not one pit in Dungeon Master is imaginary.** The whole imaginary-pit branch - in the
draw code, in `F267`'s fall test, and in the creature movement test - is dead code in this
dungeon.

There are exactly **four** invisible pits, all on level 11, at (10,26) through (10,29), and
all four are closed in the shipped dungeon. A single party sensor at (12,25) toggles all
four at once: step on that square and the corridor you were about to walk down opens up.
Those four squares are the only reason graphics 57 to 62 exist in the file.

## Drawing

Every pit is a straight `F132_xzzz_VIDEO_Blit` with colour 10 (FLESH) as the transparency -
no mask, no scaling, no shading:

```c
VOID F104_xxxx_DUNGEONVIEW_DrawFloorPitOrStairsBitmap(P112_i_NativeBitmapIndex, P113_ps_Frame)
{
        if (P113_ps_Frame->ByteWidth) {
                F132_xzzz_VIDEO_Blit(GetNativeBitmapOrGraphic(P112_i_NativeBitmapIndex),
                        G296_puc_Bitmap_Viewport, P113_ps_Frame,
                        P113_ps_Frame->X, P113_ps_Frame->Y, P113_ps_Frame->ByteWidth,
                        C112_BYTE_WIDTH_VIEWPORT, C10_COLOR_FLESH);
        }
}
```

There are only **eight** floor-pit bitmaps for twelve view positions - D3L, D3C, D2L, D2C,
D1L, D1C, D0L, D0C. Each right-hand view reuses its left-hand bitmap through
`F105_xxxx_DUNGEONVIEW_DrawFloorPitOrStairsBitmapFlippedHorizontally`, which copies it into
the scratch buffer and calls `F130_xxxx_VIDEO_FlipHorizontal` first.

### The 21 frames - G140..G160

Graphic 558, offsets 4452 down to 4292 (the globals blob is laid out in reverse declaration
order, so `G140` sits at the **highest** offset of the group).

| global | frame | graphic | size | viewport box |
|---|---|---|---|---|
| G140 | FloorPit_D3L | 49 | 80 x 8 | x 0-79 y 66-73 |
| G141 | FloorPit_D3C | 50 | 96 x 8 | x 64-159 y 66-73 |
| G142 | FloorPit_D3R | 49 flipped | 80 x 8 | x 144-223 y 66-73 |
| G143 | FloorPit_D2L | 51 / 57 | 80 x 12 | x 0-79 y 77-88 |
| G144 | FloorPit_D2C | 52 / 58 | 96 x 12 | x 64-159 y 77-88 |
| G145 | FloorPit_D2R | 51 / 57 flipped | 80 x 12 | x 144-223 y 77-88 |
| G146 | FloorPit_D1L | 53 / 59 | 64 x 24 | x 0-63 y 93-116 |
| G147 | FloorPit_D1C | 54 / 60 | 160 x 24 | x 32-191 y 93-116 |
| G148 | FloorPit_D1R | 53 / 59 flipped | 64 x 24 | x 160-223 y 93-116 |
| G149 | FloorPit_D0L | 55 / 61 | 32 x 12 | x 0-31 y 124-135 |
| G150 | FloorPit_D0C | 56 / 62 | 192 x 12 | x 16-207 y 124-135 |
| G151 | FloorPit_D0R | 55 / 61 flipped | 32 x 12 | x 192-223 y 124-135 |
| G152 | CeilingPit_D2L | 63 | 80 x 5 | x 0-79 y 19-23 |
| G153 | CeilingPit_D2C | 64 | 96 x 5 | x 64-159 y 19-23 |
| G154 | CeilingPit_D2R | 63 flipped | 80 x 5 | x 144-223 y 19-23 |
| G155 | CeilingPit_D1L | 65 | 64 x 9 | x 0-63 y 8-16 |
| G156 | CeilingPit_D1C | 66 | 160 x 9 | x 32-191 y 8-16 |
| G157 | CeilingPit_D1R | 65 flipped | 64 x 9 | x 160-223 y 8-16 |
| G158 | CeilingPit_D0L | 67 | 16 x 4 | x 0-15 y 0-3 |
| G159 | CeilingPit_D0C | 68 | 192 x 4 | x 16-207 y 0-3 |
| G160 | CeilingPit_D0R | 67 flipped | 16 x 4 | x 208-223 y 0-3 |

The second graphic in each floor row is the invisible variant. Note what is missing: **no
invisible-pit bitmap for D3, and no ceiling-pit bitmap for D3.** A pit three squares away
with its INVISIBLE bit set draws nothing at all, and no pit ever puts a hole in the ceiling
of the square three ahead.

An invisible pit is not merely subtle. Rendered at D2C, D1C and D0C together it changes
**275 pixels out of 30 464**, all in colours 1 and 12 - a scattering of dark grey where the
edges of the hole would be.

### You can see the trap from underneath

```c
/* F112_xxxx_DUNGEONVIEW_DrawCeilingPit */
if ((MapIndex = GetLocationAfterLevelChange(CurrentMapIndex, -1, &MapX, &MapY)) >= 0 &&
    M34_SQUARE_TYPE(Square = DungeonMapData[MapIndex][MapX][MapY]) == C02_ELEMENT_PIT &&
    M07_GET(Square, MASK0x0008_PIT_OPEN)) { ... }
```

The ceiling test looks at `C02_ELEMENT_PIT` and `MASK0x0008_PIT_OPEN` and nothing else. It
never reads the INVISIBLE bit - so an invisible pit that is open still shows its hole in the
ceiling of the level below. You cannot see the trap from above; you can see it from
underneath.

## Falling

`F267_dzzz_MOVE_GetMoveResult_COPYPROTECTIONCE` checks four things before anything drops:

```c
(DestinationSquareType == C02_ELEMENT_PIT) && !ThingLevitates &&
M07_GET(DestinationSquare, MASK0x0008_PIT_OPEN) &&
!M07_GET(DestinationSquare, MASK0x0001_PIT_IMAGINARY)
```

Then `F154_afzz_DUNGEON_GetLocationAfterLevelChange(+1)` picks the map below and the chained
move loop goes round again, so a pit over a pit over a teleporter resolves in one step.

**Landing without a rope:**

```c
F324_aezz_CHAMPION_DamageAll_GetDamagedChampionCount(20,
        MASK0x0010_LEGS | MASK0x0020_FEET, C2_ATTACK_SELF)
```

`F324` turns the 20 into 17 + `RANDOM(6)`, so every champion takes an attack of 17 to 22
against legs and feet - armour on those two slots is the only thing that reduces it. If
anyone was hurt, `C06_SOUND_SCREAM` plays.

**Landing on a rope** (`C010_ACTION_CLIMB_DOWN`):

```c
F325_bzzz_CHAMPION_DecrementStamina(i, ((Load * 25) / F309_awzz_CHAMPION_GetMaximumLoad(champion)) + 1)
```

No damage at all - only stamina, in proportion to how heavily that champion is loaded. A
champion carrying nothing loses 1 point.

Creatures fall too and take the same base 20 through
`F191_aayz_GROUP_GetDamageAllCreaturesOutcome`. A group wiped out by the fall drops its
possessions on the square below.

### An open pit is a creature barrier

The group movement test in `GROUP1.C` lets a creature onto a pit square only when:

```c
(SquareType != C02_ELEMENT_PIT)
|| (M07_GET(Square, MASK0x0001_PIT_IMAGINARY) && AllowMovementOverImaginaryPitsAndFakeWalls)
|| !M07_GET(Square, MASK0x0008_PIT_OPEN)
|| M07_GET(CreatureInfo->Attributes, MASK0x0020_LEVITATION)
```

Open a pit in a corridor and you have built a wall that only flying monsters can cross - and
a hole the party can jump down to escape through.

## The census

| level | pits | open | invisible | imaginary |
|---|---|---|---|---|
| 1 | 3 | 3 | 0 | 0 |
| 2 | 4 | 4 | 0 | 0 |
| 3 | 2 | 2 | 0 | 0 |
| 4 | 26 | 1 | 0 | 0 |
| 5 | 2 | 2 | 0 | 0 |
| 7 | 14 | 8 | 0 | 0 |
| 8 | 3 | 2 | 0 | 0 |
| 11 | 8 | 4 | 4 | 0 |
| 12 | 5 | 5 | 0 | 0 |
| **total** | **67** | **31** | **4** | **0** |

Levels 0, 6, 9, 10 and 13 have no pits at all.

What is directly below each of the 31 open pits, after applying the per-map coordinate
offsets:

| below | count |
|---|---|
| corridor | 28 |
| teleporter | 2 |
| pit | 1 |

Not one open pit drops the party into a wall. Two land on an open teleporter - fall and
teleport resolved inside the same move - and one lands on another open pit, so the party
falls two levels in a single step. That is what the chained-move loop is for.

### The pit field on level 4

```
        x 13 14 15 16 17
   y  5   p  p  p  p  p
   y  6   p  p  p  p  p
   y  7   p  p  p  p  p
   y  8   p  p  p  p  p
   y  9   p  p  p  p  p
```

Twenty-five pit squares in a 5 x 5 block, every one of them closed in the shipped dungeon.
47 sensors on level 4 target a pit square, and 40 of them stand on the pit squares
themselves: 19 set, 11 clear, 17 toggle, 46 of the 47 triggered by the party alone. Walking
across the block rewrites it underneath you. Together with the single pit at (8,25) that is
26 of the dungeon's 67 pits in one room.

## Five bugs the pits carry

- **BUG0_64** - floor ornaments are drawn over open pits. The draw code falls straight
  through from the pit case into the corridor case and calls `DrawFloorOrnament` with no
  test.
- **BUG0_27** - in DM 1.0 to 1.1, if a pit opens under a sleeping party the dungeon view is
  drawn during the fall, without floor or ceiling, even though the party is asleep and
  should see nothing. Fixed in 1.2.
- **BUG0_28** - falling through several pits redraws the view for each map traversed, but
  with the graphics loaded for the map you started on, so creature and ornament bitmaps are
  wrong on the way down. (Chaos Strikes Back 2.1 fixes this by reloading the graphics per
  map; the same code carries **BUG0_71**, that the fall is refreshed too fast on quick
  machines because nothing limits the speed.)
- **BUG0_56** - you can climb down a pit with the rope even when a group is levitating over
  it. Fixed in the French 1.3b and in Chaos Strikes Back, which check the square for a group
  first.
- **BUG0_22** - opening a pit with two levitating things on it (two projectiles, or a group
  and a projectile) hangs the engine in `F249`'s thing-moving loop, exactly as a
  self-targeting teleporter does.
