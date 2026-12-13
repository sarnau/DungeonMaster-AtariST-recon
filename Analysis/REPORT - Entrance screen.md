# The entrance screen (DM v1.2 English)

Three full-screen graphics, two doors, and a five-by-five dungeon built on the stack.

## The screen

`C004_GRAPHIC_ENTRANCE` is 320 x 200 and covers the whole screen. The two doors are
`C002_GRAPHIC_ENTRANCE_LEFT_DOOR` and `C003_GRAPHIC_ENTRANCE_RIGHT_DOOR`, both 128 x 161,
blitted as a 105-wide and a 127-wide slice:

| box | coordinates |
|---|---|
| `G010_s_Graphic562_Box_Entrance_ClosedDoorLeft` | 0-104, 30-190 |
| `G011_s_Graphic562_Box_Entrance_ClosedDoorRight` | 105-231, 30-190 |
| `G009_s_Graphic562_Box_Entrance_Doors` | 0-231, 0-160 (in the door buffer) |
| `G006_s_Graphic562_Box_Entrance_DungeonView` | 0-223, 3-138 (in the door buffer) |
| `G007_s_Graphic562_Box_Entrance_OpeningDoorLeft` | 0-100, 0-160 |
| `G008_s_Graphic562_Box_Entrance_OpeningDoorRight` | 109-231, 0-160 |

The palette is `G020_aui_Graphic562_Palette_Entrance`, the only screen in the game that
uses it. Colour 9 in it is `700` — pure red — and **the entire doorway area of graphic 4
is filled with it**. No player ever sees that: the dungeon view is composited over it on
every frame of the opening. It is visible in the reconstruction on the sheet because the
3D view is left out.

## The dungeon behind the doors is built on the stack

The real dungeon is not loaded at this point, so `F439_xxxx_STARTEND_DrawEntrance` makes
one out of two local variables — `unsigned char[25]` for the squares and
`unsigned char*[32]` for the column pointers — fills it with wall, carves a corridor, and
calls the ordinary dungeon-view renderer at it:

```
        x = 0  1  2  3  4
  y = 0     W  W  C  W  W        squares[column * 5 + row]
  y = 1     W  W  C  W  W        all wall, then squares[10..14] = corridor
  y = 2     W  C  C  W  W        and squares[7] = corridor
  y = 3     W  W  C  W  W
  y = 4     W  W  C  W  W        F128_DUNGEONVIEW_Draw(SOUTH, 2, 0)
```

A corridor running away from the viewer with one side opening two squares in — enough to
look like a real dungeon through an opening door, for 57 bytes of stack. ReDMCSB flags one
harmless detail: `G269_ps_CurrentMap` is pointed at an uninitialised local `MAP`, which is
only ever read when checking whether random ornaments are allowed, and no square here
allows them.

## Four copies of each door

`F441_xxxx_STARTEND_ProcessEntrance` allocates ten buffers: eight of 128 x 161 and two of
twice that. Graphics 2 and 3 go into `steps[0]` and `steps[4]`, and each is then blitted
onto itself three more times at 4, 8 and 12 pixels of offset:

```c
box = {0, 100, 0, 160};
for (step = 1; step < 4; step++) { Blit(steps[0], steps[step], &box, step << 2, 0); box.X2 -= 4; }
box.X2 = 127;
for (step = 5; step < 8; step++) { box.X1 += 4;  Blit(steps[4], steps[step], &box, 0, 0); }
```

During the animation the step number picks the sub-shift with `step & 3` and the
whole-word part with `(step & 0xFC) << 2`, so the door moves exactly four pixels per frame
without a single shift at run time. Thirty-one frames at four pixels each is 124 pixels of
travel.

The composite is assembled in `steps[9]`, a 256 x 161 scratch buffer, and copied to the
screen by an inline `movem` loop that moves 112 bytes plus four odd bytes per line — 232
pixels, the exact door width, in registers rather than through a general blitter.

`BUG0_71` is annotated on the `Vsync()` in that loop: one Vsync per frame is the only
thing limiting the speed, so the doors open too quickly on a fast machine.

## The three buttons

`G445_as_Graphic561_PrimaryMouseInput_Entrance[4]`:

| command | | x | y |
|---|---|---|---|
| 200 | `ENTRANCE_ENTER_DUNGEON` | 244-298 | 45-58 |
| 201 | `ENTRANCE_RESUME` | 244-298 | 76-93 |
| 202 | `ENTRANCE_DRAW_CREDITS` | 248-293 | 187-199 |

`F066_aalz_MOUSE_Initialize` sets the pointer's starting hotspot to **(251, 51)** with the
comment *"These coordinates place the mouse pointer over the 'Enter' button on the
entrance screen"* — inside box 200 exactly.

Credits is the only button that comes back. `F441` loops around `DrawEntrance` until the
command is something other than 202; `F442_AA08_STARTEND_ProcessCommand202_EntranceDrawCredits`
fades to black, expands graphic 5, fades to `G019_aui_Graphic562_Palette_Credits`, and
waits 1800 vertical blanks — 36 seconds at 50 Hz — or until any click or key.

**The doors only open for a new game.** Command 200 sets `G298_B_NewGame` to
`C001_MODE_LOAD_DUNGEON` = 1, command 201 sets it to `C000_MODE_LOAD_SAVED_GAME` = **0**,
and the call is guarded:

```c
F060_AA29_SOUND_Play(switchSound, 112, TRUE);
F022_aaaU_MAIN_Delay(20);
if (G298_B_NewGame) { F438_xxxx_STARTEND_OpenEntranceDoors(); }
```

So resuming a saved game plays the switch click and then goes straight in with no
animation. Every third frame of an opening replays the door rattle.

## The two sound constants are crossed

`F441` loads the two entrance sounds like this:

```c
GetTemporarilyLoadedGraphicByteCount(C535_GRAPHIC_SOUND_SWITCH,      &G565_puc_Graphic535_Sound02DoorRattle);
GetTemporarilyLoadedGraphicByteCount(C534_GRAPHIC_SOUND_DOOR_RATTLE, &G566_puc_Graphic534_Sound01Switch);
```

`G060_as_Graphic562_Sounds` settles which is which: sound 1, `C01_SOUND_SWITCH`, uses
graphic **534**, and sound 2, `C02_SOUND_DOOR_RATTLE`, uses graphic **535**. So the two
constant names in `DEFS.H` are the wrong way round, and this code is correct precisely
because it uses them crossed — `G565` (from graphic 535) is played every third frame of
the door animation and `G566` (from 534) on the click.

## Outputs

- `entrance_screen.png` — the waiting screen with its click regions, six frames of the
  doors opening, the eight pre-shifted door bitmaps, and the credits and title screens
  (`render_entrance.py`)
