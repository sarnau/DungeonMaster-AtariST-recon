import sys, os, struct, collections
exec(open("gfxdec_data.py").read())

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
CMDCOLOUR=[PINK,GOLD,ORANGE,RED,CYAN,BLUE,GREEN,VIOLET]

IMW,IMH=3400,3200
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - from a byte in GRAPHICS.DAT to a pixel on screen",fill=FG,font=f_t)
d.text((40,72),"Four stages: LZW, a run-length escape, a bitmap command language with a vertical predictor, and eight hand-written blitters.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip
sy=112; SH=616
d.rounded_rectangle([40,sy,3360,sy+SH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"Graphic 1, the title screen, all the way through - and the same image coloured by which command drew each pixel",fill=ACC,font=f_h)

D=DEMO; S=2
titimg=Image.new('RGB',(D['w'],D['h']))
titimg.putdata([TITLEPAL[D['px'][r][c]] for r in range(D['h']) for c in range(D['w'])])
cmdimg=Image.new('RGB',(D['w'],D['h']))
cmdimg.putdata([CMDCOLOUR[D['trace'][r][c]] if D['trace'][r][c]>=0 else (30,30,36)
                for r in range(D['h']) for c in range(D['w'])])
im.paste(titimg.resize((D['w']*S,D['h']*S),Image.NEAREST),(64,sy+58))
im.paste(cmdimg.resize((D['w']*S,D['h']*S),Image.NEAREST),(64+D['w']*S+40,sy+58))
d.text((64,sy+58+D['h']*S+8),"the bitmap F466 produces, in the palette F437 builds",fill=DIM,font=f_b)
d.text((64+D['w']*S+40,sy+58+D['h']*S+8),"every pixel coloured by the command that drew it",fill=DIM,font=f_b)
lx0=64+D['w']*S+40; lx=lx0; row=0
for k in range(8):
    if not D['cmds'][k]: continue
    t="%s  %d"%(CMDNAME[k],D['cmds'][k])
    w_=int(d.textlength(t,font=f_xs))+50
    if lx+w_>lx0+660: lx=lx0; row+=1
    yy_=sy+58+D['h']*S+30+row*19
    d.rectangle([lx,yy_,lx+13,yy_+11],fill=CMDCOLOUR[k])
    d.text((lx+18,yy_-2),t,fill=DIM,font=f_xs)
    lx+=w_

# the pipeline
PX=64+2*(D['w']*S)+96
STAGES=[("GRAPHICS.DAT",D['file'],"bytes on disk",PINK),
        ("F497 LZW_Decompress",D['lzw'],"bytes of command stream",GOLD),
        ("F466 EXPAND_GraphicToBitmap",D['bitmap'],"bytes of 4-plane bitmap",CYAN),
        ("F132 / F129 VIDEO blit",64000,"pixels on screen",GREEN)]
yy=sy+64
for i,(nm,n,unit,col) in enumerate(STAGES):
    d.rounded_rectangle([PX,yy,PX+560,yy+72],8,fill=(26,26,32),outline=col,width=2)
    d.text((PX+16,yy+10),nm,fill=col,font=f_b)
    d.text((PX+16,yy+32),"{:,}".format(n),fill=FG,font=F(24,True))
    d.text((PX+140,yy+40),unit,fill=DIM,font=f_s)
    if i<3:
        d.text((PX+270,yy+76),"v",fill=DIM,font=f_n)
    yy+=104
d.text((PX,yy+4),"3,232 bytes become 64,000 pixels - a ratio of 9.9 to 1, and every stage of it",fill=GOLD,font=f_s)
d.text((PX,yy+24),"runs on an 8 MHz 68000 while the floppy drive is still spinning.",fill=GOLD,font=f_s)
d.text((PX,yy+56),"Across the whole file: %s bytes of GRAPHICS.DAT, %s bytes of command"%("{:,}".format(GFXSIZE),"{:,}".format(TOTAL_DECOMP)),fill=FG,font=f_s)
d.text((PX,yy+76),"stream, %s bytes of bitmap. %s of the %d graphics are bitmaps; the rest are"%("{:,}".format(EXPANDED_BYTES),EXPANDABLE,NGFX),fill=FG,font=f_s)
d.text((PX,yy+96),"raw data blocks like the global-variable tables 556 to 562.",fill=FG,font=f_s)

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+SH+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"Stage 1 - LZW, straight out of 1984",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("G664_i_LZW_CodeBitCount = 9;",BLUE,f_m),
 ("G665_i_LZW_CurrentMaximumCode = (1 << 9) - 1;",BLUE,f_m),
 ("G668_i_LZW_DictionaryNextAvailableCode = 257;",BLUE,f_m),
 ("for (code = 255; code >= 0; code--) { prefixCode[code] = 0; appendCharacter[code] = code; }",BLUE,f_m),
 ("",FG,f_s),
 ("This is Terry Welch's algorithm as it appeared in the Unix compress utility: variable-width codes growing",FG,f_s),
 ("from 9 to 12 bits, a dictionary of 4096 entries stored as a prefix code plus one append character, and",FG,f_s),
 ("code 256 reserved to flush the dictionary and drop back to 9 bits.",FG,f_s),
 ("",FG,f_s),
 ("Two details are unusual. Codes are packed LEAST significant bit first, and the reader refills its buffer",GOLD,f_s),
 ("by reading exactly codeBitCount BYTES at a time - nine bytes for nine-bit codes, ten for ten-bit - which",GOLD,f_s),
 ("is precisely eight codes, so a code never straddles a refill:",GOLD,f_s),
 ("",FG,f_s),
 ("if (*inputByteCount > G664_i_LZW_CodeBitCount) bitCount = G664_i_LZW_CodeBitCount;",BLUE,f_m2),
 ("else                                           bitCount = *inputByteCount;",BLUE,f_m2),
 ("Fread(handle, bitCount, G667_ac_LZW_InputBuffer);",BLUE,f_m2),
 ("G673_i_LZW_InputBufferBitCount = (bitCount << 3) - (G664_i_LZW_CodeBitCount - 1);",BLUE,f_m2),
 ("",FG,f_s),
 ("and the input buffer is twelve bytes long, because twelve is the largest code width.",FG,f_s),
 ("",FG,f_s),
 ("It reads from the FILE HANDLE, not from memory. Decompression is interleaved with the floppy read, which",GOLD,f_s),
 ("is why F484 opens GRAPHICS.DAT once and seeks to each graphic in turn rather than loading a block.",GOLD,f_s),
 ("",FG,f_s),
 ("The dictionary buffer is the viewport bitmap, borrowed:",FG,f_s),
 ("",FG,f_s),
 ("F497_pzzz_LZW_Decompress(handle, byteCount, output, G296_puc_Bitmap_Viewport, temporaryBuffer)",BLUE,f_m2),
 ("        prefixCode      = dictionary;                       /* 5003 ints  = 10006 bytes */",BLUE,f_m2),
 ("        appendCharacter = dictionary + 5003 * sizeof(int);  /* 5003 chars =  5226 bytes */",BLUE,f_m2),
 ("",FG,f_s),
 ("10006 + 5226 = 15232, which is exactly M75_BITMAP_BYTE_COUNT(224, 136) - the dungeon view. Loading",GOLD,f_s),
 ("graphics destroys whatever was on screen, and G297_B_DrawFloorAndCeilingRequested is set to say so.",GOLD,f_s),
 ("5003 is a prime about 22 % above 4096: a hash table size the COMPRESSOR needed, kept in the decompressor",FG,f_s),
 ("that has no use for it.",FG,f_s),
 ("",FG,f_s),
 ("   %d of the %d graphics are LZW compressed; the other %d are stored raw because the compressed"%(len(LZWED) if 'LZWED' in dir() else RLE_N,NGFX,NGFX-RLE_N),GOLD,f_m2),
 ("   form came out larger, and the loader detects that by comparing the two sizes in the header.",GOLD,f_m2)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"Stage 2 - one escape byte",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("VOID F496_xxxx_LZW_OutputCharacter(unsigned char character, char** output)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        switch (G663_B_LZW_RepetitionEnabled) {",BLUE,f_m),
 ("                case FALSE:",BLUE,f_m),
 ("                        if (character == 0x90) G663_B_LZW_RepetitionEnabled = TRUE;",BLUE,f_m),
 ("                        else *out++ = G674_i_LZW_CharacterToRepeat = character;",BLUE,f_m),
 ("                        return;",BLUE,f_m),
 ("                case TRUE:",BLUE,f_m),
 ("                        if (character) while (--character) *out++ = G674_i_LZW_CharacterToRepeat;",BLUE,f_m),
 ("                        else *out++ = 0x90;              /* 0x90 0x00 is a literal 0x90 */",BLUE,f_m),
 ("                        G663_B_LZW_RepetitionEnabled = FALSE;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Every byte LZW produces passes through this. It is a second, byte-level run-length stage: 0x90 followed",FG,f_s),
 ("by N repeats the previous byte N-1 more times, and 0x90 0x00 escapes a literal 0x90. It comes from the",FG,f_s),
 ("same lineage as the LZW - a PackBits-style pre-pass that the compressor applied before compressing.",FG,f_s),
 ("",FG,f_s),
 ("   %d of the %d LZW-compressed graphics contain at least one escape"%(RLE_WITH,RLE_N),GOLD,f_m2),
 ("   %s bytes out of LZW become %s bytes after the escape stage - a gain of %.1f %%"%("{:,}".format(RLE_PRE),"{:,}".format(RLE_POST),100*(RLE_POST/RLE_PRE-1)),GOLD,f_m2),
 ("",FG,f_s),
 ("One per cent. It earns almost nothing on this data - but leave it out and the decoded lengths are wrong,",GOLD,f_s),
 ("which is exactly how it was found: graphic 562, the block of engine globals, came out 115 bytes short and",GOLD,f_s),
 ("every palette in the game was one byte out of alignment.",GOLD,f_s)])
