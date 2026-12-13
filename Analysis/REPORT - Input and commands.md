# The input and command system

Everything the player can do is one of 108 small integers. A click is resolved against a list of screen
rectangles held in graphic 561, a keypress against a list of key codes; either way the result is a command
number pushed onto a five-slot ring, and one long `if`-chain in `F380` turns it back into a function call.

![input and command system](input_command.png)

---

## 1. Where a click comes from

```asm
S075_aaak_MOUSE_Exception70Handler_IKBD_MIDI_MouseStatus:
        move.b  (A0),D0                    /* mouse status from the IKBD controller */
        andi.w  #0x0003,D0                 /* bit 0 = right button, bit 1 = left button */
        cmp.w   G588_i_MouseButtonsStatus(A4),D0
        beq.s   T075_001                   /* nothing changed */
        jsr     S076_aaal_MOUSE_OnMouseButtonsStatusChange(PC)
T075_001:
        move.b  1(A0),D0                   /* DeltaX, a signed byte of accumulated motion */
        add.w   G589_i_MousePointerHotspotX(A4),D0        /* clamped to 0..319 */
        move.b  2(A0),D0                   /* DeltaY, clamped to 0..199 */
```

Exception 70 is the Atari's IKBD packet interrupt. The handler is pure assembly, keeps the pointer position
in two globals and clamps it to the screen itself - there is no operating-system mouse in this game.

`S076_aaal_MOUSE_OnMouseButtonsStatusChange` is guarded by a `tas` semaphore so a change is processed
exactly once, and it calls `F359_hzzz_COMMAND_ProcessClick` only when a button goes **down**. Releasing a
button instead sets `G332_B_StopPressingEye` or `G334_B_StopPressingMouth` for the main loop to notice -
which is why the eye and the mouth are the only two controls in the game that respond to being *held*.

## 2. The table lookup

```c
int F358_xxxx_COMMAND_GetCommandFromMouseInput_COPYPROTECTIONC(mouseInput, x, y, buttonsStatus)
{
        if (mouseInput == NULL) return C000_COMMAND_NONE;
        while (command = mouseInput->Command) {
                if ((x <= mouseInput->Box.X2) && (x >= mouseInput->Box.X1) &&
                    (y >= mouseInput->Box.Y1) && (y <= mouseInput->Box.Y2) &&
                    (buttonsStatus & mouseInput->Button)) break;
                mouseInput++;
        }
        return command;
}
```

A linear scan, first match wins, terminated by a zero `Command`. No z-order, no hit-testing tree - just an
ordered list of rectangles, and the primary table is always searched before the secondary one.

```c
typedef struct {              typedef struct {                typedef struct {
        int Command;                  int Command;                    int X;
        BOX_WORD Box;                 int Code;                       int Y;
        int Button;           } KEYBOARD_INPUT;   /* 4 bytes */       int Command;
} MOUSE_INPUT;  /* 12 bytes */                                } COMMAND;  /* 6 bytes */

#define MASK0x0001_MOUSE_RIGHT_BUTTON 0x0001
#define MASK0x0002_MOUSE_LEFT_BUTTON  0x0002
```

`Button` is a **mask**, not a value, and the test is `buttonsStatus & mouseInput->Button` - an entry with
both bits set would match either button. No table in Dungeon Master does that; the sleeping and frozen
tables list the same rectangle twice instead, once per button.

Across graphic 561 there are **127 rectangles in 21 mouse tables** (119 left-button, 8 right-button) and
**15 key bindings in 4 keyboard tables**. Between them they produce 108 of the 109 defined commands; the only
one no table produces is `C000_COMMAND_NONE`, which is the terminator.

## 3. Four pointers are the entire input state

```c
MOUSE_INPUT*    G441_ps_PrimaryMouseInput;
MOUSE_INPUT*    G442_ps_SecondaryMouseInput;
KEYBOARD_INPUT* G443_ps_PrimaryKeyboardInput;
KEYBOARD_INPUT* G444_ps_SecondaryKeyboardInput;
```

Changing what the game responds to means assigning four pointers. There is no state machine, no modal stack
and no event routing - **the tables are the modes**:

| context | primary mouse | secondary mouse | primary keyboard | secondary keyboard |
|---|---|---|---|---|
| normal play | `G447` Interface | `G448` Movement | `G458` Interface | `G459` Movement |
| inventory open | `G447` Interface | `G449` ChampionInventory | `G458` Interface | `G459` Movement |
| party asleep | `G450` PartySleeping | NULL | `G460` PartySleeping | NULL |
| game frozen | `G451` FrozenGame | NULL | `G461` FrozenGame | NULL |
| entrance screen | `G445` Entrance | NULL | NULL | NULL |
| after the party dies | `G446` RestartGame | NULL | NULL | NULL |
| a dialog box | `G471`..`G478` | NULL | NULL | NULL |

`F358` returns `NONE` for a NULL table, so a NULL secondary simply means "nothing else is clickable".
Freezing the game is the clearest case - `F380` saves all four pointers into four `static`s, installs the
two-entry FrozenGame tables, and restores them on unfreeze.

The **secondary keyboard** table is used for exactly one thing in the whole game: `G459`, the six movement
keys. Everything else is primary.

## 4. Every clickable rectangle

### `G447_as_Graphic561_PrimaryMouseInput_Interface` - always active during play

| command | box | button |
|---|---|---|
| `CLICK_IN_CHAMPION_0_STATUS_BOX` | (0,0)-(42,28) | left |
| `CLICK_IN_CHAMPION_1_STATUS_BOX` | (69,0)-(111,28) | left |
| `CLICK_IN_CHAMPION_2_STATUS_BOX` | (138,0)-(180,28) | left |
| `CLICK_IN_CHAMPION_3_STATUS_BOX` | (207,0)-(249,28) | left |
| `CLICK_ON_CHAMPION_ICON_TOP_LEFT` | (274,0)-(299,13) | left |
| `CLICK_ON_CHAMPION_ICON_TOP_RIGHT` | (301,0)-(319,13) | left |
| `CLICK_ON_CHAMPION_ICON_LOWER_RIGHT` | (301,15)-(319,28) | left |
| `CLICK_ON_CHAMPION_ICON_LOWER_LEFT` | (274,15)-(299,28) | left |
| `TOGGLE_INVENTORY_CHAMPION_0` | (0,0)-(66,28) | right |
| `TOGGLE_INVENTORY_CHAMPION_1` | (69,0)-(135,28) | right |
| `TOGGLE_INVENTORY_CHAMPION_2` | (138,0)-(204,28) | right |
| `TOGGLE_INVENTORY_CHAMPION_3` | (207,0)-(273,28) | right |
| `CLICK_IN_SPELL_AREA` | (233,42)-(319,73) | left |
| `CLICK_IN_ACTION_AREA` | (233,77)-(319,121) | left |
| `FREEZE_GAME` | (0,198)-(1,199) | left |

The last entry is the one worth stopping on: **a 2 x 2 pixel box in the very bottom-left corner of the
screen**, inside the message area, with no marking of any kind, that freezes the game exactly as `Esc` does.
It is the only completely invisible mouse target in Dungeon Master.

Two other entries are generous rather than hidden. A right-click **anywhere** in (0,33)-(319,199) is
`C083_COMMAND_TOGGLE_INVENTORY_LEADER`; and right-clicking a champion's status box opens that champion's
inventory, which is why the right-button boxes in the status bar (67 pixels wide) are wider than the
left-button ones beside them (43 pixels).

### `G448_as_Graphic561_SecondaryMouseInput_Movement`

| command | box | button |
|---|---|---|
| `TURN_LEFT` | (234,125)-(261,145) | left |
| `MOVE_FORWARD` | (263,125)-(289,145) | left |
| `TURN_RIGHT` | (291,125)-(318,145) | left |
| `MOVE_LEFT` | (234,147)-(261,167) | left |
| `MOVE_BACKWARD` | (263,147)-(289,167) | left |
| `MOVE_RIGHT` | (291,147)-(318,167) | left |
| `CLICK_IN_DUNGEON_VIEW` | (0,33)-(223,168) | left |
| `TOGGLE_INVENTORY_LEADER` | (0,33)-(319,199) | right |

### The rest

