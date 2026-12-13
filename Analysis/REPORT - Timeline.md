# Dungeon Master — the timeline and events

![timeline](timeline.png)

Code references are to the ReDMCSB reconstruction under
`decomp/reference/ReDMCSB/SOURCE/ENGINE/` (`TIMELINE.C`, `MAIN.C`, `SENSOR.C`).
Renderer: [render_timeline.py](render_timeline.py).

467 event slots, a binary heap to order them, and a clock that ticks eleven vertical blanks at a time. Everything in Dungeon Master that happens *later* happens here.

## An event is twelve bytes and three unions

```c
typedef struct {
        long Map_Time;                     /* map index in bits 31-24, time in bits 23-0 */
        union { struct { unsigned char Type; unsigned char Priority; } A;
                unsigned int Type_Priority;         /* compared as one word when times tie */
        } A;
        union { struct { unsigned char MapX; unsigned char MapY; } Location;
                int MapXY; int Attack; int Defense; int LightPower;
                THING Slot; char SlotOrdinal;
        } B;
        union { struct { unsigned char Cell; unsigned char Effect; } A;
                struct { unsigned int MapX :5; MapY :5; Direction :2; StepEnergy :4; } Projectile;
                THING Slot; int SoundIndex; unsigned char Ticks;
        } C;
} EVENT;
```

Map and time share one long — `M29_MAP` is `>> 24`, `M30_TIME` is `& 0x00FFFFFF`. **Every event belongs
to a map**, and `F261` calls `F173_gzzz_DUNGEON_SetCurrentMap` before processing it and again afterwards
to put the party's map back. That is how a door on level 7 can finish closing while you are standing on
level 3.

Fields `B` and `C` are reused for everything: a square location, a projectile's position and heading, a
light power, a defence value, a sound index or a `THING`. The type byte is the only thing that says
which reading is correct.

## The order events come out in

```c
/* F234_xxxx_TIMELINE_IsEventABeforeEventB */
return (M30_TIME(a->Map_Time) < M30_TIME(b->Map_Time))
    || (M30_TIME(a->Map_Time) == M30_TIME(b->Map_Time) && a->A.Type_Priority > b->A.Type_Priority)
    || (M30_TIME(a->Map_Time) == M30_TIME(b->Map_Time) && a->A.Type_Priority == b->A.Type_Priority
        && a <= b);
```

Earliest time wins. On a tie the **higher** `Type_Priority` wins — and `Type_Priority` is the type byte
and the priority byte compared as a *single word*, so the event **type** is the high half of the
comparison. A door event (10) always beats a corridor event (5) scheduled for the same tick, whatever
the priority bytes say. The final tiebreak is the events' memory addresses, so the order is total and
deterministic: the same save game replays identically.

In the 1.2 release this function is hand-written 68000 assembly; in 1.0 and 1.1 it is the C above.

## The timeline is a binary heap

| global | what it is |
|---|---|
| `G370_ps_Events[467]` | the pool — `Type == C00_EVENT_NONE` marks a free slot |
| `G371_pi_Timeline[467]` | the heap — indices into the pool, in chronological order |
| `G372_ui_EventCount` | how many are live |
| `G373_ui_FirstUnusedEventIndex` | free-slot hint |

`parent = (i - 1) >> 1`, `children = 2i + 1` and `2i + 2`, and `Timeline[0]` is always the next event to
expire.

`F236_pzzz_TIMELINE_FixChronology` is the sift, and it serves both insertion and deletion: it first
tries to move the entry **up** towards the root and, only if it did not move at all, tries to move it
**down**. `F238` appends at `G372_ui_EventCount` and sifts; `F237` overwrites the hole with the last
entry and sifts; `F239` copies `Timeline[0]` out and deletes it; `F240` just asks whether `Timeline[0]`
has expired. A proper priority queue, hand-written in 1987.

The size is not a constant. `STARTND2` sets `G369_ui_EventMaximumCount = 100` and then adds one slot for
every `GROUP`, `PROJECTILE` and `EXPLOSION` record the dungeon will hold — 100 + 257 + 60 + 50 = **467**
for Dungeon Master. Every creature group and every projectile or explosion that could exist is
guaranteed an event slot, and a hundred more are shared by everything else.

