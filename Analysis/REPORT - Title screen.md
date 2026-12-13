# The title screen (DM v1.2 English)

`F437_xxxx_STARTEND_DrawTitle`. One 320 x 200 bitmap, eighteen pre-shrunk copies of its top
half, page flipping through `Setscreen`, and a palette that reveals the picture in three
stages.

## One bitmap, three pieces

`C001_GRAPHIC_TITLE` is 320 x 200 and only its top 153 rows are used:

| rows | used as |
|---|---|
| 0-79 | the word that zooms — the source for all eighteen shrunk copies |
| 80-136 | `G004_s_Graphic562_Box_Title_StrikesBack_Source`, becomes the **MASTER** strip |
| 137-152 | `G005_s_Graphic562_Box_Title_Presents`, the **FTL GAMES PRESENTS** line |
| 153-199 | never touched |

The box names are ReDMCSB's, taken from Chaos Strikes Back where the same slots hold
"Chaos" and "Strikes Back"; the geometry is identical in Dungeon Master.

`G005` puts the PRESENTS strip on screen rows 90-105 and `G003` puts the MASTER strip on
rows 118-174.

## The palette does the reveal

Nothing is ever erased between stages. `L1392_aui_Palette` starts as sixteen copies of
`C0x0002_RGB_DARK_BLUE` and is walked forward by `F436_xxxx_STARTEND_FadeToPalette`, which
steps each RGB component one level at a time, so every transition cross-fades:

| stage | palette change | effect |
|---|---|---|
| 1 | all 16 = `0x002` | a flat dark blue screen |
| 2 | `[15] = 0x777` | FTL GAMES PRESENTS fades in, white |
| 3 | `[15] = 0x002` | and fades out again |
| 4 | `[3] 0x541  [4] 0x421  [5] 0x651  [6] 0x531  [8] 0x772  [15] 0x700`, with `[10]` and `[12]` held at `0x002` | the zoom colours |
| 5 | `[10] = 0x000`, `[12] = 0x700` | MASTER appears in red |

The PRESENTS line is drawn once in colour 15 and hidden again by putting colour 15 back to
the background. The MASTER strip is blitted onto the screen *before* its two colours
exist — it is sitting there invisible while the zoom plays, and the final fade simply
switches its colours on.

## Eighteen pre-shrunk copies, page flipped

`F129_szzz_VIDEO_BlitShrinkWithPaletteChanges` reduces the top 320 x 80 of the title
eighteen times, from 48 x 12 up to 320 x 80 in steps of 16 across and 4 down, and every
result is kept. Each is centred with

```c
X1 = (320 - width) / 2;   Y1 = (160 - height) / 2;
```

so the whole set grows out of the same point. Then:

```c
for (k = 0; k < 18; k++) {
        Vsync();
        Blit(shrinkedTitle[k], screens[k & 1], coordinates[k], ...);
        Setscreen(NO_CHANGE, screens[k & 1], NO_RESOLUTION_CHANGE);
}
```

Two buffers alternating: one is on screen while the next frame is drawn into the other, and
`Setscreen` moves the physical screen base. **Neither buffer is cleared inside the loop** —
step *k* goes into the buffer that last held step *k-2*, and since it is 32 pixels wider
and 8 taller and both are centred, it covers the older frame completely.

The second buffer is the title bitmap itself: `screens[0] = Bitmap_Title`. It is cleared
just before the loop, which destroys the original — by then the eighteen shrunk copies and
the MASTER strip have already been taken out of it.

## 133 056 bytes, or no title at all

```c
if (G648_l_AvailableHeapMemoryByteCount < C5004_LZW_TEMPORARY_BUFFER_BYTE_COUNT + 133056) return;
```

The function opens with that test and simply gives up if the heap is short — the game goes
straight to the entrance with no title sequence. The allocation holds the title bitmap
(32 000 bytes), the MASTER strip (9 120), all eighteen zoom steps, and 256 bytes of slack.

That slack is not padding for its own sake:

```c
Bitmap_TitleSteps += 256;
Bitmap_TitleSteps &= 0xFFFFFF00;
```

The Atari ST's video base register has no resolution below bit 8, so a screen buffer must
start on a 256-byte boundary. Because the title bitmap doubles as the second page-flip
buffer, the whole allocation is rounded up to one.

`BUG0_71` is annotated here as well as on the entrance doors: the only thing pacing the
sequence is one `Vsync()` per zoom step and one at the end, so on a fast machine the
finished title is replaced by the entrance almost immediately.

## Outputs

- `title_screen.png` — the source bitmap with its three strips marked, nine of the eighteen
  zoom steps, and the three stages of the reveal (`render_title.py`)
