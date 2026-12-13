# Scrolls

Thirty-five scrolls, written in an alphabet that exists only because the engine subtracts 64
from every capital letter before printing.

## The thing

```c
typedef struct {
        THING Next;
        unsigned int TextThingIndex :10;
        unsigned int Closed         :6;
} SCROLL;

#define C030_ICON_SCROLL_SCROLL_OPEN   30
#define C031_ICON_SCROLL_SCROLL_CLOSED 31
```

Four bytes, and a one-bit idea given a six-bit field. `TextThingIndex` points at a `TEXT`
thing, which is the same structure the wall inscriptions and the floor messages use.

## Opening one

There is no read command and no scroll cursor. Putting the scroll into a champion's **action
hand** clears `Closed` and raises the panel; taking it out closes it again. Both happen in
`CHAMPION.C`, guarded by nothing more than the icon index falling between 30 and 31:

```c
/* adding an object to a slot */
if (SlotIndex == C01_SLOT_ACTION_HAND) {
        ...
        if ((IconIndex >= C030_ICON_SCROLL_SCROLL_OPEN) && (IconIndex <= C031_ICON_SCROLL_SCROLL_CLOSED)) {
                ((SCROLL*)Weapon)->Closed = FALSE;
                F296_aizz_CHAMPION_DrawChangedObjectIcons();
        }
}
```

and the mirror-image `Closed = TRUE` in the remove path. The icon follows the flag:

```c
/* F033_aaaz_OBJECT_GetIconIndex */
case C030_ICON_SCROLL_SCROLL_OPEN:
        if (((SCROLL*)Junk)->Closed) {
                L0005_i_IconIndex++;
        }
        break;
```

The panel is drawn only while the scroll is in the action hand of the champion whose inventory
is open. Every one of the 35 scrolls is stored `Closed` in the dungeon file.

## The scroll alphabet

```c
VOID F340_xxxx_INVENTORY_DrawPanel_ScrollTextLine(P703_i_Y, P704_pc_String)
{
        L1052_pc_Character = P704_pc_String;
        while (*L1052_pc_Character) {
                if ((*L1052_pc_Character >= 'A') && (*L1052_pc_Character <= 'Z')) {
                        *L1052_pc_Character++ -= 64; /* Do not use default characters in font
                                                        but rather special characters for scrolls */
                        continue;
                }
                L1052_pc_Character++;
        }
        F040_aacZ_TEXT_Print(G296_puc_Bitmap_Viewport, C112_BYTE_WIDTH_VIEWPORT,
                             162 - ((6 * strlen(P704_pc_String)) >> 1), P703_i_Y,
                             C00_COLOR_BLACK, C15_COLOR_WHITE, P704_pc_String);
}
```

It rewrites the string **in place**. Every capital letter is moved down 64 code points into the
low end of graphic 557, where a second, ornate, slanted alphabet lives at codes 1 to 26. This
is what corrected my earlier claim that those code points were unreachable.

Digits, spaces and punctuation are left alone - which is why a scroll's full stops are drawn in
the ordinary interface face while its letters are calligraphic.

From DM 1.3aFR onward (`CHANGE5_03_IMPROVEMENT`) a second rule was added: characters from `'{'`
(123) upward are moved down 96, adding a scroll apostrophe at code 27. That is why the French
graphic 557 has content where the English one is blank.

Centring is the same arithmetic as the wall inscriptions, one line at a time:
`x = 162 - (6 * length) / 2`, because the interface font advances 6 pixels per character and 162
is the middle of the panel. Vertically, `F341` counts the lines and starts at
`y = 92 - (7 * lineCount) / 2`, 7 pixels apart.

The panel itself is graphic 23 (`C023_GRAPHIC_PANEL_OPEN_SCROLL`), blitted into
`G032_s_Graphic562_Box_Panel` (x 80-223, y 52-124, 144 x 73) with **RED** as the transparent
colour.

