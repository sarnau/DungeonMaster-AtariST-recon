# Saving and loading

A saved game is a 512-byte self-checking header, five obfuscated state blocks, and then **the entire
dungeon in exactly the `DUNGEON.DAT` layout**. Cracking `DUNGEON.DAT` therefore cracked most of the save
format at the same time - and the save format is where the engine's only real integrity machinery lives.

![saving and loading](save_load.png)

---

## 1. The file

For the shipped Dungeon Master dungeon the saved game is **48,850 bytes**. Every number below is derived
from `DUNGEON.DAT` plus the loader's own padding rules; the same model reproduces `DUNGEON.DAT`'s own size
of 33,442 bytes exactly.

| offset | size | section |
|---:|---:|---|
| 0 | 512 | `SAVE_HEADER` |
| 512 | 128 | part 0 - GLOBAL_DATA |
| 640 | 960 | part 1 - ACTIVE_GROUP |
| 1,600 | 3,328 | part 2 - PARTY |
| 4,928 | 5,604 | part 3 - EVENTS |
| 10,532 | 934 | part 4 - TIMELINE |
| 11,466 | 37,384 | **the dungeon**, 20 sections |
| | **48,850** | **total** |

Two of those fit on a 720K disk with room to spare, which matters because every save keeps the previous
one as `DMGAME.BAK`.

## 2. The save dialog, and the disk it insists on

```c
F456_vzzz_START_DrawDisabledMenus();
/* ...read track 0 sector 7 of the GAME disk twice, in assembly, and compare its fuzzy bits... */
do {
        F427_xxxx_DIALOG_Draw(message, "PUT THE GAME SAVE DISK IN DRIVE A",
                              "SAVE AND PLAY", "SAVE AND QUIT", "FORMAT FLOPPY", "CANCEL", ...);
        switch (F452_xxxx_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB()) {
                case C0_DISK_TYPE_GAME_DISK:                 "CAN'T MODIFY GAME DISK"
                case C2_DISK_TYPE_SAVE_DISK_WRITE_PROTECTED: "THAT DISK IS WRITE PROTECTED"
                case C3_DISK_TYPE_UNFORMATTED_DISK:          "THAT DISK IS UNREADABLE"
        }
} while (!diskTypeIsSaveDiskWriteEnabled);
Fdelete("A:\\DMGAME.BAK");
Frename(0, "A:\\DMGAME.DAT", "A:\\DMGAME.BAK");
G521_i_GameFileHandle = Fcreate("A:\\DMGAME.DAT", 0);
```

Saving always renames the previous save to `.BAK` first, and the loader falls back to it if the `.DAT` is
missing - so there is always one generation of history, and a save interrupted halfway does not cost you
the previous one. If the loader does use the backup, it renames it back to `.DAT` afterwards.

Before any of that, the save code reads track 0 sector 7 of the **game** disk twice and compares the 489
bytes of weak bits it finds there:

```asm
T433_004_CheckFuzzyBitValues:   /* Algorithm identical to the one in graphic #21 */
        ...
        cmpi.b  #0x68,D3        /* every byte must be 0x68 with a fuzzy top bit */
        beq.s   T433_008
        moveq   #0,A1337_i_DifferingWordCount
        rts
        ...
} while (!A1337_i_DifferingWordCount);   /* loop forever if the two reads agree */
```

If the two reads produce identical values, the loop never exits. **Saving is gated on the game disk being
an original** - a duplicate with stable bits hangs at the first dialog. `F433` is one of the four
functions whose machine code is itself checksummed elsewhere in the engine (`COPYPROTECTIONCDF`).

## 3. Save and Quit, Save and Play

```c
L1342_ps_SaveHeader->SaveAndPlayChoice = L1338_B_SaveAndPlayChoice;
...
Fclose(G521_i_GameFileHandle);
if (!L1338_B_SaveAndPlayChoice) {
        F078_xzzz_MOUSE_ShowPointer();
        F444_AA29_STARTEND_Endgame(FALSE);          /* never returns */
}
G524_B_RestartGameAllowed = TRUE;
```

The choice is stored in the header and never read back - it only decides whether the engine drops straight
into the endgame screen. What the save really does is set `G524_B_RestartGameAllowed`, the flag that lets
the party restart after dying: **you cannot restart a game you have never saved**.

`BUG0_57`, fixed in 1.0b: the leader's hand object was *removed* before saving so its weight would not be
counted twice, and never put back - it became an orphan thing, recoverable only by loading. From 1.0b the
weight is subtracted and re-added around the write instead (`CHANGE1_02_FIX`) and the object stays in hand.

## 4. GameID

