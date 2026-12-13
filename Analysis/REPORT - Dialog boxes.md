# The dialog boxes (DM v1.2 English)

`C000_GRAPHIC_DIALOG_BOX` is 224 x 136 — exactly the size of the viewport bitmap, which is
where `F427_xxxx_DIALOG_Draw` expands it. Everything else the routine does is text and
rearrangement.

## Four layouts out of one bitmap

The artwork as drawn is the **three-choice** layout: one wide button on top, two side by
side below. The other three are produced by copying pieces of the bitmap over itself.

| choices | patch |
|---|---|
| 3 | none — the bitmap as drawn |
| 4 | copy the 21 x 36 divider at (102, 99) up to (102, 62) — splits the wide top button in two |
| 2 | copy the 21 x 37 plain plate at (102, 52) down to (102, 89) — merges the two bottom buttons into one |
| 1 | copy rows 14-88 of the full 224-wide box down to rows 51-125 — slides the upper half over the lower, leaving one button and a taller message plate |

The boxes come from graphic 561: `G467`/`G468` for the one-choice pair,
`G469_s_Graphic561_Box_Dialog2ChoicesPatch`, `G470_s_Graphic561_Box_Dialog4ChoicesPatch`.

Only the one-choice case needs scratch memory — 224 x 75 allocated on top of the heap and
freed immediately, because its source and destination overlap. The other two are
viewport-to-viewport blits of a 21-pixel strip whose ranges never overlap, so they need no
temporary at all.

## Nothing in the game uses three choices

Seventeen call sites, all in `DIALOG.C`, `START.C` and `STARTND2.C`:

| choices | calls | examples |
|---|---|---|
| 1 | 10 | `OK` on an error; four of them pass **no** choice string at all — the `SAVING GAME . . .` / `LOADING GAME . . .` / `FORMATTING DISK . . .` progress boxes |
| 2 | 5 | `FORMAT FLOPPY` / `CANCEL`, `LOAD SAVED GAME` / `CANCEL`, `OK` / `CANCEL` |
| **3** | **0** | — |
| 4 | 2 | `SAVE AND PLAY` / `SAVE AND QUIT` / `FORMAT FLOPPY` / `CANCEL` |

The layout that needs no patching is the one nothing asks for. It still has both of its
mouse tables — `G473_as_Graphic561_PrimaryMouseInput_ViewportDialog3Choices` and
`G477_..._ScreenDialog3Choices` — fully populated with three regions each.

The four choiceless calls are worth noting on their own: `choiceCount` starts at 1 and is
only incremented for choices 2, 3 and 4, so a call with `Choice1 = NULL` still takes the
one-choice patch path. `F425_xxxx_DIALOG_PrintCenteredChoice` returns immediately on a
NULL string, so the result is the one-button layout with an empty button — which is exactly
what a progress box should look like.

## The version is in the corner

```c
F040_aacZ_TEXT_Print(viewport, 112, 192, 7, C02_COLOR_LIGHT_GRAY, C01_COLOR_DARK_GRAY, "V1.2");
```

Every dialog box carries the engine version at (192, 7). **v1.0a is the only build without
it** — it was added in v1.0b as `CHANGE1_01_IMPROVEMENT`, and every release since has its
own literal: `V1.0`, `V1.1`, `V1.2`, `V1.3`, `V2.0`, `V2.1`. Any screenshot of a dialog
box identifies the build exactly.

## Text placement

| | y | colour |
|---|---|---|
| message 1 | 29 | `C11_COLOR_YELLOW` on `C05_COLOR_LIGHT_BROWN` |
| message 2 | 37 | `C09_COLOR_GOLD` on `C05_COLOR_LIGHT_BROWN` |
| choices | 77 and 114 | `C09_COLOR_GOLD` on `C05_COLOR_LIGHT_BROWN` |

```c
messages:  x = 113 - ((strlen(s) * 6) >> 1)
choices:   x = centre - ((strlen(s) * 6) >> 1)     centre = 112, 59 or 166
```

The messages centre on **113** and the buttons on **112**. 113 is the true centre of a
224-wide box less half a character; the buttons use the round number. It is a one-pixel
inconsistency that nobody would ever see, and it has survived every release.

Choice positions by count:

| count | positions |
|---|---|
| 1 | (112, 114) |
| 2 | (112, 77), (112, 114) |
| 3 | (112, 77), (59, 114), (166, 114) |
| 4 | (59, 77), (166, 77), (59, 114), (166, 114) |

## Two placements, one offset

| | |
|---|---|
| over the viewport | drawn through `DUNGEONVIEW_DrawViewport`, x 0-223, y 33-168 |
| over the screen | blitted to x **47**-270, y 33-168, after clearing the screen to black |

The same 224 x 136 bitmap, moved 47 pixels right to sit centred on the 320-wide screen.
That single offset is the *only* difference between the two mouse tables:
`G471`-`G474` use x 16-207 and `G475`-`G478` use x 63-254 — exactly 47 more — with the y
values identical. A screen dialog also fades the palette to black beforehand and back to
`G347_aui_Palette_TopAndBottomScreen` afterwards.

## The button press is drawn line by line

`F424_xxxx_DIALOG_GetChoice` backs up all four input tables, nulls the secondary mouse and
both keyboard tables, points the primary mouse table at
`G480_aaps_PrimaryMouseInput_DialogSets[set][count - 1]`, and spins:

```c
G335_i_SelectedDialogChoice = 99;
do { ProcessQueue(); Vsync();
     if (choice == 99 && count == 1 && Cconis() && Crawcin() == '\r') choice = 1;
} while (choice == 99);
```

Commands **210 to 213** are the four buttons. With a single choice, Return works as well
as the mouse.

Then it animates the press by hand. It copies the chosen button's box plus a 3-pixel
margin into the viewport bitmap, draws four one-pixel `FillBox` lines to invert the bevel —
light brown moved to the bottom and right, black to the top and left — waits 5 ticks with
`MAIN_Delay`, draws the released bevel with a `C13_COLOR_LIGHTEST_GRAY` highlight, waits 5
more, and blits the saved copy back. Eight `FillBox` calls and two delays, for a button
that pushes in and pops out.

CSB 2.0 added `F426_xxxx_DIALOG_IsMessageOnTwoLines`, which splits any message longer than
30 characters at the space nearest the middle and raises the first line to y 21. DM never
had it; its dialog strings are all short enough by construction.

## Outputs

- `dialog_boxes.png` — the four layouts with their click regions, the unpatched artwork,
  and the patch geometry (`render_dialogs.py`)
