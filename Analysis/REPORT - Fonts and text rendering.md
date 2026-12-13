# Fonts and text rendering (DM v1.2 English)

## Two fonts, and a decoy

`DEFS.H` declares `C012_GRAPHIC_FONT` with the comment *"This graphic is never used"* —
and it is not. Graphic 12 (192×6) is a leftover. The real interface font is
**graphic 557**, and `F054_aAA1_TEXT_Initialize` loads it with
`MASK0x8000_NOT_EXPANDED`, i.e. raw, because *"the color depth of the font bitmap is
1 bit per pixel instead of 4 for all other bitmaps"*.

## The interface font — graphic 557

Allocated as `M75_BITMAP_BYTE_COUNT(1024, 6) / 4` = **768 bytes**, which is exactly what
graphic 557 decompresses to: **128 characters × 6 rows**, 1 bit per pixel, 1024 pixels
wide so 128 bytes per row.

`F040_aacZ_TEXT_Print` addresses a glyph with `lea 0(A2,D2.w),A2` — the glyph for
character code `c` is simply **byte `c` of each of the six rows**, row stride 128. Each
glyph is **5 pixels wide with 1 pixel of spacing**, confirmed by the assembly twice: the
mask constant `0x07FF07FF` (eleven set bits, five clear) and the advance `addq.w #6,D3`
with the comment *"5 bits per character + 1 bit for spacing"*.

The one thing the source does not state is **which** 5 bits of the byte. I rendered
`ABCDEFGH` at all four possible offsets under both plausible storage models; only
*row-stride 128 with the low 5 bits* produces letters. The three unused high bits are
padding, which is why the mask has its clear bits at the low end of each 16-bit half.

Rendering the whole 128-glyph set shows four regions:

- **codes 1-26** — a *second, ornate* A-Z: the **scroll face**. The codec never emits a
  code below 32, so for a while this looked like a decoy. It is not.
  `F340_xxxx_INVENTORY_DrawPanel_ScrollTextLine` walks the string about to be drawn on an
  open scroll and subtracts 64 from every `'A'`-`'Z'`, commented *"Do not use default
  characters in font but rather special characters for scrolls"*. `'A'` (65) becomes 1,
  `'Z'` (90) becomes 26. Scroll text is the only thing that selects this alphabet.
- **codes 32-90** — ordinary ASCII: punctuation, digits, uppercase A-Z
- **codes 97-119** — the lowercase slots hold **symbol glyphs, not lowercase letters**
- **codes 120-127** — blank in the English and German builds; the French build's escape block

The symbol region is what the text codec's escape 29 reaches:
`G256_aac_Graphic559_EscapeReplacementCharacters` maps arguments 0-23 to codes 97-120 and
arguments 24-31 to `'0'`-`'7'`, and those code points render as the little rune-like marks —
the potion power symbols that `INVNTORY.C` draws next to a flask. Dungeon Master has no
lowercase letters at all. Argument 23 selects code 120, which is **blank** in English and
German; only 23 of the 24 symbol slots are actually drawn.

Colour handling is a pair of 16-entry jump tables, one for text colour and one for
background, selected with `jmp 2(PC,D5.w)` after multiplying the colour by 6 (each
jump-table entry being 6 bytes).

The message area is four rows at `y = row * 7 + 177`, six pixels per column, and each
row expires `GameTime + 70` ticks after it is written.

The `y` passed to `F040_aacZ_TEXT_Print` is **not** the top of the glyph. The first thing
the routine does with it is

```
move.w  D6,D0
subq.w  #4,D0
mulu.w  P051_ui_ByteWidth(A6),D0
```

so a glyph drawn at `y` occupies rows `y-4` to `y+1`. The bottom message row therefore
lands on scanlines 173-178 of the 200-line screen, and the inventory's `MANA` / `LOAD`
line, printed at `y = 132`, fits inside the 136-row viewport bitmap instead of running
two rows past the end of it.

## The inscription font — graphic 120

Wall inscriptions use a completely separate font: graphic 120, 288×8, a normal 4bpp
bitmap holding **36 glyphs of 8×8**. `DUNVIEW.C:780` blits each character from
`x = character << 3` with transparency colour `C10_COLOR_FLESH`, and centres each line
with `X1 = 112 - (characterCount << 2)` — 8-pixel glyphs centred on the 224-wide
viewport.

