# The inventory panel (DM v1.2 English)

## The whole thing is one 224 x 136 bitmap

Opening a champion's inventory does not open a window: it overwrites the dungeon
viewport. `F355_hzzz_INVENTORY_Toggle` calls
`F488_bzzz_MEMORY_ExpandGraphicToBitmap(C017_GRAPHIC_INVENTORY, G296_puc_Bitmap_Viewport)`,
and graphic 17 is **exactly 224 x 136** — the size of the viewport bitmap allocated in
`START.C:136`. Everything after that is drawn into the same off-screen buffer:

```
ExpandGraphicToBitmap(C017_GRAPHIC_INVENTORY, Viewport)
PrintToViewport(5,116 "HEALTH")  (5,124 "STAMINA")  (5,132 "MANA")
for slot = 0 .. 29:  F291_xxxx_CHAMPION_DrawSlot
F292_arzz_CHAMPION_DrawState
```

`DrawState` finishes with a single
`F097_lzzz_DUNGEONVIEW_DrawViewport(C0_VIEWPORT_NOT_DUNGEON_VIEW)`. Nothing in the
inventory touches the screen directly; there is exactly one blit per refresh.

Which parts get redrawn is a bitfield on `Champion.Attributes`:
`MASK0x0080_NAME_TITLE`, `0x0100_STATISTICS`, `0x0200_LOAD`, `0x0400_ICON`,
`0x0800_PANEL`, `0x1000_STATUS_BOX`, `0x2000_WOUNDS`, `0x4000_VIEWPORT`,
`0x8000_ACTION_HAND`. Every branch that draws into the viewport sets `0x4000_VIEWPORT`
as a side effect, and the final blit is conditional on it. `DrawState` clears all nine
on the way out.

## Where the coordinates live — and a layout trap

Every rectangle the inventory uses comes out of **graphic 562**, which is not artwork at
all: 1826 bytes of C globals, loaded straight over `G000` to `G066`. The trap is that
the linker allocated them in **reverse declaration order**, so

```
offset(G) = total size of everything declared after it
```

The check is `G021_aaui_Graphic562_Palette_DungeonView`, six 16-entry palettes. Summing
the declarations from `G000` gives it a declaration offset of 356 and a size of 192, so
in reverse layout it sits at `1826 - 548 = 1278` — exactly where the palettes had already
been found empirically. Everything else then falls into place, and each box is confirmed
by the dimensions of the graphic that gets blitted into it:

| global | offset | box | size | graphic |
|---|---|---|---|---|
| `G032_s_Graphic562_Box_Panel` | 904 | X 80-223, Y 52-124 | 144 x 73 | 20, 23, 25, 27, 40 |
| `G033_s_..._Box_ArrowOrEye` | 896 | X 83-98, Y 57-65 | 16 x 9 | 18, 19 |
| `G034_s_..._Box_ObjectDescriptionCircle` | 888 | X 105-136, Y 53-79 | 32 x 27 | 29 |
| `G035_s_..._Box_Food` | 880 | X 112-159, Y 60-68 | 48 x 9 | 30 |
| `G036_s_..._Box_Water` | 872 | X 112-159, Y 83-91 | 48 x 9 | 31 |
| `G037_s_..._Box_Poisoned` | 864 | X 112-207, Y 105-119 | 96 x 15 | 32 |
| `G048_s_..._Box_Mouth` | 432 | X 55-72, Y 12-29 | 18 x 18 | 33 |
| `G049_s_..._Box_Eye` | 424 | X 11-28, Y 12-29 | 18 x 18 | 33 |

Eight boxes, eight exact matches. The `G000`/`G001`/`G002` boxes at the far end of the
blob read as the spell area (224-319, 42-74), the action area (224-319, 77-121) and the
movement arrows (224-319, 124-168), which is the right-hand column of the real screen;
`G061`/`G062`/`G063` are the screen borders. The layout is right.

## The 46 slot boxes

`G030_as_Graphic562_SlotBoxes[46]` is `{int X; int Y; int IconIndex;}` — six bytes each,
276 bytes at offset 1206. The last field is mutable: `F038_AA07_OBJECT_DrawIconInSlotBox`
writes the icon it just drew back into the table, and `F039_aaaL_OBJECT_GetIconIndexInSlotBox`
reads it, so the table doubles as the "what is on screen right now" cache.

- **0-7** — the two hand slots of the four champion status boxes, at x = 4/24, 73/93,
  142/162, 211/231 and y = 10. These go to the **logical screen** at byte width 160.
- **8-37** — the open inventory, slot box `8 + slotIndex`. These go to the **viewport**
  bitmap at byte width 112.
