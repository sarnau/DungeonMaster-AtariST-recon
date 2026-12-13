# From a byte in GRAPHICS.DAT to a pixel on screen

Four stages, in three different files, run at three different times: LZW decompression when the party
changes level, a byte-level run-length escape inside it, a bitmap command language expanded the first time
a graphic is drawn, and eight hand-written blitters that put it on screen.

![the graphics decoder](graphics_decoder.png)

---

## 0. The worked example

Graphic 1, the title screen:

| stage | | |
|---|---:|---|
| `GRAPHICS.DAT` | 3,232 | bytes on disk |
| `F497_pzzz_LZW_Decompress` | 3,697 | bytes of command stream |
| `F466_rzzz_EXPAND_GraphicToBitmap` | 32,000 | bytes of four-plane bitmap |
| `F132` / `F129` | 64,000 | pixels on screen |

A ratio of 9.9 to 1, and every stage of it runs on an 8 MHz 68000 while the floppy is still spinning.
Across the whole file: 271,918 bytes of `GRAPHICS.DAT`, 311,781 bytes of command stream, 893,656 bytes of
bitmap. 538 of the 563 graphics are bitmaps; the rest are raw data blocks like the global-variable tables
556 to 562.

## 1. LZW

```c
G664_i_LZW_CodeBitCount = 9;
G665_i_LZW_CurrentMaximumCode = (1 << 9) - 1;
G668_i_LZW_DictionaryNextAvailableCode = 257;
for (code = 255; code >= 0; code--) { prefixCode[code] = 0; appendCharacter[code] = code; }
```

Terry Welch's algorithm as it appeared in the Unix `compress` utility: variable-width codes growing from 9
to 12 bits, a 4096-entry dictionary stored as a prefix code plus one append character, and code 256
reserved to flush the dictionary and drop back to 9 bits.

Two details are unusual.

**Codes are packed least significant bit first**, and the reader refills its buffer by reading exactly
`codeBitCount` *bytes* at a time - nine bytes for nine-bit codes, ten for ten-bit - which is precisely
eight codes, so a code never straddles a refill:

```c
if (*P909_pl_InputByteCount > G664_i_LZW_CodeBitCount)
        G673_i_LZW_InputBufferBitCount = G664_i_LZW_CodeBitCount;
else
        G673_i_LZW_InputBufferBitCount = *P909_pl_InputByteCount;
Fread(handle, (long)G673_i_LZW_InputBufferBitCount, G667_ac_LZW_InputBuffer);
G673_i_LZW_InputBufferBitCount = (G673_i_LZW_InputBufferBitCount << 3) - (G664_i_LZW_CodeBitCount - 1);
```

and `G667_ac_LZW_InputBuffer` is twelve bytes long, because twelve is the largest code width.

**It reads from the file handle, not from memory.** Decompression is interleaved with the floppy read,
which is why `F484` opens `GRAPHICS.DAT` once and `Fseek`s to each graphic in turn rather than loading a
block first.

The dictionary buffer is the viewport bitmap, borrowed:

```c
F497_pzzz_LZW_Decompress(handle, byteCount, outputAddress,
                         G296_puc_Bitmap_Viewport,      /* the dictionary */
                         temporaryBuffer);              /* 5004 bytes     */
        prefixCode      = dictionary;                          /* 5003 ints  = 10006 bytes */
        appendCharacter = dictionary + (5003 * sizeof(int));   /* 5003 chars =  5226 bytes */
```

10006 + 5226 = **15232**, which is exactly `M75_BITMAP_BYTE_COUNT(224, 136)` - the dungeon view. Loading
graphics destroys whatever was on screen, and `G297_B_DrawFloorAndCeilingRequested` is set to say so. 5003
is a prime about 22 % above 4096: a hash-table size the *compressor* needed, kept in a decompressor that
has no use for it.

**278 of the 563 graphics are LZW compressed**; the other 285 are stored raw because the compressed form came
out larger, and the loader detects that by comparing the two sizes in the header.

## 2. One escape byte

```c
VOID F496_xxxx_LZW_OutputCharacter(unsigned char character, char** output)
{
        switch (G663_B_LZW_RepetitionEnabled) {
                case FALSE:
                        if (character == 0x90) G663_B_LZW_RepetitionEnabled = TRUE;
                        else *out++ = G674_i_LZW_CharacterToRepeat = character;
                        return;
                case TRUE:
                        if (character)
                                while (--character) *out++ = G674_i_LZW_CharacterToRepeat;
                        else *out++ = 0x90;              /* 0x90 0x00 is a literal 0x90 */
                        G663_B_LZW_RepetitionEnabled = FALSE;
        }
}
```