`F235_bzzz_TIMELINE_GetIndex` finds an event's position by scanning every entry linearly — the heap
is never asked where something is, so deletion is O(n) while insertion and extraction are O(log n).

## `F238` merges before it inserts

Adding a square event of type 5 to 10 first walks the whole event pool looking for one that would
collide, and quietly folds the new one into it:

- same `Map_Time`, same square, another square event → overwrite its `Effect` and return that index;
- same `Map_Time`, same square, a door **animation** event → flip a `TOGGLE` into the opposite of the
  animation's effect and delete the animation.

Adding a door animation looks the other way round, and adding a door **destruction** deletes every door
and door-animation event on that square outright.

So two pressure pads that fire the same door on the same tick do not queue two events — the second one
finds the first and replaces its effect. It is a hand-written coalescing pass, run linearly over the whole
pool, every time an event is added.

## The clock

The main loop increments `G313_ul_GameTime` once per iteration, and will not go round until the player
does something or the vertical-blank handler gives up waiting:

```c
G318_i_WaitForInputMaximumVerticalBlankCount = 10;   /* "This occurs every 11 vertical blank cycles" */
```

So **a tick is eleven vertical blanks** — about 0.22 seconds on a 50 Hz machine, four and a half ticks a
second. Everything the game measures is in those ticks:

| period | what happens |
|---|---|
| every 64 ticks | champion time effects — health, stamina, food, water, poison (16 while asleep, in 1.2) |
| every 300 ticks | the watchdog reschedules itself |
| every 512 ticks | every torch in the party's hands loses one point of light power |
| 2500 ticks | the Yew Staff's LIGHT action — about nine minutes |
| 10000 ticks and up | the LIGHT spell — about thirty-seven minutes at LO |

Pressing Escape clears `G301_B_GameTimeTicking`, and the `do … while (!StopWaitingForPlayerInput ||
!GameTimeTicking)` at the bottom of the main loop then never exits until you press something. The clock
simply stops. That is the whole pause mechanism.

## One turn of the main loop

1. draw the dungeon view, unless an inventory is open or the party is asleep
2. play any pending sound, apply and draw pending damage and wounds
3. **if the party is dead, return** — the main loop is the only place that check is made
4. `G313_ul_GameTime++`
5. every 512 ticks, decrease every torch's light power
6. decrement `FreezeLifeTicks`; refresh the action area
7. every 64 ticks (16 while asleep) apply champion time effects
8. decrement `DisabledMovementTicks` and `ProjectileDisabledMovementTicks`
9. clear expired rows in the message area
10. `if (G374_l_WatchdogTime < G313_ul_GameTime) F019_aarz_MAIN_DisplayErrorAndStop(C60_ERROR_EVENT_PROCESSING_STOPPED);`
11. wait for a keypress, a mouse command, or eleven vertical blanks — then go round again

`F261_hzzz_TIMELINE_Process` is not in that list. It is called from the command processor and from every
place that advances the world, and it drains the heap until the root has not expired:

```c
while (F240_xxxx_TIMELINE_IsFirstEventExpired()) {
        F239_xxxx_TIMELINE_ExtractFirstEvent(&event);
        F173_gzzz_DUNGEON_SetCurrentMap(M29_MAP(event.Map_Time));
        ...switch on event.A.A.Type...
        F173_gzzz_DUNGEON_SetCurrentMap(G309_i_PartyMapIndex);
}
```

Events processed inside that loop can add more events, and if those expire immediately the loop keeps
going.

## The watchdog

```c
VOID F256_xxxx_TIMELINE_ProcessEvent53_Watchdog() {
        EVENT event;
        event.A.A.Type = C53_EVENT_WATCHDOG;
        event.Map_Time = G374_l_WatchdogTime = G313_ul_GameTime + 300;
        F238_pzzz_TIMELINE_AddEvent_GetEventIndex(&event);
}
```

The one event that schedules itself. It is created once in `F233_wzzz_TIMELINE_Initialize` and every time
it fires it puts another one 300 ticks ahead — so **the timeline is never empty**, and
`G374_l_WatchdogTime` is always a little over a minute in the future. The main loop compares that
deadline against the clock every single tick, and if event processing has stalled for more than 300
ticks the game does not limp on: it stops with `C60_ERROR_EVENT_PROCESSING_STOPPED`.

