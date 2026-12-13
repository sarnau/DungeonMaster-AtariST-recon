# The fourteen levels as a designed whole (DM v1.2 English)

Everything here is measured from `DUNGEON.DAT` and cross-checked against the ReDMCSB source
under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`. Data module:
[levels_data.py](levels_data.py). Renderer: [render_levels.py](render_levels.py).

Ninety-five reports in this directory take the dungeon apart one mechanism at a time. This one puts
it back together and asks what the fourteen levels are as a single object.

![the fourteen levels](dungeon_levels.png)

## The census

| level | size | diff | floor | floor % | groups | creatures | sensors | objects | texts | creature types introduced here |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 19x19 | 0 | 143 | 40% | 0 | 0 | 38 | 98 | 28 | — |
| 1 | 32x32 | 1 | 521 | 51% | 15 | 32 | 56 | 55 | 5 | Screamer, Mummy |
| 2 | 32x32 | 1 | 485 | 47% | 22 | 47 | 62 | 66 | 12 | Rock, Trolin |
| 3 | 32x32 | 2 | 536 | 52% | 13 | 27 | 37 | 28 | 6 | Ghost, Magenta Worm, Giant Wasp |
| 4 | 30x31 | 2 | 452 | 49% | 12 | 14 | 68 | 35 | 2 | Swamp Slime, Couatl |
| 5 | 32x32 | 2 | 511 | 50% | 18 | 34 | 88 | 41 | 14 | Wizard Eye, Skeleton |
| 6 | 30x31 | 3 | 419 | 45% | 5 | 5 | 32 | 44 | 10 | Stone Golem |
| 7 | 32x32 | 3 | 637 | 62% | 17 | 28 | 44 | 19 | 0 | Giggler |
| 8 | 31x32 | 3 | 490 | 49% | 10 | 11 | 28 | 22 | 3 | Pain Rat, Ruster, Vexirk |
| 9 | 31x32 | 4 | 524 | 53% | 22 | 32 | 45 | 28 | 3 | Giant Scorpion |
| 10 | 31x32 | 5 | 465 | 47% | 23 | 40 | 97 | 33 | 3 | Water Elemental |
| 11 | 32x31 | 5 | 516 | 52% | 16 | 22 | 43 | 34 | 1 | Animated Armour, Materializer, Oitu |
| 12 | 22x20 | 6 | 262 | 60% | 8 | 10 | 30 | 2 | 4 | Black Flame, Demon, Lord Chaos |
| 13 | 26x13 | 6 | 147 | 43% | 1 | 1 | 15 | 33 | 0 | Red Dragon |

**12,087 squares, 6,108 of them floor.** 1,843 things: 683 sensors, 229 junk, 182 groups holding 303
creatures, 179 teleporters, 170 doors, 121 armour, 102 weapons, 91 texts, 46 potions, 28 scrolls, 12
containers.

Levels 1 to 11 are all within a hundred squares of 1,024 — eleven near-identical slabs. Level 0 is a
fifth of that; levels 12 and 13 are about half. The body of the game is deliberately uniform in size,
and the entrance and the endgame are not part of it.

## The stack is registered, and it leans

Every `MAP` header carries an `OffsetMapX` and `OffsetMapY`, and
`F154_DUNGEON_GetLocationAfterLevelChange` adds them, so the fourteen levels live in one shared
coordinate frame 52 squares east–west by 51 north–south. In that frame level 0 sits in the north-west
corner and level 13 in the south-east: **the tower leans steadily south and east as it descends.**

That frame is not decoration. It is what makes the vertical connections work, and they work
perfectly:

```
down-staircases in the dungeon              29
with an up-staircase at the same global XY  29
mismatched                                   0