- **38-45** — the eight chest slots, at (117,59), (106,76), (111,93), (128,98),
  (145,101), (162,103), (179,104), (196,105). The y values follow the perspective of the
  open-chest artwork rather than a grid.

One routine writes to two different surfaces depending on a single boolean,
`L0852_B_IsInventoryChampion`.

The inventory layout, read out of the table:

| slot | name | box | x, y | | slot | name | box | x, y |
|---|---|---|---|---|---|---|---|---|
| 0 | READY HAND | 8 | 6, 53 | | 15 | BACKPACK L2-3 | 23 | 100, 16 |
| 1 | ACTION HAND | 9 | 62, 53 | | 16 | BACKPACK L2-4 | 24 | 117, 16 |
| 2 | HEAD | 10 | 34, 26 | | 17 | BACKPACK L2-5 | 25 | 134, 16 |
| 3 | TORSO | 11 | 34, 46 | | 18 | BACKPACK L2-6 | 26 | 151, 16 |
| 4 | LEGS | 12 | 34, 66 | | 19 | BACKPACK L2-7 | 27 | 168, 16 |
| 5 | FEET | 13 | 34, 86 | | 20 | BACKPACK L2-8 | 28 | 185, 16 |
| 6 | POUCH 2 | 14 | 6, 90 | | 21 | BACKPACK L2-9 | 29 | 202, 16 |
| 7 | QUIVER L2-1 | 15 | 79, 73 | | 22 | BACKPACK L1-2 | 30 | 83, 33 |
| 8 | QUIVER L1-2 | 16 | 62, 90 | | 23 | BACKPACK L1-3 | 31 | 100, 33 |
| 9 | QUIVER L2-2 | 17 | 79, 90 | | 24 | BACKPACK L1-4 | 32 | 117, 33 |
| 10 | NECK | 18 | 6, 33 | | 25 | BACKPACK L1-5 | 33 | 134, 33 |
| 11 | POUCH 1 | 19 | 6, 73 | | 26 | BACKPACK L1-6 | 34 | 151, 33 |
| 12 | QUIVER L1-1 | 20 | 62, 73 | | 27 | BACKPACK L1-7 | 35 | 168, 33 |
| 13 | BACKPACK L1-1 | 21 | 66, 33 | | 28 | BACKPACK L1-8 | 36 | 185, 33 |
| 14 | BACKPACK L2-2 | 22 | 83, 16 | | 29 | BACKPACK L1-9 | 37 | 202, 33 |

### An empty slot still draws an icon

- slots 0-5 (the body): `C212_ICON_READY_HAND + (slot << 1)`, **+1 again** if that body
  part is wounded
- slots 10-13: `C208_ICON_NECK + (slot - 10)` — neck, pouch, quiver, backpack
- everything else: `C204_ICON_EMPTY_BOX`

The frame behind the icon is graphic 33, or 34 when the body part is wounded, or 35 for
the acting champion's action hand. It is blitted 18 x 18 at `(x-1, y-1)` — one pixel of
border all round the 16 x 16 icon.

## Object icons

224 icons live in seven graphics, 42 to 48, each **256 x 32**: sixteen columns of 16 x 16
in two rows. `G026_ai_Graphic562_IconGraphicFirstIconIndex` is `{0, 32, 64, 96, 128, 160,
192}`; the strip is found by walking that table until an entry exceeds the icon index, and
the icon inside it by

```c
source x = (iconIndex & 0x000F) << 4
source y =  iconIndex & 0x0FF0
```

The second mask does double duty: it strips the column, and because rows are 16 pixels
tall the remainder already *is* the y coordinate. There is no multiply anywhere in the
path.

## One box, five contents

`G032_s_Graphic562_Box_Panel` is the same 144 x 73 rectangle for every panel, and all five
panel graphics are exactly that size.

| graphic | panel | drawn by | transparency |
|---|---|---|---|
| 20 | `PANEL_EMPTY` — food / water / poisoned | `F345` | RED |
| 23 | `PANEL_OPEN_SCROLL` | `F341` | RED |
| 25 | `PANEL_OPEN_CHEST` | `F333` | RED |
| 27 | `PANEL_RENAME_CHAMPION` | `CHAMPION.C:325` | CYAN |
| 40 | `PANEL_RESURRECT_REINCARNATE` | `F346` | DARK_GREEN |

`F347_xxxx_INVENTORY_DrawPanel` picks by the type of the thing in the **action hand**:
`C09_THING_TYPE_CONTAINER` gives the chest, `C07_THING_TYPE_SCROLL` gives the scroll, and
anything else — including an empty hand — falls back to food/water/poisoned. Pressing the
eye replaces it with the object description, or with skills and statistics when the
leader's hand is empty; a candidate champion in the Hall of Champions gets the
resurrect/reincarnate panel instead of all of it.

