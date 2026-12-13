# The champion portrait sensors (DM v1.2 English)

Wall sensor type **127**, twenty-four of them, all on level 0 — and the only sensor in the
game that works with no party.

## The one sensor that needs no champion

`F275_aszz_SENSOR_IsTriggeredByClickOnWall` opens with:

```c
if ((G411_i_LeaderIndex == CM1_CHAMPION_NONE) &&
    (SensorType != C127_SENSOR_WALL_CHAMPION_PORTRAIT))
        goto ProceedToNextThing;
```

Every other wall sensor requires a leader. With an empty party **nothing else in the
dungeon can be clicked at all** — which is exactly the bootstrap the game needs, because
you begin with no champions and have to recruit from a mirror before anything will
respond.

## It has no effect and no target

```c
case C127_SENSOR_WALL_CHAMPION_PORTRAIT:
        F280_agzz_CHAMPION_AddCandidateChampionToParty(SensorData);
        goto ProceedToNextThing;
```

It jumps straight past the effect and target handling, so `Effect`, `OnceOnly`,
`RevertEffect`, `Audible`, `Value` and the whole `B` union are never read.

In the data all 24 share Effect 0, OnceOnly 0, Audible 0, Value 1, and their target fields
hold leftover values that mean nothing. **`SensorData` is the only field that matters** —
it is the portrait index.

(This is why the sensor-target analysis classified type 127 as "no target" rather than
resolving its `B` fields: they are not a target, just unused bytes.)

## All 24 share one wall ornament

Every one has `OrnamentOrdinal = 10`. On level 0 that resolves through the map's own list

```
[4, 33, 34, 6, 2, 59, 38, 46, 36, 43]  ->  index 9  ->  global wall ornament 43
                                       ->  graphics 207 and 208
```

and `DEFS.H` names graphic 208 `C208_GRAPHIC_WALL_ORNAMENT_43_CHAMPION_MIRROR`. The mirror
is **one ornament reused twenty-four times**, with the portrait blitted into it from
graphic 26 at run time.

## Three unlinked pieces of data, joined by position

Clicking one calls `F280_AddCandidateChampionToParty(portraitIndex)`, which walks the
*party square's* thing list to the first TEXT thing and decodes it with
`C2_TEXT_TYPE_SCROLL | MASK0x8000_DECODE_EVEN_IF_INVISIBLE` — the champion definition read
in the champion analysis.

So a mirror is three separate pieces of data joined only at click time:

| | holds |
|---|---|
| the **sensor** on the wall | the portrait index |
| the **ornament** | the mirror frame |
| the invisible **TEXT** thing on the corridor square in front | name, title, gender, statistics, skills |

**None of the three references the others.** Only their positions relate them — which is
precisely why matching portraits to champions required the geometric step of stepping one
square out from the wall in the direction of the sensor's cell, and why that step also
settled the north = `y − 1` convention.

## Output

- `DM v1.2 English/portrait_sensors.png` — all 24 mirrors with their champion, wall square
  and facing
