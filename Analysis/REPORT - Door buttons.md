# The door buttons (DM v1.2 English)

One 16 x 9 bitmap, four places it can appear, and a clickable rectangle that exists only
because something drew it.

## There is exactly one

```c
extern unsigned char G197_auc_Graphic558_DoorButtonCoordinateSet[1];
extern unsigned char G208_aaauc_Graphic558_DoorButtonCoordinateSets[1][4][6];
```

Both arrays are dimensioned `[1]`. There is a single door button in Dungeon Master —
`C315_GRAPHIC_FIRST_DOOR_BUTTON`, graphic 315, 16 x 9 — and every one of the four call
sites passes `M00_INDEX_TO_ORDINAL(C0_DOOR_BUTTON)` as a literal. The whole indirection
(ordinal, coordinate-set index, per-view boxes) is built for a table with one row.

Four view positions: `C0_VIEW_DOOR_BUTTON_D3R`, `C1_..._D3C`, `C2_..._D2C`,
`C3_..._D1C`. D1C uses the native graphic; D3R and D3C share derived bitmap 102 and D2C
gets 103, both shrunk on first use and cached. The palette-change tables that darken them,
`G198_auc_Graphic558_PaletteChanges_DoorButtonAndWallOrnament_D3` and `G199_..._D2`, are
shared with the wall ornaments — the name says so.

## The button always sits one pixel right of its door

| position | door frame box | button box | size |
|---|---|---|---|
| D3L | x 24-71, y 28-67 | **none** | — |
| D3C | x 88-135, y 28-67 | x 136-141, y 41-44 | 6 x 4 |
| D3R | x 150-197, y 28-67 | x 199-204, y 41-44 | 6 x 4 |
| D2C | x 80-143, y 24-82 | x 144-155, y 42-47 | 12 x 6 |
| D1C | x 64-159, y 17-102 | x 160-175, y 44-52 | 16 x 9 |

Every button starts exactly one pixel past the right edge of its door — 135→136, 143→144,
159→160 — with D3R the one exception at 197→199.

Five door positions face the party; only four get a button. D3L's would fall on x 72-77,
inside the D2L wall block, which is drawn later and would paint over it, and there is
simply no call for it in the D3L case of the renderer.

The button is drawn *before* the door, and only if the door thing's `Button` flag is set:

```c
if (((DOOR*)G284_apuc_ThingData[C00_THING_TYPE_DOOR])[squareAspect[C3_DOOR_THING_INDEX]].Button)
        F110_xxxx_DUNGEONVIEW_DrawDoorButton(M00_INDEX_TO_ORDINAL(C0_DOOR_BUTTON), view);
```

## It belongs to the wall, not to the door

```c
F132_xzzz_VIDEO_Blit(bitmap, G296_puc_Bitmap_Viewport, coordinateSet, 0, 0,
                     coordinateSet[C4_BYTE_WIDTH], C112_BYTE_WIDTH_VIEWPORT, C10_COLOR_FLESH);
```

A door *ornament* is blitted into `G074_puc_Bitmap_Temporary` — the door being assembled —
with `C09_COLOR_GOLD` transparent. A door *button* goes straight into the viewport with
`C10_COLOR_FLESH`, before the door is drawn at all. That is why it stays put while the door
slides open and disappears.

## The clickable box is a side effect of drawing

```c
if (viewDoorButtonIndex == C3_VIEW_DOOR_BUTTON_D1C) {
        bitmap = F489_ayzz_MEMORY_GetNativeBitmapOrGraphic(nativeBitmapIndex);
        F007_aAA7_MAIN_CopyBytes(coordinateSet,
                G291_aauc_DungeonViewClickableBoxes[C05_VIEW_CELL_DOOR_BUTTON_OR_WALL_ORNAMENT], 4);
}
```

Only the **D1C** case records a hit box, so only the door directly in front of the party can
have its button clicked. `COMMAND.C` then tests

```c
DOOR->Button && F376_xxxx_COMMAND_IsPointInBox(G291_aauc_DungeonViewClickableBoxes[5], x, y - 33)
```

— the 33 being the viewport's own offset down the screen.

Slot 5 of that six-entry array is named `C05_VIEW_CELL_DOOR_BUTTON_OR_WALL_ORNAMENT` and is
genuinely shared: `F107` writes the same slot when it draws a wall ornament at D1C.
Whichever of the two was drawn owns the rectangle, and since a square is either a door or a
wall and never both, they cannot collide. Every frame begins by writing 255 into the first
byte of all six boxes, so a rectangle nothing drew this frame fails the containment test and
cannot be clicked.

The other five slots hold the boxes for the objects on top of the four floor piles and for
the object on top of a pile in an alcove — the same trick, applied to everything in the
dungeon view you can click on.

## Outputs

- `door_buttons.png` — the button at all four positions on real doors, the native and two
  derived bitmaps, and the geometry table (`render_door_buttons.py`)
