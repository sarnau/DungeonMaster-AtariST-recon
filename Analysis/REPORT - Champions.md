# Dungeon Master — the twenty-four champions

![champions](champions.png)

Data extracted from `DM v1.2 English/files/DUNGEON.DAT` and `GRAPHICS.DAT`; code references are to
the ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_champions.py](render_champions.py) · extractor: [champ_data.py](champ_data.py) ·
tabular dump: [champions.csv](champions.csv).

## What a champion is made of

A champion is not a record in a table. It is three unrelated pieces of dungeon data that only meet
when you click on a mirror:

| piece | where it lives |
|---|---|
| the picture | a 32×29 rectangle inside graphic 26, `GRAPHIC_CHAMPION_PORTRAITS`, 256×87 |
| the mirror | a `SENSOR` of type 127 on a wall square of level 0, carrying the champion index in its `Data` field |
| the character sheet | an invisible `TEXT` thing on the floor square in front of that wall, 55 to 70 characters long |

Nothing links them except position. The sensor names a portrait index; the parser takes whichever
`TEXT` thing it finds first on the square the party is standing on. Swap two texts and you swap two
champions' statistics while the faces stay where they are.

## The portrait

```c
#define M27_PORTRAIT_X(index) (((index) & 0x0007) << 5)
#define M28_PORTRAIT_Y(index) (((index) >> 3) * 29)
```

Graphic 26 is 256×87 — eight columns of 32 by three rows of 29. That is exactly 24 slots with no
spare, so the roster size is baked into the bitmap's dimensions.

There are only four places the pictures are ever used:

1. **On the wall.** `F172_awzz_DUNGEON_SetSquareAspect` walks the wall square's thing list; every
   `SENSOR` contributes its `OrnamentOrdinal` to the square aspect, and a type-127 sensor
   additionally sets `G289_i_DungeonView_ChampionPortraitOrdinal = M00_INDEX_TO_ORDINAL(M40_DATA(sensor))`.
   `F107` then draws the wall ornament and, only for `C12_VIEW_WALL_D1C_FRONT`:

   ```c
   if ((P117_i_ViewWallIndex == C12_VIEW_WALL_D1C_FRONT) && G289_i_DungeonView_ChampionPortraitOrdinal--) {
           F132_xzzz_VIDEO_Blit(GRAPHIC_CHAMPION_PORTRAITS, G296_puc_Bitmap_Viewport,
                                &G109_s_Graphic558_Box_ChampionPortraitOnWall,
                                (G289 & 0x0007) << 5, (G289 >> 3) * 29,
                                C128_BYTE_WIDTH, C112_BYTE_WIDTH_VIEWPORT, C01_COLOR_DARK_GRAY);
   }
   ```

   `G109_s_Graphic558_Box_ChampionPortraitOnWall` is the very last `BOX_BYTE` in graphic 558, at
   offset 4700 of 4720: X 96–127, Y 35–63. The transparency colour is 1, dark grey — which is
   exactly the colour of the backing plate the portrait sheet is drawn on, so the plate drops out and
   the champion appears to be standing inside the mirror glass. The mirror itself is wall ornament
   43, ordinal 10 in map 0's ornament list.

2. **Into the `CHAMPION` struct.** `F280` copies the same rectangle into `Champion->Portrait` (464
   bytes, inline in the struct on the Atari ST) with `CM1_COLOR_NO_TRANSPARENCY` — grey plate and
   all, because the status box wants an opaque picture.

3. **The status box.** `F354_szzz_INVENTORY_DrawStatusBoxPortrait` blits the stored copy to
   `x = championIndex * 69 + 7`, again opaque.

4. **The endgame.** `STARTND2.C:1571` draws the stored copy into
   `G016_s_Graphic562_Box_Endgame_ChampionPortrait` — this time with colour 1 transparent again, so
   the survivors sit on the parchment rather than on a grey square.

### Two bugs on the wall

- **BUG0_05** — the portrait ordinal comes from the square *aspect*, which knows nothing about which
  side of the wall you are looking at. A champion portrait is therefore visible from all four sides of
  its wall square, and it is blitted *after* the ornament, so it paints over any other ornament on
  that wall.
