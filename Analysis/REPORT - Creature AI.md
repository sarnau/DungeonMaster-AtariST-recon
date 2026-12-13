# Dungeon Master — the creature AI

![creature AI](creature_ai.png)

Code references are to the ReDMCSB reconstruction under
`decomp/reference/ReDMCSB/SOURCE/ENGINE/` (`GROUP1.C`, `GROUP2.C`, `MENUS.C`).
Renderer: [render_creatureai.py](render_creatureai.py).

Four behaviours, one enormous function — `F209_xzzz_GROUP_ProcessEvents29to41`, five hundred lines of it
— and a monster that can see you better because you are carrying a torch.

## Where the state lives

```c
typedef struct {
        int  GroupThingIndex;
        unsigned char Directions;              /* two bits per creature */
        unsigned char Cells;                   /* two bits per creature; 255 = one centred creature */
        unsigned char LastMoveTime;
        unsigned char DelayFleeingFromTarget;
        unsigned char TargetMapX, TargetMapY;  /* where the party was last seen */
        unsigned char PriorMapX, PriorMapY;    /* where it came from */
        unsigned char HomeMapX, HomeMapY;
        unsigned char Aspect[4];               /* one per creature, bit 7 = is attacking */
} ACTIVE_GROUP;
```

`Behavior` itself lives in the `GROUP` thing, which is saved with the dungeon. Everything above lives in
an `ACTIVE_GROUP`, which exists **only while the group is on the party's map** — and which is not saved.
That is **BUG0_63**: load a saved game and every group's directions and active state are reinitialised.

## The state machine

| behaviour | what it does |
|---|---|
| 0 WANDER | moves toward the party if it can smell it, or follows its scent trail; otherwise moves at random |
| 5 FLEE | runs from its target square |
| 6 ATTACK | casts if it is in range and lined up, otherwise closes for melee |
| 7 APPROACH | moves toward the square where the party was last seen |

- **WANDER → APPROACH** when it sees the party but is not in range to attack.
- **WANDER → ATTACK** when the party is within attack range *and* on the same row or column, or when the
  party bumps into it or attacks it in melee (reaction 31).
- **APPROACH → ATTACK** on the same range-and-alignment test.
- **ATTACK → APPROACH** when reaction 29 fires — danger on the square, from a poison cloud, a closing
  door, or Lord Chaos being surrounded by fluxcages. It moves away first.
- **anything → FLEE** when frightened, when badly hurt, or when a Giggler has just stolen something.
- **FLEE → WANDER** once it is far enough away or the fright wears off.

**Behaviours 1, 2, 3 and 4 do not exist.** The reconstruction marks 2, 3 and 4 as `C2_BEHAVIOR_USELESS`
and so on, and `F209` still tests for them in four places — conditions that can never be true, and that
make the real logic read as something far more complicated than it is.

## Seeing

```c
/* F200_xxxx_GROUP_GetDistanceToVisibleParty */
if (G407_s_Party.Event71Count_Invisibility && !MASK0x0800_SEE_INVISIBLE) return 0;
if (MASK0x0004_SIDE_ATTACK) → sees in all four directions, else only where each creature is facing
sightRange = M54_SIGHT_RANGE(CreatureInfo->Ranges);
if (!MASK0x1000_NIGHT_VISION) sightRange -= G304_i_DungeonViewPaletteIndex >> 1;
if (G381_ui_CurrentGroupDistanceToParty > GetMaximumValue(1, sightRange)) return 0;
return F199_GetDistanceBetweenUnblockedSquares(..., &F197_xxxx_GROUP_IsViewPartyBlocked);
```

`G304_i_DungeonViewPaletteIndex` is the dungeon brightness — 0 in full light, higher as it gets darker.
So **a creature without night vision sees further the brighter your torches are**, and darkness genuinely
hides you, down to a floor of one square. Carrying light is a trade.

Every creature in the group looks in its own direction, and duplicate directions are tested only once.
`F197` blocks sight on walls, closed fake walls, and doors more than half shut whose `DoorInfo` lacks
`MASK0x0001_CREATURES_CAN_SEE_THROUGH`.

## Smelling, and the scent trail

```c
/* F201_xxxx_GROUP_GetSmelledPartyPrimaryDirectionOrdinal */
if (!(smellRange = M55_SMELL_RANGE(info->Ranges))) return 0;
if (((smellRange + 1) >> 1) >= distanceToParty && unblockedPath(..., &F198_IsSmellPartyBlocked))
        return ordinal(G382_i_CurrentGroupPrimaryDirectionToParty);       /* smelled you directly */
if ((scent = F315_arzz_CHAMPION_GetScentOrdinal(mapX, mapY))
    && (G407_s_Party.ScentStrengths[scent - 1] + M04_RANDOM(4) > 30 - (smellRange << 1)))
        return ordinal(directionTowards(G407_s_Party.Scents[scent].Location));   /* followed the trail */
```

