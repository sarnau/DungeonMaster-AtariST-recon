# DUNGEON.DAT — thing layout and text codec (DM v1.2 English)

## 1. File layout (every byte accounted for)

The missing piece was `G280_pui_DungeonColumnsCumulativeSquareThingCount`, read in
`STARTND2.C` as `ColumnCount * sizeof(int)` **before** `SquareFirstThings`.
`ColumnCount = Σ(Map.A.Width + 1) = 412` → 824 bytes, exactly the shortfall in every
earlier decomposition.

| Section | Offset | Size | Count |
|---|---:|---:|---|
| `DUNGEON_HEADER` | 0 | 44 | — |
| `MAP[]` | 44 | 224 | 14 × 16 |
| `ColumnCumulativeThingCount[]` | 268 | 824 | 412 × 2 |
| `SquareFirstThings[]` | 1092 | 3364 | 1682 × 2 |
| `TextData[]` | 4456 | 3498 | 1749 words |
| Thing data (11 used types) | 7954 | 13122 | 1950 things |
| Raw map data | 21076 | 12366 | — |
| **total** | | **33442** | file is 33442 → exact |

### Thing arrays

`G235_auc_Graphic559_ThingDataByteCount[16]` lives at **offset 3054 of graphic 559**
(graphic 559 is 3086 bytes total):
`[4, 6, 4, 8, 16, 4, 4, 4, 4, 8, 4, 0, 0, 0, 8, 4]`

| Type | Name | Offset | Count | Bytes each |
|---:|---|---:|---:|---:|
| 0 | Door | 7954 | 170 | 4 |
| 1 | Teleporter | 8634 | 179 | 6 |
| 2 | Text | 9708 | 125 | 4 |
| 3 | Sensor | 10208 | 683 | 8 |
| 4 | Group (creatures) | 15672 | 182 | 16 |
| 5 | Weapon | 18584 | 107 | 4 |
| 6 | Armour | 19012 | 121 | 4 |
| 7 | Scroll | 19496 | 35 | 4 |
| 8 | Potion | 19636 | 56 | 4 |
| 9 | Container | 19860 | 12 | 8 |
| 10 | Junk | 19956 | 280 | 4 |

### Bitfield packing (important)

Megamax C allocates bitfields **LSB-first** — the first-declared field occupies the
low bits. So for `MAP.A {Level:6; Width:5; Height:5}`:
`Level = A & 0x3F`, `Width = (A>>6) & 0x1F`, `Height = (A>>11) & 0x1F`.
Likewise `TEXT {Visible:1; Unreferenced:2; TextDataWordOffset:13}`:
`Visible = w & 1`, `TextDataWordOffset = w >> 3`.

## 2. Text codec (`F168_ajzz_DUNGEON_DecodeText`)

Text is 5-bit codes packed **three per 16-bit word**, MSB group first:
`(w>>10)&31`, `(w>>5)&31`, `w&31`, starting at `TextData + TextDataWordOffset` words.

| Code | Meaning |
|---|---|
| 0–25 | `'A'` + code (inscriptions: raw code, they index a graphic font) |
| 26 | space |
| 27 | `.` |
| 28 | separator — `\n` for scroll, `' '` for message, `0x80` for inscription |
| 29 | escape → next code indexes `G256_EscapeReplacementCharacters` |
| 30 | escape → next code indexes `G255` (message/scroll) or `G257` (inscription) |
| 31 | end of text |

The escape tables are also in graphic 559, laid out contiguously:

| Table | Offset | Shape | Contents (v1.2 EN) |
|---|---:|---|---|
| `G257` inscription escape-30 | 4 | 32 × 8 | all empty |
| `G256` escape-29 characters | 260 | 32 × 2 | `a`…`x` (0–23), `0`…`7` (24–31) |
| `G255` message/scroll escape-30 | 324 | 32 × 8 | `?`, `!`, `THE `, `YOU ` |

In the English dungeon escape 29 is never used and escape 30 appears once
(`YOU!` in the endgame text) — but the tables are what make lowercase and digits
representable at all.

## 3. Results

All 125 texts decoded → `DM v1.2 English/dungeon_texts.txt`.
All 24 Hall of Champions definitions parsed → `DM v1.2 English/champions.csv`.

### Champion record format (`CHAMPION.C` F280)

```
Name \n Title \n \n Gender('M'/'F') \n
HHHH SSSS MMMM \n          Health, Stamina, Mana  (4 chars each)
LL ST DX WI VI AM AF \n    7 statistics           (2 chars each)
xxxxxxxxxxxxxxxx           16 hidden skills        (1 char each)
```
Values decode as `v = (v << 4) + (c - 'A')`. A skill char `c` gives
`experience = 125 << (c - 'A')`, or 0 when `c == 'A'`. The four visible classes are
the summed experience of four hidden skills each: Fighter = Swing/Thrust/Club/Parry,
Ninja = Steal/Fight/Throw/Shoot, Priest = Identify/Heal/Influence/Defend,
Wizard = Fire/Air/Earth/Water. Statistic minimum is 30 (Luck 10); Food and Water are
`1500 + random(256)` for everyone, so they are not part of the record.

