# Dungeon Master — the junk

![junk](junk.png)

Data extracted from `DM v1.2 English/files/GRAPHICS.DAT` and `DUNGEON.DAT`; code references are to the
ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_junk.py](render_junk.py) · extractor: [junk_data.py](junk_data.py) ·
tables: [junk.csv](junk.csv), [junk_placed.csv](junk_placed.csv).

## There is no JUNK_INFO

Weapons have `WEAPON_INFO`, armour has `ARMOUR_INFO`, potions have their own type table. Junk has a
single array of 53 bytes:

```c
typedef struct {                        char G241_ac_Graphic559_JunkInfo[53];   /* just the weights */
        THING Next;                     int  G242_ai_Graphic559_FoodAmounts[8];
        unsigned int Type         :7;
        unsigned int DoNotDiscard :1;
        unsigned int Cursed       :1;
        unsigned int Unreferenced :5;
        unsigned int ChargeCount  :2;
} JUNK;                /* 4 bytes */
```

A junk object has a weight and nothing else. **Everything any of these things does is a hard-coded
comparison against its icon index somewhere in the engine**, or a sensor in the dungeon that was
authored to want it.

`ChargeCount` is only two bits and means three different things: 0 to 3 sips of water in a WATERSKIN,
a flag that a JEWEL SYMAL or ILLUMULET is equipped on the neck, and — in the one case where two bits
are not enough — the index of the dead champion whose BONES these are.

None of the 278 junk objects in the dungeon is `Cursed`, and all 278 have `DoNotDiscard` set.

## All fifty-three

| name | family | weight | fits in | in dungeon | what it does |
|---|---|---|---|---|---|
| COMPASS | tool | 0.1 kg | pouch, chest | 1 | the icon rotates with the party's direction |
| WATERSKIN | tool | 0.3 kg | mouth, pouch, chest | 4 | 3 charges of 800 water; refilled at a fountain |
| MAGICAL BOX | tool | 0.6 kg | pouch, chest | 9 | action FREEZE LIFE, one charge |
| MAGICAL BOX | tool | 0.9 kg | pouch, chest | 10 | action FREEZE LIFE, one charge |
| MIRROR OF DAWN | tool | 0.3 kg | pouch, chest | 2 | opens 1 sensor keyed to its object type |
| ROPE | tool | 1.0 kg | chest | 2 | action CLIMB DOWN |
| RABBIT'S FOOT | tool | 0.1 kg | pouch, chest | 4 | Luck +10 — BUG0_37, even inside a chest |
| CORBAMITE | tool | 0.0 kg | pouch, chest | 2 | **nothing at all — no code, no sensor** |
| LOCK PICKS | tool | 0.1 kg | pouch, chest | **2 free records** | **nothing at all — no code, no sensor** |
| MAGNIFIER | tool | 0.2 kg | pouch, chest | 2 | **nothing at all — no code, no sensor** |
| JEWEL SYMAL | worn | 0.2 kg | neck, pouch, chest | 1 | on the neck: anti-magic +15 |
| ILLUMULET | worn | 0.2 kg | neck, pouch, chest | 2 | on the neck: +12 magical light |
| GEM OF AGES | worn | 0.2 kg | neck, pouch, chest | 2 | on the neck: Heal skill +1 |
| EKKHARD CROSS | worn | 0.3 kg | neck, pouch, chest | 1 | on the neck: Defend skill +1, and faster health regeneration |
| MOONSTONE | worn | 0.2 kg | neck, pouch, chest | 2 | on the neck: Influence skill +1, and mana +3 |
| THE HELLION | worn | 0.2 kg | neck, pouch, chest | 1 | **nothing at all — no code, no sensor** |
| PENDANT FERAL | worn | 0.2 kg | neck, pouch, chest | 1 | on the neck: Wizard skill +1 |
| CHOKER | worn | 0.1 kg | neck, pouch, chest | 2 | **nothing at all — no code, no sensor** |
| IRON KEY | key | 0.2 kg | pouch, chest | 8 | opens 8 sensors keyed to its object type |
| KEY OF B | key | 0.1 kg | pouch, chest | 4 | opens 4 sensors keyed to its object type |
| SOLID KEY | key | 0.1 kg | pouch, chest | 4 | opens 9 sensors keyed to its object type |
| SQUARE KEY | key | 0.1 kg | pouch, chest | 1 | opens 1 sensor keyed to its object type |
| TOURQUOISE KEY | key | 0.1 kg | pouch, chest | 1 | opens 4 sensors keyed to its object type |
| CROSS KEY | key | 0.1 kg | pouch, chest | 2 | opens 3 sensors keyed to its object type |
| ONYX KEY | key | 0.1 kg | pouch, chest | **never exists** | **nothing at all — no code, no sensor** |
| SKELETON KEY | key | 0.1 kg | pouch, chest | 5 | opens 7 sensors keyed to its object type |
| GOLD KEY | key | 0.1 kg | pouch, chest | 13 | opens 15 sensors keyed to its object type |
| WINGED KEY | key | 0.1 kg | pouch, chest | 1 | opens 1 sensor keyed to its object type |
| TOPAZ KEY | key | 0.1 kg | pouch, chest | 2 | opens 2 sensors keyed to its object type |
| SAPPHIRE KEY | key | 0.1 kg | pouch, chest | **never exists** | **nothing at all — no code, no sensor** |
| EMERALD KEY | key | 0.1 kg | pouch, chest | 2 | opens 2 sensors keyed to its object type |
| RUBY KEY | key | 0.1 kg | pouch, chest | 1 | opens 1 sensor keyed to its object type |
| RA KEY | key | 0.1 kg | pouch, chest | 4 | opens 4 sensors keyed to its object type |
| MASTER KEY | key | 0.1 kg | pouch, chest | 1 | opens 2 sensors keyed to its object type |
| COPPER COIN | coin | 0.1 kg | pouch, chest | 21 | opens 10 sensors keyed to its object type |
| SILVER COIN | coin | 0.1 kg | pouch, chest | 6 | opens 2 sensors keyed to its object type |
| GOLD COIN | coin | 0.1 kg | pouch, chest | 10 | opens 4 sensors keyed to its object type |
| BLUE GEM | gem | 0.2 kg | pouch, chest | 5 | opens 1 sensor keyed to its object type |
| ORANGE GEM | gem | 0.3 kg | pouch, chest | 1 | **nothing at all — no code, no sensor** |
| GREEN GEM | gem | 0.2 kg | pouch, chest | 3 | opens 1 sensor keyed to its object type |
| APPLE | food | 0.4 kg | mouth, pouch, chest | 27 | food: 500 |
| CORN | food | 0.4 kg | mouth, pouch, chest | 16 | food: 600 |
| BREAD | food | 0.3 kg | mouth, pouch, chest | 16 | food: 650 |
| CHEESE | food | 0.8 kg | mouth, pouch, chest | 27 | food: 820 |
| SCREAMER SLICE | food | 0.5 kg | mouth, chest | 2 | food: 550 |
| WORM ROUND | food | 1.1 kg | mouth, chest | **never exists** | food: 350 |
| DRUMSTICK | food | 0.4 kg | mouth, pouch, chest | 30 | food: 990 |
| DRAGON STEAK | food | 0.6 kg | mouth, pouch, chest | 1 | food: 1400 |
| ASHES | remains | 0.4 kg | pouch, chest | 8 | **nothing at all — no code, no sensor** |
| BONES | remains | 1.5 kg | chest | *made at runtime* | a dead champion — `ChargeCount` is the champion index |
| BOULDER | remains | 8.1 kg | hands | 8 | created by `F167` when a Rock pile is killed |
| ZOKATHRA SPELL | remains | 0.0 kg | — | *made at runtime* | conjured by `ZO KATH RA`; the only object with AllowedSlots 0 |
| BONES | remains | 0.8 kg | chest | **never exists** | **nothing at all — no code, no sensor** |