This is why the text decoder leaves codes raw for `C0_TEXT_TYPE_INSCRIPTION`: the 5-bit
codes *are* the glyph indices. Code 26 is the space, 27 the full stop. The two control
values match the decoder exactly — **0x80 ends a line, 0x81 ends the text**.

Glyphs **28-35 are unreachable in the English game**, though they are drawn (28-34 have
artwork; 35 is blank). Codes 28-31 are consumed by the codec as separator, escapes and
terminator, and the only two populated entries of the inscription escape table
`G257_aac_Graphic559_InscriptionEscapeReplacementStrings` — slots 2 and 3, holding
`19 07 04 26` and `24 14 20 26`, i.e. "THE " and "YOU " spelt in glyph indices — emit
nothing above 26. So no path reaches them.

## What the French build changed

The English and German graphic 557 are **byte-identical**. The French v1.3 font differs
in exactly **seven** code points: 4, 12, 15, 20, 29, 120 and 125. Codes 4, 12, 15 and 20
are **D, L, O and T of the scroll face**, redrawn. The other three are new characters:

- **code 120** — a question mark
- **code 125** — an apostrophe
- **code 29** — the same apostrophe in the scroll face

French rewrote `G255` to point *every* escape slot at that block: 0→120, 1→121, 4→122,
5→123, 6→124, 7→125, 8→126, 9→127 (slots 2 and 3 keep "THE " and "YOU "). But only two
of the eight glyphs were ever drawn. Escape 7, the apostrophe, is used **36 times** in
the French dungeon text — `L'`, `N'`, `D'` — and works. Escape 1, which is the
exclamation mark in English, now points at code **121, which was left blank**:

```
text 118, level 0 (9,1), the endgame taunt:
  DOMMAGE<30:1> VOUS N<30:7>AVEZ PAS ... DE VOUS<30:1>
```

That is the only French text that uses escape 1, and it uses it twice, so both
exclamation marks render as blank space.

Code 29 is reached by a second rule the French build added to the scroll printer:

```c
if (*c >= '{') { *c -= 96; continue; }   /* '{' is ASCII 123 */
```

which maps 123-127 to 27-31, so the apostrophe at code 125 becomes code 29 on a scroll.
The comment in the source says it plainly: *"This only includes a single quote character
which is also added to the font graphic"*.

The same escape numbering was mirrored into `G257` for inscriptions, where entry 7 selects inscription glyph 33 — redrawn as an
apostrophe, and the only one of glyphs 28-35 the French build filled in. The rest of
28-35 were **cleared** in the French graphic 120, so the artwork English never reached
is gone as well.

For comparison, the escapes each dungeon actually uses:

| build | escape 29 | escape 30 |
|---|---|---|
| EN v1.2 | — | 1 ×1, 2 ×43, 3 ×5 |
| DE v1.2 | — | — |
| FR v1.3 | 26 ×2 | 1 ×2, 2 ×1, 7 ×36 |

German uses no escapes at all: the translator expanded all 43 "THE " abbreviations by
hand. The two French uses of escape 29 argument 26 resolve to the character `'2'`, at a
point where the English text has a line separator.

## Round trip

Decoding the level 1 (28,28) inscription with `C0_TEXT_TYPE_INSCRIPTION`, splitting on
0x80, and blitting graphic 120 at `code << 3` reproduces **NONE SHALL PASS** in the
carved lettering — the same text the 5-bit decoder reported when read as a scroll. Codec
and font agree end to end.

## Outputs

- `DM v1.2 English/font_interface.png` — all 128 glyphs of graphic 557
- `DM v1.2 English/font_sample.png` — text rendered with the extracted font
- `DM v1.2 English/font_inscription.png` — all 36 glyphs of graphic 120
- `DM v1.2 English/font_inscription_sample.png` — a real inscription, drawn as the engine draws it
- `text_rendering.png` — the whole system on one sheet (`render_text_rendering.py`)
- `version_font_glyphs.png` — the EN/DE/FR glyph comparison for both fonts
