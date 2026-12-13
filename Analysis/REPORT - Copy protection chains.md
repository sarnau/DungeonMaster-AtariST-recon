# The six copy protection chains (DM v1.2 English)

*Supersedes `REPORT - Copy protection.md`, which covered only chain E and the media side.*

Dungeon Master's protection is not a check. It is **six independent chains**, each with its
own trigger, its own test, its own latch, and its own way of ruining the game later. The
ReDMCSB source marks every part of it with a letter suffix — `_COPYPROTECTIONA` through
`_COPYPROTECTIONF` — and brackets every line in `#ifndef NOCOPYPROTECTION`, which is how
the whole system can be counted:

| | count |
|---|---|
| `#ifndef NOCOPYPROTECTION` blocks | **90** |
| files containing at least one block | 18 of 37 `.C` files |
| files containing protection code or a tagged symbol | 27 of 37 |
| functions with a chain letter in the name | 46 (`F…`) + 5 (`R…`/`S…`) |
| globals with a chain letter in the name | 47 |
| checksum constants, different in every release | 4 |
| "graphics" that are really 68000 code | 3 |
| messages the protection prints | **0** |

Not one chain prints an accusation. Not one fires where it was triggered. Every consequence
is a plausible bug somewhere else in the game.

![the six chains](copy_protection_chains.png)

## The media side, re-verified

Parsing the Pasti/STX images directly (`track 0, side 0`) gives the same picture for **all six
releases** — v1.0a, v1.0b, v1.1, v1.2 EN, v1.2 DE, v1.3 FR:

```
track 0 side 0 : 10 sectors, IDs  1 2 3 4 5 6 7 247 9 10
   sector   7 : FDC flags 0x88  (fuzzy bits + data CRC error), 512-byte fuzzy mask
   sector 247 : the eighth slot on the track, renumbered
```

Sector 8 does not exist; the eighth physical sector announces itself as **247**, so an
ordinary `Read Sector 8` returns Record-Not-Found and a file copier walks straight past it.
Both sectors live inside a file the filesystem believes is a normal 1,024-byte `BOOTER`.

Sector 7 begins `07 "PACE/FB"` — PACE is the vendor tag of the Software Heaven scheme — and
ends `"FB"` at bytes 510–511. Bytes 20–508 contain **only** `0x68` and `0xE8`: the same
character with bit 7 flipped.

Sector 247 begins `"Copyright (c) 1987, Software Heaven, Inc."` and carries
`"DungeonMaster"` at offset 128 — exactly the two strings `F452` compares.

### Only 32 bits are actually weak

The 512-byte fuzzy mask is `0xFF` (stable) everywhere except **32 scattered bytes**, where
it is `0x7F` — bit 7 unspecified, bits 0–6 fixed. Those 32 bytes lie between offsets 32 and
493, roughly one every fifteen bytes, at irregular intervals.

So of the 489 bits the code harvests, **457 are constant and 32 are coin flips**. Grouped
into 16-bit words the way graphic 21 does it, 26 of the 31 words contain at least one weak
bit. The chance that two consecutive readings of a genuine disk agree on all of them — the
chance the game falsely calls an original a copy — is 2⁻³² ≈ 2·10⁻¹⁰.

The check does not want the bits to match. It **requires them to be unstable**, which is what
a weak bit does on real media and exactly what a copier destroys by reading once and writing
a stable result.

---

## Chain A — you cannot just run the program

```c
F458_xxxx_START_GetCommandLineParameters_COPYPROTECTIONA(parameters);
        parameters = _base + 128;      /* the base page */
...
isAUTO = (p[0]=='A') && (p[1]=='U') && (p[2]=='T') && (p[3]=='O');
F447_xxxx_STARTEND_HangIfFalse_COPYPROTECTIONA(isAUTO);
        { if (!isAUTO) for(;;); }
```

`F447` runs immediately after the graphics header is read and *before the title screen is
drawn*. If the GEMDOS command line in the process base page does not begin with `AUTO`, the
machine simply stops — no message, no error, a black screen and a locked keyboard.

