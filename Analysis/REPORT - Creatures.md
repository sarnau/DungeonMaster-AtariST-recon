# Creatures

Twenty-seven types, 303 of them placed by hand in 182 groups. Two are never placed at all, and
three of the twenty-seven are the same monster three times over.

## The data

`G243_as_Graphic559_CreatureInfo[27]` sits at graphic 559 offset **676**, 27 records of 26
bytes. The offset falls out of the reverse-declaration layout of graphic 559 and closes on the
known anchors: `G258` at 0, `G257` at 4, `G256` at 260, `G255` at 324, `G254` at 580, ... `G243`
at 676, `G242` at 1378, `G241` at 1394, `G240` at 1448, `G239` at 1450, `G238` at 1682, `G237`
at 1958, `G236` at 3038, `G235` at 3054, `G234` at 3070.

```c
typedef struct {
        unsigned char CreatureAspectIndex;
        unsigned char AttackSoundOrdinal;
        unsigned int  Attributes;              /* size, side attack, prefer back row, attack any champion,
                                                  levitation, non-material, drop fixed possessions, keep
                                                  thrown sharp weapons, see invisible, night vision,
                                                  archenemy, M51 height */
        unsigned int  GraphicInfo;
        unsigned char MovementTicks;           /* 255 = immobile */
        unsigned char AttackTicks;
        unsigned char Defense;
        unsigned char BaseHealth;
        unsigned char Attack;
        unsigned char PoisonAttack;
        unsigned char Dexterity;               /* 1 byte of padding */
        unsigned int  Ranges;                  /* M54 sight, M55 smell, M56 attack */
        unsigned int  Properties;              /* M57 fear resistance, M58 experience, M59 wariness */
        unsigned int  Resistances;             /* M60 fire, M61 poison */
        unsigned int  AnimationTicks;
        unsigned int  WoundProbabilities;      /* head, legs, torso, feet - one nibble each */
        unsigned char AttackType;              /* 1 byte of padding */
} CREATURE_INFO;
```

`G219_as_Graphic558_CreatureAspects[27]` sits at graphic 558 offset **832**, 27 records of 12
bytes, giving the first native bitmap index and the front, side and attack dimensions.

## Colours 9 and 10 are placeholders

Every creature bitmap uses palette entries 9 and 10 as stand-ins.
`F093_xxxx_DUNGEONVIEW_ApplyCreatureReplacementColors` rewrites those two entries per creature
from `G220_as_Graphic558_CreatureReplacementColorSets` at offset **650** - thirteen sets of six
ST colours, one per dungeon brightness level, plus two extra bytes used as palette changes when
the creature is drawn shrunk at D2 and D3:

```c
for (PaletteIndex = 0; PaletteIndex < 6; PaletteIndex++) {
        G021_aaui_Graphic562_Palette_DungeonView[PaletteIndex][ReplacedColor] =
                G220_as_Graphic558_CreatureReplacementColorSets[SetIndex].RGBColor[PaletteIndex];
}
G222_auc_Graphic558_PaletteChanges_Creature_D2[ReplacedColor] = ...D2ReplacementColor;
G221_auc_Graphic558_PaletteChanges_Creature_D3[ReplacedColor] = ...D3ReplacementColor;
```

Defaults are colour 9 from set 8 and colour 10 from set 12; a creature's
`ReplacementColorSetIndices` byte overrides either. Without the substitution the Magenta Worm
is gold and the Demon is flesh-coloured - the rendered plate applies it.

Each creature's bitmaps start at `C446_GRAPHIC_FIRST_CREATURE + FirstNativeBitmapRelativeIndex`
and run front, side, back, attack - whichever of those the `GraphicInfo` word says exist.

## Every creature, every number