## 4. Tools

- `decomp/tools/dmtext.py` — DUNGEON.DAT section map + 5-bit text decoder
- `decomp/tools/dmchampions.py` — walks map 0 squares, extracts the 24 champions

---

## 5. Scrolls and the rest of the text things

`SCROLL` is 4 bytes — `{THING Next; unsigned TextThingIndex:10; unsigned Closed:6;}` —
so with LSB-first packing the owned text is `word & 0x3FF` and `Closed` is `word >> 10`.
Decoding each scroll's text thing as `C2_TEXT_TYPE_SCROLL` reproduces the in-game line
breaks exactly, because code 28 maps to `\n` for that text type.

**34 scrolls in use** (of a 35-entry array; one free slot). Every one is `Closed`, which
is how they sit in the dungeon before the player unrolls them. Six are inside chests,
the rest lie on the floor.

With scroll ownership known, all 125 text things classify cleanly:

| role | count |
|---|---:|
| champion definitions (level 0 mirrors) | 24 |
| wall inscriptions | 61 |
| scroll contents | 34 |
| floor-sensor messages | 6 |
| **total** | **125** |

No text thing is unused, and none is unreachable.

The scroll set is essentially the game's spell manual — 18 of the 34 teach runes
(`FUL IR` fireball, `OH KATH RA` lightning, `OH EW SAR` invisibility, `YA IR` magic
shield, `ZO BRO RA` mana potion, and so on). Level 6 holds an eight-scroll lore cache
about the Firestaff, the Power Gem and the Fluxcage; two of those squares — (6,2) and
(28,8) — carry four scrolls each.

### Wall inscriptions — 61

An inscription is a TEXT thing on a wall or fake-wall square; the thing's `cell` is the
face it is carved on, and the wall sensor sharing the square carries the ornament that
displays it. `G261_auc_CurrentMapWallOrnamentIndices[WallOrnamentCount]` is set to
`C0_WALL_ORNAMENT_INSCRIPTION` in `F174_DUNGEON_SetCurrentMapAndPartyMap`, so the
inscription ornament is always the one past the map's own wall ornaments.

Decoded as `C0_TEXT_TYPE_INSCRIPTION` the codes stay raw (they index a graphic font)
and the separator is `0x80`; decoding as scroll instead yields the same glyphs as ASCII
with `\n` separators, which is what the listing uses.

Three inscriptions have `Visible = 0` and only appear once a sensor sets the flag:
`YOU WILL REGRET THAT.` (level 3), `SHORTCUT BACK` (level 3) and
`READING ROOM / KEEP OUT` (level 6).

Distribution: level 5 has the most (14, mostly the Riddle Room and the two king's
graves), then level 6 (10, the laboratory and store rooms) and level 2 (12, the
named chambers of the Guardian's floor). Levels 7, 12 and 13 have none.

### Floor messages — 6

A message is any *visible* TEXT thing on a non-wall square. `F276_SENSOR_ProcessThingAdditionOrRemoval`
(`SENSOR.C:428`) walks the square's thing list when the party arrives and prints each
TEXT it finds with `C1_TEXT_TYPE_MESSAGE`, where code 28 becomes a space so the whole
text fits the one-line message area. `TIMELINE.C:504` prints one the moment a sensor
flips its `Visible` bit while the party is standing there — which is how the two
`Visible = 0` messages fire.

Only two are in the dungeon proper: `WELCOME BACK BRAVE ADVENTURERS.` at the level 0
entrance, gated by a once-only *party possession* sensor, and the taunt on the level 0
teleporter that fires if you leave with the Firestaff but without the true secret.

The other four are the **endgame sequence**, all four stacked on square (0,0) of level
12 and all invisible. `STARTND2.C` collects every TEXT thing at (0,0) of the final map
and prints them **in the order given by their first letter, which is overwritten with a
newline before printing** — the source comment says so, and the code compares
`String[1]` against `'A'`, `'B'`, … (index 1 because the message type prefixes a `\n`).
The stored order is C, A, B, D; the printed order is:

> **A** THANK YOU MY FRIENDS. YOU HAVE BANISHED CHAOS AND REJECTED THE FALSE PATH OF UNCOMPROMISING ORDER.
> **B** ONLY BY LEARNING THE TRUTH AND SEEKING THE PATH OF BALANCE DID YOU GUESS THE TRUE NATURE OF THE FIRESTAFF.
> **C** BY YOUR BRAVE DEEDS I AM MADE WHOLE AGAIN AND HARMONY IS RESTORED TO THE WORLD.
> **D** YOUR NAMES WILL BE RECORDED IN THE GREAT HALL AND REMEMBERED BY THE FUTURE GENERATIONS YOU HAVE MADE POSSIBLE.

Outputs: `DM v1.2 English/scroll_texts.txt` (scrolls, with locations),
`wall_inscriptions.txt` (61, by level, with wall face and visibility),
`floor_messages.txt` (6, with the endgame sequence resolved) and
`dungeon_texts.txt` (all 125, annotated with role, square and visibility).
