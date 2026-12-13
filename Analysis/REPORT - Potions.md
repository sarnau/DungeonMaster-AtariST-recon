# Dungeon Master — the potions

![potions](potions.png)

Data extracted from `DM v1.2 English/files/DUNGEON.DAT` and `GRAPHICS.DAT`; code references are to
the ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_potions.py](render_potions.py) · extractors: [potion_data.py](potion_data.py),
[spell_data.py](spell_data.py) · tables: [potions.csv](potions.csv), [potions_placed.csv](potions_placed.csv).

## Four bytes

```c
typedef struct {
        THING Next;
        unsigned int Power        :8;   /* 0..255 */
        unsigned int Type         :7;
        unsigned int DoNotDiscard :1;
} POTION;
```

That is the whole thing. There is no weight field and no name — `F140_yzzz_DUNGEON_GetObjectWeight`
hard-codes potion weight (3 for anything in a flask, 1 for an EMPTY FLASK), and the name comes from
the shared object-name list in graphic 556 indexed by `ObjectInfo[].Type`, which doubles as the icon
index.

Filling or emptying a flask therefore changes the champion's load by exactly 0.2 kg, and every piece
of code that brews, fills or drinks measures the weight before and after and adjusts `Load` by the
difference.

**All fifty-five potions placed in the dungeon have `DoNotDiscard` set** — not one of them can be
taken by the engine's garbage collector.

## The twenty-one types

| # | name | icon | aspect | drinkable | brewed by | placed | levels |
|---|---|---|---|---|---|---|---|
| 0 | MON POTION | 148 | 67 | no | — | **0** | — |
| 1 | UM POTION | 149 | 67 | no | — | **0** | — |
| 2 | DES POTION | 150 | 67 | no | — | **0** | — |
| 3 | VEN POTION | 151 | 67 | no | `ZO VEN` | 8 | 4, 5, 6, 10, 11 |
| 4 | SAR POTION | 152 | 67 | no | — | **0** | — |
| 5 | ZO POTION | 153 | 67 | no | — | **0** | — |
| 6 | ROS POTION | 154 | 2 | yes | `OH BRO ROS` | 1 | 5 |
| 7 | KU POTION | 155 | 2 | yes | `FUL BRO KU` | 1 | 4 |
| 8 | DANE POTION | 156 | 2 | yes | `YA BRO DAIN` | 1 | 4 |
| 9 | NETA POTION | 157 | 2 | yes | `YA BRO NETA` | 1 | 3 |
| 10 | BRO POTION | 158 | 2 | yes | `VI BRO` | 2 | 4, 5 |
| 11 | MA POTION | 159 | 2 | yes | `YA` | **0** | — |
| 12 | YA POTION | 160 | 2 | yes | `YA BRO` | 4 | 1, 7, 11 |
| 13 | EE POTION | 161 | 2 | yes | `ZO BRO RA` | **0** | — |
| 14 | VI POTION | 162 | 2 | yes | `VI` | 5 | 5, 8, 11 |
| 15 | WATER FLASK | 163 | 2 | yes | — | 4 | 5, 6, 9, 11 |
| 16 | KATH BOMB | 164 | 68 | no | — | **0** | — |
| 17 | PEW BOMB | 165 | 68 | no | — | **0** | — |
| 18 | RA BOMB | 166 | 68 | no | — | **0** | — |
| 19 | FUL BOMB | 167 | 68 | no | — | 12 | 4, 6, 7, 9, 10, 11 |
| 20 | EMPTY FLASK | 195 | 80 | no | — | 16 | 0, 1, 2, 3, 6, 8 |

**Eight of the twenty-one can never exist in Dungeon Master.** MON, UM, DES, SAR and ZO POTION and the
KATH, PEW and RA BOMB are brewed by no spell and placed nowhere. MA POTION and EE POTION are also never
placed, but `YA` and `ZO BRO RA` will make them.

Six of those eight have no artwork either: icons 148, 149 and 150 (MON, UM, DES) and 164, 165 and 166
(KATH, PEW, RA BOMB) are blank 16×16 tiles in graphics 46 and 47. SAR and ZO POTION do have their own
blue-flask icons, drawn and never used.

## On the floor there are only four pictures

`G209_as_Graphic558_ObjectAspects[85]`, at offset 1642 of graphic 558, gives every object one bitmap for
the dungeon view:

| aspect | graphic | size | used by |
|---|---|---|---|
| 2 | 363 | 16×18 | every drinkable potion — ROS, KU, DANE, NETA, BRO, MA, YA, EE, VI, WATER FLASK |
| 67 | 428 | 16×18 | the six rune potions — MON, UM, DES, VEN, SAR, ZO |
| 68 | 429 | 16×17 | the four bombs — KATH, PEW, RA, FUL |
| 80 | 441 | 16×18 | the EMPTY FLASK |