## Every event type

| # | name | processed by |
|---|---|---|
| -3 | create reaction event 29 | `GROUP` |
| -2 | create reaction event 30 | `GROUP` |
| -1 | create reaction event 31 | `GROUP` |
| 0 | none — marks a free slot | — |
| 1 | door animation | `F241` |
| 2 | door destruction | `F243` |
| 5 | square: corridor | `F245` |
| 6 | square: wall | `F248` |
| 7 | square: fake wall | `F242` |
| 8 | square: teleporter | `F250` |
| 9 | square: pit | `F251` |
| 10 | square: door | `F244` |
| 11 | enable champion action | `F253` + `F259` |
| 12 | hide damage received | `F254` |
| 13 | VI ALTAR rebirth | `F255` |
| 20 | play sound | `F064` |
| 22 | copy protection | `F210` |
| 24 | remove fluxcage | inline |
| 25 | explosion | `F220` |
| 29 | group reaction: danger on square | `F209` |
| 30 | group reaction: hit by projectile | `F209` |
| 31 | group reaction: party is adjacent | `F209` |
| 32 | update aspect: group | `F209` |
| 33 | update aspect: creature 0 | `F209` |
| 34 | update aspect: creature 1 | `F209` |
| 35 | update aspect: creature 2 | `F209` |
| 36 | update aspect: creature 3 | `F209` |
| 37 | update behavior: group | `F209` |
| 38 | update behavior: creature 0 | `F209` |
| 39 | update behavior: creature 1 | `F209` |
| 40 | update behavior: creature 2 | `F209` |
| 41 | update behavior: creature 3 | `F209` |
| 48 | move projectile, ignore impacts | `F219` |
| 49 | move projectile | `F219` |
| 53 | watchdog | `F256` |
| 60 | move group, silent | `F252` |
| 61 | move group, audible | `F252` |
| 65 | enable group generator | `F246` |
| 70 | light | `F257` |
| 71 | invisibility | inline |
| 72 | champion shield | inline |
| 73 | thieves' eye | inline |
| 74 | party shield | inline |
| 75 | poison champion | `F322` |
| 77 | spellshield | inline |
| 78 | fireshield | inline |
| 79 | footprints | inline |

Thirteen of the forty-seven are handled inline in `F261`'s switch rather than by a function of their own
— the spell timers mostly just decrement a counter in the `PARTY` structure and redraw a status box.

## Odd corners

- **The pool is allocated once at startup and never grows.** **BUG0_18**: in the 1.0 and 1.1 releases
  `F238` simply returns 0 when they are all in use and the event is silently dropped — a projectile
  freezes in the air, an explosion never clears, a Light spell never expires, a champion's action icon
  stays greyed out for ever. Version 1.2 replaced the silent drop with `C45_ERROR_TIMELINE_FULL` and a
  full stop.
- **BUG0_02**: time is 24 bits inside the 32-bit `Map_Time`, so it wraps at 16777216 ticks — roughly
  1000 hours of play. Past that, events scheduled for the future land in the past and expire at once;
  and when the clock passes 16777200 the watchdog reschedules itself to tick 284, expires immediately,
  and `F261` spins on the same event for ever. The game hangs.
- **Event type 0 is not an event**: it is the marker for a free slot in the pool, which is why `F237`
  deletes an event by writing `C00_EVENT_NONE` into its type, and why `F238` finds the next free slot by
  scanning for that same value.
- **Types −1, −2 and −3 are never stored in the timeline at all.** They are passed to the group code as
  an instruction to *create* a reaction event of type 31, 30 or 29 — the party bumping into a group, a
  projectile hitting one, or a poison cloud or closing door hurting one. The negative numbers exist so
  that one parameter can mean either "here is an event type" or "go and make one".
- **Event 22 is pure copy protection.** Entering a new map schedules one two ticks ahead, and processing
  it reads sector 7 of the floppy and checks its fuzzy bits. Fail it and `G330_i_StopExpiringEvents`
  rises above 1, `F240` stops reporting expired events, and the whole timeline quietly freezes — no
  message, no crash, just a world where doors never finish opening.

