# Dungeon Master — how the dungeon view is drawn

![dungeon view rendering](dungeon_view_render.png)

Code references are to the ReDMCSB reconstruction under
`decomp/reference/ReDMCSB/SOURCE/ENGINE/` (`DUNVIEW.C`, `VIDEO.C`, `MEMORY.C`).
Renderer: [render_dvrender.py](render_dvrender.py).

An earlier, shorter overview of the same subject is [dungeon_view_system.png](dungeon_view_system.png).
This one goes after the machinery: the blit primitives, the coordinate system, the block cache and the
palette tables.

Back to front into a 224 × 136 buffer, with four blit primitives, one scratch bitmap, a block cache —
and no depth test anywhere.

## Four primitives, and that is all

| function | what it does |
|---|---|
| `F132_xzzz_VIDEO_Blit(source, destination, Box, X, Y, srcByteWidth, dstByteWidth, transparentColor)` | the workhorse |
| `F129_szzz_VIDEO_BlitShrinkWithPaletteChanges(src, dst, srcW, srcH, dstW, dstH, paletteChanges)` | nearest-neighbour downscale with a 16.16 fixed-point step, remapping colours as it goes |
| `F133_xxxx_VIDEO_BlitBoxFilledWithMaskedBitmap(...)` | tiles a box with a masked bitmap — floor ornaments, and the explosion pattern over the viewport |
| `F130` / `F131` | flip a bitmap horizontally or vertically, in place |
| `F134` / `F135` | fill a bitmap or a box with one colour |

In `F132` the `Box` is the **destination** rectangle and `X`, `Y` are the **source** offset — the comment
on the `FRAME` structure in `DEFS.H` labels them the other way round. A destination of `NULL` means blit
straight to `Physbase()`, the physical screen.

All of them are hand-written 68000 assembly working on Atari ST bitplanes: sixteen pixels to a "unit" of
eight bytes, four bitplanes interleaved. `M75_BITMAP_BYTE_COUNT(w,h)` is `(w/2)*h`, and the comment warns
that the division must come first or the arithmetic overflows on a 320 × 200 bitmap.

## The coordinate system

```c
typedef struct {                    typedef struct { unsigned char X1, X2, Y1, Y2; } BOX_BYTE;
        unsigned char Box[4];       typedef struct { int X1, X2, Y1, Y2; }           BOX_WORD;
        unsigned char ByteWidth;
        unsigned char Height;
        unsigned char X, Y;
} FRAME;
```

`G578_B_UseByteBoxCoordinates` decides which of the two box layouts the blit reads — a global mode flag
rather than two functions.

A `FRAME` is a complete blit instruction in eight bytes: where it lands, how wide the source is, and where
in the source to start. `G163_as_Graphic558_Frame_Walls[14]` holds one per view square, and **a
`ByteWidth` of zero means "do not draw this one at all"** — which is how the D4 squares exist in the
tables without ever being painted.

Everything else in the view has its own table of coordinate sets, indexed first by distance and then by
view square:

```
G205_aaauc_Graphic558_WallOrnamentCoordinateSets[8][13][6]
G206_aaauc_Graphic558_FloorOrnamentCoordinateSets[3][9][6]
G207_aaauc_Graphic558_DoorOrnamentCoordinateSets[4][3][6]
G208_aaauc_Graphic558_DoorButtonCoordinateSets[1][4][6]
G218_aaaauc_Graphic558_ObjectCoordinateSets[3][10][5][2]
G224_aaaauc_Graphic558_CreatureCoordinateSets[3][11][5][2]
```

Objects and creatures get x,y pairs only; the size comes from their aspect and the scale from the
distance. `G217_aauc_Graphic558_ObjectPileShiftSetIndices` and `G223_aac_Graphic558_ShiftSets` then jitter
a pile of objects so that four things on one square do not stack in exactly the same place.

## The seventeen squares the renderer visits

```
        +-------+-------+-------+
        |  D4L  |  D4C  |  D4R  |     contents only - no walls are drawn
        |  -2   |  -3   |  -1   |
+-------+-------+-------+-------+-------+
| D3L2  |  D3L  |  D3C  |  D3R  | D3R2  |
|  13   |   1   |   0   |   2   |  12   |
+-------+-------+-------+-------+-------+
        |  D2L  |  D2C  |  D2R  |
        |   4   |   3   |   5   |
        +-------+-------+-------+
        |  D1L  |  D1C  |  D1R  |
        |   7   |   6   |   8   |
        +-------+-------+-------+
        |  D0L  |  D0C  |  D0R  |     the party stands at D0C
        |  10   |   9   |  11   |
        +-------+-------+-------+
```

