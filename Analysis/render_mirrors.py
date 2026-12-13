import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings as T
import dmchampions as C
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
FONT=raw(557)
MW,MH,MIRROR=grid(208)
SW2,SH2,SIDE=grid(207)
_,_,PORTRAITS=grid(26)
G558=raw(558)
BOX_PORTRAIT=list(G558[len(G558)-20:len(G558)-16])     # G109, first-declared -> last in the blob

# ---- level 0: squares, mirrors and champions ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
d0=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
MI=w0.maps_info()[0]
W,H=MI['w'],MI['h']
SQT=[[w0.d[MI['start']+x*H+y]>>5 & 7 for y in range(H)] for x in range(W)]
mirrors={}; champs={}
for mi,x,y,sq,cell,tt,ti in w0.things():
    if mi['level']!=0: continue
    if tt==3:
        v=struct.unpack_from('>H',w0.d,w0.thingOff[3]+8*ti+2)[0]
        if (v&0x7F)==127: mirrors[(x,y)]=(v>>7,cell)
    if tt==2:
        try: champs[(x,y)]=C.parse(d0.decode(d0.texts()[ti][3],'scroll'))
        except Exception: pass
PAIR={}
for (mx,my),(idx,cell) in mirrors.items():
    best=min(champs,key=lambda p:abs(p[0]-mx)+abs(p[1]-my))
    PAIR[(mx,my)]=(idx,cell,champs[best] if abs(best[0]-mx)+abs(best[1]-my)<=1 else None,best)

def portrait(i):
    cx,cy=(i&7)<<5,(i>>3)*29
    return [[PORTRAITS[cy+r][cx+c] for c in range(32)] for r in range(29)]

# ---- the mirror with a portrait in it, at the D1C geometry ----
VP=[[12]*224 for _ in range(136)]
MX,MY=112-MW//2, BOX_PORTRAIT[2]-7
for r in range(MH):
    for c in range(MW):
        v=MIRROR[r][c]
        if v!=10: VP[MY+r][MX+c]=v
P=portrait(1)
for r in range(29):
    for c in range(32):
        v=P[r][c]
        if v!=1: VP[BOX_PORTRAIT[2]+r][BOX_PORTRAIT[0]+c]=v

