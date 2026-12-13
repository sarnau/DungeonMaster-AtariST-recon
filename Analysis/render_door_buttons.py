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
BTN=grid(315)                                       # C315_GRAPHIC_FIRST_DOOR_BUTTON, 16 x 9
def bset(v):
    o=2152+v*6; return list(G558[o:o+6])            # G208[0][v]
PCH_D3=list(G558[3106:3122])                        # G198, anchored: the darkest of the four
PCH_D2=list(G558[3090:3106])                        # G199
def frame(o):
    b=list(G558[o:o+8]); return dict(box=b[0:4],bw=b[4],h=b[5],x=b[6],y=b[7])
DOORFRAME={"D3L":frame(3972),"D3C":frame(3892),"D3R":frame(3812),"D2C":frame(3652),"D1C":frame(3412)}
DOORG={"D3L":108,"D3C":108,"D3R":108,"D2C":109,"D1C":110}
def shrink(src,dw,dh,pch=None):
    sh=len(src); sw=len(src[0])
    out=[]
    for r in range(dh):
        sy=(r*sh)//dh; row=[]
        for c in range(dw):
            v=src[sy][(c*sw)//dw]
            row.append(pch[v]//10 if pch else v)
        out.append(row)
    return out
BTN_D2=shrink(BTN,12,6,PCH_D2)
BTN_D3=shrink(BTN,6,4,PCH_D3)

VW,VH=224,136
vp=[[12]*VW for _ in range(VH)]
def blit(src,x,y,transp=10):
    for r in range(len(src)):
        for c in range(len(src[0])):
            v=src[r][c]
            if v==transp: continue
            if 0<=y+r<VH and 0<=x+c<VW: vp[y+r][x+c]=v
BUTTONS={"D3R":(BTN_D3,0),"D3C":(BTN_D3,1),"D2C":(BTN_D2,2),"D1C":(BTN,3)}
for nm in ("D3L","D3R","D3C","D2C","D1C"):
    f=DOORFRAME[nm]; g2=grid(DOORG[nm])
    if nm in BUTTONS:
        b,vi=BUTTONS[nm]; bx=bset(vi)
        blit(b,bx[0],bx[2])
    blit(g2,f['box'][0],f['box'][2])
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
im=Image.new('RGB',(2700,1700),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the door buttons",fill=FG,font=f_t)
d.text((40,68),"One 16 x 9 bitmap, four places it can appear, and a clickable rectangle that only exists because something drew it.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"Five doors, four buttons",fill=ACC,font=f_sh); Y+=34
S=5
im.paste(toimg(vp,S),(X,Y))
d.rectangle([X,Y,X+VW*S-1,Y+VH*S-1],outline=(110,110,128),width=1)
for nm,vi in (("D3R",0),("D3C",1),("D2C",2),("D1C",3)):
    b=bset(vi)
    d.rectangle([X+b[0]*S-2,Y+b[2]*S-2,X+(b[1]+1)*S+1,Y+(b[3]+1)*S+1],outline=GOLD,width=2)
f=DOORFRAME["D3L"]
d.rectangle([X+f['box'][0]*S,Y+f['box'][2]*S,X+(f['box'][1]+1)*S-1,Y+(f['box'][3]+1)*S-1],outline=RED,width=2)
d.text((X+f['box'][0]*S,Y+(f['box'][3]+1)*S+4),"D3L - the one front-facing door position with no button",fill=RED,font=f_l)
Y+=VH*S+30
d.text((X,Y),"A composite that could never occur - all five front-facing door positions drawn at once, each with its real",fill=FG,font=f_s); Y+=18
d.text((X,Y),"bitmap at its real frame box. Gold marks the four button positions; D2 and D3 use the shrunk, darkened copies.",fill=DIM,font=f_s); Y+=28
Y=box(X,Y,VW*S,"The button always sits immediately right of its door",GOLD,[
 ("  door frame box                  button box",DIM,f_m),
 ("  D3L  x  24- 71  y 28- 67        none",RED,f_m),
 ("  D3C  x  88-135  y 28- 67        x 136-141  y 41-44    6 x 4",BLUE,f_m),
 ("  D3R  x 150-197  y 28- 67        x 199-204  y 41-44    6 x 4",BLUE,f_m),
 ("  D2C  x  80-143  y 24- 82        x 144-155  y 42-47   12 x 6",BLUE,f_m),
 ("  D1C  x  64-159  y 17-102        x 160-175  y 44- 52  16 x 9",BLUE,f_m),
 ("",DIM,f_s),
 ("Every button starts exactly one pixel past the right edge of its door. D3L's would fall on x 72-77 -",FG,f_s),
 ("inside the D2L wall block, which is drawn later and would cover it - and there is simply no call for it",FG,f_s),
 ("in the D3L case of the renderer.",FG,f_s)])
LEFTB=Y

X2=1240; Y=118
d.text((X2,Y),"One bitmap, two derived",fill=ACC,font=f_sh); Y+=34
S2=10
gx=X2
for g2,lab,sub in ((BTN,"graphic 315","16 x 9, the only door button in the game"),
                   (BTN_D2,"derived 103","12 x 6, shrunk with G199 for D2C"),
                   (BTN_D3,"derived 102","6 x 4, shrunk with G198 for D3C and D3R")):
    im.paste(toimg(g2,S2,transp=10),(gx,Y))
    d.rectangle([gx,Y,gx+len(g2[0])*S2-1,Y+len(g2)*S2-1],outline=(100,100,116),width=1)
    d.text((gx,Y+len(g2)*S2+8),lab,fill=FG,font=f_h)
    d.text((gx,Y+len(g2)*S2+28),sub,fill=DIM,font=f_l)
    gx+=len(g2[0])*S2+40
Y+=9*S2+58
Y=box(X2,Y,1380,None,FG,[
 ("  G197_auc_Graphic558_DoorButtonCoordinateSet[1]      one set",BLUE,f_m),
 ("  G208_aaauc_Graphic558_DoorButtonCoordinateSets[1][4][6]   four views: D3R, D3C, D2C, D1C",BLUE,f_m),
 ("",DIM,f_s),
 ("Both arrays are dimensioned [1]. There is exactly one door button in Dungeon Master, and every call site",FG,f_s),
 ("passes M00_INDEX_TO_ORDINAL(C0_DOOR_BUTTON) as a literal. The whole indirection - ordinal, coordinate-set",FG,f_s),
 ("index, per-view boxes - exists for a table with one row.",FG,f_s),
 ("",DIM,f_s),
 ("D3R and D3C share derived bitmap 102, D2C gets 103, and D1C uses the native graphic. Both are built the",FG,f_s),
 ("first time they are needed and cached. The palette-change tables that darken them,",FG,f_s),
 ("G198_..._PaletteChanges_DoorButtonAndWallOrnament_D3 and G199_..._D2, are shared with the wall ornaments -",FG,f_s),
 ("the name says so.",FG,f_s)])
Y+=16
Y=box(X2,Y,1380,"Drawn into the viewport, not into the door",VIOLET,[
 ("  Blit(bitmap, G296_puc_Bitmap_Viewport, coordinateSet, 0, 0, coordinateSet[BYTE_WIDTH],",BLUE,f_m),
 ("       C112_BYTE_WIDTH_VIEWPORT, C10_COLOR_FLESH)",BLUE,f_m),
 ("",DIM,f_s),
 ("A door *ornament* is blitted into G074_puc_Bitmap_Temporary - the door being assembled - with",FG,f_s),
 ("C09_COLOR_GOLD transparent. A door *button* goes straight into the viewport with C10_COLOR_FLESH, before",FG,f_s),
 ("the door itself is drawn. It is part of the wall, not part of the door, which is why it survives the door",FG,f_s),
 ("opening and sliding away.",FG,f_s)])
Y+=16
Y=box(X2,Y,1380,"The clickable box is a side effect of drawing",GREEN,[
 ("  if (viewDoorButtonIndex == C3_VIEW_DOOR_BUTTON_D1C) {",BLUE,f_m),
 ("      bitmap = GetNativeBitmapOrGraphic(nativeBitmapIndex);",BLUE,f_m),
 ("      CopyBytes(coordinateSet, G291_aauc_DungeonViewClickableBoxes[C05_VIEW_CELL_DOOR_BUTTON_OR_WALL_ORNAMENT], 4);",BLUE,f_m),
 ("  }",BLUE,f_m),
 ("",DIM,f_s),
 ("Only the D1C case records a hit box, so only the door directly in front of you can be clicked. COMMAND.C",FG,f_s),
 ("then tests  DOOR->Button && IsPointInBox(box, x, y - 33)  - the 33 being the viewport's own offset down",FG,f_s),
 ("the screen.",FG,f_s),
 ("",DIM,f_s),
 ("Slot 5 of that six-entry array is named C05_VIEW_CELL_DOOR_BUTTON_OR_WALL_ORNAMENT and is genuinely",FG,f_s),
 ("shared: F107 writes the same slot when it draws a wall ornament at D1C. Whichever of the two was drawn",FG,f_s),
 ("last owns the rectangle - and since a square is either a door or a wall, never both, they cannot collide.",FG,f_s),
 ("Every frame starts by writing 255 into the first byte of all six boxes, so a rectangle nothing drew this",FG,f_s),
 ("frame fails the containment test and cannot be clicked.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("door_buttons.png"); print("ok",im.size)
