# The interrupt and timing layer

Dungeon Master installs seven hooks into the Atari ST - four exception vectors set in one function, plus a
timer, a keyboard vector and the GEMDOS error handler - and two of them replace TOS outright. Everything
the game measures is measured in frames of the video signal, because it switches off the only other clock.

![the interrupt and timing layer](interrupts.png)

---

## 1. What gets hooked

```asm
lea     E013_xxxx_MAIN_Exception69Handler_TimerC_DoNothing(PC),A0
move.l  A0,C0x0114_ADDRESS_INTERRUPT_VECTOR_5_MFP_TIMER_C
lea     V014_1_xxx_JMPTargetAddress(PC),A0
move.l  C0x0118_ADDRESS_INTERRUPT_VECTOR_6_KEYBOARD_MIDI,(A0)      /* keep the old one */
lea     E014_xxxx_MAIN_Exception70Handler_KeyboardMIDI(PC),A0
move.l  A0,C0x0118_ADDRESS_INTERRUPT_VECTOR_6_KEYBOARD_MIDI
lea     E015_xxxx_MAIN_Exception72Handler_TimerB_PaletteSwitcher(PC),A0
move.l  A0,C0x0120_ADDRESS_INTERRUPT_VECTOR_8_TIMER_B_HORIZONTAL_BLANK
lea     V017_1_xxx_JMPTargetAddress(PC),A0
move.l  C0x0070_ADDRESS_INTERRUPT_AUTOVECTOR_4_VERTICAL_BLANK,(A0)  /* keep the old one */
lea     E017_xxxx_MAIN_Exception28Handler_VerticalBlank_COPYPROTECTIONDF(PC),A0
move.l  A0,C0x0070_ADDRESS_INTERRUPT_AUTOVECTOR_4_VERTICAL_BLANK
```

| vector | source | rate | what it does |
|---|---|---|---|
| `0x0070` | vertical blank autovector 4 | 50 Hz PAL, 60 Hz NTSC | the whole screen update, and the game clock |
| `0x0114` | MFP Timer C, the 200 Hz system clock | **never** | replaced by a single `rte` |
| `0x0118` | IKBD / MIDI | every packet | lowers the interrupt mask to 5, then chains to TOS |
| `0x0120` | MFP Timer B, horizontal blank counter | twice per frame | the raster palette split |
| Timer A | the sound player | 5486 Hz | one 4-bit sample to the PSG |
| `0x0404` | `etv_critic`, GEMDOS critical error | on a disk error | returns -1, so TOS draws no dialog |
| `Kbdvecs->mousevec` | IKBD mouse packet | every packet | pointer position and button changes |

`F018_aaat_MAIN_SetExceptionVectors` installs the first four. Timer A comes from an `Xbtimer` call in
`F062_aalz_SOUND_Initialize`, the mouse vector from `Kbdvecs->mousevec` in `F066_aalz_MOUSE_Initialize`,
and `etv_critic` from a `Supexec` at the very top of `F448_xxxx_MEMINIT_InitializeMemoryManager`.

Two are hooked with a prefix and a `jmp` back to the original, so the game does its work first and then
lets TOS have the interrupt. Two are replaced outright. The 200 Hz system clock is the interesting
casualty: `Jdisint(C05_INTERRUPT_TIMER_C)` turns it off and the vector is pointed at a bare `rte`, so
**TOS's own timekeeping stops for as long as the game runs**.

`A4` and `A5` - the base registers Megamax C uses for DATA/BSS and the jump table - are saved to
`V011_1_xxx_RegisterA4Backup` and `V012_1_xxx_RegisterA5Backup` and reloaded by every handler, because an
interrupt can arrive while TOS code is running with different values in them.

## 2. The priority ladder

| level | source |
|---|---|
| 2 | horizontal blank |
| 4 | vertical blank |
| 6 | everything on the MFP - Timer A, Timer B, IKBD |

The 68000 raises the mask to the interrupting level automatically, so a vertical blank handler runs at 4
and cannot be interrupted by another vertical blank - only by the MFP. Both custom MFP handlers lower the
mask again on entry:

```asm
move    SR,D0
andi.w  #0xF8FF,D0
ori.w   #0x0500,D0
move    D0,SR        /* IKBD handler: down to 5, so other level-6 interrupts still get through */
```

