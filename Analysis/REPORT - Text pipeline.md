# Dungeon Master — the text and encoding pipeline

![text pipeline](text_pipeline.png)

Data extracted from `DM v1.2 English/files/DUNGEON.DAT` and `GRAPHICS.DAT`; code references are to the
ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_textpipeline.py](render_textpipeline.py) · extractor:
[text_pipeline_data.py](text_pipeline_data.py) · codec: `../decomp/tools/dmtext.py`.

Every word in Dungeon Master — wall inscriptions, floor messages, scrolls, the end-game text and the
twenty-four champions themselves — comes out of one 3498-byte blob and one decoder.

## One blob, one decoder

| stage | what it is |
|---|---|
| `DUNGEON.DAT` text region | 1749 words = 3498 bytes at file offset 4456, three 5-bit codes per word |
| `TEXT` thing | 4 bytes: `Next`, `Visible :1`, `Unreferenced :2`, `TextDataWordOffset :13` — 125 of them |
| `F168_ajzz_DUNGEON_DecodeText` | reads codes until 31, expands escapes, inserts separators, into a caller-supplied buffer |
| three string forms | `C0_TEXT_TYPE_INSCRIPTION`, `C1_TEXT_TYPE_MESSAGE`, `C2_TEXT_TYPE_SCROLL` |
| five consumers | wall inscription, floor message, end-game text, scroll panel, champion record |
| three fonts | graphic 120 (inscriptions), graphic 557 as ASCII (messages), graphic 557 shifted down 64 (scrolls) |

**The text type is chosen by the caller, not stored in the thing.** That single fact is why the same
TEXT thing can be a wall inscription and a scroll at the same time.

## Three codes to a word

```
word 0x784C   0 11110 00010 01100     escape 30, then 2 → "THE ", then 12 → 'M'
word 0x0271   0 00000 10011 10001     0 → 'A', 19 → 'T', 17 → 'R'
word 0x22FF   0 01000 10111 11111     8 → 'I', 23 → 'X', 31 → end of text
```

TEXT thing 40, at word offset 655, is three words long and reads `THE MATRIX` — ten characters in six
bytes. **Bit 15 of all 1749 words in the region is zero**: fifteen bits used, one wasted, 109 bytes given
away for nothing.

| code | inscription (type 0) | message and scroll (types 1 and 2) |
|---|---|---|
| 0–25 | emitted raw, 0–25 | `'A' + code` |
| 26 | emitted raw | a space |
| 27 | emitted raw | a full stop |
| 28 | `0x80`, the line separator | `'\n'` — or a space, for a message |
| 29 | next code indexes `G256` | next code indexes `G256` |
| 30 | next code indexes `G257` | next code indexes `G255` |
| 31 | end — writes `0x81` | end — writes `'\0'` |

An inscription keeps the raw code because the inscription font is indexed from zero; a message or a
scroll is turned into ordinary ASCII. A message additionally begins with a `'\n'`.

## The escape tables

All three live in graphic 559:

| global | offset | size | used for |
|---|---|---|---|
| `G257_aac_Graphic559_InscriptionEscapeReplacementStrings` | 4 | 32 × 8 | escape 30, inscriptions |
| `G256_aac_Graphic559_EscapeReplacementCharacters` | 260 | 32 × 2 | escape 29, all types |
| `G255_aac_Graphic559_MessageAndScrollEscapeReplacementStrings` | 324 | 32 × 8 | escape 30, messages and scrolls |

```
G256   a b c d e f g h i j k l m n o p q r s t u v w x 0 1 2 3 4 5 6 7
G255   0:'?'  1:'!'  2:'THE '  3:'YOU '   ...and twenty-eight empty slots
G257   0:''   1:''   2:'THE '  3:'YOU '   ...the same two words, in inscription codes
```

- `G256` is lowercase **a to x** and then the digits **0 to 7** — so `y`, `z`, `8` and `9` cannot be
  written in a Dungeon Master text at all.
- Escape 30 is a four-entry dictionary. `'THE '` is used 43 times, `'YOU '` five times, `'!'` once and
  `'?'` never.
- For an inscription the `'?'` and `'!'` slots are **empty strings**, so an inscription physically
  cannot contain either mark.
- **Escape 29 is never used anywhere in the game.** The whole lowercase-and-digits table is dead weight.

## The question mark that can never be written

Glyph 28 of the inscription font is unmistakably a question mark. But 28 is the decoder's line
separator, so it can never be emitted as a character — and `G257` slot 0, the escape that would have
supplied one, is an empty string. Somebody drew a question mark for a wall that can never show it, and
seven more symbols after it (glyphs 29–35) that are equally unreachable.

## Three fonts

- **Inscriptions** use `C120_GRAPHIC_INSCRIPTION_FONT`, 288 × 8, thirty-six 8 × 8 glyphs. `F107` picks
  the glyph by multiplying the code by 8 to get an x offset — the raw code *is* the coordinate:

  ```c
  bitmap = F489_ayzz_MEMORY_GetNativeBitmapOrGraphic(C120_GRAPHIC_INSCRIPTION_FONT);
  do {    count = 0;  c = string;
          while (*c++ < 128) count++;                     /* a line ends at 0x80 or 0x81 */
          Box.X2 = (Box.X1 = 112 - (count << 2)) + 7;     /* centred in the 224-wide viewport */
          Box.Y1 = (Box.Y2 = G203_ac_Graphic558_InscriptionLineY[line++]) - 7;
          while (count--) { Blit(bitmap, viewport, &Box, *string++ << 3, 0, ...); Box.X1 += 8; Box.X2 += 8; }
  } while (*string++ != 129);
  ```