| # | creature | mv | atk | def | hp | att | psn | dex | sight | smell | rng | fear | exp | wary | fire | psn | type | size | placed | gen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Giant Scorpion / Scorpion | 8 | 20 | 55 | 150 | 150 | 240 | 55 | 3 | 1 | 1 | 9 | 9 | 2 | 7 | 8 | sharp | full | 4 | 1 |
| 1 | Swamp Slime / Slime Devil | 15 | 32 | 20 | 110 | 80 | 15 | 20 | 2 | 1 | 3 | 10 | 3 | 3 | 4 | 14 | blunt | 1/4 | 7 | 1 |
| 2 | Giggler | 3 | 5 | 50 | 10 | 10 | 0 | 110 | 6 | 3 | 1 | 0 | 1 | 7 | 3 | 2 | normal | 1/4 | 13 | 3 |
| 3 | Wizard Eye / Flying Eye | 10 | 21 | 30 | 40 | 58 | 0 | 80 | 2 | 3 | 3 | 10 | 6 | 9 | 3 | 11 | magic | 1/4 | 17 | 4 |
| 4 | Pain Rat / Hellhound | 9 | 8 | 45 | 101 | 90 | 0 | 65 | 4 | 5 | 1 | IMM | 8 | 5 | 3 | 10 | sharp | 1/2 | 3 | 2 |
| 5 | Ruster | 20 | 18 | 100 | 60 | 30 | 0 | 30 | 2 | 2 | 1 | 3 | 3 | 4 | 8 | 5 | blunt | 1/2 | 4 | 0 |
| 6 | Screamer | 120 | 10 | 5 | 165 | 5 | 0 | 5 | 1 | 1 | 1 | IMM | 0 | 1 | 6 | 7 | psychic | 1/4 | 30 | 2 |
| 7 | Rock / Rockpile | 185 | 15 | 170 | 50 | 40 | 5 | 10 | 3 | 4 | 1 | 12 | 5 | 2 | 14 | 6 | sharp | 1/4 | 13 | 1 |
| 8 | Ghost / Rive | 11 | 16 | 15 | 30 | 55 | 0 | 80 | 3 | 4 | 1 | 6 | 6 | 4 | 12 | IMM | psychic | 1/4 | 10 | 2 |
| 9 | Stone Golem | 21 | 14 | 240 | 120 | 219 | 0 | 35 | 3 | 0 | 1 | IMM | 11 | 3 | IMM | IMM | blunt | full | 5 | 0 |
| 10 | Mummy | 17 | 12 | 25 | 33 | 20 | 0 | 40 | 4 | 2 | 1 | 9 | 4 | 5 | 1 | 8 | blunt | 1/4 | 38 | 1 |
| 11 | Black Flame | **IMM** | 8 | 45 | 80 | 105 | 0 | 60 | 4 | 3 | 1 | 10 | 5 | 5 | IMM | IMM | fire | full | 3 | 11 |
| 12 | Skeleton | 7 | 7 | 22 | 20 | 22 | 0 | 80 | 3 | 0 | 1 | 9 | 5 | 6 | 6 | IMM | sharp | 1/4 | 42 | 5 |
| 13 | Couatl | 5 | 10 | 42 | 39 | 90 | 100 | 88 | 3 | 3 | 1 | 3 | 7 | 5 | 3 | 6 | sharp | full | 5 | 1 |
| 14 | Vexirk | 10 | 20 | 47 | 44 | 75 | 0 | 90 | 5 | 3 | 4 | 5 | 9 | 13 | 5 | 3 | magic | 1/4 | 4 | 0 |
| 15 | Magenta Worm / Worm | 18 | 19 | 72 | 70 | 45 | 35 | 35 | 1 | 10 | 1 | 10 | 5 | 1 | 9 | 11 | sharp | 1/2 | 12 | 5 |
| 16 | Trolin / Ant Man | 13 | 8 | 28 | 20 | 25 | 0 | 41 | 3 | 3 | 1 | 4 | 1 | 2 | 2 | 3 | blunt | 1/4 | 47 | 2 |
| 17 | Giant Wasp / Muncher | 1 | 16 | 180 | 8 | 28 | 20 | 150 | 2 | 4 | 1 | IMM | 9 | 1 | 0 | 0 | sharp | 1/4 | 14 | 4 |
| 18 | Animated Armour / Deth Knight | 14 | 6 | 140 | 60 | 105 | 0 | 70 | 5 | 0 | 1 | IMM | 10 | 7 | IMM | IMM | sharp | 1/4 | 7 | 0 |
| 19 | Materializer / Zytaz | 5 | 18 | 15 | 33 | 61 | 0 | 65 | 8 | 2 | 3 | 7 | 12 | 10 | 5 | IMM | magic | 1/4 | 8 | 1 |
| 20 | Water Elemental | 25 | 25 | 75 | 144 | 66 | 0 | 50 | 1 | 3 | 1 | 7 | 6 | 7 | 10 | 14 | blunt | full | 2 | 1 |
| 21 | Oitu | 7 | 15 | 33 | 77 | 130 | 0 | 60 | 2 | 5 | 1 | 6 | 9 | 6 | 5 | 8 | sharp | full | 7 | 3 |
| 22 | Demon | 10 | 14 | 68 | 100 | 100 | 0 | 75 | 4 | 3 | 4 | IMM | 13 | 11 | 5 | 10 | blunt | 1/4 | 6 | 0 |
| **23** | **Lord Chaos** | 12 | 22 | 255 | 180 | 210 | 0 | 130 | 9 | 3 | 6 | 3 | 15 | 15 | 11 | IMM | magic | full | 1 | 0 |
| 24 | Red Dragon | 13 | 28 | 110 | **255** | **255** | 0 | 70 | 5 | 6 | 3 | 7 | 15 | 11 | 12 | 6 | sharp | full | 1 | 0 |
| **25** | **Lord Order** | 12 | 22 | 255 | 180 | 210 | 0 | 130 | 9 | 3 | 6 | 3 | 15 | 15 | 11 | IMM | magic | full | **0** | 0 |
| **26** | **Grey Lord** | 12 | 22 | 255 | 180 | 210 | 0 | 130 | 9 | 3 | 6 | 3 | 15 | 15 | 11 | IMM | magic | full | **0** | 0 |