y2+=20

d.text((CB,y2),"Stage 3 - the bitmap command language",fill=ACC,font=f_sh); y2+=34
CT=[]
for k in (0,1,2,3,4,5,6,7):
    if not CMD_TALLY[k]: continue
    CT.append(("   %-20s %8s  %5.1f %%   %10s  %5.1f %%"%(CMDNAME[k],"{:,}".format(CMD_TALLY[k]),
        100*CMD_TALLY[k]/TOTAL_CMDS,"{:,}".format(PX_TALLY[k]),100*PX_TALLY[k]/TOTAL_PX),CMDCOLOUR[k],f_m2))
y2=box(CB,y2,CW,None,FG,[
 ("The graphic record is a width word, a height word, and then a stream of commands. Bit 7 says whether the",FG,f_s),
 ("command is one byte or carries a count; bit 6 makes that count sixteen bits; bit 4 chooses a solid run or",FG,f_s),
 ("one of the other two forms; bit 5 then picks between them.",FG,f_s),
 ("",FG,f_s),
 ("   0Cxxxxxx  0x0C          one pixel of colour C",GOLD,f_m2),
 ("   1Cxxxxxx  0xNC          run of N+1 pixels of colour C, N = 1..7",GOLD,f_m2),
 ("   8C nn                   run of nn+1 pixels of colour C",GOLD,f_m2),
 ("   CC nn nn                run of nnnn+1 pixels of colour C",GOLD,f_m2),
 ("   9x nn                   nn+1 literal 4-bit pixels, two per following byte",GOLD,f_m2),
 ("   Dx nn nn                the same, with a 16-bit count",GOLD,f_m2),
 ("   Bx nn                   copy nn+1 pixels FROM THE ROW ABOVE, then one pixel of colour x",GOLD,f_m2),
 ("   Fx nn nn                the same, with a 16-bit count",GOLD,f_m2),
 ("",FG,f_s),
 ("Two things are worth stopping on. When a literal run has an ODD length the first pixel is carried in the",FG,f_s),
 ("low nibble of the command byte itself, so no nibble is ever wasted. And the copy-above command ends by",GOLD,f_s),
 ("drawing one extra literal pixel - not by design but because the assembly loop falls through into the",GOLD,f_s),
 ("single-pixel routine at T466_012. Miss that and every image after the first copy command is sheared.",GOLD,f_s),
 ("",FG,f_s),
 ("Across all %d bitmaps in GRAPHICS.DAT: %s commands producing %s pixels, %.1f pixels each."%(EXPANDABLE,"{:,}".format(TOTAL_CMDS),"{:,}".format(TOTAL_PX),TOTAL_PX/TOTAL_CMDS),FG,f_s),
 ("",FG,f_s),
 ("   command                 count      of all      pixels      of all",DIM,f_m2)]+CT+[
 ("",FG,f_s),
 ("A THIRD of every pixel in the game is copied from the row above it. That single command turns the format",GOLD,f_s),
 ("from a run-length encoder into a two-dimensional one, and it is what makes the textured stone walls -",GOLD,f_s),
 ("which have almost no horizontal runs - compress at all.",GOLD,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"What a bitmap is",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("#define M75_BITMAP_BYTE_COUNT(width, height) (((width) / 2) * (height))",BLUE,f_m),
 ("#define M76_BITMAP_UNIT_COUNT(width, height) (((width) / 16) * (height))",BLUE,f_m),
 ("",FG,f_s),
 ("Sixteen pixels are one UNIT: four 16-bit planes, eight bytes, laid out plane 0, 1, 2, 3 - the Atari ST's",FG,f_s),
 ("native low-resolution format, so a bitmap can be moved to the screen with movem.l and nothing else.",FG,f_s),
 ("F466 rounds every width up to a multiple of sixteen before it starts, which is why a 96-pixel-wide",FG,f_s),
 ("bitmap and a 100-pixel-wide one both occupy 48 bytes a row... and why nothing in the game is 100 wide.",FG,f_s),
 ("",FG,f_s),
 ("The expander keeps a table of sixteen ready-made units, one per colour, so a solid run is an AND with a",FG,f_s),
 ("mask and an OR into place - four longs, whatever the colour:",FG,f_s),
 ("",FG,f_s),
 ("V466_3_BitmapUnits:",BLUE,f_m2),
 ("        dc.w    0x0000,0x0000,0x0000,0x0000     /* colour 0  */",BLUE,f_m2),
 ("        dc.w    0xFFFF,0x0000,0x0000,0x0000     /* colour 1  */",BLUE,f_m2),
 ("        ...",BLUE,f_m2),
 ("        dc.w    0xFFFF,0xFFFF,0xFFFF,0xFFFF     /* colour 15 */",BLUE,f_m2),
 ("",FG,f_s),
 ("and a single pixel is written by a sixteen-way jump table, one branch per colour, that ORs the bit into",FG,f_s),
 ("only the planes that need it - between one and four or.w instructions instead of always four.",FG,f_s)])
y3+=20

d.text((CC,y3),"Stage 4 - the eight blitters",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   F129  BlitShrinkWithPaletteChanges   scale down, remap colours",GOLD,f_m2),
 ("   F130  FlipHorizontal                 mirror in place",GOLD,f_m2),
 ("   F131  FlipVertical                   mirror in place",GOLD,f_m2),
 ("   F132  Blit                           the workhorse, with a transparent colour",GOLD,f_m2),
 ("   F133  BlitBoxFilledWithMaskedBitmap  fill a box from a tiled source through a mask",GOLD,f_m2),
 ("   F134  FillBitmap                     one colour, by unit",GOLD,f_m2),
 ("   F135  FillBox                        one colour, by box, optionally shaded",GOLD,f_m2),
 ("   F136  ShadeScreenBox                 F135 with MASK0x8000_SHADE",GOLD,f_m2),
 ("",FG,f_s),
 ("F129 is the one that matters most, because every derived bitmap in the cache comes out of it. It is a",FG,f_s),
 ("nearest-neighbour scaler in 16.16 fixed point:",FG,f_s),
 ("",FG,f_s),
 ("ratio = (65536 * sourceWidth) / destinationWidth;",BLUE,f_m2),
 ("start = (ratio >> 1) + 32767;          /* half a step in, so it samples pixel centres */",BLUE,f_m2),
 ("",FG,f_s),
 ("with the same computation for height, and a palette-change table applied to every pixel on the way",FG,f_s),
 ("through - which is how a wall ornament at D3 is both smaller AND darker than the same ornament at D2,",GOLD,f_s),
 ("from one source bitmap and two entries in graphic 558.",GOLD,f_s),
 ("",FG,f_s),
 ("F136 is the cheapest trick in the game. MASK0x8000_SHADE makes F135 write only every other pixel column,",FG,f_s),
 ("so a box drawn over the interface half-dims it in one pass with no blending and no second palette - that",GOLD,f_s),
 ("is what greys out the spell area and the action area while the game is frozen.",GOLD,f_s)])
