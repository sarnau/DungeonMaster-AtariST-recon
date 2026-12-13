import sys, os, struct, math
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PALS=palettes_from_item562(items,st,un)
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def bitmap(i,palette=0,transp=None,scale=1):
    w,h,stride,px,_=expand(raw(i))
    im=Image.new('RGBA',(w,h),(0,0,0,0)); p=im.load()
    for y in range(h):
        for x in range(w):
            c=px[y*stride+x]
            p[x,y]=(0,0,0,0) if (transp is not None and c==transp) else st_to_rgb(PALS[palette][c])+(255,)
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im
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
im=Image.new('RGB',(2460,1620),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the dungeon view",fill=FG,font=f_t)
d.text((40,68),"F128_DUNGEONVIEW_Draw paints a 224 x 136 viewport back to front, with no depth test at all. Fourteen view squares, one wall set, six brightness palettes.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=46+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+42
    for t,c,f in lines: d.text((x+15,yy),t,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
# ---- left: the wall set at true scale ----
X=40; Y=118
d.text((X,Y),"One bitmap per distance",fill=ACC,font=F(20,True)); Y+=30
for _l in ["The 'LCR' in the names is literal: WALL_D3LCR is 128 px",
           "wide and covers D3L, D3C and D3R in one bitmap; the frame",
           "table just says which slice to take."]:
    d.text((X,Y),_l,fill=DIM,font=f_s); Y+=18
d.text((X,Y),"Shown at 2x, true relative sizes, against the viewport.",fill=DIM,font=f_s); Y+=26
S=2
VW,VH=224*S,136*S
d.rectangle([X,Y,X+VW,Y+VH],outline=(120,120,140),width=2)
d.text((X+VW+10,Y),"224 x 136",fill=DIM,font=f_l)
# stack them centred, tallest at the bottom
for gi,lab,col in ((85,"WALL_D0L 32x136",GOLD),(84,"WALL_D0R 32x136",GOLD)):
    b=bitmap(gi,0,scale=S)
    x0 = X if gi==85 else X+VW-b.width
    im.paste(b.convert('RGB'),(x0,Y))
b=bitmap(86,0,scale=S); im.paste(b.convert('RGB'),(X+(VW-b.width)//2,Y+(136-111)*S//2))
b=bitmap(87,0,scale=S); im.paste(b.convert('RGB'),(X+(VW-b.width)//2,Y+(136-71)*S//2))
b=bitmap(88,0,scale=S); im.paste(b.convert('RGB'),(X+(VW-b.width)//2,Y+(136-51)*S//2))
b=bitmap(89,0,scale=S); im.paste(b.convert('RGB'),(X+(VW-b.width)//2-140,Y+(136-49)*S//2))
Y+=VH+16
for lab,gi,dims in (("WALL_D0L / D0R",85,"32 x 136  the walls beside you"),
                    ("WALL_D1LCR",86,"256 x 111"),("WALL_D2LCR",87,"144 x 71"),
                    ("WALL_D3LCR",88,"128 x 51"),("WALL_D3L2",89,"16 x 49   the far edge sliver")):
    d.text((X,Y),"  %-16s g%-3d %s"%(lab,gi,dims),fill=FG,font=f_m); Y+=19
Y+=18
Y=box(X,Y,VW+40,"The paint order",VIOLET,[
 ("  floor and ceiling",BLUE,f_m),
 ("  D3L2, D3R2          the two far side walls",BLUE,f_m),
 ("  D4L, D4C, D4R       objects only - no walls are drawn,",BLUE,f_m),
 ("                      they exist so a creature one square",BLUE,f_m),
 ("                      further out can lean into frame",BLUE,f_m),
 ("  D3L, D3R, D3C",BLUE,f_m),
 ("  D2L, D2R, D2C",BLUE,f_m),
 ("  D1L, D1R, D1C",BLUE,f_m),
 ("  D0L, D0R, D0C       D0C is the party's own square",BLUE,f_m),
 ("",DIM,f_s),
 ("Left, right, centre at every depth, so the centre overlaps",FG,f_s),
 ("its neighbours correctly. Fourteen squares are drawn; three",FG,f_s),
 ("more are visited only for their contents.",FG,f_s)])
# ---- right column ----
X2=X+VW+130; Y2=118
Y2=box(X2,Y2,760,"The whole wall set is mirrored on half the squares",VIOLET,[
 ("  G076_UseFlippedWallAndFootprintsBitmaps =",BLUE,f_m),
 ("        (MapX + MapY + Direction) & 1",BLUE,f_m),
 ("",DIM,f_s),
 ("Odd parity swaps in pre-flipped copies of WALL_D3LCR,",FG,f_s),
 ("D2LCR, D1LCR, D0L and D0R and flips the floor; even parity",FG,f_s),
 ("flips the ceiling instead. One wall set reads as two, for the",FG,f_s),
 ("cost of five mirrored bitmaps.",FG,f_s),
 ("",DIM,f_s),
 ("Because it is a parity of position AND facing, it is stable:",GREEN,f_s),
 ("the same corner always looks the same way round when you",GREEN,f_s),
 ("come back to it. The same instinct as the deterministic",GREEN,f_s),
 ("'random' wall ornaments.",GREEN,f_s)])
Y2+=22
# palettes
h=box(X2,Y2,760,"Distance is a palette, not a shader",VIOLET,[
 ("Graphic 562 holds eight 16-colour Atari palettes at byte",FG,f_s),
 ("1278 + 32n. Palettes 0 to 5 are the dungeon brightness",FG,f_s),
 ("levels, 0 brightest; 6 is the entrance, 7 the title screen.",FG,f_s),
 ("",DIM,f_s),
 ("The view picks one by the party's light level - torches, the",FG,f_s),
 ("Light spell, the map's own darkness - and the whole frame is",FG,f_s),
 ("drawn in it. There is no per-pixel lighting anywhere.",FG,f_s)])
yy=h-8
for pi in range(6):
    d.text((X2+15,yy+2),"%d"%pi,fill=DIM,font=f_l)
    for c in range(16):
        col=st_to_rgb(PALS[pi][c])
        d.rectangle([X2+32+c*44, yy, X2+32+c*44+42, yy+18],fill=col)
    yy+=20
Y2=yy+16
Y2=box(X2,Y2,760,"Each square is a small render script",VIOLET,[
 ("F172_DUNGEON_SetSquareAspect fills a five-entry array -",FG,f_s),
 ("element type, then ornament ordinals or door state and thing",FG,f_s),
 ("index - and the draw function switches on the element.",FG,f_s),
 ("",DIM,f_s),
 ("Contents are ordered by a packed CELL_ORDER constant, one",FG,f_s),
 ("hex digit per pass:",FG,f_s),
 ("",DIM,f_s),
 ("  0x3421   back-left, back-right, front-left, front-right",GOLD,f_m),
 ("  8 and 9  not cells at all - DOORPASS1 and DOORPASS2,",RED,f_m),
 ("           saying where the door bitmap goes between passes",RED,f_m),
 ("",DIM,f_s),
 ("That is how one square shows an object behind a door and",FG,f_s),
 ("another in front of it.",FG,f_s)])
Y2+=22
Y2=box(X2,Y2,760,"Two things that fall out of the design",GOLD,[
 ("Nothing is stored per distance except the wall, floor, stairs",FG,f_s),
 ("and door sets. Creature, object, projectile and explosion",FG,f_s),
 ("bitmaps are scaled once at load time into derived bitmaps and",FG,f_s),
 ("cached - which is what FirstDerivedBitmapRelativeIndex in",FG,f_s),
 ("every ASPECT record reserves.",FG,f_s),
 ("",DIM,f_s),
 ("Clicking is a by-product of drawing. G291_DungeonViewClickable",FG,f_s),
 ("Boxes is cleared every frame and refilled as the renderer",FG,f_s),
 ("paints: four object cells, one alcove, one door button or",FG,f_s),
 ("wall ornament. The hit test is not geometric - it is whatever",FG,f_s),
 ("was drawn last, which is why an object hidden behind a door",FG,f_s),
 ("cannot be clicked.",FG,f_s),
 ("",DIM,f_s),
 ("And the per-frame scratch bitmap is allocated as",FG,f_s),
 ("BITMAP_BYTE_COUNT(160, 111), commented 'dimensions of an",GOLD,f_m),
 ("explosion bitmap which is the largest bitmap to store'. The",FG,f_s),
 ("renderer's scratch space is sized by its biggest explosion.",FG,f_s)])
import numpy as np
a=np.array(im); bg=np.array(BG)
r=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=1))[0]
c=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=0))[0]
im.crop((0,0,int(c.max())+40,int(r.max())+30)).save("dungeon_view_system.png")
print("ok",Image.open("dungeon_view_system.png").size)
