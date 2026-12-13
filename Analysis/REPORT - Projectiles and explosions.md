# Dungeon Master — projectiles and explosions

![projectiles](projectiles.png)

Data extracted from `DM v1.2 English/files/GRAPHICS.DAT` and `DUNGEON.DAT`; code references are to the
ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/` (`PROJEXPL.C`, `DUNVIEW.C`,
`STARTND2.C`).
Renderer: [render_projexpl.py](render_projexpl.py) · extractor: [projexpl_data.py](projexpl_data.py).

## Two small things, and pools that are not in the file

```c
typedef struct {                       typedef struct {
        THING Next;                            THING Next;
        THING Slot;   /* what is flying */     unsigned int Type     :7;
        unsigned char KineticEnergy;           unsigned int Centered :1;
        unsigned char Attack;                  unsigned int Attack   :8;
        int EventIndex;                } EXPLOSION;           /* 4 bytes */
} PROJECTILE;          /* 8 bytes */
```

**`DUNGEON.DAT` contains no PROJECTILE and no EXPLOSION things at all** — their `ThingCount` entries are
zero. The pools are created at load time from `G236_auc_Graphic559_AdditionalThingCounts`, sixteen bytes
at offset 3038 of graphic 559, which pads every thing type with spare records:

| thing type | in the file | padding | at runtime |
|---|---|---|---|
| door | 170 | +0 | 170 |
| teleporter | 179 | +0 | 179 |
| text | 125 | +0 | 125 |
| sensor | 683 | +0 | 683 |
| group | 182 | +75 | 257 |
| weapon | 107 | +100 | 207 |
| armour | 121 | +120 | 241 |
| scroll | 35 | +0 | 35 |
| potion | 56 | +5 | 61 |
| container | 12 | +0 | 12 |
| junk | 280 | +140 | 420 |
| projectile | 0 | +60 | 60 |
| explosion | 0 | +50 | 50 |

capped at 1024, or 768 for explosions. Each added record gets `Next = C0xFFFF_THING_NONE` so
`F166_szzz_DUNGEON_GetUnusedThing` can hand it out.

The same loop sets the size of the timeline:

```c
if (G298_B_NewGame) G369_ui_EventMaximumCount = 100;
...
if ((thingType == C04_THING_TYPE_GROUP) || (thingType >= C14_THING_TYPE_PROJECTILE))
        G369_ui_EventMaximumCount += G278_ps_DungeonHeader->ThingCount[thingType];
