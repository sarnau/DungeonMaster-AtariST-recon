# The mouse pointer (DM v1.2 English)

The Atari ST has no hardware sprite, so every part of the pointer — shape selection,
shifting, compositing, saving and restoring the screen behind it — is done in software,
most of it inside the vertical-blank exception handler.

## Two bitmaps

`G042_auc_Graphic562_Bitmap_ArrowPointer` and `G043_auc_Graphic562_Bitmap_HandPointer` are
16 x 16, four bitplanes, sitting raw inside graphic 562 at offsets **608** and **480**.
They are not expanded graphics and never touch the paint-command decoder. Colour 0 outlines
them, colour 4 fills them, colour 12 is the transparent background.

The arrow's visible width is only **10 pixels**; the remaining six columns are padding, and
that padding earns its keep (below).

## The shape depends on where the pointer is

`F073_xxxx_MOUSE_BuildPointerScreenArea` re-decides the shape on every move, in this order:

| test | result |
|---|---|
| `y >= 169` | arrow — the message area |
| `x >= 274` | arrow — the champion icons |
| `y <= 28` | the status boxes, see below |
| `x >= 224` | arrow — the menu column |
| otherwise | hand, or the carried object |

Inside the status boxes, with `box = x / 69`:

| test | result |
|---|---|
| `box >= partyChampionCount` | hand — no champion there |
| `x mod 69 > 42` | hand — past the name, over the hand slots |
| `box` is the open inventory | arrow |
| `y <= 6` | arrow — over the champion's name |
| otherwise | hand |

The 42 and the 6 are the same numbers the status box is drawn with — the name strip is
42 x 7 — so hovering a champion's *name* gives the arrow and the rest of the box gives the
hand, with no separate hit-test table anywhere.

## Carrying an object

`F069_aaaL_MOUSE_SetPointer` picks between the two:

```c
if (LeaderEmptyHanded) SetPointerToNormal(LeaderIndex == NONE ? ARROW : HAND);
else                   SetPointerToObject(ObjectIconForMousePointer);
```

`F068_aagz_MOUSE_SetPointerToObject` builds a **32 x 18** bitmap twice:

1. fill with colour 12
2. recolour the 16 x 16 icon through
   `G045_auc_Graphic562_PaletteChanges_MousePointerIconShadow` = `{0,…,0, 120, 0,0,0}` —
   every colour to 0, colour 12 left alone — and blit it at **(2,2)** with no transparency:
   a black drop shadow
3. copy that to the *OriginalColors* buffer
4. recolour the icon through
   `G044_auc_Graphic562_PaletteChanges_MousePointerIcon` = `{40,…,40, 120, 40,40,40}` —
   every colour to 4 — and blit at (0,0) with colour 12 transparent: **ModifiedColors** is
   the shadow plus a flat cyan silhouette
5. blit the *real* icon at (0,0) over the copy from step 3: **OriginalColors** is the
   shadow plus the object as it actually looks

The hotspot moves to (8,8), the middle of the icon.

## Two palettes on one screen, and why the silhouette is cyan

MFP Timer B counts **31** horizontal blanks after the vertical blank and swaps in
`G346_aui_Palette_MiddleScreen`, then counts **139** more and swaps back to
`G347_aui_Palette_TopAndBottomScreen`. The top and bottom keep dungeon-view palette 0; the
middle follows the party's torchlight down through palettes 1 to 5.

A pointer straddling that boundary is therefore two different pictures, and `F073` builds
it from both:

| hotspot y | bitmap |
|---|---|
| `<= 19` | all OriginalColors |
| `>= 37` | all ModifiedColors |
| in between | split between the two |

The split always lands on **screen line 29**. The object pointer has hotspot y 8, height
18 and tests `y - 19`; the dragged champion icon has hotspot y 7, height 16 and tests
`y - 20`; both work out to `29` exactly, which is a nice check that the reading is right.

Why cyan, though? Because of what the six dungeon palettes do to each colour:

| colour | palette 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 0 | 000 | 000 | 000 | 000 | 000 | 000 |
| **4** | **066** | **066** | **066** | **066** | **066** | **066** |
| 9 | 750 | 640 | 530 | 420 | 310 | 200 |
| 13 | 555 | 444 | 333 | 222 | 111 | 000 |

Colours 0 and 4 are **identical in all six**; everything else dims towards black. A black
shadow and a cyan silhouette therefore read exactly the same over a lit corridor and a
pitch-dark one. That is why the carried object drops its real colours the instant it
crosses into the viewport — not a stylistic choice, a consequence of the palette table.

## Pre-shifting by hand

There is no hardware sprite, so a 16-pixel bitmap at an arbitrary x has to be shifted into
a wider buffer. `F073` does it on every move:

| case | units |
|---|---|
| `x & 15 == 0` | 1, and the source bitmap is used **directly** — no copy at all |
| arrow with `x & 15 <= 6` | 1 — it still fits, thanks to the six padding columns |
| otherwise | 2 (32 px) |
| object or dragged champion icon near a word edge | 3 (48 px) |

So the arrow fits in a single 16-pixel unit at seven of the sixteen sub-word positions and
skips the copy entirely at one of them; the hand, with no padding, needs two units at
fifteen positions out of sixteen. The scratch buffers
`G612_puc_Bitmap_MousePointerAreaCustom` and `G618_puc_Bitmap_MousePointerHiddenScreenArea`
are **48 x 18** because three units is the worst case.

## Hide and show are reference-counted

```c
F077_aA39_MOUSE_HidePointer()  { if (HideRequestCount++ == 0) { ...erase... } }
F078_xzzz_MOUSE_ShowPointer()  { if (HideRequestCount-- == 1) { ...request redraw... } }
```

Only the 0→1 and 1→0 transitions do any work. The drawing code is full of nested
Hide/Show pairs — `DrawState` calls `DrawSlot` calls `DrawIconInSlotBox`, each with its own
pair — and they collapse to exactly one erase and one redraw however deeply they nest.

`G596_B_NoDrawInVerticalBlankWhileHidingMousePointer` guards the window in which the erase
happens, so the VBL handler cannot draw the pointer back while it is being taken down.

## Outputs

- `mouse_pointer.png` — both bitmaps, the object-pointer construction, the shape map, and
  the palette comparison (`render_mouse_pointer.py`)