- **Messages** use graphic 557 as plain ASCII, through the message area.
- **Scrolls** use the same graphic 557, but `F340` first rewrites the string in place with
  `*Character -= 64` for every capital, moving A–Z from codes 65–90 down into 1–26 where a second,
  slanted alphabet lives. Digits, spaces and full stops are untouched — which is why a scroll's numbers
  and punctuation are drawn plain while its letters are calligraphic.

## Where a message finally lands

```c
/* F047_xzzz_TEXT_MESSAGEAREA_PrintMessage */
while (*string) {
        if (*string == '\n') { string++; if (column || row) { column = 0; CreateNewRow(); } continue; }
        if (*string == ' ')  { string++; if (column != 53) PrintString(color, " "); continue; }
        do { word[i++] = *string++; } while (*string && *string != ' ' && *string != '\n');
        if (column + i > 53) { column = 2; CreateNewRow(); }     /* wrapped lines indent by two */
        PrintString(color, word);
}
```

Word wrap at 53 columns into a 54-byte buffer — a single word of 54 characters would overrun it, and
the longest word in the whole dungeon is ADVENTURERS. A wrapped line is indented by two columns, which
is why a long message in the message area has a hanging indent nobody ever asked for.

## `Visible` is a switch, not a property

Thirty-two of the 125 texts start with `Visible = 0`, and `F168` refuses to decode them:

```c
if ((L0304_s_Text.Visible) || M07_GET(P300_i_TextType, MASK0x8000_DECODE_EVEN_IF_INVISIBLE)) { ... }
```

Twenty-eight of the thirty-two are only ever read *with* that mask: the 24 champion records on level 0
and the four end-game texts parked on level 12 at (0,0), which `STARTND2` reads in order using the
`A`, `B`, `C`, `D` characters that begin each of them.

The other four are switched on during play. Two timeline events — the square event and the wall event —
set, clear or toggle the bit on every `TEXT` thing they find, and if a text becomes visible while the
party is standing on that very square, the message is decoded and printed on the spot:

| text | where | kind |
|---|---|---|
| WELCOME BACK / BRAVE / ADVENTURERS. | level 0 (1,4) | corridor message |
| YOU WILL / REGRET THAT. | level 3 (6,4) | wall inscription |
| SHORTCUT BACK | level 3 (15,17) | wall inscription |
| READING ROOM / KEEP OUT | level 6 (27,6) | wall inscription |

`F172`, building the square aspect, checks `Visible` before it will even consider drawing an
inscription — and stores the thing in a single global, which is **BUG0_76**: put different texts on
different sides of the same wall and every side shows the last one. A text on the side you are facing
away from is skipped entirely.

## A third encoding, on top of the other two

The champion records are TEXT things decoded as scrolls, and then read a second time as *data*:

```c
/* F279_xxxx_CHAMPION_GetDecodedValue */
value = 0;
for (i = 0; i < characterCount; i++) value = (value << 4) + (*string++ - 'A');
```

The letters A to P are base-16 digits. ELIJA's health arrives as five-bit codes, becomes the ASCII
`AADM`, and finally becomes `0x003C` = 60. Three encodings deep — and the middle one exists only
because the decoder had nowhere else to put the result.

## What is actually in there

| | |
|---|---|
| TEXT things | 125 |
|   visible | 93 |
|   invisible | 32 |
| words of text data | 1749 |
| bytes of text data | 3498 |
| codes stored | 5146 |
| characters decoded | 5116 |
| stored size against plain ASCII | 68% |
| if bit 15 were used too | 63% |

Every one of the 125 TEXT things has an owner, and the text region is exactly full: the last word used
is word 1749 of 1749. 91 of them belong to a square and 34 to a scroll — which is 125 exactly, because the
thirty-fifth scroll is the orphan and shares a wall's text.

## The alphabet Dungeon Master actually uses

Every character in every text in the game:

```
A B C D E F G H I J K L M N O P R S T U V W X Y Z   space   .   !   newline
```

Twenty-five letters. **The letter Q appears in no Dungeon Master text at all** — code 16 is never once
stored in the whole 3498-byte region. Neither is code 29. So of the thirty-two codes two are never used,
and of the sixty-four escape replacements, four.

There is no comma, no apostrophe, no question mark and no digit anywhere in the dungeon's prose. The
apostrophe in RABBIT'S FOOT comes from the object-name list in graphic 556, which is a different table
entirely — plain 7-bit ASCII with the top bit marking the end of each name.

## One text, two owners

TEXT thing 123 decodes to COWARDS WILL / BE HUNTED DOWN / AND / KILLED. It is the wall inscription on
level 11 at (25,10) cell 3 — and it is also what scroll 33 points at. Scroll 33 is on no square, in no
chest and in nobody's hands: nothing in `DUNGEON.DAT` points at it, so the player can never read it.
The TEXT thing survives only because the wall still uses it.

It is the only TEXT thing in the game with two owners, and it is what makes the arithmetic come out:
91 square placements plus 35 scrolls is 126, but there are only 125 TEXT things, because those two
share one. Not a single TEXT thing in Dungeon Master is unused.

The same TEXT thing serving a wall and a scroll is only possible because the type is chosen by the
caller. `F107` asks for `C0_TEXT_TYPE_INSCRIPTION` and gets glyph codes; `F341` asks for
`C2_TEXT_TYPE_SCROLL` and gets ASCII. The same twenty-two words of data, two completely different
strings.