## BUG0_47

`F341_xxxx_INVENTORY_DrawPanel_Scroll` splits the first line off before counting the rest:

```c
while (*Character && (*Character != '\n')) Character++;
*Character = '\0';       /* Mark the end of the first line */
F020_aAA5_MAIN_BlitToViewport(...);
LineCount = 1;
Character++;             /* First character of second line - even if there is no second line */
while (*Character) { ... }
```

If a scroll has a single line and no carriage return, that increment walks past the terminator
and the line counter then reads whatever follows in the 260-byte stack buffer. The comment in
the reconstruction says it plainly: a graphical glitch, and it can corrupt other memory too.

It never fires in Dungeon Master. It needs a scroll with no carriage return at all, and the
shortest scroll in the dungeon has two lines.

Line counts across all 35: 2 with two lines, 12 with three, 5 with four, 8 with five, 5 with
seven, 3 with eight.

## Where they are

| | |
|---|---|
| 14 | lying on a floor square |
| 14 | in an alcove (on a wall square) |
| 6 | inside a chest |
| **1** | **referenced by nothing at all** |

**Scroll 33** - *COWARDS WILL / BE HUNTED DOWN / AND / KILLED* - is in the `SCROLL` array, is
not on any square, is in no chest, and no thing anywhere in DUNGEON.DAT points at it. Searching
the whole file for a `THING` word naming it (all four cell values) finds only one byte-pair
match, and that one is not word-aligned. It cannot be reached in play.

Its text is not wasted, though. **`TEXT` thing 123 is used twice**: once by that orphan scroll
and once as the wall inscription on level 11 at (25,10), which says exactly the same thing. It
is the only `TEXT` thing in the game shared between two owners - and it is what makes the
arithmetic work out:

```
125 TEXT things  =  91 placed on squares  +  35 scroll texts  -  1 shared
```

Not a single `TEXT` thing in Dungeon Master is unused.

The six in chests: scroll 3 (level 1, (2,31)), scrolls 4 and 5 together (level 2, (16,13)),
scroll 11 (level 7, (5,21)), scroll 12 (level 8, (28,0)), scroll 23 (level 1, (27,29)).

## All 35

