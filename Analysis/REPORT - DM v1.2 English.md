# Dungeon Master for Atari ST v1.2 (English) — STX analysis

Source: `Floppy Disks STX/Dungeon Master for Atari ST v1.2 (English).stx`
Size: 925,966 bytes · SHA-256 `f1c6949ddc1e8fafbb94828427733b08fe05b890cebad20f60b2eac347cab7a9`

All offsets below were re-derived from the file itself; the parser accounts for **all 925,966 bytes with zero
slack in every one of the 82 track records**, so the container is fully understood, not partially guessed.

---

## 1. Container (Pasti / STX)

| Field | Value |
|---|---|
| Magic | `RSY\0` |
| Version / revision | 3 / 2 |
| Tool | 1 |
| Track records | 82 |

Track record layout as confirmed byte-exactly here:

```
16-byte track header
  +0  u32 record size      +4  u32 fuzzy size     +8  u16 sector count
  +A  u16 flags            +C  u16 track length   +E  u8 track#|side<<7   +F  u8 type
[sector descriptors]  sector_count x 16 bytes  (flag 0x01)
[fuzzy mask]          fuzzy_size bytes
[track image]         (flag 0x40) [u16 sync if flag 0x80] u16 size, then size bytes
[sector data]         512 bytes per sector
```

Two details that are easy to get wrong and are worth recording:

* A sector's `dataOffset` is relative to the **start of the track-image block**, i.e. it points *past* the
  image, not to the beginning of a separate data area. Getting this wrong shifts every sector by ~6 KB.
* `bitPosition` is in units of 8 per byte and points at the byte **immediately after the ID field's CRC**,
  not at the address mark.

Every track carries flags `0x0061` = SECTOR_BLOCK | PROTECTED | TRACK_IMAGE.

## 2. Disk geometry

* 80 formatted tracks, **side 0 only**, 10 sectors of 512 bytes per track → 800 sectors / 400 KB.
* Track records 80 and 81 are empty 16-byte stubs (no sectors) — padding, not data.
* Sector read times span 16,350–16,471 µs (nominal 16,384). **No long/short-sector or timing protection.**
* Nine of ten tracks are wholly conventional. All protection is on **track 0, side 0**.

## 3. The copy protection

Track 0 side 0 has two anomalies, and they are adjacent on purpose.

### 3a. Sector ID 7 — weak ("fuzzy") bits

