# Teleporter and stairs sensors (DM v1.2 English)

These two square types sit at opposite ends of the engine's design, and the sensor data
shows it cleanly.

## Stairs: the only square type nothing can be wired to

Three independent facts, from three different places, all agreeing:

1. `SquareTypeToEventType[3] = 0` — stairs map to `EVENT_NONE`, so an event aimed at a
   stairway does nothing
2. **0 of 683 sensors target a stairs square**
3. **0 of 683 sensors sit on a stairs square either**

And the one sensor type designed for them — floor type 5, *"party on stairs"* — has zero
instances **and** is broken: `BUG0_31` tests the wrong local variable, so its condition is
always true and it always skips.

A stairway in Dungeon Master is pure geometry. Nothing observes it, nothing switches it,
and even its destination is computed rather than stored.

## Teleporters: the most heavily wired square type in the game

| sensors sitting **on** | | sensors **targeting** | |
|---|---:|---|---:|
| wall | 390 | door | 114 |
| corridor | 200 | **teleporter** | **91** |
| **teleporter** | **50** | fake wall | 81 |
| pit | 43 | wall | 85 |
| **stairs** | **0** | pit | 73 |
| door | 0 | corridor | 63 |
| | | **stairs** | **0** |

50 sensors sit on teleporter squares and 91 point at one — and **40 of those 91 are
themselves standing on a teleporter**. Teleporters wire to each other more than to
anything else.

## The self-latching teleporter

**29 sensors sit on a teleporter, target their own square, and use effect `HOLD`.**

`HOLD` emits SET while its condition holds and CLEAR when it stops, so a floor sensor of
type 1 (theron / party / creature / object) wired to itself keeps its own teleporter open
exactly while something is standing on it. A self-latching switch built from one sensor
and no extra state — and it is why walking into these teleporters works: the square is
closed until you arrive, and closes again behind you.

```
L0   (9,1)
L5   (11,10)-(17,10), (19,4), (19,5)
L9   the ring, below
L10  (20,20)-(22,23)
```

## Level 9: twelve teleporters in a closed ring

The self-hold set on level 9 is exactly the chain traced in the teleporter analysis:

```
(22,14) (22,15) (22,16) (22,17) (22,18)
(23,18) (24,18) (24,17) (24,16) (24,15) (24,14) (23,14)  -> back to (22,14)
```

Twelve squares, an 11-hop chain that closes on itself — the longest teleporter chain in
the game — each square holding itself open, enclosing the three centre squares
(23,15)-(23,17), which are not teleporters.

## Two separate mechanisms share the square

A teleporter square carries **both**:

- the **square byte** — bit `0x08` open, bit `0x04` visible: what a sensor can change
- the **TELEPORTER thing** — `TargetMapIndex`, target X/Y, `Rotation`, `AbsoluteRotation`,
  `Scope`, `Audible`: where it sends you, and who it sends

A sensor can only open or close a teleporter. It can never change where it goes or its
scope; those live in the thing and are fixed for the whole game. That division is why the
same four effects that open a door work here with no teleporter-specific code anywhere in
the sensor path.

## Why the asymmetry exists

A door, a pit, a fake wall and a teleporter all have an **open bit** in their square byte,
so all four are things a sensor can flip. A stairway has no such bit — its square byte
holds only a direction and an orientation, both fixed at design time — so there is nothing
for an effect to change, and `SquareTypeToEventType` says so with a zero.

The engine is consistent about this the whole way down. The stairs artwork is selected by
the map's `WallSet` rather than a field of its own; the destination is recomputed from
`OffsetMapX/Y` instead of being stored; no sensor sits on one or points at one; and the
sensor type meant to notice the party on a stairway was left unused and broken. Stairs are
the one piece of dungeon furniture with no state at all.

Teleporters are the opposite extreme: the only square type that can move things between
levels, six configuration fields of their own, and more sensor wiring than anything except
doors — including 29 that do nothing but hold themselves open.

## Output

- `DM v1.2 English/teleporter_stairs_sensors.png`
