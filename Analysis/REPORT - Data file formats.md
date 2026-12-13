# DUNGEON.DAT and GRAPHICS.DAT — format analysis

Files from `Dungeon Master for Atari ST v1.2 (English)`. Findings come from two independent sources: the
byte layout of the files themselves, and the loader code in the unpacked `DM.PRG` (see the compiler
report for how that was recovered). Where they agree I say so; where I could not close a question I say
that too, rather than guessing.

---

# 1. GRAPHICS.DAT — 271,918 bytes

## 1.1 Container format — fully resolved

```
offset  size        field
0x0000  2           itemCount                      = 563
0x0002  2 x count   storedSize[563]    big-endian  bytes occupied in this file
0x08CE  2 x count   unpackedSize[563]  big-endian  bytes occupied in RAM
0x08CE  ...         item data, concatenated in index order, no padding
```

Header is `2 + 2*563 + 2*563` = 2,254 bytes; data starts at 0x08CE.

The arithmetic closes exactly: `2254 + sum(storedSize) = 2254 + 269,664 = 271,918` = the file size, to the
byte. Splitting on `storedSize` consumes the file with **zero bytes left over**.

Confirmed against the loader at `DM.PRG` text `0x21090`:

```
21090:  clrw    a4@(-22442)            ; open GRAPHICS.DAT (Fopen, name at A4+1324)
210a0:  pea     a4@(-22444)            ; Fread 2 bytes  -> itemCount
210aa:  movew   #63,-(sp)              ; GEMDOS Fread
210c6:  movew   a4@(-22444),d0
210ca:  aslw    #1,d0                  ; d6 = itemCount * 2  = one table in bytes
210d4:  ...malloc(d6) ; Fread(d6)      ; table 1  -> A4-22452
21148:  ...malloc(d6) ; Fread(d6)      ; table 2  -> A4-22456
```

So the program reads the count, then two `itemCount`-word tables, in that order — exactly the layout above.

**Which table is which.** The item loader at `0x20de8` takes `(index, buffer)` and reads
`table1[index]` bytes from the file; the allocation for an item is made with `table2[index]`
(`0x21216`: `moveal a4@(-22456),a0 ; movew a0@,d0 ; ...malloc`). Later, the copy-out path at `0x21f2c`
moves `table2[index]` bytes. So table 1 is the on-disk size and table 2 the in-memory size.

| | |
|---|---|
| items | 563 |
| stored raw (`stored == unpacked`) | 285 |
| stored packed (`stored < unpacked`) | 275 |
| **anomalous (`unpacked < stored`)** | **3** — items 21 (115→102), 538 (173→155), 548 (61→53) |
| total stored / unpacked | 269,664 / 311,781 (86.5%) |

Those three items are a genuine loose end: if table 2 were purely an allocation size, reading `stored`
bytes into an `unpacked`-sized buffer would overrun. Either they are never fetched through that path, or
the second table carries a different meaning for them. I did not resolve it.

## 1.2 Item loading — resolved

`0x20de8  loadItem(int index, void *dest)`

* File offset of an item is the running sum of `storedSize[0..index-1]`, computed by the helper at
  `0x20a44`; the total is cached at A4-22448.
* Reads go through a **1024-byte block cache** (buffer at A4-22486, currently-cached block number at
  A4-22474). The routine seeks to `(offset & ~1023)`, reads 1024 bytes, `memcpy`s the wanted slice out,
  and repeats until `storedSize[index]` bytes have been delivered.
* It performs **no decompression** — it copies stored bytes verbatim.

There is an LRU cache of loaded items on top (`0x21254`, `0x212be`), a doubly-linked list with
prev/next at +6/+8 of each block and a free-list walker at `0x2139e`.

## 1.3 Item decoding — NOT resolved

Decompression is not in the load path. The dispatcher at `0x21ee8`–`0x21f7a` shows two routes:

```
21f0a:  jsr  pc@(0x2225a)      ; read path, given (handle, storedSize[i], dest, temp, ...)
21f3a:  jsr  a5@(6)            ; memcpy(dest, temp, unpackedSize[i])
21f6c:  jsr  pc@(0x2071c)      ; DECODER: (src, dest, w, h)  <-- the bitmap expander
```

**`0x2071c` is the graphics decoder**, taking source, destination and two 16-bit parameters passed from
`fp@(14)` / `fp@(16)` (width and height at the call site). I identified it but did not decode its
algorithm.

What the raw items suggest, unverified: several begin with what read as dimension pairs — item 4 starts
`01 40 00 c8` = 320 x 200 (a full ST screen), items 1 and 5 both start `01 80 00 40` = 384 x 64. But a
320x200 16-colour ST bitmap is 32,000 bytes and item 4 is only 9,845 stored *and* 9,845 unpacked, so a
second encoding layer must be expanded at draw time rather than at load. I am flagging this as a
hypothesis, not a finding.

## 1.4 Extracted

* `DM v1.2 English/graphics_items/item_000.bin` … `item_562.bin` — all 563 items, exactly as stored
* `DM v1.2 English/graphics_index.csv` — index, file offset, stored size, unpacked size, raw/packed,
  ratio, first 8 bytes, SHA-1

---

# 2. DUNGEON.DAT — 33,442 bytes

