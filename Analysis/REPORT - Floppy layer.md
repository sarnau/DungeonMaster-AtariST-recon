# The floppy layer

Four sector reads tell Dungeon Master what disk is in the drive, a deliberately failed write tells it
whether it can save to it, and when the player has no formatted disk the game formats one itself. None of
it goes through GEMDOS.

![the floppy layer](floppy_layer.png)

---

## 1. What kind of disk is this?

```c
int F452_xxxx_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB()
{
        if (referenceCountBackup = G631_i_GraphicsDatFileReferenceCount) {
                G631_i_GraphicsDatFileReferenceCount = 1;
                F478_gzzz_MEMORY_CloseGraphicsDat_COPYPROTECTIONDF();
        }
        buffer = F468_ozzz_MEMORY_Allocate(1024L, C0_ALLOCATION_TEMPORARY_ON_TOP_OF_HEAP);
        F450_xxxx_FLOPPY_ForceMediaChangeDetection();
        if (Floprd(buffer, C0L_FILLER, C0_FLOPPY_DRIVE_A, C001_SECTOR_1, C0_TRACK_0, C0_SIDE_0, C2_TWO_SECTORS))
                diskType = C3_DISK_TYPE_UNFORMATTED_DISK;
        else if (!Floprd(buffer, ..., C010_SECTOR_10,  C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR)
              && !Floprd(buffer, ..., C247_SECTOR_247, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR)
              && !strcmp(buffer,        "Copyright (c) 1987, Software Heaven, Inc.")
              && !strcmp(&buffer[128],  "DungeonMaster"))
                diskType = C0_DISK_TYPE_GAME_DISK;
        else if (F449_xxxx_FLOPPY_IsDiskWriteProtected(buffer))
                diskType = C2_DISK_TYPE_SAVE_DISK_WRITE_PROTECTED;
        else
                diskType = C1_DISK_TYPE_SAVE_DISK_WRITE_ENABLED;
        F469_rzzz_MEMORY_FreeAtHeapTop(1024L);
        if (referenceCountBackup) {
                F477_izzz_MEMORY_OpenGraphicsDat_COPYPROTECTIONDF();
                G631_i_GraphicsDatFileReferenceCount = referenceCountBackup;
        }
        return diskType;
}
```

| probe | result | verdict |
|---|---|---|
| track 0, sectors 1-2 | fails | `C3_DISK_TYPE_UNFORMATTED_DISK` |
| track 0, **sector 10** | fails | it is not the game disk - a save disk |
| track 0, **sector 247** | fails | likewise |
| the two signature strings | either differs | likewise |
| all four succeed | | `C0_DISK_TYPE_GAME_DISK` |
| a save disk, boot sector rewritten | write refused | `C2_DISK_TYPE_SAVE_DISK_WRITE_PROTECTED` |
| a save disk, boot sector rewritten | write accepted | `C1_DISK_TYPE_SAVE_DISK_WRITE_ENABLED` |

The game disk is recognised by two sectors that cannot exist on a normally formatted floppy: **sector 10**
on a nine-sector track, and **sector 247**, which is slot 8 of track 0 renumbered by the mastering process.
Sector 247 carries the vendor's own signature at offset 0 and the game's name at offset 128 - PACE, the
scheme by Software Heaven, Inc.

Note the ordering: an unformatted disk is detected first, so a blank never reaches the write-protect test
and the game never tries to write to something it cannot read.

Every call closes `GRAPHICS.DAT` and reopens it afterwards, restoring the reference count by hand, because
the probes go behind GEMDOS straight to the BIOS and a file left open across a disk swap is a handle
pointing at the wrong disk. `BUG0_62` is what happens when that dance is skipped: pull the game disk at the
wrong moment on the entrance screen and you get `SYSTEM ERROR 41`.

## 2. Is it write protected?

```c
BOOLEAN F449_xxxx_FLOPPY_IsDiskWriteProtected(char* buffer)
{
        Floprd(buffer, C0L_FILLER, C0_FLOPPY_DRIVE_A, C001_SECTOR_1, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR);
        return (Flopwr(buffer, C0L_FILLER, C0_FLOPPY_DRIVE_A, C001_SECTOR_1, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR)
                == CM13_ERROR_EWRPRO_MEDIUM_WRITE_PROTECTED);
}
```

It reads the boot sector and writes it straight back. There is no status line to ask on an ST - the only
way to find out whether a disk is write protected is to try to write to it and read the error code. The
data written is the data just read, so a write-enabled disk is unchanged.

## 3. Making GEMDOS forget

```c
VOID F450_xxxx_FLOPPY_ForceMediaChangeDetection()
{
        Rwabs(C0_READ_WITH_MEDIA_CHANGE, NULL, C2_TWO_SECTORS, C0_LOGICAL_SECTOR_0, C0_FLOPPY_DRIVE_A);
        Fsfirst("F", C0_FILE_ATTRIBUTES);   /* look for a file called F in the current folder */
}
```

