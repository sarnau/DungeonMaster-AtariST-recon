# Fountains

A fountain is a wall ornament like any other, with one extra property: the engine keeps a
list of which ornament indices count as fountains, and the click handler on the front wall
consults that list before deciding what to do with the object in the leader's hand.

## The ornament

```c
#define C001_FOUNTAIN_ORNAMENT_COUNT 1
int G193_ai_Graphic558_FountainOrnamentIndices[C001_FOUNTAIN_ORNAMENT_COUNT] = { 35 };
```

Read out of graphic 558 at offset 3206. One entry. Ornament 35 uses wall-ornament
coordinate set 1, so it is drawn from graphic `122 + 2*35 = 192` (front view, 96x56) at
`x 64-159, y 36-91` when the party stands directly in front of it, and from graphic
`121 + 2*35 = 191` for the side views.

Every array in the engine that is dimensioned by the fountain count is therefore an
array of one:

```c
int  G268_ai_CurrentMapFountainOrnamentIndices[C001_FOUNTAIN_ORNAMENT_COUNT];  /* init -1 */
char G288_B_FacingFountain;
```

`G268` is filled per map at load time by walking that map's own ornament list looking for
35, and holds the **per-map ordinal** (1..n), or -1 when the map does not use the fountain
at all. `G288_B_FacingFountain` is set by `F107` while drawing the D1C front wall and
cleared again on every frame, which is what makes the click test below cheap: by the time
the player can click, the engine already knows whether the wall it drew is a fountain.

## What clicking a fountain does

`COMMAND.C:825`, inside the `G291[5]` front-wall hit test, immediately after the
`G286_B_FacingAlcove` branch:

```c
if (G288_B_FacingFountain) {
    iconIndex = F033_aaaz_OBJECT_GetIconIndex(thing);
    weight    = F140_yzzz_DUNGEON_GetObjectWeight(thing);
    if ((iconIndex >= C008_ICON_JUNK_WATER) && (iconIndex <= C009_ICON_JUNK_WATERSKIN)) {
        junk->ChargeCount = 3;                       /* Full */
    } else {
        if (iconIndex == C195_ICON_POTION_EMPTY_FLASK) {
            ((POTION*)junk)->Type = C15_POTION_WATER_FLASK;
        } else { goto T377_019; }
    }
    F296_aizz_CHAMPION_DrawChangedObjectIcons();
    G407_s_Party.Champions[G411_i_LeaderIndex].Load += GetObjectWeight(thing) - weight;
}
T377_019:
F372_xxxx_COMMAND_ProcessType80_ClickInDungeonView_TouchFrontWall();
```

Three outcomes:

| in hand | result |
|---|---|
| icon 8 or 9 - the waterskin, empty or full | `ChargeCount = 3` (full) |
| icon 195 - an empty flask | `Type = C15_POTION_WATER_FLASK`, i.e. icon 163 |
| anything else | nothing; falls through to `TouchFrontWall` |

The `Load` line is the detail worth noticing. The weight is sampled *before* the change and
again *after*, and the difference is added to the leader's carried load on the spot. Water
is heavy, so filling a skin at a fountain makes that champion measurably slower to swing a
weapon immediately, with no separate bookkeeping anywhere else.

An empty flask is not "refilled" - it is **retyped**. The same `POTION` thing has its `Type`
field overwritten, so the object identity is preserved and only its icon and name change.

### Crossed constant names

`F033_aaaz_OBJECT_GetIconIndex` does `if (ChargeCount) iconIndex++`, so a waterskin is icon
8 when empty and icon 9 when full. The game's own object-name table calls **8 = WATERSKIN**
and **9 = WATER**, while the ReDMCSB constants are `C008_ICON_JUNK_WATER` and
`C009_ICON_JUNK_WATERSKIN` - the other way round. The range test `>= 8 && <= 9` covers both
states either way, so the mix-up is harmless, but the constant names in the source are wrong.

## Where the fountains are

Three of the fourteen maps name ornament 35 in their ornament list:

| level | ordinal | list length | random set | in the random set |
|---|---|---|---|---|
| 1 | 3 | 12 | first 3 | yes |
| 4 | 3 | 12 | first 5 | yes |
| 8 | 11 | 15 | first 4 | no |

Only four squares in the whole dungeon carry an explicit fountain sensor:

| level | position | cell | sensor |
|---|---|---|---|
| 1 | (6,30) | 0 | type 0, disabled - decoration |
| 1 | (18,25) | 2 | **type 4, data 125** |
| 8 | (1,28) | 3 | type 0, disabled - decoration |
| 8 | (12,16) | 2 | type 0, disabled - decoration |

Level 4 has **no** explicit fountain sensor at all. Every fountain a player sees on level 4
is placed by the random-ornament generator.

### The random ornaments

```c
F169: return ((((v1 * 31417) >> 1) + (v2 * 11) + OrnamentRandomSeed) >> 2) % modulo;

F170: index = F169(2000 + (mapX << 5) + mapY,
                   3000 + (mapIndex << 6) + width + height, 30);
      if (allowed && index < ornamentCount) return index + 1; else return 0;
```

Deterministic, despite the name - the same dungeon always decorates the same walls the same
way, which is why every player's map of level 1 looks identical. A wall square gets the
fountain when the hash lands exactly on its ordinal, a 1-in-30 chance per eligible wall on
levels 1 and 4. Level 8 lists the fountain at ordinal 11, past its random set of the first
4, so its only two fountains are the two placed by hand.

There is a gap here. `F171` deletes a randomly assigned ornament when it turns out to be an
**alcove** on a fake wall - an alcove you could put objects into and then walk through would
be visibly broken. There is no equivalent test for fountains. A fake wall can be given a
random fountain, and filling a waterskin at it works exactly as it would on a real wall.

## The coin-operated fountain

Level 1, (18,25) cell 2:

```
sensor type 4   C004_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED
data 125        COPPER COIN
effect 0        set,  value 1,  audible
target          (17,26) cell 0
```

(17,26) on level 1 is a **door** (square byte 0x94). Click that fountain with a copper coin
in the leader's hand, the coin is consumed, and the door beside it opens.

This is the only fountain in the entire dungeon that does anything beyond filling a
waterskin. The other three explicit ones are sensor type 0 - present, drawn, disabled - and
every randomly placed one is pure decoration.

Note also the ordering in the click handler: the fountain branch runs **after** the
`G286_B_FacingAlcove` branch, so a square that was somehow both would behave as an alcove
and never as a fountain. In practice the two lists are disjoint - alcoves are ornaments
1, 2 and 3, the fountain is 35 - so the precedence never has to be resolved.
