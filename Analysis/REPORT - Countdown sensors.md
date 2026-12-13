# Countdown sensors

There are four countdown sensors in Dungeon Master. Two of them share one cell and together
they are the Riddle Room's scorekeeper.

## An up/down counter with a floor at zero

```c
/* F248_xxxx_TIMELINE_ProcessEvent6_Square_Wall, for every type 6 sensor on the square */
if (SensorData > 0) {
        if (Event->C.A.Effect == C00_EFFECT_SET) {
                if (SensorData < 511) SensorData++;
        } else {
                SensorData--;
        }
        M41_SET_DATA(Sensor, SensorData);
        if (Sensor->A.Effect == C03_EFFECT_HOLD) {
                TriggerSetEffect = ((SensorData == 0) != Sensor->A.RevertEffect);
                F272_xxxx_SENSOR_TriggerEffect(Sensor, TriggerSetEffect ? C00_EFFECT_SET : C01_EFFECT_CLEAR, ...);
        } else {
                if (SensorData == 0) {
                        F272_xxxx_SENSOR_TriggerEffect(Sensor, Sensor->A.Effect, ...);
                }
        }
}
```

The count lives in the sensor's own nine-bit `Data` field, so it is saved with the game. A SET
event counts **up**, saturating at 511; anything else counts **down**. It fires when it reaches
zero.

And then it stops for good. The whole body is inside `if (SensorData > 0)`, so once the count
hits zero the sensor ignores every event thereafter - **it cannot be wound back up.** A
countdown is a one-way latch that happens to take several pushes.

Like the and/or gate, it has no cell test: one event to the square steps **every** countdown
sensor on it. That is exactly what the Riddle Room needs.

## All four

| level | pos | cell | count | effect | target | |
|---|---|---|---|---|---|---|
| 2 | (10,13) | 3 | 2 | set | (9,13) c3 | door |
| 5 | (13,23) | 3 | 3 | set | (13,20) c0 | door |
| 5 | (13,23) | 3 | 4 | clear | (13,19) c3 | wall |
| 11 | (27,7) | 3 | 3 | set | (27,6) c0 | fake wall, **once** |

**Level 2 (10,13)** counts two GOLD COINs. Its input is a type 4 sensor at (8,14) - click with
the specific object, and the object is destroyed - sending CLEAR each time. The wall beside it
is inscribed *YOU MUST PAY FOR YOUR ENTRANCE.*

**Level 11 (27,7)** counts three passes over the corridor square at (26,7), a type 2 floor
sensor sending CLEAR, and opens the fake wall at (27,6). It is once-only, so it can never be
re-armed.

## Level 5 - the Riddle Room

Four inscriptions, four alcoves, four answers:

| inscription | | alcove | wants | input line |
|---|---|---|---|---|
| (8,17) c2 | I AM ALL / I AM NONE | (9,17) c2 | MIRROR OF DAWN | 0 |
| (11,17) c2 | A GOLDEN / HEAD AND TAIL / BUT NO BODY | (12,17) c2 | GOLD COIN | 1 |
| (11,23) c0 | I ARCH YET / HAVE NO BACK | (12,23) c0 | BOW | 2 |
| (8,23) c0 | HARD AS ROCKS / BLUE AS SKY / TWINKLE IN WOMANS EYE | (9,23) c0 | BLUE GEM | 3 |

Each alcove carries a type 2 wall sensor (`CLICK_WITH_ANY_OBJECT`, which on an alcove square
`F276` reads as "an object of type Data was placed here"), effect **HOLD**, and - the important
part - **RevertEffect set**. HOLD turns the answer into SET or CLEAR; RevertEffect flips it. So
placing the right object sends CLEAR (count down by one) and taking it back sends SET (count up
by one).

Both countdown sensors sit on (13,23) cell 3 and both receive every one of those events,
because a countdown has no cell test:

- the one that starts at **4** has effect CLEAR and targets (13,19) c3, a wall
- the one that starts at **3** has effect SET and targets (13,20) c0, a door

So **three correct answers open the door**, and the fourth does something else.

## The blank wall that becomes an alcove

Level 5, (13,19), cell 3 holds three things:

```
c3  SENSOR t0   disabled                       ornament 1 (an alcove)   local effect 0
c3  SENSOR t5   and/or gate, MASK1 = MASK2 = 0000, no ornament          local effect 1
c3  JUNK        an IRON KEY
```

`F172_awzz_DUNGEON_SetSquareAspect` assigns the ornament ordinal of **every** sensor it walks,
so the last one wins - and that is the gate, whose ornament ordinal is 0. The wall is blank, and
the key is invisible: ornament 0 draws nothing, and only an alcove ornament makes the engine
draw the objects on a wall square at all.

Answer all four riddles and the count-4 sensor reaches zero and sends CLEAR to that cell. The
gate's `MASK1` and `MASK2` are both 0000, so it matches, fires, and its local effect (1 =
"rotate sensors: clear") rotates the pair. The disabled sensor is now last, its alcove ornament
wins, and **an alcove appears in what was a featureless wall, with an iron key sitting in it.**

That is four mechanisms working together - a countdown, an and/or gate, the sensor-rotation
local effect, and the alcove-ornament rule that decides whether objects on a wall square are
drawn at all - and none of them was written for this puzzle in particular.
