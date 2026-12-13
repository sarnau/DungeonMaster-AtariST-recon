# Dungeon Master — the armour

![armour](armour.png)

Data extracted from `DM v1.2 English/files/GRAPHICS.DAT` and `DUNGEON.DAT`; code references are to the
ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_armour.py](render_armour.py) · extractor: [armour_data.py](armour_data.py) ·
tables: [armour.csv](armour.csv), [armour_placed.csv](armour_placed.csv).

## Four bytes, and only one of them matters

```c
typedef struct {                        typedef struct {
        THING Next;                             unsigned char Weight;
        unsigned int Type         :7;           unsigned char Defense;
        unsigned int DoNotDiscard :1;           unsigned char Attributes;   /* + 1 padding byte */
        unsigned int Cursed       :1;   } ARMOUR_INFO;      /* 58 x 4 bytes at 1450 of graphic 559 */
        unsigned int ChargeCount  :4;
        unsigned int Broken       :1;   #define MASK0x0080_IS_A_SHIELD   0x0080
        unsigned int Unreferenced :2;   #define MASK0x0007_SHARP_DEFENSE 0x0007   /* bits 6-3 unused */
} ARMOUR;          /* 4 bytes */
```

Unlike a weapon, armour has no `Class`, no `Strength` and no action set except the shields'. The whole
of what a piece of armour does is **one `Defense` byte and three bits of sharp resistance**.

Not one of the 121 pieces of armour in the dungeon is `Cursed` or `Broken`, none carries a charge, and
every single one has `DoNotDiscard` set. The three flags exist and Dungeon Master never uses them.

## All fifty-eight

| name | worn on | weight | defence | sharp | vs sharp | in a chest | in dungeon | special |
|---|---|---|---|---|---|---|---|---|
| HELM OF DARC | head | 35 | 76 | 4 | 76 | yes | 1 | — |
| HELM OF LYTE | head | 17 | 62 | 5 | 69 | yes | 1 | — |
| DEXHELM | head | 14 | 54 | 6 | 67 | yes | **never placed** | dexterity +10 |
| ARMET | head | 19 | 40 | 7 | 55 | yes | 1 | — |
| CASQUE 'N COIF | head | 16 | 25 | 6 | 31 | yes | 2 | — |
| BASINET | head | 15 | 20 | 5 | 22 | yes | 1 | — |
| HELMET | head | 14 | 17 | 5 | 19 | yes | 3 | — |
| BEZERKER HELM | head | 11 | 12 | 5 | 13 | yes | 3 | — |
| CROWN OF NERRA | head | 6 | 5 | 4 | 5 | yes | 1 | wisdom +10 |
| CALISTA | head | 4 | 1 | 4 | 1 | yes | 1 | — |
| PLATE OF DARC | torso | 141 | 160 | 4 | 160 | no | 1 | — |
| PLATE OF LYTE | torso | 108 | 125 | 4 | 125 | no | 1 | — |
| MITHRAL AKETON | torso | 52 | 70 | 7 | 96 | yes | 1 | — |
| TORSO PLATE | torso | 120 | 65 | 4 | 65 | no | 2 | — |
| FLAMEBAIN | torso | 57 | 60 | 7 | 82 | yes | 1 | anti-fire +12 |
| MAIL AKETON | torso | 65 | 35 | 5 | 39 | yes | 4 | — |
| LEATHER JERKIN | torso | 6 | 17 | 3 | 14 | yes | 8 | — |
| ELVEN DOUBLET | torso | 3 | 11 | 2 | 8 | yes | 3 | — |
| TUNIC | torso | 5 | 9 | 1 | 5 | yes | 3 | — |
| GHI | torso | 5 | 8 | 1 | 5 | yes | 1 | — |
| FINE ROBE | torso | 3 | 7 | 1 | 4 | yes | 1 | — |
| KIRTLE | torso | 4 | 6 | 1 | 3 | yes | 1 | — |
| ROBE | torso | 4 | 5 | 0 | 2 | yes | 2 | — |
| SILK SHIRT | torso | 2 | 4 | 0 | 2 | yes | 3 | — |
| HALTER | torso | 2 | 3 | 3 | 2 | yes | 2 | — |
| POLEYN OF DARC | legs | 90 | 101 | 4 | 101 | no | 1 | — |
| POLEYN OF LYTE | legs | 72 | 90 | 4 | 90 | no | 1 | — |
| POWERTOWERS | legs | 81 | 88 | 4 | 88 | no | **never placed** | strength +10 |
| LEG PLATE | legs | 80 | 56 | 4 | 56 | no | 1 | — |
| MITHRAL MAIL | legs | 41 | 55 | 7 | 75 | yes | 1 | — |
| LEG MAIL | legs | 53 | 35 | 5 | 39 | yes | 2 | — |
| LEATHER PANTS | legs | 8 | 20 | 3 | 17 | yes | 10 | — |
| ELVEN HUKE | legs | 3 | 13 | 2 | 9 | yes | 2 | — |
| BLUE PANTS | legs | 6 | 12 | 2 | 9 | yes | 3 | — |
| GHI TROUSERS | legs | 5 | 9 | 1 | 5 | yes | 2 | — |
| FINE ROBE | legs | 3 | 7 | 1 | 4 | yes | 1 | — |
| GUNNA | legs | 5 | 7 | 1 | 4 | yes | 3 | — |
| ROBE | legs | 4 | 5 | 0 | 2 | yes | 2 | — |
| TABARD | legs | 4 | 5 | 1 | 3 | yes | 2 | — |
| BARBARIAN HIDE | legs | 3 | 4 | 1 | 2 | yes | 2 | — |
| GREAVE OF DARC | feet | 31 | 60 | 5 | 67 | yes | 1 | — |
| GREAVE OF LYTE | feet | 24 | 50 | 5 | 56 | yes | 1 | — |
| FOOT PLATE | feet | 28 | 37 | 5 | 41 | yes | 2 | — |
| HOSEN | feet | 16 | 30 | 6 | 37 | yes | 3 | — |
| LEATHER BOOTS | feet | 16 | 25 | 4 | 25 | yes | 6 | — |
| SUEDE BOOTS | feet | 14 | 20 | 3 | 17 | yes | 4 | — |
| BOOTS OF SPEED | feet | 3 | 16 | 2 | 12 | yes | 4 | one movement tick faster |
| ELVEN BOOTS | feet | 4 | 13 | 2 | 9 | yes | 2 | maximum load +1/16 |
| SANDALS | feet | 6 | 5 | 2 | 3 | yes | 8 | — |
| CLOAK OF NIGHT | neck/torso | 4 | 10 | 1 | 6 | yes | 1 | dexterity +8, in the torso slot **or** on the neck |
| CAPE | neck/torso | 3 | 5 | 1 | 3 | yes | **never placed** | — |
| SHIELD OF DARC | shield | 40 | 100 | 4 | 100 | no | 1 | — |
| SHIELD OF LYTE | shield | 30 | 85 | 4 | 85 | no | 1 | — |
| LARGE SHIELD | shield | 34 | 56 | 4 | 56 | no | 2 | — |
| SMALL SHIELD | shield | 21 | 35 | 4 | 35 | no | 1 | — |
| WOODEN SHIELD | shield | 14 | 20 | 3 | 17 | no | 1 | — |
| HIDE SHIELD | shield | 10 | 16 | 2 | 12 | no | 1 | — |
| BUCKLER | shield | 11 | 22 | 5 | 24 | yes | 1 | — |

