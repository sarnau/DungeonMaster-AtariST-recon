import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=raw(558)
CSI=list(G558[3124:3136])                       # G196, anchored by native sizes
def cset(s,v):
    o=2176+(s*3+v)*6; return list(G558[o:o+6])  # G207
VN=["D3LCR","D2LCR","D1LCR"]
d0=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
MAPDO=[]
for mi in range(d0.mapCount):
    m=d0.maps[mi]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',m)
    lvl=A&0x3F; W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1
    wo=Bf&0xF; fo=(Bf>>8)&0xF; do=Cf&0xF; ct=(Cf>>4)&0xF
    ds0=(D>>8)&0xF; ds1=(D>>12)&0xF
    meta=d0.rawMapOff+rawo+W*H+ct+wo+fo
    MAPDO.append((lvl,ds0,ds1,list(d0.d[meta:meta+do])))

DOOR=grid(110)                                  # door set 0, front, D1LCR, 96 x 88
def composite(orn):
    dst=[r[:] for r in DOOR]
    src=grid(303+orn); b=cset(CSI[orn],2)
    for r in range(b[3]-b[2]+1):
        for c in range(b[1]-b[0]+1):
            v=src[r][c]
            if v==9: continue                   # C09_COLOR_GOLD is the transparent colour
            dst[b[2]+r][b[0]+c]=v
    return dst
