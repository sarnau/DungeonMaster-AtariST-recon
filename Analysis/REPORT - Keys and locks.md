# Keys and locks

Sixteen key types, forty-four key objects, sixty-four locks - and a keyhole picture that
usually will not tell you which key it wants.

## The keys

Keys are ordinary `JUNK` objects. The only place in the engine that treats them as a class is
a single range test:

```c
#define C176_ICON_JUNK_IRON_KEY   176
#define C191_ICON_JUNK_MASTER_KEY 191
```

| icon | key | copies | locks |
|---|---|---|---|
| 176 | IRON KEY | 8 | 8 |
| 177 | KEY OF B | 2 | 4 |
| 178 | SOLID KEY | 4 | 9 |
| 179 | SQUARE KEY | 1 | 1 |
| 180 | TOURQUOISE KEY | 1 | 4 |
| 181 | CROSS KEY | 2 | 3 |
| **182** | **ONYX KEY** | **0** | **0** |
| 183 | SKELETON KEY | 3 | 7 |
| 184 | GOLD KEY | 13 | 15 |
| 185 | WINGED KEY | 1 | 1 |
| 186 | TOPAZ KEY | 2 | 2 |
| **187** | **SAPPHIRE KEY** | **0** | **0** |
| 188 | EMERALD KEY | 1 | 2 |
| 189 | RUBY KEY | 1 | 2 |
| 190 | RA KEY | 4 | 4 |
| 191 | MASTER KEY | 1 | 2 |
| | **total** | **44** | **64** |

Every key type that exists somewhere has at least one lock, and every lock's key exists -
**except two**. `ONYX KEY` (182) and `SAPPHIRE KEY` (187) appear nowhere in Dungeon Master at
all: no object, no lock, nothing. They exist only as an icon and a name.

`MASTER KEY` has a single copy, on level 11 at (11,12), and two locks, both on level 6 at
(13,16) and (15,16). Both are type 4 and both consume the key - so only one of the two can ever
be opened.

## The keyholes

A lock is a wall sensor wearing a wall ornament. Sixteen different ornaments are used:

| ornament | locks | keys it accepts |
|---|---|---|
| 1 | 1 | RUBY KEY *(this one is an **alcove**)* |
| 5 | 12 | IRON, KEY OF B, SOLID, GOLD, TOPAZ, EMERALD |
| 12 | 1 | GOLD |
| 19 | 2 | IRON, SQUARE |
| 20 | 1 | WINGED |
| 21 | 3 | KEY OF B |
| 22 | 8 | IRON, SOLID |
| 23 | 3 | CROSS |
| 24 | 1 | TOPAZ |
| 25 | 7 | SKELETON |
| 26 | 13 | GOLD, SOLID |
| 27 | 4 | TOURQUOISE |
| 28 | 1 | EMERALD |
| 29 | 1 | RUBY |
| 30 | 4 | RA |
| 31 | 2 | MASTER |

Ornament 5 is a plain brown keyhole plate used for **six different keys** across twelve locks.
Ornament 26, the blue crystal, covers gold and solid across thirteen. So for twenty-five of the
sixty-four locks the picture on the wall tells you nothing about which key fits.

Six ornaments are key-specific and do tell you: 25 the skull (skeleton key, 7 locks), 30 the
sunburst (RA key, 4), 27 (tourquoise, 4), 23 (cross, 3), 21 (key of B, 3), 31 (master key, 2).

And **ornament 1 is not a keyhole at all - it is an alcove**. Level 10 (22,19) wants the ruby
key laid on the shelf rather than turned in a lock.

## How a lock works

`F275_aszz_SENSOR_IsTriggeredByClickOnWall`, for sensor types 3, 4, 11 and 17, is one line:

```c
L0753_B_DoNotTriggerSensor = ((L0758_i_SensorData == F032_aaaY_OBJECT_GetType(L0761_T_LeaderHandObject))
                              == L0755_ps_Sensor->A.RevertEffect);
```

The lock compares its `Data` against the type of whatever is in the leader's hand, and
`RevertEffect` inverts the answer - so a lock can equally be built to fire when you are holding
the *wrong* thing.

Consuming the key is separate, and happens after the sensor has been accepted:

```c
if (!G415_B_LeaderEmptyHanded && ((SensorType == C004_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED) ||
                                  (SensorType == C011_..._REMOVED_ROTATE_SENSORS) ||
                                  (SensorType == C017_..._REMOVED_REMOVE_SENSOR))) {
        Generic = (GENERIC*)F156_afzz_DUNGEON_GetThingData(LeaderHandObject);
        Generic->Next = C0xFFFF_THING_NONE;
        F298_aqzz_CHAMPION_GetObjectRemovedFromLeaderHand();
        LeaderHandObject = C0xFFFF_THING_NONE;
}
```

