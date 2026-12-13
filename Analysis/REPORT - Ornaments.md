# Wall, floor and door ornaments (DM v1.2 English)

## 1. Where the per-map lists live

Each map's metadata sits immediately after its square bytes, in this order
(`F174_aozz_DUNGEON_SetCurrentMapAndPartyMap`):

```
CreatureTypeIndices[C.CreatureTypeCount]
WallOrnamentIndices [B.WallOrnamentCount]
FloorOrnamentIndices[B.FloorOrnamentCount]
DoorOrnamentIndices [C.DoorOrnamentCount]
```

Decoding all fourteen maps this way, **every map's metadata ends exactly where the next
map's squares begin, and the last one ends at byte 33442 — the end of the file.** That
closes the last unverified region of `DUNGEON.DAT`.

`MAP.B` and `MAP.C` are LSB-first as always:
`B` = WallOrnamentCount(0-3), RandomWallOrnamentCount(4-7), FloorOrnamentCount(8-11),
RandomFloorOrnamentCount(12-15); `C` = DoorOrnamentCount(0-3), CreatureTypeCount(4-7),
unreferenced(8-11), Difficulty(12-15).

## 2. Ornament index → graphic

| kind | formula | graphics each | range |
|---|---|---:|---|
| wall | `121 + index*2` | 2 (far, near) | 121-240, 60 ornaments |
| floor | `247 + index*6` | 6 (distance/side views) | 247-300, 9 ornaments |
| footprints | `241` | 6 | 241-246 (special, ordinal 15) |
| door | `303 + index` | 1 | 303-314, 12 ornaments |

Wall ornament **index 0 is reserved for the inscription**: `SetCurrentMapAndPartyMap`
writes `WallOrnamentIndices[WallOrnamentCount] = 0` past the end of the map's own list,
so an inscription is addressed by ordinal `WallOrnamentCount + 1`. Its graphics 121-122
are the blank engraved plaque the text is drawn onto.

Ordinals are **1-based**: ordinal *n* means `WallOrnamentIndices[n-1]`, and ordinal 0
means "no ornament".

## 3. Placement

Two mechanisms feed the ornament ordinal of a square side:

**Explicit** — a sensor's `A.OrnamentOrdinal` (`DUNGEON.C:1111` for walls, `:1150`/`:1154`
for floors). Of the 683 sensors, **357 of 390 wall sensors and 104 of 293 floor sensors
carry an ornament ordinal**; the rest are purely mechanical.

**Random** — `F170_xxxx_DUNGEON_GetRandomOrnamentOrdinal` returns an ordinal in
`1 .. RandomOrnamentCount`, but it is *not* random at run time: the index is a pure hash
of the square's coordinates, the map index and the map dimensions, modulo 30. The same
wall therefore always shows the same "random" ornament in every playthrough. A side only
takes one if the square byte allows it:

| permission bit | squares |
|---|---|
| wall faces allowing a random ornament | 3887 of 23916 (west 1012, south 974, east 952, north 949) |
| corridor squares allowing a random floor ornament | 2556 of 5547 |
| fake walls allowing a random ornament / footprints | 25 of 87 |

The map's list is therefore partitioned in practice: the first `RandomOrnamentCount`
entries are the random pool and sensors mostly reference entries beyond it. It is a
convention rather than a rule — levels 1, 3 and 5 each have sensors that deliberately
reference a pool entry as well. **No wall sensor anywhere uses ordinal 1**; the lowest
in the whole dungeon is 2.

## 4. What is actually used

Wall ornaments: 56 of the 60 appear in at least one map's list. Never listed anywhere:
**0** (reserved for inscriptions), **9**, **13** and **18** — three finished wall
ornaments with artwork that Dungeon Master never places.

All 9 floor ornaments are used. Of the 12 door ornaments, only **9** is never listed.

Per-map list sizes (wall / floor / door):

```
L0  10/4/1    L4  12/4/2    L8  15/3/3    L12  5/1/0
L1  12/3/3    L5  14/3/4    L9  13/3/2    L13 12/0/1
L2  14/1/4    L6  10/2/3    L10 14/1/2
L3  11/5/1    L7  12/5/2    L11 14/2/4
```

Level 13 has no floor ornaments at all and level 12 has no door ornaments — it also has
the shortest wall list, 5, being mostly the Lord Chaos arena.

The most widely shared wall ornaments are index 7 (levels 2-7, 9-11) and index 25
(levels 7-12); index 43 is the champion mirror, used only on level 0, and 56-58 are the
level 13 dragon-cave murals.

## Outputs

- `DM v1.2 English/ornaments_wall.png` — all 60 wall ornaments, both views, annotated
  with the levels whose list includes each
- `DM v1.2 English/ornaments_floor.png` — 9 floor ornaments plus footprints, all 6 views
- `DM v1.2 English/ornaments_door.png` — 12 door ornaments
- `DM v1.2 English/dungeon_ornaments.csv` — every map's wall/floor/door list with
  ordinal, ornament index, graphic range and sensor usage count
