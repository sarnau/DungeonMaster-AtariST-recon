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
def gfx(i):
    w,h,stride,px,_=expand(raw(i)); return w,h,stride,px
FONT=raw(557)

# ---------- graphic 562 globals (reverse declaration order) ----------
G562=raw(562)
LAY=[("G000_Box_SpellArea",8),("G001_Box_ActionArea",8),("G002_Box_MovementArrows",8)]+ \
    [("G%03d"%i,8) for i in range(3,17)]+ \
    [("G017",16),("G018",140),("G019",32),("G020",32),("G021",192),("G022",2),("G023",32),
     ("G024",4),("G025",8),("G026_IconFirst",14),("G027",4),("G028",8),("G029",16),
     ("G030_SlotBoxes",276),("G031",2),("G032_Box_Panel",8),("G033_Box_ArrowOrEye",8),
     ("G034_Box_Circle",8),("G035_Box_Food",8),("G036_Box_Water",8),("G037_Box_Poisoned",8),
     ("G038",76),("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),
     ("G045",16),("G046",4),("G047",4),("G048_Box_Mouth",8),("G049_Box_Eye",8),("G050",6),
     ("G051",2),("G052",2),("G053",6),("G054",32),("G055",48),("G056",24),("G057",60),
     ("G058",2),("G059",7),("G060",176),("G061",8),("G062",8),("G063",8),("G064",16),
     ("G065",16),("G066",2)]
t=0; _o={}
for n,s in LAY:
    if s>1 and t&1: t+=1
    _o[n]=t; t+=s
assert t==len(G562),(t,len(G562))
OFF={n:len(G562)-(_o[n]+s) for n,s in LAY}
def BOX(n): return struct.unpack_from('>4h',G562,OFF[n])       # X1 X2 Y1 Y2
SLOTBOX=[struct.unpack_from('>3h',G562,OFF["G030_SlotBoxes"]+6*i) for i in range(46)]
ICONFIRST=struct.unpack_from('>7h',G562,OFF["G026_IconFirst"])

# ---------- a 224x136 viewport of palette indices ----------
VW,VH=224,136
vp=[[0]*VW for _ in range(VH)]
def blit(gi,x,y,transp=None,sx=0,sy=0,w=None,h=None):
    gw,gh,stride,px=gfx(gi)
    w=w if w is not None else gw; h=h if h is not None else gh
    for r in range(h):
        for c in range(w):
            v=px[(sy+r)*stride+sx+c]
            if transp is not None and v==transp: continue
            if 0<=y+r<VH and 0<=x+c<VW: vp[y+r][x+c]=v
def icon(idx,x,y):
    k=0
    while k<7 and ICONFIRST[k]<=idx: k+=1
    k-=1
    gi=42+k; li=idx-ICONFIRST[k]
    blit(gi,x,y,None,(li&15)<<4,li&0x0FF0,16,16)
def text(x,y,col,s,scroll=False):
    y-=4                       # F040_aacZ_TEXT_Print: subq.w #4,D0 before the row multiply
    for ch in s:
        c=ord(ch)
        if scroll and 65<=c<=90: c-=64
        for r in range(6):
            b=FONT[r*128+c]
            for k in range(5):
                if (b>>(4-k))&1 and 0<=y+r<VH and 0<=x+k<VW: vp[y+r][x+k]=col
        x+=6
def fill(x1,y1,x2,y2,col):
    for r in range(y1,y2+1):
        for c in range(x1,x2+1):
            if 0<=r<VH and 0<=c<VW: vp[r][c]=col

# ---- the engine's own sequence, F355 then F292 ----
blit(17,0,0)                                       # ExpandGraphicToBitmap(C017_GRAPHIC_INVENTORY)
text(5,116,13,"HEALTH"); text(5,124,13,"STAMINA"); text(5,132,13,"MANA")
EMPTY_ICON={}
for s in range(30):
    if s<=5: EMPTY_ICON[s]=212+(s<<1)
    elif 10<=s<=13: EMPTY_ICON[s]=208+(s-10)
    else: EMPTY_ICON[s]=204
for s in range(30):
    sb=SLOTBOX[8+s]
    blit(33,sb[0]-1,sb[1]-1,12,0,0,18,18)          # C033_GRAPHIC_SLOT_BOX_NORMAL
    icon(EMPTY_ICON[s],sb[0],sb[1])
# name / title, gold because HALK is the leader
NAME,TITLE="HALK","THE BARBARIAN"
text(3,7,9,NAME); text(6*len(NAME)+3+6,7,9,TITLE)
# mouth and eye frames
b=BOX("G048_Box_Mouth"); blit(33,b[0],b[2],12,0,0,18,18)
b=BOX("G049_Box_Eye");   blit(33,b[0],b[2],12,0,0,18,18)
# health / stamina / mana values
for y,cur,mx in ((116,90,90),(124,75,75),(132,0,0)):
    text(55,y,13,"%3d"%cur); text(73,y,13,"/"); text(79,y,13,"%3d"%mx)
# load
MAXLOAD=(55*8+100+9)//10*10
text(104,132,13,"LOAD "); text(148,132,13,"  0.0/%3d KG"%((MAXLOAD+5)//10))
# the panel: food / water / poisoned
b=BOX("G032_Box_Panel");  blit(20,b[0],b[2],8)
b=BOX("G035_Box_Food");   blit(30,b[0],b[2],12)
b=BOX("G036_Box_Water");  blit(31,b[0],b[2],12)
def bar(amount,y,col):
    w=min(amount+1024,3071)>>5
    fill(115,y+2,115+w,y+8,0); fill(113,y,113+w,y+6,col)
bar(1500,69,5); bar(1500,92,14)