So a flask lying on the dungeon floor tells you only which family it belongs to. You have to pick it up
to learn anything more.

## Strength is a rune, and only a priest can read it

`F342_xxxx_INVENTORY_DrawPanel_Object` builds the description string for a potion like this:

```c
if ((ThingType == C08_THING_TYPE_POTION) && (IconIndex != C163_ICON_POTION_WATER_FLASK)
    && (F303_AA09_CHAMPION_GetSkillLevel(inventoryChampion, C02_SKILL_PRIEST) > 1)) {
        String[0] = '_' + Potion->Power / 40;
        String[1] = ' '; String[2] = '\0';
        strcat(String, ObjectNames[IconIndex]);
}
```

Character 95 is a plain underscore; 96 to 101 are the six power runes of the spell system — the same
glyphs, from the same font. So a potion reads `ON VI POTION` or `PAL YA POTION`, with its strength drawn
as a rune in front of the name.

| Power | 0–39 | 40–79 | 80–119 | 120–159 | 160–199 | 200–239 | 240–255 |
|---|---|---|---|---|---|---|---|
| shown as | `_` | LO | UM | ON | EE | PAL | MON |

Two things fall out of that one line:

- The rune only appears if the champion whose inventory is open has **Priest level 2 or better**. At
  Priest 1 a potion shows no strength at all, which is the game's way of saying you cannot judge it.
- **BUG0_49** — the exception is written for the WATER FLASK, not the EMPTY FLASK. Drinking a potion
  sets `Type` to EMPTY FLASK but never clears `Power`, so an emptied flask keeps displaying the rune of
  whatever it last held; a flask that was always empty shows a stray underscore.

## Brewing

`F412_xxxx_MENUS_GetChampionSpellCastResult`, for a spell of kind `C1_SPELL_KIND_POTION`:

```c
Potion->Type  = M68_SPELL_TYPE(spell);
Potion->Power = M03_RANDOM(16) + (powerSymbolOrdinal * 40);
```

So the power rune you cast with is exactly the rune the potion then displays: a LO potion is 40–55, a
MON potion 240–255. The spell needs an EMPTY FLASK in a hand — `F411` scans the action hand first, then
the ready hand — and the flask object itself is reused, not consumed.

## Drinking — `F349_dzzz_INVENTORY_ProcessCommand70_ClickOnMouth`

The very first check is the slot mask:

```c
if (!M07_GET(G237_as_Graphic559_ObjectInfo[...].AllowedSlots, MASK0x0001_MOUTH)) return;
```

Ten types carry the mouth bit. The other eleven — the six rune potions, the four bombs and the empty
flask — simply cannot be drunk; there is no "nothing happens" path, the function returns before it
looks at the type at all.

Two derived quantities do most of the work:

```c
adjusted = Power / 25 + 8;                                   /* 8..18 */
counter  = ((511 - Power) / (32 + (Power + 1) / 8)) >> 1;     /* 6 at LO, 3 at ON, 2 at MON */
```

| potion | effect |
|---|---|
| ROS POTION | dexterity += Power/25 + 8 |
| KU POTION | strength += Power/35 + 5 |
| DANE POTION | wisdom += Power/25 + 8 |
| NETA POTION | vitality += Power/25 + 8 |
| BRO POTION | cures poison (F323), Power ignored |
| MA POTION | stamina += min(missing, MaximumStamina / counter) |
| YA POTION | shield defense += adjusted * 1.5, (v*v) ticks |
| EE POTION | mana = min(900, current + adjusted + (adjusted - 8)) |
| VI POTION | health += MaximumHealth / counter, then heals wounds |
| WATER FLASK | water += 1600, capped at 2048 |

`counter` is a divisor, so VI and MA restore `Maximum / counter`: half a bar from a MON potion, a sixth
from a LO one. The KU POTION is the mean one — `Power/35 + 5` gives 5 to 12 points where the other three
statistic potions give 8 to 18. Strength is the expensive statistic.

`F348_xxxx_INVENTORY_AdjustStatisticCurrentValue` then applies diminishing returns, and this is one of
the few places where the versions differ sharply:

| version | cap | above 120 | above the second threshold |
|---|---|---|---|
| 1.0a / 1.0b | 255 | — | — |
| 1.1 | 250 | halved, then +1 | halved again above 180 |
| 1.2 and later | **170** | halved, then +1 | halved again above **150** |