The argument comes from the game's own loader. A pirate copying the program files rather than
the whole disk gets a program that does nothing at all, and no clue why.

`F458` has a small bug of its own: `parameters[++i] = '\0'` skips one byte, so the string is
terminated one position past the end of the copied text.

## Chain B — what the disk has to be

`F452_xxxx_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB` classifies the disk in drive A. Without
protection it needs one thing; with protection it needs four:

```c
if (!Floprd(buffer, ..., C010_SECTOR_10, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR)
 && !Floprd(buffer, ..., C247_SECTOR_247, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR)
 && !strcmp(buffer,        "Copyright (c) 1987, Software Heaven, Inc.")
 && !strcmp(&buffer[128],  "DungeonMaster"))
        diskType = C0_DISK_TYPE_GAME_DISK;
```

Sector 10 exists on any nine-sector track; sector 247 and its two strings do not. A file-by-file
copy is therefore classified as a **save disk**, and `F428_AA39_DIALOG_RequireGameDiskInDrive`
loops on exactly this test:

```c
while (forceDialog || F452_xxxx_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB()) {
        F427_xxxx_DIALOG_Draw(message, "PUT THE GAME DISK IN DRIVE A", "OK", ...);
        message = G538_pc_D086_THATSNOTTHEMASTERDISK;   /* "THAT'S NOT THE MASTER DISK" */
}
```

This is the one place the protection speaks, and it is disguised as a perfectly ordinary
"wrong disk" prompt. The dialog is real, the disk is right there, and the game will never
accept it.

## Chain C — the code checksums its own bytes

Three routines walk a *function's own machine code* until they hit the bytes for `unlk A6 /
rts`, and compare the sum against a constant:

```
F079_a002_COPYPROTECTIONC_GetChecksumAdd   seed 100  add
F413_AA08_COPYPROTECTIONC_GetChecksumEor   seed  10  add + eor
F464_AA07_COPYPROTECTIONC_GetChecksumSub   seed  27  sub + running index
```

```asm
        moveq   #100,D0
        move.l  #0x4E5E4E75,D1     /* unlk A6 / rts = the end of the function */
T079_002_Loop:
        add.w   (A0)+,D0
        cmp.l   (A0),D1
        bne.s   T079_002_Loop
