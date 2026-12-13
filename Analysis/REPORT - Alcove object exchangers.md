# Alcove object exchangers

Five wall sensor types move objects in and out of a wall: 11, 12, 13, 16 and 17. Dungeon
Master uses three of them, sixteen times in total - and one of those sixteen ends the game.

| type | | in DM |
|---|---|---|
| 11 | click with specific object removed, rotate sensors | 0 |
| 12 | object generator, rotate sensors | 0 |
| 13 | single object storage, rotate sensors | 14 |
| 16 | object exchanger | **1** |
| 17 | click with specific object removed, remove sensor | **1** |

Type 12 is the one that got away: click a wall with an empty hand and it hands you a new object
of type `Data`, endlessly. The engine still carries the code; Chaos Strikes Back uses it.

## Type 16 - the exchanger

```c
case C016_SENSOR_WALL_OBJECT_EXCHANGER:
        if (L0760_ai_SensorCountToProcessPerCell[L0752_ui_Cell]) { /* only when it is the last sensor on the cell */
                goto T275_058_ProceedToNextThing;
        }
        L0762_T_ThingOnSquare = F162_afzz_DUNGEON_GetSquareFirstObject(P585_i_MapX, P586_i_MapY);
        if ((F032_aaaY_OBJECT_GetType(L0761_T_LeaderHandObject) != L0758_i_SensorData) ||
            (L0762_T_ThingOnSquare == C0xFFFF_THING_NONE)) {
                goto T275_058_ProceedToNextThing;
        }
        F164_dzzz_DUNGEON_UnlinkThingFromList(L0762_T_ThingOnSquare, 0, P585_i_MapX, P586_i_MapY);
        F298_aqzz_CHAMPION_GetObjectRemovedFromLeaderHand();
        F163_amzz_DUNGEON_LinkThingToList(M15_THING_WITH_NEW_CELL(L0761_T_LeaderHandObject, L0752_ui_Cell),
                                          0, P585_i_MapX, P586_i_MapY);
        F297_atzz_CHAMPION_PutObjectInLeaderHand(L0762_T_ThingOnSquare, TRUE);
        L0753_B_DoNotTriggerSensor = FALSE;
        break;
```

Click the wall holding an object of type `Data` and the two swap: the first object on the
square goes into the leader's hand and the object from the hand is linked onto the square at
the sensor's cell. Nothing is created and nothing is destroyed.

Note that `F162_afzz_DUNGEON_GetSquareFirstObject` fetches the first object on the whole
**square**, not on the sensor's cell - so a wall with objects in more than one recess would
exchange from the wrong one.

## What that one exchanger actually is

Level 13, (24,3), cell 2 holds three sensors and one object:

```
c2  SENSOR type  0  disabled                                     ornament 58
c2  SENSOR type 16  object exchanger        THE FIRESTAFF        ornament 57   once
c2  SENSOR type 17  click w/ obj removed,   ZOKATHRA SPELL       ornament 56
                    remove sensor
c2  WEAPON type 45                          THE FIRESTAFF        icon 28
```

Weapon type 7 is THE FIRESTAFF, icon 27 - the plain one, lying in the Tomb of the Firestaff at
level 6 (14,16). Weapon type 45 is THE FIRESTAFF, icon 28 - the one with the Power Gem in it.
Both share the name.

**The completed Firestaff has been sitting inside that wall since the dungeon was built.**
Nothing in the endgame transforms your staff or attaches a gem to it. You cast Zokathra, which
fires the type 17 and deletes that sensor from the list; then you touch the wall with the plain
staff and the exchanger swaps it for the finished one, leaving yours in the hole. The whole of
it is a two-step object swap.

The scroll on level 13 says as much: *ONLY THE TOUCH OF THE PROPER SPELL WILL FREE THE GEM AND
ONLY THE FIRESTAFF CAN POSSESS IT.*

### And the wall tells the story in three pictures

The three sensors carry three different wall ornaments, and the drawing code takes the **last**
ornament it sees while walking the square's thing list:

| ornament | what it shows | when |
|---|---|---|
| 56 | the amalgam with a dull red gem sealed inside | at the start - the type 17 is last in the list |
| 57 | the amalgam split open, the gem bright cyan | after the Zokathra spell removes that sensor |
| 58 | the amalgam burnt away, grey and empty | after the exchange rotates the remaining pair |

None of 56, 57, 58 is in `G192_auc_Graphic558_AlcoveOrnamentIndices`, so the Firestaff lying in
that wall is never drawn. Everything the player sees is painted into the three ornaments.

## Type 17 - the sensor that deletes itself