so the keyboard handler, which is long and chains into TOS, can still be preempted by the sound timer.
**Sound is the one thing in the game that must never be late.**

## 3. One screen, two palettes

The Atari ST has one set of sixteen colour registers for the whole display. Dungeon Master uses two
palettes per frame by reprogramming them mid-scan, driven by MFP Timer B in **event count** mode - which
decrements once per horizontal blank rather than on a clock, making it a scan-line counter.

The vertical blank handler arms it:

```asm
clr.b   27(A0)          /* stop Timer B */
move.b  #31,33(A0)      /* count 31 scan lines */
move.b  #8,27(A0)       /* event count mode */
ori.b   #1,19(A0)       /* unmask its interrupt  */
ori.b   #1,7(A0)        /* and enable it         */
```

and the Timer B handler does the rest:

```asm
E015_xxxx_MAIN_Exception72Handler_TimerB_PaletteSwitcher:
        movea.w #0xFA00,A0
        tst.w   G350_B_SwitchToTopBottomPalette(A4)
        bne.s   T015_001
        clr.b   27(A0)                                 /* stop Timer B         */
        move.b  #139,33(A0)                            /* the middle screen is 139 lines */
        move.b  #8,27(A0)                              /* event count mode     */
        movem.l G346_aui_Palette_MiddleScreen(A4),D0-D7
        movem.l D0-D7,0x00FF8240                       /* 32 bytes, sixteen colours, one instruction */
        addq.w  #TRUE,G350_B_SwitchToTopBottomPalette(A4)
        bra.s   T015_002
T015_001:
        movem.l G347_aui_Palette_TopAndBottomScreen(A4),D0-D7
        movem.l D0-D7,0x00FF8240
        andi.b  #0xFE,19(A0)                           /* mask Timer B          */
        andi.b  #0xFE,7(A0)                            /* and disable it until the next frame */
T015_002:
        bclr    #0,15(A0)                              /* clear In-Service, interrupt handled */
```

| scan line | what happens |
|---:|---|
| 0 | the top/bottom palette is already loaded |
| 31 | Timer B fires; the **middle** palette is written; the counter is reloaded with 139 |
| 170 | Timer B fires again; the top/bottom palette is written; Timer B is disabled |

The champion status boxes occupy lines 0-28 and the message area 172-199, so the interface keeps a fixed
bright palette while the dungeon view between them dims as the torches burn down - on hardware with one
palette register.

`G021_aaui_Graphic562_Palette_DungeonView` holds the six light levels, sixteen colours each, in graphic
562:

| palette | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | `000` | `333` | `444` | `310` | `066` | `420` | `040` | `060` | `700` | `750` | `643` | `770` | `222` | `555` | `007` | `777` |
| 1 | `000` | `222` | `333` | `310` | `066` | `410` | `030` | `050` | `600` | `640` | `532` | `760` | `111` | `444` | `006` | `666` |
| 2 | `000` | `111` | `222` | `210` | `066` | `310` | `020` | `040` | `500` | `530` | `421` | `750` | `000` | `333` | `005` | `555` |
| 3 | `000` | `000` | `111` | `100` | `066` | `210` | `010` | `030` | `400` | `420` | `310` | `640` | `000` | `222` | `004` | `444` |
| 4 | `000` | `000` | `000` | `000` | `066` | `100` | `000` | `020` | `300` | `310` | `200` | `530` | `000` | `111` | `003` | `333` |
| 5 | `000` | `000` | `000` | `000` | `066` | `000` | `000` | `010` | `200` | `200` | `100` | `320` | `000` | `000` | `002` | `222` |

`G304_i_DungeonViewPaletteIndex` picks one from the party's light level, and the vertical blank handler
copies the chosen 32 bytes into `G346_aui_Palette_MiddleScreen` with a single `movem.l` of eight
registers. **Colour 4 is `066` in all six** - it never dims, which is what keeps a few things visible when
everything else has gone black.

## 4. What the vertical blank handler actually does

