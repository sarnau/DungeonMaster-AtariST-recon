# The six Dungeon Master releases compared

All six Pasti/STX floppy images in `Floppy Disks STX/` were decoded to raw `.st`
sector images, unpacked through FAT12, and their `START.PAK` depacked to a
runnable `DM.PRG`. Every release now has a sibling folder under `Analysis/`
containing `disk.st` and `files/` (BOOTER, SWOOSH.IMG, START.PRG, START.PAK,
GRAPHICS.DAT, DUNGEON.DAT, DM.PRG, plus `DM.text`, `DM.data` and a full
68000 disassembly `DM.text.dis`).

| short | release | GEMDOS file date on the disk |
|---|---|---|
| v1.0a | v1.0 English | 1987-12-08 |
| v1.0b | v1.0 English | 1987-12-11 |
| v1.1  | v1.1 English | 1988-01-08 |
| v1.2E | v1.2 English | 1988-03-01 |
| v1.2G | v1.2 German  | 1988-03-01 |
| v1.3F | v1.3 French  | 1988-05-20 |

Findings below are read out of the binaries. Where a change matches an
annotation in the ReDMCSB reference source, the annotation name is quoted — but
the evidence is the machine code, not the comment.

---

## 1. What never changed

* **`START.PRG` is byte-identical in all six releases** (md5 `a9730cd7…`), and so is
  **`SWOOSH.IMG`** (`57a685a0…`). The loader and the intro swoosh were written once
  in 1987 and never touched again, across three languages and five months.
* **All 23 sound samples** in GRAPHICS.DAT (items 533–555) are byte-identical everywhere.
* **520 of the 533 artwork items** are byte-identical everywhere. Only twelve
  bitmaps ever changed, and nine of those changed only because they contain words.
* **The copy protection scheme is unchanged**: track 0, side 0, **sector 7**, whose
  payload begins with the length-prefixed signature `\x07"PACE/FB" \x09"Seri"+serial`
  and whose 20-byte header ends with `E9 01` — 489 little-endian, the number of
  payload bytes that follow (offsets 20–508). Those 489 bytes hold only the values
  `0x68` and `0xE8` in every release; the STX fuzzy
  mask marks the whole sector unstable. The *serial* and the mix of `68`/`E8` differ
  in every release, and so do all four expected-checksum constants in the code.
* **The dungeon layout is frozen from v1.1 onward**: 14 maps, the same sizes, the
  same 12 366 bytes of raw map data, the same party start.

## 2. v1.0a → v1.0b — three days before release

This is the cleanest diff of the six: **444 of 459 functions are byte-identical**
after normalising jump-table slots and branch targets. Four separate things happened.

### The item in your hand no longer disappears when you save

`CHANGE1_02_FIX` / `BUG0_57`. In v1.0a the save routine called
`CHAMPION_GetObjectRemovedFromLeaderHand()` to take the object out of the leader's
hand before writing the champion block — and never put it back. The object survived
a *load*, but a second save lost it permanently.

v1.0b replaces this with a weight fix-up around the write. The binary shows the new
code inserted at both ends of the save function:

```
        movew   %a4@(-16060),%d0        ; G415_B_LeaderEmptyHanded
        bnes    skip
        movew   %a4@(-16058),%sp@-      ; G414_T_LeaderHandObject
        jsr     FN116                   ; F140_DUNGEON_GetObjectWeight
        movew   %d1,%fp@(-4)            ; remember the weight
        movew   %a4@(-16050),%d0        ; G411_i_LeaderIndex
        mulsw   #800,%d0                ; sizeof(CHAMPION)
        lea     %a4@(-15692),%a0        ; &Party.Champions[0].Load
        subw    %d1,%a0@                ; Load -= weight
```

…and the mirrored `addw %fp@(-4),%a0@` after the file is closed. The saved header
also gained the `LeaderHandObject` field (`movew %a4@(-16058),%fp@(-124)`), and the
local header struct grew by two bytes (`linkw #-234` → `#-236`).

### Dialog boxes gained a version number

`CHANGE1_01`. A new six-byte string `"V1.0"` appears at data offset 1198 — the +6
that shifts every later string pointer in the diff — together with a new call at the
top of the dialog drawer:

```
        pea     %a4@(1198)              ; "V1.0"
        movel   #131073,%sp@-           ; 0x00020001 = colours 2, 1
        movel   #12582919,%sp@-         ; 0x00C00007 = x 192, y 7
        movew   #112,%sp@-              ; byte width of the viewport
        movel   %a4@(-11166),%sp@-      ; viewport bitmap
        jsr     FN30                    ; F040_TEXT_Print
```

v1.0a has **no version string at all** in its data segment — the strongest single
piece of evidence that the 1987-12-08 build predates the "1.0" label. The later
disks carry `V1.0`, `V1.1`, `V1.2`, `V1.2`, `V1.3` respectively.

### A 32-byte stack saving

