# The alcoves (DM v1.2 English)

Three of the sixty wall ornaments are alcoves: you can put objects into them, and one of
the three is also the Vi Altar.

## What makes an alcove an alcove

```
G192_auc_Graphic558_AlcoveOrnamentIndices = {1, 2, 3}
```

All three are coordinate set 1 — x 64-159, y 36-91 at D1C, the largest wall-ornament box
there is. Ornament 1 is a plain square recess, 2 the Vi Altar, 3 a rounded arch.

When a map loads, `DUNVIEW.C` walks the map's ornament list and records where each of the
three landed:

```c
G267_ai_CurrentMapAlcoveOrnamentIndices  /* initialised to -1, filled per map */
G266_i_CurrentMapViAltarWallOrnamentIndex /* set when ornamentIndex == 2 */
```

so `F149_aawz_DUNGEON_IsWallOrnamentAnAlcove` is a three-entry lookup against the *current
map's* ornament positions, not a global test on the ornament number.

## Exactly one object has a picture of itself in an alcove

```c
if (drawingAlcoveObjects && (aspect->GraphicInfo & MASK0x0010_ALCOVE) && !viewLane)
        nativeBitmapIndex++;
```

Of the eighty-five entries in `G209_as_Graphic558_ObjectAspects`, **exactly one** carries
`MASK0x0010_ALCOVE`: aspect 0, the **chest**. Its alcove image is simply the next graphic —
360 on the floor, 361 in an alcove, the same chest drawn a few pixels narrower so it sits
inside the recess. Every other object in the dungeon is drawn in an alcove with the same
bitmap it uses on the floor.

The alcove image is also never mirrored: the flip-on-right test explicitly excludes it.

## Where an alcove's contents are drawn

`G218_aaaauc_Graphic558_ObjectCoordinateSets[cs][viewSquare][C04_VIEW_CELL_ALCOVE]`, one
(x, y) pair per view square:

| view square | cs 0 | cs 1 | cs 2 |
|---|---|---|---|
| D3C | 112, 64 | 112, 63 | 112, 65 |
| D3L | 24, 64 | 24, 63 | 24, 65 |
| D3R | 194, 64 | 194, 63 | 194, 65 |
| D2C | 112, 74 | 112, 73 | 112, 76 |
| D2L | 3, 74 | 3, 73 | 3, 76 |
| D2R | 219, 74 | 219, 73 | 219, 76 |
| D1C | 112, 94 | 112, 89 | 112, 98 |
| D1L / D1R / D0C | 0, 0 | 0, 0 | 0, 0 |

x is the object's **centre** and y its **bottom** edge:

```c
X = coordinateSet[C0_X];   Box.Y2 = coordinateSet[C1_Y];
Box.Y1 = Box.Y2 - (height - 1);
Box.X1 = X - byteWidth + 1;  Box.X2 = X + byteWidth;
```

with a shift set then nudging each successive object in a pile so they do not stack exactly.
Alcove piles start at shift index 2 and wrap at 14, rather than the ordinary `& 0x0F`.

Seven of the ten view squares show alcove contents. D1L, D1R and D0C are all `(0, 0)` — an
alcove beside you or on your own square simply is not drawn, and a zero y is the engine's
not-visible marker.

The alcove is always on the side of the wall facing the party:
`L0139_i_Cell = M18_OPPOSITE(direction)`.

## Every alcove in the dungeon

Counted by walking every wall and fake-wall square's sensors and resolving each ornament
ordinal through its own map's list:

| level | ornament 1 | ornament 2 (Vi Altar) | ornament 3 | distinct squares |
|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 2 | 3 | 1 | 0 | 4 |
| 5 | 5 | 1 | 0 | 6 |
| 6 | 0 | 0 | 17 | 13 |
| 8 | 2 | 0 | 0 | 2 |
| 10 | 10 | 0 | 0 | 10 |
| 11 | 0 | 0 | 2 | 2 |
| 12 | 0 | 0 | 1 | 1 |
| 13 | 1 | 1 | 0 | 2 |
| **all** | **22** | **4** | **20** | |