```

Each first dereferences a possible `jmp` in the jump table so it always lands on the real
code. **All four checks read the same function** — `F433_STARTEND_ProcessCommand140_SaveGame`
(three of them) and `F380_COMMAND_ProcessQueue` (one) — but each compares somewhere else
entirely, with a different accumulator and a different constant:

| checked in | routine | constant (v1.2 EN) | consequence if wrong |
|---|---|---|---|
| `F434_IsLoadDungeonSuccessful` | `F079` add | **0xE14D** | `G279_pppuc_DungeonMapData` is **never allocated** |
| `F267_MOVE_GetMoveResult` | `F413` eor | **0xD815** | on maps > 2, at `x&7==0 && y&3==0`: `destX += destY; destY -= destX` |
| `F359_COMMAND_ProcessClick` | `F464` sub | **0x0432** | `G440` is set; `F358` returns `COMMAND_NONE` for every click, forever |
| `F380_COMMAND_ProcessQueue` | `F464` sub | **0xF661** | CTRL-S **closes the inventory** instead of saving the game |

The constants are recompiled for every release — nine different sets in `DEFS.H` — so a crack
for 1.0 fails on 1.2.

The four symptoms are chosen with some care. A missing map table looks like memory corruption.
The destination scramble teleports things to nonsense coordinates only on the deeper levels
and only on a sparse lattice of squares, so it looks like a rare movement bug. A dead mouse
looks like a hardware fault. And the save command quietly doing something else means the
player only finds out much later that there is no saved game.

## Chain D — the sound code reads the disk

```c
G586_i_ImmediateSoundCount_COPYPROTECTIOND++;
if (((unsigned int)G586 >= 88) && !G625_i_FloppyDriveDMATimeout_COPYPROTECTIONDF) {
        G586 = 0;
        G240_i_Graphic559_State_COPYPROTECTIOND += 3;            /* now ODD */
        M08_SET(G644_i_FloppyDiskReadBufferContentType, MASK0x0002_BUFFER_CONTAINS_SECTOR247);
        S465_qzzz_COPYPROTECTIOND_ReadSector247(G643_puc_FloppyDiskReadBuffer + 512);
}
```

Every eighty-eighth sound the game plays kicks off a raw sector-247 read, straight at the
FDC and the DMA registers, from inside `F064_SOUND_RequestPlay`. Nothing about the call site
suggests the disk. `S465` sets `flock`, spins the drive up through the PSG port A, programs
the DMA address a byte at a time and waits up to 259 vertical blanks.

The result is collected in the **other** sound function, `F065_PlayPendingSound`:

```c
if ((G240_i_Graphic559_State_COPYPROTECTIOND & 0x0001) && !G625_i_FloppyDriveDMATimeout) {
        if (M07_GET(G316_i_SectorsReadPreviousFailure, MASK0x0004_SECTOR247)) {
                M09_CLEAR(G316_i_SectorsReadPreviousFailure, MASK0x0004_SECTOR247);
                M09_CLEAR(G315_i_SectorsReadFailure,         MASK0x0004_SECTOR247);
        }
        G240_i_Graphic559_State_COPYPROTECTIOND++;               /* even again */
}
```

The entire handshake rides on the **parity** of one variable: odd means a read is
outstanding, even means it has been collected. This is why `F210` (chain E, a completely
different subsystem) contains `G240 += 4` with the comment that it does nothing — adding 4
preserves parity. It is there to make the variable look like it is used for something else.

If the read never succeeds, the failure bit stays set in `G315`, and the bottom of the main
loop notices:

```c
if (!((int)G313_ul_GameTime & 63) && (G315_i_SectorsReadFailure & ~G316_i_SectorsReadPreviousFailure)) {
        F456_vzzz_START_DrawDisabledMenus();
        F428_AA39_DIALOG_RequireGameDiskInDrive_NoDialogDrawn(C1_FORCE_DIALOG_DM, FALSE);
        F457_AA08_START_DrawEnabledMenus_COPYPROTECTIONF();
}
```

Every 64 ticks — about fourteen seconds of awake play — the game stops and demands a disk
that is already in the drive.

## Chain E — an event on the timeline

```c
if ((G313_ul_GameTime - G418_l_LastEvent22Time_COPYPROTECTIONE) > 500) {
        L0000_s_Event.A.A.Type = C22_EVENT_COPYPROTECTIONE;
        M33_SET_MAP_AND_TIME(L0000_s_Event.Map_Time, mapIndex, (G418 = G313_ul_GameTime) + 2);
        F238_pzzz_TIMELINE_AddEvent_GetEventIndex_COPYPROTECTIONE(&L0000_s_Event);
        F428_AA39_DIALOG_RequireGameDiskInDrive_NoDialogDrawn(...);
        Floprd(G295_ac_Sector7ReadingBuffer, ..., C007_SECTOR_7, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR);
        G488_i_Graphic560_RequestCheckFuzzyBitCount_COPYPROTECTIONE = C01113_TRUE;
        G031_i_Graphic562_Sector7Analyzed_COPYPROTECTIONE          = C00255_FALSE;
}
```

Changing level (`F003_MAIN_ProcessNewPartyMap`) schedules a real timeline event, at most once
every 500 ticks, alongside a real sector-7 read. Two ticks later `F261_TIMELINE_Process`
expires it and calls `F210`, which checks only the header and trailer bytes.

The interesting part is that **three separate validators are called from three places that
have nothing to do with each other**:

| function | what it tests | called from |
|---|---|---|
| `F210` | header `07 'PACE/FB'` and trailing `'FB'` | the timeline, event 22 |
| `F277` | do the fuzzy bits differ from the previous reading | clicking **CAST SPELL**, clicking **action 1** in the action area, and drawing an explosion in the dungeon view |
| `F356` | are all 489 bytes `0x68`/`0xE8`, and does the fuzzy-bit **count** keep changing | `F077_MOUSE_HidePointer`, whenever `G488` has requested a check |

`F356` is the subtlest: it counts how many of the 489 bytes have bit 7 set, and if that count
comes out **identical four times running** it declares a copy. A stable image gives the same
count every time; a real disk gives a number that wobbles around 190.

Each sets a different latch, and the latches are the payload:

```c
/* F356, F277 (and the explosion path) */   G189_i_Graphic558_StopAddingEvents = TRUE;
/* F210 */                                  G022_i_Graphic562_IndirectStopExpiringEvent = TRUE;
```

`F238_TIMELINE_AddEvent` then refuses every new event — no doors, no spells, no creature
moves, nothing that needs a future. And `G022` converts into `G330` on the party's next move
(`F267`), after which

```c
BOOLEAN F240_xxxx_TIMELINE_IsFirstEventExpired_COPYPROTECTIONE()
{
        return (G372_ui_EventCount && (M30_TIME(...) <= G313_ul_GameTime))
            && (G330_i_StopExpiringEvents_COPYPROTECTIONE < 2);
}
```

returns FALSE forever. The timeline is still full of events. None of them will ever expire
again. The world simply freezes while the party keeps walking around in it.

The booleans are not booleans, either: `C00136_TRUE`, `C00555_TRUE`, `C01113_TRUE`,
`C65152_TRUE`, `C00255_FALSE`, `C00512_FALSE`, `C03217_FALSE`, `C12777_FALSE`. Each latch
uses a different magic number, so a cracker patching `move.w #1` finds nothing to patch.

