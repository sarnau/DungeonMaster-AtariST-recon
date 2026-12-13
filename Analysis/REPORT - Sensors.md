# Dungeon Master — the sensors

![sensors](sensors.png)

Data extracted from `DM v1.2 English/files/DUNGEON.DAT` and `GRAPHICS.DAT`; code references are to the
ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_sensors.py](render_sensors.py) · extractor: [sensor_data.py](sensor_data.py) ·
table: [sensors.csv](sensors.csv).

683 sensors, all eight bytes wide — and the same eight bytes mean four different things depending on
what kind of sensor it turns out to be.

## Eight bytes, read four ways

```c
typedef struct {
        THING Next;
        unsigned int Type_Data;                 /* M39_TYPE = & 0x007F,  M40_DATA = >> 7 */
        struct {  unsigned int Unreferenced    :2;
                  unsigned int OnceOnly        :1;
                  unsigned int Effect          :2;   /* set, clear, toggle, hold */
                  unsigned int RevertEffect    :1;
                  unsigned int Audible         :1;
                  unsigned int Value           :4;   /* ticks — or a count, or a delay */
                  unsigned int LocalEffect     :1;
                  unsigned int OrnamentOrdinal :4;
        } A;
        union {
                struct { ... TargetCell :2; TargetMapX :5; TargetMapY :5; } A;   /* remote target */
                struct { ... Multiple :12; } B;    /* local effect, launcher, group generator */
        } B;
} SENSOR;
```

with four different readings of that last field:

| macro | meaning | used by |
|---|---|---|
| `M45_HEALTH_MULTIPLIER` | `Multiple & 0x000F` | group generator |
| `M46_TICKS` | `Multiple >> 4` | group generator |
| `M47_KINETIC_ENERGY` | `Multiple & 0x00FF` | launcher |
| `M48_STEP_ENERGY` | `Multiple >> 8` | launcher |
| `M49_LOCAL_EFFECT` | `Multiple` | regular sensor with a local effect |

**Nothing in the structure says which kind it is.** The sensor's type and the *element of the square it
sits on* decide that between them.

## The type number means different things on different squares

There is no floor-sensor bit and no wall-sensor bit. A sensor on a wall or fake-wall square is reached
by `F275_aszz_SENSOR_IsTriggeredByClickOnWall` when the player clicks it, or by the wall event; a sensor
on any other square is reached by `F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval` when something steps
on or off it.

**Type 3 on a wall is "click with a specific object". Type 3 on a corridor is "party". Same byte.**

Floor sensors do not only live on corridors:

| square | floor sensors |
|---|---|
| corridor | 200 |
| pit | 43 |
| teleporter | 50 |

A pit or a teleporter is a floor you can stand on, so `F276` finds their sensors exactly as it finds the
ones in corridors.

## The ten floor sensor types

| # | triggered by | name | count | levels |
|---|---|---|---|---|
| 0 | — | disabled | **0** | *never used* |
| 1 | `F276` | theron / party / creature / object | 50 | 0, 1, 2, 5, 7, 8, 9, 10, 12 |
| 2 | `F276` | theron / party / creature | 13 | 3, 5, 10, 11, 13 |
| 3 | `F276` | party | 172 | 0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13 |
| 4 | `F276` | object | 1 | 8 |
| 5 | `F276` | party on stairs | **0** | *never used* |
| 6 | `F245` event 5 | group generator | 50 | 2, 3, 4, 5, 7, 8, 9, 10, 11, 12 |
| 7 | `F276` | creature | **0** | *never used* |
| 8 | `F276` | party possession | 7 | 0, 10, 13 |
| 9 | `F276` | version checker | **0** | *never used* |

## The twenty wall sensor types