y3+=20

d.text((CC,y3),"Where each stage is called from",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("F484_gzzz_MEMORY_LoadGraphics          /* a map change: sort, free, compact, then... */",BLUE,f_m),
 ("        F497_pzzz_LZW_Decompress(handle, ..., graphicAddress, viewport, temporary)",BLUE,f_m),
 ("           or F474_xxxx_MEMORY_LoadGraphic  /* a plain Fread if it is stored raw */",BLUE,f_m),
 ("",BLUE,f_m),
 ("F489_ayzz_MEMORY_GetNativeBitmapOrGraphic   /* first time a graphic is drawn */",BLUE,f_m),
 ("        block = F483_xxxx_CACHE_GetNewBlock(16 + byteWidth * height);",BLUE,f_m),
 ("        F466_rzzz_EXPAND_GraphicToBitmap(graphic, block + 12, 0, 0);",BLUE,f_m),
 ("",BLUE,f_m),
 ("F491_xzzz_CACHE_IsDerivedBitmapInCache      /* first time it is drawn at a scale */",BLUE,f_m),
 ("        F129_szzz_VIDEO_BlitShrinkWithPaletteChanges(native, derived, ...)",BLUE,f_m),
 ("        F493_hzzz_CACHE_AddDerivedBitmap(index)",BLUE,f_m),
 ("",FG,f_s),
 ("So the three stages happen at three different times: LZW when the party changes level, the expand the",FG,f_s),
 ("first time a graphic is actually drawn, and the shrink the first time it is drawn at a given distance.",FG,f_s),
 ("Each result is cached, and each cache is a different one.",GOLD,f_s),
 ("",FG,f_s),
 ("F490_lzzz_MEMORY_LoadDecompressAndExpandGraphic does all of it in one go for the handful of graphics",DIM,f_s),
 ("that are loaded once and never cached - the title, the entrance, the credits, and the blocks of engine",DIM,f_s),
 ("globals 556 to 562, which are loaded with MASK0x8000_NOT_EXPANDED straight over the variables.",DIM,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: LZW.C F495 / F496 / F497, EXPAND.C F466, VIDEO.C F129-F136, MEMORY.C F474 / F484 / F489 / F490 / F491, DEFS.H M75 / M76 / M88 / M90.  "
                "Data: every one of the %d graphics in GRAPHICS.DAT, decoded with a reimplementation of F466 that records the command class of each pixel and agrees with the validated decoder on all %d bitmaps."%(NGFX,EXPANDABLE),fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("graphics_decoder.png")
print("graphics_decoder.png", im.size)
