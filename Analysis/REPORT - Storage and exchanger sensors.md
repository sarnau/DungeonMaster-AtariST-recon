# Object storage and exchanger sensors (DM v1.2 English)

Fifteen sensors in the entire game: fourteen shelves and one swap. They are the only
sensors that hand you an object rather than switching a square, and **all fifteen have
target (0,0)** — the transaction itself is the effect.

## Type 13 — single object storage

A one-slot shelf that accepts exactly one object type:

```
hand EMPTY  ->  find an object of type Data in this cell; unlink it and
                put it in the leader's hand                          TAKE
hand FULL   ->  only if the held object IS type Data and the cell is empty:
                remove it from the hand and link it here             PUT
```

Either way it then triggers a **sensor rotation** on that cell, so a stack of them steps
forward with each use. With `Effect == HOLD` the effect is suppressed when the hand was
full — so taking the object fires the sensor and putting it back does not.

## Type 16 — object exchanger

Must be the **last** sensor of its type on the cell, then:

- take the first object lying on the square
- require the held object to be type `Data`
- unlink the square's object, remove the held one, link the held one onto the square, and
  put the square's object into the leader's hand

A straight swap. **There is exactly one in the entire game.** Type 12, the object
*generator*, is never used at all.

## Thirteen of the fourteen shelves are torch holders

```
L0 (3,14)   L1 (5,29)   L1 (15,8)   L1 (15,13)  L1 (30,26)
L2 (28,29)  L2 (31,29)  L4 (13,17)  L4 (22,6)
L5 (2,26)   L5 (3,12)   L5 (10,2)   L9 (16,17)
```

**Twelve of the thirteen already contain a torch** (weapon type 2). Only level 5 (2,26) is
empty — a bracket waiting for you to supply one. That reframes the "13 torch holders"
counted in the click-sensor census: they are not locks at all but wall brackets you can
take from and put back into.

The fourteenth, **level 3 (10,30) north**, is a Gold Key niche — once only — and it too
already holds its key (junk type 17, icon 184).

## The one exchanger is the Power Gem

Level 13, **(24,3) south**. The exchanger asks for **icon 27** — the *incomplete*
Firestaff, weapon type 7 — and the square already holds **weapon type 45**, the *complete*
one.

| | you hold | you receive |
|---|---|---|
| icon | 27 | 28 |
| weapon type | 7 | 45 |
| action set | 11 — PARRY, BRANDISH, FIRESHIELD | 1 — **INVOKE, FUSE, FLUXCAGE** |

So the Power Gem is not an object you pick up. Fusing the gem into the staff is modelled as
a **single swap**: you hand over the plain staff and receive the finished one, which is a
different weapon type with a different action set.

That is why only the complete Firestaff carries INVOKE, FUSE and FLUXCAGE — and why those
three actions, the ones the Lord Chaos endgame needs, cannot be reached before this one
exchange happens. It closes the loop with the action-set report, the object-info report
(two Firestaff entries with different icons and action sets), and the click-sensor report
(the type 17 Zokathra sensor stacked on the same cell, which fires first and deletes
itself).

## Output

- `DM v1.2 English/storage_exchanger.png`