| # | text thing | where | |
|---|---|---|---|
| 0 | 33 | L0 (4,15) c1 corridor | INVOKE FUL / FOR A MAGIC / TORCH |
| 1 | 35 | L1 (19,11) c1 corridor | CASTING VI BRO / INTO A FLASK / CREATES A / SERUM FOR / CURING POISON. |
| 2 | 36 | L1 (19,11) c0 corridor | CASTING VI / INTO A FLASK / CREATES A / SERUM THAT / HEALS WOUNDS. |
| 3 | 38 | chest, L1 (2,31) | DES VEN WILL / CONJURE A / POISON SPELL. |
| 4 | 39 | chest, L2 (16,13) | SOME DOORS CAN / BE OPENED WITH / A ZO SPELL. |
| 5 | 41 | chest, L2 (16,13) | YA WILL CREATE / A STAMINA / POTION. |
| 6 | 24 | L3 (26,20) c0 corridor | YA BRO / CREATES A / MAGICAL SHIELD / POTION |
| 7 | 46 | L3 (26,20) c1 corridor | THE SPELL / OH VEN / CAST A CLOUD / OF POISON. |
| 8 | 49 | L6 (28,23) c1 corridor | FIREBALL / / FUL IR. / / FIRE SHIELD / / FUL BRO NETA. |
| 9 | 50 | L6 (28,24) c1 corridor | LIGHT / OH IR RA. / / DARKNESS / DES IR SAR. |
| 10 | 56 | L7 (15,28) c1 corridor | FOUR POTIONS / FOR BOOSTING / SKILLS / / FUL BRO KU / OH BRO ROS / YA BRO DAIN / YA BRO NETA |
| 11 | 58 | chest, L7 (5,21) | THE SPELL / YA BRO ROS / LEAVES A TRAIL / OF MAGIC / FOOTPRINTS. |
| 12 | 26 | chest, L8 (28,0) | PUT THE GEM / BACK... |
| 13 | 62 | L8 (10,23) c2 corridor | LIGHTNING BOLT / / OH KATH RA. |
| 14 | 63 | L8 (18,14) c0 corridor | THE SPELL / OH EW RA / BESTOWS MAGIC / VISION. |
| 15 | 64 | L9 (22,30) c0 corridor | SHIELD POTION / / YA BRO. / / MAGIC SHIELD / / YA IR. |
| 16 | 65 | L9 (23,6) c1 corridor | MANA POTION / / ZO BRO RA / CREATES A PURE / MANA POTION. |
| 17 | 66 | L11 (28,7) c2 corridor | INVISIBILITY / / OH EW SAR |
| 18 | 76 | L6 (6,2) c3 wall | NEITHER CHAOS / NOR ORDER IS / TRULY BALANCED |
| 19 | 80 | L6 (23,3) c1 wall | BALANCE IS THE / ULTIMATE GOOD |
| 20 | 83 | L6 (6,2) c3 wall | THE FIRESTAFF / CAN RESTORE / BALANCE OR / DESTROY IT. |
| 21 | 85 | L6 (6,2) c3 wall | THE POWER GEM / IS SEALED IN / THE MOUNTAIN / BY A STRANGE / MAGICAL FORCE. |
| 22 | 90 | L6 (28,8) c0 wall | ZOKATHRA MIGHT / CREATE A / PLASMA THAT / COULD BURN / THROUGH THE / AMALGAM / ENCASING THE / GEM. |
| 23 | 25 | chest, L1 (27,29) | DRINK THESE TO / GAIN MAGICAL / DEFENSE |
| 24 | 92 | L6 (28,8) c0 wall | I FEAR FOR THE / PEOPLE OF THE / WORLD SHOULD / THE POWER GEM / AND FIRESTAFF / GET IN THE / WRONG HANDS |
| 25 | 97 | L6 (28,8) c0 wall | I HAVE GIVEN / THE FIRESTAFF / MUCH POWER. / POWER TO DO / AND UNDO. / POWER TO BREAK / AND MEND. |
| 26 | 98 | L6 (28,8) c0 wall | THE FIRESTAFF / CAN CONTAIN A / BEING OF PURE / ALIGNMENT WITH / ITS FLUXCAGE. |
| 27 | 100 | L6 (28,8) c0 wall | ONCE FLUXCAGED / A BEING CAN BE / TRANSMUTED / BY THE POWER / OF THE STAFF / WHICH SHOULD / ALWAYS BE USED / FOR BALANCE. |
| 28 | 106 | L2 (27,27) c2 wall | THE SPELL / DES EW / WEAKENS / NONMATERIAL / BEINGS |
| 29 | 109 | L1 (6,3) c3 corridor | SMALL DETAILS / CAN HIDE GREAT / REWARDS |
| 30 | 112 | L10 (15,25) c1 wall | THE ONLY WAY / OUT IS ANOTHER / WAY IN. |
| 31 | 44 | L13 (23,4) c1 wall | ONLY THE TOUCH / OF THE PROPER / SPELL WILL / FREE THE GEM / AND ONLY THE / FIRESTAFF CAN / POSSESS IT. |
| 32 | 121 | L0 (4,18) c0 wall | NEW LIVES / FOR / OLD BONES |
| **33** | **123** | **not referenced anywhere** | COWARDS WILL / BE HUNTED DOWN / AND / KILLED |
| 34 | 124 | L6 (25,20) c1 wall | THE KEYS TO / PASSAGE LIE / HIDDEN DEEP. |

Level 6 holds fourteen of them - the whole run of lore scrolls about the Firestaff and the
Power Gem, most of them stacked in two alcoves at (6,2) and (28,8).