## 2.1 Confirmed structure

```
0x0000  52 bytes    header
0x0034  224 bytes   14 map headers, 16 bytes each
0x0114  33,166 B    remainder: map data, text, thing records
```

**Map headers are 16 bytes** — confirmed directly in the loader at `0x1e6a8`:

```
1e6a8:  movew  #16,d0
1e6ac:  muluw  a4@(-12494),d0     ; 16 * mapCount
1e6b0:  movew  d0,-(sp)           ; read that many bytes
```

**There are 14 maps**, confirmed two ways: byte `0x04` of the header is `0x0E` = 14, and the low nibble of
byte +1 of each 16-byte record runs **0,1,2,…,13 in sequence** across records at 0x34, 0x44, … 0x104.
That the index increments exactly once per 16 bytes independently confirms both the record size and the
record boundary.

## 2.2 Header fields

| Offset | Value | Reading |
|---:|---:|---|
| 0x00 | 99 | id / version — unconfirmed |
| 0x02 | 12,366 | map data size in bytes (fits inside the 33,166-byte remainder) |
| 0x04 | 14 (byte) | **map count — confirmed** |
| 0x05 | 0 | — |
| 0x06 | 1,749 | a word count (3,498 bytes) — text data, probable |
| 0x08 | 2,145 | probable packed party start location |
| 0x0A | 1,682 | a count — probable per-square first-thing table |
| 0x0C–0x33 | 20 words | **object counts per thing type** |

The counts at 0x0C are `170, 179, 125, 683, 182, 107, 121, 35, 56, 12, 280` followed by nine zeros —
1,950 objects total. Eleven populated types then padding is exactly the shape of Dungeon Master's thing
taxonomy (doors, teleporters, texts, actuators, creatures, weapons, armour, scrolls, potions, containers,
junk), and the counts are individually plausible for the game. The block runs 0x0C to 0x33, which lands
the map headers at 0x34 — the boundary confirmed above. That consistency is why I state the field as an
object-count table, but note the *ordering* of types is an inference, not something I verified.

## 2.3 Map header contents — partially resolved

```
map  0: 9480 344a 0001 1000 0178 0000 0000 000e
map  1: ffc1 233c 1023 1000 058c 0000 0000 050a
map  2: ffc2 011e 1034 1000 09a2 0000 0000 0000
...
map 12: 9d4c 0115 6350 1300 2eee 0000 0000 1920
map 13: 664d 002c 6011 1200 0000 0001 0006 0009
```

* Byte +1 low nibble is the map index (confirmed, see above).
* Word +6 is near-constant `0x1000` (`0x1300` on maps 6 and 12, `0x1200` on map 13) — flags or a
  dimension pair.
* Word +8 increases monotonically across maps 0–12: `0x0178, 0x058C, 0x09A2, 0x0DB9, 0x1170, 0x1588,
  0x193A, 0x1D51, 0x2149, 0x253F, 0x2934, 0x2D2B, 0x2EEE`, with deltas of roughly 0x3B0–0x418. That is
  an offset series into the map data — but map 13's is `0x0000`, which breaks a naive reading, and map 0
  starting at 0x178 rather than 0 does too. The likeliest explanation is that this word is offset-of-the-
  *next*-map (making map 0 start at 0 and map 13 at 0x2EEE, leaving 12,366 − 12,014 = 352 bytes for the
  last map), but I could not confirm that from the code and am not asserting it.

## 2.4 What I could not close

The section decomposition after the map headers does not balance under any assignment I tried. With
33,166 bytes remaining and 12,366 of map data, 20,800 bytes are left for text, the first-thing table and
1,950 thing records. Subtracting the two plausible tables (3,498 + 3,364) leaves 13,938 bytes for 1,950
things — 7.148 bytes each, not an integer, so at least one of those three assumptions is wrong. Rather
than tune sizes until it fits, I am reporting it as unresolved.

The DUNGEON.DAT read path is also entangled with the save-game path: the code near the `\DUNGEON.DAT`
string (`0x1e468`) reads a **128-byte** block into a struct (`0x1e5f4`) whose 20-odd fields are scattered
to globals, which is the `DMGAME.DAT` restore header rather than the dungeon header — so I could not read
the dungeon field layout straight off that routine.

## 2.5 Extracted

* `DM v1.2 English/dungeon_sections/00_header.bin` (52 B)
* `DM v1.2 English/dungeon_sections/01_map_headers.bin` (224 B)
* `DM v1.2 English/dungeon_sections/02_rest.bin` (33,166 B)

---

# 3. Summary

| | GRAPHICS.DAT | DUNGEON.DAT |
|---|---|---|
| Container/section layout | **resolved, byte-exact** | **resolved, byte-exact** |
| Verified against loader code | yes (`0x21090`, `0x20de8`) | partly (`0x1e6a8` map header size) |
| Per-record semantics | index tables resolved | header partly; map header partly |
| Compression / encoding | **not resolved** — decoder at `0x2071c` | n/a |
| Extracted artefacts | 563 item files + CSV index | 3 section dumps |

The next step for graphics is `0x2071c`; for the dungeon it is finding the routine that consumes the
post-map-header remainder, which is a separate code path from the save-game loader I landed in.