def toimg(g,scale=1,transp=None):
    h=len(g); w=len(g[0])
    im=Image.new('RGB',(w,h))
    im.putdata([(46,46,56) if (transp is not None and g[y][x]==transp) else PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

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
d.text((40,26),"Dungeon Master - the door ornaments",fill=FG,font=f_t)
d.text((40,68),"Twelve ornaments and two masks, blitted onto the door bitmap before it is drawn - with gold, of all colours, as the transparent one.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"Each one on a door, at its own place",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"Door set 0, graphic 110, 96 x 88 - the D1 door face. The ornament is blitted straight into it.",fill=DIM,font=f_s); Y+=24
S=2
for k in range(12):
    gx=X+(k%6)*(96*S+22); gy=Y+(k//6)*(88*S+50)
    im.paste(toimg(composite(k),S),(gx,gy))
    d.rectangle([gx,gy,gx+96*S-1,gy+88*S-1],outline=(100,100,116),width=1)
    b=cset(CSI[k],2)
    d.rectangle([gx+b[0]*S,gy+b[2]*S,gx+(b[1]+1)*S-1,gy+(b[3]+1)*S-1],outline=GOLD,width=1)
    d.text((gx,gy+88*S+5),"ornament %d   g%d"%(k,303+k),fill=FG,font=f_l)
    d.text((gx,gy+88*S+20),"set %d   %d x %d"%(CSI[k],b[1]-b[0]+1,b[3]-b[2]+1),fill=DIM,font=f_l)
Y+=2*(88*S+50)+10
Y=box(X,Y,6*(96*S+22)-22,"One bitmap each, and only the near view is real",VIOLET,[
 ("  nativeBitmapIndex = C303_GRAPHIC_FIRST_DOOR_ORNAMENT + ornamentIndex",BLUE,f_m),
 ("",DIM,f_s),
 ("No multiplier: a door ornament owns exactly one graphic, 303 to 314. It is used as-is at D1, and the D2",FG,f_s),
 ("and D3 versions are shrunk on demand by BlitShrinkWithPaletteChanges into two cached derived bitmaps per",FG,f_s),
 ("ornament, darkened on the way through G200_..._PaletteChanges_DoorOrnament_D3 and G201_..._D2. Wall",FG,f_s),
 ("ornaments build their derived bitmaps up front; door ornaments build theirs the first time they are seen.",FG,f_s),
 ("",DIM,f_s),
 ("The blit goes into G074_puc_Bitmap_Temporary - the door being assembled - not into the viewport, and its",FG,f_s),
 ("transparent colour is C09_COLOR_GOLD. Every other blit in the dungeon view uses C10_COLOR_FLESH; the",FG,f_s),
 ("doors are the exception, because gold is a colour the door bitmaps themselves never use.",FG,f_s)])
LEFTB=Y

X2=1400; Y=118
d.text((X2,Y),"Four coordinate sets",fill=ACC,font=f_sh); Y+=34
d.text((X2,Y),"        X1  X2   Y1  Y2   bw   h      size",fill=DIM,font=f_m); Y+=20
for s in range(4):
    us=[i for i in range(12) if CSI[i]==s]
    d.text((X2,Y),"  set %d   ornaments %s"%(s,", ".join(str(u) for u in us) if us else "-"),fill=ACC,font=f_h); Y+=22
    for v in range(3):
        b=cset(s,v)
        d.text((X2,Y),"   %-6s %3d %3d  %3d %3d  %3d %3d   %d x %d"%(VN[v],b[0],b[1],b[2],b[3],b[4],b[5],b[1]-b[0]+1,b[3]-b[2]+1),fill=BLUE,font=f_m); Y+=17
    Y+=8
Y=box(X2,Y,760,None,FG,[
 ("Set 1 covers the whole door - 96 x 88 at D1, the full face. The",FG,f_s),
 ("other three are the same 32 x 19 badge at three heights and two",FG,f_s),
 ("x positions:",FG,f_s),
 ("",DIM,f_s),
 ("  set 0   x 32-63   y 13-31     high, centred",BLUE,f_m),
 ("  set 2   x 32-63   y 31-49     middle, centred",BLUE,f_m),
 ("  set 3   x 44-75   y 61-79     low, offset right",BLUE,f_m),
 ("",DIM,f_s),
 ("The same three-band arrangement the wall ornaments use, and the",FG,f_s),
 ("same trick: one size, three positions, no extra artwork.",FG,f_s)])
Y+=16
d.text((X2,Y),"The two masks",fill=ACC,font=f_sh); Y+=34
S2=3
for k,(gi,slot,lab) in enumerate(((301,15,"C15_DOOR_ORNAMENT_DESTROYED_MASK"),(302,16,"C16_DOOR_ORNAMENT_THIEVES_EYE_MASK"))):
    gx=X2+k*(96*S2+40)
    im.paste(toimg(grid(gi),S2,transp=9),(gx,Y))
    d.rectangle([gx,Y,gx+96*S2-1,Y+88*S2-1],outline=RED,width=2)
    d.text((gx,Y+88*S2+6),"slot %d   graphic %d"%(slot,gi),fill=FG,font=f_l)
    d.text((gx,Y+88*S2+21),lab,fill=DIM,font=F(10))
Y+=88*S2+42
Y=box(X2,Y,760,"They punch holes with the transparency colour",RED,[
 ("Both masks contain exactly two colours:",FG,f_s),
 ("",DIM,f_s),
 ("  graphic 301   9 x 3270   10 x 5178",BLUE,f_m),
 ("  graphic 302   9 x 4668   10 x 3780",BLUE,f_m),
 ("",DIM,f_s),
 ("Colour 9 is gold - transparent when an ornament is blitted into the door - and colour 10 is flesh.",FG,f_s),
 ("The finished door is then blitted to the viewport by F102_..._DrawDoorBitmap with C10_COLOR_FLESH",FG,f_s),
 ("transparent. So the mask paints the door's own transparency colour into it and the shape becomes a hole:",FG,f_s),
 ("a ragged one for a destroyed door, an oval for the Thieves Eye. Two colours, one ordinary blit, and the",FG,f_s),
 ("transparency does all the work.",FG,f_s),
 ("",DIM,f_s),
 ("G103_aai_CurrentMapDoorOrnamentsInfo has seventeen slots, not twelve. Slots 0 to 11 are the map's own",FG,f_s),
 ("ornaments; 12, 13 and 14 are never used; 15 and 16 are the masks, wired in by START.C rather than by any",FG,f_s),
 ("map, both in coordinate set 1 - and they go through exactly the same DrawDoorOrnament path.",FG,f_s)])
MIDB=Y

X3=X; Y=LEFTB+18
d.text((X3,Y),"Door sets and ornaments per level",fill=ACC,font=f_sh); Y+=34
d.text((X3,Y),"  level   door set 0   door set 1   door ornaments",fill=DIM,font=f_m); Y+=20
for lvl,ds0,ds1,lst in MAPDO:
    d.text((X3,Y),"   %2d          %d            %d         %s"%(lvl,ds0,ds1,"  ".join(str(v) for v in lst) if lst else "-"),fill=FG,font=f_m); Y+=17
Y+=8
Y=box(X3,Y,1240,None,FG,[
 ("A map names two door sets - graphics 108 + set * 3 for the three distances - and up to sixteen door",FG,f_s),
 ("ornaments. None uses more than three. Level 0 has one, and levels 7, 12 and 13 have none at all.",FG,f_s),
 ("",DIM,f_s),
 ("As with wall and floor ornaments, a door thing stores an ordinal into this per-map list, not the ornament",FG,f_s),
 ("number itself.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("door_ornaments.png"); print("ok",im.size)