Every byte LZW produces passes through this. It is a second, byte-level run-length stage: `0x90` followed
by *N* repeats the previous byte *N-1* more times, and `0x90 0x00` escapes a literal `0x90`. It is a
PackBits-style pre-pass the compressor applied before compressing.

| | |
|---|---:|
| LZW-compressed graphics containing at least one escape | 187 of 278 |
| bytes out of LZW, before the escape stage | 264,018 |
| bytes after it | 265,818 |
| gain | 0.7 % |

One per cent. It earns almost nothing on this data - but leave it out and the decoded lengths are wrong,
which is exactly how it was found: graphic 562, the block of engine globals, came out 115 bytes short and
every palette in the game was one byte out of alignment.

## 3. The bitmap command language

A graphic record is a width word, a height word, then a stream of commands. `F466_rzzz_EXPAND_GraphicToBitmap`
is pure 68000 assembly and the encoding is entirely in its bit tests: bit 7 says whether the command
carries a count byte, bit 6 makes that count sixteen bits, bit 4 chooses a solid run or one of the other
two forms, and bit 5 then picks between them.

| encoding | meaning |
|---|---|
| `0C` | one pixel of colour C |
| `NC`, N = 1..7 | run of N+1 pixels of colour C |
| `8C nn` | run of nn+1 pixels of colour C |
| `CC nn nn` | run of nnnn+1 pixels of colour C |
| `9x nn` | nn+1 literal 4-bit pixels, two per following byte |
| `Dx nn nn` | the same, with a 16-bit count |
| `Bx nn` | copy nn+1 pixels **from the row above**, then one pixel of colour x |
| `Fx nn nn` | the same, with a 16-bit count |

Two things are worth stopping on.

When a literal run has an **odd** length the first pixel is carried in the low nibble of the command byte
itself, so no nibble is ever wasted:

```asm
T466_020:
        lsr.w   #1,D1
        bcc.s   T466_021
        bsr.s   T466_022_Subroutine_DrawSinglePixel   /* the odd pixel, colour = low nibble */
T466_021:
        move.b  (A0),D2
        lsr.b   #4,D2
        bsr.s   T466_022_Subroutine_DrawSinglePixel   /* high nibble */
        move.b  (A0)+,D2
        bsr.s   T466_022_Subroutine_DrawSinglePixel   /* low nibble  */
```

And the **copy-above command ends by drawing one extra literal pixel** - not by design, but because the
assembly loop falls through into the single-pixel routine:

```asm
T466_010_LoopCopy:
        bsr.s   T466_013_Subroutine_DrawPixelsInCurrentUnit
        ...
        tst.w   D1
        bne.s   T466_010_LoopCopy
T466_012:
        bsr     T466_022_Subroutine_DrawSinglePixel     /* <- falls through */
        bra     T466_003_ProcessBitmapCommand
```

Miss that one instruction and every image after the first copy command is sheared. (It cost me a wrong
champion-portrait render to find.)

### What the commands actually do, across all 538 bitmaps

202,249 commands producing 1,781,860 pixels - 8.8 pixels per command:

| command | count | of all commands | pixels | of all pixels |
|---|---:|---:|---:|---:|
| single pixel | 62,087 | 30.7 % | 62,087 | 3.5 % |
| short run | 89,241 | 44.1 % | 312,061 | 17.5 % |
| run 8-bit | 23,751 | 11.7 % | 625,911 | 35.1 % |
| run 16-bit | 154 | 0.1 % | 110,579 | 6.2 % |
| literals 8-bit | 3,151 | 1.6 % | 51,119 | 2.9 % |
| literals 16-bit | 15 | 0.0 % | 1,512 | 0.1 % |
| copy above 8-bit | 23,752 | 11.7 % | 443,189 | 24.9 % |
| copy above 16-bit | 98 | 0.0 % | 175,402 | 9.8 % |

**A third of every pixel in the game is copied from the row above it.** That single command turns the
format from a run-length encoder into a two-dimensional one, and it is what makes the textured stone walls
- which have almost no horizontal runs - compress at all. Literal pixels account for 3 % of the image and
1.6 % of the commands: almost nothing in Dungeon Master is stored as raw pixels.

## 4. What a bitmap is

```c
#define M75_BITMAP_BYTE_COUNT(width, height) (((width) / 2) * (height))
#define M76_BITMAP_UNIT_COUNT(width, height) (((width) / 16) * (height))
```

Sixteen pixels are one **unit**: four 16-bit planes, eight bytes, in plane order 0, 1, 2, 3 - the Atari
ST's native low-resolution layout, so a bitmap reaches the screen with `movem.l` and nothing else. `F466`
rounds every width up to a multiple of sixteen before it starts, which is why a 96-pixel-wide bitmap and a
100-pixel-wide one would both occupy 48 bytes a row - and why nothing in the game is 100 wide.