| table | entries | what it covers |
|---|---:|---|
| `G445 Entrance` | 3 | the three buttons on the entrance screen |
| `G446 RestartGame` | 1 | the RESTART THIS GAME button |
| `G449 ChampionInventory (secondary)` | 37 | the whole open inventory: 30 slot boxes, eye, mouth, save, sleep, close, and the panel |
| `G450 PartySleeping` | 2 | the viewport, both buttons, wake up |
| `G451 FrozenGame` | 2 | the whole screen, both buttons, unfreeze |
| `G452 ActionAreaNames` | 4 | the four action names in the action area |
| `G453 ActionAreaIcons` | 4 | the four champion action icons |
| `G454 SpellArea` | 8 | six rune boxes, CAST and RECANT |
| `G455 ChampionNamesHands` | 12 | four champion names and eight hand slots |
| `G456 PanelChest` | 8 | the eight chest slots |
| `G457 PanelResurrect` | 3 | resurrect, reincarnate, cancel |
| `G471 Viewport dialog, 1 choice` | 1 | dialog in the viewport, 1 choice |
| `G472 Viewport dialog, 2 choices` | 2 | dialog in the viewport, 2 choices |
| `G473 Viewport dialog, 3 choices` | 3 | dialog in the viewport, 3 choices |
| `G474 Viewport dialog, 4 choices` | 4 | dialog in the viewport, 4 choices |
| `G475 Screen dialog, 1 choice` | 1 | dialog on the full screen, 1 choice |
| `G476 Screen dialog, 2 choices` | 2 | dialog on the full screen, 2 choices |
| `G477 Screen dialog, 3 choices` | 3 | dialog on the full screen, 3 choices |
| `G478 Screen dialog, 4 choices` | 4 | dialog on the full screen, 4 choices |

Six of those - `G452` to `G457` - are never installed as `G441` or `G442` at all. They are searched
*directly* by the handler for a command that has already been dispatched, a second level of hit testing
inside one rectangle. `C100_COMMAND_CLICK_IN_SPELL_AREA` covers (233,42)-(319,73) as a single box, and
`F370_xxxx_COMMAND_ProcessType100_ClickInSpellArea` then runs `F358` again against `G454` to find out which
of the six rune boxes, `CAST` or `RECANT` was hit. That is what keeps the always-scanned primary table down
to sixteen entries.

## 5. The keyboard, in full

| table | command | key |
|---|---|---|
| `G458 Interface (primary)` | `TOGGLE_INVENTORY_CHAMPION_0` | F1 (scan 0x3B) |
| `G458 Interface (primary)` | `TOGGLE_INVENTORY_CHAMPION_1` | F2 (scan 0x3C) |
| `G458 Interface (primary)` | `TOGGLE_INVENTORY_CHAMPION_2` | F3 (scan 0x3D) |
| `G458 Interface (primary)` | `TOGGLE_INVENTORY_CHAMPION_3` | F4 (scan 0x3E) |
| `G458 Interface (primary)` | `SAVE_GAME` | Ctrl-S (0x13) |
| `G458 Interface (primary)` | `FREEZE_GAME` | Esc (0x1B) |
| `G459 Movement (secondary)` | `TURN_LEFT` | Insert (scan 0x52) |
| `G459 Movement (secondary)` | `MOVE_FORWARD` | Up arrow (scan 0x48) |
| `G459 Movement (secondary)` | `TURN_RIGHT` | Clr/Home (scan 0x47) |
| `G459 Movement (secondary)` | `MOVE_LEFT` | Left arrow (scan 0x4B) |
| `G459 Movement (secondary)` | `MOVE_BACKWARD` | Down arrow (scan 0x50) |
| `G459 Movement (secondary)` | `MOVE_RIGHT` | Right arrow (scan 0x4D) |
| `G460 PartySleeping` | `WAKE_UP` | Return (0x0D) |
| `G460 PartySleeping` | `FREEZE_GAME` | Esc (0x1B) |
| `G461 FrozenGame` | `UNFREEZE_GAME` | Esc (0x1B) |

Fifteen bindings, no rebinding, no modifier handling, no key repeat. `F361_nzzz_COMMAND_ProcessKeyPress`
compares one integer against at most fourteen entries.

```c
if ((int)P728_l_KeyCode == 0) P728_l_KeyCode >>= 8;
```

GEMDOS `Crawcin()` returns a long with the scan code in the high word and the ASCII value in the low byte.
If the ASCII half is zero - a function or arrow key - the whole thing is shifted right by 8, which leaves
`scanCode << 8` in the low word. That is why the movement table stores `0x4800` for the up arrow and `0x13`
for Ctrl-S.

## 6. The queue

