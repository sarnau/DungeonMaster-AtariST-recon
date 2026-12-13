# The memory manager

Dungeon Master asks TOS for all the memory there is, exactly once, and never gives any of it back. What it
does with it is four regions in one block - two of which grow towards each other - plus a bitmap cache that
evicts by usage count with a one-tick window and no timestamps.

![the memory manager](memory_manager.png)

---

## 1. Getting the memory

```c
L1437_l_AvailableHeapMemoryByteCount = Malloc(-1L) - 20;
asm {
        movea.l C0x04F2_ADDRESS_SYSTEM_VARIABLE__sysbase,A1   /* the OSHEADER BIOS structure */
        move.l  12(A1),availableGEMMemoryBottom               /* os_end  */
        movea.l 20(A1),A0                                     /* os_magic -> the GEM_MUPB */
        move.l  4(A0),availableGEMMemoryByteCount             /* gm_end  */
}
availableGEMMemoryByteCount -= availableGEMMemoryBottom;
F475_ozzz_MEMORY_Initialize(Malloc(availableHeapMemoryByteCount), availableHeapMemoryByteCount,
                            availableGEMMemoryBottom, availableGEMMemoryByteCount);
```

`Malloc(-1)` asks TOS how much is free, and the next `Malloc` takes all of it. The twenty bytes shaved off
are the slack. But the interesting part is the second source: the gap between `os_end` and `gm_end`, read
straight out of the OS header and the GEM memory-usage parameter block, is **GEM's own working memory** -
dead space in a program that never calls the AES. Dungeon Master allocates permanent structures into it
and gets back a few kilobytes no other program on the machine can touch.

## 2. One allocator, three modes

```c
unsigned char* F468_ozzz_MEMORY_Allocate(long byteCount, int allocationType)
{
        if (byteCount & 0x00000001) byteCount++;                     /* always even */
        if (allocationType && (G653_l_AvailableGEMMemoryByteCount >= byteCount)) {
                G653_l_AvailableGEMMemoryByteCount -= byteCount;
                buffer = G652_puc_AvailableGEMMemoryBottom;
                G652_puc_AvailableGEMMemoryBottom += byteCount;
                return buffer;
        }
        if (byteCount > G648_l_AvailableHeapMemoryByteCount)
                F019_aarz_MAIN_DisplayErrorAndStop(C40_ERROR_OUT_OF_MEMORY);
        G648_l_AvailableHeapMemoryByteCount -= byteCount;
        return (G646_puc_AvailableHeapMemoryTop -= byteCount);
}
```

There is no `free()` and no free list. `C0_ALLOCATION_TEMPORARY_ON_TOP_OF_HEAP` and
`C1_ALLOCATION_PERMANENT` come off the same downward-growing pointer, and
`F469_rzzz_MEMORY_FreeAtHeapTop` simply adds the size back - so temporary allocations must be released in
exact reverse order. Every one of the twenty-odd call sites does.

(Chaos Strikes Back adds a third mode, `C2_ALLOCATION_TEMPORARY_ON_BOTTOM_OF_HEAP`, and
`F470_xzzz_MEMORY_FreeAtHeapBottom`, for decompressing a compressed dungeon.)

## 3. The four regions

```c
VOID F476_mzzz_MEMORY_InitializeGraphicMemory()
{
        if (G661_B_LargeHeapMemory =
            ((long)G646_puc_AvailableHeapMemoryTop - (long)G641_puc_CacheMemoryBottom) > 370000)
                F461_AA08_START_AllocateFlippedWallBitmaps();
        G642_puc_GraphicMemoryBottom = G646_puc_AvailableHeapMemoryTop - 10000;
        G649_puc_GraphicMemoryTop = G650_puc_GraphicMemoryBottomTemp = G642_puc_GraphicMemoryBottom;
        G648_l_AvailableHeapMemoryByteCount = 10000;
        G656_l_AvailableCacheMemoryByteCount =
                (long)G642_puc_GraphicMemoryBottom - (long)G641_puc_CacheMemoryBottom;
}
```

From the bottom of the block upwards:

| region | grows | holds |
|---|---|---|
| cache | **up** from the bottom | native bitmaps expanded from graphics, and derived (scaled) bitmaps |
| free | - | the space the two moving regions share |
| graphics | **down** | decompressed `GRAPHICS.DAT` records for the current map |
| 10000 bytes | - | whatever temporary heap allocations the game still needs |
| permanent | fixed | everything allocated before `F476` ran |