Two calls, neither of which cares about its result. The `Rwabs` asks the BIOS to read *with media-change
checking*, and the `Fsfirst` forces GEMDOS to walk the directory; between them they make the OS throw away
everything it has cached about the disk. Without it the game would keep seeing the previous floppy's file
system after a swap.

Chaos Strikes Back replaced this with something considerably more aggressive, taken from Atari's own
*Rainbow TOS Release Notes* section "Forcing 'Media Change'": it installs replacement routines over three
BIOS vectors, opens a file that does not exist, and lets its own handlers answer for the drive it cares
about before putting the vectors back.

```asm
move.l  C0x0472_ADDRESS_SYSTEM_VARIABLE_hdv_bpb,     defaultBPBVector
move.l  C0x047E_ADDRESS_SYSTEM_VARIABLE_hdv_mediach, defaultMediaChangeVector
move.l  C0x0476_ADDRESS_SYSTEM_VARIABLE_hdv_rw,      defaultRWBlocksVector
...replace all three...
Fopen("A:\\F", C0_READ_ONLY);
...restore all three...

T450_005_ReplacementRoutineMediaChangeVector:
        cmp.w   4(A7),D0        /* is this our drive? */
        bne.s   T450_006
        moveq   #2,D0           /* MED_CHANGED */
        rts
```

It is a documented Atari technique, and it is the only place in either game where TOS is *lied to* rather
than merely bypassed.

## 4. Requiring the game disk

```c
BOOLEAN F428_AA39_DIALOG_RequireGameDiskInDrive_NoDialogDrawn(BOOLEAN forceDialog, BOOLEAN modalDialog)
{
        noDialogDrawn = TRUE;
        while (forceDialog || F452_xxxx_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB()) {
                noDialogDrawn = forceDialog = FALSE;
                F427_xxxx_DIALOG_Draw(message, "PUT THE GAME DISK IN DRIVE A", "OK", NULL, NULL, NULL, ...);
                F424_xxxx_DIALOG_GetChoice(C1_ONE_CHOICE, modalDialog);
        }
        return noDialogDrawn;
}
```

`C0_DISK_TYPE_GAME_DISK` is zero, so the loop condition reads "while the disk in the drive is **not** the
game disk". The entire disk-swapping experience of Dungeon Master is this one `while` loop, called from
before loading graphics, before saving, on every map change that needs the disk, and at the top and bottom
of the save dialog. It returns whether it had to ask, and several callers use that to decide whether to
fade the palette back in afterwards.

## 5. The game formats your blank disk

```c
byteCount = G648_l_AvailableHeapMemoryByteCount;         /* ALL the temporary heap */
buffer = F468_ozzz_MEMORY_Allocate(byteCount, C0_ALLOCATION_TEMPORARY_ON_TOP_OF_HEAP);
for (track = 0; track < 80; track++)
        Flopfmt(buffer, C0L_FILLER, C0_FLOPPY_DRIVE_A, C9_SECTORS_PER_TRACK, track,
                C0_SIDE_0, C1_INTERLEAVE, C0x87654321_MAGIC,
                (track <= 1) ? 0 : 0xE5E5);
Protobt(buffer, C0x01000001_SERIAL_RANDOM, C2_80_TRACKS_SINGLE_SIDED, C0_DISK_NOT_EXECUTABLE);
Flopwr(buffer, C0L_FILLER, C0_FLOPPY_DRIVE_A, C001_SECTOR_1, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR);
F469_rzzz_MEMORY_FreeAtHeapTop(byteCount);
```

`FORMAT FLOPPY` on the save dialog is not a shell-out to anything - the game formats all eighty tracks
itself through the XBIOS, builds a boot sector with `Protobt` and writes it. On a machine with no hard disk
and no desktop running, that is the difference between being able to save and not.

| | |
|---|---:|
| tracks | 80 |
| sectors per track | 9 |
| sides | **1** |
| capacity | 368,640 bytes |
| a saved game | 48,850 bytes |
| the `.DAT` and its `.BAK` together | 27 % of the disk |

**Single sided**, in 1987, when every ST sold for two years had been double sided - so a save disk written
on anyone's machine reads on the earliest 520ST with a single-sided drive. Nine sectors, not the ten or
eleven that ST formatters of the era liked to squeeze on, and interleave 1: the safest possible format, on
the assumption that a player's blank disk might be anything.

Three details worth reading. The buffer is the **whole** remaining temporary heap, because `Flopfmt` wants
a track's worth of scratch and the game has no idea how much that is. `0x87654321` is the magic number
`Flopfmt` requires as proof the caller means it. And tracks 0 and 1 are filled with zero while every other
track is filled with `0xE5E5` - the traditional "never written" pattern, so a half-formatted disk looks
empty rather than looking like data.

Chaos Strikes Back split this into `F453_xxxx_FLOPPY_IsFormatDiskSuccessful`, which checks the result of
every `Flopfmt` and reports failure instead of leaving a half-formatted disk in the drive.

## 6. Underneath: driving the hardware

The copy protection cannot use the XBIOS, because it needs a sector the file system does not believe in.
So it drives the floppy controller directly:

