# GRAPHICS.DAT decoded to PNG, and the 14 dungeon levels mapped

Both decoders were reimplemented in Python from the algorithms in ReDMCSB's `LZW.C`, `EXPAND.C`,
`DUNGEON.C` and `STARTND2.C`, then validated against the data itself.

## Graphics — 532 PNGs

`DM v1.2 English/graphics_png/` plus `index.csv` (item, stored/unpacked size, dimensions, status, file).

Pipeline: **LZW** (variable width 9→12 bits, LSB-first, code 256 flushes, refilling `codeBitCount`
bytes at a time) → **RLE command stream** → 4 interleaved Atari bitplanes in 16-pixel units of 8 bytes.

Validation: **479 of 532 items expand to exactly fill their bitmap**, which is the right check because
the original routine loops until the bitmap is full rather than until the stream ends.

The bug that mattered: only 173 items filled at first. The copy-from-previous-row command **falls
through into the single-pixel routine**, so it emits `count` copied pixels *plus* one pixel of the
command's low nibble. Item 18 was 141 of 144 pixels with exactly three copy commands — that identified
it, and the fix took 173 → 479.

Palettes live in graphic item 562, which is loaded unexpanded straight over a block of globals. The six
dungeon-view palettes are identifiable by their signature: successively dimmer (`333→222→111`,
`700→600→500`). Rendering uses palette 0.

Remaining limits: 53 large LZW-packed items still do not fully expand, and a single palette cannot suit
all items — the entrance screen renders with dungeon colours.

## Dungeon — 14 level maps

`DM v1.2 English/dungeon_maps/` plus `dungeon_levels.csv`.

```
DUNGEON_HEADER, 44 bytes (16 thing counts, not 20):
  +0  u16 OrnamentRandomSeed     +2  u16 RawMapDataByteCount
  +4  u8  MapCount (+1 pad)      +6  u16 TextDataWordCount
  +8  u16 InitialPartyLocation   +10 u16 SquareFirstThingCount
  +12 u16 ThingCount[16]
MAP[MapCount] at 0x2C, 16 bytes each:
  +0 u16 RawMapDataByteOffset    +6/+7 u8 OffsetMapX / OffsetMapY
  +8 u16 A : Level:6, Width:5, Height:5     (bitfields LSB-first)
  +10/+12/+14 ornament & creature counts, sets, difficulty
Squares: one byte each, type = byte >> 5, column-major,
  Width+1 columns of stride Height+1, per-map metadata after the squares.
```

The part that took the longest was the **base address of the raw map data: it is the final section of
the file**, at `filesize − RawMapDataByteCount` = 21076. Every other placement produces invalid square
types. `STARTND2.C` settles the geometry — column 0 at `raw + RawMapDataByteOffset`, each subsequent
column `+ (Height+1)`, for `Width+1` columns.

Validation, three independent ways:

* Per-map data sizes sum to **exactly** the header's `RawMapDataByteCount` (12,366).
* **Zero invalid square types** across all 12,087 squares; every level is dominated by wall and
  corridor as a dungeon should be.
* **170 door squares and 179 teleporter squares match the header's Door (170) and Teleporter (179)
  thing counts exactly** — one thing per square, which is a check the format has no reason to satisfy
  unless the decode is right.

| level | size | difficulty | wall | corridor | doors | stairs | teleporters | pits | fake walls |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 19×19 | 0 | 218 | 137 | 3 | 1 | 2 | 0 | 0 |
| 1 | 32×32 | 1 | 503 | 483 | 25 | 2 | 7 | 3 | 1 |
| 2 | 32×32 | 1 | 539 | 425 | 25 | 2 | 20 | 4 | 9 |
| 3 | 32×32 | 2 | 488 | 498 | 16 | 3 | 12 | 2 | 5 |
| 4 | 30×31 | 2 | 478 | 368 | 10 | 4 | 35 | 26 | 9 |
| 5 | 32×32 | 2 | 513 | 453 | 20 | 3 | 20 | 2 | 13 |
| 6 | 30×31 | 3 | 511 | 393 | 16 | 3 | 3 | 0 | 4 |
| 7 | 32×32 | 3 | 387 | 588 | 3 | 6 | 14 | 14 | 12 |
| 8 | 31×32 | 3 | 502 | 460 | 8 | 8 | 6 | 3 | 5 |
| 9 | 31×32 | 4 | 468 | 465 | 11 | 7 | 33 | 0 | 8 |
| 10 | 31×32 | 5 | 527 | 419 | 14 | 6 | 17 | 0 | 9 |
| 11 | 32×31 | 5 | 476 | 478 | 15 | 6 | 3 | 8 | 6 |
| 12 | 22×20 | 6 | 178 | 240 | 2 | 5 | 6 | 5 | 4 |
| 13 | 26×13 | 6 | 191 | 140 | 2 | 2 | 1 | 0 | 2 |

Party start: level 0, x=1, y=3, facing 2.

## Tools

`decomp/tools/dmgfx.py` (LZW + bitmap expander), `dmgfx_png.py` (PNG renderer),
`dmmap.py` (dungeon parser and map renderer).


---

# Corrections after review

## The colours were wrong because of a missing RLE stage

`F496_LZW_OutputCharacter` is not a plain byte writer — LZW output passes through an **RLE stage**:
`0x90` is an escape, the following byte N repeats the previous character N-1 more times, and N=0 emits a
literal `0x90`. My decoder appended raw bytes, so pixel data was corrupted for every one of the 278
LZW-compressed items, and item 562 (which holds the palettes) decompressed 115 bytes short and one byte
out of alignment - which is why the palettes appeared at odd offsets, impossible for a `uint16` array.

With the stage implemented:

| | before | after |
|---|---:|---:|
| LZW output exactly the expected length | 264 / 278 | **278 / 278** |
| items that fully expand | 479 | **537** |
| items that do not | 53 | **1** |
| PNGs produced | 532 | **538** |

## Palettes

Item 562 holds eight 16-colour palettes at byte 1278 + 32n, now written to
`graphics_png/palettes.txt`. Palettes 0-5 are the dungeon-view brightness ramp - unambiguous, because
they form a strict monotonic dimming sequence (`333 -> 222 -> 111`, `700 -> 600 -> 500`). Rendering uses
palette 0 by default; pass a palette number as the 4th argument to `dmgfx_png.py` to use another.

Honest limit: palettes 6 and 7 exist but I could not establish what they belong to. The declaration
order in `DUNVIEW.C` (Credits, Entrance, then DungeonView[6]) suggests the two non-dungeon palettes
should precede the ramp, but the 64 bytes before it are not palette-shaped, and rendering the entrance
screen with either palette 6 or 7 looks wrong. So the handful of full-screen items (1 title, 2-3
entrance doors, 4 entrance, 5 credits, 6 the end) may still use the wrong palette. Everything else -
all dungeon, creature, object and UI graphics - uses palette 0, which is correct.

## Maps now carry a legend

Each level PNG has a title bar (level, dimensions, difficulty), the map, and a legend showing only the
square types present on that level, plus the party-start marker on level 0.
