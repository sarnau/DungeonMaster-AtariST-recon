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

VPIMG=Image.new('RGB',(VW,VH))
VPIMG.putdata([PAL[vp[y][x]] for y in range(VH) for x in range(VW)])

# a second viewport: the open scroll panel
def snapshot(): return [row[:] for row in vp]
BASE=snapshot()
def restore(b):
    for y in range(VH): vp[y][:]=b[y]
def render_panel(gi,lines=None,transp=8):
    restore(BASE)
    b=BOX("G032_Box_Panel"); blit(gi,b[0],b[2],transp)
    if lines:
        y=92-((7*len(lines))//2)
        for L in lines:
            text(162-((6*len(L))>>1),y,0,L,scroll=True); y+=7
    im=Image.new('RGB',(VW,VH)); im.putdata([PAL[vp[y][x]] for y in range(VH) for x in range(VW)])
    return im
GD=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
scroll_lines=[l for l in GD.decode(GD.texts()[83][3],'scroll').split('\n') if l]
SCROLLIMG=render_panel(23,scroll_lines)
CHESTIMG=render_panel(25)
RESIMG=render_panel(40,transp=6)
RENAMEIMG=render_panel(27,transp=4)
restore(BASE)

# ================= poster =================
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
im=Image.new('RGB',(2760,2000),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the inventory panel",fill=FG,font=f_t)
d.text((40,68),"Opening a champion's inventory replaces the whole 224 x 136 dungeon viewport. Everything below is rendered from the real GRAPHICS.DAT bitmaps at the coordinates the engine reads out of graphic 562.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

# ---- left: the reconstructed screen ----
X=40; Y=118
d.text((X,Y),"The inventory, reconstructed",fill=ACC,font=f_sh); Y+=32
S=4
im.paste(VPIMG.resize((VW*S,VH*S),Image.NEAREST),(X,Y))
d.rectangle([X,Y,X+VW*S-1,Y+VH*S-1],outline=(110,110,128),width=1)
d.text((X+VW*S+12,Y),"224 x 136",fill=DIM,font=f_l)
d.text((X+VW*S+12,Y+18),"at 4x",fill=DIM,font=f_l)
Y+=VH*S+14
d.text((X,Y),"HALK THE BARBARIAN, straight out of the Hall of Champions: health 90, stamina 750, mana 0, strength 55.",fill=FG,font=f_s); Y+=18
d.text((X,Y),"Every slot empty, so every box shows its placeholder icon. Food and water start at 1500 + random(256).",fill=FG,font=f_s); Y+=30

Y=box(X,Y,VW*S,"What F355_INVENTORY_Toggle actually does",VIOLET,[
 ("  ExpandGraphicToBitmap(C017_GRAPHIC_INVENTORY, Viewport)   graphic 17 is exactly 224 x 136",BLUE,f_m),
 ("  PrintToViewport(5,116 / 5,124 / 5,132)                    HEALTH  STAMINA  MANA",BLUE,f_m),
 ("  for slot 0..29:  CHAMPION_DrawSlot                        frame + icon, 30 times",BLUE,f_m),
 ("  DrawState(champion)                                       name, values, load, panel",BLUE,f_m),
 ("",DIM,f_s),
 ("Nothing is drawn to the screen directly. Every piece lands in the off-screen viewport bitmap, and the last",FG,f_s),
 ("thing DrawState does is one DUNGEONVIEW_DrawViewport(C0_VIEWPORT_NOT_DUNGEON_VIEW) - a single blit.",FG,f_s),
 ("The nine MASK bits on Champion.Attributes (NAME_TITLE, STATISTICS, LOAD, ICON, PANEL, STATUS_BOX,",FG,f_s),
 ("WOUNDS, VIEWPORT, ACTION_HAND) decide which parts are redrawn; VIEWPORT is set by any of the others.",FG,f_s)])
LEFTB=Y

# ---- middle: the slot map ----
X2=1030; Y=118
d.text((X2,Y),"The 46 slot boxes",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"G030_as_Graphic562_SlotBoxes[46] - each entry is x, y, and the icon currently in it.",fill=DIM,font=f_s); Y+=22
S2=3
d.rectangle([X2,Y,X2+VW*S2+1,Y+VH*S2+1],fill=(28,28,34),outline=(100,100,116),width=1)
SLOTNAME={0:"READY HAND",1:"ACTION HAND",2:"HEAD",3:"TORSO",4:"LEGS",5:"FEET",6:"POUCH 2",
 7:"QUIVER L2-1",8:"QUIVER L1-2",9:"QUIVER L2-2",10:"NECK",11:"POUCH 1",12:"QUIVER L1-1",
 13:"BACKPACK L1-1"}
for s in range(14,22): SLOTNAME[s]="BACKPACK L2-%d"%(s-12)
for s in range(22,30): SLOTNAME[s]="BACKPACK L1-%d"%(s-20)
COLOF=lambda s: GOLD if s<2 else (GREEN if s<6 else (BLUE if s<10 else VIOLET))
for s in range(30):
    x,y,_=SLOTBOX[8+s]
    gx=X2+1+x*S2; gy=Y+1+y*S2
    d.rectangle([gx,gy,gx+16*S2-1,gy+16*S2-1],outline=COLOF(s),width=1)
    d.text((gx+3,gy+3),"%d"%s,fill=COLOF(s),font=F(11,True))
b=BOX("G032_Box_Panel")
d.rectangle([X2+1+b[0]*S2,Y+1+b[2]*S2,X2+1+b[1]*S2,Y+1+b[3]*S2],outline=RED,width=2)
d.text((X2+1+b[0]*S2+4,Y+1+b[2]*S2+3),"G032 panel 144 x 73",fill=RED,font=f_l)
for nm,lab in (("G048_Box_Mouth","mouth"),("G049_Box_Eye","eye")):
    b=BOX(nm); d.rectangle([X2+1+b[0]*S2,Y+1+b[2]*S2,X2+1+b[1]*S2,Y+1+b[3]*S2],outline=(255,150,200),width=2)
    d.text((X2+1+b[0]*S2,Y+1+b[3]*S2+2),lab,fill=(255,150,200),font=f_l)
Y+=VH*S2+16
cols=[[],[]]
for s in range(30):
    x,y,_=SLOTBOX[8+s]
    cols[s//15].append(("  %2d  %-14s box %2d  x=%3d y=%3d"%(s,SLOTNAME[s],8+s,x,y),COLOF(s),f_m))
yy=Y
for k in range(2):
    y2=yy
    for t2,c,f in cols[k]: d.text((X2+k*350,y2),t2,fill=c,font=f); y2+=17
Y=yy+15*17+10
Y=box(X2,Y,700,None,FG,[
 ("Boxes 0-7 are the two hand slots of the four status boxes at the top of the screen; they are drawn straight",FG,f_s),
 ("to the logical screen at byte width 160. Boxes 8-37 are the open inventory and go to the viewport bitmap at",FG,f_s),
 ("byte width 112, so the same routine writes to two different surfaces depending on one boolean. Boxes 38-45",FG,f_s),
 ("are the eight chest slots, whose y values (59, 76, 93, 98, 101, 103, 104, 105) follow the perspective of the",FG,f_s),
 ("open-chest artwork rather than a grid.",FG,f_s)])
Y+=14
Y=box(X2,Y,700,"Empty slots still draw an icon",GREEN,[
 ("  slot 0-5       icon 212 + (slot << 1)   +1 again if that body part is wounded",BLUE,f_m),
 ("  slot 10-13     icon 208 + (slot - 10)   neck, pouch, quiver, backpack",BLUE,f_m),
 ("  anything else  icon 204                 C204_ICON_EMPTY_BOX",BLUE,f_m),
 ("",DIM,f_s),
 ("The frame behind the icon is graphic 33, or 34 when the body part is wounded, or 35 for the acting hand.",FG,f_s),
 ("It is blitted 18 x 18 at (x-1, y-1) - one pixel of border all round the 16 x 16 icon.",FG,f_s)])
MIDB=Y

# ---- right: panels + icon addressing ----
X3=1790; Y=118
d.text((X3,Y),"One box, five contents",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"G032_s_Graphic562_Box_Panel is X 80-223, Y 52-124. Every panel graphic is exactly 144 x 73.",fill=DIM,font=f_s); Y+=24
S3=3
PANELS=[("C020 PANEL_EMPTY  food / water / poisoned",20,8),
        ("C023 PANEL_OPEN_SCROLL",23,8),
        ("C025 PANEL_OPEN_CHEST",25,8),
        ("C027 PANEL_RENAME_CHAMPION",27,4),
        ("C040 PANEL_RESURRECT_REINCARNATE",40,6)]
b=BOX("G032_Box_Panel")
pw,ph=b[1]-b[0]+1,b[3]-b[2]+1
for k,(lab,gi,tr) in enumerate(PANELS):
    gx=X3+(k%2)*(pw*S3+30); gy=Y+(k//2)*(ph*S3+34)
    sub=Image.new('RGB',(pw,ph))
    gw,gh,stride,px=gfx(gi)
    sub.putdata([PAL[px[r*stride+c]] for r in range(ph) for c in range(pw)])
    im.paste(sub.resize((pw*S3,ph*S3),Image.NEAREST),(gx,gy))
    d.rectangle([gx,gy,gx+pw*S3-1,gy+ph*S3-1],outline=(96,96,112),width=1)
    d.text((gx,gy+ph*S3+4),lab,fill=FG,font=f_l)
Y+=3*(ph*S3+34)+4
Y=box(X3,Y,900,"F347_INVENTORY_DrawPanel picks by what is in the action hand",VIOLET,[
 ("  CONTAINER  ->  C4_PANEL_CHEST                 open the chest, lay its 8 slot boxes out",BLUE,f_m),
 ("  SCROLL     ->  C2_PANEL_SCROLL                decode the text and centre it",BLUE,f_m),
 ("  anything else, or nothing                     C0_PANEL_FOOD_WATER_POISONED",BLUE,f_m),
 ("",DIM,f_s),
 ("Pressing the eye replaces it with the object description, or with skills and statistics if the leader's",FG,f_s),
 ("hand is empty. A candidate champion in the Hall of Champions gets the resurrect / reincarnate panel",FG,f_s),
 ("instead, and renaming uses the same box with graphic 27. Five graphics, one rectangle.",FG,f_s)])
RIGHTB=Y

# ---- bottom left: the scroll font finding ----
Y=max(LEFTB,0)+30
d.text((X,Y),"Scroll text does not use the ordinary alphabet",fill=ACC,font=f_sh); Y+=32
S4=3
im.paste(SCROLLIMG.resize((VW*S4,VH*S4),Image.NEAREST),(X,Y))
d.rectangle([X,Y,X+VW*S4-1,Y+VH*S4-1],outline=(110,110,128),width=1)
Y2=Y
Y+=VH*S4+16
Y=box(X,Y,VW*S4,None,FG,[
 ("F340_INVENTORY_DrawPanel_ScrollTextLine walks the string and subtracts 64 from every A-Z, with the comment",FG,f_s),
 ("\"Do not use default characters in font but rather special characters for scrolls\". 'A' (65) becomes 1,",FG,f_s),
 ("'Z' (90) becomes 26. Those are the low code points of graphic 557 - the ornate, slanted alphabet I had",FG,f_s),
 ("previously called unreachable. It is the scroll face, and this is the only thing that selects it.",FG,f_s),
 ("",DIM,f_s),
 ("The line is centred with x = 162 - (6 * length) / 2 and the block with y = 92 - (7 * lines) / 2, printed",FG,f_s),
 ("black on white. The French build adds a second rule, c >= '{' -> c - 96, which maps code 125 to 29 - the",FG,f_s),
 ("scroll apostrophe, and explains why the French graphic 557 has content at code 29 where English is blank.",FG,f_s)])
# side by side alphabet
AX=X+VW*S4+34
d.text((AX,Y2),"the two alphabets, 5x",fill=ACC,font=f_h)
yy=Y2+32; SA=5
for lab,scr,col in (("ASCII 65-90, the interface face","normal",(235,232,224)),
                    ("codes 1-26, the scroll face","scroll",GOLD)):
    d.text((AX,yy),lab,fill=DIM,font=f_l); yy+=18
    for row,seg in enumerate(("ABCDEFGHI","JKLMNOPQR","STUVWXYZ")):
        xx=AX
        for ch in seg:
            c=ord(ch)-(64 if scr=="scroll" else 0)
            for r in range(6):
                for bb in range(5):
                    if (FONT[r*128+c]>>(4-bb))&1: d.rectangle([xx+bb*SA,yy+r*SA,xx+bb*SA+SA-1,yy+r*SA+SA-1],fill=col)
            xx+=6*SA
        yy+=7*SA
    yy+=22
BOTL=Y

# ---- bottom right: 562 layout + icon addressing ----
YY=max(MIDB,RIGHTB)+30
YY=box(X2,YY,900,"Where the coordinates come from",GOLD,[
 ("Graphic 562 is not artwork: it is 1826 bytes of C globals, loaded straight over G000 to G066. The catch is",FG,f_s),
 ("that the linker laid them out in REVERSE declaration order, so offset(G) = the total size of everything",FG,f_s),
 ("declared after it. G021, the six dungeon-view palettes, lands at 1826 - 548 = 1278 - which is exactly where",FG,f_s),
 ("the palettes were found empirically. Every box then falls out at the right place, and each one is confirmed",FG,f_s),
 ("by the graphic that gets blitted into it:",FG,f_s),
 ("",DIM,f_s),
 ("  G032_Box_Panel        @ 904   X 80-223  Y  52-124   144 x 73   =  graphics 20 23 25 27 40",GREEN,f_m),
 ("  G033_Box_ArrowOrEye   @ 896   X 83-98   Y  57-65     16 x  9   =  graphics 18 and 19",GREEN,f_m),
 ("  G034_Box_Circle       @ 888   X105-136  Y  53-79     32 x 27   =  graphic 29",GREEN,f_m),
 ("  G035_Box_Food         @ 880   X112-159  Y  60-68     48 x  9   =  graphic 30",GREEN,f_m),
 ("  G036_Box_Water        @ 872   X112-159  Y  83-91     48 x  9   =  graphic 31",GREEN,f_m),
 ("  G037_Box_Poisoned     @ 864   X112-207  Y 105-119    96 x 15   =  graphic 32",GREEN,f_m),
 ("  G048_Box_Mouth        @ 432   X 55-72   Y  12-29     18 x 18   =  graphic 33",GREEN,f_m),
 ("  G049_Box_Eye          @ 424   X 11-28   Y  12-29     18 x 18   =  graphic 33",GREEN,f_m),
 ("",DIM,f_s),
 ("Eight boxes, eight exact dimension matches. The layout is right.",FG,f_s)])
YY+=14
YY=box(X2,YY,900,"Object icons",BLUE,[
 ("224 icons live in seven graphics, 42 to 48, each 256 x 32 - sixteen columns of 16 x 16, two rows.",FG,f_s),
 ("G026_ai_Graphic562_IconGraphicFirstIconIndex is (0, 32, 64, 96, 128, 160, 192), so the strip is found by",FG,f_s),
 ("walking that table, and the icon inside it by",FG,f_s),
 ("",DIM,f_s),
 ("  source x = (icon & 0x000F) << 4        source y = icon & 0x0FF0",BLUE,f_m),
 ("",DIM,f_s),
 ("The second mask does double duty: it strips the column and, because rows are 16 pixels tall, already is the",FG,f_s),
 ("y coordinate. No multiply anywhere in the path.",FG,f_s)])
YY+=14
YY=box(X2,YY,900,"The food and water bars",VIOLET,[
 ("  width = min(amount + 1024, 3071) >> 5        amount runs -1024 (starving) to 2048 (full)",BLUE,f_m),
 ("  bar   at (113, y),     7 px tall,  brown for food, blue for water",BLUE,f_m),
 ("  shadow at (115, y+2),  same width, black - drawn first, so the bar sits on top of it",BLUE,f_m),
 ("",DIM,f_s),
 ("Below zero the colour changes on its own: yellow under 0, red under -512. The bar keeps its length, so a",FG,f_s),
 ("starving champion shows a short red bar rather than an empty one.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("inventory_panel.png"); print("ok",im.size)
