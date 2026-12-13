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
    w,h,stride,px,_=expand(raw(i)); return w,h,[[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=raw(558)
CSI=list(G558[3146:3146+60])
def cset(s,v):
    o=2410+(s*13+v)*6; return list(G558[o:o+6])
ALCOVE=list(G558[3208:3211])          # anchored: level 1 has alcoves and names only ornament 1
FOUNTAIN=list(struct.unpack_from('>h',G558,3206))
INCR=list(G558[3222:3234])
# per-map wall ornament lists
d0=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
MAPORN=[]
for mi in range(d0.mapCount):
    m=d0.maps[mi]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',m)
    lvl=A&0x3F; W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1
    wo=Bf&0xF; ct=(Cf>>4)&0xF
    meta=d0.rawMapOff+rawo+W*H+ct
    MAPORN.append((lvl,list(d0.d[meta:meta+wo])))

def toimg(g,scale=1,transp=10):
    h=len(g); w=len(g[0])
    im=Image.new('RGB',(w,h))
    im.putdata([(46,46,56) if g[y][x]==transp else PAL[g[y][x]] for y in range(h) for x in range(w)])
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
im=Image.new('RGB',(3200,2600),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the wall ornaments",fill=FG,font=f_t)
d.text((40,68),"Sixty ornaments, a hundred and twenty bitmaps, eight coordinate sets, and every one of the sixty confirmed against its own box.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

SPECIAL={1:"alcove",2:"Vi Altar / alcove",3:"alcove",35:"fountain",43:"champion mirror"}
def draw_set(x,y,s,percol,S,title):
    orns=[i for i in range(60) if CSI[i]==s]
    b=cset(s,12)
    w,h=b[1]-b[0]+1,b[3]-b[2]+1
    d.text((x,y),"%s   -   set %d, %d x %d at x %d-%d y %d-%d,  %d ornament%s"%(title,s,w,h,b[0],b[1],b[2],b[3],len(orns),"" if len(orns)==1 else "s"),fill=ACC,font=f_h)
    y+=26
    cw=w*S+14; ch=h*S+34
    for k,orn in enumerate(orns):
        gx=x+(k%percol)*cw; gy=y+(k//percol)*ch
        _,_,g2=grid(122+orn*2)
        im.paste(toimg(g2,S),(gx,gy))
        col=GOLD if orn in SPECIAL else (90,90,106)
        d.rectangle([gx,gy,gx+w*S-1,gy+h*S-1],outline=col,width=2 if orn in SPECIAL else 1)
        d.text((gx,gy+h*S+3),"%d  g%d"%(orn,122+orn*2),fill=GOLD if orn in SPECIAL else DIM,font=F(11))
        if orn in SPECIAL: d.text((gx,gy+h*S+16),SPECIAL[orn],fill=GOLD,font=F(10))
    rows=(len(orns)+percol-1)//percol
    return y+rows*ch+8

X=40; Y=118
Y=draw_set(X,Y,0,12,2,"the common band")
Y=draw_set(X,Y+6,3,12,2,"one step lower")
Y=draw_set(X,Y+6,2,12,2,"floor level")
Y=draw_set(X,Y+18,1,6,2,"the big square ones")
LEFTB=Y

X2=1560; Y=118
Y=draw_set(X2,Y,5,4,3,"the champion mirror")
Y=draw_set(X2,Y+18,4,6,2,"lintels")
Y=draw_set(X2,Y+18,6,3,2,"tall")
Y=draw_set(X2,Y+18,7,2,2,"the largest of all")
RY=Y

Y=RY+18
Y=box(X2,Y,1580,"Two bitmaps per ornament, and the second one is the front",GREEN,[
 ("  nativeBitmapIndex = C121_GRAPHIC_FIRST_WALL_ORNAMENT + ornamentIndex * 2",BLUE,f_m),
 ("",DIM,f_s),
 ("So ornament n owns graphics 121 + 2n and 122 + 2n. The first is the narrow view seen from D1L or D1R,",FG,f_s),
 ("the second the face-on one at D1C. Every one of the sixty front bitmaps matches the width and height in",FG,f_s),
 ("its coordinate set's D1C entry exactly - 60 out of 60, which is what makes the table above trustworthy.",FG,f_s),
 ("The other eleven views are shrunk at load time into four derived bitmaps per ornament, selected by",FG,f_s),
 ("G190_auc_Graphic558_WallOrnamentDerivedBitmapIndexIncrement = %s."%str(INCR),FG,f_s)])
Y+=16
Y=box(X2,Y,1580,"Three bands, one size",VIOLET,[
 ("Sets 0, 2 and 3 all draw a 32 x 28 ornament at D1C. The only difference is how high up the wall:",FG,f_s),
 ("",DIM,f_s),
 ("  set 0   y 36-63     eye level        36 ornaments - torches, rings, hooks, most of the game",BLUE,f_m),
 ("  set 3   y 64-91     one step lower     1 ornament",BLUE,f_m),
 ("  set 2   y 92-119    floor level        5 ornaments",BLUE,f_m),
 ("",DIM,f_s),
 ("Thirty-six, one and five. Two thirds of every ornament in Dungeon Master sits in the same 32 x 28 box",FG,f_s),
 ("at the same height, and the whole rest of the table exists for the other twenty-four.",FG,f_s)])
Y+=16
Y=box(X2,Y,1580,"The ones the engine treats specially",GOLD,[
 ("  G192_auc_Graphic558_AlcoveOrnamentIndices   = %s      an alcove can hold objects"%str(ALCOVE),BLUE,f_m),
 ("  G193_ai_Graphic558_FountainOrnamentIndices  = %s          drink from it"%str(FOUNTAIN),BLUE,f_m),
 ("  ornament 2                                              also the Vi Altar - rebirth",BLUE,f_m),
 ("  ornament 43                                             the champion mirror",BLUE,f_m),
 ("",DIM,f_s),
 ("Everything else is decoration. Two more are special by position rather than by number: ornament 59, the",FG,f_s),
 ("160 x 111 figure, appears only on level 0, and ornaments 56 to 58 only on level 13.",FG,f_s)])
MIDB=Y

Y=max(LEFTB,MIDB)+24
d.text((X,Y),"Which ornaments each level carries",fill=ACC,font=f_sh); Y+=34
d.text((X,Y),"  level   the map's wall-ornament list, selected by sensor ordinals 1 to n",fill=DIM,font=f_m); Y+=20
for lvl,lst in MAPORN:
    d.text((X,Y),"   %2d     %s"%(lvl,"  ".join("%2d"%v for v in lst)),fill=FG,font=f_m); Y+=17
Y+=8
Y=box(X,Y,1440,None,FG,[
 ("A sensor stores an ordinal, not an ornament number: 0 means no ornament and 1 to n index this list, so",FG,f_s),
 ("the same stored value means different things on different levels. Level 0's twenty-four champion mirrors",FG,f_s),
 ("all carry ordinal 10, the tenth entry, which is ornament 43.",FG,f_s),
 ("",DIM,f_s),
 ("Ordinal n+1 is a virtual slot one past the list. DUNGEON.C hands it to any TEXT thing on a wall, and",FG,f_s),
 ("F107 compares against G265_i_CurrentMapInscriptionWallOrnamentIndex to decide to draw carved letters",FG,f_s),
 ("instead of a bitmap. No sensor ever stores it - the highest ordinal any wall sensor uses on each level is",FG,f_s),
 ("exactly that level's count.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("wall_ornaments.png"); print("ok",im.size)