The expander keeps a table of sixteen ready-made units, one per colour, so a solid run is an AND with a
mask and an OR into place - four longs, whatever the colour:

```asm
V466_3_BitmapUnits:
        dc.w    0x0000,0x0000,0x0000,0x0000     /* colour 0  */
        dc.w    0xFFFF,0x0000,0x0000,0x0000     /* colour 1  */
        ...
        dc.w    0xFFFF,0xFFFF,0xFFFF,0xFFFF     /* colour 15 */
```

and a single pixel goes through a sixteen-way jump table, one branch per colour, that ORs the bit into
only the planes that need it - between one and four `or.w` instructions instead of always four.

## 5. The eight blitters

| function | what it does |
|---|---|
| `F129_szzz_VIDEO_BlitShrinkWithPaletteChanges` | scale down and remap colours |
| `F130_xxxx_VIDEO_FlipHorizontal` | mirror in place |
| `F131_xxxx_VIDEO_FlipVertical` | mirror in place |
| `F132_xzzz_VIDEO_Blit` | the workhorse, with a transparent colour |
| `F133_xxxx_VIDEO_BlitBoxFilledWithMaskedBitmap` | fill a box from a tiled source through a mask |
| `F134_zzzz_VIDEO_FillBitmap` | one colour, by unit |
| `F135_xzzz_VIDEO_FillBox` | one colour, by box, optionally shaded |
| `F136_nzzz_VIDEO_ShadeScreenBox` | `F135` with `MASK0x8000_SHADE` |

`F129` matters most, because every derived bitmap in the cache comes out of it. It is a nearest-neighbour
scaler in 16.16 fixed point:

```asm
lsl.l   D2,D1                 /* 1024 * sourcePixelWidth        */
divu    D3,D1                 /* / destinationPixelWidth        */
lsl.l   #6,D1                 /* 65536 * source / destination   */
lsr.l   #1,D1
addi.l  #0x00007FFF,D1        /* half a step in, to sample pixel centres */
```

with the same computation for height, and a palette-change table applied to every pixel on the way through
- which is how a wall ornament at D3 is both smaller *and* darker than the same ornament at D2, from one
source bitmap and two tables in graphic 558.

`F136` is the cheapest trick in the game. `MASK0x8000_SHADE` makes `F135` write only every other pixel
column, so a box drawn over the interface half-dims it in one pass with no blending and no second palette
- that is what greys out the spell area and the action area while the game is frozen.

## 6. Where each stage is called from

```c
F484_gzzz_MEMORY_LoadGraphics_COPYPROTECTIONDEF     /* a map change: sort, free, compact, then... */
        F497_pzzz_LZW_Decompress(handle, ..., graphicAddress, G296_puc_Bitmap_Viewport, temporary)
           or F474_xxxx_MEMORY_LoadGraphic_COPYPROTECTIONDF   /* a plain Fread if stored raw */

F489_ayzz_MEMORY_GetNativeBitmapOrGraphic           /* first time a graphic is drawn */
        block = F483_xxxx_CACHE_GetNewBlock(16 + byteWidth * height);
        F466_rzzz_EXPAND_GraphicToBitmap(graphic, block + 12, 0, 0);

F491_xzzz_CACHE_IsDerivedBitmapInCache              /* first time it is drawn at a scale */
        F129_szzz_VIDEO_BlitShrinkWithPaletteChanges(native, derived, ...)
        F493_hzzz_CACHE_AddDerivedBitmap(index)
```

So the three stages happen at three different times - LZW when the party changes level, the expand the
first time a graphic is actually drawn, and the shrink the first time it is drawn at a given distance -
and **each result is cached in a different cache**.

`F490_lzzz_MEMORY_LoadDecompressAndExpandGraphic` does all of it in one call for the handful of graphics
that are loaded once and never cached: the title, the entrance, the credits, and the blocks of engine
globals 556 to 562, which are loaded with `MASK0x8000_NOT_EXPANDED` straight over the variables.

---

Data: [graphic_commands.csv](graphic_commands.csv) - every graphic with its three sizes and a full
breakdown of the commands and pixels in its command stream.

Sources: `LZW.C` `F495` / `F496` / `F497`, `EXPAND.C` `F466`, `VIDEO.C` `F129`-`F136`, `MEMORY.C` `F474` /
`F484` / `F489` / `F490` / `F491`, `DEFS.H` `M75` / `M76` / `M88` / `M90`.
Data: every one of the 563 graphics in `GRAPHICS.DAT`, decoded with a reimplementation of `F466` that
records the command class of each pixel and agrees with the previously validated decoder on all 538
bitmaps.