- **BUG0_75** — `G289_i_DungeonView_ChampionPortraitOrdinal` is only reset when a wall square is
  processed. Walk through open space where no wall is in view and the last portrait stays armed, so
  it reappears on the next wall you see; the post-decrement can also run the ordinal negative.

## The character sheet

`F280_agzz_CHAMPION_AddCandidateChampionToParty` decodes the `TEXT` thing with
`C2_TEXT_TYPE_SCROLL | MASK0x8000_DECODE_EVEN_IF_INVISIBLE` into a 78-byte local buffer and then
walks it field by field. ELIJA's record, verbatim:

```
ELIJA\nLION OF YAITOPYA\n\nM\nAADMACEEAABG\nDCCKCICKCEDFCI\nBBCAAAAACBECAAAA
```

| field | encoding |
|---|---|
| `ELIJA` | name — copied until `\n` into `Name[8]` |
| `LION OF YAITOPYA` | title — copied until the **second** `\n` into `Title[20]`; a champion with no title is simply an empty line |
| `M` | `'M'` sets `MASK0x0010_MALE`; any other character means female |
| `AADM ACEE AABG` | health, stamina, mana — four nibbles each |
| `DC CK CI CK CE DF CI` | luck, strength, dexterity, wisdom, vitality, anti-magic, anti-fire — two nibbles each |
| `BBCAAAAACBECAAAA` | the sixteen hidden skills, one character each |

`F279_xxxx_CHAMPION_GetDecodedValue` reads *n* characters as base-16 digits with `digit = c - 'A'`,
so only `A`..`P` ever appear in these strings. `AADM` = 0,0,3,12 = 0x003C = 60 health;
`DC` = 3,2 = 0x32 = 50 luck.

A skill character of `A` (0) means no experience at all. Anything else gives `125 << (c - 'A')`, so
the four values that actually occur in the game's records — `B` through `E` — are worth 250, 500,
1000 and 2000 experience. After the sixteen characters are read, a second pass sets each base skill's
experience to the sum of its four hidden skills.

Two incidental limits fall straight out of the format: `Name[8]` holds seven characters plus a
terminator, and the rename keyboard in `F281` jumps to the title field after the seventh character —
and HISSSSA, the longest name in the Hall, is exactly seven letters.

### Experience to level

```c
level = 1;
while (experience >= 500) { experience >>= 1; level++; }
```