## Three creatures that are one creature

```
23 Lord Chaos    attr 38AA  gfx 0038   mv 12  atk 22  def 255  hp 180  att 210  dex 130  rng 6369
25 Lord Order    attr 38AA  gfx 0000   mv 12  atk 22  def 255  hp 180  att 210  dex 130  rng 6369
26 Grey Lord     attr 38AA  gfx 0000   mv 12  atk 22  def 255  hp 180  att 210  dex 130  rng 6369
```

Identical in all twenty-six bytes **except the GraphicInfo word**, which for Lord Order and the
Grey Lord is zero - they have a front bitmap and nothing else: no side view, no back view, no
attack frame. They can only ever be seen head on.

Neither is placed anywhere in the dungeon and no generator makes one - 0 groups, 0 spawners.
But both appear in level 12's allowed-creature list, so their graphics are loaded with the
level. They exist only as what Lord Chaos becomes when the Firestaff is used on him.

Attributes `0x38AA` sets `MASK0x2000_ARCHENEMY`, and `GROUP1.C` tests that flag twice: to
abandon processing the creature's events once `G302_B_GameWon` is set, and to count the
Fluxcages around it.

## Where they are allowed to be

Every map carries a short list of allowed creature types, and `F096` loads only those
creatures' graphics. That same list is what `F139_aqzz_DUNGEON_IsCreatureAllowedOnMap` tests -
so a creature carried through a teleporter onto a map that does not list it is destroyed on
arrival.

Nineteen of the twenty-seven appear on exactly one level. Only four are allowed on three: the
Giggler (7, 9, 10), the Screamer (1, 3, 4), the Skeleton (5, 7, 9) and the Giant Wasp
(3, 5, 10). The Mummy is the only one on four (1, 2, 3, 7).

The commonest creature is the Trolin at 47, then the Skeleton at 42, the Mummy at 38 and the
Screamer at 30. **There is exactly one Lord Chaos and exactly one Red Dragon in the game.**