1. if the viewport is due to be drawn, latch the palette-switching request
2. if palette switching is on, arm Timer B for line 31
3. if a champion icon is being dragged and the pointer has left the icon area, drop it
4. erase the mouse pointer if the screen is about to change under it
5. scroll the message area by one pixel row, up to seven frames per new line
6. if the dungeon view changed, copy the new palette into place and blit the whole 224 x 136 viewport
7. invert the highlight box if a movement arrow was pressed or released
8. draw the mouse pointer back, or rebuild its saved background
9. poll the floppy DMA transfer and turn the drive motor off when it is idle
10. increment `G317_i_WaitForInputVerticalBlankCount` and, when it passes
    `G318_i_WaitForInputMaximumVerticalBlankCount`, set `G321_B_StopWaitingForPlayerInput`
11. `jmp` to the original TOS handler

Step 10 is the game clock, and it is the whole of it.

## 5. The blit

```asm
movea.l G296_puc_Bitmap_Viewport(A4),A0
movea.l G348_pl_Bitmap_LogicalScreenBase(A4),A1
adda.w  #5280,A1                       /* 5280 / 160 = screen line 33 */
move.w  #135,D0
T017_015:
        movem.l (A0)+,D1-D7/A2-A4      /* 11 registers, 44 bytes... */
        movem.l D1-D7/A2-A4,(A1)
        movem.l (A0)+,D1-D7/A2-A4
        movem.l D1-D7/A2-A4,40(A1)
        movem.l (A0)+,D1-D7/A2         /* ...then 8 registers, 32 bytes */
        movem.l D1-D7/A2,80(A1)        /* 40 + 40 + 32 = 112 bytes = 224 pixels */
        lea     160(A1),A1
        dbf     D0,T017_015
```

Eleven registers at a time, three `movem` pairs per scan line, 136 lines. It clobbers `A4` - the
compiler's own base register - which is why the whole block is bracketed by `movem.l D0-D7/A0-A4`.

| | |
|---|---:|
| bytes copied every frame the view changes | 15,232 |
| processor cycles, from the `movem.l` instruction timings | 75,888 |
| at 8 MHz | 9.5 ms |
| of a 20 ms PAL frame | about 47 % |

That is an estimate before any bus contention with the video shifter, so the real figure is worse. It runs
inside the vertical blank interrupt, at priority 4, with the MFP still able to interrupt it - which is
exactly why the sound player sits on Timer A at level 6.

## 6. BUG0_03

If a vertical blank interrupt arrives while the previous one is still being processed, the 68000's
automatic mask at level 4 makes the processor ignore it. The palette arm-up in step 2 is then skipped for
that frame and the dungeon view is drawn with the interface palette - a flash of wrong colours that clears
on the next scan.

The source names the cause: heavy interrupt load from the sound player, which fires 5486 times a second,
and from the mouse. And it notes that North American machines are worse hit, because a 60 Hz frame leaves
less time to finish.

Chaos Strikes Back 2.0 rebuilt the handler around a counter (`CHANGE7_01_FIX`):

```c
if (G351_i_ConcurrentVerticalBlankExceptionCount) { count++; rte; }   /* already inside */
count++;
T017_004_Loop:
        set the interrupt mask to 3, so further vertical blanks are NOT ignored;
        ...do everything...
        trap #4;                          /* the original TOS handler */
        set the mask back to 4;
        if (--count) goto T017_004_Loop;
```

A missed frame is counted and processed as soon as the current one finishes. The `jmp` to the old handler
became a `trap #4` purely so that execution comes back afterwards.

## 7. Timer A - the sound player

```c
Xbtimer(C0_TIMER_A, C1_DELAY_MODE_4_PRESCALE, 112,
        (char*)&E061_aAA6_SOUND_Exception77Handler_TimerA_SoundPlayer);
```

| | |
|---|---:|
| MFP input clock | 2,457,600 Hz |
| prescale | 4 |
| data register | 112 |
| interrupt rate | 2,457,600 / (4 x 112) = **5486 Hz** |
| one sample every | 182.3 microseconds |

The ST has no sample playback hardware - only a three-voice square-wave PSG. Dungeon Master plays
digitised sound by writing an amplitude to all three PSG channels five and a half thousand times a second,
from an interrupt, for the entire duration of the sound.

Samples are four bits, two per byte, and the run-length encoding costs nothing to decode: **a sample value
of zero means "repeat the previous one"**, and the repeat count that follows is packed three bits at a
time, with bit 3 of each nibble saying "another nibble follows".