`CHANGE1_00`. The dialog drawer allocated a local `unsigned int Palette_Blank[16]`,
cleared it, and passed it to the fader. v1.0b passes an existing always-blank global
instead; the frame shrinks from `-44` to `-12`.

### Two sprites redrawn

* **g396 — the torch lying on the floor** (`OBJECT_ASPECT` 35, 64×7) was redrawn.
* **g232 — wall ornament 55**, the dark cavity used on levels 4, 8 and 9 and wired to
  sensors, gained a small light-grey detail inside the hole, so the player can see
  there is something in it.

Plus a small dungeon edit: +1 teleporter, +1 sensor, +2 armour, and ten changed map
squares. Every text string is unchanged.

## 3. v1.0b → v1.1 — four weeks

A broad refactor rather than a set of point fixes: three new functions, two new
jump-table slots, and the text segment 436 bytes *smaller*. Most functions differ,
mostly by jump-table slot renumbering.

Dungeon side: +4 sensors, +4 creature groups, +3 weapons, and twelve map squares
edited on levels 1, 5 and 20 — including two squares on level 1 (x 4 y 16 and
x 29 y 11) that gained thing lists and are exactly where two of the new rocks live.

Text side: **one string in the whole dungeon changed.**

```
WHEN IS A ROCK | NOT A ROCK      →      WHEN IS ROCK | NOT ROCK
```

## 4. v1.1 → v1.2 — seven weeks, and the real bug-fix release

