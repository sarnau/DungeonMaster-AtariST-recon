# The floor ornaments (DM v1.2 English)

Nine of them, plus footprints — and they are built on a completely different plan from the
wall ornaments.

## Six bitmaps each, nothing shrunk

```c
nativeBitmapIndex = C247_GRAPHIC_FIRST_FLOOR_ORNAMENT + ornamentIndex * 6;
```

Ornament *n* owns six graphics starting at `247 + 6n`. Wall ornaments have two bitmaps and
four derived (shrunk) versions built at load time; **floor ornaments have all six sizes
drawn by hand and stored in the file.** Nothing is scaled at run time.

Six bitmaps cover nine floor positions:

```
G191_auc_Graphic558_FloorOrnamentNativeBitmapIndexIncrements = {0, 1, 0, 2, 3, 2, 4, 5, 4}
                                                          D3L D3C D3R D2L D2C D2R D1L D1C D1R
```

Left and right at the same distance share a bitmap — `+0` for both D3L and D3R, `+2` for
D2L and D2R, `+4` for D1L and D1R — and the right-hand one is drawn through
`F099_xxxx_DUNGEONVIEW_CopyBitmapAndFlipHorizontal`. The three centre positions get their
own wider bitmaps at `+1`, `+3` and `+5`.

| ornament | graphics | coordinate set |
|---|---|---|
| 0 | 247-252 | 0 |
| 1 | 253-258 | 0 |
| 2 | 259-264 | 0 |
| 3 | 265-270 | 0 |
| 4 | 271-276 | **2** |
| 5 | 277-282 | 0 |
| 6 | 283-288 | 0 |
| 7 | 289-294 | **2** |
| 8 | 295-300 | 0 |
| 15 (footprints) | **241-246** | 1 |

## Three coordinate sets

`G206_aaauc_Graphic558_FloorOrnamentCoordinateSets[3][9][6]`. Seven of the nine ornaments
use set 0; ornaments 4 and 7 — the small ones — use set 2. Set 1 belongs to the footprints
alone and is the widest of the three, spanning x 32-191 at D1C against set 0's 80-143.

## Footprints are index -1, wired in by hand

Graphics **241 to 246** sit immediately *before* `C247_GRAPHIC_FIRST_FLOOR_ORNAMENT`, so
the footprints are effectively index -1 of the series: six bitmaps in exactly the same
shape as a real ornament, but not reachable through any map's ornament list. `START.C`
puts them in slot 15 by hand:

```c
/* Prepare one special floor ornament for the footprints */
G102_aai_CurrentMapFloorOrnamentsInfo[C15_FLOOR_ORNAMENT_FOOTPRINTS][C0_NATIVE_BITMAP_INDEX]
        = C241_GRAPHIC_FLOOR_ORNAMENT_15_FOOTPRINTS;
G102_aai_CurrentMapFloorOrnamentsInfo[C15_FLOOR_ORNAMENT_FOOTPRINTS][C1_COORDINATE_SET] = 1;
```

And they ride on top of another ornament rather than replacing it. Bit 15 of the ornament
ordinal is a flag, not part of the index:

```c
if (drawFootprints = (ordinal & MASK0x8000_FOOTPRINTS)) {
        if (!(ordinal &= ~MASK0x8000_FOOTPRINTS)) goto T108_005;   /* footprints only */
}
... draw the real ornament ...
T108_005:
if (drawFootprints) F108_xxxx_DUNGEONVIEW_DrawFloorOrnament(ORDINAL(15), viewFloorIndex);
```

So a square can carry an ornament *and* footprints at once, and `F108` recurses into itself
to draw the second. Footprints are also the only floor ornament flipped in the **centre**
positions, when `G076_B_UseFlippedWallAndFootprintsBitmaps` is set; everything else is only
flipped on the right.

## Where they are allowed

`MAP.B.FloorOrnamentCount` names them explicitly for use in sensors on a Pit, an open Fake
Wall, a Corridor or a Teleporter square. `RandomFloorOrnamentCount` more are scattered by
the engine on Corridor and open Fake Wall squares.

| level | named | random | list |
|---|---|---|---|
| 0 | 4 | 3 | 2 8 6 1 |
| 1 | 3 | 2 | 2 8 1 |
| 2 | 1 | 0 | 1 |
| 3 | 5 | 3 | 0 2 6 7 1 |
| 4 | 4 | 3 | 2 8 6 1 |
| 5 | 3 | 0 | 1 4 7 |
| 6 | 2 | 2 | 2 6 |
| 7 | 5 | 3 | 3 2 8 4 1 |
| 8 | 3 | 2 | 0 2 7 |
| 9 | 3 | 2 | 3 6 1 |
| 10 | 1 | 0 | 1 |
| 11 | 2 | 0 | 1 4 |
| 12 | 1 | 0 | 5 |
| 13 | 0 | 0 | — |

Level 13, the deepest, has none at all.

## A note on reading graphic 558

Two of these tables needed anchoring rather than computing. The declaration-order sum that
works perfectly for the total length (4722 including the anchor, 4720 without, matching the
blob exactly) is off by one byte for a couple of the small `unsigned char` arrays in this
region, because the padding between them is not uniform. Both were pinned by content
instead:

- `G191` must be `{0, 1, 0, 2, 3, 2, 4, 5, 4}` because that is the only assignment under
  which every ornament's six bitmap sizes match its coordinate set's nine boxes. It is at
  **3212**.
- `G195` must be `{0, 0, 0, 0, 2, 0, 0, 2, 0}` because ornaments 4 and 7 are the small ones
  (16 x 5 rather than 48 x 6). It is at **3136**.

The same correction applies to `G192_auc_Graphic558_AlcoveOrnamentIndices` in the
wall-ornament report: it is `{1, 2, 3}`, not `{2, 3, 0}`. The dungeon settles that one —
level 1 has alcoves and its wall-ornament list names ornament 1 and none of 0, 2 or 3.
`REPORT - Wall ornaments.md` has been corrected.

## Outputs

- `floor_ornaments.png` — all ten ornaments' six bitmaps at true size, the three coordinate
  sets, and the per-level lists (`render_floor_ornaments.py`)