Weight is in tenths of a kilogram. *vs sharp* is the defence after `F143`'s rescaling, below.

## Sharp defence

```c
unsigned int F143_mzzz_DUNGEON_GetArmourDefense(ARMOUR_INFO* info, BOOLEAN useSharpDefense) {
        unsigned int defense = info->Defense;
        if (useSharpDefense)
                defense = F030_aaaW_MAIN_GetScaledProduct(defense, 3,
                                M07_GET(info->Attributes, MASK0x0007_SHARP_DEFENSE) + 4);
        return defense;
}
```

which is `defense * (sharp + 4) / 8`. **Sharp 4 is the neutral point** — the armour behaves identically
against a blade and a club. Below it the piece is worse: SILK SHIRT at sharp 0 keeps half its value.
Above it, better: MITHRAL AKETON at sharp 7 turns 70 into 96 and ARMET turns 40 into 55.

Nothing with sharp 3 or below reaches a defence above 20, and **every plate piece sits at exactly sharp
4**, so cloth and leather are always the losers against a blade and plate never is.

Sharp attacks come from ten creatures — the scorpions, worms, skeletons, deth knights, couatls and the
dragon among them — and from every non-explosion projectile.

## What actually stops a blow

A creature does not attack a champion, it attacks a **location** on a champion.
`F313_xxxx_CHAMPION_GetWoundDefense(championIndex, woundIndex)` is computed per wound index — 0 ready
hand, 1 action hand, 2 head, 3 torso, 4 legs, 5 feet:

