# Wall inscriptions

There are 61 wall inscriptions in Dungeon Master. They are readable from exactly one place -
one square away, facing them head on - and from anywhere else they are a block of scratches.

## The thing

```c
typedef struct {
        THING Next;
        unsigned int Visible            :1;
        unsigned int Unreferenced       :2;
        unsigned int TextDataWordOffset :13;
} TEXT;
```

Four bytes. Nothing in the structure says whether it is an inscription or a floor message -
`F172_awzz_DUNGEON_SetSquareAspect` decides by what square it is standing on. On a wall
square:

```c
if (ThingType == C02_THING_TYPE_TEXT) {
        if (Text->Visible) {
                SquareAspect[SideIndex + 1] = G265_i_CurrentMapInscriptionWallOrnamentIndex + 1;
                G290_T_DungeonView_InscriptionThing = Thing;   /* BUG0_76 */
        }
}
```

An inscription is therefore a **wall ornament whose ordinal is one past the end of the map's
own list**. At map load:

```c
/* DUNGEON.C:1215 */
G265_i_CurrentMapInscriptionWallOrnamentIndex = G269_ps_CurrentMap->B.WallOrnamentCount;
G261_auc_CurrentMapWallOrnamentIndices[G265_i_CurrentMapInscriptionWallOrnamentIndex] = C0_WALL_ORNAMENT_INSCRIPTION; /* 0 */
```

**Wall ornament 0 is reserved** for this. It is the scribble drawn wherever an inscription is
present but unreadable, and it never appears in any map's own ornament list.

**BUG0_76** - the engine keeps one global for the text to draw. Put different inscriptions on
different sides of the same wall square and every affected side shows whichever one was
scanned last.

## Drawing it, at D1C only

`F107`, when the wall ornament index is the inscription index and the view is
`C12_VIEW_WALL_D1C_FRONT`:

```c
F132_xzzz_VIDEO_Blit(G088_apuc_Bitmap_WallSet[C10_WALL_BITMAP_WALL_D1LCR], G296_puc_Bitmap_Viewport,
                     &G202_ac_Graphic558_Box_WallPatchBehindInscription, 94, 28,
                     G163_as_Graphic558_Frame_Walls[C06_VIEW_SQUARE_D1C].ByteWidth,
                     C112_BYTE_WIDTH_VIEWPORT, CM1_COLOR_NO_TRANSPARENCY);
String = InscriptionString;
Bitmap = GetNativeBitmapOrGraphic(C120_GRAPHIC_INSCRIPTION_FONT);
TextLineIndex = 0;
do {
        CharacterCount = 0;
        Character = String;
        while (*Character++ < 128) CharacterCount++;                       /* 0x80 ends a line */
        Frame.Box[C1_X2] = (Frame.Box[C0_X1] = 112 - (CharacterCount << 2)) + 7;
        Frame.Box[C2_Y1] = (Frame.Box[C3_Y2] = G203_ac_Graphic558_InscriptionLineY[TextLineIndex++]) - 7;
        while (CharacterCount--) {
                F132_xzzz_VIDEO_Blit(Bitmap, G296_puc_Bitmap_Viewport, &Frame, *String++ << 3, 0,
                                     C144_BYTE_WIDTH, C112_BYTE_WIDTH_VIEWPORT, C10_COLOR_FLESH);
                Frame.Box[C0_X1] += 8;
                Frame.Box[C1_X2] += 8;
        }
} while (*String++ != 129);                                                /* 0x81 ends the text */
```

Each line is centred by arithmetic alone: `X1 = 112 - (count * 4)`, because every glyph is
exactly 8 pixels wide and 112 is the middle of the 224-pixel viewport. Odd character counts
land half a glyph off centre. The glyph is selected by `*String << 3` - a source X offset into
a font that is one row of 36 glyphs.

### Two pieces of geometry, both anchored in graphic 558

```
G202_ac_Graphic558_Box_WallPatchBehindInscription = { 110, 113, 37, 62 }   offset 3054
G203_ac_Graphic558_InscriptionLineY               = { 48, 59, 75, 86 }     offset 3050
G204_ac_Graphic558_UnreadableInscriptionBoxY2[15]                          offset 3034
  = { 45,48,53,  43,49,56,  42,49,56,  46,53,63,  46,57,68 }
```

The line gaps are 11, 16, 11 - not a mistake. Lines 1 and 2 sit on the upper course of blocks
and lines 3 and 4 on the lower one, so the extra 5 pixels step the text over the horizontal
mortar line in the wall bitmap.

And the patch: a 4 x 26 vertical strip at x 110-113, y 37-62, copied from source (94, 28) of
the same wall bitmap. It replaces **64 pixels** - the vertical joint that would otherwise run
straight down through the first two lines of every inscription in the game. Rendering the same
inscription with and without it shows exactly which sixty-four.

### Resolving the offsets

