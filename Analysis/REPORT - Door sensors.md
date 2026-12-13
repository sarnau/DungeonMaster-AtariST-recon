# Door sensors (DM v1.2 English)

Doors are the **most targeted square type in the game** — and **not one sensor sits on
one**.

```
114 of 683 sensors target a door square      (more than any other type)
  0 of 683 sensors sit on a door square

effects used against a door:  SET 80 (open), TOGGLE 18, CLEAR 12 (close), HOLD 4
```

That asymmetry turns out to be the entire design.

## Why a door has no sensor of its own

Every other switchable square type carries sensors — a wall 390, a corridor 200, a
teleporter 50, a pit 43. A door carries none, because **a door is the only switchable
square that is never a place you can be**. A wall sensor fires when you click the wall you
are facing; a floor sensor fires when something arrives on the square. A closed door square
is neither clickable as a wall nor standable as a floor, so a sensor placed there could
never fire.

So the engine gives the door thing its own one-bit switch instead.

## 1. The door button bypasses the sensor system entirely

`DOOR.Button` is a flag on the door thing. Clicking it in the dungeon view runs, in
`COMMAND.C`:

```c
SOUND_RequestPlay(C01_SOUND_SWITCH, ...);
SENSOR_AddEvent(C10_EVENT_DOOR, x, y, 0, C02_EFFECT_TOGGLE, GameTime + 1);
```

It posts the event straight onto the door's own square. No sensor is consulted — which is
exactly why none needs to be there.

**72 of the 170 doors carry a button**: 42 wooden, 25 stone, 5 lightning, and **neither**
of the two metal-lattice doors on level 13.

## 2. The ZO spell is a button pressed from a distance

When an `EXPLOSION_OPEN_DOOR` reaches a door square, `PROJEXPL.C` does:

```c
if (Door->Button)
    SENSOR_AddEvent(C10_EVENT_DOOR, x, y, 0, TOGGLE, GameTime + 1);
```

The identical two lines as the button click. **ZO does not open doors — it presses buttons
remotely**, and a door with no button ignores it completely.

Which is precisely what the level 2 scroll says: *"SOME DOORS CAN BE OPENED WITH A ZO
SPELL"*. Some — meaning the 72 with a button.

## 3. Breaking it down

Two independent flags on the door thing, plus a defense value per door **set**:

```c
if ((magicAttack && !MagicDestructible) || (!magicAttack && !MeleeDestructible)) return FALSE;
if (attack >= CurrentMapDoorInfo[Door->Type].Defense) -> destroy
```

`G254_as_Graphic559_DoorInfo[4]` is indexed by door set and holds an `Attributes` byte
(bit 2 = animated) and a `Defense` byte; `F174` copies the two entries for the current map
into `G275_as_CurrentMapDoorInfo`.

Only **12 of the 170** doors are destructible, and as noted in the door mechanics report
the magic and melee sets are **identical** — no door resists one kind and not the other.
Ten of the twelve are wooden, two are stone; none of the lightning or lattice doors can be
broken. A destroyed door is state 5, and its event handler returns immediately from then
on, so it can never be closed again.

## 4. And the party itself

A door closing on the party forces itself back open and damages everyone — the portcullis
behaviour. A door closing on a material creature bounces back one quarter and hurts it.

## The four paths, summarised

| | how | count |
|---|---|---:|
| sensor event | 114 sensors, four effects | 114 |
| door button | direct `EVENT_DOOR`, no sensor | 72 doors |
| ZO spell | the same event, gated on the button flag | the same 72 |
| destruction | one-way, state 5 | 12 doors |

plus the two automatic reversals when something is standing underneath.

The busiest target in the dungeon — 114 sensors, 80 of them simply opening it — is also
the only switchable thing with no sensor of its own.

## Output

- `DM v1.2 English/door_sensors.png`