```c
defense  = M02_RANDOM((vitality >> 3) + 1);
if (useSharpDefense) defense >>= 1;
defense += champion->ActionDefense + champion->ShieldDefense + Party.ShieldDefense;

for (slot = READY_HAND; slot <= ACTION_HAND; slot++)
        if (that slot holds an ARMOUR with MASK0x0080_IS_A_SHIELD)
                defense += ((F312_GetStrength(championIndex, slot)
                             + F143_GetArmourDefense(shieldInfo, useSharpDefense))
                            * G050_auc_Graphic562_WoundDefenseFactor[woundIndex])
                           >> ((slot == woundIndex) ? 4 : 5);

if (woundIndex > ACTION_HAND && the piece worn there is ARMOUR)
        defense += F143_GetArmourDefense(that piece, useSharpDefense);     /* ONLY that piece */

if (that location is already wounded) defense -= 8 + M04_RANDOM(4);
if (partyIsSleeping) defense >>= 1;
return F026_a003_MAIN_GetBoundedValue(0, defense >> 1, 100);
```

Three consequences worth stating plainly:

- **A PLATE OF DARC does nothing whatsoever for a bite on the legs.** Only the piece on the struck
  location is added. Armour in Dungeon Master is six independent defences, not one total.
- **A shield's contribution scales with the champion's STRENGTH**, which no worn piece does — a shield
  in a weak champion's hand is worth much less than the same shield in a strong one's.
- The whole sum is then halved and capped at 100.

`G050_auc_Graphic562_WoundDefenseFactor = { 5, 5, 4, 6, 3, 1 }`

So a shield is worth most against a torso hit (6) and almost nothing against a hit on the feet (1), and
it is worth twice as much (`>> 4` rather than `>> 5`) defending the very hand that is holding it.

## The seven pieces that do something else

| piece | slot | effect | where |
|---|---|---|---|
| POWERTOWERS | legs | strength +10 | `F299` statistic modifiers |
| CROWN OF NERRA | head | wisdom +10 | `F299` statistic modifiers |
| DEXHELM | head | dexterity +10 | `F299` statistic modifiers |
| FLAMEBAIN | torso | anti-fire +12 | `F299` statistic modifiers |
| CLOAK OF NIGHT | neck/torso | dexterity +8, in the torso slot **or** on the neck | `F299` statistic modifiers |
| ELVEN BOOTS | feet | maximum load + 1/16 | `F309_awzz_CHAMPION_GetMaximumLoad` |
| BOOTS OF SPEED | feet | one movement tick faster | `F310_AA08_CHAMPION_GetMovementTicks` |

The first five go through `F299`, the same statistic-modifier path as the magic weapons and the
jewellery, and all five are recognised by **icon index** rather than by armour type. CLOAK OF NIGHT is
checked twice, once for the torso slot and once for the neck, which makes it the only object in the
game with two separate entries in that function — and the only way to wear the same bonus twice.

ELVEN BOOTS and BOOTS OF SPEED are not modifiers at all. They are two hard-coded icon comparisons
buried in the load and movement functions, which is why neither shows anything in the inventory.

## Nineteen bitmaps for fifty-eight pieces

| aspect | graphic | size | pieces |
|---|---|---|---|
| 7 | 368 | 64×16 | ELVEN DOUBLET, ELVEN HUKE |
| 8 | 369 | 80×24 | LEATHER BOOTS |
| 9 | 370 | 32×20 | BEZERKER HELM, HELMET, BASINET, CASQUE 'N COIF |
| 10 | 371 | 80×20 | WOODEN SHIELD, LARGE SHIELD, SHIELD OF LYTE, SHIELD OF DARC |
| 19 | 380 | 64×21 | MAIL AKETON, LEG MAIL, MITHRAL AKETON, MITHRAL MAIL, HOSEN, FLAMEBAIN |
| 20 | 381 | 64×25 | TORSO PLATE, PLATE OF LYTE, PLATE OF DARC |
| 22 | 383 | 64×26 | LEG PLATE, POLEYN OF LYTE, POLEYN OF DARC, POWERTOWERS |
| 23 | 384 | 64×16 | CAPE, CLOAK OF NIGHT, BARBARIAN HIDE, LEATHER JERKIN, LEATHER PANTS |
| 24 | 385 | 64×16 | ROBE, ROBE, FINE ROBE, FINE ROBE, SILK SHIRT, TABARD, GHI, GHI TROUSERS |
| 29 | 390 | 80×24 | SUEDE BOOTS |
| 52 | 413 | 48×20 | ARMET, HELM OF LYTE, HELM OF DARC, DEXHELM |
| 53 | 414 | 32×14 | CALISTA, CROWN OF NERRA |
| 54 | 415 | 64×23 | BUCKLER, HIDE SHIELD, SMALL SHIELD |
| 55 | 416 | 48×16 | SANDALS |
| 56 | 417 | 64×25 | FOOT PLATE, GREAVE OF LYTE, GREAVE OF DARC |
| 57 | 418 | 48×25 | ELVEN BOOTS |
| 69 | 430 | 64×18 | KIRTLE, GUNNA, BLUE PANTS, TUNIC |
| 81 | 442 | 48×28 | BOOTS OF SPEED |
| 84 | 445 | 64×17 | HALTER |

