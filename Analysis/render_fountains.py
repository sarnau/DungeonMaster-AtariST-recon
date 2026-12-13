import sys, os, struct, csv, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings as T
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
def wset(s,v):
    o=2410+(s*13+v)*6; return list(G558[o:o+6])
FBOX=wset(1,12)
FOUNTAIN=list(struct.unpack_from('>h',G558,3206))
def icon(idx):
    F=(0,32,64,96,128,160,192); k=0
    while k<7 and F[k]<=idx: k+=1
    k-=1
    g2=grid(42+k); li=idx-F[k]
    sx,sy=((li&15)<<4, li&0x0FF0)
    return [[g2[sy+r][sx+c] for c in range(16)] for r in range(16)]
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}

d0=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
LIST={}; RAND={}
for mi in range(d0.mapCount):
    m=d0.maps[mi]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',m)
    lvl=A&0x3F; W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1
    wo=Bf&0xF; rwo=(Bf>>4)&0xF; ct=(Cf>>4)&0xF
    meta=d0.rawMapOff+rawo+W*H+ct
    LIST[lvl]=list(d0.d[meta:meta+wo]); RAND[lvl]=rwo
EXPLICIT=collections.defaultdict(list)
for mi,x,y,s,cell,tt,ti in w0.things():
    if ((s>>5)&7) not in (0,6) or tt!=3: continue
    se=w0.sensor(ti); o=se['ornamentOrdinal']; lvl=mi['level']
    if o and o-1<len(LIST[lvl]) and LIST[lvl][o-1]==35:
        EXPLICIT[lvl].append((x,y,cell,se))

