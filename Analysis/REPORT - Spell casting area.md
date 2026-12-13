# The spell casting area (DM v1.2 English)

## Where it sits

The right-hand column is three boxes out of graphic 562, and each one is exactly the size
of the graphic that fills it:

| box | coordinates | size | graphic |
|---|---|---|---|
| `G000_s_Graphic562_Box_SpellArea` | 224-319, 42-74 | 96 x 33 | 9 `MENU_SPELL_AREA_BACKGROUND` |
| `G001_s_Graphic562_Box_ActionArea` | 224-319, 77-121 | 96 x 45 | 10 `MENU_ACTION_AREA` |
| `G002_s_Graphic562_Box_MovementArrows` | 224-319, 124-168 | 96 x 45 | 13 `MOVEMENT_ARROWS` |

Inside the spell area there are three horizontal bands:

- **y 42-49** the caster buttons
- **y 51-61** the six currently available runes
- **y 63-73** the runes typed so far, plus the backspace arrow

`F394_ozzz_MENUS_SetMagicCasterAndDrawSpellArea` blits graphic 9 only when the spell area
was previously closed. The source notes that its top line is immediately overwritten by
the caster buttons, and that the arrows drawn there can be glimpsed by hammering Escape
to unfreeze the game repeatedly.

## The runes are font characters

There is no rune bitmap anywhere in `GRAPHICS.DAT`. `F397_xxxx_MENUS_DrawAvailableSymbols`
builds each rune as a one-character string:

```c
character = 96 + 6 * SymbolStep;
for (i = 0; i < 6; i++) { s[0] = character++; PrintToLogicalScreen(x += 14, 58, CYAN, BLACK, s); }
```

So the 24 runes are code points **96 to 119** of graphic 557 — the same symbol region that
escape 29 reaches through `G256` and that `INVNTORY.C` uses for potion power. Champion
symbols are drawn the same way, `x += 9` from 232 at y 70, four slots.

`Champion->Symbols` is a plain C string of those character codes, which is why
`F409_xxxx_MENUS_GetSpellFromSymbols` can pack it into a long with shifts and compare it
against the table in one instruction.

## The 24 runes and what they cost

`G485_aauc_Graphic560_SymbolBaseManaCost[4][6]`:

| step | group | runes and base cost |
|---|---|---|
| 0 | Power | LO 1, UM 2, ON 3, EE 4, PAL 5, MON 6 |
| 1 | Elemental Influence | YA 2, VI 3, OH 4, FUL 5, DES 6, ZO 7 |
| 2 | Form | VEN 4, EW 5, KATH 6, IR 7, BRO 7, GOR 9 |
| 3 | Class / Alignment | KU 2, ROS 2, DAIN 3, NETA 4, RA 6, SAR 7 |

`G486_auc_Graphic560_SymbolManaCostMultiplier` is `{8, 12, 16, 20, 24, 28}`, applied as

```c
cost = G485[step][rune];
if (step) cost = (cost * G486[Symbols[0] - 96]) >> 3;
```

so the power rune scales everything after it by 1, 1.5, 2, 2.5, 3 or 3.5.

Two things fall out of `F399_xxxx_MENUS_AddChampionSymbol`:

- Mana is spent **the moment a rune is clicked**, not when the spell is cast. A half-typed
  spell has already cost mana.
- If the champion cannot afford the rune, the click is silently ignored — no message, no
  partial state.

And `F400_xxxx_MENUS_DeleteChampionSymbol` steps `SymbolStep` back and clears the symbol
but **never refunds**. Backspacing out of a spell throws the mana away.

## The 25 spells

`G487_as_Graphic560_Spells[25]`. The runes are packed into one long, most significant byte
first; the top byte is zero for every real spell, and `F409` therefore compares only the
low three bytes — the source notes the power-rune comparison path is never used.

| runes | codes | skill | level | effect |
|---|---|---|---|---|
| YA | 102 | Heal | 2 | potion, stamina |
| VI | 103 | Heal | 1 | potion, healing |
| YA BRO | 102 112 | Defend | 2 | potion, shield |
| VI BRO | 103 112 | Heal | 1 | potion, antidote |
| ZO VEN | 107 108 | Water | 2 | potion, Ven (poison) |
| ZO BRO RA | 107 112 118 | Priest | 3 | potion, mana |
| FUL BRO KU | 105 112 114 | Heal | 4 | potion, dexterity |
| OH BRO ROS | 104 112 115 | Heal | 4 | potion, vitality |
| YA BRO DAIN | 102 112 116 | Heal | 4 | potion, strength |
| YA BRO NETA | 102 112 117 | Heal | 4 | potion, wisdom |
| ZO | 107 | Air | 1 | projectile, open door |
| DES EW | 106 109 | Earth | 1 | projectile, harm non-material |
| DES VEN | 106 108 | Water | 1 | projectile, poison bolt |
| OH VEN | 104 108 | Water | 3 | projectile, poison cloud |
| FUL IR | 105 111 | Fire | 3 | projectile, fireball |
| OH KATH RA | 104 110 118 | Air | 4 | projectile, lightning bolt |
| FUL | 105 | Fire | 1 | other, magic torch |
| YA IR | 102 111 | Defend | 2 | other, party shield |
| FUL BRO NETA | 105 112 117 | Defend | 4 | other, fire shield |
| OH IR RA | 104 111 118 | Air | 4 | other, light |
| DES IR SAR | 106 111 119 | Defend | 1 | other, darkness |
| OH EW RA | 104 109 118 | Earth | 3 | other, thieves eye |
| OH EW SAR | 104 109 119 | Air | 3 | other, invisibility |
| YA BRO ROS | 102 112 115 | Earth | 1 | other, footprints |
| ZO KATH RA | 107 110 118 | Wizard | 0 | other, zokathra |

