import sys, os, struct, collections
exec(open("memory_data.py").read())

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102); CARD=(46,46,56)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90)
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200); ORANGE=(255,168,96)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

IMW,IMH=3400,3200
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the memory manager",fill=FG,font=f_t)
d.text((40,72),"One heap, allocated once from TOS, carved into four regions that grow towards each other - and a bitmap cache that evicts by usage count.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip: the heap
sy=112; SH=470
d.rounded_rectangle([40,sy,3360,sy+SH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"The heap on a 1 MB Atari ST after Malloc(-1): four regions, two of which grow towards each other and meet in the middle",fill=ACC,font=f_h)
HEAP=760000                              # illustrative total for a 1 MB machine
X0,X1=64,3336; BW=X1-X0; BY=sy+92; BH=96
FREE=HEAP-PERM_TOTAL-GRAPHIC_MEMORY-MANDATORY_BYTES
SEGS=[("cache - native and derived bitmaps","grows up ->",FREE//2,CYAN),
      ("free","",FREE-FREE//2,(40,40,50)),
      ("graphics - decompressed GRAPHICS.DAT records","<- grows down",MANDATORY_BYTES,VIOLET),
      ("10000 bytes of temporary heap","",GRAPHIC_MEMORY,ORANGE),
      ("permanent allocations","",PERM_TOTAL,GOLD)]
x=X0
for nm,arrow,sz,col in SEGS:
    w=BW*sz/HEAP
    d.rectangle([x,BY,x+w,BY+BH],fill=col,outline=(20,20,26),width=2)
    tw=d.textlength(nm,font=f_b)
    if tw<w-10:
        d.text((x+w/2-tw/2,BY+BH/2-18),nm,fill=(20,20,26) if col!=(40,40,50) else DIM,font=f_b)
        if arrow:
            aw=d.textlength(arrow,font=f_xs); d.text((x+w/2-aw/2,BY+BH/2+2),arrow,fill=(20,20,26),font=f_xs)
    if nm not in ("cache - native and derived bitmaps","free"):
        sw=d.textlength("{:,}".format(sz),font=f_b)
        d.text((x+w/2-sw/2,BY+BH+8),"{:,}".format(sz),fill=col,font=f_b)
    x+=w
d.text((X0,BY-24),"G641_puc_CacheMemoryBottom",fill=CYAN,font=f_xs)
tw=d.textlength("G645_puc_HeapMemoryTop",font=f_xs); d.text((X1-tw,BY-24),"G645_puc_HeapMemoryTop",fill=GOLD,font=f_xs)
# pointer callouts
gx=X0+BW*(FREE+MANDATORY_BYTES/2)/HEAP
d.line([gx,BY-8,gx,BY-30],fill=VIOLET,width=2)
d.text((gx-250,BY-46),"graphics - decompressed GRAPHICS.DAT records, growing down",fill=VIOLET,font=f_xs)
hx=X0+BW*(FREE+MANDATORY_BYTES+GRAPHIC_MEMORY/2)/HEAP
d.line([hx,BY-8,hx,BY-18],fill=ORANGE,width=2)
d.text((hx-120,BY-32),"10000 bytes of temporary heap",fill=ORANGE,font=f_xs)
t="cache + free, %s bytes here - the boundary between them moves on every allocation"%("{:,}".format(FREE))
tw=d.textlength(t,font=f_b); d.text((X0+BW*FREE/HEAP/2-tw/2,BY+BH+8),t,fill=DIM,font=f_b)
PTR=[(FREE//2,"G651_puc_CacheMemoryTop",CYAN,0),
     (FREE,"G642_puc_GraphicMemoryBottom",VIOLET,1),
     (FREE+MANDATORY_BYTES,"G649_puc_GraphicMemoryTop",VIOLET,2),
     (FREE+MANDATORY_BYTES+GRAPHIC_MEMORY,"G646_puc_AvailableHeapMemoryTop",ORANGE,3)]
for off,nm,col,row in PTR:
    px=X0+BW*off/HEAP
    d.line([px,BY+BH+30,px,BY+BH+44+row*19],fill=col,width=2)
    tw=d.textlength(nm,font=f_xs)
    d.text((min(max(px-tw/2,X0),X1-tw),BY+BH+44+row*19),nm,fill=col,font=f_xs)

d.text((64,sy+314),"Everything is allocated from the TOP downwards - F468 does AvailableHeapMemoryTop -= byteCount - so 'permanent' and 'temporary' allocations share one",fill=FG,font=f_s)
d.text((64,sy+334),"stack pointer and temporary ones are freed by simply adding the size back. The cache grows UP from the bottom of the heap; the decompressed graphics grow",fill=FG,font=f_s)
d.text((64,sy+354),"DOWN from a line 10000 bytes below whatever the permanent allocations left. Between them is the free space, and F484 recomputes the boundary every time",fill=FG,font=f_s)
d.text((64,sy+374),"the party changes map. There is no free list for the heap itself and nothing is ever returned to TOS.",fill=FG,font=f_s)
d.text((64,sy+404),"For Dungeon Master the permanent allocations come to %s bytes before the flipped wall bitmaps, which is why the LargeHeapMemory test needs a heap"%("{:,}".format(PERM_NOFLIP)),fill=GOLD,font=f_s)
d.text((64,sy+424),"of more than %s bytes - about 488 KB. A stock 512 KB ST cannot reach that after TOS, so it runs the whole game in the reduced-memory path."%("{:,}".format(PERM_NOFLIP+LARGE_HEAP_THRESHOLD)),fill=GOLD,font=f_s)

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+SH+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"One allocator, three modes",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("unsigned char* F468_ozzz_MEMORY_Allocate(long byteCount, int allocationType)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        if (byteCount & 1) byteCount++;                    /* always even */",BLUE,f_m),
 ("        if (allocationType && (G653_l_AvailableGEMMemoryByteCount >= byteCount)) {",BLUE,f_m),
 ("                G653_l_AvailableGEMMemoryByteCount -= byteCount;",BLUE,f_m),
 ("                buffer = G652_puc_AvailableGEMMemoryBottom;",BLUE,f_m),
 ("                G652_puc_AvailableGEMMemoryBottom += byteCount;",BLUE,f_m),
 ("                return buffer;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("        if (byteCount > G648_l_AvailableHeapMemoryByteCount)",BLUE,f_m),
 ("                F019_aarz_MAIN_DisplayErrorAndStop(C40_ERROR_OUT_OF_MEMORY);",BLUE,f_m),
 ("        G648_l_AvailableHeapMemoryByteCount -= byteCount;",BLUE,f_m),
 ("        return (G646_puc_AvailableHeapMemoryTop -= byteCount);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("There is no free() and there is no free list. C0_ALLOCATION_TEMPORARY_ON_TOP_OF_HEAP and",FG,f_s),
 ("C1_ALLOCATION_PERMANENT come off the same downward-growing pointer, and",FG,f_s),
 ("F469_rzzz_MEMORY_FreeAtHeapTop just adds the size back - so temporary allocations have to be released in",GOLD,f_s),
 ("exact reverse order, and every one of the twenty-odd call sites does.",GOLD,f_s),
 ("",FG,f_s),
 ("The first branch is the clever part. GEM's own working memory - the gap between os_end and gm_end read",GOLD,f_s),
 ("out of the OSHEADER and the GEM memory-usage parameter block - is dead space in a program that never",GOLD,f_s),
 ("calls the AES. Dungeon Master allocates permanent structures into it and gets a few kilobytes back that",GOLD,f_s),
 ("no other program on the machine can use.",GOLD,f_s)])
y1+=20

d.text((CA,y1),"What is permanently allocated, and how much",fill=ACC,font=f_sh); y1+=34
PL=[]
last=None
for nm,sz,wh in PERM:
    if wh!=last: PL.append(("   %s"%wh,DIM,f_m2)); last=wh
    PL.append(("      %-34s %7s"%(nm,"{:,}".format(sz)),GOLD,f_m2))
y1=box(CA,y1,CW,None,FG,PL+[
 ("      %-34s %7s"%("TOTAL","{:,}".format(PERM_TOTAL)),FG,f_m2),
 ("",FG,f_s),
 ("Computed from the real GRAPHICS.DAT header and the real DUNGEON.DAT, with the same padding rules the",FG,f_s),
 ("loader applies. The single largest item is the fifteen wall-set bitmaps at %s bytes, and the second is"%("{:,}".format(sum(WALLSET))),FG,f_s),
 ("the flipped copies of five of them - which is exactly what the LargeHeapMemory test is deciding about.",FG,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"GRAPHICS.DAT, and what a graphic is",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("   word 0            graphic count = %d"%NGFX,BLUE,f_m2),
 ("   words 1..%d      compressed byte count of each graphic"%NGFX,BLUE,f_m2),
 ("   words %d..%d   decompressed byte count of each graphic"%(NGFX+1,2*NGFX),BLUE,f_m2),
 ("   then             the %d graphic records, back to back"%NGFX,BLUE,f_m2),
 ("",FG,f_s),
 ("long F467_xxxx_MEMORY_GetGraphicOffset(graphicIndex)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        offset = 2 + (G632_ui_GraphicCount << 2);",BLUE,f_m),
 ("        for (i = 0; i < graphicIndex; i++) offset += G634_pui_GraphicCompressedByteCount[i];",BLUE,f_m),
 ("        return offset;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("No offset table - the position of a graphic is recomputed by summing every compressed size before it,",GOLD,f_s),
 ("every time. For the last graphic that is 562 additions, and the function is called once per graphic",GOLD,f_s),
 ("loaded. It saved 2252 bytes of table at the cost of a loop nobody notices on a floppy-bound game.",GOLD,f_s),
 ("",FG,f_s),
 ("   file on disk                        %s bytes"%("{:,}".format(GFXSIZE)),GOLD,f_m2),
 ("   sum of the %d compressed sizes     %s"%(NGFX,"{:,}".format(TOTAL_COMP)),GOLD,f_m2),
 ("   sum of the %d decompressed sizes   %s"%(NGFX,"{:,}".format(TOTAL_DECOMP)),GOLD,f_m2),
 ("   stored as-is (compressed == decompressed)   %d of %d"%(len(STORED),NGFX),GOLD,f_m2),
 ("   actually LZW compressed                     %d of %d"%(len(LZWED),NGFX),GOLD,f_m2),
 ("",FG,f_s),
 ("A graphic whose LZW output would have been larger than the input is simply stored raw and the loader",FG,f_s),
 ("detects that by comparing the two sizes - more than half the file. Overall compression is %.2fx."%(TOTAL_DECOMP/TOTAL_COMP),FG,f_s),
 ("",FG,f_s),
 ("The whole set decompressed is %s bytes, which does not fit in the heap of any Atari ST alongside"%("{:,}".format(TOTAL_DECOMP)),GOLD,f_s),
 ("everything else. That is the entire reason the next two boxes exist.",GOLD,f_s)])
y2+=20

d.text((CB,y2),"F484 - reloading the graphics for a map",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("F473_xxxx_MEMORY_SortValues(graphicIndices, graphicCount);      /* sort, then de-duplicate */",BLUE,f_m),
 ("totalRequired = sum over the list of (2 + decompressedByteCount), rounded even;",BLUE,f_m),
 ("if (viewport + largest mask + largest pixel source > what would be left) ERROR 44;",BLUE,f_m),
 ("release every derived bitmap in the cache;",BLUE,f_m),
 ("walk 0..562: release and forget every graphic NOT in the list;",BLUE,f_m),
 ("mark the ones already in memory by inverting their index (~i);",BLUE,f_m),
 ("F481_xxxx_CACHE_FreeMemory(...);  F482_xxxx_CACHE_Defragment();",BLUE,f_m),
 ("compact graphics memory downwards, moving survivors and fixing G636_ppuc_Graphics[];",BLUE,f_m),
 ("load the missing ones, LZW-decompressing straight into place;",BLUE,f_m),
 ("",FG,f_s),
 ("Called by F096_qzzz_DUNGEONVIEW_LoadCurrentMapGraphics whenever the party changes level. It is a",FG,f_s),
 ("mark-and-compact collector for a heap of variable-size records with no headers - each graphic is followed",FG,f_s),
 ("by a two-byte trailer holding either its own index (in use) or minus its size (free), and the compaction",GOLD,f_s),
 ("loop walks the region backwards reading those trailers.",GOLD,f_s),
 ("",FG,f_s),
 ("70 graphics are mandatory on every map (G018_ai_Graphic562_MandatoryGraphicIndices, %s bytes"%("{:,}".format(MANDATORY_BYTES)),FG,f_s),
 ("decompressed); the rest depend on the floor set, the wall set, the stairs, the ornaments, and which",FG,f_s),
 ("creatures and objects the map declares. On a small-memory machine three of them - the resurrect panel,",FG,f_s),
 ("the champion portraits and the rename panel - are skipped unless the map has no creatures at all, which",FG,f_s),
 ("is why the Hall of Champions always has them.",FG,f_s),
 ("",FG,f_s),
 ("The check that can stop the game is worth reading:",FG,f_s),
 ("   %5d  derived bitmap 0, the whole viewport, 224 x 136"%(BB(224,136)+16),GOLD,f_m2),
 ("   %5d  the largest possible mask, graphic 71, 64 x 111"%(BB(64,111)+16),GOLD,f_m2),
 ("   %5d  the largest pixel source, an explosion at D0, 48 x 31"%(BB(48,31)+16),GOLD,f_m2),
 ("   %5d  = the minimum cache that must survive loading, or ERROR 44"%CACHE_MIN,GOLD,f_m2),
 ("",FG,f_s),
 ("F133_xxxx_VIDEO_BlitBoxFilledWithMaskedBitmap needs all three at once, and it is the only place in the",FG,f_s),
 ("engine that does.",FG,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"The cache - a block is 16 bytes plus a bitmap",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   offset -4  previous block size    (long, sign = used)",BLUE,f_m2),
 ("   offset  0  M80_BLOCK_SIZE         (long, negative when the block is in use)",BLUE,f_m2),
 ("   offset  4  M81_USED_BLOCK_USAGE_COUNT      (int)",BLUE,f_m2),
 ("   offset  6  M82_USED_BLOCK_PREVIOUS_INDEX   (int)",BLUE,f_m2),
 ("   offset  8  M83_USED_BLOCK_NEXT_INDEX       (int)",BLUE,f_m2),
 ("   offset 10  M84_USED_BLOCK_BITMAP_INDEX     (int, bit 15 = derived bitmap)",BLUE,f_m2),
 ("   offset 12  M85_USED_BLOCK_BITMAP           the pixels",BLUE,f_m2),
 ("",FG,f_s),
 ("An unused block reuses offsets 4 and 8 as previous / next POINTERS instead, so the free list is doubly",FG,f_s),
 ("linked by address while the used list is doubly linked by INDEX into G655_ppuc_Blocks. The used list has",FG,f_s),
 ("to be index-based because F482_xxxx_CACHE_Defragment physically moves blocks and only has to fix one",GOLD,f_s),
 ("pointer per block instead of walking and repairing a pointer chain.",GOLD,f_s),
 ("",FG,f_s),
 ("The free list is kept sorted from LARGEST to smallest, so F483_xxxx_CACHE_GetNewBlock can reject the",FG,f_s),
 ("whole list by testing its head. A reused block is split only if at least 24 bytes would be left over -",FG,f_s),
 ("12 bytes of header, 4 of footer and 8 for the smallest bitmap the game can hold, 16 x 1 pixels.",FG,f_s),
 ("",FG,f_s),
 ("%d cache entries are possible: %d native bitmaps, one per graphic, and %d derived ones."%(NGFX+NDERIVED_ACTUAL,NGFX,NDERIVED_ACTUAL),FG,f_s)])
y3+=20

d.text((CC,y3),"Eviction by usage count",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("if (G313_ul_GameTime != G662_l_LastResetCacheUsageCountsTime)",BLUE,f_m),
 ("        F485_xxxx_CACHE_ResetUsageCounts();",BLUE,f_m),
 ("...",BLUE,f_m),
 ("VOID F481_xxxx_CACHE_FreeMemory(long byteCount) {",BLUE,f_m),
 ("        while (G656_l_AvailableCacheMemoryByteCount < byteCount) {",BLUE,f_m),
 ("                if (G658_puc_FirstUsedBlock == NULL) ERROR 43;",BLUE,f_m),
 ("                F480_AA07_CACHE_ReleaseBlock(M84_...(G658_puc_FirstUsedBlock));",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("The used list is kept sorted in increasing order of usage count, so the head is always the least used",FG,f_s),
 ("block and eviction is just 'release the head, repeat'. Every fetch through",FG,f_s),
 ("F487_xxxx_CACHE_GetBlockAndIncrementUsageCount bumps the count and bubbles the block up past anything",FG,f_s),
 ("with a lower count - an insertion sort spread across the frame.",FG,f_s),
 ("",FG,f_s),
 ("The counts are reset to zero once per TICK, not per frame, and the reset walks BACKWARDS from the most",GOLD,f_s),
 ("used block and stops at the first zero - so it only touches the blocks actually used since the last",GOLD,f_s),
 ("reset. G660_puc_FirstReferencedUsedBlock marks the boundary between 'used this tick' and 'not used this",GOLD,f_s),
 ("tick', and newly referenced blocks are spliced in there rather than at either end.",GOLD,f_s),
 ("",FG,f_s),
 ("The effect is a least-recently-used cache with a one-tick window, implemented with two linked lists and",GOLD,f_s),
 ("no timestamps.",GOLD,f_s)])
y3+=20

d.text((CC,y3),"Derived bitmaps",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   0        the viewport itself, 224 x 136, used as scratch by F133",GOLD,f_m2),
 ("   1        the thieves eye visible area, 96 x 95",GOLD,f_m2),
 ("   2, 3     damage-to-creature, scaled to 64 x 37 and 48 x 37",GOLD,f_m2),
 ("   4-67     64 wall ornaments: 4 per ornament, D3 at 16/32 and D2 at 20/32",GOLD,f_m2),
 ("   68-101   34 door ornaments, 2 scales each",GOLD,f_m2),
 ("   102, 103 the door button at two scales",GOLD,f_m2),
 ("   104-281  178 object bitmaps at two scales",GOLD,f_m2),
 ("   282-437  156 projectile bitmaps, one per entry in G215_ProjectileScales",GOLD,f_m2),
 ("   438-494  explosions: 14 scales x 3 kinds, plus 15 for smoke",GOLD,f_m2),
 ("   495-711  217 creature bitmaps",GOLD,f_m2),
 ("   712-729  unused",DIM,f_m2),
 ("",FG,f_s),
 ("A derived bitmap is a SCALED copy of a native one, produced once by",FG,f_s),
 ("F129_szzz_VIDEO_BlitShrinkWithPaletteChanges and then cached like anything else. The renderer asks",FG,f_s),
 ("F491_xzzz_CACHE_IsDerivedBitmapInCache first: if the answer is TRUE the scaled bitmap is already there,",FG,f_s),
 ("and if it is FALSE the call has already allocated the block to draw into.",FG,f_s),
 ("",FG,f_s),
 ("Their sizes are not fixed either - G639_pi_DerivedBitmapByteCount is filled in by the dungeon view when",FG,f_s),
 ("a map is loaded, from the coordinate sets of whatever ornaments that map actually declares.",FG,f_s)])
y3+=20

d.text((CC,y3),"Three ways to run out",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   C40_ERROR_OUT_OF_MEMORY                             F468, the heap is exhausted",RED,f_m2),
 ("   C43_ERROR_NOT_ENOUGH_MEMORY_TO_ALLOCATE_BLOCK       F481, nothing left to evict",RED,f_m2),
 ("   C44_ERROR_NOT_ENOUGH_CACHE_MEMORY_AFTER_LOADING     F484, the %d-byte floor"%CACHE_MIN,RED,f_m2),
 ("",FG,f_s),
 ("All three call F019_aarz_MAIN_DisplayErrorAndStop, which prints SYSTEM ERROR nn and hangs. There is no",FG,f_s),
 ("recovery path anywhere in the memory manager.",FG,f_s),
 ("",FG,f_s),
 ("BUG0_00 in F484: the amount of cache that will be left after loading is written to",DIM,f_s),
 ("G348_pl_Bitmap_LogicalScreenBase[8000] - the first long past the end of video memory - and never read",DIM,f_s),
 ("again. It looks like a debugging probe that survived into the shipped game.",DIM,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: MEMORY.C F467-F494, MEMINIT.C F448, START.C F460 / F461, DUNVIEW.C F096, DEFS.H the block macros M79-M90 and the derived bitmap constants.  "
                "Data: the GRAPHICS.DAT header (563 graphics, compressed and decompressed sizes), graphic 562 G018 (the 70 mandatory graphics) and DUNGEON.DAT.  "
                "The permanent allocation budget is computed from the real files using the same padding rules the loader applies.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("memory_manager.png")
print("memory_manager.png", im.size)