real pits (not imaginary)                   67
landing on a floor square below             67
landing in rock or off the map               0
```

**Not one broken connection in the entire fourteen-level stack.** The up/down counts balance at every
boundary as well — level 7 has four ways down and level 8 has exactly four ways up, level 11 has three
down and level 12 three up, all the way from 0 to 13.

## Not one teleporter takes you down

Sixteen of the 179 teleporters change level. Every single one goes **up**:

```
L2 -> L1     L3 -> L2     L4 -> L3     L5 -> L4
L6 -> L5     L8 -> L7     L9 -> L7     L12 -> L11    L13 -> L12
```

A teleporter in Dungeon Master is never a shortcut deeper. It is a fall backwards — the thing that
happens when you get a puzzle wrong — and the only ways down are the 29 staircases and the 67 pits.
**Progress is always something the player walks into deliberately.** Nine of the sixteen carry scope 3
(objects, groups and party); four are objects-only, which is how a dropped item is returned to the
level above without the party following it.

## One wall set, one floor set, three door sets

```c
struct { unsigned int FloorSet :4;  WallSet :4;  DoorSet0 :4;  DoorSet1 :4; } D;
```

| | |
|---|---|
| `FloorSet` | **0** on all fourteen levels |
| `WallSet` | **0** on all fourteen levels |
| `DoorSet1` | 1 on all fourteen levels |
| `DoorSet0` | 0 everywhere except levels 6 and 12 (set 3) and level 13 (set 2) |

Dungeon Master's fourteen levels are visually identical apart from three doors. Everything that makes
a level feel different — and they do feel different — comes from its plan, its ornament budget and
what it is full of, never from a change of tileset. Compare Chaos Strikes Back, which uses the sets it
was given.

The header does carry per-level ornament budgets: `WallOrnamentCount` and `FloorOrnamentCount` for the
ones sensors can reference, and `RandomWallOrnamentCount` / `RandomFloorOrnamentCount` for the ones
`F107` sprinkles deterministically from each square's own coordinates. Level 3 gets six random wall
ornaments, level 12 gets one.

## One 4-bit field, six consequences

The `Difficulty` ramp is **0 1 1 2 2 2 3 3 3 4 5 5 6 6** — four plateaus and two steps. It is read in
six places, and between them they touch almost everything:

| where | what it does |
|---|---|
| `F304_CHAMPION_AddSkillExperience` | `experience *= difficulty` — skipped entirely when it is 0 |
| `F230_GROUP_GetChampionDamage` | creature dexterity `+ 2*d` — harder to dodge |
| `F230_GROUP_GetChampionDamage` | creature attack `+ 2*d` — hits harder |
| `F231_GROUP_GetDamageAllCreaturesOutcome` | creature dexterity `+ 2*d` — harder to hit |
| `F231_GROUP_GetDamageAllCreaturesOutcome` | creature defense `+ 2*d` — takes less damage |
| `TIMELINE.C` group generator | health multiplier defaults to `difficulty` when the sensor names none |
| `F337_INVENTORY_SetDungeonViewPalette` | difficulty 0 forces the brightest palette |

So the same swing of the same axe earns **six times** the skill experience on level 13 that it earns on
level 1, and a Skeleton generated there arrives with six times the health. The reward curve and the
threat curve are literally the same number.

Everything else about how hard a level is comes from its **allowed-creature list**. Each map names one
to six types; `F096_DUNGEONVIEW_LoadCurrentMapGraphics` loads only those creatures' graphics, and the
same list is the gate `F139_DUNGEON_IsCreatureAllowedOnMap` tests — so a creature carried down a pit
or through a teleporter is deleted on arrival if the level below does not name it.

```
L0  (none)                                  L7  Giggler, Ghost, Skeleton, Mummy
L1  Screamer, Mummy                         L8  Ruster, Vexirk, Pain Rat
L2  Trolin, Rock, Mummy                     L9  Giggler, Wizard Eye, Skeleton, Giant Scorpion
L3  Rock, Ghost, Magenta Worm, Giant Wasp,  L10 Giant Wasp, Giggler, Trolin, Water Elemental
    Mummy, Screamer                         L11 Animated Armour, Materializer, Oitu