## Food

```c
if ((iconIndex >= C168_ICON_JUNK_APPLE) && (iconIndex < C176_ICON_JUNK_IRON_KEY))
        champion->Food = F024_aatz_MAIN_GetMinimumValue(
                champion->Food + G242_ai_Graphic559_FoodAmounts[iconIndex - C168_ICON_JUNK_APPLE], 2048);
```

The food range is exactly the eight icons between APPLE and IRON KEY, so the boundary between "food"
and "key" in this system is nothing but the order of the icon sheet.

| item | food | weight | food per kg |
|---|---|---|---|
| APPLE | 500 | 0.4 kg | 1250 |
| CORN | 600 | 0.4 kg | 1500 |
| BREAD | 650 | 0.3 kg | 2167 |
| CHEESE | 820 | 0.8 kg | 1025 |
| SCREAMER SLICE | 550 | 0.5 kg | 1100 |
| WORM ROUND | 350 | 1.1 kg | 318 |
| DRUMSTICK | 990 | 0.4 kg | 2475 |
| DRAGON STEAK | 1400 | 0.6 kg | 2333 |

A DRAGON STEAK is worth four WORM ROUNDs and weighs half as much. SCREAMER SLICE and WORM ROUND are the
only two foods that cannot go in a pouch — backpack only.

## What a key really is

**Not one line of code anywhere knows what a key is.** A lock is a wall `SENSOR` of type 4, "click with
specific object", whose `Data` field holds an object type, and `F275_IsTriggeredByClickOnWall` simply
compares:

```c
if (F032_aaaY_OBJECT_GetType(leaderHandObject) != sensorData) goto ProceedToNextThing;
```

So a key is only a key because some sensor was authored to want it — and the same machinery turns a
COPPER COIN, a BLUE GEM or a MIRROR OF DAWN into a key on the levels where that was wanted.

| object | sensors that want it |
|---|---|
| GOLD KEY | 15 |
| COPPER COIN | 10 |
| SOLID KEY | 9 |
| IRON KEY | 8 |
| SKELETON KEY | 7 |
| GOLD COIN | 4 |
| KEY OF B | 4 |
| TOURQUOISE KEY | 4 |
| RA KEY | 4 |
| CROSS KEY | 3 |
| SILVER COIN | 2 |
| TOPAZ KEY | 2 |
| EMERALD KEY | 2 |
| MASTER KEY | 2 |
| BLUE GEM | 1 |
| GREEN GEM | 1 |
| MIRROR OF DAWN | 1 |
| SQUARE KEY | 1 |
| WINGED KEY | 1 |
| RUBY KEY | 1 |
| ZOKATHRA SPELL | 1 |

GOLD KEY is the busiest with fifteen locks, then COPPER COIN with ten — more than most actual keys.
**ONYX KEY and SAPPHIRE KEY are wanted by nothing and exist nowhere**: two of the sixteen key types
were drawn, named, given a weight and then never used.

## The eight things worn on the neck

| object | effect | where |
|---|---|---|
| JEWEL SYMAL | anti-magic +15 | `F299` statistic modifiers |
| ILLUMULET | +12 magical light while worn | `F301`/`F300` neck slot |
| GEM OF AGES | Heal skill +1 — not cumulative with SCEPTRE OF LYF | `F303_AA09_CHAMPION_GetSkillLevel` |
| EKKHARD CROSS | Defend skill +1, and +50%+1 health regeneration | `F303`, and the regeneration timer |
| MOONSTONE | Influence skill +1, and mana +3 | `F303` and `F299` |
| PENDANT FERAL | Wizard skill +1 | `F303` |
| THE HELLION | **nothing whatsoever** | — |
| CHOKER | **nothing whatsoever** | — |

JEWEL SYMAL and ILLUMULET are the only two junk objects with an equipped/unequipped pair of icons, and
the only two whose `ChargeCount` is set and cleared as they go on and off the neck. The four skill
amulets are checked inside `F303_AA09_CHAMPION_GetSkillLevel` itself, so their +1 is applied to the
*level*, not to any experience total, and it disappears the moment the amulet comes off.

## Bones, and the VI ALTAR

When a champion dies, `F317` drops everything they carried and then asks for a JUNK thing with bit 15
set:

```c
thing = F166_szzz_DUNGEON_GetUnusedThing(MASK0x8000_CHAMPION_BONES | C10_THING_TYPE_JUNK);
junk->Type = C05_JUNK_BONES;  junk->DoNotDiscard = TRUE;  junk->ChargeCount = championIndex;
```

`F166` normally scans only `ThingCount - 3` records, keeping the last three JUNK slots in reserve so a
dying champion can always be given bones; bit 15 is the only thing that unlocks them.
**BUG0_10** — the bit is never cleared before `ThingCount[thingType]` is indexed, an out-of-bounds array
read that is harmless only because the Megamax compiler truncates the index to sixteen bits.

Dropping the bones into an alcove while facing a VI ALTAR schedules `C13_EVENT_VI_ALTAR_REBIRTH` with
the champion index in the event's `Priority` field. That is the whole resurrection mechanism, and it
works because `ChargeCount` carried the index inside the bones all along.

There are two BONES types — type 5, icon 147, the champion's, and type 52, icon 198, scenery. Neither
appears in `DUNGEON.DAT`: type 5 is only ever created at runtime and type 52 never at all.

## Where it all is