```asm
move.l  -64(A0,D7.w),(A1)     /* channel A: PSG register select AND value, in one long */
move.l    0(A0,D7.w),(A1)     /* channel B */
move.l   64(A0,D7.w),(A1)     /* channel C */
```

Three long writes to `0xFF8800` set all three amplitudes, because the PSG's register-select and data ports
are adjacent words - so a single `move.l` performs both halves of one register write. The table is indexed
by the sample value times four, and the three channel tables are 64 bytes apart.

Every MFP handler ends by clearing its own bit in the In-Service Register - bit 0 for Timer B, bit 5 for
Timer A. Miss that and the interrupt never fires again.

## 8. The two clocks the game actually uses

```asm
addq.w  #1,G317_i_WaitForInputVerticalBlankCount(A4)
move.w  G317_i_WaitForInputVerticalBlankCount(A4),D0
cmp.w   G318_i_WaitForInputMaximumVerticalBlankCount(A4),D0
bls.s   T017_022
move.w  #TRUE,G321_B_StopWaitingForPlayerInput(A4)
```

| `G318` | context | one tick |
|---:|---|---|
| 10 | normal play | 11 vertical blanks = 0.22 s on PAL |
| 0 | the party sleeps | 1 vertical blank = 0.02 s |

and the only other timing primitive in the whole engine:

```c
VOID F022_aaaU_MAIN_Delay(unsigned int verticalBlankCount)
{ while (verticalBlankCount--) Vsync(); }
```

There is no other time source. With Timer C disabled the game cannot read a wall clock at all, so **every
duration in Dungeon Master is counted in frames of the video signal** - which is also why the whole game
runs twenty per cent faster on a 60 Hz machine.

`BUG0_71` is the consequence at the other end: the fall-through-a-pit animation calls the renderer in a
loop with no delay at all, so on anything faster than an 8 MHz 68000 it is over before you see it.

## 9. Hardware addresses this layer touches

| address | register |
|---|---|
| `0xFFFA00 + 7` | Interrupt Enable Register A |
| `0xFFFA00 + 15` | Interrupt In-Service Register A |
| `0xFFFA00 + 19` | Interrupt Mask Register A |
| `0xFFFA00 + 27` | Timer B control register |
| `0xFFFA00 + 33` | Timer B data register |
| `0xFF8240` | the sixteen video colour registers |
| `0xFF8800` | PSG register select, with the data port in the next word |
| `0x04F2` | `_sysbase`, used to find GEM's spare memory |
| `0x043E` | `flock`, taken while the copy protection reads sector 7 |

The video address is written as `0x00FF8240` in Dungeon Master - missing its top byte. It works on a
68000, whose address bus is 24 bits wide, and still works on a 68030 because the MMU maps the short form
through. Chaos Strikes Back changed it to `0xFFFF8240` anyway.

## 10. And one handler that just says no

```asm
S058_xxxx_OS_Exception257Handler_CriticalError:
        moveq   #-1,D0
        rts
S059_aaac_OS_SetException257Vector_CriticalError:
        lea     S058_xxxx_OS_Exception257Handler_CriticalError(PC),A0
        move.l  A0,C0x0404_ADDRESS_SYSTEM_VARIABLE_etv_critic
        rts
```

`etv_critic` is what GEMDOS calls when a disk operation fails. TOS would put a system alert box over the
game's screen and wait for a mouse click that the game's own mouse handler is never going to deliver. Two
instructions replace all of that with a permanent "fail the call", which is why every disk error in
Dungeon Master surfaces as the game's own dialog instead.

---

Data: [dungeon_view_palettes.csv](dungeon_view_palettes.csv) - the six light-level palettes in both Atari
ST and RGB form.

Sources: `MAIN.C` `E013` / `E014` / `E015` / `E017` / `S016` / `F018` / `F019` / `F022`, `MOUSE.C` `S075` /
`S076` / `F077` / `F078`, `SOUND.C` `E061` / `F062`, `OS.C` `S058` / `S059`, `MEMINIT.C` `F448`,
`DUNVIEW.C` `F097`. Data: graphic 562 `G021`. Cycle counts are from the 68000 `movem.l` instruction
timings and are an estimate before bus contention.