A wandering creature that cannot see you can still find you two ways: by smelling you directly through
half its smell range, or by standing on a square you walked over recently and heading the way you went.
**The scent array it reads is exactly the one the FOOTPRINTS spell draws** — the spell shows you what the
monsters are already using.

`F198` blocks smell on walls and closed fake walls only: **a closed door stops sight but not scent.**

## Moving

`F202_xxxx_GROUP_IsMovementPossible`. A creature cannot step onto the edge of the map, a wall, **a
staircase — never, by any creature**, an open pit unless it has `MASK0x0020_LEVITATION`, a closed fake
wall, the party's square, another group's square, or a door shut further than its own height allows:

```c
if (doorState > (door->Vertical ? M51_HEIGHT(attributes) : 1)
    && doorState != C5_DOOR_STATE_DESTROYED && !MASK0x0040_NON_MATERIAL) → blocked
```

`Height` is two bits, so a creature squeezes under a **vertical** door shut by up to its own height — and
a horizontal door always has to be at a quarter or less, whatever the creature is. Non-material creatures
ignore doors entirely. `MovementTicks` 255 means immobile and `F202` returns false before it looks at
anything else.

A creature with **Wariness 10 or more** refuses to walk into an open teleporter it is not allowed
through — the Vexirk, Materializer, Demon, Lord Chaos and Red Dragon. (**BUG0_67**: off the party's map
the group identity global is not set first, so the check may consult the wrong creature type.)

And **the ARCHENEMY — Lord Chaos — is the only creature a FLUXCAGE blocks.** `F202` counts the cages
around him as it tests each direction, which is exactly how the endgame trap is detected.

## Attacking

`F207_xxxx_GROUP_IsCreatureAttacking`. The target cell is worked out from the attacker's own cell and the
direction to the party, so a creature on the left attacks the champion on the left; a single centred
creature picks one of the two front cells at random.

If `M56_ATTACK_RANGE > 1` and either the party is more than one square away or a coin comes up heads, the
creature casts instead of striking:

| creature | projectile |
|---|---|
| VEXIRK, LORD CHAOS | half the time a FIREBALL; otherwise one of HARM NON-MATERIAL, LIGHTNING BOLT, POISON CLOUD or **OPEN DOOR**, at random |
| SWAMP SLIME | SLIME |
| WIZARD EYE | LIGHTNING BOLT, but one time in eight **OPEN DOOR** |
| MATERIALIZER | half POISON CLOUD, half FIREBALL |
| DEMON, RED DRAGON | FIREBALL |

So a Vexirk can throw a door open at you, and a Wizard Eye will occasionally do it by accident — the same
explosion the `ZO` spell fires. Nothing in the game tells the player a monster just cast ZO.

```c
kinetic = (CreatureInfo->Attack >> 2) + 1;
kinetic += M02_RANDOM(kinetic);  kinetic += M02_RANDOM(kinetic);
F212_mzzz_PROJECTILE_Create(thing, ..., GetBoundedValue(20, kinetic, 255), CreatureInfo->Dexterity, 8);
```

A creature's spell is aimed with its **Dexterity** and always flies at step energy 8.

In melee, a creature with `MASK0x0010_ATTACK_ANY_CHAMPION` picks a random living champion; everything
else hits whoever is standing in the target cell and gives up if that cell is empty. A **Giggler** does
not attack at all — `F193_xxxx_GROUP_StealFromChampion` runs instead, and the Giggler then flees.

**BUG0_13** — Lord Order and Grey Lord have an attack range above 1 and no case in that switch, so the
projectile variable is left uninitialised and the game may crash. It never happens in Dungeon Master,
because neither creature is placed anywhere in the dungeon.

## Fear

`F401_xxxx_MENUS_IsGroupFrightenedByAction`. `frightAmount` is 3 for WAR CRY, 6 for BRANDISH and BLOW
HORN, 7 for CALM and 12 for CONFUSE, plus the champion's INFLUENCE skill level, tested against the
creature's `M57` fear resistance. CONFUSE is the strongest fright in the game, and it comes from the
STAFF OF CLAWS — the only weapon that offers it.

## How often a creature thinks

Events 32–36 update a group's or one creature's **aspect**; events 37–41 update its **behaviour**. Events
32 and 37 act on the whole group; 33–36 and 38–41 on one creature each, and those only while the group is
attacking.

```c
Event.A.A.Priority = 255 - CreatureInfo->MovementTicks;
```

so the **fastest creatures are processed first** when several act on the same tick.

Off the party's map only events 32, 33, 37 and 38 are processed at all, the group just shuffles in a
random direction, and the next event is scheduled

```c
GetMaximumValue(GetAbsoluteValue(currentMapIndex - partyMapIndex) << 4, MovementTicks << 1)
```

ticks away — so a group ten levels from you thinks once every 160 ticks instead of every few. In 1.0 and
1.1 it was a flat `max(10, MovementTicks << 1)`.

