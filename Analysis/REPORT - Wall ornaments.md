# The wall ornaments (DM v1.2 English)

Sixty ornaments, a hundred and twenty bitmaps, eight coordinate sets — and every one of the
sixty checkable against its own table entry.

## Two bitmaps per ornament

```c
nativeBitmapIndex = C121_GRAPHIC_FIRST_WALL_ORNAMENT + ornamentIndex * 2;
```

Ornament *n* owns graphics **121 + 2n** and **122 + 2n**. The first is the narrow view seen
from D1L or D1R; the second is the face-on one at D1C. `G194_auc_Graphic558_WallOrnamentCoordinateSetIndices[60]`
maps each ornament to one of eight coordinate sets in
`G205_aaauc_Graphic558_WallOrnamentCoordinateSets[8][13][6]` — eight sets, thirteen view
positions each, six bytes of `X1, X2, Y1, Y2, ByteWidth, Height`.

**Every one of the sixty front bitmaps matches the width and height of its set's D1C entry
exactly.** Sixty out of sixty, which is what makes the whole table trustworthy: the
ornament index, the graphic index, the coordinate set and the bitmap dimensions all agree
without a single exception.

The remaining eleven views are shrunk at load time into four *derived* bitmaps per
ornament, chosen by `G190_auc_Graphic558_WallOrnamentDerivedBitmapIndexIncrement` =
`{0, 0, 1, 1, 1, 2, 2, 3, 3, 3, 4, 4}`.

## Eight coordinate sets, and only five distinct sizes

| set | D1C box | size | ornaments |
|---|---|---|---|
| 0 | x 96-127, y 36-63 | 32 x 28 | 36 |
| 3 | x 96-127, y 64-91 | 32 x 28 | 1 |
| 2 | x 96-127, y 92-119 | 32 x 28 | 5 |
| 4 | x 64-159, y 41-52 | 96 x 12 | 3 |
| 1 | x 64-159, y 36-91 | 96 x 56 | 10 |
| 5 | x 80-143, y 29-71 | 64 x 43 | 1 |
| 6 | x 64-159, y 9-119 | 96 x 111 | 3 |
| 7 | x 32-191, y 9-119 | 160 x 111 | 1 |

Sets 0, 2 and 3 are the same 32 x 28 box at three different heights — **36, 64 and 92**,
exactly 28 apart, three stacked bands up the wall. Thirty-six of the sixty ornaments sit in
set 0 alone: torches, rings, hooks, switches, most of the game. The whole rest of the table
exists for the other twenty-four.

Set 5 has exactly one member — ornament 43, the champion mirror — and set 7 exactly one:
ornament 59, a 160 x 111 figure that only level 0 carries. Sets 6's three tall ornaments
appear only on level 13.

## The four the engine treats specially

```
G192_auc_Graphic558_AlcoveOrnamentIndices  = {1, 2, 3}    an alcove can hold objects
G193_ai_Graphic558_FountainOrnamentIndices = {35}          you can drink from it
ornament 2                                                 is also the Vi Altar
ornament 43                                                is the champion mirror
```

Ornament 2 is an alcove *and* the Vi Altar, which is why a dead champion's bones can be
placed in it and reborn.

The alcove list took some care to read. Graphic 558's byte-level padding is not perfectly
regular, and the three-byte array sits next to a one-byte gap, so `{1, 2, 3}` and `{2, 3, 0}`
are both plausible readings of the same region. The dungeon settles it: level 1 has alcoves,
and its wall-ornament list is `33 4 35 51 15 1 49 38 46 45 44 5` — it names ornament 1 and
none of 0, 2 or 3. The list is `{1, 2, 3}`, and ornaments 1, 2 and 3 are the three big
recessed arches in set 1.

## Ordinals are per-map, not global

A map names its own ornaments. `WallOrnamentCount` entries are copied into
`G261_auc_CurrentMapWallOrnamentIndices`, and a sensor stores an **ordinal**: 0 means no
ornament and 1 to *n* index that list. The same stored value therefore means different
things on different levels.

| level | the map's wall-ornament list |
|---|---|
| 0 | 4 33 34 6 2 59 38 46 36 43 |
| 1 | 33 4 35 51 15 1 49 38 46 45 44 5 |
| 2 | 11 2 52 7 26 17 1 46 32 48 16 49 38 54 |
| 3 | 1 4 6 12 33 37 17 45 44 26 7 |
| 4 | 1 33 35 12 36 55 50 45 44 38 46 7 |
| 5 | 4 10 11 8 51 45 44 2 38 46 15 22 7 1 |
| 6 | 4 33 6 31 29 7 14 3 30 27 |
| 7 | 37 34 33 54 51 25 22 49 40 14 7 15 |
| 8 | 34 33 11 4 51 15 55 25 50 14 35 44 45 41 1 |
| 9 | 6 11 12 50 55 53 25 38 46 47 21 7 14 |
| 10 | 11 36 10 25 48 17 1 42 7 41 19 14 26 23 |
| 11 | 6 11 15 51 25 53 47 14 3 54 49 28 24 7 |
| 12 | 37 47 25 53 3 |
| 13 | 39 36 1 19 20 2 17 58 57 56 44 45 |

Level 0's twenty-four champion mirrors all carry ordinal **10** — the tenth entry, which is
ornament 43.

**Ordinal n+1 is a virtual slot one past the list.** `DUNGEON.C` assigns it to any `TEXT`
thing found on a wall square, and `F107` compares the ornament index against
`G265_i_CurrentMapInscriptionWallOrnamentIndex` (which is set to the count) to decide to
draw carved letters with the inscription font instead of a bitmap. No sensor ever stores
it: the highest ordinal any wall sensor uses on each level is exactly that level's count.

## How the offsets into graphic 558 were found

Graphic 558 is a globals blob in reverse declaration order, like 562, 560, 561 and 559.
Parsing every `extern ... G1xx_..._Graphic558_...` declaration out of `DEFS.H` and summing
the struct sizes gives a total of **4722** bytes; dropping the two-byte
`G229_i_Graphic558Anchor` leaves **4720**, exactly the decompressed length. Two independent
checks land:

- `G105_s_Graphic558_Box_ExplosionPattern_D0C`, the first declaration and therefore the last
  four bytes, reads 0-223, 0-135 — the whole viewport, which is what an explosion at the
  party's own square should cover.
- `G219_as_Graphic558_CreatureAspects` lands at offset **832**, which is the value
  `dmgfx_png.py` had been using since it was found empirically by pattern-matching.

`G194` then sits at 3146 and `G205` at 2410, and the sixty-for-sixty dimension match
follows.

## Outputs

- `wall_ornaments.png` — all sixty ornaments at their true D1C size, grouped by coordinate
  set, with the per-level lists (`render_wall_ornaments.py`)
