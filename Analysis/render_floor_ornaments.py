import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PALS=palettes_from_item562(items,st,un)
PAL=[st_to_rgb(c) for c in PALS[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return w,h,[[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=raw(558)
INCR=list(G558[3212:3221])                 # G191, anchored by content
CSI =list(G558[3136:3145])                 # G195, anchored by content
def cset(s,v):
    o=2248+(s*9+v)*6; return list(G558[o:o+6])
VF=["D3L","D3C","D3R","D2L","D2C","D2R","D1L","D1C","D1R"]
d0=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
MAPFO=[]
for mi in range(d0.mapCount):
    m=d0.maps[mi]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',m)
    lvl=A&0x3F; W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1
    wo=Bf&0xF; fo=(Bf>>8)&0xF; rfo=(Bf>>12)&0xF; ct=(Cf>>4)&0xF
    meta=d0.rawMapOff+rawo+W*H+ct+wo
    MAPFO.append((lvl,fo,rfo,list(d0.d[meta:meta+fo])))

def toimg(g,scale=1,transp=10):
    h=len(g); w=len(g[0])
    im=Image.new('RGB',(w,h))
    im.putdata([(46,46,56) if g[y][x]==transp else PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im
def flip(g): return [r[::-1] for r in g]

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(3000,2200),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the floor ornaments",fill=FG,font=f_t)
d.text((40,68),"Nine of them, plus footprints. Six bitmaps each - left, centre and right at three distances, with left and right sharing one and the right flipped.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"All ten, at true size",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"Each row is one ornament's six bitmaps, in the order the increment table selects them.",fill=DIM,font=f_s); Y+=24
S=2
ROWS=[(15,241,1)]+[(n,247+n*6,CSI[n]) for n in range(9)]
for orn,base,cs in ROWS:
    hh=0; gx=X+130
    d.text((X,Y+14),"orn %2d"%orn,fill=GOLD if orn==15 else FG,font=f_h)
    d.text((X,Y+36),"g%d-%d"%(base,base+5),fill=DIM,font=f_l)
    d.text((X,Y+52),"set %d"%cs,fill=DIM,font=f_l)
    for k in range(6):
        _,_,g2=grid(base+k)
        im.paste(toimg(g2,S),(gx,Y))
        d.rectangle([gx,Y,gx+len(g2[0])*S-1,Y+len(g2)*S-1],outline=(90,90,106),width=1)
        d.text((gx,Y+len(g2)*S+3),"+%d  %dx%d"%(k,len(g2[0]),len(g2)),fill=DIM,font=F(10))
        hh=max(hh,len(g2)*S); gx+=len(g2[0])*S+16
    Y+=hh+26
Y+=8
Y=box(X,Y,1400,"Six bitmaps, nine positions",VIOLET,[
 ("  G191_auc_Graphic558_FloorOrnamentNativeBitmapIndexIncrements = %s"%str(INCR),BLUE,f_m),
 ("        D3L D3C D3R D2L D2C D2R D1L D1C D1R",DIM,f_m),
 ("",DIM,f_s),
 ("Left and right at the same distance share a bitmap - +0 for both D3L and D3R, +2 for D2L and D2R, +4 for",FG,f_s),
 ("D1L and D1R - and the right-hand one is drawn through F099_..._CopyBitmapAndFlipHorizontal. The centre",FG,f_s),
 ("positions get their own wider bitmaps at +1, +3 and +5. Six bitmaps cover nine floor positions.",FG,f_s),
 ("",DIM,f_s),
 ("  nativeBitmapIndex = C247_GRAPHIC_FIRST_FLOOR_ORNAMENT + ornamentIndex * 6",BLUE,f_m),
 ("",DIM,f_s),
 ("Unlike wall ornaments, nothing is shrunk at run time: all six sizes are drawn by hand and stored.",FG,f_s)])
LEFTB=Y

X2=1500; Y=118
d.text((X2,Y),"Two coordinate sets, and one for footprints",fill=ACC,font=f_sh); Y+=34
for s,lab in ((0,"set 0 - seven ornaments"),(2,"set 2 - ornaments 4 and 7"),(1,"set 1 - footprints only")):
    d.text((X2,Y),lab,fill=ACC,font=f_h); Y+=24
    d.text((X2,Y),"        X1  X2   Y1  Y2  bw  h",fill=DIM,font=f_m); Y+=18
    for v in range(9):
        b=cset(s,v)
        d.text((X2,Y),"   %-4s %3d %3d  %3d %3d %3d %3d"%(VF[v],b[0],b[1],b[2],b[3],b[4],b[5]),fill=BLUE,font=f_m); Y+=17
    Y+=12
Y=box(X2,Y,760,None,FG,[
 ("Seven of the nine ornaments use set 0; ornaments 4 and 7 - the",FG,f_s),
 ("small ones - use set 2. Footprints are not in the map's list at",FG,f_s),
 ("all: START.C wires them into slot 15 by hand, with graphic 241",FG,f_s),
 ("and coordinate set 1, the widest of the three.",FG,f_s),
 ("",DIM,f_s),
 ("  G102[15][NATIVE_BITMAP_INDEX] = C241_GRAPHIC_FLOOR_ORNAMENT_15_FOOTPRINTS;",BLUE,f_m),
 ("  G102[15][COORDINATE_SET]      = 1;",BLUE,f_m),
 ("",DIM,f_s),
 ("Graphics 241 to 246 sit immediately before C247_GRAPHIC_FIRST_",FG,f_s),
 ("FLOOR_ORNAMENT, so the footprints are index -1 of the series -",FG,f_s),
 ("six bitmaps in exactly the same shape as a real ornament, just",FG,f_s),
 ("not reachable through a map's list.",FG,f_s)])
Y+=16
Y=box(X2,Y,760,"Footprints ride on another ornament",GOLD,[
 ("  if (ordinal & MASK0x8000_FOOTPRINTS) {",BLUE,f_m),
 ("      if (!(ordinal &= ~MASK0x8000_FOOTPRINTS)) goto drawFootprints;",BLUE,f_m),
 ("  }",BLUE,f_m),
 ("  ... draw the real ornament ...",BLUE,f_m),
 ("  if (drawFootprints) DrawFloorOrnament(ORDINAL(15), viewFloorIndex);",BLUE,f_m),
 ("",DIM,f_s),
 ("Bit 15 of the ordinal is a footprints flag rather than an index.",FG,f_s),
 ("A square can therefore carry an ornament and footprints at once,",FG,f_s),
 ("and F108 recurses into itself to draw the second one. If the low",FG,f_s),
 ("bits are zero it is footprints alone.",FG,f_s),
 ("",DIM,f_s),
 ("Footprints are also the only ornament that gets flipped in the",FG,f_s),
 ("centre positions, when G076_B_UseFlippedWallAndFootprintsBitmaps",FG,f_s),
 ("is set - everything else is only flipped on the right.",FG,f_s)])
Y+=16
Y=box(X2,Y,760,"Where they are allowed",GREEN,[
 ("A floor ornament may be used in a sensor on a Pit, an open Fake",FG,f_s),
 ("Wall, a Corridor or a Teleporter square. RandomFloorOrnamentCount",FG,f_s),
 ("more are scattered by the engine on Corridor and open Fake Wall",FG,f_s),
 ("squares.",FG,f_s),
 ("",DIM,f_s),
 ("  level  named  random  list",DIM,f_m)]+
 [("   %2d      %d       %d     %s"%(l,f,r,"  ".join(str(v) for v in lst)),FG,f_m) for l,f,r,lst in MAPFO]+
 [("",DIM,f_s),
 ("Level 13, the deepest, has none at all.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("floor_ornaments.png"); print("ok",im.size)