VW,VH=224,136
def viewport():
    vp=[[12]*VW for _ in range(VH)]
    g2=grid(122+35*2)
    for r in range(len(g2)):
        for c in range(len(g2[0])):
            v=g2[r][c]
            if v==10: continue
            vp[FBOX[2]+r][FBOX[0]+c]=v
    return vp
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
im=Image.new('RGB',(2600,1700),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the fountains",fill=FG,font=f_t)
d.text((40,68),"One ornament out of sixty. Three levels name it, two of them place it at random, and one of them wants a coin.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"Ornament 35, at D1C",fill=ACC,font=f_sh); Y+=34
S=3
im.paste(toimg(viewport(),S),(X,Y))
d.rectangle([X,Y,X+VW*S-1,Y+VH*S-1],outline=(100,100,116),width=1)
d.rectangle([X+FBOX[0]*S,Y+FBOX[2]*S,X+(FBOX[1]+1)*S-1,Y+(FBOX[3]+1)*S-1],outline=GOLD,width=2)
Y+=VH*S+14
d.text((X,Y),"G193_ai_Graphic558_FountainOrnamentIndices = {%d}   -   graphic %d, coordinate set 1, x 64-159 y 36-91."%(FOUNTAIN[0],122+35*2),fill=FG,font=f_s); Y+=18
d.text((X,Y),"A single entry. C001_FOUNTAIN_ORNAMENT_COUNT is 1, and every array built around it is dimensioned [1].",fill=DIM,font=f_s); Y+=28
Y=box(X,Y,VW*S,"What a fountain does to what you are holding",BLUE,[
 ("  icon 8 or 9   the waterskin, empty or full   ->  ChargeCount = 3, full",BLUE,f_m),
 ("  icon 195      an empty flask                 ->  Type = C15_POTION_WATER_FLASK",BLUE,f_m),
 ("  anything else                                ->  nothing happens; the click falls",BLUE,f_m),
 ("                                                   through to TouchFrontWall",BLUE,f_m),
 ("",DIM,f_s),
 ("Then DrawChangedObjectIcons, and the leader's Load is adjusted by the difference in the object's weight",FG,f_s),
 ("before and after - water is heavy, and filling a skin at a fountain makes the champion carrying it",FG,f_s),
 ("measurably heavier straight away.",FG,f_s)])
LEFTB=Y
Y+=18
Y=box(X,Y,VW*S,"Where the random ones land",VIOLET,[
 ("F169:  ((((v1 * 31417) >> 1) + (v2 * 11) + OrnamentRandomSeed) >> 2) % 30",VIOLET,f_m),
 ("F170:  v1 = 2000 + (mapX << 5) + mapY",VIOLET,f_m),
 ("       v2 = 3000 + (mapIndex << 6) + width + height",VIOLET,f_m),
 ("       index < ornamentCount  ?  index + 1  :  0",VIOLET,f_m),
 ("",DIM,f_s),
 ("Deterministic, not random: the same dungeon always decorates the same walls the same way. A square gets",FG,f_s),
 ("the fountain when the hash lands on its ordinal, so on level 1 that is a 1-in-30 chance per eligible",FG,f_s),
 ("wall (ordinal 3, random set = the first 3 of 12), and on level 4 the same 1-in-30 (ordinal 3 of 5).",FG,f_s),
 ("",DIM,f_s),
 ("Level 8 lists the fountain at ordinal 11, past its random set of 4, so its two fountains are exactly the",FG,f_s),
 ("two the designers placed by hand.",FG,f_s)])

X2=780; Y=118
d.text((X2,Y),"The four objects that matter",fill=ACC,font=f_sh); Y+=34
S2=5
for k,(ic,lab) in enumerate(((8,"icon 8"),(9,"icon 9"),(195,"icon 195"),(163,"icon 163"),(125,"icon 125"))):
    gx=X2+k*(16*S2+34)
    im.paste(toimg(icon(ic),S2,transp=1),(gx,Y))
    d.rectangle([gx,Y,gx+16*S2-1,Y+16*S2-1],outline=(100,100,116),width=1)
    d.text((gx,Y+16*S2+6),lab,fill=FG,font=f_l)
    d.text((gx,Y+16*S2+21),NAMES.get(ic,"?"),fill=DIM,font=F(10))
Y+=16*S2+46
Y=box(X2,Y,5*(16*S2+34)-34,None,FG,[
 ("Icons 8 and 9 are the same waterskin: F033_aaaz_OBJECT_GetIconIndex adds one when ChargeCount is",FG,f_s),
 ("non-zero, so 8 is the empty skin and 9 the full one. The game's own name table calls 8 WATERSKIN and 9",FG,f_s),
 ("WATER; ReDMCSB's constants are C008_ICON_JUNK_WATER and C009_ICON_JUNK_WATERSKIN, which is the other way",FG,f_s),
 ("round. The range test  icon >= 8 && icon <= 9  covers both states either way.",FG,f_s),
 ("",DIM,f_s),
 ("An EMPTY FLASK is not refilled but retyped: its Type becomes C15_POTION_WATER_FLASK, so it turns into",FG,f_s),
 ("icon 163, a WATER FLASK. The COPPER COIN is here for the level 1 puzzle below.",FG,f_s)])
Y+=18
d.text((X2,Y),"Every fountain in the dungeon",fill=ACC,font=f_sh); Y+=34
d.text((X2,Y),"  level   ordinal   list length   random set   fountain in the random set",fill=DIM,font=f_m); Y+=20
for lvl in sorted(LIST):
    if 35 not in LIST[lvl]: continue
    i=LIST[lvl].index(35)
    inrand = i<RAND[lvl]
    d.text((X2,Y),"    %2d        %2d          %2d          first %d       %s"%(lvl,i+1,len(LIST[lvl]),RAND[lvl],"yes" if inrand else "no"),
           fill=GOLD if inrand else FG,font=f_m); Y+=18
Y+=8
d.text((X2,Y),"  placed explicitly by a sensor:",fill=DIM,font=f_m); Y+=20
for lvl in sorted(EXPLICIT):
    for x,y,cell,se in EXPLICIT[lvl]:
        note="decoration" if se['type']==0 else "type %d, data %d"%(se['type'],se['data'])
        d.text((X2,Y),"    level %2d  (%2d,%2d) cell %d   %s"%(lvl,x,y,cell,note),fill=RED if se['type'] else FG,font=f_m); Y+=18
Y+=10
Y=box(X2,Y,1300,None,FG,[
 ("Three levels name the fountain: 1, 4 and 8. Levels 1 and 4 have it inside their random-ornament set, so",FG,f_s),
 ("it also appears on plain wall squares chosen by a hash of the map coordinates - level 4 has no explicit",FG,f_s),
 ("fountain sensor at all, so every fountain on that level is a random one.",FG,f_s),
 ("",DIM,f_s),
 ("Note what is missing: F171 removes a random ornament that turns out to be an alcove when the square is a",FG,f_s),
 ("fake wall, but there is no equivalent test for fountains. A fake wall can be randomly given a fountain,",FG,f_s),
 ("and filling a waterskin at one works exactly as it would on a real wall.",FG,f_s)])
Y+=16
Y=box(X2,Y,1300,"The coin-operated fountain on level 1",RED,[
 ("  level 1  (18,25) cell 2   sensor type 4, C004_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED",BLUE,f_m),
 ("                            data 125 = COPPER COIN",BLUE,f_m),
 ("                            effect 0 (set), value 1, audible",BLUE,f_m),
 ("                            target (17,26) cell 0",BLUE,f_m),
 ("",DIM,f_s),
 ("(17,26) is a door. Click the fountain with a copper coin in the leader's hand, the coin is consumed, and",FG,f_s),
 ("the door beside it opens. This is the only fountain in the whole dungeon that does anything at all -",FG,f_s),
 ("the other three explicit ones are sensor type 0, disabled, and every random one is pure decoration.",FG,f_s),
 ("",DIM,f_s),
 ("The fountain check runs *after* the alcove check in the same click handler, so a square that was somehow",FG,f_s),
 ("both would behave as an alcove. Ornaments 1, 2, 3 and 35 are disjoint, so it never comes up.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("fountains.png"); print("ok",im.size)