```c
G525_l_GameID = (long)M06_RANDOM(65536) * M06_RANDOM(65536);      /* minted once, per new game */
...
if (G523_B_RestartGameRequested && (L1372_s_SaveHeader.GameID != G525_l_GameID)) {
        L1367_pc_Message = G546_pc_D094_THATSNOTTHESAMEGAME;
        goto T435_004;
}
G525_l_GameID = L1372_s_SaveHeader.GameID;
```

A 32-bit value, the product of two 16-bit randoms, minted once per playthrough. After the party dies the
restart path only accepts a save carrying that same value - you can reload the game you were playing, but
you cannot swap in an older or borrowed save disk to undo the wipe. A *normal* load, one that is not a
restart-after-death, skips the test entirely and simply adopts whatever GameID the file carries.

## 5. The header - 256 words, and one of them is a lie

```c
typedef struct {
        unsigned int Noise[149];   /* Noise[10] is the key to decrypt the second part of the header */
        unsigned char Useless;     /* always 1 */
        unsigned char Format;      /* C1_FORMAT_DM_ATARI_ST */
        long aUnreferenced;
        BOOLEAN SaveAndPlayChoice;
        long GameID;
        unsigned int Keys[16];
        unsigned int Checksums[16];
        char bUnreferenced[138];
} SAVE_HEADER;                     /* 298 + 214 = 512, exactly one disk sector */
```

The obfuscation covers the **last 256 bytes**, which is words 128..255 - so 21 of the 149 noise words are
inside the masked half and count towards its checksum. The integrity check has no field of its own:

```c
/* F430, writing: the checksum is the plain sum of the 128 data words */
checksum = 0;  for (i = 128; i < 256; i++) checksum += buffer[i];
last = 0;  counter = 32;
do {  last += *p++ = M06_RANDOM(65536);
      last ^= *p++ = M06_RANDOM(65536);
      last -= *p++ = M06_RANDOM(65536);
      if (--counter) last ^= *p++ = M06_RANDOM(65536);
      else         { *p++ = last ^ checksum;  break; }       /* word 127 */
} while ();
F417_xxxx_SAVEUTIL_GetChecksumAndObfuscate(p, buffer[10], 128);

/* F429, reading: run the SAME fold over all 128 words, including the planted one */
expected = 0;
counter = 32;
do { expected += *p++;  expected ^= *p++;  expected -= *p++;  expected ^= *p++; } while (--counter);
F417_xxxx_SAVEUTIL_GetChecksumAndObfuscate(p, buffer[10], 128);
actual = 0;  for (i = 0; i < 128; i++) actual += *p++;
return (expected == actual);
```

The fold's last operation on word 127 is an exclusive-or, so reading it back yields
`last ^ (last ^ checksum) = checksum`. **The header validates itself with no visible checksum field**, and
the word that does it is indistinguishable from the 127 random words around it. Reimplemented here, the
write/read pair round-trips exactly.

Chaos Strikes Back moved the key to word 29 and spent Dungeon Master's unused tail on `Platform`,
`DungeonID` and 132 bytes of pass-through data - which is why CSB cannot read a DM save.

One thing the header is not: clean. `F468_ozzz_MEMORY_Allocate` does not clear, and `F433` never writes
`aUnreferenced`, `Checksums[5..15]` or `bUnreferenced[138]`. **Roughly 180 bytes of uninitialised heap go
into every saved game.**

## 6. The five parts

```c
typedef struct { char* Address; unsigned int ByteCount; } SAVE_PART;
```

| # | part | contents | size here |
|---:|---|---|---:|
| 0 | `GLOBAL_DATA` | game time, **the random seed**, party position/map/direction, leader and caster indices, event counts, `EventMaximumCount`, `MaximumActiveGroupCount`, the movement-disable counters, the leader's hand object | 128 |
| 1 | `ACTIVE_GROUP` | the runtime records for groups on the party's map | 960 |
| 2 | `PARTY` | four `CHAMPION`s at 800 bytes each - portrait included - plus the scent ring and the party shields | 3,328 |
| 3 | `EVENTS` | `G370_ps_Events[EventMaximumCount]`, 12 bytes each | 5,604 |
| 4 | `TIMELINE` | `G371_pi_Timeline[EventMaximumCount]`, the heap of indices | 934 |

The header has **sixteen** key and checksum slots and only five are used. The other eleven keys are still
filled with random numbers; their checksums are never touched at all.

The sizes are not constants. The `ACTIVE_GROUP` block is `MaximumActiveGroupCount * 16` and the two
timeline blocks are `EventMaximumCount * 12` and `* 2` - and both counts are themselves stored *inside*
`GLOBAL_DATA`, so the loader must read and validate part 0 before it knows how long parts 1, 3 and 4 are.
For the shipped dungeon `EventMaximumCount` is **467** (100 + 257 groups + 60 projectiles + 50 explosions) and
`MaximumActiveGroupCount` is a hard-coded 60.