```asm
S465_qzzz_COPYPROTECTIOND_ReadSector247:
        tst.w   C0x043E_ADDRESS_SYSTEM_VARIABLE_flock   /* the OS DMA semaphore */
        bne.s   T465_001
        move.w  #1,C0x043E_ADDRESS_SYSTEM_VARIABLE_flock
        move.w  #259,G625_i_FloppyDriveDMATimeout_COPYPROTECTIONDF(A4)
        move.w  #TRUE,G624_B_FloppyDriveTurnedOn_COPYPROTECTIONDF(A4)
        movea.w #0x8800,A1                     /* the PSG */
        ori     #0x0700,SR                     /* mask every interrupt */
        move.b  #0x0E,(A1)                     /* PSG port A */
        and.b   (A1),D2
        ori.b   #0x05,D2                       /* drive 0 on, light on, side 0 */
        move.b  D2,2(A1)
        move    D0,SR
        movea.w #0x8606,A1                     /* DMA mode/status register */
        move.w  #0x0084,(A1)                   /* next access goes to the FDC SECTOR register */
```

The floppy **select lines are on the sound chip**: port A of the YM2149 at `0xFF8800` carries drive select,
side select and the motor. Sector and command go to the FDC through the DMA mode register at `0xFF8606`,
and the whole sequence runs with the interrupt mask at 7 so nothing can preempt it.

It sets a timeout of 259 vertical blanks - about five seconds - and returns immediately. The transfer is
then polled from the vertical blank handler:

```asm
S080_aaat_COPYPROTECTIONDF_CheckDMATransferCompletion:
        btst    #5,0xFA01              /* MFP GPIP bit 5: is the DMA still running? */
        ...
        moveq   #0x10,D0
        and.w   -2(A0),D0              /* FDC status bit 4: RECORD NOT FOUND */
        ...
        move.w  D0,(A1)
```

| result | meaning |
|---:|---|
| 0 | the read succeeded |
| -1 | the DMA reported a transfer error |
| -2 | the read timed out |
| -8 | the FDC said RECORD NOT FOUND |

**RECORD NOT FOUND is not a failure here** - it is the expected answer on a copied disk, and it is exactly
what the protection is looking for.

## 7. Turning the motor off

```asm
S081_aaao_COPYPROTECTIONDF_TurnOffFloppyDrive:
        tst.w   C0x043E_ADDRESS_SYSTEM_VARIABLE_flock
        bne.s   T081_001                /* the disk is busy - leave it alone */
        move.w  0x8604,D0               /* DMA data register */
        btst    #7,D0                   /* 0 = motor on, 1 = motor off */
        bne.s   T081_001
        movea.w #0x8800,A0
        ori     #0x0700,SR
        move.b  #14,(A0)                /* PSG port A */
        or.b    (A0),D0                 /* set bits 0-2: deselect both drives */
        move.b  D0,2(A0)
        move    D1,SR
        clr.w   G624_B_FloppyDriveTurnedOn_COPYPROTECTIONDF(A4)
```

The vertical blank handler calls this every frame while `G624_B_FloppyDriveTurnedOn` is set. TOS leaves the
motor spinning for a couple of seconds after a read; Dungeon Master stops it as soon as the DMA finishes -
which is why the drive light goes out the instant a level finishes loading.

## 8. What Chaos Strikes Back added

| | |
|---|---|
| `F451_xxxx_FLOPPY_Initialize` | reads `_nflops` at `0x04A6`; with two drives the save disk lives in B: and the game disk never has to leave A: |
| `F452` takes a drive type | and every message gets its drive letter substituted in by `F414_xxxx_SAVEUTIL_ReplaceTildeByDriveLetterInString` |
| `C4_DISK_TYPE_NO_DISK` | a fifth disk type, so "THERE IS NO DISK IN DRIVE B:" can be said instead of "that disk is unreadable" |
| `F453_xxxx_FLOPPY_IsFormatDiskSuccessful` | formatting can now fail and say so |
| `F455_xxxx_FLOPPY_DecompressDungeon` | a second decompressor, for the dungeon this time |

`F455` is worth a look on its own. It is a static prefix coder with a fixed shape - the two tables being
the first twenty bytes of the compressed stream:

```
0xx            index into the table of the 4 most common bytes
10 xxxx        index into the table of the 16 next most common bytes
11 xxxxxxxx    a literal byte
```

Three bits for the commonest bytes, six for the next sixteen, ten for everything else - which on a dungeon
file full of repeated square bytes and `0xFFFF` thing terminators is a very good trade. Dungeon Master
ships its dungeon uncompressed; Chaos Strikes Back needed the room.

---

Sources: `FLOPPY1.C` `F449` / `F450`, `FLOPPY2.C` `F451`-`F455`, `STARTND2.C` `F432` / `F433` / `F435`,
`DIALOG.C` `F428`, `COPYPROT.C` `S465` / `S080` / `S081`, `MAIN.C` `E017`.
Hardware: the PSG port A at `0xFF8800` for drive select, the DMA mode/status register at `0xFF8606`, the
FDC through `0xFF8604`, MFP GPIP bit 5 at `0xFFFA01`, and the `flock` semaphore at `0x043E`.
