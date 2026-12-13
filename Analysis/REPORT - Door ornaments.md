# The door ornaments (DM v1.2 English)

Twelve ornaments and two masks, blitted into the door bitmap before the door is drawn.

## One bitmap each

```c
nativeBitmapIndex = C303_GRAPHIC_FIRST_DOOR_ORNAMENT + ornamentIndex;
```

No multiplier — a door ornament owns exactly **one** graphic, 303 to 314. It is used as-is
at D1, and the D2 and D3 versions are shrunk on demand by
`F129_szzz_VIDEO_BlitShrinkWithPaletteChanges` into two cached derived bitmaps per
ornament, darkened on the way through `G200_auc_Graphic558_PaletteChanges_DoorOrnament_D3`
and `G201_..._D2`.

That is the opposite policy from both neighbours: wall ornaments build their derived
bitmaps up front when the map loads, floor ornaments have all six sizes drawn by hand, and
door ornaments build theirs lazily the first time one is seen at that distance.

The blit goes into `G074_puc_Bitmap_Temporary` — the door currently being assembled — not
into the viewport, and its transparent colour is **`C09_COLOR_GOLD`**. Every other blit in
the dungeon view uses `C10_COLOR_FLESH`; the doors are the exception, and the reason
becomes clear below.

## Four coordinate sets

`G207_aaauc_Graphic558_DoorOrnamentCoordinateSets[4][3][6]`, three views: D3LCR, D2LCR,
D1LCR.

| set | D1 box | size | ornaments |
|---|---|---|---|
| 0 | x 32-63, y 13-31 | 32 x 19 | 0, 4 |
| 2 | x 32-63, y 31-49 | 32 x 19 | 5, 8, 9 |
| 3 | x 44-75, y 61-79 | 32 x 19 | 6 |
| 1 | x 0-95, y 0-87 | 96 x 88 | 1, 2, 3, 7, 10, 11 |

Set 1 covers the whole door face. The other three are the same 32 x 19 badge at three
heights — high, middle and low, the last one offset right — which is the same three-band
trick the wall ornaments use: one size, several positions, no extra artwork.

`G196_auc_Graphic558_DoorOrnamentCoordinateSetIndices` is
`{0, 1, 1, 1, 0, 2, 3, 1, 2, 2, 1, 1}`, and every one of the twelve native bitmap sizes
matches its set's D1LCR entry — 32 x 19 or 96 x 88, twelve for twelve.

## The two masks punch holes with the transparency colour

`G103_aai_CurrentMapDoorOrnamentsInfo` has **seventeen** slots, not twelve. Slots 0-11 are
the map's own ornaments, 12-14 are never used, and 15 and 16 are wired in by `START.C`
rather than by any map:

```c
/* Prepare two special door ornaments for the two door masks */
for (i = C15_DOOR_ORNAMENT_DESTROYED_MASK; i <= C16_DOOR_ORNAMENT_THIEVES_EYE_MASK; i++) {
        G103[i][C0_NATIVE_BITMAP_INDEX] = i + (C301_GRAPHIC_FIRST_DOOR_MASK - 15);
        G103[i][C1_COORDINATE_SET] = 1;
}
```

so graphic **301** is the destroyed-door mask and **302** the Thieves Eye hole, both
96 x 88 in coordinate set 1.

They contain exactly two colours:

| graphic | colour 9 (gold) | colour 10 (flesh) |
|---|---|---|
| 301 | 3270 px | 5178 px |
| 302 | 4668 px | 3780 px |

Gold is transparent when an ornament is blitted *into* the door. Flesh is transparent when
the finished door is blitted *out* of `G074_puc_Bitmap_Temporary` into the viewport by
`F102_xxxx_DUNGEONVIEW_DrawDoorBitmap`. So the mask paints the door's own transparency
colour into it, and the painted shape becomes a **hole**: a ragged one when the door is
destroyed, an oval when a Thieves Eye is active. Two colours, one perfectly ordinary blit,
and the two transparency values do all the work.

That is also why door ornaments are keyed on gold rather than flesh in the first place —
flesh is already spoken for as the door's own hole colour, so an ornament needs a different
one.

Both masks go through the same `F109_xxxx_DUNGEONVIEW_DrawDoorOrnament` as a decorative
ornament. As far as the renderer is concerned, a destroyed door and a spy hole are just two
more ornaments.

## Door sets and per-level lists

A map names two door sets. Each set is three graphics at `C108_GRAPHIC_FIRST_DOOR_SET +
set * 3` — 48 x 41 at D3, 64 x 61 at D2, 96 x 88 at D1 — giving graphics 108 to 119 for
four sets.

| level | door set 0 | door set 1 | door ornaments |
|---|---|---|---|
| 0 | 0 | 1 | 7 |
| 1 | 0 | 1 | 4 8 3 |
| 2 | 0 | 1 | 4 0 1 6 |
| 3 | 0 | 1 | 4 |
| 4 | 0 | 1 | 5 3 |
| 5 | 0 | 1 | 2 8 0 3 |
| 6 | 3 | 1 | 10 2 3 |
| 7 | 0 | 1 | 0 6 |
| 8 | 0 | 1 | 6 4 5 |
| 9 | 0 | 1 | 0 3 |
| 10 | 0 | 1 | 1 5 |
| 11 | 0 | 1 | 1 2 3 4 |
| 12 | 3 | 1 | — |
| 13 | 2 | 1 | 11 |

Door set 1 is the same on every level; set 0 varies only on levels 6, 12 and 13. As with
wall and floor ornaments, a door thing stores an **ordinal** into the per-map list, not the
ornament number.

## Outputs

- `door_ornaments.png` — all twelve composited onto a real door face at their true
  positions, the four coordinate sets, and the two masks (`render_door_ornaments.py`)