Parts 3 and 4 are the two halves of the timeline: the pool and the index heap are written separately and
restored verbatim, so a reloaded game resumes with every pending door movement, poison tick and spell
timer exactly where it was.

## 7. The obfuscation

```c
/* Obfuscation and deobfuscation are the same reversible operation */
unsigned int F417_xxxx_SAVEUTIL_GetChecksumAndObfuscate(buffer, key, wordCount)
{
        checksum = key;
        do {
                checksum += *buffer;          /* the plain word    */
                *buffer  ^= key;              /* mask it           */
                checksum += *buffer++;        /* and the masked word */
                key      += wordCount;        /* the key walks     */
        } while (--wordCount);
        return checksum;
}
```

The key advances by the part's **own word count** on every word, so the mask never repeats inside a part
and two parts of different lengths never share a key schedule even if they were handed the same key. The
checksum folds in both the plain and the masked value, which makes it sensitive to the key as well as to
the data.

It is a tamper check with a rolling mask rather than encryption - but you cannot edit one byte of a save
without recomputing that part's checksum, and the checksums live in the half of the header that is itself
masked with a key buried in the other half.

Two companions: `F418_xxxx_SAVEUTIL_GetChecksum` computes the identical number *without* touching the
buffer (used to fill the header before anything is written), and
`F420_xxxx_SAVEUTIL_IsWriteObfuscatedSavePartSuccessful` obfuscates, writes, and then obfuscates again -
so the running game's live memory is never left scrambled.

## 8. Loading, in order

```
Fopen("A:\\DMGAME.DAT")   or   Fopen("A:\\DMGAME.BAK")   or   Fopen("A:\\DUNGEON.FTL")
F429_xxxx_STARTEND_IsReadSaveHeaderSuccessful(&header)
if (restarting && header.GameID != G525_l_GameID)  ->  "THAT'S NOT THE SAME GAME"
F419(&globalData, 128, header.Keys[0], header.Checksums[0])
   ...copy 20 globals out of GLOBAL_DATA, including EventMaximumCount and MaximumActiveGroupCount...
if (!restarting) { F233_wzzz_TIMELINE_Initialize(); F196_aozz_GROUP_InitializeActiveGroups(); }
F419(G375_ps_ActiveGroups, ...)   F419(&G407_s_Party, ...)
F419(G370_ps_Events, ...)         F419(G371_pi_Timeline, ...)
F434_xxxx_STARTEND_IsLoadDungeonSuccessful_COPYPROTECTIONC()
```

The third fallback is the interesting one: with no save present at all, the loader tries
`A:\DUNGEON.FTL`, flips itself into new-game mode and starts a fresh dungeon **from the save disk**. That
is how a custom dungeon was meant to be shipped.

Note that `F233` and `F196` run *before* the reads - they allocate the two arrays at the sizes just
recovered from `GLOBAL_DATA` - and the reads then fill them.

## 9. What the save leaves behind

```c
G300_B_PartyIsSleeping = FALSE;
G506_i_ActingChampionOrdinal = M00_INDEX_TO_ORDINAL(CM1_CHAMPION_NONE);
G509_B_ActionAreaContainsIcons = TRUE;
G599_ui_UseChampionIconOrdinalAsMousePointerBitmap = M00_INDEX_TO_ORDINAL(CM1_CHAMPION_NONE);
G441..G444 = the four default mouse and keyboard input tables;
F003_aaaS_MAIN_ProcessNewPartyMap_COPYPROTECTIONE(G309_i_PartyMapIndex);
```

`START.C` rebuilds the interface after every load. The open inventory, the acting champion, the pointer
holding an object, the panel contents and the sleep state are all reset. Sleeping cannot be saved at all -
the sleeping party is given its own mouse and keyboard input tables, so the save command never reaches the
command queue.

What *is* carried across is more surprising: **`G349_ul_LastRandomNumber`**. The random seed is part of
`GLOBAL_DATA`, so a reloaded game replays the same rolls from the same point.

`BUG0_63`: the `ACTIVE_GROUP` block survives `F196` - which runs *before* the read - only to be wiped a
moment later by `F194_hzzz_GROUP_RemoveAllActiveGroups` inside `F003`. Creature behaviours, targets and
individual directions are written to disk, read back, and then discarded before the first tick.

## 10. And then the dungeon, verbatim