**GOR, code 113, appears in no spell at all.** It is drawn, it costs 9 mana — the most
expensive rune in the game — and there is nothing to spend it on.

`SkillIndex` is a *hidden* skill, not a class: potions train Heal, shields train Defend,
and the wizard spells are spread across Fire, Air, Earth and Water.
`F410_xxxx_MENUS_PrintSpellFailureMessage` folds it back to a base class with
`(skill - 4) / 4` when it needs one for a message.

### How the rune names were pinned down

Every non-power rune name above is forced by the data plus the dungeon's own scrolls.
ZO KATH RA is the only spell the game itself names, and eight scroll texts fix the rest:

| scroll | line | fixes |
|---|---|---|
| 38 | DES VEN WILL CONJURE A POISON SPELL | 106 DES, 108 VEN |
| 46 | THE SPELL OH VEN CAST A CLOUD OF POISON | 104 OH |
| 106 | THE SPELL DES EW WEAKENS NONMATERIAL BEINGS | 109 EW |
| 49 | FIREBALL FUL IR | 105 FUL, 111 IR |
| 50 | LIGHT OH IR RA / DARKNESS DES IR SAR | 118 RA, 119 SAR |
| 58 | THE SPELL YA BRO ROS LEAVES A TRAIL OF MAGIC FOOTPRINTS | 102 YA, 112 BRO, 115 ROS |
| 49 | FIRE SHIELD FUL BRO NETA | 117 NETA |
| 65 | MANA POTION ZO BRO RA | 107 ZO |

110 KATH follows from ZO KATH RA, 103 VI from scrolls 35/36, and 114 KU and 116 DAIN from
the remaining potion slots. The **power** row is the exception: no spell definition
contains a power rune, so LO / UM / ON / EE / PAL / MON come from the manual. The data
confirms only the ordering, through the 1-2-3-4-5-6 base costs.

## Two small pieces of engineering

**The caster buttons are an XOR, not a bitmap.** `G504_s_Graphic560_Box_SpellAreaControls`
(233-319, 42-49) is filled black, then `F006_aamz_MAIN_HighlightScreenBox` walks each tab
doing `not.w` on **bitplane 2 only** — every pixel becomes `colour ^ 4`. On black that is
cyan. The selected champion's tab is 45 pixels wide and carries the name; the others are
12-pixel stubs, and a dead champion gets no tab at all. The name is printed by passing the
`CHAMPION*` straight to `TEXT_PrintToLogicalScreen`, because `Name` is the first field of
the struct — the struct is its own string.

| caster | wide tab | name at | stubs |
|---|---|---|---|
| 0 | 233-277 | 235 | 280-291, 294-305, 308-319 |
| 1 | 247-291 | 249 | 233-244, 294-305, 308-319 |
| 2 | 261-305 | 263 | 233-244, 247-258, 308-319 |
| 3 | 275-319 | 277 | 233-244, 247-258, 261-272 |

**The two symbol lines go through a scratch bitmap.**
`C011_GRAPHIC_MENU_SPELL_AREA_LINES` is 96 x 36 — three 96 x 12 strips loaded whole into
`G516_aaui_Bitmap_SpellAreaLines[3]`. Strip 0 is the champion-name line and, per DEFS.H,
is never drawn. To refresh a line the engine copies the strip into
`G515_aui_Bitmap_SpellAreaLine`, prints the runes into it at byte width 48, and copies
rows **1 to 11** — not 0, not 11 — to the screen one row at a time:

```
screen + 8112   = 50 * 160 + 112   ->  x 224, y 50, first copy lands on y 51
screen + 10032  = 62 * 160 + 112   ->  x 224, y 62, first copy lands on y 63
```

Both offsets are literals in the source with the coordinates spelled out in a comment.
Adding or deleting a single rune skips all of that and prints straight to the screen —
`F397` at y 58, `F398` at y 70 — which lands in the same place, because printing at y 8
of a strip whose row 1 sits on y 51 gives 51 + 7 = 58.

## Graphic 560's layout

Like graphic 562, graphic 560 is a globals blob laid out in **reverse declaration order**:
`offset(G) = the total size of everything declared after it`. Summing `G485` through
`G504` gives 1256 bytes, which is exactly `unp[560]`, and
`G504_s_Graphic560_Box_SpellAreaControls` then reads (233, 319, 42, 49) — matching the
hard-coded tab coordinates in `F393`. Second confirmation of the rule found for graphic
562.

## Outputs

- `spell_area.png` — the rebuilt column, the caster buttons, all 24 runes with costs, the
  full spell table, the strip mechanism (`render_spell_area.py`)