| # | triggered by | name | count | levels |
|---|---|---|---|---|
| 0 | — | disabled | 52 | 0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13 |
| 1 | `F275` | ornament click | 153 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| 2 | `F275` | click with any object | 15 | 3, 4, 5, 6, 8, 10 |
| 3 | `F275` | click with specific object | 9 | 2, 3, 5, 7, 10 |
| 4 | `F275` | click with specific object removed | 71 | 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| 5 | `F248` event 6 | and / or gate | 29 | 0, 1, 2, 5, 10, 11 |
| 6 | `F248` event 6 | countdown | 4 | 2, 5, 11 |
| 7 | `F248` event 6 | single launcher, new object | **0** | *never used* |
| 8 | `F248` event 6 | single launcher, explosion | 15 | 7, 8, 10 |
| 9 | `F248` event 6 | double launcher, new object | 1 | 10 |
| 10 | `F248` event 6 | double launcher, explosion | 1 | 0 |
| 11 | `F275` | click w/ object removed, rotate sensors | **0** | *never used* |
| 12 | `F275` | object generator, rotate sensors | **0** | *never used* |
| 13 | `F275` | single object storage, rotate sensors | 14 | 0, 1, 2, 3, 4, 5, 9 |
| 14 | `F248` event 6 | single launcher, square object | **0** | *never used* |
| 15 | `F248` event 6 | double launcher, square object | **0** | *never used* |
| 16 | `F275` | object exchanger | 1 | 13 |
| 17 | `F275` | click w/ object removed, remove sensor | 1 | 13 |
| 18 | `F248` — CSB only | end game | **0** | *CSB only* |
| 127 | `F275` | champion portrait | 24 | 0 |

## What a sensor actually does

```c
/* F272_xxxx_SENSOR_TriggerEffect */
if (sensor->A.OnceOnly) M44_SET_TYPE_DISABLED(sensor);        /* Type_Data &= 0xFF80 */
time = G313_ul_GameTime + sensor->A.Value;
if (sensor->A.LocalEffect) {
        F270_xxxx_SENSOR_TriggerLocalEffect(M49_LOCAL_EFFECT(sensor), mapX, mapY, cell);
} else {
        squareType = M34_SQUARE_TYPE(G271_ppuc_CurrentMapData[targetX][targetY]);
        cell = (squareType == C00_ELEMENT_WALL) ? sensor->B.A.TargetCell : C00_CELL_NORTHWEST;
        F268_fzzz_SENSOR_AddEvent(G059_auc_Graphic562_SquareTypeToEventType[squareType],
                                  targetX, targetY, cell, effect, time);
}
```

**A sensor never does anything itself.** It schedules an event on a target square, and the *kind* of
event is looked up from what that square is made of:

```
G059_auc_Graphic562_SquareTypeToEventType = { 6, 5, 9, 0, 10, 8, 7, 0 }
   wall 6   corridor 5   pit 9   stairs 0   door 10   teleporter 8   fake wall 7   ?7 0
```

Stairs map to event type 0, which is not a square event at all — **a sensor aimed at a staircase does
nothing whatsoever**, and not one sensor in the dungeon aims at one.

`Value` is the delay in ticks before the event fires. `OnceOnly` is implemented by
`M44_SET_TYPE_DISABLED`, which ANDs the type field with `0xFF80` — it overwrites the type with 0 and
leaves the Data intact, so **a spent sensor becomes an ornament**. It is the only self-modifying thing
in the dungeon file.

The target cell is only honoured when the target square is a wall; anywhere else it is forced to cell 0.

## Local effects, and the sensor carousel

```c
/* F270_xxxx_SENSOR_TriggerLocalEffect */
if (localEffect == C10_EFFECT_ADD_EXPERIENCE)          /* value 10 */
        F269_xxxx_SENSOR_AddSkillExperience(C08_SKILL_STEAL, 300, cell != CM1_CELL_ANY);
else { G403_i_SensorRotationEffect = localEffect;  ...remember the square and cell... }
```

A local-effect sensor has no target square. Instead it asks for the list of sensors on its own cell to
be **rotated** once the whole list has been walked: `F271` unlinks the first sensor and relinks it after
the last, so the next click sees a different sensor first — and, because `F172` takes the *last*
sensor's ornament, a different picture on the wall. That is the whole mechanism behind torch brackets,
alcove exchangers and every wall button that changes appearance when you press it. The rotation is
deliberately deferred to one call per square, so a run of sensors can only rotate once.