Reactions are not timeline events. Types −1, −2 and −3 are passed to the same function, which schedules a
real event 31, 30 or 29 after a delay: one tick for "party is adjacent", and for the other two

```c
((MovementTicks + 2) >> 2) - ticksSinceLastMove
```

floored at 1 — **a slow creature reacts slowly, and one that has only just moved reacts more slowly
still.**

**BUG0_14** — in the 1.0 and 1.1 releases, reaction events are not ignored while life is frozen by a
Magical Box. They accumulate and can saturate the timeline. Version 1.2 moved the freeze check above the
reaction branch so reactions are simply dropped.

## What every creature brings to it

| # | creature | move | attack | sight | smell | range | fear | wary | height | dexterity | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Giant Scorpion | 8 | 20 | 3 | 1 | 1 | 9 | 2 | 1 | 55 | — |
| 1 | Swamp Slime | 15 | 32 | 2 | 1 | 3 | 10 | 3 | 1 | 20 | — |
| 2 | Giggler | 3 | 5 | 6 | 3 | 1 | 0 | 7 | 2 | 110 | — |
| 3 | Wizard Eye | 10 | 21 | 10 | 2 | 3 | 10 | 9 | 1 | 80 | sees all round, levitates |
| 4 | Pain Rat | 9 | 8 | 4 | 5 | 1 | 15 | 5 | 2 | 65 | — |
| 5 | Ruster | 20 | 18 | 2 | 2 | 1 | 3 | 4 | 3 | 30 | — |
| 6 | Screamer | 120 | 10 | 1 | 1 | 1 | 15 | 1 | 2 | 5 | sees all round |
| 7 | Rock pile | 185 | 15 | 3 | 4 | 1 | 12 | 2 | 2 | 10 | — |
| 8 | Ghost | 11 | 16 | 3 | 4 | 1 | 6 | 4 | 0 | 80 | sees all round, night vision, sees invisible, levitates, non-material |
| 9 | Stone Golem | 21 | 14 | 3 | 0 | 1 | 15 | 3 | 1 | 35 | — |
| 10 | Mummy | 17 | 12 | 4 | 2 | 1 | 9 | 5 | 1 | 40 | night vision |
| 11 | Black Flame | immobile | 8 | 4 | 3 | 1 | 10 | 5 | 1 | 60 | sees all round, night vision, sees invisible, non-material |
| 12 | Skeleton | 7 | 7 | 3 | 0 | 1 | 9 | 6 | 1 | 80 | night vision |
| 13 | Couatl | 5 | 10 | 3 | 3 | 1 | 3 | 5 | 1 | 88 | night vision, levitates |
| 14 | Vexirk | 10 | 20 | 5 | 3 | 4 | 5 | 13 | 3 | 90 | levitates |
| 15 | Magenta Worm | 18 | 19 | 1 | 10 | 1 | 10 | 1 | 3 | 35 | — |
| 16 | Trolin | 13 | 8 | 3 | 3 | 1 | 4 | 2 | 1 | 41 | — |
| 17 | Giant Wasp | 1 | 16 | 2 | 4 | 1 | 15 | 1 | 1 | 150 | levitates |
| 18 | Animated Armour | 14 | 6 | 5 | 0 | 1 | 15 | 7 | 1 | 70 | — |
| 19 | Materializer | 5 | 18 | 8 | 2 | 3 | 7 | 10 | 0 | 65 | levitates, non-material |
| 20 | Water Elemental | 25 | 25 | 1 | 3 | 1 | 7 | 7 | 1 | 50 | sees all round, night vision, non-material |
| 21 | Oitu | 7 | 15 | 2 | 5 | 1 | 6 | 6 | 1 | 60 | — |
| 22 | Demon | 10 | 14 | 4 | 3 | 4 | 15 | 11 | 1 | 75 | night vision |
| 23 | Lord Chaos | 12 | 22 | 9 | 3 | 6 | 3 | 15 | 1 | 130 | night vision, sees invisible, levitates, archenemy |
| 24 | Red Dragon | 13 | 28 | 5 | 6 | 3 | 7 | 11 | 1 | 70 | — |
| 25 | Lord Order | 12 | 22 | 9 | 3 | 6 | 3 | 15 | 1 | 130 | night vision, sees invisible, levitates, archenemy |
| 26 | Grey Lord | 12 | 22 | 9 | 3 | 6 | 3 | 15 | 1 | 130 | night vision, sees invisible, levitates, archenemy |

`move` is `MovementTicks`, `attack` is `AttackTicks`; `sight`, `smell` and `range` are the three nibbles
of `Ranges`; `fear` is `M57_FEAR_RESISTANCE` and `wary` is `M59_WARINESS` out of `Properties`.

Nine creature types have an attack range above 1 and can therefore cast. Everything else has to close to
melee. Wariness 10 or more is what makes a creature refuse a teleporter it is not allowed through.