| | |
|---|---|
| ID field | track 0, head 0, **sector 7**, size 2 (512 bytes) — ID CRC `0x60c9`, valid |
| FDC flags | `0x88` = fuzzy bits + data-field CRC error |
| Fuzzy mask | 512 bytes (exactly one sector's worth) |

The mask is the only one in the file. Its structure is unambiguous: **every** byte that is not `0xFF` is
`0x7F` — so the unstable bit is always **bit 7**, never any other. And every byte the mask marks holds
either `0x68` or `0xE8` — the same value with bit 7 cleared or set.

The sector's contents are self-describing:

```
offset  0..12   07 "PACE/FB" 09 "Seri"     <- fixed, byte-identical in all six releases
offset 13..17   5 bytes, differ per dump   <- start of the unstable region
offset 18..19   E9 01  = 489               <- big-endian length of the field that follows
offset 20..508  489 bytes of 0x68 / 0xE8   <- the weak-bit field
offset 509..511 AC "FB"                    <- trailer
```

That `0x01E9` = 489 is exactly the measured length of the `0x68`/`0xE8` run (offsets 20–508, contiguous,
no gaps) — the sector states its own payload size, which confirms the reading.

Bit 7 across that field forms long alternating runs (18, 9, 21, 10, 20, 11, 18, … bytes). The weak bytes
are not at the run boundaries — they sit **near the centre of each run** (mean displacement from the run
centre: −1.1 bytes; range −9.5 to +9.0 across all six releases). One small cluster per run.

Because the sector re-reads differently every revolution, its recorded CRC can match at most one variant —
so a data-CRC error is inherent to the design, not a defect of this dump.

### 3b. Physical slot 8 — renumbered to ID 247

Where sector 8 should be, the address mark reads **sector 247 (`0xF7`)** — valid ID CRC (`0x7308`), normal
512-byte sector, no fuzzy bits. A normal `Read Sector 8` therefore returns Record-Not-Found. Its content is
plain text:

```
Copyright (c) 1987, Software Heaven, Inc.
```

followed by 454 bytes of `0xFF` fill.

### 3c. Why the two sit together

The FAT12 root directory has a 1,024-byte file called **`BOOTER`** starting at cluster 2. Cluster 2 is
2 sectors = linear sectors 6 and 7 = **track 0 sectors 7 and 8** — i.e. `BOOTER` is precisely the weak-bit
sector plus the renumbered sector. The protection is parked inside a file the filesystem believes is normal,
so a naïve sector copier neither skips it nor reproduces it.

### 3d. Identical across every release in this collection

| Release | Weak bits detected | Hidden sector SHA-1 |
|---|---|---|
| v1.0 English 1987-12-08 | 83 | `f0db536720dfa0ce` |
| v1.0 English 1987-12-11 | 115 | `f0db536720dfa0ce` |
| v1.1 English | 113 | `f0db536720dfa0ce` |
| **v1.2 English** | **32** | `f0db536720dfa0ce` |
| v1.2 German | 106 | `f0db536720dfa0ce` |
| v1.3 French | 112 | `f0db536720dfa0ce` |

All six use the same scheme: track 0 / sector ID 7 fuzzy with flags `0x88`, one 512-byte mask, slot 8
renumbered to 247, and a **byte-identical** hidden copyright sector. Only the *count* of weak bits differs —
that is a property of how many revolutions the imaging tool sampled, not of the disks. **This dump detected
the fewest weak bits of the six (32), so it is the thinnest evidence of the weak-bit region in the set** —
worth knowing if it is ever used as a preservation reference.

So the protection is not FTL's own: it is a commercial scheme from **Software Heaven, Inc.**, tagged
`PACE/FB` in the sector body, applied unchanged from the 1987 v1.0 release through the 1989 French v1.3.

## 4. Filesystem

Boot sector is a custom executable loader — OEM field `Loader`, `BRA.S` at `$00`, and the big-endian word
sum over the sector is **`0x1234`**, so the ST ROM executes it. It names `SWOOSH.IMG` inline.

BPB: 512 bytes/sector, 2 sectors/cluster, 1 reserved, 2 FATs of 2 sectors, 16 root entries, 10 sectors/track,
1 side, media `0xF8`. The BPB declares 804 sectors where only 800 exist; the allocated data stops exactly at
sector 800, so nothing ever reads the 4 phantom sectors. Both FAT copies are identical.

| File | Size | Clusters | Timestamp |
|---|---|---|---|
| `BOOTER` | 1,024 | 1 | — (the protection, see §3c) |
| `SWOOSH.IMG` | 3,016 | 3 | — |
| `START.PRG` | 770 | 1 | — |
| `GRAPHICS.DAT` | 271,918 | 266 | 1988-02-18 00:18 |
| `START.PAK` | 95,148 | 93 | 1988-02-24 17:06 |
| `DUNGEON.DAT` | 33,442 | 33 | 1988-03-01 11:05 |

397 of 402 clusters allocated; 5,120 bytes free. The disk is essentially full.

Boot chain: boot sector (`Loader`) → `SWOOSH.IMG` (68000 code, references `START.PRG` and `AUTO`) →
`START.PRG` (GEMDOS executable, magic `0x601A`, text 726 / data 10 / bss 8) → data files.
The three loader files carry no valid date stamps; the three data files are stamped Feb–Mar 1988, which
dates this build.

## 5. Caveat on the track images

Each track also stores a full read-track dump (~6,262 bytes). These are **raw unsynchronised dumps and are
not byte-reliable**: comparing them against the authoritative sector data, only sectors 3 and 5 of track 0
match exactly; the other eight differ in 278–507 bytes with mismatching CRCs. That is normal WD1772
read-track behaviour, not corruption of this file. The sector descriptors and sector data are the
authoritative source, and that is what everything above is based on — the track images were used only to
confirm address-mark placement.

One consequence: the `0x08` FDC flag is read as pasti's data-CRC-error flag per the format's flag
definitions. The `0x80` fuzzy flag is proven independently here (the 512-byte mask matches exactly the one
sector carrying that flag), but `0x08` cannot be re-verified from the track image for the reason above.

## 6. Extracted files

Written to `Analysis/DM v1.2 English/`:

| File | What it is |
|---|---|
| `disk.st` | 400 KB linear image, 800 sectors. **Track 0 sector 8 is zero-filled** because that slot has no ID 8 on the real disk. |
| `files/` | The six files carved out of the FAT12 volume |
| `protection_sector_T00S07.bin` | The 512-byte weak-bit sector, one sampled read |
| `protection_fuzzy_mask_T00.bin` | The 512-byte mask (`0xFF` = stable, `0x7F` = bit 7 unstable) |
| `sector_id247_T00.bin` | The hidden `Software Heaven` sector — **not present in `disk.st`** |
| `track00_readtrack_image.bin` | Raw read-track dump of track 0 (see §5) |
| `sector_manifest.csv` | All 800 sectors: IDs, bit positions, read times, CRCs, flags, SHA-1 |
| `track_manifest.csv` | All 82 track records |
| `stx_parser.py` | The parser used, in `Analysis/` |

`disk.st` is a faithful *filesystem* image but by construction **not** a faithful *disk* image — neither the
weak bits nor the renumbered sector survive in it, so it will not pass the game's protection check. The two
protection artefacts are kept as separate files above.