109 of the 616 regular sensors use a local effect: 44 ask for rotate-and-set and 65 for
rotate-and-clear. **The 300-experience Steal reward is never used by any sensor in Dungeon Master.**
The other 507 have a target square, and 81 of those point straight back at the square they are standing
on — which is how a wall button toggles its own alcove.

## Being clicked

`F275_aszz_SENSOR_IsTriggeredByClickOnWall` refuses to look at a sensor unless:

- the sensor type is not 0;
- **there is a leader — unless the type is 127, the champion portrait**;
- the sensor's cell is the cell that was clicked.

That single exception for type 127 is what lets you recruit the very first champion, when there is
nobody to be the leader yet.

Types 11, 12, 13, 16 and 17 — the ones that rotate or remove sensors — additionally only fire when they
are the **last** sensor in the cell's run, because anything after them would be rotated away underneath.
The whole run is counted first and only that many sensors are processed, so a sensor added to the cell
during the walk is not seen until the next click.

## Being stepped on

`F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval` is called whenever anything is added to or removed from
a square, with a flag saying whether this is the party's square. Each floor type asks a different
question of what is now standing there — type 8, the party-possession sensor, is the odd one out:
`F274_xxxx_SENSOR_IsObjectInPartyPossession` walks all four champions' thirty slots, the contents of
every chest they carry, and then the leader's hand. It is the one sensor that can fire without anything
moving.

## How they are set up

| | |
|---|---|
| effect | set 487, clear 65, toggle 84, hold 47 |
| OnceOnly | 149 |
| Audible | 296 |
| RevertEffect | 43 |
| OrnamentOrdinal set | 461 of 683 |

Value, the delay in ticks before the event fires:

| ticks | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 10 | 11 | 12 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sensors | 47 | 561 | 19 | 13 | 4 | 1 | 10 | 2 | 1 | 8 | 1 | 11 | 5 |

561 of the 683 fire one tick later — effectively immediately. The eleven at twelve ticks and the five at
fifteen are the ones that give you time to walk through before the door shuts behind you.

Sensors sharing one cell:

| sensors on the cell | 1 | 2 | 3 | 4 | 5 | 7 | 14 |
|---|---|---|---|---|---|---|---|
| cells | 371 | 104 | 10 | 7 | 5 | 1 | 1 |

The record is **level 10 at (2,12) cell 0: fourteen and/or gates on one wall cell**, with `Data` masks
240, 112, 48 and 16 — `M42_MASK1 = Data & 0x0F` and `M43_MASK2 = Data >> 4` — fanning out to eleven
different target squares. It is a four-bit comparator built entirely out of sensors.

Sensors per level:

| level | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sensors | 38 | 56 | 62 | 37 | 68 | 88 | 32 | 44 | 28 | 45 | 97 | 43 | 30 | 15 |

## Odd corners

- **Ten of the thirty types are never used.** On the floor: 0, 5 (party on stairs), 7 (creature) and 9
  (version checker). On walls: 7, 11, 12, 14, 15 and 18.
- **Type 18, END GAME, does not exist in this engine at all.** It sits behind
  `#ifdef C27_COMPILE_CSB20EN_CSB21EN` — a Chaos Strikes Back addition — and Dungeon Master ends instead
  through `F446_zzzz_STARTEND_FuseSequence`, when Lord Chaos is fused with the Firestaff.
- **All 67 launchers and group generators have the `LocalEffect` bit set, and for them it means nothing
  at all.** Those types never reach `F272`, and their `Multiple` field is a pair of energies or a
  health-and-ticks pair. The bit is simply how the editor marks a sensor that has no target square.
- **A wall sensor of type 0 is not dead weight**: 52 of them exist purely to carry an
  `OrnamentOrdinal`, which is how a wall gets a picture with no behaviour behind it. `F172` takes the
  *last* sensor's ornament while walking the cell, so a disabled sensor placed after a live one silently
  changes what the wall looks like.
- Every one of the 683 SENSOR records in `DUNGEON.DAT` is placed — like armour, and unlike weapons,
  potions and junk, there is no spare.