| section | size here |
|---|---:|
| `DUNGEON_HEADER` | 44 |
| `MAP[14]` | 224 |
| `ColumnsCumulativeSquareThingCount[412]` | 824 |
| `SquareFirstThings[1982]` | 3,964 |
| `TextData[1749]` | 3,498 |
| `ThingData DOOR x170` | 680 |
| `ThingData TELEPORTER x179` | 1,074 |
| `ThingData TEXT x125` | 500 |
| `ThingData SENSOR x683` | 5,464 |
| `ThingData GROUP x257` | 4,112 |
| `ThingData WEAPON x207` | 828 |
| `ThingData ARMOUR x241` | 964 |
| `ThingData SCROLL x35` | 140 |
| `ThingData POTION x61` | 244 |
| `ThingData CONTAINER x12` | 96 |
| `ThingData JUNK x420` | 1,680 |
| `ThingData PROJECTILE x60` | 480 |
| `ThingData EXPLOSION x50` | 200 |
| `RawMapData` | 12,366 |
| `dungeon checksum` | 2 |
| **total** | **37,384** |

The same seven sections in the same order as the shipped `DUNGEON.DAT`. A save file is a dungeon file with
live state bolted on the front, which is why the whole world persists: opened doors, moved objects, dead
creatures, revealed texts, everything.

It is not byte-identical to `DUNGEON.DAT`, though. On a **new** game `F434` pads every thing pool from
`G236_auc_Graphic559_AdditionalThingCounts` and appends 300 spare square-first-thing slots, and the header
it writes back carries the padded counts:

| thing type | DOOR | TELEPORTER | TEXT | SENSOR | GROUP | WEAPON | ARMOUR | SCROLL | POTION | CONTAINER | JUNK | PROJECTILE | EXPLOSION |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| in DUNGEON.DAT | 170 | 179 | 125 | 683 | 182 | 107 | 121 | 35 | 56 | 12 | 280 | 0 | 0 |
| in a save | 170 | 179 | 125 | 683 | 257 | 207 | 241 | 35 | 61 | 12 | 420 | 60 | 50 |

The saved dungeon is 37,384 bytes where the original file is 33,442 - **3,942 bytes of room for things the player
will create**.

## 11. What 1.2 changed

`CHANGE3_15_IMPROVEMENT`. 1.0 and 1.1 write the dungeon with `F416_xxxx_SAVEUTIL_IsWriteBytesSuccessful`
and no checksum at all. 1.2 introduced `F421` / `F422` - a plain running sum of every byte - and appends
the two-byte total:

```c
L1287_i_Checksum = 0;
if (!F416_xxxx_SAVEUTIL_IsWriteBytesSuccessful(buffer, byteCount)) return FALSE;
while (byteCount--) L1287_i_Checksum += *buffer++;
*runningChecksum += L1287_i_Checksum;
```

so only 1.2 can tell that a save's dungeon half has been corrupted or hand-edited. The same checksum was
added to `DUNGEON.DAT` itself at the same time.

`CHANGE3_17_IMPROVEMENT`: when a load fails, 1.0 and 1.1 stop dead with `SYSTEM ERROR 52`. 1.2 draws
`SAVED GAME DAMAGED!` and lets you try another disk - unless it is the very first load of the session,
which still hangs.

## 12. Bugs on this path

| bug | effect |
|---|---|
| `BUG0_57` | 1.0a only: the leader's hand object is removed to save and never put back, becoming an orphan |
| `BUG0_61` | 1.0/1.1: `G374_l_WatchdogTime` is not reset on restart, so restarting from a save whose game time is ahead of the watchdog halts with `SYSTEM ERROR 60` on the first main-loop iteration |
| `BUG0_62` | removing the game disk between resuming from the entrance screen and clicking OK gives `SYSTEM ERROR 41`, because `GRAPHICS.DAT` is still open |
| `BUG0_63` | `ACTIVE_GROUP` data is saved and loaded and then overwritten by `F003` before it is ever used |
| `BUG0_58` | 1.0: clicking Resume on the entrance screen and then Cancel fails to reopen `GRAPHICS.DAT` - `SYSTEM ERROR 41` |
| `BUG0_12` | thing cloning; Chaos Strikes Back 2.1 added `F423_xxxx_SAVEUTIL_FixClonedThings` to repair it right after loading. Dungeon Master never did |
| - | ~180 bytes of uninitialised heap are written into the header of every save |

---

Data: [save_layout.csv](save_layout.csv) - every section of the file with its offset and size.

Sources: `STARTND2.C` `F433` / `F434` / `F435`, `STARTND1.C` `F429` / `F430`, `SAVEUTIL.C` `F415`-`F422`,
`START.C` the post-load reset, `GROUP1.C` `F194` / `F196`, `DEFS.H` `SAVE_HEADER` / `GLOBAL_DATA` /
`SAVE_PART` / `PARTY` / `CHAMPION` / `DUNGEON_HEADER`.
Data: `DUNGEON.DAT` section sizes and graphic 559 (`G235_ThingDataByteCount` at 3054,
`G236_AdditionalThingCounts` at 3038). The obfuscation, the checksums and the self-checking header were
reimplemented and verified to round-trip.