## The food and water bars

```c
width = min(amount + 1024, 3071) >> 5;
DrawPanel_HorizontalBar(115, y + 2, width, C00_COLOR_BLACK);   /* shadow, drawn first */
DrawPanel_HorizontalBar(113, y,     width, colour);            /* the bar, on top */
```

`amount` runs from -1024 (starving) to 2048 (full), so the bar is 0-95 pixels. Food is
drawn at y = 69 in `C05_COLOR_LIGHT_BROWN`, water at y = 92 in `C14_COLOR_BLUE`. The
colour changes on its own: `C11_COLOR_YELLOW` below 0, `C08_COLOR_RED` below -512. The
bar keeps its length when it does, so a starving champion shows a short **red** bar, not
an empty one. A new champion starts at `1500 + random(256)`, which is 78 pixels.

## The text

All of it goes through `F052_aaoz_TEXT_PrintToViewport`, i.e. `F040_aacZ_TEXT_Print` with
byte width 112 and background `C12_COLOR_DARKEST_GRAY`. Remember the `subq.w #4,D0`: the
y given here is four rows below the top of the glyph.

| what | x, y | colour |
|---|---|---|
| champion name | 3, 7 | GOLD if leader, else LIGHTEST_GRAY |
| champion title | `6 * strlen(name) + 3`, +6 unless the title starts with `,` `;` `-` | same |
| `HEALTH` / `STAMINA` / `MANA` | 5, 116 / 124 / 132 | LIGHTEST_GRAY |
| current value | 55, same y | LIGHTEST_GRAY |
| `/` | 73 | |
| maximum value | 79 | |
| `LOAD ` | 104, 132 | grey, yellow above 5/8 of maximum, red when overloaded |
| load value | 148, 132 | same |
| skills (eye panel) | 108, 58 + 7n | LIGHTEST_GRAY |
| statistics (eye panel) | 108, 86 + 7n; value 174; `/max` 192 | red below max, green above, grey at |
| object description | 108, 59 + 7n, wrapped at 18 characters | LIGHTEST_GRAY |

Stamina is shown divided by 10; the load line is built by hand out of
`F288_xxxx_CHAMPION_GetStringFromInteger` as `"  0" + "." + "0" + "/" + " 54" + " KG"`.
Maximum load is `((Strength << 3) + 100)` adjusted for stamina and wounds, then rounded
**down** to a multiple of ten after adding 9.

## Scroll text uses a different alphabet

`F340_xxxx_INVENTORY_DrawPanel_ScrollTextLine` subtracts 64 from every `'A'`-`'Z'` before
printing, so an open scroll is drawn in codes 1-26 of graphic 557 — the ornate face, not
the ASCII one. See `REPORT - Fonts and text rendering.md`. The line is centred with
`x = 162 - (6 * strlen) / 2` and the block with `y = 92 - (7 * lineCount) / 2`, printed
`C00_COLOR_BLACK` on `C15_COLOR_WHITE`.


## Where the slot box table sits, and how the indices run

`G030_as_Graphic562_SlotBoxes[46]` is at **offset 914 of graphic 562** - the unique position where all
46 entries hold plausible screen coordinates. It is `{int X; int Y; int IconIndex;}`, 6 bytes each, 276
bytes total; `IconIndex` is runtime state and is 0 throughout the stored data.
`F038_AA07_OBJECT_DrawIconInSlotBox` writes into `G296_puc_Bitmap_Viewport` for box index >=
`C08_SLOT_BOX_INVENTORY_FIRST_SLOT` and into the logical screen otherwise, so the three groups do not
even share a coordinate space:

| boxes | what | coordinate space |
|---|---|---|
| 0-7 | the four champion status boxes' two hand slots each | screen |
| 8-37 | the 30 inventory slots - `box = 8 + slot` | viewport |
| 38-45 | the eight chest slots | viewport |

The champion hands sit at (4,10)(24,10), (73,10)(93,10), (142,10)(162,10), (211,10)(231,10): the four
champions are spaced exactly **69 pixels** apart along the top of the screen, ready hand then action
hand.

Two oddities in the slot numbering that the constants already hint at:
`C13_SLOT_BACKPACK_LINE1_1` is followed by `C14..C21_SLOT_BACKPACK_LINE2_2..9` and only then
`C22..C29_SLOT_BACKPACK_LINE1_2..9`, so the backpack indices are not in reading order; and the quiver
interleaves its two lines as 12, 7, 8, 9. The drawn panel matches the coordinates, not the numbering.

*(Merged from the former `REPORT - UI panels and inventory.md`.)*

## Outputs

- `inventory_panel.png` — the reconstructed screen, the slot map, the five panels
  (`render_inventory.py`)
