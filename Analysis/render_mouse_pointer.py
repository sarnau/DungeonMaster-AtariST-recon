import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PALS=palettes_from_item562(items,st,un)
PAL=[st_to_rgb(c) for c in PALS[0]]
PALDARK=[st_to_rgb(c) for c in PALS[4]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def gfx(i):
    w,h,stride,px,_=expand(raw(i)); return w,h,stride,px
G562=raw(562)
L=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[("G038",76),
 ("G039",32),("G040",12),("G041",8),("G042_Arrow",128),("G043_Hand",128),("G044_Pch",16),
 ("G045_Shadow",16),("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),
 ("G052",2),("G053",6),("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),
 ("G060",176),("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
t=0;o={}
for n,s in L:
    if s>1 and t&1: t+=1
    o[n]=t; t+=s
O={n:len(G562)-(o[n]+s) for n,s in L}
PCH_ICON=list(G562[O["G044_Pch"]:O["G044_Pch"]+16])
PCH_SHAD=list(G562[O["G045_Shadow"]:O["G045_Shadow"]+16])
def bmp16(off):
    out=[]
    for r in range(16):
        p=[struct.unpack_from('>H',G562,off+r*8+2*k)[0] for k in range(4)]
        out.append([sum(((p[k]>>(15-c))&1)<<k for k in range(4)) for c in range(16)])
    return out
ARROW=bmp16(O["G042_Arrow"]); HAND=bmp16(O["G043_Hand"])

# the object pointer, built exactly as F068 builds it
def icon(idx):
    F=(0,32,64,96,128,160,192); k=0
    while k<7 and F[k]<=idx: k+=1
    k-=1
    gw,gh,stride,px=gfx(42+k); li=idx-F[k]
    sx,sy=((li&15)<<4, li&0x0FF0)
    return [[px[(sy+r)*stride+sx+c] for c in range(16)] for r in range(16)]
ICON=icon(34)                                  # SWORD
SHADOW=[[PCH_SHAD[v]//10 for v in row] for row in ICON]
SILH  =[[PCH_ICON[v]//10 for v in row] for row in ICON]
def compose(top):
    d=[[12]*32 for _ in range(18)]             # FillBitmap(DARKEST_GRAY), 32 x 18
    for r in range(16):
        for c in range(16): d[2+r][2+c]=SHADOW[r][c]          # no transparency
    for r in range(16):
        for c in range(16):
            if top[r][c]!=12: d[r][c]=top[r][c]               # transparency 12
    return d
OBJ_ORIG=compose(ICON)
OBJ_MOD =compose(SILH)

def toimg(grid,pal=PAL,transp=True,scale=1):
    h=len(grid); w=len(grid[0])
    im=Image.new('RGB',(w,h))
    px=[]
    for y in range(h):
        for x in range(w):
            v=grid[y][x]
            px.append((44,44,54) if (transp and v==12) else pal[v])
    im.putdata(px)
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

# ---- the pointer-shape map, from F073's decision chain ----
PARTY=4; INVENTORY=0                      # no inventory open
def shape(x,y):
    if y>=169: return 'A'
    if x>=274: return 'A'
    if y<=28:
        b=x//69
        if b>=PARTY: return 'H'
        if x%69>42: return 'H'
        if b+1==INVENTORY: return 'A'
        if y<=6: return 'A'
        return 'H'
    if x>=224: return 'A'
    return 'H'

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
CY=(120,225,235)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(2860,2100),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the mouse pointer",fill=FG,font=f_t)
d.text((40,68),"Two 16 x 16 bitmaps, a shape that depends on where the pointer is, a sprite pre-shifted by hand, and two colour versions because the screen has two palettes at once.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

# ---- left: the two bitmaps ----
X=40; Y=118
d.text((X,Y),"Two bitmaps in graphic 562",fill=ACC,font=f_sh); Y+=34
S=12
for k,(grid,nm,sub) in enumerate(((ARROW,"G042_auc_Graphic562_Bitmap_ArrowPointer","16 x 16 stored, 10 px visible, 6 px of right padding"),
                                  (HAND,"G043_auc_Graphic562_Bitmap_HandPointer","16 x 16 stored, all 16 px used"))):
    gx=X+k*(16*S+230)
    im.paste(toimg(grid,scale=S),(gx,Y))
    d.rectangle([gx,Y,gx+16*S-1,Y+16*S-1],outline=(110,110,128),width=1)
    d.text((gx,Y+16*S+8),nm.split('_')[-1],fill=FG,font=f_h)
    d.text((gx,Y+16*S+28),sub,fill=DIM,font=f_l)
    if k==0:
        d.rectangle([gx+10*S,Y,gx+16*S-1,Y+16*S-1],outline=GOLD,width=2)
        d.text((gx+10*S,Y+16*S+46),"the 6 padding columns",fill=GOLD,font=f_l)
Y+=16*S+72
Y=box(X,Y,980,None,FG,[
 ("Colour 0 outlines them, colour 4 fills them, and colour 12 is the transparent background.",FG,f_s),
 ("Both are raw interleaved bitplanes sitting inside graphic 562 at offsets 608 and 480 -",FG,f_s),
 ("they are not expanded graphics and never go through the paint-command decoder.",FG,f_s)])
Y+=20

d.text((X,Y),"Carrying an object",fill=ACC,font=f_sh); Y+=34
S2=7
steps=[(toimg(ICON,scale=S2),"the icon","from graphic 42-48"),
       (toimg(SHADOW,scale=S2),"G045 shadow","colours -> 0, 12 kept"),
       (toimg(SILH,scale=S2),"G044 silhouette","colours -> 4, 12 kept"),
       (toimg(OBJ_ORIG,scale=S2),"OriginalColors","shadow at +2,+2, real icon on top"),
       (toimg(OBJ_MOD,scale=S2),"ModifiedColors","shadow at +2,+2, silhouette on top")]
gx=X
for k,(img,nm,sub) in enumerate(steps):
    im.paste(img,(gx,Y))
    d.rectangle([gx,Y,gx+img.width-1,Y+img.height-1],outline=(110,110,128),width=1)
    d.text((gx,Y+img.height+8),nm,fill=FG,font=f_h)
    d.text((gx,Y+img.height+28),sub,fill=DIM,font=f_l)
    gx+=img.width+(18 if k<2 else 46)
Y+=18*S2+62
Y=box(X,Y,980,None,FG,[
 ("F068_aagz_MOUSE_SetPointerToObject builds a 32 x 18 bitmap twice. Both copies get the",FG,f_s),
 ("black drop shadow blitted at (2,2) with no transparency; then one gets the real icon on",FG,f_s),
 ("top and the other a flat cyan silhouette, both with colour 12 transparent. The hotspot",FG,f_s),
 ("moves to (8,8) - the middle of the icon.",FG,f_s)])
LEFTB=Y

# ---- middle: the shape map ----
X2=1700; Y=118
d.text((X2,Y),"The shape depends on where it is",fill=ACC,font=f_sh); Y+=34
S3=3
d.rectangle([X2,Y,X2+320*S3,Y+200*S3],fill=(26,26,32),outline=(100,100,116),width=2)
for yy in range(0,200,2):
    for xx in range(0,320,2):
        c=GREEN if shape(xx,yy)=='H' else GOLD
        d.rectangle([X2+xx*S3,Y+yy*S3,X2+(xx+2)*S3-1,Y+(yy+2)*S3-1],fill=tuple(v//3 for v in c))
d.line([X2,Y+29*S3,X2+320*S3,Y+29*S3],fill=RED,width=3)
d.text((X2+6,Y+29*S3+4),"line 29 - the palette switch",fill=RED,font=f_l)
for lab,xx,yy in (("status boxes",6,10),("champion icons",278,4),("dungeon viewport",70,90),
                  ("menus",240,90),("message area",90,180)):
    d.text((X2+xx*S3,Y+yy*S3),lab,fill=FG,font=f_l)
Y+=200*S3+12
d.rectangle([X2,Y+3,X2+12,Y+15],fill=GREEN); d.text((X2+18,Y),"hand, or the carried object",fill=FG,font=f_s)
d.rectangle([X2+300,Y+3,X2+312,Y+15],fill=GOLD); d.text((X2+318,Y),"arrow",fill=FG,font=f_s)
Y+=26
Y=box(X2,Y,320*S3,"F073's decision chain, in order",VIOLET,[
 ("  y >= 169                     arrow    the message area",BLUE,f_m),
 ("  x >= 274                     arrow    the champion icons",BLUE,f_m),
 ("  y <= 28                      status boxes, see below",BLUE,f_m),
 ("  x >= 224                     arrow    the menu column",BLUE,f_m),
 ("  otherwise                    hand or object",BLUE,f_m),
 ("",DIM,f_s),
 ("  inside a status box, box = x / 69:",FG,f_s),
 ("    box >= partyChampionCount   hand     no champion there",BLUE,f_m),
 ("    x mod 69 > 42               hand     past the name, over the hands",BLUE,f_m),
 ("    box is the open inventory   arrow",BLUE,f_m),
 ("    y <= 6                      arrow    over the champion's name",BLUE,f_m),
 ("    otherwise                   hand",BLUE,f_m),
 ("",DIM,f_s),
 ("The name strip is 42 pixels wide and 6 pixels tall, so hovering a name gives the arrow",FG,f_s),
 ("and the rest of the box gives the hand - the same 42 and 6 the status box is drawn with.",FG,f_s)])
MIDB=Y

# ---- right: alignment + palettes ----
X3=2820; Y=118
X3=1050
d.text((X3,Y),"Pre-shifting by hand",fill=ACC,font=f_sh); Y+=34
Y=box(X3,Y,600,None,FG,[
 ("The ST has no hardware sprite. A 16-pixel bitmap",FG,f_s),
 ("at an arbitrary x has to be shifted into a wider",FG,f_s),
 ("buffer first, and F073 does it every time the",FG,f_s),
 ("pointer moves:",FG,f_s),
 ("",DIM,f_s),
 ("  x & 15 == 0      1 unit, use the source",BLUE,f_m),
 ("                   bitmap directly, no copy",BLUE,f_m),
 ("  arrow, x&15 <= 6 1 unit, it still fits",BLUE,f_m),
 ("  otherwise        2 units, 32 px",BLUE,f_m),
 ("  object or icon   2 units, 3 near the edge",BLUE,f_m),
 ("                   of a word",BLUE,f_m),
 ("",DIM,f_s),
("That second line is why the arrow is stored in a",FG,f_s),
 ("16-pixel bitmap but only drawn 10 wide. With six",FG,f_s),
 ("columns of padding on the right, seven of the",FG,f_s),
 ("sixteen sub-word positions still fit in one unit,",FG,f_s),
 ("so the shifted copy is half the size; only x&15=0",FG,f_s),
 ("skips the copy altogether. The hand has no padding",FG,f_s),
 ("and needs two units at fifteen positions out of",FG,f_s),
 ("sixteen.",FG,f_s),
 ("",DIM,f_s),
 ("The buffers are 48 x 18 because three units is",FG,f_s),
 ("the worst case.",FG,f_s)])
Y+=18
d.text((X3,Y),"Two palettes, one screen",fill=ACC,font=f_sh); Y+=34
Y=box(X3,Y,600,None,FG,[
 ("MFP Timer B counts 31 horizontal blanks after the",FG,f_s),
 ("vertical blank and swaps in the middle-screen",FG,f_s),
 ("palette, then counts 139 more and swaps back. The",FG,f_s),
 ("top and bottom keep dungeon-view palette 0; the",FG,f_s),
 ("middle follows the party's torchlight.",FG,f_s),
 ("",DIM,f_s),
 ("A pointer crossing that boundary is therefore two",FG,f_s),
 ("different pictures. F073 builds it from both:",FG,f_s),
 ("",DIM,f_s),
 ("  hotspot y <= 19     all OriginalColors",BLUE,f_m),
 ("  hotspot y >= 37     all ModifiedColors",BLUE,f_m),
 ("  in between          split, and the split",BLUE,f_m),
 ("                      always lands on line 29",BLUE,f_m),
 ("",DIM,f_s),
 ("Both the object pointer (hotspot 8,8, height 18,",FG,f_s),
 ("y - 19) and the dragged champion icon (hotspot",FG,f_s),
 ("9,7, height 16, y - 20) work out to exactly 29.",FG,f_s)])
Y+=18
Y=box(X3,Y,600,"Why the silhouette is cyan",GOLD,[
 ("  colour   palette 0 1 2 3 4 5",DIM,f_m),
 ("     0     000 000 000 000 000 000",GREEN,f_m),
 ("     4     066 066 066 066 066 066",GREEN,f_m),
 ("     9     750 640 530 420 310 200",DIM,f_m),
 ("    13     555 444 333 222 111 000",DIM,f_m),
 ("",DIM,f_s),
 ("Colours 0 and 4 are identical in all six dungeon",FG,f_s),
 ("brightness palettes; everything else dims towards",FG,f_s),
 ("black. So a black shadow and a cyan silhouette",FG,f_s),
 ("read exactly the same over a lit corridor and a",FG,f_s),
 ("pitch-dark one, which is why the object pointer",FG,f_s),
 ("drops its real colours the moment it enters the",FG,f_s),
 ("viewport.",FG,f_s)])
Y+=18
Y=box(X3,Y,600,"Hide and show are counted",RED,[
 ("F077_HidePointer increments a counter and only",FG,f_s),
 ("erases on the 0 -> 1 transition; F078_ShowPointer",FG,f_s),
 ("decrements and only redraws on the 1 -> 0 one. So",FG,f_s),
 ("the dozens of nested Hide/Show pairs all over the",FG,f_s),
 ("drawing code cost one erase and one redraw between",FG,f_s),
 ("them, however deeply they nest.",FG,f_s)])
RIGHTB=Y

# object pointer over dark vs bright
YY=max(LEFTB,MIDB,RIGHTB)+24
d.text((X,YY),"The same carried sword, over the status boxes and over a dark corridor",fill=ACC,font=f_sh); YY+=34
S4=7
for k,(grid,pal,l1,l2) in enumerate(((OBJ_ORIG,PAL,"above line 29","OriginalColors, top/bottom palette"),
                                   (OBJ_MOD,PAL,"below line 29, torch lit","ModifiedColors, middle palette 0"),
                                   (OBJ_MOD,PALDARK,"below line 29, nearly dark","middle palette 4 - identical"),
                                   (OBJ_ORIG,PALDARK,"what the real icon would give","had they not swapped bitmaps"))):
    gx=X+k*(32*S4+80)
    im.paste(toimg(grid,pal,scale=S4),(gx,YY))
    d.rectangle([gx,YY,gx+32*S4-1,YY+18*S4-1],outline=(110,110,128) if k<3 else RED,width=2)
    d.text((gx,YY+18*S4+8),l1,fill=FG if k<3 else RED,font=f_s)
    d.text((gx,YY+18*S4+28),l2,fill=DIM if k<3 else RED,font=f_l)

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("mouse_pointer.png"); print("ok",im.size)
