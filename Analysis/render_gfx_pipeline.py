import sys, os, struct, math
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
pal=palettes_from_item562(items,st,un)[0]
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240)
f_t=F(32,True); f_h=F(18,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(2320,1560),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - how a graphic gets out of GRAPHICS.DAT",fill=FG,font=f_t)
d.text((40,68),"Three stages, none of them a standard image format: an LZW layer, a run-length layer inside it, and a paint-command stream that writes straight into "
               "Atari ST interleaved bitplanes. 1 690 304 pixels come out of a 271 918-byte file.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=46+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+42
    for t,c,f in lines: d.text((x+15,yy),t,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
def arrow(x1,y1,x2,y2,col=BLUE):
    d.line([x1,y1,x2,y2],fill=col,width=3)
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    d.polygon([(x2,y2),(x2-ux*13-uy*7,y2-uy*13+ux*7),(x2-ux*13+uy*7,y2-uy*13-ux*7)],fill=col)
W=740; X1,X2=40,820
y=118
y=box(X1,y,W,"0.  the container",GOLD,[
 ("  u16   GraphicCount                       563",BLUE,f_m),
 ("  u16   CompressedByteCount[563]",BLUE,f_m),
 ("  u16   DecompressedByteCount[563]",BLUE,f_m),
 ("  ...   the 563 payloads, back to back",BLUE,f_m),
 ("",DIM,f_s),
 ("Header 2254 bytes. No offset table: F467_MEMORY_GetGraphicOffset",FG,f_s),
 ("sums the compressed sizes to find item n.",FG,f_s),
 ("",DIM,f_s),
 ("285 of the 563 items have CompressedByteCount ==",GREEN,f_s),
 ("DecompressedByteCount - LZW made them no smaller, so they",GREEN,f_s),
 ("are stored raw and the decompressor is skipped.",GREEN,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"1.  LZW      F497_LZW_Decompress",VIOLET,[
 ("Variable width, 9 to 12 bits, LSB first, dictionary to 4096.",FG,f_s),
 ("Code 256 flushes the dictionary and resets the width to 9.",FG,f_s),
 ("",DIM,f_s),
 ("The reader is the awkward part: it refills by reading",FG,f_s),
 ("codeBitCount BYTES at a time - eight codes per buffer - and",FG,f_s),
 ("counts usable bits as (take << 3) - (codeBitCount - 1).",FG,f_s),
 ("",DIM,f_s),
 ("  269 664 stored bytes  ->  309 981 characters",GOLD,f_m)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"2.  a run-length stage inside it   F496",VIOLET,[
 ("Every character the LZW emits passes through:",FG,f_s),
 ("",DIM,f_s),
 ("  0x90         escape - the next byte is a count N",BLUE,f_m),
 ("  N != 0       repeat the previous character N-1 more times",BLUE,f_m),
 ("  N == 0       emit one literal 0x90",BLUE,f_m),
 ("",DIM,f_s),
 ("  309 981 characters  ->  311 781 bytes",GOLD,f_m),
 ("",DIM,f_s),
 ("A factor of 1.006. On Dungeon Master's data this stage saves",RED,f_s),
 ("1800 bytes out of 311 781 - it is very nearly dead weight,",RED,f_s),
 ("because the LZW above it has already taken the runs.",RED,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"3.  the paint commands   F466_EXPAND_GraphicToBitmap",VIOLET,[
 ("  u16 width, u16 height, then a command stream that paints",FG,f_m),
 ("  into 4 interleaved bitplanes, 16 pixels per 8-byte unit.",FG,f_m),
 ("",DIM,f_s),
 ("  bit 7 clear   hi = b>>4",BLUE,f_m),
 ("      hi == 0     one pixel of colour b & 0x0F",FG,f_m),
 ("      hi != 0     fill hi+1 pixels with colour b & 0x0F",FG,f_m),
 ("",DIM,f_s),
 ("  bit 7 set     param = b & 0x0F, then a count byte",BLUE,f_m),
 ("                (a second count byte if bit 6 is set), +1",BLUE,f_m),
 ("      bit 4 clear          fill count pixels with param",FG,f_m),
 ("      bit 4 + bit 5 set    copy count pixels from the row",FG,f_m),
 ("                           above, then one pixel of param",FG,f_m),
 ("      bit 4 set only       count literal pixels, two per",FG,f_m),
 ("                           following byte",FG,f_m),
 ("",DIM,f_s),
 ("1 690 304 pixels from 276 149 command bytes: 6.12 px/byte.",GREEN,f_s),
 ("Best is graphic 239, 32x111 out of 3 bytes; worst is graphic",GREEN,f_s),
 ("435, 16x15 out of 100.",GREEN,f_s)])
# right column
y2=118
y2=box(X2,y2,W,"Worked example: graphic 396, the floor torch",ACC,[
 ("  stored 71 bytes  ->  LZW+RLE 71  ->  64 x 7 = 448 pixels",GOLD,f_m),
 ("  (this one is one of the 285 stored raw)",DIM,f_m),
 ("",DIM,f_s),
 ("  8A 33   fill 52 px with colour 10      <- transparent",BLUE,f_m),
 ("  20      fill 3 px with colour 0",BLUE,f_m),
 ("  3C      fill 4 px with colour 12",BLUE,f_m),
 ("  00      1 px of colour 0",BLUE,f_m),
 ("  8A 2E   fill 47 px with colour 10",BLUE,f_m),
 ("  23      fill 3 px with colour 3",BLUE,f_m),
 ("  0C      1 px of colour 12",BLUE,f_m),
 ("  10      fill 2 px with colour 0",BLUE,f_m),
 ("  3C      fill 4 px with colour 12",BLUE,f_m),
 ("  11      fill 2 px with colour 1",BLUE,f_m),
 ("  ...",DIM,f_m),
 ("",DIM,f_s),
 ("67 command bytes for 448 pixels. Colour 10 is C10_COLOR_FLESH,",FG,f_s),
 ("the transparency key the dungeon-view blits skip.",FG,f_s)])
# draw the torch, big
i=396
g=bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
w,h,stride,px,_=expand(g)
S=10
tor=Image.new('RGB',(w,h))
p=tor.load()
for yy in range(h):
    for xx in range(w): p[xx,yy]=st_to_rgb(pal[px[yy*stride+xx]])
tor=tor.resize((w*S,h*S),Image.NEAREST)
im.paste(tor,(X2+15,y2+16))
d.text((X2+15,y2+16+h*S+8),"graphic 396 at 10x - 64 x 7 pixels, 4 bitplanes, 16 colours",fill=DIM,font=f_l)
y2=y2+16+h*S+34
y2=box(X2,y2,W,"What the numbers come to",GOLD,[
 ("  file on disk                        271 918 bytes",BLUE,f_m),
 ("  container header                      2 254",BLUE,f_m),
 ("  payloads, compressed                269 664",BLUE,f_m),
 ("  after LZW                           309 981",BLUE,f_m),
 ("  after the 0x90 run-length stage     311 781",BLUE,f_m),
 ("  pixels painted (artwork items)    1 690 304",GREEN,f_m),
 ("",DIM,f_s),
 ("  6.22 pixels per byte of file, end to end.",GREEN,f_s),
 ("",DIM,f_s),
 ("The heavy lifting is the paint stream, not the LZW: the",FG,f_s),
 ("entropy coder only manages 1.16x on data that is already",FG,f_s),
 ("run-length painted.",FG,f_s)])
y2+=22
y2=box(X2,y2,W,"What is in the 563 items",GOLD,[
 ("    0 - 532   artwork",FG,f_m),
 ("  533 - 555   sound samples (minus 538 and 548)",FG,f_m),
 ("  556 - 562   data tables: object names, the interface font,",FG,f_m),
 ("              the 5-bit text escape tables, creature and",FG,f_m),
 ("              object info, action sets, spells, sounds,",FG,f_m),
 ("              palettes, slot boxes",FG,f_m),
 ("",DIM,f_s),
 ("   21, 538, 548   68000 machine code - the copy protection",RED,f_m),
 ("",DIM,f_s),
 ("Five of the data items begin with bytes that happen to parse",FG,f_s),
 ("as a plausible width and height, so the expander 'succeeds'",FG,f_s),
 ("on them and paints noise. They have to be excluded by index.",FG,f_s)])
import numpy as np
a=np.array(im); bg=np.array(BG)
r=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=1))[0]
c=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=0))[0]
im.crop((0,0,int(c.max())+40,int(r.max())+30)).save("graphics_pipeline.png")
print("ok",Image.open("graphics_pipeline.png").size)