`F484` recomputes the graphics/cache boundary every time the party changes level.

## 4. The permanent budget, for the shipped game

Computed from the real `GRAPHICS.DAT` header and the real `DUNGEON.DAT`, with the loader's own padding
rules applied:

| allocated in | structure | bytes |
|---|---|---:|
| F475 MEMORY_Initialize | `FloppyDiskReadBuffer` | 1,024 |
|  | `Blocks[563+712]` | 5,100 |
|  | `DerivedBitmapBlockIndices[730]` | 1,460 |
|  | `DerivedBitmapByteCount[730]` | 1,460 |
| F479 ReadGraphicsDatHeader | `GraphicCompressedByteCount[563]` | 1,126 |
|  | `GraphicDecompressedByteCount[563]` | 1,126 |
|  | `Graphics[563]` | 2,252 |
|  | `NativeBitmapBlockIndices[563]` | 1,126 |
|  | `Graphic_DialogBox` | 240 |
| F460 InitializeGraphicData | `Bitmap_Ceiling 224x29` | 3,248 |
|  | `Bitmap_Floor 224x70` | 7,840 |
|  | `Bitmap_WallSet[15]` | 36,048 |
|  | `Bitmap_Viewport 224x136` | 15,232 |
| F066 MOUSE_Initialize | `mouse pointer bitmaps x6` | 1,952 |
| F031 OBJECT_LoadNames | `object icon bitmap 16x16` | 128 |
|  | `object names buffer` | 2,046 |
| F054 TEXT_Initialize | `message row bitmap 320x7` | 1,120 |
|  | `font bitmap 1024x6 @1bpp` | 768 |
| F233 TIMELINE_Initialize | `Events[467]` | 5,604 |
|  | `Timeline[467]` | 934 |
| F196 InitializeActiveGroups | `ActiveGroups[60]` | 960 |
| F434 LoadDungeon | `DungeonHeader` | 44 |
|  | `DungeonMaps[14]` | 224 |
|  | `MapsFirstColumnIndex[14]` | 28 |
|  | `ColumnsCumulative[412]` | 824 |
|  | `SquareFirstThings[1982]` | 3,964 |
|  | `TextData[1749]` | 3,498 |
|  | `ThingData, 13 pools` | 16,462 |
|  | `RawMapData` | 12,366 |
|  | `DungeonMapData pointers` | 1,704 |
| F461 (only if LargeHeapMemory) | `flipped wall bitmaps x5` | 26,936 |
| | **total** | **156,844** |
| | total before the flipped wall bitmaps | 129,908 |

The single largest item is the fifteen wall-set bitmaps at 36,048 bytes; the second is the flipped copies of
five of them at 26,936, and that is exactly what the `LargeHeapMemory` test is deciding about.

`F476` runs after the dungeon has been loaded, so everything above except the flipped bitmaps is already
allocated when the test happens. `LargeHeapMemory` is therefore true only if the heap exceeds
**129,908 + 370,000 = 499,908 bytes - about 488 KB**. A stock 512 KB ST cannot reach that after TOS, so it runs
the whole game in the reduced-memory path: no pre-flipped wall bitmaps (they are mirrored on the fly), and
the resurrect panel, champion portraits and rename panel are not kept resident unless the map has no
creatures - which is why the Hall of Champions always has them.

It also decides whether the dungeon view is drawn while the party falls (`F267` ands
`L0723_B_DrawDungeonViewWhileFalling` with `G661_B_LargeHeapMemory`).

## 5. GRAPHICS.DAT

```
word 0              graphic count = 563
words 1..563        compressed byte count of each graphic
words 564..1126     decompressed byte count of each graphic
then                the 563 graphic records, back to back, no offset table
```

```c
long F467_xxxx_MEMORY_GetGraphicOffset(unsigned int graphicIndex)
{
        offset = 2 + (G632_ui_GraphicCount << 2);
        for (i = 0; i < graphicIndex; i++) offset += G634_pui_GraphicCompressedByteCount[i];
        return offset;
}
```

There is no offset table. The position of a graphic is recomputed by summing every compressed size before
it, every time - 562 additions for the last one - and the function is called once per graphic loaded. It
saved 2,252 bytes of table at the cost of a loop nobody notices on a floppy-bound game.

| | |
|---|---:|
| file on disk | 271,918 bytes |
| sum of the 563 compressed sizes | 269,664 |
| sum of the 563 decompressed sizes | 311,781 |
| stored as-is (compressed == decompressed) | 285 of 563 |
| actually LZW compressed | 278 of 563 |