Levels 3, 4, 7 and 9 have none. Level 6 has seventeen alcoves on thirteen squares — some
walls carry one on more than one side. The four Vi Altars are at level 0 (4,18), level 2
(28,30), level 5 (24,27) and level 13 (12,1).

Every one of these sensors is **type 0**, `C00_SENSOR_WALL_DISABLED`. They do nothing at
all. An alcove is purely an ornament with a flag; all the behaviour lives in the renderer
and the click handler.

## Random alcoves, and the guard against them

A map's **first** `RandomWallOrnamentCount` ornaments are also scattered at random on plain
wall squares. Two levels put an alcove in that set:

| level | random count | first entries | alcove in the set |
|---|---|---|---|
| 3 | 6 | 1 4 6 12 33 37 | ornament 1 |
| 4 | 5 | 1 33 35 12 36 | ornament 1 |

which is why `F171_xxxx_DUNGEON_SetSquareAspectRandomWallOrnamentOrdinals` ends with a loop
that deletes any random ornament that turns out to be an alcove when the square is a fake
wall or off the edge of the map. A fake wall opens; an alcove in one would take an object
and then swallow it.

## Facing one, and dropping into it

`F107` sets two globals while it draws the wall ornament straight ahead:

```c
G286_B_FacingAlcove  = isAlcove;
G287_B_FacingViAltar = (ornamentIndex == G266_i_CurrentMapViAltarWallOrnamentIndex);
```

and copies the ornament's box into `G291_aauc_DungeonViewClickableBoxes[5]` — the same slot
the door button uses, which is safe because a square is either a door or a wall. Both
globals are cleared at the top of every frame, so they describe only what is on screen right
now.

A click in the viewport with something in the leader's hand then calls
`F374_xxxx_COMMAND_ProcessType80_ClickInDungeonView_DropLeaderHandObject(C04_VIEW_CELL_ALCOVE)`
when `G286_B_FacingAlcove` is set.

And the one special case:

```c
if (droppingIntoAnAlcove && G287_B_FacingViAltar &&
    (F033_aaaz_OBJECT_GetIconIndex(thing) == C147_ICON_JUNK_CHAMPION_BONES))
```

— dropping a champion's bones into a Vi Altar is what brings them back.


## The Vi Altar rebirth, and why it can never happen

Dropping **Bones** into an alcove that is the Vi Altar schedules `C13_EVENT_VI_ALTAR_REBIRTH` with the
champion index in the event's `Priority` and a step counter in its `Effect`. The event then reschedules
itself twice:

| step | |
|---:|---|
| 2 | create `EXPLOSION_REBIRTH_STEP1`, wait 5 ticks |
| 1 | find the bones whose `ChargeCount` matches the champion index, unlink it, wait 1 tick |
| 0 | `F283_CHAMPION_ViAltarRebirth()` - the champion returns |

The champion index is carried in the bones object's own `ChargeCount`, which is why a particular pile of
bones resurrects a particular champion.

The machinery is complete and works. What is missing is its input - **BUG0_25**:

> *"When a champion dies, no bones object is created so it is not possible to bring the champion back to
> life at an altar of Vi."*

The same comment records the second half: when a rebirth *does* occur the bones thing is unlinked but
never marked unused, so it becomes an orphan. After enough champion deaths every JUNK thing is
exhausted and the game can create no more - which also stops the Screamer, Rockpile, Magenta Worm, Pain
Rat and Red Dragon dropping their remains. Only CSB 2.1 fixes it (`CHANGE8_03_FIX`, a one-line
`Next = THING_NONE`).

So all four Vi Altars in Dungeon Master are decoration: ornament 2, sensor type 0 (disabled), with an
inscription beside three of them - `VI / ALTAR OF / REBIRTH` on levels 0 and 2, `ALTAR OF VI` on level 5
- advertising a resurrection the game cannot perform. The one on level 13, in the dragon's lair, is
unmarked. It also explains why `BONES` is one of the junk types never placed in the dungeon: it was only
ever meant to be created on death.

*(Merged from the former `REPORT - Alcoves and Vi altars.md`.)*

## Outputs

- `alcoves.png` — all three at D1C, the chest's two bitmaps, a chest composited into an
  alcove at the engine's own anchor, and the dungeon-wide census (`render_alcoves.py`)