For a *hidden* skill the base skill's experience is added first and the sum halved, so a hidden skill
can never run far ahead of its class. Levels 2–15 are named NEOPHYTE, NOVICE, APPRENTICE, JOURNEYMAN,
CRAFTSMAN, ARTISAN, ADEPT, EXPERT and then six MASTER ranks whose prefixes are the characters
`` ` `` `a` `b` `c` `d` `e` — the same glyphs as the six power runes of the spell system, so they read LO, UM, ON, EE, PAL and MON MASTER — and finally
ARCHMASTER.

## Joining and leaving

`F280` refuses unless the leader's hand is empty and the party has fewer than four members. It then
clears the whole `CHAMPION` record, blits the portrait, sets two bytes nobody ever reads
(`Useless1 = 1`, `Useless2 = 2`, BUG0_00), picks the first free view cell starting at FRONT LEFT,
sets `Food` and `Water` to `1500 + random(256)`, parses the text, and finally sets
`G299_ui_CandidateChampionOrdinal` — which freezes the rest of the interface until you choose.

`F282_xzzz_CHAMPION_ProcessCommands160To162_ClickInResurrectReincarnatePanel` handles the choice:

- **Cancel** removes the candidate again. Neither the sensor nor the equipment has been touched, so the
  mirror still works.
- **Resurrect** and **Reincarnate** both first empty the candidate's 30 slots onto the *mirror* square
  (party position stepped once in the party direction) and then disable the first `SENSOR` they find
  there — which is the type-127 sensor itself. That is why a used mirror goes blank and can never be
  used twice, and why the starting equipment is stored on the wall square rather than the floor.
- **Reincarnate** additionally calls `F281` for a new name and title, wipes all twenty `SKILL` records
  to zero, and adds +1 to a random statistic twelve times. In Dungeon Master health, stamina, mana and
  the statistics themselves are otherwise untouched; the halving of the vitals and the 1/8th statistic
  penalty are a Chaos Strikes Back change (`CHANGE7_24_IMPROVEMENT`).
- **BUG0_33** — the previously acting champion's highlighted action hand is not cleared before the
  candidate's inventory opens.

`F280` also sets every statistic's minimum to 30 and then puts luck's back to 10, so luck is the one
statistic a champion is allowed to lose badly.

## The `CHAMPION` struct

800 bytes on the Atari ST, and 464 of them are the portrait. The compiler inserts one padding byte
after `unsigned char Statistics[7][3];`; x86 compilers do not, which is why the same structure is 799
bytes there. `Statistics` is indexed `[statistic][maximum, current, minimum]`. The 44 unreferenced
bytes at the end hold the portrait pointer on ports where the bitmap is not inline, and in Chaos
Strikes Back 3.x they carry the four magic-map spell counters.

## The roster

| # | name | title | sex | mirror | HP | ST | MA | luck | str | dex | wis | vit | a-mag | a-fir | Fi | Ni | Pr | Wi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | ELIJA | LION OF YAITOPYA | M | (8,7) c1 | 60 | 580 | 22 | 50 | 42 | 40 | 42 | 36 | 53 | 40 | 3 | 1 | 4 | 1 |
| 1 | HALK | THE BARBARIAN | M | (7,8) c2 | 90 | 750 | 0 | 40 | 55 | 43 | 30 | 46 | 38 | 48 | 5 | 1 | 1 | 1 |
| 2 | SYRA | CHILD OF NATURE | F | (9,10) c0 | 53 | 720 | 15 | 55 | 38 | 35 | 43 | 45 | 42 | 40 | 1 | 1 | 3 | 4 |
| 3 | HISSSSA | LIZAR OF MAKAN | M | (16,15) c0 | 80 | 610 | 5 | 40 | 58 | 48 | 35 | 35 | 43 | 55 | 4 | 3 | 1 | 1 |
| 4 | ZED | DUKE OF BANVILLE | M | (10,6) c0 | 60 | 600 | 10 | 58 | 40 | 40 | 40 | 50 | 40 | 40 | 3 | 3 | 3 | 3 |
| 5 | CHANI | SAYYADINA SIHAYA | F | (14,2) c2 | 47 | 670 | 17 | 57 | 37 | 47 | 57 | 37 | 47 | 37 | 3 | 1 | 1 | 4 |
| 6 | HAWK | THE FEARLESS | M | (16,4) c3 | 70 | 850 | 10 | 40 | 45 | 35 | 38 | 55 | 35 | 35 | 3 | 1 | 4 | 1 |
| 7 | BORIS | WIZARD OF BALDOR | M | (14,7) c0 | 35 | 650 | 28 | 25 | 35 | 45 | 55 | 40 | 45 | 40 | 1 | 3 | 1 | 4 |
| 8 | MOPHUS | THE HEALER | M | (14,14) c3 | 55 | 550 | 19 | 40 | 42 | 35 | 40 | 48 | 40 | 45 | 1 | 1 | 5 | 1 |
| 9 | LEIF | THE VALIANT | M | (8,14) c2 | 75 | 700 | 7 | 35 | 46 | 40 | 39 | 50 | 45 | 45 | 4 | 1 | 3 | 1 |
| 10 | WU TSE | SON OF HEAVEN | F | (7,14) c0 | 45 | 470 | 20 | 40 | 38 | 35 | 53 | 45 | 47 | 40 | 1 | 3 | 4 | 1 |
| 11 | ALEX | ANDER | M | (16,7) c2 | 50 | 570 | 13 | 47 | 44 | 55 | 45 | 40 | 35 | 40 | 1 | 4 | 1 | 3 |
| 12 | LINFLAS | — | M | (12,8) c2 | 65 | 500 | 12 | 45 | 45 | 45 | 47 | 35 | 50 | 35 | 4 | 1 | 1 | 3 |
| 13 | AZIZI | JOHARI | F | (7,17) c0 | 61 | 770 | 7 | 47 | 47 | 48 | 42 | 45 | 30 | 35 | 3 | 4 | 1 | 1 |
| 14 | IAIDO | RUYITO CHIBURI | M | (10,3) c2 | 48 | 650 | 11 | 40 | 43 | 55 | 40 | 35 | 45 | 50 | 4 | 1 | 3 | 1 |
| 15 | GANDO | THURFOOT | M | (11,11) c0 | 39 | 630 | 26 | 50 | 39 | 45 | 47 | 33 | 48 | 43 | 1 | 4 | 1 | 3 |
| 16 | STAMM | BLADECASTER | M | (11,16) c0 | 75 | 800 | 0 | 35 | 52 | 43 | 35 | 50 | 35 | 55 | 5 | 1 | 1 | 1 |
| 17 | LEYLA | SHADOWSEEK | F | (13,11) c2 | 48 | 600 | 3 | 50 | 40 | 53 | 45 | 47 | 45 | 35 | 1 | 5 | 1 | 1 |
| 18 | TIGGY | TAMAL | F | (10,13) c3 | 25 | 450 | 35 | 45 | 30 | 45 | 50 | 35 | 59 | 40 | 1 | 3 | 1 | 4 |
| 19 | SONJA | SHE DEVIL | F | (15,12) c3 | 65 | 700 | 2 | 40 | 54 | 45 | 39 | 49 | 40 | 40 | 5 | 1 | 1 | 1 |
| 20 | NABI | THE PROPHET | M | (17,10) c0 | 55 | 650 | 13 | 40 | 41 | 36 | 45 | 45 | 55 | 55 | 1 | 1 | 4 | 3 |
| 21 | GOTHMOG | — | M | (16,16) c2 | 60 | 550 | 18 | 30 | 40 | 35 | 48 | 34 | 50 | 59 | 1 | 1 | 1 | 5 |
| 22 | WUUF | THE BIKA | F | (11,13) c1 | 40 | 500 | 30 | 60 | 33 | 57 | 45 | 40 | 35 | 40 | 1 | 4 | 3 | 1 |
| 23 | DAROOU | — | M | (5,13) c1 | 100 | 650 | 6 | 35 | 50 | 30 | 35 | 45 | 30 | 45 | 4 | 1 | 1 | 2 |

### Hidden skills as stored (`0` = none, `n` = `125 << n` experience)

| # | name | swing | thrust | club | parry | steal | fight | throw | shoot | identify | heal | influence | defend | fire | air | earth | water |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | ELIJA | 1 | 1 | 2 | · | · | · | · | · | 2 | 1 | 4 | 2 | · | · | · | · |
| 1 | HALK | 4 | · | 4 | · | · | · | · | · | · | · | · | · | · | · | · | · |
| 2 | SYRA | · | · | · | · | · | · | · | · | · | 3 | 1 | 1 | · | 2 | 3 | 3 |
| 3 | HISSSSA | 4 | 3 | · | · | · | 3 | 1 | · | · | · | · | · | · | · | · | · |
| 4 | ZED | 2 | 1 | 1 | 2 | 2 | 1 | 2 | 1 | 1 | 2 | 1 | 1 | 1 | 2 | 1 | 1 |
| 5 | CHANI | 1 | 3 | · | 2 | · | · | · | · | · | · | · | · | 3 | 2 | 3 | 1 |
| 6 | HAWK | 2 | · | · | 2 | · | · | · | · | · | 3 | · | 3 | · | · | · | · |
| 7 | BORIS | · | · | · | · | 3 | 2 | 1 | · | · | · | · | · | 2 | 3 | 3 | 3 |
| 8 | MOPHUS | · | · | · | · | · | · | · | · | 2 | 4 | 3 | 2 | · | · | · | · |
| 9 | LEIF | 3 | 2 | 2 | · | · | · | · | · | · | 2 | 1 | 1 | · | · | · | · |
| 10 | WU TSE | · | · | · | · | 1 | 2 | · | 3 | 2 | 1 | 4 | 3 | · | · | · | · |
| 11 | ALEX | · | · | · | · | 3 | 2 | 3 | 2 | · | · | · | · | 2 | 2 | 1 | 2 |
| 12 | LINFLAS | · | 1 | 2 | 4 | · | · | 1 | · | · | 1 | · | · | · | 1 | 2 | 2 |
| 13 | AZIZI | 2 | 1 | 3 | · | 2 | 2 | 3 | 3 | · | · | · | · | · | · | · | · |
| 14 | IAIDO | 2 | 3 | · | 2 | · | · | · | · | 1 | 1 | 1 | 2 | · | · | · | · |
| 15 | GANDO | · | · | · | · | 3 | · | 2 | 3 | · | · | · | · | 1 | 2 | 1 | 2 |
| 16 | STAMM | 3 | 4 | 2 | 2 | · | · | · | · | · | · | · | · | · | · | · | · |
| 17 | LEYLA | · | · | · | · | 3 | 3 | 3 | 4 | · | · | · | · | · | · | · | · |
| 18 | TIGGY | · | · | · | · | 1 | 3 | 1 | 1 | 1 | · | · | · | 2 | 3 | 3 | 2 |
| 19 | SONJA | 3 | 4 | 2 | 3 | · | · | · | · | · | · | · | · | · | · | · | · |
| 20 | NABI | · | · | · | · | · | · | · | · | 1 | 1 | 4 | 2 | 1 | 1 | 1 | 1 |
| 21 | GOTHMOG | · | · | · | · | · | · | · | · | · | · | · | · | 4 | 3 | 2 | 2 |
| 22 | WUUF | · | · | · | · | 1 | 2 | 3 | 4 | · | 3 | 2 | 1 | · | · | · | · |
| 23 | DAROOU | 3 | · | 3 | · | · | · | · | · | · | · | · | · | · | · | 1 | 1 |

### Starting equipment

The kit lives on the *mirror* square, on the same cell as the sensor. `F280` equips it the moment you
click the mirror, walking the wall square's thing list and taking every object whose cell equals
`M18_OPPOSITE(G308_i_PartyDirection)` — the side facing the party:

| thing type | slot |
|---|---|
| `ARMOUR` | the first of HEAD, TORSO, LEGS, FEET its `AllowedSlots` permits; else NECK if allowed and free; else backpack |
| `WEAPON` | ACTION HAND if free, else backpack |
| `SCROLL`, `POTION` | POUCH 1, then POUCH 2, else backpack |
| `CONTAINER`, `JUNK` | NECK if allowed and free, else backpack |

The backpack fills from `C13_SLOT_BACKPACK_LINE1_1` onwards, and the **ready hand is never filled** —
every champion arrives with one hand free. The objects remain linked to the wall square at the same
time, and are only unlinked when `F282` accepts the champion, so pressing Cancel leaves the mirror and
its equipment exactly as they were.

| # | name | starting equipment |
|---|---|---|
| 0 | ELIJA | SANDALS, MAGICAL BOX, ROBE, ROBE |
| 1 | HALK | SANDALS, BARBARIAN HIDE, CLUB, BEZERKER HELM |
| 2 | SYRA | APPLE, ELVEN DOUBLET, TABARD |
| 3 | HISSSSA | **nothing at all** |
| 4 | ZED | MAIL AKETON, BLUE PANTS, TORCH, HOSEN |
| 5 | CHANI | GUNNA, SILK SHIRT, MOONSTONE, SANDALS |
| 6 | HAWK | LEATHER PANTS, SUEDE BOOTS, LEATHER JERKIN, ARROW, ARROW |
| 7 | BORIS | TUNIC, LEATHER PANTS, LEATHER BOOTS, RABBIT'S FOOT |
| 8 | MOPHUS | ROBE, ROBE, BREAD, CHEESE, SANDALS, APPLE |
| 9 | LEIF | LEATHER JERKIN, LEATHER PANTS, LEATHER BOOTS |
| 10 | WU TSE | SILK SHIRT, TABARD, SANDALS, THROWING STAR, THROWING STAR, THROWING STAR |
| 11 | ALEX | LEATHER JERKIN, SUEDE BOOTS, LEATHER PANTS, SLING |
| 12 | LINFLAS | ELVEN DOUBLET, ELVEN HUKE, ELVEN BOOTS, BOW |
| 13 | AZIZI | BARBARIAN HIDE, HIDE SHIELD, DAGGER, DAGGER, HALTER |
| 14 | IAIDO | GHI, GHI TROUSERS, SAMURAI SWORD |
| 15 | GANDO | LEATHER JERKIN, BLUE PANTS, LEATHER BOOTS, POISON DART, POISON DART |
| 16 | STAMM | AXE, TUNIC, LEATHER PANTS, SUEDE BOOTS |
| 17 | LEYLA | LEATHER PANTS, SILK SHIRT, LEATHER BOOTS, ROPE |
| 18 | TIGGY | KIRTLE, SANDALS, WAND, GUNNA |
| 19 | SONJA | GUNNA, CHOKER, SANDALS, SWORD, HALTER |
| 20 | NABI | STAFF, TUNIC, BLUE PANTS, SANDALS |
| 21 | GOTHMOG | CLOAK OF NIGHT |
| 22 | WUUF | LEATHER JERKIN, EMPTY FLASK |
| 23 | DAROOU | **nothing at all** |

## What the numbers say

- Sixteen champions are male, eight female. Statistics run from 25 (BORIS, luck) to 60 (WUUF, luck)
  and each sheet totals between 270 and 319 points.
- TIGGY is the frailest — 25 health, 450 stamina — and the strongest caster at 35 mana. DAROOU has
  the most health at 100, HAWK the most stamina at 850. HALK and STAMM have no mana at all.
- **Twenty-three of the twenty-four have exactly one class at level 4 or better, and never two.**
  ZED alone has none, sitting at 3 in all four — he is also the only champion with all sixteen hidden
  skills non-zero.
- Six are pure specialists: level 5 in one class with the other three flat at 1. They are HALK,
  STAMM and SONJA (FIGHTER 5), LEYLA (NINJA 5), MOPHUS (PRIEST 5) and GOTHMOG (WIZARD 5) — one per
  class, plus two extra fighters. The remaining sixteen carry a second class at level 3.
- HALK gets his FIGHTER 5 from only two hidden skills, swing 4 and club 4.
- HISSSSA and DAROOU arrive with all thirty slots empty. Everybody else has between one and six items
  waiting in the wall.
- **LINFLAS starts with a BOW and has shoot 0.** HAWK carries two ARROWs, no bow, shoot 0, and is a
  PRIEST 4 — the fearless archer of the manual is a cleric in the data.

## Version history

Level 0 is the most stable level in the game: not one square byte changes between the four English
releases (1987-12-08, 1987-12-11, 1988-01-08, 1988-03-01), and only two of the twenty-four mirrors
ever change what they hold:

- **NABI THE PROPHET** (portrait 20, mirror (17,10)) stood there empty-handed in the first release.
  The 1987-12-11 rebuild gave him a STAFF, TUNIC, BLUE PANTS and SANDALS.
- **ALEX ANDER** (portrait 11, mirror (16,7)) lost his LOCK PICKS for a SLING in 1.1; the SLING was
  then marked `doNotDiscard` in 1.2 to match every other starting item.

NABI's sensor is also the only one of the twenty-four authored with `LocalEffect` set instead of a
self-target — a trace of it having been added later. It makes no difference: the type-127 case in
`F275_IsTriggeredByClickOnWall` calls `F280` and jumps straight to the next thing, so `Effect`,
`Value`, `OnceOnly` and the target square are all ignored for a champion portrait sensor. The same
`F275` also makes type 127 the single exception to the rule that a wall sensor does nothing while the
party has no leader — which is what lets you recruit the very first champion.

