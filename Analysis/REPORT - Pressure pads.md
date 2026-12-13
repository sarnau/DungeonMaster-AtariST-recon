# Pressure pads

A pressure pad is a `SENSOR` thing sitting on a floor square - corridor, pit or teleporter.
There are **293** of them in Dungeon Master, and only 104 wear anything you can see.

## The nine floor sensor types

| type | name | in DM | what triggers it |
|---|---|---|---|
| 0 | disabled | - | never fires; used only to carry a floor ornament |
| 1 | theron / party / creature / object | 50 | anything at all arriving or leaving |
| 2 | theron / party / creature | 13 | anything but a dropped object |
| 3 | party | 172 | the party only, optionally facing one way |
| 4 | object | 1 | one specific object type only |
| 5 | party on stairs | - | never fires - BUG0_31 |
| 6 | group generator | 50 | spawns creatures; fired by the corridor event, not by `F276` |
| 7 | creature | - | a creature only, never the party |
| 8 | party possession | 7 | does the party carry object type `Data`? |
| 9 | version checker | - | Chaos Strikes Back only |

Four of the ten never appear: 0, 5, 7 and 9. Type 5 could not fire even if it were placed -
**BUG0_31** tests `L0771_ui_ThingType` where it means `L0767_i_ThingType`, so the first half
of the condition is always true. Chaos Strikes Back 2.1 is the version that finally swapped
the variable (`CHANGE8_05_FIX`).

Type 6 is not a pressure pad at all. It never reaches `F276` - the dispatch does
`case C006_SENSOR_FLOOR_GROUP_GENERATOR: continue;` - and is instead read by
`F245_xxxx_TIMELINE_ProcessEvent5_Square_Corridor` when some *other* sensor sends a corridor
event to its square. It reuses the `Value` field as a creature count with its own bit layout
(`MASK0x0008_RANDOMIZE_GENERATED_CREATURE_COUNT` / `MASK0x0007_GENERATED_CREATURE_COUNT`) and
falls back to the map's `Difficulty` when its health multiplier is zero.

## What a pad looks like

A floor sensor is drawn by whatever floor ornament its `OrnamentOrdinal` names. Only four of
the nine floor ornaments are ever used this way:

| ornament | D1C graphic | sensors | pixels it actually changes at D1C |
|---|---|---|---|
| 1 | 258 | 67 | 705 - a flat stone plate |
| 4 | 276 | 15 | 161 - a small slab |
| 5 | 282 | 13 | 1012 - a pit of coals |
| 7 | 294 | 9 | 24 |

**189 of the 293 have no ornament at all.** Ornament 7 changes twenty-four pixels; ornament 4
changes a hundred and sixty-one on a light grey floor.

The geometry: `G206_aaauc_Graphic558_FloorOrnamentCoordinateSets[3][9][6]` sits at graphic 558
offset **2248** - directly below `G205` (the wall-ornament sets) at 2410 and directly above
`G207` (the door-ornament sets) at 2176, which pins all three. The view index for D1C is 7, and
`G191_auc_Graphic558_FloorOrnamentNativeBitmapIndexIncrements[7] = 5`, so the D1C bitmap of
ornament n is graphic `247 + 6n + 5`.

## Stepping on one

`F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval` runs **twice** for every party step - once on
the square being left with `AddThing` FALSE, once on the square being entered with `AddThing`
TRUE. It first walks the square to work out what is on it (`SquareContainsObject`,
`SquareContainsGroup`, `SquareContainsThingOfSameType`, `...OfDifferentType`), then walks it
again and asks each sensor in turn whether this counts.

```c
L0768_B_TriggerSensor = P592_B_AddThing;          /* arriving = TRUE, leaving = FALSE */
... per-type tests, "continue" to ignore this sensor ...
L0768_B_TriggerSensor ^= L0769_ps_Sensor->A.RevertEffect;
if ((L0778_i_Effect = L0769_ps_Sensor->A.Effect) == C03_EFFECT_HOLD) {
        L0778_i_Effect = L0768_B_TriggerSensor ? C00_EFFECT_SET : C01_EFFECT_CLEAR;
} else {
        if (!L0768_B_TriggerSensor) continue;      /* SET/CLEAR/TOGGLE only fire on arrival */
}
if (L0769_ps_Sensor->A.Audible) {
        F064_aadz_SOUND_RequestPlay(C01_SOUND_SWITCH, P588_ui_MapX, P589_ui_MapY, C01_MODE_PLAY_IF_PRIORITIZED);
}
F272_xxxx_SENSOR_TriggerEffect(L0769_ps_Sensor, L0778_i_Effect, P588_ui_MapX, P589_ui_MapY, CM1_CELL_ANY);
```

That is the whole difference between a pad that stays down and one that pops back up: `HOLD`
is the only effect that also does something when you step **off**, and `RevertEffect` simply
swaps the two ends over. 37 of the 293 use `HOLD`; 3 of those also set `RevertEffect`, so they
are held down until you stand on them.

## What it fires at

```c
VOID F272_xxxx_SENSOR_TriggerEffect(Sensor, Effect, MapX, MapY, Cell)
{
        if (Sensor->A.OnceOnly) M44_SET_TYPE_DISABLED(Sensor);
        Time = G313_ul_GameTime + Sensor->A.Value;
        if (Sensor->A.LocalEffect) {
                F270_xxxx_SENSOR_TriggerLocalEffect(M49_LOCAL_EFFECT(Sensor), MapX, MapY, Cell);
        } else {
                SquareType = M34_SQUARE_TYPE(CurrentMapData[Sensor->B.A.TargetMapX][Sensor->B.A.TargetMapY]);
                TargetCell = (SquareType == C00_ELEMENT_WALL) ? Sensor->B.A.TargetCell : C00_CELL_NORTHWEST;
                F268_fzzz_SENSOR_AddEvent(G059_auc_Graphic562_SquareTypeToEventType[SquareType],
                                          TargetMapX, TargetMapY, TargetCell, Effect, Time);
        }
}
```

