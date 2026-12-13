# The champion status boxes (DM v1.2 English)

Four boxes across the top 29 scanlines of the screen. Unlike the inventory, none of this
goes through the viewport bitmap — every pixel is written straight to
`G348_pl_Bitmap_LogicalScreenBase` at byte width 160.

## Geometry

Box `i` covers `x = i * 69` to `i * 69 + 66`, `y = 0` to `28`
(`C69_CHAMPION_STATUS_BOX_SPACING`). Four boxes end at x = 277; the remaining 42 columns
hold the party-position icons.

| element | position | source |
|---|---|---|
| box fill | x0 … x0+66, y 0-28 | `C12_COLOR_DARKEST_GRAY` |
| name strip | x0 … x0+42, y 0-6 | `C01_COLOR_DARK_GRAY` fill |
| name | x0+1, y 5 | GOLD if leader, else LIGHTEST_GRAY |
| ready hand | x0+4, y 10 | slot box `2i` |
| action hand | x0+24, y 10 | slot box `2i + 1` |
| health bar | x0+46, y 2-26 | 4 px wide |
| stamina bar | x0+53, y 2-26 | |
| mana bar | x0+60, y 2-26 | |
| portrait (inventory open) | x0+7, y 0-28 | 32 x 29 |

The hand slot boxes are entries 0-7 of the **same** `G030_as_Graphic562_SlotBoxes` table
the inventory uses. `F291_xxxx_CHAMPION_DrawSlot` picks `slotBoxIndex = (championIndex << 1)
+ slotIndex` here and `8 + slotIndex` for the open inventory, and switches destination
bitmap and byte width on the same boolean. Only slots 0 and 1 are ever drawn in a status
box; the routine returns early for anything above the action hand.

## The bar graphs are not blitted

`F287_xxxx_CHAMPION_DrawBarGraphs` writes the three bars directly into video memory with
AND and OR, one 16-bit word per bitplane per scanline. There is no source bitmap, no
clipping and no blit call. Because the twelve bars are always in the same twelve places,
the spans are precomputed as masks in graphic 562:

| champion | bar | `G056` offset | mask 1 | mask 2 | x |
|---|---|---|---|---|---|
| 0 | health | 16 | `0003` | `C000` | 46-49 |
| 0 | stamina | 24 | `0780` | `0000` | 53-56 |
| 0 | mana | 24 | `000F` | `0000` | 60-63 |
| 1 | health | 56 | `1E00` | `0000` | 115-118 |
| 1 | stamina | 56 | `003C` | `0000` | 122-125 |
| 1 | mana | 64 | `7800` | `0000` | 129-132 |
| 2 | health | 88 | `00F0` | `0000` | 184-187 |
| 2 | stamina | 88 | `0001` | `E000` | 191-194 |
| 2 | mana | 96 | `03C0` | `0000` | 198-201 |
| 3 | health | 120 | `0007` | `8000` | 253-256 |
| 3 | stamina | 128 | `0F00` | `0000` | 260-263 |
| 3 | mana | 128 | `001E` | `0000` | 267-270 |

Two masks per bar because a 4-pixel bar can straddle a 16-pixel word boundary. Exactly
two of the twelve do — champion 0's health bar and champion 2's stamina bar. For the
other ten the second mask is zero, so the second AND/OR pair is a harmless no-op rather
than a special case in the loop.

The inner loop, per scanline:

```
D1 = 24                       index of the line being drawn, counting down
if height > D1:               inside the bar
    four OR / AND pairs       one per bitplane, chosen by the champion's colour bits
else:                         background
    AND plane 0, AND plane 1  clear
    OR  plane 2, OR  plane 3  set   ->  0b1100 = colour 12, DARKEST_GRAY
address += 160                next scanline
```

The colour is never looked up per pixel. The four bits of
`G046_auc_Graphic562_ChampionColor` — `{7, 11, 8, 14}`, light green / yellow / red / blue —
are unrolled into two longs before the loop, and each bitplane is set or cleared by a
branch on one of them.

Base address is `screen + 320`, i.e. scanline 2, and the loop runs 25 lines, so the bars
occupy y = 2 to 26. Height is

```c
height = ((current << 10) * 25) / maximum;
if (height & 0x3FF) height = (height >> 10) + 1; else height >>= 10;
```

— rounded **up** whenever anything survives in the low ten bits, so a single point of
damage always moves the bar. Mana is clamped to 25 when current exceeds maximum; health
and stamina are not, because they cannot.

## The portrait swap

`F292_arzz_CHAMPION_DrawState` does something different for the champion whose inventory
is open:

```c
if (IsInventoryChampion) {
        F354_szzz_INVENTORY_DrawStatusBoxPortrait(championIndex);
        SET(attributes, MASK0x0100_STATISTICS);
} else {
        SET(attributes, NAME_TITLE | STATISTICS | WOUNDS | ACTION_HAND);
}
```

The portrait goes at `x = index * 69 + 7`, 32 x 29 — the source comments call the 7 a
"7 pixels left margin in the status box". Name, hands and wounds are deliberately *not*
redrawn: they are already visible in the inventory panel, so repeating them in the status
box would be wasted work. Only the bar graphs keep updating.

## The 24 portraits — graphic 26

256 x 87, eight columns of 32 x 29, addressed with