L4  Swamp Slime, Couatl, Screamer           L12 Black Flame, Lord Order, Grey Lord, Lord Chaos, Demon
L5  Giant Wasp, Wizard Eye, Skeleton        L13 Red Dragon
L6  Stone Golem
```

**Every level from 1 to 13 introduces at least one creature the party has never met.** Twenty-five of
the twenty-seven types are placed by hand; the other two, Lord Order and the Grey Lord, are never
placed anywhere — they are named on level 12's list only because Lord Chaos turns into them during the
Fuse sequence and their graphics have to be resident when he does (see
[REPORT - Creature groups and line of sight.md](REPORT%20-%20Creature%20groups%20and%20line%20of%20sight.md)).

Level 1 pairs a creature that barely moves — the Screamer, 120 ticks a step, sight range 1 — with one
that does: the Mummy, 17 ticks and sight 4. That is the whole tutorial.

## 145 kinds of object, and every level adds some

| level | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| kinds present | 49 | 31 | 30 | 22 | 26 | 23 | 37 | 16 | 19 | 22 | 21 | 23 | 2 | 12 |
| **new kinds** | 49 | 15 | 7 | 8 | 11 | 8 | **17** | 4 | 3 | 4 | 9 | 5 | 2 | 3 |

Level 0 lays out 49 kinds as the champions' starting equipment. Every level after it adds between
three and seventeen more, and the last level still adds three. Nothing is introduced twice, and
nothing is held back to the end.

**Level 6 is where the dungeon pays out**: seventeen new kinds in one vault — the Bolt Blade, the
Boots of Speed, the Sceptre of Lyf, Calista, the Crown of Nerra, the Inquisitor, Flamebain, the Winged
and Tourquoise Keys, and the tomb of the incomplete Firestaff (see
[REPORT - Alcove object exchangers.md](REPORT%20-%20Alcove%20object%20exchangers.md)). It is also the
level with the fewest creatures in the game: five, all Stone Golems, and not a single floor sensor.

## Where the game talks to you

| level | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| texts | 28 | 5 | 12 | 6 | 2 | 14 | 10 | 0 | 3 | 3 | 3 | 1 | 4 | 0 |

Twenty-eight of the ninety-one text things sit in the Hall of Champions, one per champion's name and
title. Of the rest, the density is highest on levels 5 and 2 — the levels with the riddles — and
levels 7 and 13 have none at all. **The dungeon stops explaining itself exactly when it starts being
dangerous.**

## What each level is for

Reading the census level by level, the fourteen have distinct jobs and almost none of them repeat:

- **0 — the Hall of Champions.** 143 floor squares, no creature, 98 objects, 24 champion-portrait
  sensors. It is a menu with walls, and its difficulty of 0 both forces full brightness and switches
  off the experience multiplier.
- **1 — the tutorial.** 25 doors, 15 groups, 13 party pressure pads, and the two-creature curriculum
  above.
- **2 — the busiest level in the game.** 47 creatures and 35 clickable wall ornaments, at difficulty 1.
- **3 — the first level that makes monsters instead of holding them.** 536 floor squares, only 27
  placed creatures, but eight group generators.
- **4 — the trap level.** 26 pit squares (25 of them closed) and 49 floor pressure pads, four times
  what any other level has. Fourteen creatures. Almost nothing here kills you directly.
- **5 — the riddle level.** 88 sensors, 27 ornament clicks, 14 texts.
- **6 — the vault.** Five creatures of one type, no floor sensors, seventeen new object kinds.
- **7 — the turn.** The biggest level: 637 floor squares, 62% open, three doors, no text at all, and
  four staircases down.
- **8 — the thin one.** Eleven creatures on 490 squares, the emptiest of the deep levels.
- **9 — the dungeon widens again.** 32 creatures, 45 sensors, four ways down.
- **10 — the machine.** 97 sensors (the most in the game), 14 and/or gates, 12 explosion launchers,
  40 creatures, five keys. Everything at once.
- **11 — the armouries.** 22 creatures, eight and/or gates, the Lyte and Darc sets, the last stairs
  down.
- **12 — Chaos.** 262 floor squares, eleven group generators, two objects. An arena with a spawner.
- **13 — the Dragon.** 147 floor squares, one creature, 33 objects. The hoard, and the complete
  Firestaff sitting in a wall.

Doors peak on levels 1 and 2 at 25 each and then fall away to three on level 7 and two on levels 12
and 13. **The early dungeon is a building; the deep dungeon is a cave.**

## What this says about how it was built

Three properties are hard to get by accident and easy to get if the dungeon was authored as one
artefact rather than fourteen:

1. **Perfect vertical registration.** 29 of 29 staircases and 67 of 67 pits land where they should,
   across a stack whose levels are offset from each other by up to 25 squares east and 32 north.
2. **A monotone introduction curve in two dimensions at once.** Every level from 1 to 13 adds a
   creature type, and every level from 1 to 13 adds object kinds. Neither curve ever stalls and
   neither ever repeats.
3. **A deliberate refusal of variety where it would have been cheap.** One wall set and one floor set
   for the whole game, when the engine supports several and the header has a field for it. The
   variation is all in the plans.

The parts of the dungeon that *are* uneven are uneven on purpose: the difficulty number plateaus
rather than climbing, the creature count swings from 47 on level 2 down to 5 on level 6 and back to 40
on level 10, and the sensor count spikes on 4, 5 and 10. That is pacing, not noise — a level of
puzzles, then a level of treasure, then a level of monsters.

## Output

- `dungeon_levels.png` — all fourteen level plans, the stacked footprint with its 29 staircase pairs,
  and five curves across the dungeon
- [levels_data.py](levels_data.py) — the per-level census, `stair_pairs()`, `pit_landings()`, the
  shared coordinate frame, and the creature and object introduction curves
- [render_levels.py](render_levels.py) — the renderer