## Where it all is

| level | count | armour |
|---|---|---|
| 0 | 60 | BARBARIAN HIDE ×2, BEZERKER HELM, BLUE PANTS ×3, CLOAK OF NIGHT, ELVEN BOOTS, ELVEN DOUBLET ×2, ELVEN HUKE, GHI, GHI TROUSERS, GUNNA ×3, HALTER ×2, HIDE SHIELD, HOSEN, KIRTLE, LEATHER BOOTS ×4, LEATHER JERKIN ×5, LEATHER PANTS ×6, MAIL AKETON, ROBE ×4, SANDALS ×8, SILK SHIRT ×3, SUEDE BOOTS ×3, TABARD ×2, TUNIC ×3 |
| 1 | 6 | BUCKLER, ELVEN DOUBLET, GHI TROUSERS, LEATHER BOOTS ×2, LEATHER PANTS |
| 2 | 13 | BEZERKER HELM ×2, ELVEN HUKE, FINE ROBE ×2, HELMET, LEATHER JERKIN ×2, LEATHER PANTS ×2, MAIL AKETON, SUEDE BOOTS, WOODEN SHIELD |
| 3 | 7 | BASINET, ELVEN BOOTS, HOSEN, LEATHER JERKIN, LEATHER PANTS, LEG MAIL, SMALL SHIELD |
| 4 | 7 | CASQUE 'N COIF, HELMET ×2, HOSEN, LARGE SHIELD, LEG MAIL, MAIL AKETON |
| 5 | 6 | CASQUE 'N COIF, LARGE SHIELD, MAIL AKETON, MITHRAL AKETON, MITHRAL MAIL, TORSO PLATE |
| 6 | 3 | BOOTS OF SPEED, CROWN OF NERRA, FLAMEBAIN |
| 7 | 0 | *nothing* |
| 8 | 0 | *nothing* |
| 9 | 6 | ARMET, BOOTS OF SPEED, FOOT PLATE, LEG PLATE, SHIELD OF LYTE, TORSO PLATE |
| 10 | 5 | BOOTS OF SPEED, FOOT PLATE, GREAVE OF LYTE, PLATE OF LYTE, POLEYN OF LYTE |
| 11 | 7 | BOOTS OF SPEED, GREAVE OF DARC, HELM OF DARC, HELM OF LYTE, PLATE OF DARC, POLEYN OF DARC, SHIELD OF DARC |
| 12 | 0 | *nothing* |
| 13 | 1 | CALISTA |

Sixty of the 121 pieces are on level 0 — the twenty-four champions' starting kits. Levels 7, 8 and 12
have no armour at all.

## Odd corners

- **`DUNGEON.DAT` holds 121 ARMOUR records and every single one is placed** — armour is the only object
  type with no spare record *in the file* (weapons keep one free ROCK, potions a free DES POTION, junk
  two LOCK PICKS). It makes no difference in play: at load time `STARTND2` pads every thing type from
  `G236_auc_Graphic559_AdditionalThingCounts`, and armour gets the largest padding of all — **+120**,
  against +140 for junk, +100 for weapons and +5 for potions. The game runs with 241 armour records,
  120 of them free.
- **CAPE, DEXHELM and POWERTOWERS are fully defined and do not exist.** Name, icon, floor bitmap,
  weight, defence, and in two cases a +10 statistic bonus — and not one of the three appears anywhere in
  the dungeon. They are Chaos Strikes Back items whose definitions shipped with the first game.
- ROBE and FINE ROBE each occupy **two** armour types, one for the torso and one for the legs, with
  different icons and identical statistics. The object-name list holds each name twice.
- **The BUCKLER is the only shield that will go inside a chest** — it is the only one whose
  `AllowedSlots` carries bit `0x0400`. The other six carry `MASK0x0200_HANDS`, and no entry in
  `G038_ai_Graphic562_SlotMasks` is `0x0200`, so that bit is never tested by anything at all. Hands and
  backpack accept any object regardless, which is what makes the difference invisible in play.
- The plate torso and leg pieces — TORSO PLATE, LEG PLATE, the LYTE and DARC plates, and POWERTOWERS —
  carry only their one worn-slot bit and nothing else, so they cannot be put in a chest either.
- **PLATE OF DARC is the heaviest object in the game** at 14.1 kg, and also the best defence at 160.
  The lightest armour is the HALTER at 0.2 kg for 3 points. CALISTA has a defence of 1, the lowest in
  the game, at sharp 4 — exactly as useless against a blade as against a club.
- **Shields are the only armour with an action set**: 41, BLOCK then HIT at minimum Fight level 2. HIT
  is the only melee action in the game delivered by something that is not a weapon.