def toimg(g,pal,scale=1,transp=None):
    h=len(g); w=len(g[0])
    im=Image.new('RGB',(w,h))
    im.putdata([(44,44,54) if (transp is not None and g[y][x]==transp) else pal[g[y][x]] for y in range(h) for x in range(w)])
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
im=Image.new('RGB',(2900,2300),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the champion mirrors",fill=FG,font=f_t)
d.text((40,68),"Twenty-four wall ornaments in the Hall of Champions, each with a sensor that carries a portrait index and a text thing next door that carries the champion.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"The ornament, and the portrait that lands in it",fill=ACC,font=f_sh); Y+=34
S=6
gx=X
for g2,lab,sub,tr in ((MIRROR,"graphic 208","64 x 43, the face-on mirror",10),
                   (SIDE,"graphic 207","16 x 35, the same ornament edge-on",10),
                   (portrait(1),"one portrait","32 x 29 out of graphic 26, colour 1 transparent",1)):
    im.paste(toimg(g2,PAL,S,transp=tr),(gx,Y))
    d.rectangle([gx,Y,gx+len(g2[0])*S-1,Y+len(g2)*S-1],outline=(100,100,116),width=1)
    d.text((gx,Y+len(g2)*S+6),lab,fill=FG,font=f_h)
    d.text((gx,Y+len(g2)*S+26),sub,fill=DIM,font=f_l)
    gx+=len(g2[0])*S+40
Y+=43*S+56
d.text((X,Y),"flesh, the transparent colour, shown as dark grey",fill=DIM,font=f_l); Y+=28
d.text((X,Y),"Composited the way DUNVIEW.C does it",fill=ACC,font=f_sh); Y+=34
S2=3
im.paste(toimg(VP,PAL,S2),(X,Y))
d.rectangle([X,Y,X+224*S2-1,Y+136*S2-1],outline=(110,110,128),width=1)
d.rectangle([X+BOX_PORTRAIT[0]*S2,Y+BOX_PORTRAIT[2]*S2,X+(BOX_PORTRAIT[1]+1)*S2-1,Y+(BOX_PORTRAIT[3]+1)*S2-1],outline=RED,width=2)
d.text((X+(BOX_PORTRAIT[1]+1)*S2+10,Y+BOX_PORTRAIT[2]*S2),"G109_s_Graphic558_Box_",fill=RED,font=f_l)
d.text((X+(BOX_PORTRAIT[1]+1)*S2+10,Y+BOX_PORTRAIT[2]*S2+18),"ChampionPortraitOnWall",fill=RED,font=f_l)
d.text((X+(BOX_PORTRAIT[1]+1)*S2+10,Y+BOX_PORTRAIT[2]*S2+36),"96-127, 35-63",fill=RED,font=f_l)
Y+=136*S2+16
d.text((X,Y),"The 224 x 136 viewport with the mirror ornament centred and HALK's portrait blitted into G109. The wall",fill=FG,font=f_s); Y+=18
d.text((X,Y),"behind is left flat here; the box is the engine's, and the portrait lands exactly inside the frame.",fill=DIM,font=f_s); Y+=28
Y=box(X,Y,700,"Only at D1C",VIOLET,[
 ("  if (viewWallIndex == C12_VIEW_WALL_D1C_FRONT && G289_i_DungeonView_ChampionPortraitOrdinal--)",BLUE,f_m),
 ("      Blit(graphic 26, viewport, &G109, (ordinal & 7) << 5, (ordinal >> 3) * 29,",BLUE,f_m),
 ("           C128_BYTE_WIDTH, C112_BYTE_WIDTH_VIEWPORT, C01_COLOR_DARK_GRAY)",BLUE,f_m),
 ("",DIM,f_s),
 ("The portrait is only drawn on the wall straight ahead, one square away. From any other angle the mirror",FG,f_s),
 ("is just an ornament. The addressing is the same (i & 7) << 5, (i >> 3) * 29 the status box and the",FG,f_s),
 ("endgame use - three places in the engine, one formula, one 256 x 87 sheet.",FG,f_s)])
LEFTB=Y

X2=1060; Y=118
d.text((X2,Y),"The Hall of Champions, level 0",fill=ACC,font=f_sh); Y+=34
CS=36
GX,GY=X2,Y
for x in range(W):
    for y in range(H):
        t=SQT[x][y]
        col=(40,40,48) if t==0 else (74,70,64)
        d.rectangle([GX+x*CS,GY+y*CS,GX+(x+1)*CS-1,GY+(y+1)*CS-1],fill=col)
for (mx,my),(idx,cell,rec,src) in sorted(PAIR.items()):
    sub=toimg(portrait(idx),PAL,1)
    im.paste(sub.resize((CS-4,CS-4),Image.NEAREST),(GX+mx*CS+2,GY+my*CS+2))
    d.rectangle([GX+mx*CS,GY+my*CS,GX+(mx+1)*CS-1,GY+(my+1)*CS-1],outline=GOLD,width=2)
    d.text((GX+mx*CS+3,GY+my*CS+CS-13),"%d"%idx,fill=GOLD,font=F(10,True))
Y=GY+H*CS+14
d.text((X2,Y),"Nineteen by nineteen squares. Gold marks the twenty-four squares carrying a type-127 sensor; the number",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"is the sensor's data field, which is the portrait index. Dark squares are wall, light are walkable.",fill=DIM,font=f_s); Y+=28
Y=box(X2,Y,W*CS,"Two things per mirror, on two different squares",GREEN,[
 ("  the wall square    SENSOR, type 127, data = portrait index, ornament ordinal 10",BLUE,f_m),
 ("  the square next to it   TEXT, the champion record, encoded in the 5-bit codec",BLUE,f_m),
 ("",DIM,f_s),
 ("Map 0's wall ornament list is  4, 33, 34, 6, 2, 59, 38, 46, 36, 43  - ten entries, and every portrait",FG,f_s),
 ("sensor uses ordinal 10, the last one: wall ornament 43. Its bitmaps are C121_GRAPHIC_FIRST_WALL_ORNAMENT",FG,f_s),
 ("+ 43 * 2 = 207 and 208, two graphics per ornament, face-on and edge-on.",FG,f_s),
 ("",DIM,f_s),
 ("The sensor and the champion are not on the same square, which is why reading the Hall out of the data",FG,f_s),
 ("means pairing each type-127 sensor with the TEXT thing on the square beside it.",FG,f_s)])
MIDB=Y

X3=X; Y=LEFTB+18
Y=box(X3,Y,700,"Clicking one",GOLD,[
 ("F275_aszz_SENSOR_IsTriggeredByClickOnWall dispatches on the sensor type:",FG,f_s),
 ("",DIM,f_s),
 ("  case C127_SENSOR_WALL_CHAMPION_PORTRAIT:",BLUE,f_m),
 ("      F280_agzz_CHAMPION_AddCandidateChampionToParty(sensorData);",BLUE,f_m),
 ("",DIM,f_s),
 ("F280 refuses if the leader's hand is not empty or the party is already four strong, then blits the",FG,f_s),
 ("32 x 29 out of graphic 26 into the champion's own Portrait buffer, decodes the neighbouring TEXT thing",FG,f_s),
 ("for the name, title, statistics and sixteen hidden skills, gives them 1500 + random(256) food and water,",FG,f_s),
 ("and puts them in the first free view cell.",FG,f_s),
 ("",DIM,f_s),
 ("One special case in SENSOR.C: a wall sensor normally needs a leader to click it, but the champion",FG,f_s),
 ("portrait is exempt - it is the only wall sensor that works when the party is empty, which it has to be",FG,f_s),
 ("for the first champion.",FG,f_s)])
Y+=16
Y=box(X3,Y,700,"Two bugs the source annotates",RED,[
 ("BUG0_05  The portrait sensor is visible on every side of its wall square. If another sensor puts an",FG,f_s),
 ("ornament on one of the other sides, the portrait is drawn over that ornament.",FG,f_s),
 ("",DIM,f_s),
 ("BUG0_75  G289_i_DungeonView_ChampionPortraitOrdinal is only reset to 0 when at least one square in the",FG,f_s),
 ("view is a wall. Stand in front of a mirror, then get into a view with no wall square where the square",FG,f_s),
 ("ahead is a fake wall with a random ornament, and the portrait is drawn again. The test that draws it",FG,f_s),
 ("post-decrements the ordinal, so each frame shows a different champion - counting down out of the sheet",FG,f_s),
 ("until the game crashes.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("champion_mirrors.png"); print("ok",im.size)
print("G109 box:",BOX_PORTRAIT,"mirror at",MX,MY)