```c
COMMAND G432_as_CommandQueue[5];        /* circular; can only hold up to 4 actual commands */
int G433_i_CommandQueueFirstIndex;
int G434_i_CommandQueueLastIndex = 4;   /* empty when (last + 1) % 5 == first */
BOOLEAN G435_B_CommandQueueLocked = TRUE;
```

```c
asm {   tas     G435_B_CommandQueueLocked(A4)
        beq.s   T359_002        /* branch if the queue was NOT already being accessed */ }
G436_B_PendingClickPresent = TRUE;      /* ...otherwise park the click and return */
G437_i_PendingClickX = x;
G438_i_PendingClickY = y;
G439_i_PendingClickButtonsStatus = buttons;
return;
```

A five-slot ring written from an interrupt and read from the main loop. If the main loop holds the lock the
click is not lost - it is stashed in four globals and replayed by `F360_xxxx_COMMAND_ProcessPendingClick`,
which the main loop calls at every point where it releases the lock. Exactly one click can be pending.

**`BUG0_73`**: the 68000 `tas` instruction operates on the *most* significant byte of the word, while every
C assignment to `G435_B_CommandQueueLocked` writes the *least* significant byte. The lock therefore excludes
nothing. If a mouse interrupt lands inside `F361_nzzz_COMMAND_ProcessKeyPress` between choosing the queue
slot and writing it, both commands land in the same slot and the click is overwritten.

```c
VOID F357_qzzz_COMMAND_DiscardAllInput()
{
        while (Cconis()) { Crawcin(); }        /* read and throw away every pending key */
        G435_B_CommandQueueLocked = TRUE;
        G433_i_CommandQueueFirstIndex = 0;
        G434_i_CommandQueueLastIndex = 4;
        G435_B_CommandQueueLocked = FALSE;
}
```

Called whenever the input context changes - falling asleep, waking, freezing, unfreezing, taking stairs,
arriving on a new map - and **every time a move is blocked**. That last one is why holding a direction
against a wall does not queue up a burst of steps that all fire the moment the wall opens.

## 7. F380, the dispatcher

```c
G435_B_CommandQueueLocked = TRUE;
if (queue empty) { unlock; F360_xxxx_COMMAND_ProcessPendingClick(); return; }
command = G432_as_CommandQueue[G433_i_CommandQueueFirstIndex].Command;
if (command is a MOVE && (G310_i_DisabledMovementTicks || projectile block))
        { unlock; F360_xxxx_COMMAND_ProcessPendingClick(); return; }   /* leave it in the queue */
x = ...X;  y = ...Y;  advance the first index;  unlock;  F360_xxxx_COMMAND_ProcessPendingClick();
if (command == TURN_RIGHT || command == TURN_LEFT)              F365(...);
if (command >= MOVE_FORWARD && command <= MOVE_LEFT)            F366(...);
if (command >= CLICK_IN_CHAMPION_0_STATUS_BOX && ... <= ..._3)  F367(...);
if (command >= CLICK_ON_SLOT_BOX_08 && command <= ..._45)       F302(...);
/* ...twenty more range tests, in a flat if-chain... */
```

The command numbering **is** the dispatch table. Each contiguous run is one `if` plus a subtraction to
recover the index:

| range | meaning |
|---|---|
| 1-6 | turn left/right, move forward/right/backward/left |
| 7-11 | toggle inventory of champion 0-3, close inventory |
| 12-15 | click in champion 0-3 status box |
| 16-19 | set leader to champion 0-3 |
| 20-65 | the 46 slot boxes: 8 in the status bar, 30 in the inventory, 8 in a chest |
| 70, 71 | mouth, eye |
| 80, 81, 83 | dungeon view, panel, toggle leader inventory |
| 100-108 | spell area, six symbols, recant, cast |
| 111-119 | action area, then pass, three action names, and four champion action icons |
| 125-128 | click on champion icon, top left to lower left |
| 140, 145-148 | save, sleep, wake up, freeze, unfreeze |
| 160-162 | resurrect, reincarnate, cancel |
| 200-202, 210-215 | entrance buttons, four dialog choices, restart |

A blocked move is **the only command that is examined and then left in the queue**, so it fires the moment
`G310_i_DisabledMovementTicks` reaches zero. Everything else is consumed whether or not it does anything.
Several commands are additionally gated on `G299_ui_CandidateChampionOrdinal` (a champion still in his
mirror) or on `G411_i_LeaderIndex` being a real champion.

