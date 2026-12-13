# Group generators

Fifty of them, on ten of the fourteen levels. Every one is armed by the party stepping on a
square, every one re-arms itself, and one of them can never fire.

## What arms them

A group generator is floor sensor type 6. It never reaches
`F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval` - the dispatch there does
`case C006_SENSOR_FLOOR_GROUP_GENERATOR: continue;` - so it cannot be triggered by standing on
it. It is read only by `F245_xxxx_TIMELINE_ProcessEvent5_Square_Corridor`, when some *other*
sensor sends a `C05_EVENT_CORRIDOR` to its square.

**All sixty triggers in the game are the same thing**: a type 3 floor sensor - the party, and
only the party - with effect SET. Fifty-two sit on corridor squares, six on teleporters and two
on open pits. No creature, no object, no timer and no wall click ever starts a generator.

(The corridor event is also what makes a `TEXT` thing visible, which is why the two live in the
same function.)

## Generating a group

```c
CreatureCount = Sensor->A.Value;
if (M07_GET(CreatureCount, MASK0x0008_RANDOMIZE_GENERATED_CREATURE_COUNT)) {
        CreatureCount = M02_RANDOM(M07_GET(CreatureCount, MASK0x0007_GENERATED_CREATURE_COUNT));
} else {
        CreatureCount--;
}
if ((HealthMultiplier = M45_HEALTH_MULTIPLIER(Sensor)) == 0) {
        HealthMultiplier = G269_ps_CurrentMap->C.Difficulty;
}
F185_auzz_GROUP_GetGenerated(M40_DATA(Sensor), HealthMultiplier, CreatureCount, M04_RANDOM(4), MapX, MapY);
```

The four-bit `Value` is a flag and a count: bit 3 randomises, bits 0-2 hold the number. Fixed
means `Value - 1` extra creatures; random means `RANDOM(count)` extra. The creature type is the
sensor's `Data`, and the group's facing is a fresh random direction.

**The health multiplier defaults to the map's own `Difficulty` when the sensor leaves it at
zero - and 44 of the 50 do.** Difficulty climbs 1, 2, 2, 2, 3, 3, 4, 5, 5, 6 across the ten
levels that have generators, so the same generator design gets harder with depth without anyone
writing a number down.

Six sensors override it:

| | multiplier | map difficulty |
|---|---|---|
| L9 (5,12) | 3 | 4 |
| L10 (3,16) | 6 | 5 |
| L10 (25,20) | 6 | 5 |
| L10 (29,3) | 6 | 5 |
| L12 (2,18) | 3 | 6 |
| L12 (7,1) | 5 | 6 |

Inside `F185_auzz_GROUP_GetGenerated` each creature's health is

```c
Group->Health[i] = (BaseHealth * HealthMultiplier) + M02_RANDOM((BaseHealth >> 2) + 1);
```

and the whole attempt is abandoned if the active group count is within five of the maximum
**while the generator is on the party's map**, or if no `GROUP` thing is free:

```c
if (((G377_ui_CurrentActiveGroupCount >= (G376_ui_MaximumActiveGroupCount - 5)) && (G272_i_CurrentMapIndex == G309_i_PartyMapIndex))
    || ((GroupThing = F166_szzz_DUNGEON_GetUnusedThing(C04_THING_TYPE_GROUP)) == C0xFFFF_THING_NONE)) {
        return C0xFFFF_THING_NONE;
}
```

A crowded level throttles its own spawners.

## Re-arming itself

```c
if (Sensor->A.OnceOnly) {
        M44_SET_TYPE_DISABLED(Sensor);
} else {
        if ((Ticks = M46_TICKS(Sensor)) != 0) {
                M44_SET_TYPE_DISABLED(Sensor);
                if (Ticks > 127) {
                        Ticks = (Ticks - 126) << 6;
                }
                Event.A.A.Type = C65_EVENT_ENABLE_GROUP_GENERATOR;
                M33_SET_MAP_AND_TIME(Event.Map_Time, G272_i_CurrentMapIndex, G313_ul_GameTime + Ticks);
                ... AddEvent ...
        }
}
```

The generator disables itself by rewriting its own type to 0, then books an event to turn
itself back on. The eight-bit delay is piecewise: 1 to 127 are ticks, and 128 to 255 mean
`(n - 126) * 64` - so one field covers both a very short pause and a very long one.

**Not one of the fifty is once-only, and all fifty carry a delay.** Every group generator in
Dungeon Master re-arms.

```c
/* This function enables the first disabled sensor on the square by changing its type
   to C006_SENSOR_FLOOR_GROUP_GENERATOR */
VOID F246_xxxx_TIMELINE_ProcessEvent65_EnableGroupGenerator(Event)
{
        for (Thing = GetSquareFirstThing(MapX, MapY); Thing != C0xFFFF_THING_NONE; Thing = GetNextThing(Thing)) {
                if (M12_TYPE(Thing) == C03_THING_TYPE_SENSOR) {
                        Sensor = GetThingData(Thing);
                        if (M39_TYPE(Sensor) == C000_SENSOR_DISABLED) {
                                Sensor->Type_Data |= C006_SENSOR_FLOOR_GROUP_GENERATOR;
                                return;
                        }
                }
        }
}
```

Two things to notice:

- It re-enables the **first disabled sensor it finds**, not the one that disabled itself - so a
  square carrying a generator and any other disabled sensor would wake the wrong one.
- The loop tests against `C0xFFFF_THING_NONE` where it means `C0xFFFE_THING_ENDOFLIST` - the
  same slip as BUG0_19 in the launchers.

Neither can bite here: **no generator square in Dungeon Master carries a second sensor.**

## The dead one

**Level 12 (12,10)** is a group generator that nothing in the dungeon points at. It sits on a
corridor square with no other sensor on it, and no sensor anywhere on level 12 targets that
square. It is a Black Flame spawner that can never be armed - the only dead generator in the
game.

## The census

| level | generators |
|---|---|
| 2 | 1 |
| 3 | 8 |
| 4 | 2 |
| 5 | 6 |
| 7 | 6 |
| 8 | 2 |
| 9 | 5 |
| 10 | 5 |
| 11 | 4 |
| 12 | 11 |

Eighteen of the twenty-seven creature types are spawned by a generator somewhere:

| creature | generators |
|---|---|
| Black Flame | 11 (all on level 12) |
| Magenta Worm / Worm | 5 |
| Skeleton | 5 |
| Wizard Eye / Flying Eye | 4 |
| Giant Wasp / Muncher | 4 |
| Giggler | 3 |
| Oitu | 3 |
| Screamer, Ghost / Rive, Pain Rat / Hellhound, Trolin / Ant Man | 2 each |
| Giant Scorpion, Swamp Slime, Rock / Rockpile, Mummy, Couatl, Materializer / Zytaz, Water Elemental | 1 each |

Seventeen randomise the count and thirty-three are fixed. **Every one is on a corridor square.**

The re-arm delays span 127 to 5824 ticks. The slowest is level 7 (2,19), a skeleton spawner at
5824; the fastest four are level 9 (27,15) and the three level 10 wasp and ant-man generators at
192 ticks - which is why that corner of level 10 feels endless.

Six generators have more than one trigger square: level 3 (15,6), level 5 (0,19), level 7
(13,15), (17,8) and (24,20) - which has three - and level 10 (3,16), (25,20), (29,3), (6,22) and
level 12 (14,10). Approach from any of them and the same spawner starts.