## Chain F — the one that kills you

Chain F is a small state machine, `G069_ui_State_COPYPROTECTIONF`, that starts at 15 and only
advances **while particular dungeon-view squares are being drawn**.

Step 1 — drawing square **D3C** when it is a visible teleporter, `F118_DrawSquareD3C`:

```c
if ((G069_ui_State_COPYPROTECTIONF >= 15) && !G625_i_FloppyDriveDMATimeout &&
    (((G319_ul_LoadGameTime < 66531L) && (G313_ul_GameTime > 65530L)) ||
      (G313_ul_GameTime > G319_ul_LoadGameTime + 8192))) {
        F137_...PatchFunctionWithHiddenCodeLauncher(one of four draw functions,
                ..., C538_GRAPHIC_READ_SECTOR_7, ...);
        G069_ui_State_COPYPROTECTIONF -= 10;
}
```

The `LoadGameTime + 8192` gate means the check cannot fire in the first ~30 minutes of a
session. You have to walk around, find a teleporter, and have it on screen — so nothing lines
up with anything, and the check is invisible during a short test run.

Step 2 — drawing square **D2R** when it is a wall, `F120_DrawSquareD2R`, once the read has
finished:

```c
if ((G069_ui_State_COPYPROTECTIONF <= 6) && G071_B_Sector7ReadingInitiated && !G625_...Timeout) {
        ...  F137_...(M05_RANDOM(2) ? &F124_DrawSquareD1C : &F125_DrawSquareD0L,
                      ..., C021_GRAPHIC_CHECK_FUZZY_BITS_SECTOR_7, ...);
        G069_ui_State_COPYPROTECTIONF += 5;
}
```

The state arithmetic is worth following: 15 → 5 (read requested) → 10 (analysed) → 16
(`F115`, `+6`, capped) → 6 → 11 → 14. At 14 the machine is neither `>= 15` nor `<= 6`, so on
a genuine disk chain F checks twice and then goes quiet. (The source comment says the second
round ends at 13; the arithmetic gives 14. Either way it is below 15.) On a copy it never
goes quiet, because `F106` keeps resetting it:

```c
VOID F106_rzzz_DUNGEONVIEW_TestResetToStep1_COPYPROTECTIONF()
{
        if ((G072_ui_GraceReadRetryCount_COPYPROTECTIONF < 5) && !G078_B_FuzzyBitFound_COPYPROTECTIONF) {
                ... G072++;
                G069_ui_State_COPYPROTECTIONF = 15;    /* start over */
                G078_B_FuzzyBitFound_COPYPROTECTIONF = TRUE;
        }
}
```

Five failed rounds later the grace count is exhausted, `F106` stops rescuing the state, and
`G078_B_FuzzyBitFound` stays FALSE. Two things then happen.

**The Vi Altar stops working.** In `F107_IsDrawnWallOrnamentAnAlcove`:

```c
G287_B_FacingViAltar = G078_B_FuzzyBitFound_COPYPROTECTIONF && (ornamentIndex == G266_i_CurrentMapViAltarWallOrnamentIndex);
```

The altar is drawn, it is right in front of you, and it is not an altar any more. No
resurrection, no reincarnation.

**And the party is killed.** The vertical-blank handler, in the middle of the mouse-pointer
code:

```asm
        lea     G078_B_FuzzyBitFound_COPYPROTECTIONF+20(A4),A0
        tst.w   -20(A0)                 /* obfuscated reference to G078 */
        bne.s   T017_008                /* at least one fuzzy bit - fine */
        tst.w   G328_i_TimeBombToKillParty_COPYPROTECTIONF(A4)
        bne.s   T017_008                /* already armed */
        jsr     F106_rzzz_DUNGEONVIEW_TestResetToStep1_COPYPROTECTIONF(PC)
        addq.w  #5,G328_i_TimeBombToKillParty_COPYPROTECTIONF(A4)
```

and `F331_CHAMPION_ApplyTimeEffects`, the metabolism function, counts it down every 64 ticks:

```c
if (G328_i_TimeBombToKillParty_COPYPROTECTIONF && !(--G328_i_TimeBombToKillParty_COPYPROTECTIONF)) {
        G524_B_RestartGameAllowed = FALSE;
        F324_aezz_CHAMPION_DamageAll_GetDamagedChampionCount(4096, MASK0x0000_NO_WOUND, C0_ATTACK_NORMAL);
}
```

Five times 64 ticks is 320 ticks — about **70 seconds** of awake play. Then 4,096 points of
`C0_ATTACK_NORMAL` damage, the attack type that skips armour, wounds, statistics and shields
entirely (see [REPORT - Attack and damage.md](REPORT%20-%20Attack%20and%20damage.md)), landing
on every champion at once. And `G524_B_RestartGameAllowed` is cleared first, so the end screen
will not let you start again.

The party dies of nothing, a minute after a check you never saw, in a room where nothing
attacked them.

---

## The shared trick: code that is not in the program

Chains E and F never call their checks directly. They go through
`F137_pzzz_COPYPROTECTIONEF_PatchFunctionWithHiddenCodeLauncher`:

```c
do {
        codePatch = codePatches[M02_RANDOM(patchCount)];
} while (codePatch->Used);
codePatch->Used = TRUE;
F007_aAA7_MAIN_CopyBytes(&R138_lzzz_COPYPROTECTIONEF_HiddenCodeLauncher, codePatch, 42);
/* skip the jump table to find the real function */
F007_aAA7_MAIN_CopyBytes(functionToPatch, codePatch->FirstWords, 6);
codePatch->PatchedFunction = functionToPatch;
...
asm {  move.w  #0x4EF9,(functionToPatch)+       /* jmp */
       move.l  codePatch,(functionToPatch)  }
```

It overwrites the first six bytes of a live function with a jump into a 42-byte trampoline it
has just built in a spare buffer. The trampoline restores those six bytes, fetches a
"graphic" from the ordinary bitmap cache, calls it as a subroutine, and jumps into the
function that was supposed to run:

```asm
R138_lzzz_COPYPROTECTIONEF_HiddenCodeLauncher:
        lea     V138_6_xxx_BufferIsUsed_FirstWords(PC),A0
        clr.w   (A0)+                    /* release the buffer */
        movea.l V138_1_xxx_JMPTargetAddress_PatchedFunction(PC),A1
        move.l  (A0)+,(A1)+              /* put the original bytes back */
        move.w  (A0),(A1)
        movea.l V138_2_xxx_GetGraphicAddressFunction(PC),A0
        move.w  V138_3_xxx_GraphicIndex(PC),-(A7)
        jsr     (A0)                     /* F489_MEMORY_GetNativeBitmapOrGraphic */
        movea.l D0,A0
        move.l  V138_5_xxx_HiddenCodeParameters(PC),-(A7)
        move.l  V138_4_xxx_SectorBuffer(PC),-(A7)
        jsr     (A0)                     /* run the hidden code */
        lea     0x000A(A7),A7
        dc.w    0x4EF9                   /* jmp to the original function */
```

The nine 68-byte buffers are declared in **nine different source files** — `SOUND.C`,
`MAIN.C`, `SAVEUTIL.C`, `CHAMPION.C`, `GROUP1.C`, `INVNTORY.C` and three in `DUNVIEW.C` — six
for chain E, three for chain F. Which buffer is used is random. Which function is patched is
random. So a debugger breakpoint on the check lands somewhere else the next time.

### Three graphics that are not graphics

| index | bytes | what it is |
|---|---|---|
| **21** | 102 | `CHECK_FUZZY_BITS_SECTOR_7` — walks the 489 bytes, packs bit 7 into words, compares with the previous reading |
| **538** | 155 | `READ_SECTOR_7` — turns on the drive and starts a raw DMA read, a near copy of `S465` |
| **548** | 53 | an unused, slightly trimmed duplicate of the trampoline itself — a pure decoy |

They live in `GRAPHICS.DAT`, they are LZW-compressed like everything else, and they are
fetched through the ordinary bitmap cache with `F489_MEMORY_GetNativeBitmapOrGraphic`. This
explains something found much earlier in this analysis from the other direction: 538 and 548
were the two items that refused to decode as sensible bitmaps and had to be excluded from the
PNG export (see [REPORT - Graphics decoder.md](REPORT%20-%20Graphics%20decoder.md)). They
were never meant to be drawn.

### Graphic 21 and F277 do not agree

Chain E has the check in two forms, and they group the bits differently.

Graphic 21 collects **16 bytes per word** (31 words, 62 bytes of the 64-byte buffer). `F277`,
the C version, tests `((count++) == 16)`, so it collects **17** (29 words) and, because the
shift register is a 16-bit `int`, throws away the first bit of each group. Both write into
the *same* `G293_ai_FuzzyBits[32]` buffer.

Since a difference means *original*, a reading compared against a history written by the other
variant will differ almost everywhere — the two implementations can only bias the verdict
towards "genuine", never towards "copy". A false accusation is what the scheme cannot afford;
this is one more place where it errs in the player's favour, alongside the five grace retries
of chain F and the four-in-a-row requirement of `F356`.

## Why it is shaped like this

Every design decision here is about **delay and misdirection**, not strength. The check itself
is cheap and easy to find. What is expensive is discovering all six of them, and noticing that
the symptom is never in the same file, the same subsystem, or the same minute as the test.

A cracker who finds and defeats chain B still hangs on chain A. One who defeats A and B watches
the timeline freeze twenty minutes later from chain E. One who fixes the save routine breaks
the dungeon loader, movement and the mouse through chain C without touching them. And chain F
waits half an hour before it starts looking at all — then kills the party seventy seconds after
that, with restart disabled.

The ReDMCSB source builds cleanly with `-DNOCOPYPROTECTION`, which is how the reconstruction
was verified: every one of those 90 blocks is bracketed so the game can be compiled without them.

## Output

- `copy_protection_chains.png` — the six chains side by side, with the code for each
- `render_copyprot.py` — the poster
- `stx_sectors.py` — the Pasti/STX reader used to re-verify the media side; run it on any of the six `.stx` images