Five types have no generator at all and exist only where the designers put them: the Ruster,
the Stone Golem, the Vexirk, the Animated Armour and the Demon - plus the three Lords and the
Dragon.

## Odd numbers

- `MovementTicks` 255 means immobile and `GROUP1.C` refuses the move outright. **Only the Black
  Flame is.** The Screamer (120) and the Rock (185) are not immobile, merely almost.
- Defense 255 belongs to the three Lords; the next highest is the Stone Golem at 240.
- The Red Dragon is the only creature with both `BaseHealth` and `Attack` at 255.
- The Giant Wasp has Dexterity 150 and Defense 180 but `BaseHealth` **8** - very hard to hit,
  and dies to one blow.
- Only six creatures carry a poison attack: the Giant Scorpion (240), the Couatl (100), the
  Magenta Worm (35), the Giant Wasp (20), the Swamp Slime (15) and the Rock (5).
- Nine of the twenty-seven can attack without closing: the Swamp Slime, Wizard Eye,
  Materializer and Red Dragon at range 3, the Vexirk and Demon at 4, and the three Lords at 6.
- Fear resistance 15 is `C15_IMMUNE_TO_FEAR`, and six creatures have it: the Pain Rat, Screamer,
  Stone Golem, Giant Wasp, Animated Armour and Demon.

## How the eight unnamed types were established

`DEFS.H` names only 19 of the 27 creature types as `#define` constants. The other eight names appear
only in source *comments* - the attack-type lists in `DEFS.H` and the `BUG0_04` note in `DUNVIEW.C`:

- psychic attack: *Ghost / Rive*, Screamer
- blunt attack: Demon, *Mummy*, *Ruster*, Stone Golem, Swamp Slime, Trolin / Ant Man, *Water Elemental*
- sharp attack: Animated Armour, *Couatl*, *Giant Scorpion*, *Giant Wasp / Muncher*, Magenta Worm,
  *Oitu*, Pain Rat, Red Dragon, Rockpile, Skeleton

That is exactly eight names not covered by a `#define`, so the name *set* is fixed by the source. Two
of the eight are then pinned to a specific type index by the dungeon data itself. `BUG0_04` says the
Giant Wasp's side bitmap borrows colour 10 *"on map 3 ... from Magenta Worm, on map 5 ... from Wizard
Eye and on map 10 ... from Water Elemental"*. The per-map allowed-creature lists read out of
`DUNGEON.DAT` are:

```
L3  [7, 8, 15, 17, 10, 6]      L5  [17, 3, 12]      L10 [17, 2, 16, 20]
```

Type 17 is present on exactly maps 3, 5 and 10 and nowhere else -> **17 = Giant Wasp**. Those three
maps contain type 15 (Magenta Worm), type 3 (Wizard Eye) and type 20 respectively, and the comment
says the third is the Water Elemental -> **20 = Water Elemental**. Type 20 is also last in map 10's
list, which is what the colour rule the comment describes requires. The same passage's claim that Lord
Chaos borrows the Demon's colours checks out too: `L12 [11, 25, 26, 23, 22]` ends with 22 = Demon.

The other six follow unambiguously from the artwork - a scorpion, a shelled rust-monster, a ghost, a
mummy, a winged serpent and a spider - against the six remaining names.

### The AttackType column proves it independently

`DEFS.H` documents each `C0..C7_ATTACK_*` constant with the list of creatures that cause it. Decoding
`AttackType` from the table at offset 676 and comparing against those six lists gives **27 of 27 exact
matches** - every creature lands in the bucket the comments say it should. That confirms the table
offset and, separately, the six names inferred from artwork: Ruster and Mummy fall in `blunt`, Ghost /
Rive in `psychic`, Giant Scorpion, Couatl, Giant Wasp and Oitu in `sharp`, Water Elemental in `blunt`.
Nothing had to be forced.

*(Merged from the former `REPORT - Sensors and creatures.md` and `REPORT - Creature info.md`.)*