`F128_rzzz_DUNGEONVIEW_Draw` visits them in exactly that order: D4L, D4R, D4C — objects only, so a
creature one square further out can lean into frame — then D3L2 and D3R2 if they are walls, then left,
right, centre at every depth from D3 down to D0. **Centre last at each depth**, so it overlaps its
neighbours correctly.

**There is no depth test and no z-buffer.** Correctness comes entirely from the order of the blits, and
that is exactly why the D4 squares have to be visited at all.

## The wall set is five bitmaps, and it is mirrored on half the squares

| bitmap | graphic | size |
|---|---|---|
| WALL_D0L / D0R | 85 | 32 × 136 |
| WALL_D1LCR | 86 | 256 × 111 |
| WALL_D2LCR | 87 | 144 × 71 |
| WALL_D3LCR | 88 | 128 × 51 |
| WALL_D3L2 / D3R2 | 89 | 16 × 49 |

The "LCR" is literal: `WALL_D3LCR` is one 128-pixel-wide bitmap covering D3L, D3C and D3R, and the frame
table just says which slice to take.

```c
G076_B_UseFlippedWallAndFootprintsBitmaps = (MapX + MapY + Direction) & 0x0001;
```

Odd parity swaps in pre-flipped copies of D3LCR, D2LCR, D1LCR, D0L and D0R and flips the floor; even
parity flips the ceiling instead. One wall set reads as two for the cost of five mirrored bitmaps — and
because it is a parity of position **and** facing, it is stable: the same corner always looks the same way
round when you come back to it. The five flipped copies only exist if `G661_B_LargeHeapMemory`; on a small
machine the walls are not mirrored at all, only the floor and ceiling.

## Cell order is a packed constant

`F115_xxxx_DUNGEONVIEW_DrawObjectsCreaturesProjectilesExplosions` is given a `CELL_ORDER`: one hex digit
per pass, read from the bottom up.

```
C3421_CELL_ORDER_BACKLEFT_BACKRIGHT_FRONTLEFT_FRONTRIGHT   0x3421
C0001_CELL_ORDER_BACKLEFT                                  0x0001
C0439_CELL_ORDER_DOORPASS2_FRONTRIGHT_FRONTLEFT            0x0439
```

Digits 0 to 3 are the four cells of the square. **Digits 8 and 9 are not cells at all** — `DOORPASS1` and
`DOORPASS2` — and say where the door bitmap goes between the passes. That is how one square can show an
object behind a door and another in front of it. Nineteen of these constants exist, one for every
combination the fourteen view squares need.

There are six view cells, not four: 0–3 are the corners, 4 is `C04_VIEW_CELL_ALCOVE` and 5 is
`C05_VIEW_CELL_DOOR_BUTTON_OR_WALL_ORNAMENT`. Half-square creatures reuse the same four values to mean
left column, right column, back row and centre column instead.

## Scaling, and the block cache

```c
#define M78_SCALED_DIMENSION(dimension, scale) (((dimension * scale) + (scale >> 1)) >> 5)
```

Scale 32 is full size, so the shift is a divide by 32 with rounding.
`G215_auc_Graphic558_ProjectileScales` is `{ 16, 19, 22, 25, 28, 32, 0 }` and
`G216_auc_Graphic558_ExplosionBaseScales` `{ 16, 23, 32, 32, 0 }`.

Nothing is stored per distance except the wall, floor, stairs and door sets. Everything else is shrunk on
demand into a **derived bitmap** and cached:

```c
if (!F491_xzzz_CACHE_IsDerivedBitmapInCache(index)) {
        F129_szzz_VIDEO_BlitShrinkWithPaletteChanges(native, F492_mzzz_CACHE_GetDerivedBitmap(index), ...);
        F493_hzzz_CACHE_AddDerivedBitmap(index);
}
```