A graphic whose LZW output would have been larger than its input is stored raw, and the loader detects
that by comparing the two sizes - **more than half the file**. Overall compression is only 1.16x.

The whole set decompressed is 311,781 bytes, which does not fit alongside everything else on any Atari ST.
That is the entire reason the next two sections exist.

## 6. F484 - reloading the graphics for a map

```c
F473_xxxx_MEMORY_SortValues(graphicIndices, graphicCount);       /* sort, then de-duplicate */
totalRequired = sum of (2 + decompressedByteCount), each rounded even;
if (M75_BITMAP_BYTE_COUNT(224,136) + 16 +      /* derived bitmap 0        */
    M75_BITMAP_BYTE_COUNT(64,111)  + 16 +      /* largest possible mask   */
    M75_BITMAP_BYTE_COUNT(48,31)   + 16        /* largest pixel source    */
    > cacheLeftAfterLoading)
        F019_aarz_MAIN_DisplayErrorAndStop(C44_ERROR_NOT_ENOUGH_CACHE_MEMORY_AFTER_LOADING_GRAPHICS);
release every derived bitmap in the cache;
walk 0..562: release and forget every graphic NOT in the list;
mark the ones already in memory by inverting their index (~i);
F481_xxxx_CACHE_FreeMemory(...);  F482_xxxx_CACHE_Defragment();
compact graphics memory downwards, moving survivors and fixing G636_ppuc_Graphics[];
load the missing ones, LZW-decompressing straight into place;
```

Called by `F096_qzzz_DUNGEONVIEW_LoadCurrentMapGraphics` whenever the party changes level. It is a
mark-and-compact collector for a heap of variable-size records **with no headers**: each graphic is
followed by a two-byte trailer holding either its own index (in use) or minus its size (free), and the
compaction loop walks the region backwards reading those trailers.

The cache floor it checks against is 19576 bytes - 15248 + 3568 + 760 - because
`F133_xxxx_VIDEO_BlitBoxFilledWithMaskedBitmap` needs a pixel source, a mask and the viewport-sized
scratch bitmap all in the cache at once, and it is the only place in the engine that does.

**70 graphics are mandatory on every map** (`G018_ai_Graphic562_MandatoryGraphicIndices`, 27,030 bytes
decompressed). The rest depend on the floor set, the wall set, the stairs, the ornaments, and which
creatures and objects the map declares.

## 7. The cache

A block is sixteen bytes of bookkeeping wrapped around a bitmap:

| offset | macro | |
|---:|---|---|
| -4 | `M79_PREVIOUS_BLOCK_SIZE` | long; the sign says whether the previous block is in use |
| 0 | `M80_BLOCK_SIZE` | long; **negative** when this block is in use |
| 4 | `M81_USED_BLOCK_USAGE_COUNT` | int |
| 6 | `M82_USED_BLOCK_PREVIOUS_INDEX` | int |
| 8 | `M83_USED_BLOCK_NEXT_INDEX` | int |
| 10 | `M84_USED_BLOCK_BITMAP_INDEX` | int; bit 15 set = a derived bitmap |
| 12 | `M85_USED_BLOCK_BITMAP` | the pixels |

An **unused** block reuses offsets 4 and 8 as previous/next **pointers** instead, so the free list is
doubly linked by address while the used list is doubly linked by **index** into `G655_ppuc_Blocks`. That
asymmetry is deliberate: `F482_xxxx_CACHE_Defragment` physically moves used blocks, and an index-based
list only needs one pointer fixed per block instead of a chain repaired.

The free list is kept sorted **largest first**, so `F483_xxxx_CACHE_GetNewBlock` can reject the whole list
by testing its head. A reused block is split only if at least 24 bytes would be left - 12 of header, 4 of
footer and 8 for the smallest bitmap the game can hold, 16 x 1 pixels.

There are 1275 possible cache entries: 563 native bitmaps, one per graphic, and 712 derived ones.

## 8. Eviction

```c
VOID F481_xxxx_CACHE_FreeMemory(long byteCount) {
        while (G656_l_AvailableCacheMemoryByteCount < byteCount) {
                if (G658_puc_FirstUsedBlock == NULL)
                        F019_aarz_MAIN_DisplayErrorAndStop(C43_ERROR_NOT_ENOUGH_MEMORY_TO_ALLOCATE_BLOCK);
                F480_AA07_CACHE_ReleaseBlock(M84_USED_BLOCK_BITMAP_INDEX(G658_puc_FirstUsedBlock));
        }
}
```