| level | count | junk |
|---|---|---|
| 0 | 16 | APPLE ×4, BREAD ×3, CHEESE ×2, CHOKER, CORN, MAGICAL BOX, MOONSTONE, RABBIT'S FOOT, ROPE, WATERSKIN |
| 1 | 31 | APPLE ×5, BOULDER, BREAD ×2, CHEESE ×3, COPPER COIN, CORN ×2, DRUMSTICK ×2, EMERALD KEY, GOLD KEY ×6, IRON KEY ×2, KEY OF B, MAGICAL BOX ×2, SOLID KEY, TOPAZ KEY, WATERSKIN |
| 2 | 49 | APPLE ×6, BLUE GEM, BREAD ×4, CHEESE ×11, COMPASS, COPPER COIN ×3, CORN, DRUMSTICK ×6, GOLD COIN ×2, GOLD KEY ×6, MAGICAL BOX, MIRROR OF DAWN, RA KEY, RABBIT'S FOOT, SCREAMER SLICE, SILVER COIN ×2, WATERSKIN |
| 3 | 13 | CHEESE, DRUMSTICK ×4, GOLD COIN ×5, GOLD KEY, MAGICAL BOX, WATERSKIN |
| 4 | 15 | BLUE GEM ×3, CHOKER, CORN, DRUMSTICK ×2, EKKHARD CROSS, GEM OF AGES, GOLD COIN ×2, ILLUMULET, MAGICAL BOX, MIRROR OF DAWN, RABBIT'S FOOT |
| 5 | 20 | BOULDER, CHEESE, CORN, DRUMSTICK ×6, IRON KEY ×5, MAGICAL BOX ×5, SOLID KEY |
| 6 | 15 | APPLE, ASHES, BOULDER, CORBAMITE, CORN, GEM OF AGES, ILLUMULET, MAGICAL BOX ×3, MAGNIFIER, ORANGE GEM, RA KEY, TOURQUOISE KEY, WINGED KEY |
| 7 | 10 | APPLE ×2, CHEESE, COPPER COIN, JEWEL SYMAL, MAGICAL BOX ×2, RABBIT'S FOOT, SKELETON KEY, SOLID KEY |
| 8 | 20 | APPLE ×3, BREAD, CHEESE ×3, CORBAMITE, CORN ×3, DRAGON STEAK, DRUMSTICK, GREEN GEM, MAGICAL BOX, PENDANT FERAL, RA KEY, ROPE, SCREAMER SLICE, SKELETON KEY |
| 9 | 16 | APPLE, BREAD ×3, CHEESE ×2, CORN ×3, DRUMSTICK, KEY OF B ×3, MAGNIFIER, MOONSTONE, SKELETON KEY |
| 10 | 26 | BREAD ×2, CHEESE ×3, COPPER COIN ×8, CROSS KEY ×2, DRUMSTICK ×5, IRON KEY, MAGICAL BOX ×2, RUBY KEY, SKELETON KEY, SOLID KEY |
| 11 | 17 | APPLE ×5, BREAD, CORN ×3, DRUMSTICK ×3, EMERALD KEY, MASTER KEY, RA KEY, SKELETON KEY, TOPAZ KEY |
| 12 | 1 | THE HELLION |
| 13 | 29 | ASHES ×7, BLUE GEM, BOULDER ×5, COPPER COIN ×8, GOLD COIN, GREEN GEM ×2, SILVER COIN ×4, SQUARE KEY |

Level 13, where Lord Chaos waits, holds seven ASHES, five BOULDERs, eight COPPER COINs and a SQUARE
KEY — and nothing to eat. Level 12 holds exactly one junk object in the whole level: THE HELLION.

## Odd corners

- **`DUNGEON.DAT` holds 280 JUNK records and 278 are placed. Both spares are LOCK PICKS**, both marked
  free with `Next = C0xFFFF_THING_NONE`, and neither is anywhere in the dungeon. That is the fingerprint
  of a version change: version 1.1 took the LOCK PICKS out of ALEX ANDER's starting kit on level 0 and
  out of the alcove on level 6, and the two records were left behind with their type intact. LOCK PICKS
  exist in Dungeon Master only as two ghosts in the free list — and they never did anything even when
  they were placed.
- **Six junk types exist in the dungeon and do nothing at all** — no engine code reads them and no
  sensor wants them: ASHES (8 of them), CORBAMITE (2), CHOKER (2), MAGNIFIER (2), ORANGE GEM (1) and
  THE HELLION (1). Four more do nothing *and* do not exist: ONYX KEY, SAPPHIRE KEY, WORM ROUND and the
  scenery BONES.
- **BOULDER is the heaviest junk** at 8.1 kg and the only one whose `AllowedSlots` is
  `MASK0x0200_HANDS` — a bit no slot mask ever tests. CORBAMITE and ZOKATHRA SPELL weigh nothing at all,
  and ZOKATHRA SPELL is the only object in the game with `AllowedSlots` of 0: hands and backpack only,
  because those two accept anything regardless.
- **The COMPASS is the only object in the game whose icon depends on the world rather than on itself.**
  `F033` adds `G308_i_PartyDirection` to the icon index, so icons 0 to 3 are one object seen four ways.
- **MAGICAL BOX is two types**, blue and green, with different weights (0.6 and 0.9 kg) and different
  floor bitmaps, sharing action set 38 — a single FREEZE LIFE with one charge. Nineteen of them are in
  the dungeon, more than any other magical object.
- The most common junk object in Dungeon Master is the DRUMSTICK (30), then CHEESE and APPLE (27 each)
  and COPPER COIN (21). Of the 278 junk objects, 119 are food, 49 are keys and 37 are coins — so seven
  of every ten pieces of junk in the game are something to eat, something to unlock with, or money.

