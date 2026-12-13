# And/or gates

Twenty-nine four-bit comparators wired into the walls, on seven squares. One of them is a
Gray-code counter driving four pits.

## What the sensor actually is

The `Data` field of a wall sensor is nine bits. An and/or gate uses eight of them as two
nibbles:

```c
#define M40_DATA(sensor)   ((sensor)->Type_Data >> 7)
#define M42_MASK1(data)    ((data) & 0x000F)          /* the four input lines, live state */
#define M43_MASK2(data)    (((data) & 0x00F0) >> 4)   /* the pattern it is waiting for    */
```

`F248_xxxx_TIMELINE_ProcessEvent6_Square_Wall`, for every type 5 sensor on the square:

```c
BitMask = 1 << (Event->C.A.Cell);
if (Event->C.A.Effect == C02_EFFECT_TOGGLE) {
        if (M07_GET(SensorData, BitMask)) M09_CLEAR(SensorData, BitMask);
        else                              M08_SET(SensorData, BitMask);
} else {
        if (Event->C.A.Effect) M09_CLEAR(SensorData, BitMask);   /* CLEAR or HOLD */
        else                   M08_SET(SensorData, BitMask);     /* SET           */
}
M41_SET_DATA(Sensor, SensorData);
TriggerSetEffect = (M42_MASK1(SensorData) == M43_MASK2(SensorData)) != Sensor->A.RevertEffect;
if (Sensor->A.Effect == C03_EFFECT_HOLD) {
        F272_xxxx_SENSOR_TriggerEffect(Sensor, TriggerSetEffect ? C00_EFFECT_SET : C01_EFFECT_CLEAR, ...);
} else {
        if (TriggerSetEffect) F272_xxxx_SENSOR_TriggerEffect(Sensor, Sensor->A.Effect, ...);
}
```

The incoming event's **cell** picks which of the four input lines is written; the sensor's own
`Data` remembers the state of all four. It fires when the four bits **equal** the stored
pattern - it is an equality comparator, not a gate in the usual sense, and `MASK2` is fixed in
the dungeon file and never written back.

Two things follow that make it far more powerful than it looks:

- The cell test that the launcher and text branches apply is **absent** here, so one event to a
  square updates **every** and/or gate on it.
- Several gates on the same square with different `MASK2` values therefore decode the same four
  bits into different outputs.

With `Effect = HOLD` the gate reports continuously, setting its target while the pattern matches
and clearing it when it stops. With SET, CLEAR or TOGGLE it fires only on the transition into
the matching pattern.

## Level 10 - four inputs, fourteen gates, four waves

| input | | line |
|---|---|---|
| (0,14) wall | click holding the DIAMOND EDGE | 0 |
| (2,14) floor | still carrying the DIAMOND EDGE | 1 |
| (4,14) floor | still carrying the DIAMOND EDGE | 2 |
| (6,14) floor | still carrying the DIAMOND EDGE | 3 |

All four use effect SET and are once-only, so `MASK1` accumulates `0001 → 0011 → 0111 → 1111`.
Fourteen gates share the square at (2,12) c0, with four different `MASK2` patterns:

| MASK1 | gates | what fires |
|---|---|---|
| 0001 | 3 | launchers at (1,15), (2,15), (3,15) |
| 0011 | 3 | (4,15), (5,15), and the poison-dart launcher at (7,14)c3 |
| 0111 | 4 | (5,13), (6,12)c2, (6,15), (8,13) |
| 1111 | 4 | (6,12)c1, (7,11), (7,14)c0, plus one CLEAR to (8,12) |

The poison-gas room is a **thermometer decoder**. Every new bit sets off a larger volley of
poison-cloud launchers than the last, and the whole escalation is conditioned on the party
still carrying the Diamond Edge. Trip the lines out of order and `MASK1` never matches anything.

## Level 11 - a two-bit Gray-code counter driving four pits

Eight gates on one square, four on cell 0 and four on cell 2, all reading the same four bits.

**The cell-0 four are the next-state logic**, all TOGGLE with a delay of 2, and they target
their own square - so once started, the machine free-runs:

| MASK2 | action |
|---|---|
| 0000 | toggle cell 0 |
| 0001 | toggle cell 1 |
| 0011 | toggle cell 0 |
| 0010 | toggle cell 1 |

**The cell-2 four are the output decoder**, all HOLD:

| MASK2 | target |
|---|---|
| 0000 | (15,11) |
| 0001 | (16,11) |
| 0011 | (16,12) |
| 0010 | (15,12) |

All four targets are **open pits**. The cycle is:

```
00 → 01 → 11 → 10 → 00
```

Exactly one bit changes per step - **a two-bit Gray code**, built out of wall sensors. `HOLD`
means the decoder sets the matching pit and clears the other three, so exactly one of the four
is open at a time. One ornament click at (19,9) starts it, and nothing ever stops it.

## The other seven

| | | |
|---|---|---|
| **L1 (17,20)** | MASK2 0011, HOLD | two ornament clicks on lines 0 and 1 → the door at (18,20) |

A plain AND, and the only one in the game: the door stands open exactly while both switches are
on.

| | | |
|---|---|---|
| **L5 (21,24)** | MASK2 0000, starts 0011 | four ornament clicks, one per line, all TOGGLE → the fake wall at (20,21) |

A combination lock. Two of the four switches begin on and must be turned off; touch either of
the other two and the pattern is wrong again.

| | | |
|---|---|---|
| **L2 (4,27)** | two gates, MASK2 0000 | one clears its own square after 4 ticks, the other toggles the teleporter at (4,28) |

A self-resetting latch: one party sensor at (10,28) starts it and the pair keeps re-arming
itself.

| | | |
|---|---|---|
| **L0 (10,1)** | two gates, MASK2 0001 | one fires the Grey Lord fireball launcher after 15 ticks, the other re-triggers itself after 1 |

A loop with a delay - the picture keeps shooting.

| | | |
|---|---|---|
| **L5 (13,19)** | MASK2 0000, local effect | fed by a type 6 countdown sensor at (13,23) |

The only gate in the game whose input is another timing sensor rather than the player.

## Where they are, and what they drive

| target square type | gates |
|---|---|
| wall | 20 |
| pit | 4 |
| door | 2 |
| teleporter | 1 |
| local | 1 |
| fake wall | 1 |

Twenty of the twenty-nine target a wall square - which is how a gate feeds a launcher, or
another gate.

Only **seven squares** in Dungeon Master carry an and/or gate at all: L0 (10,1), L1 (17,20),
L2 (4,27), L5 (13,19), L5 (21,24), L10 (2,12) and L11 (19,11). Two of those seven account for
twenty-two of the twenty-nine gates.

**None of them wears a wall ornament.** An and/or gate is always invisible - there is nothing
on the wall to click and nothing to see. It is pure machinery, and the only clue the player
ever gets is what it does.

## Effects

| | | |
|---|---|---|
| 17 | SET | fires once when the pattern becomes true |
| 2 | CLEAR | fires once when the pattern becomes true, sending a clear |
| 5 | TOGGLE | fires once when the pattern becomes true, sending a toggle |
| 5 | HOLD | reports continuously: set while it matches, clear while it does not |
| **0** | **RevertEffect** | **never used** |

Not one of the twenty-nine inverts its comparison. The whole `RevertEffect` half of the
mechanism is dead code in this dungeon - alongside launcher types 7, 14 and 15, wall sensor
types 11 and 12, imaginary pits, and floor sensor types 0, 5, 7 and 9.