The used list is kept sorted in **increasing** order of usage count, so the head is always the least-used
block and eviction is just "release the head, repeat". Every fetch through
`F487_xxxx_CACHE_GetBlockAndIncrementUsageCount` bumps the count and bubbles the block up past anything
with a lower count - an insertion sort spread across the frame.

```c
if (G313_ul_GameTime != G662_l_LastResetCacheUsageCountsTime)
        F485_xxxx_CACHE_ResetUsageCounts();
...
block = G659_puc_LastUsedBlock;
while (M81_USED_BLOCK_USAGE_COUNT(block) != 0) {
        M81_USED_BLOCK_USAGE_COUNT(block) = 0;
        if ((blockIndex = M82_USED_BLOCK_PREVIOUS_INDEX(block)) == -1) return;
        block = G655_ppuc_Blocks[blockIndex];
}
```

The counts are reset once per **tick**, not per frame, and the reset walks *backwards* from the most-used
block and stops at the first zero - so it only touches the blocks actually used since the last reset.
`G660_puc_FirstReferencedUsedBlock` marks the boundary between "used this tick" and "not used this tick",
and newly referenced blocks are spliced in there rather than at either end.

The result is a least-recently-used cache with a one-tick window, built from two linked lists and no
timestamps at all.

## 9. Derived bitmaps

| index | count | what |
|---|---:|---|
| 0 | 1 | the viewport itself, 224 x 136, used as scratch by `F133` |
| 1 | 1 | the thieves-eye visible area, 96 x 95 |
| 2, 3 | 2 | damage-to-creature, scaled to 64 x 37 and 48 x 37 |
| 4-67 | 64 | wall ornaments: 4 per ornament (D3 at 16/32, D2 at 20/32) for the 16 a map may declare |
| 68-101 | 34 | door ornaments, 2 scales each |
| 102, 103 | 2 | the door button at two scales |
| 104-281 | 178 | object bitmaps at two scales |
| 282-437 | 156 | projectile bitmaps, one per entry in `G215_ProjectileScales` |
| 438-494 | 57 | explosions: 14 scales x 3 kinds, plus 15 for smoke |
| 495-711 | 217 | creature bitmaps |
| 712-729 | 18 | unused |

A derived bitmap is a **scaled** copy of a native one, produced once by
`F129_szzz_VIDEO_BlitShrinkWithPaletteChanges` and then cached like anything else. The renderer asks
`F491_xzzz_CACHE_IsDerivedBitmapInCache` first: TRUE means the scaled bitmap is already there, FALSE means
the call has *already allocated* the block to draw into. Their sizes are not fixed either -
`G639_pi_DerivedBitmapByteCount` is filled in by the dungeon view when a map is loaded, from the coordinate
sets of whatever ornaments that map declares.

## 10. Three ways to run out

| error | raised by | when |
|---|---|---|
| `C40_ERROR_OUT_OF_MEMORY` | `F468` | the heap is exhausted |
| `C43_ERROR_NOT_ENOUGH_MEMORY_TO_ALLOCATE_BLOCK` | `F481` | the cache needs space and there is nothing left to evict |
| `C44_ERROR_NOT_ENOUGH_CACHE_MEMORY_AFTER_LOADING_GRAPHICS` | `F484` | loading a map's graphics would leave less than 19576 bytes of cache |

All three call `F019_aarz_MAIN_DisplayErrorAndStop`, which prints `SYSTEM ERROR nn` and hangs. There is no
recovery path anywhere in the memory manager.

`BUG0_00` in `F484`: the amount of cache that will be left after loading is written to
`G348_pl_Bitmap_LogicalScreenBase[8000]` - the first long past the end of video memory - and never read
again. It looks like a debugging probe that survived into the shipped game.

---

Data: [memory_budget.csv](memory_budget.csv) - every permanent allocation with its size.

Sources: `MEMORY.C` `F467`-`F494`, `MEMINIT.C` `F448`, `START.C` `F460` / `F461`, `DUNVIEW.C` `F096`,
`DEFS.H` the block macros `M79`-`M90` and the derived-bitmap constants.
Data: the `GRAPHICS.DAT` header (563 graphics with compressed and decompressed sizes), graphic 562 `G018`
(the 70 mandatory graphics) and `DUNGEON.DAT`.
