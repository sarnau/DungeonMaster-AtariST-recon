# The wall ornament click sensors (DM v1.2 English)

**264 of the 390 wall sensors** are click sensors — the entire lock, keyhole, coin slot
and torch holder system of Dungeon Master.

| type | | count |
|---:|---|---:|
| 1 | plain ornament click, no object needed | **153** |
| 4 | click with a specific object **removed** — the keyhole | **71** |
| 2 | click with any object | 15 |
| 13 | single object storage, rotate sensors | 14 |
| 3 | click with a specific object (object stays in hand) | 9 |
| 16 | object exchanger | **1** |
| 17 | click with object removed, remove sensor | **1** |

**122 of the 264 are once-only** — a lock that stays unlocked.

## Types 3 and 4 are one bit apart

Both run the same line, and `RevertEffect` inverts it:

```c
DoNotTriggerSensor = ((SensorData == GetType(heldObject)) == Sensor->A.RevertEffect);
```

Type 3 leaves the object in your hand; type 4 — *"with the object removed"* — is the one
the dungeon actually uses, and **69 of its 71 simply SET their target open**. Fifteen of
the 264 set `RevertEffect`, so they fire when the held object is *not* the one named.

## What the 100 object-specific sensors ask for

Fourteen key types account for **63** of them:

```
GOLD KEY 15   SOLID KEY 9   IRON KEY 8   SKELETON KEY 7
KEY OF B 4    TOURQUOISE 4  RA KEY 4     CROSS KEY 3
TOPAZ 2       EMERALD 2     MASTER KEY 2
SQUARE 1      WINGED 1      RUBY 1
```

plus **16 coin slots** (copper 10, gold 4, silver 2) and **13 torch holders**, and five
one-offs: the Blue Gem, the Mirror of Dawn, the Firestaff and the Zokathra Spell.

**The Onyx and Sapphire keys appear in neither list** — and they are also two of the seven
junk types never placed in the dungeon. A matched pair of absences: no lock wants them, and
no copy of them exists.

## Stacking builds logic without new sensor types

Level 13 **(22,6) east** carries three type 4 sensors on one cell, wanting the **copper,
silver and gold coin**, all targeting (22,5). Any one coin opens it — an OR gate made by
stacking.

Level 6 (13,16) and (15,16) are a matched pair of **Master Key** locks, both once-only,
opening (13,15) and (15,15).

And the rotate-sensor types turn a stack into a *sequence* rather than a set, as covered in
the sensor chain report.

## The Power Gem — three stacked sensors on one cell

Level 13, **(24,3) south**, in list order:

| | | |
|---|---|---|
| type 0 | disabled, once only | a placeholder slot |
| type 16 | **object exchanger** | data 27 = **THE FIRESTAFF** |
| type 17 | click with object removed, **remove sensor** | data 197 = **ZOKATHRA SPELL** |

The scroll two squares away at (23,4) reads:

> ONLY THE TOUCH OF THE PROPER SPELL WILL FREE THE GEM
> AND ONLY THE FIRESTAFF CAN POSSESS IT.

The Zokathra Spell frees it — and the sensor **removes itself** once it has fired, so it
can only ever happen once. The Firestaff then exchanges for it.

The endgame of Dungeon Master is three wall sensors on a single cell, using **the only
object exchanger and the only self-removing sensor in the entire game**. And it ties
together three findings from earlier: `ZO KATH RA` is the spell whose runes spell
ZOKATHRA, the Zokathra Spell is one of the junk types never placed (because it is created
by casting), and the complete Firestaff is the only object with the INVOKE / FUSE /
FLUXCAGE action set.

## Output

- `DM v1.2 English/wall_click_sensors.png`
