# Pit and fake wall sensors (DM v1.2 English)

Pits and fake walls share the same `0x08` open bit in the square byte and the same four
effects, but the dungeon uses them in exactly opposite ways.

## Pits — 43 sensors sit on one, 73 point at one

Every one of the 43 is a floor pressure plate — 42 of type 3 (party), 1 of type 4
(specific object). Three facts fall straight out of the data:

- **none sits on an open pit** — you cannot stand on a hole
- **none targets its own square** — unlike the 29 self-latching teleporters
- **41 of the 43 are on one level: level 4**

Of the 73 sensors that target a pit, **40 are themselves standing on a pit**. Effects:
toggle 29, set 21, clear 17, hold 6.

## Level 4 — a 5×5 block of pits that rearranges itself

x = 13-17, y = 5-9 is **25 closed pits**, sealed by wall on every side except an entrance
at (12,5) and an exit south at (15,10). Across those 25 squares sit **41 pressure plates**,
and almost every one targets an *adjacent* pit:

```
(15,7)  SET    (14,7) (15,6) (16,7) ... and (12,5), the corridor you came in by
(16,9)  TOGGLE (15,9), TOGGLE (16,8), CLEAR (17,9)
(17,9)  TOGGLE (16,8), TOGGLE (17,8)
```

Stand on a pit and the floor changes around you. The block behaves like a cellular
automaton of trapdoors — the safe route through it exists only while you are standing in
the right places. **Exactly one** of the 41 plates points outside the block:
`(15,7) SET (12,5)`.

Twenty-five pits, forty-one plates, and not one line of special-case code — ordinary type
3 party sensors targeting ordinary pit squares.

## Fake walls — 0 sensors sit on one, 81 point at one

**No sensor ever sits on a fake wall**, which follows from what a fake wall is: while
closed it is indistinguishable from a wall, so nothing could reach a sensor on it. All 81
of its sensors are elsewhere — 70 on real walls, 11 on corridors.

The effects are lopsided in the other direction from pits: **set 56**, toggle 18, clear 6,
hold 1. A fake wall is overwhelmingly something you *open*.

**75 distinct fake walls are targeted out of 87**, and the twelve that are not are exactly
the twelve **imaginary** ones — they need no mechanism at all, because you walk straight
through them. That is the same one-to-one match found in the fake wall analysis, now
confirmed from the sensor side.

## The symmetry

| | pit | fake wall |
|---|---|---|
| sensors sitting on it | 43 | **0** |
| sensors targeting it | 73 | 81 |
| dominant effect | toggle | **set** |
| what it is | a floor you stand on that can vanish | a wall that can stop existing |

A pit is a floor, so its sensors are on the square itself and it is a trap that
reconfigures. A fake wall is a wall until it opens, so every sensor is elsewhere and it is
a door pretending not to exist.

Both refuse to close on someone, but for different reasons: a pit does not need to,
because opening one *is* the point; a fake wall re-queues its event rather than closing on
the party or a material creature. The one thing neither can do is close on you the way a
door can.

## Output

- `DM v1.2 English/pits_fakewalls.png` — the level 4 pit network drawn as a graph