The key is not stored in the wall and it does not fall on the floor. Its `Next` is set to
`THING_NONE` and it is taken out of the hand - **the object is simply orphaned. A key turned in
a type-4 lock is destroyed.**

- **54** of the 64 locks are type 4, 11 or 17 and eat the key
- **59** are once-only and rewrite their own sensor type to 0 the moment they fire

Fifty-four locks eat a key and only forty-four keys exist, so most of them are strictly
one-shot puzzles - and with `OnceOnly` set, a second identical key would find nothing there at
all.

## The other kinds of lock

| type | | locks | |
|---|---|---|---|
| 3 | click with specific object | 8 | tests the key but does not take it |
| 4 | click with specific object removed | 54 | takes it and destroys it |
| 13 | single object storage, rotate sensors | 1 | level 3 (10,30), a gold key |
| 2 | click with any object | 1 | level 10 (22,19), the ruby key alcove |

**Type 13 is the only one that gives the key back.** An empty-handed click takes the stored
object out of the wall and puts it in the leader's hand; a click holding the right object puts
it in. Either way the sensors on that cell are rotated, so the wall shows a different face
afterwards.

```c
case C013_SENSOR_WALL_SINGLE_OBJECT_STORAGE_ROTATE_SENSORS:
        if (G415_B_LeaderEmptyHanded) {
                if ((LeaderHandObject = F273_xxxx_SENSOR_GetObjectOfTypeInCell(MapX, MapY, Cell, SensorData)) == C0xFFFF_THING_NONE) {
                        goto T275_058_ProceedToNextThing;
                }
                F164_dzzz_DUNGEON_UnlinkThingFromList(LeaderHandObject, 0, MapX, MapY);
                F297_atzz_CHAMPION_PutObjectInLeaderHand(LeaderHandObject, TRUE);
        } else {
                ...
        }
        F270_xxxx_SENSOR_TriggerLocalEffect(C02_EFFECT_TOGGLE, MapX, MapY, Cell);
```

**Type 2 is not a click at all here.** On an alcove square,
`F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval` reads it as "an object of type `Data` was put
on this square", so level 10 (22,19) is a shelf that wants the ruby key laid on it - and it
notices when you take it back.

Eight locks of type 3 test the key without consuming it. **Four of them are stacked on one
cell** at level 10 (0,5), where a single solid key fires four sensors at four different targets
- and then a fifth sensor on the same cell, type 4, takes the key away. Five sensors, one
click.

## Keys cannot be thrown through doors

```c
/* PROJEXPL.C, in the test that lets a projectile through a closed door */
&& ((ProjectileAssociatedThingType != C10_THING_TYPE_JUNK)
    || ((IconIndex = F033_aaaz_OBJECT_GetIconIndex(Thing)) < 0)
    || (!((IconIndex >= C176_ICON_JUNK_IRON_KEY) && (IconIndex <= C191_ICON_JUNK_MASTER_KEY))))
```

Added in DM 1.1 as `CHANGE2_04_IMPROVEMENT`. The comment gives the reason outright: in earlier
versions this could prevent the player from completing the game when throwing a required key
through a locked door. The whole key range 176 to 191 is named in this one test.

## Where the keys are

| key | copies | where |
|---|---|---|
| IRON KEY | 8 | L1 (15,10), L1 (31,6), L5 (13,19) alcove, L5 (13,29), L5 (21,16), L5 (21,21), L5 (29,14), L10 (6,0) |
| KEY OF B | 2 | L1 (31,10), L9 (3,12) |
| SOLID KEY | 4 | L1 (14,7), L5 (20,3), L7 (20,2), and one in a chest at L10 (11,6) |
| SQUARE KEY | 1 | L13 (18,8) |
| TOURQUOISE KEY | 1 | L6 (26,5) alcove |
| CROSS KEY | 2 | L10 (19,11), L10 (27,26) alcove |
| SKELETON KEY | 3 | L10 (25,4), L11 (29,0), and one in a chest at L7 (3,2) |
| GOLD KEY | 13 | six on L1, six on L2, one in an alcove on L3 (10,30) |
| WINGED KEY | 1 | L6 (0,1) |
| TOPAZ KEY | 2 | L1 (1,9), L11 (19,21) |
| EMERALD KEY | 1 | L1 (8,5) |
| RUBY KEY | 1 | L10 (22,19) alcove |
| RA KEY | 4 | L2 (28,30), L6 (28,8), L8 (11,16), L11 (1,23) - all four in alcoves |
| MASTER KEY | 1 | L11 (11,12) alcove |

Two keys sit inside chests: a solid key on level 10 and a skeleton key on level 7. All four RA
keys and the master key are in alcoves, which is a small piece of design consistency - the keys
that matter are displayed, not dropped.