```

**100 + 257 + 60 + 50 = 467 events** — one slot reserved for every creature group and every projectile and
explosion that could exist, plus a hundred for everything else.

**BUG0_16** — if all 60 projectile slots are in use the thrown object is simply orphaned; it vanishes.
Chaos Strikes Back 2.1 drops it on the floor instead.

## Flying

`F219_xxxx_PROJECTILE_ProcessEvents48To49_Projectile`. A projectile occupies a **cell**, and each step
moves it to the next cell round the square:

```c
if ((direction & 1) == (cell & 1)) cell--; else cell++;    cell &= 3;
```

so it crosses a square in two steps — the near pair of cells and then the far pair — and moves on to the
next square only when its cell equals the direction or `M17_NEXT(direction)`, the far edge.

```c
if (KineticEnergy <= StepEnergy) { unlink; delete; return; }     /* out of energy - it falls */
KineticEnergy -= StepEnergy;
Attack = (Attack < StepEnergy) ? 0 : Attack - StepEnergy;
```

**Every step costs `StepEnergy` out of both the kinetic energy and the attack**, so range and damage
decay together and a low step energy buys both at once. Throwing sets
`StepEnergy = GetMaximumValue(5, 11 - throwSkillLevel)`, so a skilled thrower's dagger flies further
*and* lands harder.

Event 48 is the first move only: it turns itself into event 49 and skips every impact check, because the
projectile was created on the thrower's own square. Launcher sensors use event 49 from the start — their
projectile is **linked** onto the wall square rather than **moved** onto it, so it passes straight
through without an impact, and a teleporter on that square will not redirect it either. Champions and
creatures standing there are still hit.

```c
Map_Time += (G272_i_CurrentMapIndex == G309_i_PartyMapIndex) ? 1 : 3;
```

Projectiles on any level other than the party's move at a third of the speed — an optimisation, fixed in
Chaos Strikes Back 2.0.

## The fourteen projectile aspects

| aspect | graphics | size | type | scales with power | used by |
|---|---|---|---|---|---|
| 0 | 316… | 64×11 | back, no rotation | no | ARROW |
| 1 | 319… | 32×11 | back, no rotation | no | DAGGER |
| 2 | 322… | 48×47 | back + rotation | no | AXE, HARDCLEAVE |
| 3 | 325… | 64×15 | no back, rotation | yes | *explosion projectile* |
| 4 | 327… | 64×12 | back, no rotation | no | SLAYER |
| 5 | 330… | 48×47 | back + rotation | no | STONE CLUB |
| 6 | 333… | 48×47 | back + rotation | no | CLUB |
| 7 | 336… | 32×11 | back, no rotation | no | POISON DART |
| 8 | 339… | 96×18 | back, no rotation | no | BOLT BLADE, FURY, FALCHION, SWORD, RAPIER, SABRE, SAMURAI SWORD, DELTA, DIAMOND EDGE, THE INQUISITOR |
| 9 | 342… | 16×15 | no back, rotation | no | THROWING STAR |
| 10 | 344… | 32×28 | no back, no rotation | yes | *explosion projectile* |
| 11 | 345… | 32×11 | no back, no rotation | yes | *explosion projectile* |
| 12 | 346… | 32×28 | no back, no rotation | yes | *explosion projectile* |
| 13 | 347… | 32×24 | no back, no rotation | yes | *explosion projectile* |

## The fourteen projectile aspects

| aspect | graphics | size | type | scales with power | used by |
|---|---|---|---|---|---|
| 0 | 316… | 64×11 | back, no rotation | no | ARROW |
| 1 | 319… | 32×11 | back, no rotation | no | DAGGER |
| 2 | 322… | 48×47 | back + rotation | no | AXE, HARDCLEAVE |
| 3 | 325… | 64×15 | no back, rotation | yes | *explosion projectile* |
| 4 | 327… | 64×12 | back, no rotation | no | SLAYER |
| 5 | 330… | 48×47 | back + rotation | no | STONE CLUB |
| 6 | 333… | 48×47 | back + rotation | no | CLUB |
| 7 | 336… | 32×11 | back, no rotation | no | POISON DART |
| 8 | 339… | 96×18 | back, no rotation | no | BOLT BLADE, FURY, FALCHION, SWORD, RAPIER, SABRE, SAMURAI SWORD, DELTA, DIAMOND EDGE, THE INQUISITOR |
| 9 | 342… | 16×15 | no back, rotation | no | THROWING STAR |
| 10 | 344… | 32×28 | no back, no rotation | yes | *explosion projectile* |
| 11 | 345… | 32×11 | no back, no rotation | yes | *explosion projectile* |
| 12 | 346… | 32×28 | no back, no rotation | yes | *explosion projectile* |
| 13 | 347… | 32×24 | no back, no rotation | yes | *explosion projectile* |

Aspects 0 to 9 are thrown objects and have three bitmaps each — front, side and back. **Aspect 3, the
lightning bolt, belongs to no weapon**: it is reached only through `F142_aqzz_DUNGEON_GetProjectileAspect`
when an EXPLOSION is in flight. Aspects 10 to 13 are the magic projectiles — fireball, default spell,
slime and poison — single bitmaps with no back view and no rotation, scaled by the projectile's own power
instead of by distance.

A weapon with `ProjectileAspectOrdinal` 0 has no aspect of its own and flies as its floor bitmap: a
thrown MACE, TORCH or MORNINGSTAR is drawn exactly as it looks lying on the ground. **Ten of the
forty-six weapons share aspect 8**, the tumbling sword.

## Impacts

`F217_xxxx_PROJECTILE_HasImpactOccured` is asked about each of these in turn, every step:

| impact type | meaning |
|---|---|
| −2 `CM2_ELEMENT_CHAMPION` | the party is on this square |
| −1 `CM1_ELEMENT_CREATURE` | a group is on this square |
| 0 `C00_ELEMENT_WALL` | and a closed, non-imaginary fake wall counts as one |
| 3 `C03_ELEMENT_STAIRS` | only when leaving a stairs square for another stairs square |
| 4 `C04_ELEMENT_DOOR` | checked only when the projectile stays on its own square |

**The two negative values exist purely as impact types** — they are not square elements at all, and they
reuse the very parameter that otherwise carries `M34_SQUARE_TYPE`.

On impact the projectile's `Slot` decides what happens: a VEN POTION becomes a POISON CLOUD and a FUL
BOMB a FIREBALL, each at the potion's own `Power`; an EXPLOSION thing becomes that explosion at the
projectile's kinetic energy; anything else just lands, with a metallic thud for a weapon and a wooden one
for everything else. A lightning bolt halves its attack on impact and vanishes silently if that reaches
zero.

A door only stops a projectile if it is more than a quarter closed, or if
`MASK0x0002_PROJECTILES_CAN_PASS_THROUGH` is clear — and since version 1.1 a **key** can no longer be
thrown through a closed door, because throwing a required key past a locked door could make the game
unfinishable.

## Explosions

Four `EXPLOSION_ASPECT`s and only three bitmaps: SMOKE reuses the POISON bitmap with
`G212_auc_Graphic558_PaletteChanges_Smoke` applied. The aspect struct is two bytes — a byte width and a
height — and nothing else.

| aspect | graphic | size |
|---|---|---|
| 0 FIRE | 348 | 160×111 |
| 1 SPELL | 349 | 128×97 |
| 2 POISON | 350 | 160×91 |
| 3 SMOKE | 350 recoloured | 160×91 |

At full size the native bitmap is blitted directly; at any other scale
`F129_szzz_VIDEO_BlitShrinkWithPaletteChanges` builds a derived bitmap —
`C438_DERIVED_BITMAP_FIRST_EXPLOSION` reserves 3 × 14 of them for fire, spell and poison at scales 4 to
30, plus 15 more for smoke at those scales + 32.

**On the party's own square an explosion is not drawn as a sprite at all.** One of nine full-width
patterns from `C351_GRAPHIC_FIRST_EXPLOSION_PATTERN` — three sizes each for fire, spell and poison,
chosen by `Attack >> 5` — is masked over the whole viewport at a random offset. Smoke borrows the poison
patterns with palette changes.

## What an explosion does

```c
/* F220_xxxx_EXPLOSION_ProcessEvent25_Explosion */
attack = (Explosion->Attack >> 1) + 1;  attack += M02_RANDOM(attack) + 1;
/* except the poison cloud: */
attack = GetMaximumValue(1, GetMinimumValue(Explosion->Attack >> 5, 4) + M05_RANDOM(2));   /* 1 to 5 */
```

| explosion | what it does |
|---|---|
| FIREBALL | damages a door it lands on, through `F232_dzzz_GROUP_IsDoorDestroyedByAttack` |
| LIGHTNING BOLT | the same, at half attack — and nothing at all if that halves to zero |
| HARM NON-MATERIAL | only touches creatures with `MASK0x0040_NON_MATERIAL` |
| POISON CLOUD | damages party or creatures, then `Attack -= 3` and reschedules; dies below 6 |
| SMOKE | `Attack -= 40` and reschedules while above 55; pure decoration |
| REBIRTH STEP1 | turns itself into STEP2 and reschedules |

**Only the poison cloud and the smoke persist** — everything else is a single tick. A cloud thrown at
full strength lingers for about (255−6)/3 ≈ eighty ticks, some twenty seconds, poisoning whatever stands
in it.

The Materializer is the one creature with its own clause: HARM NON-MATERIAL can only hurt it while it is
actually attacking, and then only on the party's own map.

## Odd corners

- A projectile's `EventIndex` points back into the timeline, so `MOVE.C` can read a flying projectile's
  current direction straight out of its pending event — **the event *is* the projectile's velocity**.
- **BUG0_46** falls out of the event-48/49 design: throwing sets
  `G311_i_ProjectileDisabledMovementTicks` so the party cannot walk into its own throw, but shooting and
  spell-casting never do — so you can run into your own fireball.
- **The FLUXCAGE explosion is never drawn as an explosion at all.** `F115` spots it and remembers it
  separately so the four-post cage can be drawn round the square instead. It is also the only explosion
  with an event that *removes* it later — event 24 — rather than expiring on its own.
- An explosion created with cell `C255_SINGLE_CENTERED_CREATURE` sets `Centered` instead of taking a
  cell; that is how a poison cloud fills a whole square rather than sitting in one quarter of it.
- REBIRTH STEP1 waits five ticks before its first event where every other explosion waits one, and it
  draws itself with the **lightning bolt projectile bitmap** rather than any explosion graphic.