A once-only pad disables itself by rewriting its own type to 0 **before** it does anything
else - which is why type 0 is called "disabled" and not "unused". 25 of the 293 are once-only.

`Value` is a delay in ticks, not a strength: 232 pads fire on the next tick and the rest wait
between 0 and 15.

Exactly 50 floor sensors have `LocalEffect` set - and they are precisely the 50 group
generators, for which the bit is documented as unused. **Not one real floor sensor in Dungeon
Master acts on its own square**; every single one sends an event somewhere else.

```
G059_auc_Graphic562_SquareTypeToEventType = { 6, 5, 9, 0, 10, 8, 7, 0 }   graphic 562, offset 234
   wall 6   corridor 5   pit 9   stairs 0   door 10   teleporter 8   fake wall 7
```

Stairs map to event type 0. There is no event 0, so **a sensor pointed at a staircase does
nothing at all.**

## Type 3 - the party pad, and its hidden Data field

```c
case C003_SENSOR_FLOOR_PARTY:
        if ((L0767_i_ThingType != CM1_THING_TYPE_PARTY) || (G305_ui_PartyChampionCount == 0)) {
                continue;
        }
        if (L0779_i_SensorData == 0) {
                if (P591_B_PartySquare) continue;
        } else {
                if (!P592_B_AddThing) {
                        L0768_B_TriggerSensor = FALSE;
                } else {
                        L0768_B_TriggerSensor = (L0779_i_SensorData == M00_INDEX_TO_ORDINAL(G308_i_PartyDirection));
                }
        }
        break;
```

With `Data` 0 it is an ordinary pad. With `Data` 1 to 4 it fires only when the party arrives
facing that exact direction - a pad you can walk over harmlessly if you approach it the other
way round.

| Data | | sensors |
|---|---|---|
| 0 | any direction | 162 |
| 1 | facing north | 3 |
| 2 | facing east | 2 |
| 3 | facing south | 2 |
| 4 | facing west | 3 |

Ten direction-sensitive pads in the whole game. Note also the empty-party guard: with no
champions alive the party triggers nothing, so a wiped-out party's floating hand cannot work
the dungeon's machinery.

## Types 4 and 8 - object pads

Type 4 fires when a specific object type is dropped on the square, and only if nothing of
that type is already there. The whole dungeon has **exactly one**: `Data` 131, a GREEN GEM.

Type 8 asks a different question - not what is on the floor but what the party is carrying.
`F274_xxxx_SENSOR_IsObjectInPartyPossession` walks every living champion's slots, opens any
closed chest it finds, and finally checks the object in the leader's hand (reached by a `goto`
back into the middle of the loop body).

| Data | | sensors |
|---|---|---|
| 27 | THE FIRESTAFF | 3 |
| 28 | THE FIRESTAFF | 1 |
| 39 | DIAMOND EDGE | 3 |

Seven sensors, and they only ever ask about two things: the Firestaff in both of its forms,
and the Diamond Edge. Type 8 is also the only floor sensor whose result can be FALSE without
the sensor being skipped - it *sets* `TriggerSensor` from the answer, so combined with `HOLD`
it can drive a door that is open only while you carry the staff.

## BUG0_30

```c
case C001_SENSOR_FLOOR_THERON_PARTY_CREATURE_OBJECT:
        if (P591_B_PartySquare || L0772_B_SquareContainsObject || L0773_B_SquareContainsGroup) {
                continue;
        }
```

The test asks whether a creature is on the square but never whether it is **levitating**. Not
triggering when a creature is standing there is correct - the creature already triggered it.
But a Wizard Eye or a Couatl hovering over the square suppresses it too, so dropping an object
onto the pad does nothing while anything is floating above it.

## The census

| level | 1 | 2 | 3 | 4 | 6 | 8 | total |
|---|---|---|---|---|---|---|---|
| 0 | 1 | | 2 | | | 3 | 6 |
| 1 | 4 | | 13 | | | | 17 |
| 2 | 4 | | 2 | | 1 | | 7 |
| 3 | | 7 | 12 | | 8 | | 27 |
| 4 | | | 49 | | 2 | | 51 |
| 5 | 13 | 3 | 15 | | 6 | | 37 |
| 7 | 1 | | 18 | | 6 | | 25 |
| 8 | 7 | | 2 | 1 | 2 | | 12 |
| 9 | 11 | | 10 | | 5 | | 26 |
| 10 | 7 | 1 | 23 | | 5 | 3 | 39 |
| 11 | | 1 | 12 | | 4 | | 17 |
| 12 | 2 | | 13 | | 11 | | 26 |
| 13 | | 1 | 1 | | | 1 | 3 |
| **total** | **50** | **13** | **172** | **1** | **50** | **7** | **293** |

Level 6 has none at all and level 13 has three. Level 4 has 51, of which 49 are plain party
sensors - that is the pit field, where nearly every square you can stand on rewrites the floor.

They sit on three square types: 200 corridor, 50 teleporter, 43 pit. A pad on an open
teleporter fires as you are carried away; a pad on a pit fires as you fall through it.

| effect | plain | + revert |
|---|---|---|
| set | 173 | 12 |
| clear | 37 | 0 |
| toggle | 34 | 0 |
| hold | 34 | 3 |

77 are audible and play `C01_SOUND_SWITCH` when they fire; 25 are once-only. Just over a
quarter of the pads announce themselves with a click. The rest are silent - and with no
ornament on the floor either, there is nothing whatever to tell you that you have just armed
something.