The dungeon file is almost untouched: **exactly four bytes differ**, setting the
`DoNotDiscard` bit on one *Sling* (weapon thing #54, level 0 at x 16 y 7) and three
*Rocks* (#104, #105, #106). Those objects are now exempt from the routine that
frees a thing slot by deleting a distant object of the same type.

The engine is where v1.2 earns its number. Five changes are visible in the code:

**A full timeline no longer fails silently** — `CHANGE3_05` / `BUG0_18`.
`F019_MAIN_DisplayErrorAndStop` has exactly seven call sites in every release. The
error codes are `40, 41, 42, 43, 44, 50, 52` in v1.0a/v1.0b/v1.1 and
`40, 41, 42, 43, 44, **45**, 50` in v1.2E/v1.2G/v1.3F. Code 45 is
`ERROR_TIMELINE_FULL`. Before v1.2 the event was simply dropped, which is what left
projectiles frozen in mid-air and explosions burning forever.

**Fire-shield overflow** — `CHANGE3_12` / `BUG0_44`. v1.1 and earlier ran straight
into the damage scaling:

```
v1.1                                     v1.2
        movew   #130,%d0                         tstw    %d7
        subw    %d5,%d0                          bgts    ok
        …                                        braw    return_0
        jsr     GetScaledProduct         ok:     movew   #130,%d0
        tstw    %d7                              subw    %d5,%d0
        bgts    …                                …
```

The `tstw %d7 / bgts` guard moved *in front of* the call. With a fire shield stronger
than the incoming fire attack the intermediate value was negative, and scaling it
produced a large positive number that could kill a champion outright.

**Back-row melee reach** — `CHANGE3_14` / `BUG0_55`. The chained direction test was
replaced by a switch on `(cell + 4 − direction) & 3`:

```
v1.1                                     v1.2
        cmpw    %d7,%d0                          movew   %d7,%d0
        beqs    …                                addqw   #4,%d0
        addqw   #1,%d6                           subw    %d3,%d0
        andw    #3,%d0                           andw    #3,%d0
        cmpw    %d7,%d0                          cmpw    #2,%d0   → delta 3
        …                                        cmpw    #3,%d0   → delta 1
```

**Save-file checksums** — `CHANGE3_15`. The +2 in the function count is exactly the
two new routines. Both are the same shape — call the read/write primitive, then sum
the bytes into a running checksum:

```
        jsr     FN390/FN391             ; F415 read / F416 write
        tstw    %d0
        beqs    fail
loop:   moveb   %a3@+,%d0
        addw    %d0,%d6
        subqw   #1,%d7
        bnes    loop
        addw    %d6,%a2@                ; *runningChecksum += checksum
```

**A damaged save is no longer fatal** — `CHANGE3_17`. Error 52
(`UNABLE_TO_LOAD_SAVED_GAME`) disappears from the call sites, and the string
`SAVED GAME DAMAGED!` appears in the data segment for the first time.

Two other string edits ride along: `"LOAD"` → `"LOAD "` and the six attribute names
lose their trailing padding (`"STRENGTH   "` → `"STRENGTH"`).

## 5. The translations

**The German and French dungeons are the English v1.2 dungeon.** Section by section,
`MAP[]`, the column-cumulative counts, the square-first-thing table, and the door,
teleporter, sensor, group, weapon, armour, scroll, potion, container and junk arrays,
and all 12 366 bytes of raw map data are **byte-identical** to v1.2 English. Only two
things differ: the encoded text blob, and the 125 TEXT things whose word offsets
index into it.

| | EN | DE | FR |
|---|---|---|---|
| text words | 1749 | 1924 | 1915 |
| TEXT thing bytes differing from EN | – | 217 / 500 | 219 / 500 |
| everything else | – | identical | identical |

### The escape tables finally get used

The 5-bit codec has two escapes. Escape 29 selects from a 32-entry character table
(lower-case `a`–`x` and digits `0`–`7`); escape 30 selects from an 8-byte-per-entry
replacement table, with a parallel table for wall inscriptions.

* **English** fills 4 escape-30 entries: `?`, `!`, `THE `, `YOU `. It uses escape 30
  49 times and escape 29 never.
* **German** uses **neither escape**, anywhere — the translation avoids umlauts
  entirely (`PRUEFE DEINE STAERKE`, `LOEWE VON YAITOPYA`).
* **French** grows both escape-30 tables from 4 entries to 10 and adds an
  **apostrophe** glyph at index 7, used 36 times (`L'ENFANT`, `N'EST`). This is
  `CHANGE5_03`, and it is why French is the only release that also ships a modified
  interface font (g557) and inscription font (g120). It uses escape 29 twice, both
  times for the digit `2`.

```
101 EN  WHEN IS ROCK | NOT ROCK
101 DE  WENN EIN FELS | KEIN FELS IST
101 FR  N'EST PAS DUR | COMME PIERRE
```

The German translation drops Wu Tse's title (`SON OF HEAVEN` → blank), and the French
one leaves a bug in Leif's: `LEIF | THE VAILLANT`.

### Localised artwork

Nine bitmaps carry words and were redrawn for each language: the title screen's
`Presents` / `Präsentiert` / `Présente`, the entrance screen buttons, `The End` /
`Ende` / `Fin`, the champion name-entry keyboard, the `FOOD` / `WATER` / `POISONED`
tags, and the resurrect / reincarnate panel. Plus the two fonts in French.

### Which French build is this?

ReDMCSB distinguishes two 1.3 French builds. This disk carries `CHANGE6_00` /
`BUG0_56`: at the "climb down" action it checks that no creature group is levitating
over the pit before allowing the rope to be used.

```
v1.2E / v1.2G                            v1.3F
        asrw    #5,%d0                           asrw    #5,%d0
        cmpiw   #2,%d0                           cmpiw   #2,%d0
        bnes    skip                             bnes    skip
        movew   #1,%a4@(-12628)                  jsr     %a5@(618)   ; GROUP_GetThing
                                                 cmpiw   #-2,%d0     ; == THING_ENDOFLIST
                                                 bnes    skip
                                                 movew   #1,%a4@(-12628)
```

Only this image has it, so it is the **later** of the two — DM 1.3b FR.

## 6. Bugs that were never fixed

`BUG0_72` (the party crawls when a champion's load is *exactly* at maximum, because
the comparison is `>` where it should be `>=`) is present in all six. The
instruction is the same byte at the same place in every release:

```
v1.0a  16530: 6332   blss 0x16564        v1.2E  16370: 6332   blss 0x163a4
v1.0b  16530: 6332   blss 0x16564        v1.2G  16370: 6332   blss 0x163a4
v1.1   16428: 6332   blss 0x1645c        v1.3F  1637c: 6332   blss 0x163b0
```

`BLS` (branch if lower *or same*) takes the slow path when max ≤ load. The fix would
be `BLO`.

---

### Method notes

`Analysis/extract_all.py` rebuilds the `.st` images and the FAT12 file trees;
`Analysis/dm_dis*.py` build the per-function alignment used above. Function
boundaries come from `LINK A6,#imm` prologues; Megamax C reaches globals through
`A4` displacements and cross-module calls through an `A5`-relative jump table at the
start of the text segment (258 entries in v1.0, 260 from v1.1), so both had to be
resolved to stable identities before any two builds could be compared.

Per-release outputs: `version_files.csv` (sizes and md5s),
`version_comparison.png` (summary), `version_graphics_diff.png`,
`version_font_inscription.png`, `version_small_gfx.png`, `version_ornament55.png`,
and `<release>/dungeon_texts_all.txt`.

---

## 7. The localised strings, side by side

Three tables carry all of Dungeon Master's user-visible text outside the dungeon:

| where | what | count |
|---|---|---|
| `DM.PRG` data segment | engine and dialog strings | 91 |
| GRAPHICS.DAT item 556 | object names, high-bit terminated | 199 |
| GRAPHICS.DAT item 560, offset 372 | action names, NUL-terminated | 44 |

`ui_strings.csv`, `object_names_3lang.csv` and `action_names_3lang.csv` hold the full
three-way tables; `ui_strings.png` renders them.

The engine strings were paired by walking the three disassemblies in lockstep and
matching `%a4@(disp)` operands at identical instruction positions (Megamax C puts the
data segment at `A4+0`). Every one of the 91 was then checked to exist, NUL-terminated,
in the data segment of its own release.

Points worth noting:

* **No accented characters anywhere in the interface.** The 8×8 interface font (graphic
  557) has none, so German spells out `STAERKE`, `VITALITAET`, `SCHREIBGESCHUETZT`,
  and French drops its accents entirely: `SANTE`, `PRETRE`, `CLE D'EMERAUDE`. The one
  addition is the apostrophe the 1.3 build put into the font, visible in `MAITRE '`,
  `A L'EST`, `CECI N'EST PAS LE DISQUE MAITRE!`.
* **`SAVED GAME DAMAGED!` is untranslated** in both the German and the French build —
  the string added by `CHANGE3_17` in v1.2 English was copied over verbatim and never
  localised. It is the only English sentence left in either release.
* **French has a dialog the English build does not.** `D099_SAVINGGAME`
  (`UN MOMENT A SAUVEGARDER DU JEU...`) exists only in v1.3; the English v1.2 saves
  without a message.
* **French splits one message in two.** English prints
  `<name> NEEDS MORE PRACTICE WITH THIS <skill> SPELL.`; French needs a different noun
  for wizard and priest magic, so the 1.3 build branches on the skill index and ends
  with `ENVOUTEMENT.` or `EXORCISME.` This is the pair of extra strings that makes the
  French data segment two entries longer. The prefix
  ` DOIT PRATIQUER DAVANTAGE SON ` is stored **twice** in the binary — the call passes
  a string literal where the surrounding code uses the variable, so the compiler
  emitted it a second time (`BUG0_01`, harmless).
* **The decimal separator is a variable.** English and French store `.`, German stores
  `,` — the same slot, used when printing weights (`WEIGHS 12.3 KG.`).
  French restructures the phrase entirely: it merges the unit into `KG,` and prints
  `PESE ... KG, ...`.
* **The German name-entry keyboard needed more room.** Graphic 562 differs from the
  English one in exactly six bytes: two box widths near offset 875/883 and two centred
  boxes at 1707/1715. All three keep the same centre (x = 160) and only grow:
  EN 105–215, DE 84–236, FR 102–218.
* Of the 199 object names, only **6 index slots are identical in English and German**
  (`DELTA`, `GHI`, `HALTER`, `RAPIER`, `ROBE`) and **10 in English and French**
  (`ARMET`, `CALISTA`, `CAPE`, `CORBAMITE`, `DELTA`, `GHI`, `GUNNA`, `KIRTLE`,
  `SABRE`, `TABARD`). Everything else was translated, including
  the invented words: `FLAMITT` → `FLAMMENHAND` / `FLAMITAINE`, `ILLUMULET` →
  `ILLUMULETT` / `ILLUMULETTE`, `THE INQUISITOR` → `DER INQUISITOR` /
  `L'INQUISITEUR`.
* The German build sometimes runs out of room and abbreviates in place:
  `HANDWERKR` (Handwerker), `ERZMEISTR` (Erzmeister), `SILBERSCHLUSSL`,
  `TUERKISCHLUSSL`, `SAPHIRSCHLUSSL`, `VIERKANT SCHL`. The longest name in all three
  languages is exactly 14 characters, which is the width of the field.
* Both translations introduce a name collision English does not have. Index 148
  `MON POTION` and index 159 `MA POTION` become the same string — `MON TRANK` in
  German, `POTION MAN` in French — so those two potions are indistinguishable by name
  in both. German adds a second: index 79 `PLATE OF DARC` and index 111
  `SHIELD OF DARC` both became `SCHWARZSCHILD`. (English's own duplicates — four
  `COMPASS`, four `TORCH`, three `THE FIRESTAFF` — are deliberate: they are the charge
  levels of one item.)
* French, conversely, *resolves* three English collisions: `ROBE` 67/83 becomes
  `JUPE` / `VETEMENT`, `FINE ROBE` 68/84 becomes `BEAUX JUPE` / `ATOURS`, and `BONES`
  147/198 becomes `OS DE ` / `OSSEMENTS` — the trailing space in `OS DE ` because
  French needs the possessive before the champion's name.

---

## 8. The dungeon texts, three languages side by side

`dungeon_texts_3lang.csv` and `dungeon_texts_3lang.png` hold all 125 TEXT things in
English v1.2, German v1.2 and French v1.3, classified by how the game reaches them:

| kind | count | how it is reached |
|---|---|---|
| wall inscription | 60 | TEXT thing on a wall or fake-wall square, drawn with the runic font (graphic 120) |
| scroll | 35 | referenced by a SCROLL thing's `TextThingIndex` |
| champion record | 24 | the Hall of Champions portraits; name, title, then packed statistics |
| floor message | 6 | printed in the message area when the party steps on the square |

Only 11 of the 125 are identical between English and German (and, separately, 11
between English and French) — and almost all of those are champion names that needed
no translation (`AZIZI | JOHARI`, `IAIDO | RUYITO CHIBURI`, `CHANI | SAYYADINA
SIHAYA`). The two exceptions in German are the two texts that are not words at all:
`HA HA HA` and `ZOOOOOM`.

Decoded character counts: English 3 964, German 4 382, French 4 311 — which is why the
text blob grows from 1 749 words to 1 924 and 1 915.

### German never uses an escape

Across all 125 texts the German build emits escape 29 zero times and escape 30 zero
times. Every character it needs is in the 28-code base alphabet, because the
translation spells umlauts out: `PRUEFE DEINE STAERKE`, `LOEWE VON YAITOPYA`,
`SCHREIBGESCHUETZT`.

### What French added to the fonts

French uses escape 30 thirty-nine times and escape 29 twice. To make that work the
1.3 build edited both fonts. Comparing graphic 557 byte for byte, exactly seven glyphs
differ from the English font:

| code | English | French |
|---|---|---|
| 0x04, 0x0C, 0x0F, 0x14 | runic E, M, P, U | redrawn, one or two pixels each |
| 0x1D | blank | a small apostrophe |
| 0x78 | blank | a copy of the `?` glyph from 0x3F |
| 0x7D | blank | an apostrophe |

and in the runic inscription font (graphic 120) glyphs 28–32 and 34 were **blanked**
and glyph 33 redrawn as an apostrophe. The escape-30 tables were extended from four
entries to ten in the same edit, so slot *i* now selects a private code point —
`0x78+i` for the message font, glyph `28+i` for the inscription font — instead of an
ASCII character. Slot 7 is the apostrophe, used 36 times: `L'ENFANT`, `N'EST`,
`S'EN EMPARER`, `L'INQUISITEUR`.

### Three things the French release gets wrong

`version_text_rendered.png` draws these with each release's own font, at the size the
game draws them.

**The exclamation mark is invisible.** Escape-30 slot 1 was `!` in English (an ASCII
0x21). French moved it to code 0x79 — and never drew a glyph there. Text 118, the
message on the level-0 teleporter, is stored as `DOMMAGE<esc30:1> VOUS N'AVEZ PAS…`
and renders as `DOMMAGE  VOUS N'AVEZ PAS…` with a blank where the `!` should be, twice.
Slot 0 (`?`) was moved the same way, but that one *did* get its glyph copied to 0x78.

**A stray digit 2.** Escape 29 selects from a 32-entry character table that is
identical in all three releases: lower-case `a`–`x` in slots 0–23 and `0`–`7` in slots
24–31. The French text uses escape 29 exactly twice, both times with slot 26 — the
digit `2`. It appears mid-sentence in text 44 (`…A LIBERER LE JOYAU2ET SEUL LE BATON
DE FEU…`) and text 118 (`…JE L'AI2JE N'AI PLUS BESOIN…`), in both cases where English
and German have a line break.

**`THE VAILLANT`.** Leif's title, text 5, is stored in French as
`<esc30:2>VAILLANT`. Slot 2 is still defined as the literal English word `THE ` in the
French escape table, so the Hall of Champions shows `LEIF / THE VAILLANT`.

For comparison, the German build's own slip is a dropped title rather than a wrong
one: Wu Tse's `SON OF HEAVEN` (text 2) is simply blank, and text 63 repeats the wrong
line — `DER SPRUCH OH EW RA VERLEIHT DAS MAGISCHE SPUREN ZURUECK`, which is the tail of
text 58 pasted over what should be `MAGISCHE SICHT`.

---

## 9. What changed in the dungeon between the first 1.0 build and 1.2

Every square of all 14 maps was compared across the four English releases, following
each square's thing list and each container's contents. Comparison ignores object
*names* so that a renamed item does not register as a change.

| | v1.0a → v1.0b | v1.0b → v1.1 | v1.1 → v1.2 |
|---|---|---|---|
| squares that differ | 19 | 27 | 3 |

Six of the fourteen levels are **byte-for-byte identical in all six releases**, English
and translated alike — levels **4, 8, 9, 10, 12 and 13**. Comparing per level, ignoring
each TEXT thing's word offset (which shifts whenever the text blob is re-encoded):

| level | differs from v1.2 English in |
|---|---|
| 0 | v1.0a, v1.0b, v1.1 |
| 1 | v1.0a, v1.0b, v1.1 |
| 2 | v1.0a |
| 3 | v1.0a, v1.0b |
| **4** | **nothing** |
| 5 | v1.0a, v1.0b |
| 6 | v1.0a, v1.0b |
| 7 | v1.0a, v1.0b |
| **8, 9, 10** | **nothing** |
| 11 | v1.0a, v1.0b |
| **12, 13** | **nothing** |

Placed things, counted by walking every square:

| | v1.0a | v1.0b | v1.1 | v1.2 |
|---|---|---|---|---|
| doors | 169 | 169 | **170** | 170 |
| teleporters | 178 | **179** | 179 | 179 |
| sensors | 678 | **679** | **683** | 683 |
| creature groups | 178 | 178 | **182** | 182 |
| EYE OF TIME | 2 | 2 | **1** | 1 |
| SLING | 1 | 1 | **2** | 2 |
| ROCK | 1 | 1 | **3** | 3 |
| STAFF | 1 | **2** | 2 | 2 |
| SANDALS | 7 | **8** | 8 | 8 |
| BLUE PANTS | 2 | **3** | 3 | 3 |
| TUNIC | 2 | **3** | 3 | 3 |
| LOCK PICKS | 2 | 2 | **0** | 0 |

Full square-by-square listing: `dungeon_diff_1.0_to_1.2.txt` and
`dungeon_diff_1.0_to_1.2.png`; per-item counts in `placed_items_1.0_to_1.2.csv`.

### v1.0a → v1.0b, three days

**Nabi the Prophet was shipped naked.** `F280_CHAMPION_AddCandidateChampionToParty`
equips a recruited champion from the objects lying on the mirror's own square. On the
1987-12-08 disk the mirror at level 0 (17,10) — portrait 20, `NABI / THE PROPHET` —
carries nothing but its portrait sensor. Three days later it carries a **STAFF**, a
**TUNIC**, **BLUE PANTS** and **SANDALS**, all flagged `DoNotDiscard`. That single edit
accounts for the +1 weapon and +2 armour in the file, and for `SANDALS` going 7 → 8.

He was not the only empty one: Hissssa (portrait 3) and Daroou (portrait 23) start with
nothing in *every* release, so v1.0b took the Hall from three bare champions to two.
`level0_hall_of_champions.png` and `hall_of_champions_kits.csv` list all 24 mirrors and
their kits.

**Nine of level 1's 25 doors were retuned** (`level1_doors_before_after.png`) — and none
of the nine is touched again in any later release.

| square | 1987-12-08 | 1987-12-11 | what changed |
|---|---|---|---|
| (1,0) | `set1 orn3 VB..` | `set1 orn0 VB..` | lost the iron-brace ornament |
| (3,13) | `set1 orn3 V...` | `set1 orn1 V...` | iron brace → barred window |
| (6,1) | `set0 orn0 VB..` | `set0 orn0 VBME` | became destructible |
| (6,5) | `set0 orn1 V...` | `set0 orn0 V...` | lost the barred window |
| (7,22) | `set0 orn1 VBME` | `set0 orn0 VB..` | lost the window **and** its destructibility |
| (11,0) | `set1 orn3 ....` | `set1 orn0 V.ME` | lost the brace, became a rising door, became destructible |
| (17,26) | `set0 orn0 ....` | `set0 orn0 V...` | became a rising door |
| (18,20) | `set0 orn2 V...` | `set0 orn2 ....` | became a sideways door |
| (25,11) | `set0 orn2 V...` | `set0 orn2 ....` | became a sideways door |

Level 1 defines three door ornaments: ordinal 1 is graphic 307, a small barred window
that sits at the top of the door; ordinal 2 is graphic 311, a lock plate with a red
slot; ordinal 3 is graphic 306, a full-door iron cross-brace. Three doors lost the
brace and a fourth traded it for the window.

`Vertical` is not an orientation flag — it is how the door moves. A vertical door rises
and falls: `TIMELINE.C` has a closing vertical door strike the **head** while a sideways
one strikes the **hands**, and `GROUP1.C` lets a creature pass under a partly-open
vertical door if its height allows, where a sideways door needs to be almost fully open.
Two doors became rising and two became sideways, so the dungeon-wide totals are
unchanged at 149 vertical / 20 sideways — this was a reshuffle inside level 1, not a
net change.

**Two switch pairs swapped their look.** The wall sensors at level 1 (6,4) and (20,18)
exchanged ornament ordinals 4/5 ↔ 6/7 — the same mechanism, a different-looking lever.

**A new teleporter on level 3.** The corridor at (11,26) became a teleporter to level 2
(7,15), objects only.

**Two dead spinners on level 2 were switched on** (`level2_before_after.png`). The square
byte's meaning depends on the square type, and for a teleporter `0x08` is
`MASK0x0008_TELEPORTER_OPEN`. The teleporters at (3,8) and (5,0) were `B0` — closed. Both
target *their own square* with rotation 1 and rotation 3, scope objects + groups + party:
they are spinners, the squares that turn you 90° as you walk through. No sensor anywhere
on the map targets either of them, so with the bit clear they could never run. v1.0b sets
`0x08` on both.

Level 2's other four changes are small. Three walls gained permission for random
ornaments on particular faces — (19,12) east, (20,11) south and east, (21,13) south and
north — and the gem lever at (21,11) gained a fourth ornament-click sensor at the head of
its chain (once only, audible, local effect, ornament 3), while the two sensors that work
the teleporter at (20,14) changed ornament from 11 to 3 and the one that works the door at
(22,12) kept 11. Neither of those last two edits is visible in play:
`F172_DUNGEON_SetSquareAspect` overwrites the drawn ornament for every sensor it walks, so
the **last** sensor on the cell wins, and `F271_SENSOR_ProcessRotationEffect` only rotates a
sensor chain for `CLEAR` and `TOGGLE` — a `set` local effect falls through the switch and
does nothing.

### v1.0b → v1.1, four weeks

**The sling replaced the lock picks.** Alex Ander's mirror at level 0 (16,7) carried
`LOCK PICKS` in both 1.0 builds; v1.1 swaps them for a **SLING**, and drops two
**ROCK**s on level 1 at (4,16) and (29,11) as ammunition. Both squares had to be given
a thing list — `[28]` → `[38]` — because they held nothing before.

**Lock picks left the game.** The other pair sat on level 6 at (5,0) — and that square is
level 6's *only* change, ever (`level6_alcove.png`). It is an **alcove**: a wall square
whose cell-2 sensor is type 0, disabled, carrying wall ornament ordinal 8, which is
ornament index 3 — one of the three `AlcoveOrnamentIndices` in graphic 558. The sensor
does nothing; it exists so the recess can hold objects. It held four:

| | 1987-12-08 and 12-11 | 1988-01-08 onward |
|---|---|---|
| alcove (5,0) | MAGNIFIER, **LOCK PICKS**, CORBAMITE, ORANGE GEM | MAGNIFIER, CORBAMITE, ORANGE GEM |

With Alex Ander's pair gone from level 0 in the same pass, the placed count goes from 2
to 0. The item survives in the tables — icon 192, aspect 77 — but from v1.1 onward there
is no way to obtain it.

Level 6 has 13 alcoves, 6 scrolls on the floor and 10 TEXT things, including most of the
Grey Lord's lore; none of them was ever edited.

**Eleven Skeletons and a trap on level 5.** This is the largest single edit in the
dungeon's history, and it is all one encounter (`version_level5_ambush.png`):

* (5,18) and (5,22) — solid wall becomes **fake wall**
* (6,18) and (6,22) — solid wall becomes **corridor**, so there is somewhere to stand
* (6,16) 4 Skeletons, (6,18) 2, (6,22) 4, (7,14) 1 with 160 health — **11 in total**
* (4,15) and (6,15) — new floor pressure plates targeting (5,22) and (5,18)
* (8,15) — two new wall sensors

Wired up, it is a dead-end pocket (`level5_before_after.png` shows the whole level
before and after, with the nine changed squares outlined):

| square | v1.0 | v1.1 |
|---|---|---|
| (4,15) corridor | – | party plate, effect **set** on (5,22) |
| (6,15) corridor | – | party plate, effect **set** on (5,18) |
| (5,18) | wall `01` | **fake wall** `C8` |
| (5,22) | wall `01` | **fake wall** `C8` |
| (6,18) | wall `00` | corridor, **2 Skeletons** |
| (6,22) | wall `00` | corridor, **4 Skeletons** |
| (6,16) corridor | – | **4 Skeletons** |
| (7,14) corridor | – | **1 Skeleton**, 160 health |
| (8,15) wall | – | two clickable ornaments: one local (ornament 5), one audible (ornament 11) that **toggles the door at (5,15)** |

`set` on a fake wall opens it, so walking east along y=15 trips both plates and releases
the six Skeletons waiting behind the side walls, while the lever at the end of the
corridor is the only thing that works the door at (5,15) — it has no button of its own
and is neither magic- nor melee-destructible.

### The four sensors, exactly

Level 5 carries **84 sensors in both 1.0 builds and 88 from v1.1 on**; no sensor on the
level was ever edited or removed (`level5_sensor_changes.png`).

| square | cell | on | type | effect | target |
|---|---|---|---|---|---|
| (4,15) | 0 | corridor | 3 party | `SET` val 1 | (5,22) — opens the southern fake wall |
| (6,15) | 0 | corridor | 3 party | `SET` val 1 | (5,18) — opens the northern fake wall |
| (8,15) | 3 | wall | 1 ornament click | `SET` val 1 | *local*, ornament 5 |
| (8,15) | 3 | wall | 1 ornament click | `TOGGLE` val 1, audible, ornament 11 | (5,15) — the door |

`A.Value` is a delay in game ticks — `Time = GameTime + Value` — so `val 1` lands on the
next tick.

The geometry: x = 4 is a north-south corridor; the door at (5,15) opens east into a small
room at x 6-7, y 14-16, with the new lever on its east wall at (8,15). The two fake walls
at (5,18) and (5,22) sit further down the same corridor, and behind them are the two
carved-out cells (6,18) and (6,22) holding 2 and 4 Skeletons. So the plates arm the
ambush *before* you meet it: you trip them on the way into the room, and the six
Skeletons are waiting in the corridor when you come back out.

The door at (5,15) is `set0 orn0`, vertical, no button, and neither magic- nor
melee-destructible — a lever is the only thing that works it. One lever already existed
in both 1.0 builds, at (4,14) on the corridor side; v1.1 added the second at the dead end
*inside* the room, so the door can still be opened once the ambush is running.

The local-effect sensor at (8,15) is inert for the same reason as the one on level 2:
`F271_SENSOR_ProcessRotationEffect` rotates a chain only for `CLEAR` and `TOGGLE`, and
this one is `SET`.

**Ten doors on level 3** — and it is a rule, not ten separate edits
(`level3_doors_before_after.png`).

Level 3 has 16 doors. Eight of them shared one signature: door set 1 (the **wooden**
set), ornament 1 (the barred window), vertical, with a button, and both
`magicDestructible` and `meleeDestructible` — `set1 orn1 VBME`. In v1.1 **all eight**
lose both destructible bits at once. Counted across the whole dungeon the signature goes
from 8 to 0, and every instance was on this level:

| | v1.0a | v1.0b | v1.1 | v1.2 |
|---|---|---|---|---|
| `set1 orn1 VBME` | 8 | 8 | **0** | 0 |
| `set1 orn1 VB..` | 2 | 2 | **10** | 10 |

They are (2,17), (5,24), (7,15), (11,18), (13,5), (16,9), (24,21) and (27,22) — scattered
across the level, not one puzzle. Each still has its button, so the way through is the
button rather than a Ful Ir or an axe.

The other two changes go the opposite way: (21,25) `set1 orn0 VB..` and (23,3)
`set0 orn0 VB..` both **gain** `magicDestr meleeDestr`. Each was the first of its kind
to do so — the dungeon held exactly one `set1 orn0 VBME` and one `set0 orn0 VBME` door
before v1.1, and two of each after.

**Level 7's three squares** (`level7_changes.png`) — no square byte on the level ever
changes, only the contents of three squares, all in this one pass.

*Two dud Ful Bombs.* A thrown Ful Bomb creates a Fireball explosion whose attack is
exactly the potion's `Power` (`PROJEXPL.C:334` sets `PotionPower` from the thing,
`:437` passes it straight to `F213_EXPLOSION_Create`). The pair at (30,21) had
**Power 0** — a fireball that does nothing. v1.1 sets both to 120. They were the only
two of the eleven placed Ful Bombs at 0; the rest run from 128 to 255. After v1.1 the
only Power-0 potions left in the dungeon are 14 Empty Flasks and 3 Water Flasks, where
the field is unused.

*One Eye of Time removed* from (6,17), a corridor square that also holds a Ful Bomb
(Power 128) and a Rabbit's Foot, leaving one Eye of Time in the dungeon.

*A wall lever retuned* at (16,25): of its two ornament-click sensors, the first — the
one whose effect is local — changed ornament ordinal 5 → 4; the second, which toggles
the teleporter at (15,24), is untouched.

**A fake wall became a real door** at level 11 (23,11) — and that is the level's only
change, ever (`level11_fakewall_to_door.png`). The square goes from `C0` (fake wall,
closed) to `94` (door, east-west, `C4_DOOR_STATE_CLOSED`) and gains a DOOR thing:
`set0 orn4 vertical button`.

The square sits beside a pressure plate at (24,11) that carries **five** type 3 (party)
sensors, every one effect `SET`:

| target | what it is |
|---|---|
| (21,11) | group generator, spawns at (24,16) |
| (27,11) | group generator, spawns at (24,16) |
| (24,12) | door, `set1 orn4`, button |
| (25,11) | door, `set0 orn4`, button |
| **(23,11)** | **fake wall → door, `set0 orn4`, button** |

`SET` opens a fake wall (`MASK0x0004_FAKEWALL_OPEN`) and it also opens a door
(`TIMELINE.C` `F244` returns early on `SET` only when the door is already open), so the
plate does the same job either way. What changed is what the player sees: the invisible
passage west became a visible door matching the one east at (25,11) exactly — same set,
same ornament, same button. The wall at (25,10) carries TEXT 123,
`COWARDS WILL BE HUNTED DOWN AND KILLED`.

### v1.1 → v1.2, seven weeks

Three squares, four bytes: the `DoNotDiscard` bit set on the Sling at level 0 (16,7)
and on both Rocks at level 1 (4,16) and (29,11) — the three objects v1.1 had just
introduced. Without the flag, `F165_DUNGEON_GetDiscardedThing` (reached from
`F166_DUNGEON_GetUnusedThing` when the weapon pool runs dry) can delete a distant
weapon to free a slot, and these are the first sling and the first ammunition a party
can reach. The only others are a Sling on level 2 (29,12) and a Rock on level 6 (13,4),
both of which were already flagged non-discardable in the 1.0 builds.
