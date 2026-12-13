# Projectile launchers

Seventeen holes in the wall. Thirteen of them are on one level, and all thirteen are fired by a
single logic gate.

## The six types, and the three that are used

| type | | in DM |
|---|---|---|
| 7 | single projectile launcher (new object) | 0 |
| 8 | single projectile launcher (explosion) | **15** |
| 9 | double projectile launcher (new object) | **1** |
| 10 | double projectile launcher (explosion) | **1** |
| 14 | single projectile launcher (square object) | 0 |
| 15 | double projectile launcher (square object) | 0 |

Twelve poison clouds, four fireballs, and one pair of poison darts. Half the launcher types are
never used - and the two square-object types, the ones that pick an object up off their own
square and throw it, are exactly the two that carry BUG0_19.

## Firing one

`F248_xxxx_TIMELINE_ProcessEvent6_Square_Wall` dispatches a wall event to every sensor on the
square, and any launcher whose cell matches the event's cell calls
`F247_xxxx_TIMELINE_TriggerProjectileLauncher`:

```c
ProjectileCell = M18_OPPOSITE(Cell);
SensorType     = M39_TYPE(Sensor);
SensorData     = M40_DATA(Sensor);
KineticEnergy  = M47_KINETIC_ENERGY(Sensor);   /* B.B.Multiple & 0x00FF */
StepEnergy     = M48_STEP_ENERGY(Sensor);      /* B.B.Multiple >> 8     */
LaunchSingleProjectile = (SensorType == C007_...) || (SensorType == C008_...) || (SensorType == C014_...);
if ((SensorType == C008_..._EXPLOSION) || (SensorType == C010_..._EXPLOSION)) {
        First = Second = SensorData + C0xFF80_THING_FIRST_EXPLOSION;
} else {
        ... fetch an object off the square, or create a new one ...
}
if (LaunchSingleProjectile) ProjectileCell = M21_NORMALIZE(ProjectileCell + M05_RANDOM(2));
MapX += G233_ai_Graphic559_DirectionToStepEastCount[Cell],
MapY += G234_ai_Graphic559_DirectionToStepNorthCount[Cell];
G365_B_CreateLauncherProjectile = TRUE;
F212_mzzz_PROJECTILE_Create(First, MapX, MapY, ProjectileCell, Cell, KineticEnergy, 100, 0);
if (!LaunchSingleProjectile) {
        F212_mzzz_PROJECTILE_Create(Second, MapX, MapY, M17_NEXT(ProjectileCell), Cell, KineticEnergy, 100, 0);
}
G365_B_CreateLauncherProjectile = FALSE;
```

The sensor's own **cell** is the direction it shoots. A double launcher puts one projectile in
each of the two cells on the far side; a single launcher picks one of them at random, so you
cannot learn which lane a single hole will use. The projectile is created on the square *in
front of* the wall, not on the wall square itself.

For an explosion launcher the "projectile associated thing" is not a thing at all - it is
`SensorData - 128`, a negative pseudo-thing that the projectile code reads back as an explosion
type. Actual `EXPLOSION` things are only created when the projectile hits something.

## Three bugs, and one that cannot bite

**BUG0_21** - the step energy is ignored. `F212_mzzz_PROJECTILE_Create` is called with `0` where
`StepEnergy` should go, so a launcher projectile never runs out of kinetic energy and travels
until it hits a wall, a creature or the party. Chaos Strikes Back 2.1 fixed it
(`CHANGE8_01_FIX`).

It changes nothing here: **all 17 launchers in Dungeon Master store a step energy of 0 anyway.**

**BUG0_19** - the object-launcher search loops test against `C0xFFFF_THING_NONE` where they mean
`C0xFFFE_THING_ENDOFLIST`, so a square-object launcher that runs out of objects walks off the
end of the thing list and can crash the game. Types 14 and 15 only - and Dungeon Master uses
neither.

**BUG0_20** - a launcher on the edge of the map firing outwards crashes: `MapX` and `MapY` are
stepped one square in the firing direction with no bounds check at all. No launcher in Dungeon
Master sits on a boundary facing out.

All three are latent. The engine ships with them and this dungeon simply never asks.

## What they look like

| ornament | | launchers |
|---|---|---|
| 40 | two small square vents | 1 |
| 41 | two round holes | 14 |
| 42 | two narrow slots | 1 |
| 59 | a full-size portrait of the Grey Lord | 1 |

Three of the four are what you would expect - a pair of small holes in a plain wall, easy to
miss at a glance. The fourth is a picture, and it is the only wall ornament in the game that is
both a portrait and a weapon.

## All seventeen