Graphic 558 is laid out in reverse declaration order **with every global aligned to an even
offset**, which is what finally reconciles the anchors: `G205` (the wall-ornament coordinate
sets) at 2410 runs to 3033, then `G204` at 3034 (15 bytes, ending 3048), a pad byte at 3049,
`G203` at 3050, `G202` at 3054, the four 16-byte palette-change tables at 3058/3074/3090/3106,
`G197` at 3122, `G196` at 3124, `G195` at 3136, a pad at 3145, `G194` at 3146, `G193` at 3206,
`G192` at 3208, `G191` at 3212, a pad at 3221, `G190` at 3222, `G189` at 3234 and `G188` at
3236. Every one of those is independently confirmed by its content.

`G190_auc_Graphic558_WallOrnamentDerivedBitmapIndexIncrement = { 0, 0, 1, 1, 1, 2, 2, 3, 3, 3, 4, 4 }`
groups the twelve view-wall indices into D3 side, D3 front, D2 side, D2 front, D1 side - which
is what makes the five groups of three in `G204` line up.

## Unreadable from anywhere else

Every view except `C12_VIEW_WALL_D1C_FRONT` falls through to the ordinary wall-ornament path
and draws graphic 121 or 122 - wall ornament 0, a block of meaningless scratches. The only
thing that survives the distance is **how many lines** the inscription has:

```c
if (UnreadableTextLineCount < 4) {
        CoordinateSet[C3_Y2] = G204_ac_Graphic558_UnreadableInscriptionBoxY2[
                G190_auc_Graphic558_WallOrnamentDerivedBitmapIndexIncrement[ViewWallIndex] * 3
                + UnreadableTextLineCount - 1];
}
```

So the scratch block grows a line at a time as the text does. Four or more lines uses the full
box. `G204` has five groups, and only four of them are ever needed for a derived bitmap -
`G190` values 0 to 3 index the four cached shrunk copies of each wall ornament. Value 4 exists
purely so the D1 side views have a row in `G204`.

## The text is never ASCII

`F168_ajzz_DUNGEON_DecodeText` unpacks three 5-bit codes per 16-bit word. For messages and
scrolls it converts each code to ASCII (26 to a space, 27 to a full stop, everything else plus
`'A'`). For `C0_TEXT_TYPE_INSCRIPTION` it does **not convert at all** - the code itself is
written into the buffer and used directly as a glyph index.

| code | |
|---|---|
| < 28 | stored raw; 0-25 = A-Z, 26 = space, 27 = full stop |
| 28 | `0x80`, end of line |
| 29, 30 | escape - a replacement string from `G256` or `G257_aac_Graphic559_InscriptionEscapeReplacementStrings` |
| 31 | end of text; the buffer is terminated with `0x81` |

The buffer is 70 bytes and there is no bound check anywhere in the loop. Escape 30 pulls an
eight-character replacement string from a table that, for inscriptions, is itself a run of
glyph indices rather than letters - a second alphabet inside the first.

The font is graphic **120**, 288 x 8 pixels: thirty-six 8 x 8 glyphs in a single row, of which
the game uses 0 to 27.

## Where they are

- **91** TEXT things in the dungeon
- **61** on wall squares - the inscriptions; 58 visible from the start
- **30** on floor squares - printed into the message area when the party arrives; only 1 visible

A TEXT on a floor square is never drawn. `F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval`
spots it while walking the square, decodes it as `C1_TEXT_TYPE_MESSAGE` and prints it to the
message area - and only when the party is **arriving**, not leaving.

Three inscriptions start hidden and are switched on by a sensor: level 3 (6,4)
*YOU WILL REGRET THAT*, level 3 (15,17) *SHORTCUT BACK*, and level 6 (27,6)
*READING ROOM / / KEEP OUT*.

Line counts: 14 with one line, 25 with two, 10 with three, 12 with four. Four is the maximum
the geometry allows - `G203` has exactly four entries, and a fifth line would be written past
the end of the array.

Levels with no wall inscription at all: 7, 12 and 13. Level 5 has the most with 14, level 2
has 12, and level 6 has 10 - almost all of them shop signs in the Store Rooms.

## All 61