```c
M27_PORTRAIT_X(i) = ((i) & 0x0007) << 5
M28_PORTRAIT_Y(i) = ((i) >> 3) * 29
```

When a champion joins the party, `F280_agzz_CHAMPION_AddCandidateChampionToParty` blits
their 32 x 29 out of graphic 26 into a per-champion `Portrait` buffer, and that buffer is
all the status box ever draws from afterwards.

The index is **not** the champion's position in the dungeon text. Each of the 24 mirrors
on level 0 carries a type-127 sensor whose data field is the portrait index; the champion
record is the TEXT thing on the adjacent square. Matching the two gives:

| # | champion | # | champion | # | champion |
|---|---|---|---|---|---|
| 0 | ELIJA, LION OF YAITOPYA | 8 | MOPHUS, THE HEALER | 16 | STAMM, BLADECASTER |
| 1 | HALK, THE BARBARIAN | 9 | LEIF, THE VALIANT | 17 | LEYLA, SHADOWSEEK |
| 2 | SYRA, CHILD OF NATURE | 10 | WU TSE, SON OF HEAVEN | 18 | TIGGY, TAMAL |
| 3 | HISSSSA, LIZAR OF MAKAN | 11 | ALEX ANDER | 19 | SONJA, SHE DEVIL |
| 4 | ZED, DUKE OF BANVILLE | 12 | LINFLAS | 20 | NABI, THE PROPHET |
| 5 | CHANI, SAYYADINA SIHAYA | 13 | AZIZI JOHARI | 21 | GOTHMOG |
| 6 | HAWK, THE FEARLESS | 14 | IAIDO, RUYITO CHIBURI | 22 | WUUF, THE BIKA |
| 7 | BORIS, WIZARD OF BALDOR | 15 | GANDO THURFOOT | 23 | DAROOU |

## The party-position icons, and a transparency trick

`G054_ai_Graphic562_Box_ChampionIcons` holds four 19 x 14 boxes at (281,0), (301,0),
(301,15), (281,15) — the same 2 x 2 as the party formation. Which box a champion gets is
`M26_CHAMPION_ICON_INDEX(Cell, partyDirection)`, i.e. their view cell; which of the four
cells of graphic 28 is drawn there is `M26(Champion->Direction, partyDirection)`.

Graphic 28 is 80 x 14, four 19-pixel figures seen from above, one per facing. The
interesting part is that **the figure itself is painted in `C12_COLOR_DARKEST_GRAY`** —
the colour the blit treats as transparent. The box is filled with the champion's colour
first, so the body is the hole the colour shows through; only the head, the hand and the
weapon are real pixels. One 80 x 14 bitmap yields four differently coloured figures with
no palette work at all.

`Cell` and `Direction` both rotate by the same delta when the party turns
(`F284_czzz_CHAMPION_SetPartyDirection`), so `M26` cancels the rotation out and both stay
put — all four icons normally show cell 0 of graphic 28, facing forward. A turned figure
only appears after `MENUS.C:387` swings a champion round to face
`DirectionMaximumDamageReceived`, which is what makes one of the little figures spin when
something attacks from behind.

## Borders and death

Three overlays, all 80 x 29, blitted into the 67 x 29 box with `C10_COLOR_FLESH`
transparent so only the frame lands:

| graphic | condition |
|---|---|
| `C037_GRAPHIC_BORDER_PARTY_SHIELD` | `Party.ShieldDefense > 0` or the champion's own |
| `C038_GRAPHIC_BORDER_PARTY_FIRESHIELD` | `Party.FireShieldDefense > 0` |
| `C039_GRAPHIC_BORDER_PARTY_SPELLSHIELD` | `Party.SpellShieldDefense > 0` |

They are collected into a three-entry array in that order and then drawn **back to
front**, so with all three up the plain shield ends up outermost and the fire shield
innermost.

A dead champion short-circuits everything: `C008_GRAPHIC_STATUS_BOX_DEAD_CHAMPION` is
blitted over the box with no transparency, the name is reprinted on top in LIGHTEST_GRAY
on DARK_GRAY, the action icon is blanked, and control jumps straight to the exit label.
That is why a dead champion's box keeps the name but loses the bars, the hands and the
borders. (`C007_GRAPHIC_STATUS_BOX`, the living version, is never used.)

## What actually gets redrawn

`F292_arzz_CHAMPION_DrawState` is the only entry point and returns immediately unless one
of nine bits is set on `Champion.Attributes`:

```
0x0080 NAME_TITLE   0x0100 STATISTICS   0x0200 LOAD   0x0400 ICON   0x0800 PANEL
0x1000 STATUS_BOX   0x2000 WOUNDS       0x4000 VIEWPORT           0x8000 ACTION_HAND
```

`STATUS_BOX` is the expensive one: it refills the box, redraws the borders, and then sets
`NAME_TITLE | STATISTICS | WOUNDS | ACTION_HAND` so all four run in the same pass. Every
branch that touches the viewport bitmap sets `VIEWPORT`, and the single
`DUNGEONVIEW_DrawViewport` at the end is conditional on it. All nine bits are cleared on
the way out.

## Outputs

- `champion_status_boxes.png` — the party bar in four states, the annotated box, the bar
  masks, the 24 portraits, the icon trick (`render_status_boxes.py`)