| level | pos | cell | fires | fires | orn | KE | triggers |
|---|---|---|---|---|---|---|---|
| 0 | (9,0) | 2 south | t10 | explosion 0 FIREBALL | 59 | 120 | 1 |
| 7 | (2,2) | 1 east | t8 | explosion 0 FIREBALL | 40 | 25 | 1 |
| 8 | (22,3) | 3 west | t8 | explosion 0 FIREBALL | 41 | 30 | 3 |
| 8 | (22,4) | 3 west | t8 | explosion 0 FIREBALL | 41 | 30 | 3 |
| 10 | (1,15) | 0 north | t8 | explosion 7 POISON CLOUD | 41 | 140 | 1 |
| 10 | (2,15) | 0 north | t8 | explosion 7 POISON CLOUD | 41 | 150 | 1 |
| 10 | (3,15) | 0 north | t8 | explosion 7 POISON CLOUD | 41 | 160 | 1 |
| 10 | (4,15) | 0 north | t8 | explosion 7 POISON CLOUD | 41 | 160 | 1 |
| 10 | (5,13) | 1 east | t8 | explosion 7 POISON CLOUD | 41 | 200 | 1 |
| 10 | (5,15) | 0 north | t8 | explosion 7 POISON CLOUD | 41 | 170 | 1 |
| 10 | (6,12) | 1 east | t8 | explosion 7 POISON CLOUD | 41 | 255 | 1 |
| 10 | (6,12) | 2 south | t8 | explosion 7 POISON CLOUD | 41 | 190 | 1 |
| 10 | (6,15) | 0 north | t8 | explosion 7 POISON CLOUD | 41 | 180 | 1 |
| 10 | (7,11) | 2 south | t8 | explosion 7 POISON CLOUD | 41 | 255 | 1 |
| 10 | (7,14) | 0 north | t8 | explosion 7 POISON CLOUD | 41 | 255 | 1 |
| 10 | (7,14) | 3 west | t9 | object 55 POISON DART | 42 | 200 | 1 |
| 10 | (8,13) | 3 west | t8 | explosion 7 POISON CLOUD | 41 | 210 | 1 |

## Level 10 - thirteen holes, one switch

Thirteen of the seventeen are on level 10, in the block between (1,11) and (8,15). Every single
one of them is fired by the same sensor:

```
L10 (2,12) c0   wall   type 5   and/or gate
```

An and/or gate keeps a bitmask in its `Data`, one bit per cell, and fires when
`M42_MASK1(Data) == M43_MASK2(Data)`. It is the engine's only piece of combinational logic, and
here it is wired to open fire from every wall in the room at once.

The kinetic energies run 140, 150, 160, 160, 170, 180, 190, 200, 200, 210, 255, 255, 255 -
graded so the far end of the room is hit harder than the near end.

Level 8 is built the other way round: two launchers at (22,3) and (22,4), each armed by three
separate floor sensors laid along the corridor at x 18, 19 and 20 - so the shot comes as you
walk toward it, from the far end of the passage you are walking down. Those two are the only
audible launchers in the game.

## The one on level 0

Level 0 is the Hall of Champions, and it has a launcher in it. The wall at **(9,0)** carries
wall ornament 59 - a full-size portrait of the Grey Lord - and a type 10 double **fireball**
launcher pointing south, kinetic energy 120.

The square it fires into, **(9,1)**, is a closed teleporter that targets itself, and it holds:

```
c0  TELEPORTER  -> (9,1) on its own map, absolute rotation, scope all
c0  TEXT        visible
c0  SENSOR t3   party, data 1 (facing north), effect HOLD  -> (9,1)c2
c0  SENSOR t1   theron/party/creature/object -> (10,1)c0, delay 15
```

(10,1) is a pair of chained and/or gates; one of them fires the launcher after a fifteen-tick
pause. And the text on the square reads:

> IT IS TOO BAD YOU DID NOT DISCOVER THE TRUE SECRET OF THE FIRESTAFF.
> NOW THAT I HAVE IT I HAVE NO FURTHER NEED FOR YOU!

What opens the way in is at **(1,3)**, also a closed teleporter aimed at (9,1), carrying two
party-possession sensors - both asking for object icon **27, THE FIRESTAFF**. Icon 27 is the
plain staff. The finished one, with the Power Gem in it, is icon 28 and does not match.

So this is the losing ending, and it is assembled entirely out of ordinary dungeon parts: a
possession sensor, two self-targeting teleporters, two logic gates, a piece of text and a
fireball launcher wearing a picture. **Nothing in the engine knows about it.**

It also explains a loose end from the teleporters work: (9,1) is the only closed
self-targeting teleporter in the whole dungeon, and therefore the only square that could ever
trigger BUG0_22 - the hang that happens when a self-targeting teleporter is opened with two or
more things standing on it.