| level | pos | cell | | text |
|---|---|---|---|---|
| 0 | (5,17) | 3 | | VI \| ALTAR OF \| REBIRTH |
| 0 | (8,5) | 0 | | HALL OF \| CHAMPIONS |
| 1 | (14,16) | 3 | | TO CLOSE PIT \| LEAVE A \| VALUABLE \| ON FLOOR |
| 1 | (18,27) | 0 | | THIS FOUNTAIN \| ACCEPTS ONE \| WISH. |
| 1 | (21,8) | 1 | | THIS WALL SAYS \| NOTHING |
| 1 | (28,28) | 0 | | NONE SHALL \| PASS |
| 1 | (30,2) | 3 | | STEP INSIDE \| TAKE A RIDE |
| 2 | (7,17) | 0 | | CAST YOUR \| INFLUENCE \| CAST YOUR \| MIGHT |
| 2 | (9,15) | 0 | | YOU MUST PAY \| FOR YOUR \| ENTRANCE. |
| 2 | (11,15) | 0 | | THE VAULT |
| 2 | (11,17) | 0 | | CHAMBERS OF \| THE GUARDIAN |
| 2 | (12,12) | 1 | | THE MATRIX |
| 2 | (13,18) | 1 | | CHOOSE YOUR \| DOOR \| CHOOSE YOUR \| FATE |
| 2 | (14,12) | 1 | | TIME IS OF \| THE ESSENCE |
| 2 | (16,8) | 3 | | HIT AND RUN |
| 2 | (17,13) | 2 | | ROOM OF THE \| GEM |
| 2 | (17,15) | 2 | | CREATURE \| CAVERN |
| 2 | (20,15) | 0 | | STEP RIGHT UP \| GOING DOWN... |
| 2 | (28,29) | 3 | | VI \| ALTAR OF \| REBIRTH |
| 3 | (6,4) | 0 | **hidden** | YOU WILL \| REGRET THAT. |
| 3 | (8,4) | 0 | | THIS IS MY \| PRISONER. LET \| HIM SUFFER. |
| 3 | (15,17) | 3 | **hidden** | SHORTCUT BACK |
| 3 | (22,31) | 1 | | DONT LET A \| CLOSED DOOR \| STOP YOU |
| 3 | (29,8) | 0 | | SHORTCUT |
| 3 | (30,29) | 2 | | PREPARE TO \| MEET YOUR DOOM |
| 4 | (7,27) | 1 | | STORE ROOMS |
| 4 | (13,12) | 3 | | TREASURE \| STORES |
| 5 | (7,21) | 0 | | THE RIDDLE \| ROOM |
| 5 | (8,17) | 2 | | I AM ALL \| I AM NONE |
| 5 | (8,23) | 0 | | HARD AS ROCKS \| BLUE AS SKY \| TWINKLE IN \| WOMANS EYE |
| 5 | (11,17) | 2 | | A GOLDEN \| HEAD AND TAIL \| BUT NO \| BODY |
| 5 | (11,23) | 0 | | I ARCH YET \| HAVE NO BACK |
| 5 | (14,5) | 0 | | HA HA HA |
| 5 | (17,9) | 1 | | TEST YOUR \| STRENGTH |
| 5 | (17,20) | 2 | | THE GRAVE OF \| KING FILIUS \| EXPLORER OF \| COMBINATIONS |
| 5 | (20,11) | 2 | | I HATE COWARDS |
| 5 | (20,15) | 0 | | I DONT LIKE TO \| BE IGNORED |
| 5 | (20,17) | 3 | | THE GRAVE OF \| KING MILIAS \| THE GOLDEN \| WHO EVEN |
| 5 | (20,18) | 3 | | IN DEATH \| THIRSTS FOR \| BULLION. |
| 5 | (21,13) | 3 | | IF YOU WANT TO \| STAY ALIVE YOU \| BETTER TURN \| AND RUN |
| 5 | (24,28) | 1 | | ALTAR OF VI |
| 6 | (3,3) | 1 | | CLEAN FLASKS |
| 6 | (4,0) | 2 | | SUNDRY \| SUPPLIES |
| 6 | (5,4) | 2 | | DANGER \| \| ENTER WITH \| CAUTION |
| 6 | (6,3) | 3 | | NOTES \| SCROLLS \| FORMULAS \| SPELLS |
| 6 | (10,2) | 3 | | FIRE \| ELEMENTS |
| 6 | (14,2) | 3 | | EARTH \| ELEMENTS |
| 6 | (18,2) | 3 | | AIR \| ELEMENTS |
| 6 | (22,2) | 3 | | WATER \| ELEMENTS |
| 6 | (25,23) | 1 | | THE TOMB OF \| THE FIRESTAFF |
| 6 | (27,6) | 1 | **hidden** | READING ROOM \| \| KEEP OUT |
| 8 | (7,30) | 0 | | WHEN IS ROCK \| NOT ROCK |
| 8 | (17,5) | 3 | | WHAT IS UNDER \| FOOT IS SOON \| OVERHEAD |
| 8 | (23,14) | 2 | | LIGHTER THAN \| A FEATHER |
| 9 | (2,12) | 1 | | CHOOSE A DOOR |
| 9 | (14,11) | 2 | | BEWARE MY \| TWISTED HUMOR \| THE DECEIVER \| THE SNAKE |
| 9 | (23,13) | 3 | | ZOOOOOM |
| 10 | (0,4) | 0 | | TURN BACK |
| 10 | (10,0) | 3 | | CLOCKWISE |
| 10 | (21,25) | 3 | | ENLARGE \| MY \| VIEW |
| 11 | (25,10) | 3 | | COWARDS WILL \| BE HUNTED DOWN \| AND \| KILLED |