```c
case C017_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED_REMOVE_SENSOR:
case C011_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED_ROTATE_SENSORS:
        if (L0760_ai_SensorCountToProcessPerCell[L0752_ui_Cell]) goto T275_058_ProceedToNextThing;
case C003_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT:
case C004_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED:
        L0753_B_DoNotTriggerSensor = ((L0758_i_SensorData == F032_aaaY_OBJECT_GetType(L0761_T_LeaderHandObject))
                                      == L0755_ps_Sensor->A.RevertEffect);
        if (!L0753_B_DoNotTriggerSensor && (L0757_i_SensorType == C017_..._REMOVE_SENSOR)) {
                if (L0763_T_LastProcessedThing == L0750_T_ThingBeingProcessed) break; /* the only one on the cell */
                L0765_ps_Sensor = (SENSOR*)F156_afzz_DUNGEON_GetThingData(L0763_T_LastProcessedThing);
                L0765_ps_Sensor->Next = L0755_ps_Sensor->Next;
                L0755_ps_Sensor->Next = C0xFFFF_THING_NONE;
                L0750_T_ThingBeingProcessed = L0763_T_LastProcessedThing;
        }
```

It splices itself out of the square's thing list **while that list is being walked**. The
object in the hand is consumed as well, because type 17 falls into the same "removed" family as
types 4 and 11. One use and the sensor is gone for good - which is what makes the wall show the
next picture.

Dungeon Master uses type 17 exactly once, on that same cell, for the Zokathra spell.

## Type 13 - the single object storage

```c
case C013_SENSOR_WALL_SINGLE_OBJECT_STORAGE_ROTATE_SENSORS:
        if (G415_B_LeaderEmptyHanded) {
                if ((LeaderHandObject = F273_xxxx_SENSOR_GetObjectOfTypeInCell(MapX, MapY, Cell, SensorData))
                     == C0xFFFF_THING_NONE) goto T275_058_ProceedToNextThing;
                F164_dzzz_DUNGEON_UnlinkThingFromList(LeaderHandObject, 0, MapX, MapY);
                F297_atzz_CHAMPION_PutObjectInLeaderHand(LeaderHandObject, TRUE);
        } else {
                if ((F032_aaaY_OBJECT_GetType(LeaderHandObject) != SensorData) ||
                    (F273_xxxx_SENSOR_GetObjectOfTypeInCell(MapX, MapY, Cell, SensorData) != C0xFFFF_THING_NONE))
                        goto T275_058_ProceedToNextThing;
                F298_aqzz_CHAMPION_GetObjectRemovedFromLeaderHand();
                F163_amzz_DUNGEON_LinkThingToList(M15_THING_WITH_NEW_CELL(LeaderHandObject, Cell), 0, MapX, MapY);
                LeaderHandObject = C0xFFFF_THING_NONE;
        }
        F270_xxxx_SENSOR_TriggerLocalEffect(C02_EFFECT_TOGGLE, MapX, MapY, Cell);
```

An empty hand takes the object out; the right object in hand puts it in, but only if the recess
is empty. Either way it asks for a rotation of the sensors on that cell - and that rotation is
the whole point.

Fourteen of these exist. **Thirteen hold a TORCH and one holds a GOLD KEY.**

### The thirteen wall torches

Every torch bracket is a pair of sensors on the same cell, wearing two different ornaments:

```
SENSOR type  0   disabled                       ornament 38   an empty iron bracket
SENSOR type 13   single object storage, TORCH   ornament 46   a bracket with a torch in it
WEAPON type  2                                  icon    4     TORCH
```

`F172_awzz_DUNGEON_SetSquareAspect` assigns the ornament ordinal from every sensor it walks, so
the last one in the list wins. Take the torch and the storage sensor asks for a rotation; `F271`
moves the first sensor on the cell to the end of the run, the other ornament becomes the last
one, and the bracket is drawn empty. Put a torch back and it rotates again.

Neither ornament 38 nor 46 is an alcove ornament, so the TORCH object sitting in the wall is
never actually drawn - the torch you see is painted into the ornament. Six of the thirteen have
the two sensors stored the other way round, which simply means those brackets start empty.

```
L0 (3,14)c1   L1 (5,29)c1   L1 (15,8)c3   L1 (15,13)c1  L1 (30,26)c0
L2 (28,29)c1  L2 (31,29)c3  L4 (13,17)c0  L4 (22,6)c3
L5 (2,26)c0   L5 (3,12)c1   L5 (10,2)c3   L9 (16,17)c1
```

The fourteenth is level 3 (10,30), a GOLD KEY in ornament 12 - and it is the only one of the
fourteen with **no partner sensor**, so its rotation does nothing at all: `F271` gives up when
it cannot find a second sensor on the cell.

## How the wall changes picture

```c
VOID F271_xxxx_SENSOR_ProcessRotationEffect()
{
        ... find the first sensor on the cell, and the next one after it ...
        if (LastSensorThing == C0xFFFE_THING_ENDOFLIST) break;   /* nothing to rotate with */
        F164_dzzz_DUNGEON_UnlinkThingFromList(FirstSensorThing, 0, MapX, MapY);
        ... walk on to the true last sensor on the cell ...
        FirstSensor->Next = LastSensor->Next;
        LastSensor->Next  = FirstSensorThing;
}
```

The first sensor on the cell is moved to the end of that cell's run. Because the drawing code
takes the last ornament it sees, and because `F275` only lets types 11, 12, 16 and 17 fire when
they are the last sensor on the cell, **one list splice changes both what the wall looks like
and what it does.**

It is deferred rather than immediate: the sensor sets `G403_i_SensorRotationEffect` and `F271`
runs once at the end of `F275` and of `F276`, after every sensor on the square has been
processed.
