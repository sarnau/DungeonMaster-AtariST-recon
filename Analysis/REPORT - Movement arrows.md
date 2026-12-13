# The movement arrows (DM v1.2 English)

The simplest panel on screen, and the one that does the most work per pixel.

## The bitmap

`G002_s_Graphic562_Box_MovementArrows` is 224-319, 124-168 — 96 x 45 — and
`C013_GRAPHIC_MOVEMENT_ARROWS` is exactly that size.
`F395_pzzz_MENUS_DrawMovementArrows` is a single `BlitToScreen` and nothing else. The
panel is never animated and never partially redrawn; it is blitted once at startup and
again whenever an inventory closes.

## Six rectangles in a table

`G448_as_Graphic561_SecondaryMouseInput_Movement[9]`, `MOUSE_INPUT` = `{int Command;
BOX_WORD Box; int Button;}`:

| command | name | x | y | button |
|---|---|---|---|---|
| 1 | `TURN_LEFT` | 234-261 | 125-145 | 2 |
| 3 | `MOVE_FORWARD` | 263-289 | 125-145 | 2 |
| 2 | `TURN_RIGHT` | 291-318 | 125-145 | 2 |
| 6 | `MOVE_LEFT` | 234-261 | 147-167 | 2 |
| 5 | `MOVE_BACKWARD` | 263-289 | 147-167 | 2 |
| 4 | `MOVE_RIGHT` | 291-318 | 147-167 | 2 |
| 80 | `CLICK_IN_DUNGEON_VIEW` | 0-223 | 33-168 | 2 |
| 83 | `TOGGLE_INVENTORY_LEADER` | 0-319 | 33-199 | 1 |
| 0 | terminator | 0-0 | 0-0 | 0 |

The list is scanned in order and the first box containing the pointer wins, so the two
catch-alls have to come last: command 80 is any left click in the dungeon viewport and 83
is a right click anywhere on screen.

The boxes are 28 x 21 and 27 x 21 with a one-pixel gap between them. Columns **224-233**
are the panel's left border and belong to no region at all.

This is the *secondary* table. `F355_hzzz_INVENTORY_Toggle` installs it when the inventory
closes and swaps in `G449_as_Graphic561_SecondaryMouseInput_ChampionInventory[38]` when
one opens — which is why the arrows stop responding while an inventory is up, and why they
are **shaded** rather than erased: `F136_nzzz_VIDEO_ShadeScreenBox(&G002, C00_COLOR_BLACK)`
fills the box with black through `MASK0x8000_SHADE`, which makes `F135` write only every
other pixel column (mask `0x5555`, doubled to `0xAAAA` when the box's top edge is even).

## The keyboard equivalents

`G459_as_Graphic561_SecondaryKeyboardInput_Movement[7]`, `{int Command; int Code;}` where
the high byte of `Code` is the scan code and the low byte the ASCII value — zero for all
six:

| command | scan code | key |
|---|---|---|
| `TURN_LEFT` | 0x52 | Insert |
| `MOVE_FORWARD` | 0x48 | Up arrow |
| `TURN_RIGHT` | 0x47 | Clr/Home |
| `MOVE_LEFT` | 0x4B | Left arrow |
| `MOVE_BACKWARD` | 0x50 | Down arrow |
| `MOVE_RIGHT` | 0x4D | Right arrow |

The four cursor keys are the four moves and the two keys above them are the two turns —
the Atari ST's cursor cluster mapped onto the same two-by-three grid as the on-screen
arrows.

## Three tables for the four move arrows

`F366_xxxx_COMMAND_ProcessTypes3To6_MoveParty` turns the command straight into an index:

```c
movementArrowIndex = command - C003_COMMAND_MOVE_FORWARD;
```

| index | arrow | `G463_as_Graphic561_Box_MovementArrows` | `G465` forward | `G466` right |
|---|---|---|---|---|
| 0 | forward | 263-289, 125-145 | +1 | 0 |
| 1 | right | 291-318, 147-167 | 0 | +1 |
| 2 | backward | 263-289, 147-167 | -1 | 0 |
| 3 | left | 234-261, 147-167 | 0 | -1 |

so the same index picks the box to flash and the step vector to walk. The two **turn**
arrows are not in the table — `F365` passes their coordinates as literals,
`(234, 261, 125, 145)` and `(291, 318, 125, 145)`, which happen to match the mouse table
exactly.

## The click flash is an interrupt

`F362_xxxx_COMMAND_HighlightBoxEnable` draws nothing. It stores four coordinates, sets
`G340_B_HighlightBoxInversionRequested` and calls `Vsync()`. The vertical-blank exception
handler picks the request up, clears it, flips `G341_B_HighlightBoxEnabled` between
`0x0000` and `0xFFFF`, and calls **the same `F006_aamz_MAIN_HighlightScreenBox` the
spell-area caster tabs use** — `not.w` on bitplane 2, so every pixel becomes `colour ^ 4`.

The same routine both turns the flash on and takes it off again, because XOR is its own
inverse. No saved background, no second bitmap, and the flash lands on a frame boundary
for free.

## What one click actually does

**`F365_xxxx_COMMAND_ProcessTypes1To2_TurnParty`**

1. flash the arrow box
2. if the party is standing on stairs, take them and return
3. process sensors for the party *leaving* the square
4. `CHAMPION_SetPartyDirection(direction + 1 or + 3)`
5. process sensors for the party *arriving* on the square

Turning on a staircase walks it. The square is left and re-entered so that any sensor
keyed to the party's facing fires again.

**`F366_xxxx_COMMAND_ProcessTypes3To6_MoveParty`**

1. every champion loses stamina: `(Load * 3) / GetMaximumLoad() + 1`
2. flash the arrow box
3. moving **backward** while on stairs takes them
4. a **stairs** destination takes them
5. blocked by a wall, a door that is not open / one-quarter-open / destroyed, a solid fake
   wall, or a creature already standing there
6. otherwise, move

Walking into a wall is not free: the two champions in the leading cells each take one
point of `C2_ATTACK_SELF` damage to torso and legs, and `C18_SOUND_PARTY_DAMAGED` plays
immediately.

`BUG0_50` is noted in the source on step 1 — the stamina loop runs over **dead** champions
too, using the load they were carrying when they died, so a champion revived at a Vi Altar
comes back with less stamina than he had. CSB 2.1 fixes it with a `CurrentHealth` test.

## When the arrows do nothing

A move command is dropped before it is even dequeued if `G310_i_DisabledMovementTicks` is
still running, or if `G311_i_ProjectileDisabledMovementTicks` is and the direction matches
`G312_i_LastProjectileDisabledMovementDirection`. So a fireball to the face pins the party
against that one direction while leaving the other three free — the arrow still flashes,
the party does not move.

## Outputs

- `movement_arrows.png` — the panel with its click regions, the three states, and the
  input tables (`render_movement_arrows.py`)