## 8. The one click that is not a table

```c
if (G285_i_SquareAheadElement == C17_ELEMENT_DOOR_FRONT) { /* door button, or throw */ }
if (G415_B_LeaderEmptyHanded) {
        for (viewCell = C00_VIEW_CELL_FRONT_LEFT;
             viewCell <= C05_VIEW_CELL_DOOR_BUTTON_OR_WALL_ORNAMENT; viewCell++)
                if (F376_xxxx_COMMAND_IsPointInBox(G291_aauc_DungeonViewClickableBoxes[viewCell],
                                                   x, y - 33)) { /* grab, or touch the wall */ }
        return;
}
for (viewCell = FRONT_LEFT; viewCell <= BACK_LEFT; viewCell++)
        if (F376_xxxx_COMMAND_IsPointInBox(&G462_as_Graphic561_Box_ObjectPiles[viewCell], x, y))
                F374_xxxx_COMMAND_ProcessType80_ClickInDungeonView_DropLeaderHandObject(viewCell);
```

`C080_COMMAND_CLICK_IN_DUNGEON_VIEW` is a single rectangle covering the whole 224 x 136 viewport, and
`F377` unpicks it by hand. The boxes it tests are **not fixed**: `G291_aauc_DungeonViewClickableBoxes` is
rebuilt by the renderer every frame from what is actually visible, so what you can click on depends on what
was drawn. The four object-pile boxes in graphic 561 are fixed:

| view cell | box |
|---|---|
| front left | (24,148)-(111,168) |
| front right | (112,148)-(199,168) |
| back right | (112,122)-(183,147) |
| back left | (40,122)-(111,147) |

Note they are stored as `BOX_BYTE` (four bytes) rather than `BOX_WORD`, and in **screen** coordinates,
while the clickable boxes above them are in **viewport** coordinates and need the `y - 33`.

## 9. The highlight, and the vertical blank

```c
VOID F362_xxxx_COMMAND_HighlightBoxEnable(x1, x2, y1, y2)
{
        while (G340_B_HighlightBoxInversionRequested);    /* spin until the last one is done */
        G336_i_HighlightBoxX1 = x1;  ...  G339_i_HighlightBoxY2 = y2;
        G340_B_HighlightBoxInversionRequested = TRUE;
        Vsync();
}
```

Pressing a movement arrow inverts it, and the inversion is not done by the caller: it sets four globals and
a flag, and the vertical blank handler exclusive-ors the rectangle on the next frame.
`F363_pzzz_COMMAND_HighlightBoxDisable` turns it off the same way, and the main loop calls `F363` twice per
iteration.

The same handler owns the mouse pointer. `F077_aA39_MOUSE_HidePointer` and `F078_xzzz_MOUSE_ShowPointer` are
a counted pair around `G587_i_HideMousePointerRequestCount`, so nested hide/show calls nest correctly and
the pointer is only actually erased when the count goes from 0 to 1.

## 10. Bugs on this path

| bug | effect |
|---|---|
| `BUG0_73` | the `tas` lock on the command queue works on the wrong byte, so a mouse click can be overwritten by a keypress |
| `BUG0_52` | commands are not ignored while the eye or mouth is held: Ctrl-S opens the save menu with no mouse pointer, Esc freezes the game and then draws the panel over the dungeon view, which can crash. Chaos Strikes Back 2.0 added the missing early return |
| `BUG0_53` | the sleep icon can be clicked while a candidate champion's inventory is open, which allows the champion and all his possessions to be cloned. Fixed in 1.1 |

---

Data: [input_tables.csv](input_tables.csv) - all 127 mouse rectangles and 15 key bindings with their commands.

Sources: `COMMAND.C` `F357` / `F358` / `F359` / `F360` / `F361` / `F362` / `F363` / `F377` / `F380`,
`MOUSE.C` `F066`-`F078` and the exception 70 handler, `DEFS.H` `MOUSE_INPUT` / `KEYBOARD_INPUT` /
`COMMAND` and the 109 command constants.
Data: graphic 561 - twenty-one mouse tables, four keyboard tables, the movement-arrow and spell-symbol
boxes and the four object-pile boxes, all decoded from the reverse-declaration-order layout.