VI is the only potion that touches `Wounds`, and it clears them by ANDing the wound mask with a random
word `max(1, Power/42)` times, retrying up to ten times until at least one wound actually goes.

Whatever it was, the flask becomes an EMPTY FLASK afterwards and can be filled again.

## Throwing — the two potions with an action

VEN POTION and FUL BOMB are the only potions with a non-zero `ActionSetIndex`, and both use set 42: a
single THROW action, skill Throw, 5 experience, no stamina cost, no cooldown. On impact `PROJEXPL.C`
substitutes an explosion and uses the potion's own `Power` as the attack value:

```c
switch (((POTION*)thing)->Type) {
        case C03_POTION_VEN_POTION: ExplosionThing = C0xFF87_THING_EXPLOSION_POISON_CLOUD; goto ...;
        case C19_POTION_FUL_BOMB:   ExplosionThing = C0xFF80_THING_EXPLOSION_FIREBALL;
                RemovePotion = TRUE;
                PotionPower  = ((POTION*)thing)->Power;
}
...
ExplosionAttack = PotionPower;      /* not the projectile's kinetic energy */
```

A thrown VEN POTION is therefore the `OH VEN` spell and a FUL BOMB is `FUL IR`, at a strength written
into the dungeon rather than rolled from the caster. The potion object is destroyed and the flask is not
recovered. The twelve FUL BOMBs run from power 120 to 255; the ones at 255 hit as hard as a MON `FUL IR`
from an archmage.

VEN POTION is the only object in the game that is both undrinkable and throwable, and `ZO VEN` is the
only spell that makes something the caster cannot use on themselves.

## Water

There is no spell that makes a WATER FLASK. The only source is a fountain — `F377` in COMMAND.C, when
the party is facing one and you click the wall with something in the leader's hand:

```c
if ((IconIndex >= C008_ICON_JUNK_WATER) && (IconIndex <= C009_ICON_JUNK_WATERSKIN)) {
        Junk->ChargeCount = 3;                       /* full */
} else if (IconIndex == C195_ICON_POTION_EMPTY_FLASK) {
        ((POTION*)Junk)->Type = C15_POTION_WATER_FLASK;
} else goto ordinary_wall_touch;
```

A WATER FLASK is worth 1600 water, capped at 2048; a waterskin holds three charges of 800 each.

## Where they are

| level | count | potions |
|---|---|---|
| 0 | 1 | EMPTY FLASK |
| 1 | 7 | YA ON (chest), YA ON (chest), EMPTY FLASK (chest), EMPTY FLASK (creature), EMPTY FLASK, EMPTY FLASK, EMPTY FLASK |
| 2 | 2 | EMPTY FLASK, EMPTY FLASK |
| 3 | 4 | NETA ON, EMPTY FLASK, EMPTY FLASK, EMPTY FLASK |
| 4 | 8 | VEN MON, VEN ON (creature), VEN ON, VEN LO, KU ON, DANE ON, BRO UM (chest), FUL BOMB ON (chest) |
| 5 | 5 | VEN LO, ROS ON, BRO UM, VI ON, WATER FLASK (chest) |
| 6 | 7 | VEN MON, WATER FLASK, FUL BOMB MON, EMPTY FLASK, EMPTY FLASK, EMPTY FLASK, EMPTY FLASK |
| 7 | 5 | YA ON (chest), FUL BOMB PAL, FUL BOMB ON, FUL BOMB ON, FUL BOMB ON |
| 8 | 4 | VI PAL, VI ON, VI LO, EMPTY FLASK |
| 9 | 3 | WATER FLASK, FUL BOMB PAL, FUL BOMB ON |
| 10 | 3 | VEN PAL, FUL BOMB PAL, FUL BOMB PAL |
| 11 | 6 | VEN MON, YA PAL, VI PAL, WATER FLASK, FUL BOMB PAL, FUL BOMB PAL |
| 12 | 0 | *nothing at all* |
| 13 | 0 | *nothing at all* |

Levels 12 and 13 have no potion of any kind. Level 0 has exactly one — the EMPTY FLASK in WUUF THE
BIKA's starting kit. Sixteen of the fifty-five are empty flasks and twelve are FUL BOMBs, so barely half
the potions in Dungeon Master are potions.

## The orphan record

`DUNGEON.DAT` holds **56** POTION records and 55 of them are reachable from a square, a chest or a
creature's possessions. The odd one out is record 37, whose `Next` field is `C0xFFFF_THING_NONE` — the
marker `F166_szzz_DUNGEON_GetUnusedThing` scans for when it needs a fresh object. It is a free slot, and
the type left lying in it says **DES POTION**: the only DES POTION in the game, sitting in a record
nothing points to and which the first potion spell cast will overwrite.