`F491` returns TRUE if the bitmap is already built — bumping its usage count — or allocates an empty block
and returns FALSE so the caller fills it. Usage counts are reset once per game tick, so the cache evicts
whatever has not been looked at this frame.

| reservation | slots |
|---|---|
| `C104_DERIVED_BITMAP_FIRST_OBJECT` | 178 — two per object bitmap, for D3 and D2 |
| `C282_DERIVED_BITMAP_FIRST_PROJECTILE` | 156 — six scales for each projectile bitmap |
| `C438_DERIVED_BITMAP_FIRST_EXPLOSION` | 3 × 14 for fire, spell and poison, plus 15 for smoke |

The magic projectiles are the exception: they scale with their own power, so they are never cached.

One scratch bitmap serves the whole frame, allocated at the top of the heap each time `F128` runs:

```c
G074_puc_Bitmap_Temporary =
        F468_ozzz_MEMORY_Allocate((long)M75_BITMAP_BYTE_COUNT(160, 111), C0_ALLOCATION_TEMPORARY_ON_TOP_OF_HEAP);
```

160 × 111 is the size of an explosion bitmap — **the renderer's scratch space is sized by its biggest
explosion.**

## Distance is a palette remap

Each table is sixteen bytes holding `newColour × 10`, so the identity is `{ 0, 10, 20, … 150 }`.
`F129` applies one while it shrinks, so a wall ornament seen at D3 is not the same picture drawn smaller —
it is drawn smaller *and* remapped, losing its brightest colours to black.

| table | global | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| no change | `G017` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| wall ornament D2 | `G199` | 0 | 12 | 1 | 3 | 4 | 3 | 6 | 7 | 5 | 9 | 10 | 11 | 0 | 2 | 14 | 13 |
| wall ornament D3 | `G198` | 0 | 0 | 12 | 3 | 4 | 3 | 0 | 6 | 3 | 9 | 10 | 11 | 0 | 1 | 0 | 2 |
| door ornament D2 | `G201` | 0 | 1 | 2 | 3 | 4 | 3 | 6 | 7 | 5 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| door ornament D3 | `G200` | 0 | 12 | 1 | 3 | 4 | 3 | 0 | 6 | 3 | 9 | 10 | 11 | 0 | 2 | 0 | 13 |
| floor ornament D2 | `G214` | 0 | 1 | 2 | 3 | 4 | 3 | 6 | 7 | 5 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| floor ornament D3 | `G213` | 0 | 12 | 1 | 3 | 4 | 3 | 0 | 6 | 3 | 9 | 10 | 11 | 0 | 2 | 14 | 13 |
| creature D2 | `G222` | 0 | 1 | 2 | 3 | 4 | 3 | 6 | 7 | 5 | 0 | 0 | 11 | 12 | 13 | 14 | 15 |
| creature D3 | `G221` | 0 | 12 | 1 | 3 | 4 | 3 | 0 | 6 | 3 | 0 | 0 | 11 | 0 | 2 | 0 | 13 |
| smoke | `G212` | 0 | 1 | 2 | 3 | 4 | 5 | 12 | 1 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |

**There is no per-pixel lighting anywhere in the engine.** Every depth cue is a table lookup.

Colours 9 and 10 go to black in both creature tables, because those two are the creature replacement
colours — `CREATURE_REPLACEMENT_COLOR_SET` carries two extra entries of its own for exactly the D2 and D3
cases, so each creature supplies its own distance shading.

## Clicking is a by-product of drawing

```c
F008_aA19_MAIN_ClearBytes(G291_aauc_DungeonViewClickableBoxes, sizeof(G291_aauc_DungeonViewClickableBoxes));
F009_aA49_MAIN_WriteSpacedBytes(G291_aauc_DungeonViewClickableBoxes, 6, 255, 4);
```

Cleared at the top of every frame and refilled as the renderer paints: four object cells, one alcove, and
one door button or wall ornament. **The hit test is not geometric** — it is simply whatever was written
last, which is why an object hidden behind a door cannot be clicked. The 255 written into every fifth byte
is the sentinel that marks a box as empty.

## And the square itself is a little render script

`F172_awzz_DUNGEON_SetSquareAspect` fills a five-entry array — the element type, then ornament ordinals
or a door state and a thing index — and the draw function switches on the element. Every square in the
view is a small program assembled immediately before it is executed.

