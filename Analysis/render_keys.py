import sys, os, struct, collections, csv
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T, dmtext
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
G558=raw(558); G559=raw(559)
OI=[struct.unpack_from('>hBBH',G559,1958+6*i) for i in range(180)]
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}
VSQ=["D3C","D3L","D3R","D2C","D2L","D2R","D1C","D1L","D1R","D0C","D0L","D0R","D3R2","D3L2"]
WF={VSQ[k]:list(G558[4172+8*k:4172+8*k+8]) for k in range(14)}
GW={"D3C":88,"D3L":88,"D3R":88,"D2C":87,"D2L":87,"D2R":87,"D1C":86,"D1L":86,"D1R":86,
    "D0L":85,"D0R":84,"D3L2":89,"D3R2":89}
G194=list(G558[3146:3206])
def wset(s,v):
    o=2410+(s*13+v)*6; return list(G558[o:o+6])
CACHE={}
def g(i):
    if i not in CACHE: CACHE[i]=grid(i)
    return CACHE[i]
FLOOR=grid(75); CEIL=grid(76)
def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29): vp[r]=list(CEIL[r])
    for r in range(70): vp[66+r]=list(FLOOR[r])
    return vp
def blit(vp,src,fr,transp=10):
    x1,x2,y1,y2,bw,h,sx,sy=fr
    if bw==0: return
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            v=src[sy+r][sx+c]
            if v!=transp: vp[y1+r][x1+c]=v
def wall(vp,name,fliph=False):
    gg=g(GW[name]); src=[row[::-1] for row in gg] if fliph else gg
    blit(vp,src,WF[name])
def ornament(vp,n):
    b=wset(G194[n],12); gg=g(122+2*n)
    for r in range(len(gg)):
        for c in range(len(gg[0])):
            v=gg[r][c]
            if v!=10: vp[b[2]+r][b[0]+c]=v
def corridor(orn=None):
    vp=background()
    wall(vp,"D3L2"); wall(vp,"D3R2",True)
    wall(vp,"D3L"); wall(vp,"D3R"); wall(vp,"D3C")
    wall(vp,"D2L"); wall(vp,"D2R")
    wall(vp,"D1L"); wall(vp,"D1R"); wall(vp,"D1C")
    if orn is not None: ornament(vp,orn)
    wall(vp,"D0L"); wall(vp,"D0R")
    return vp
def toimg(gr,scale=1,transp=None):
    h=len(gr); wd=len(gr[0]); im2=Image.new('RGB',(wd,h))
    im2.putdata([(46,46,56) if (transp is not None and gr[y][x]==transp) else PAL[gr[y][x]] for y in range(h) for x in range(wd)])
    return im2.resize((wd*scale,h*scale),Image.NEAREST) if scale>1 else im2
IF=(0,32,64,96,128,160,192)
def icon(idx):
    k=0
    while k<7 and IF[k]<=idx: k+=1
    k-=1
    g2=g(42+k); li=idx-IF[k]
    sx,sy=((li&15)<<4, li&0x0FF0)
    return [[g2[sy+r][sx+c] for c in range(16)] for r in range(16)]

# ---- census ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
BC=dmtext.BYTECOUNT
M={}
for m in w0.maps_info():
    r=w0.maps[m['index']]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',r)
    W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1; wo=Bf&0xF; ct=(Cf>>4)&0xF
    meta=w0.rawMapOff+rawo+W*H+ct
    M[m['level']]=list(w0.d[meta:meta+wo])
def junk_icon(i):
    v=struct.unpack_from('>H',w0.d,w0.thingOff[10]+4*i+2)[0]
    return OI[127+(v&0x7F)][0]
def nextof(t):
    tt=(t>>10)&0xF; return struct.unpack_from('>H',w0.d,w0.thingOff[tt]+BC[tt]*(t&0x3FF))[0]
KEYS=collections.Counter(); KEYLOC=collections.defaultdict(list)
for mi,x,y,sq,cell,tt,idx in w0.things():
    if tt!=10: continue
    ic=junk_icon(idx)
    if 176<=ic<=191:
        KEYS[ic]+=1; KEYLOC[ic].append((mi['level'],x,y,cell,T.SQ[(sq>>5)&7]))
cloc={}
for mi,x,y,sq,cell,tt,idx in w0.things():
    if tt==9: cloc[idx]=(mi['level'],x,y,cell)
for ci in range(w0.thingCount[9]):
    t=struct.unpack_from('>H',w0.d,w0.thingOff[9]+8*ci+2)[0]; n=0
    while t!=0xFFFE and n<40:
        if ((t>>10)&0xF)==10:
            ic=junk_icon(t&0x3FF)
            if 176<=ic<=191:
                KEYS[ic]+=1; KEYLOC[ic].append(("chest",)+cloc[ci])
        t=nextof(t); n+=1
LOCKS=[]
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3 or (sq>>5)&7 not in (0,6): continue
    se=w0.sensor(ti)
    if 176<=se['data']<=191:
        o=se['ornamentOrdinal']
        wo=M[mi['level']][o-1] if o and o-1<=len(M[mi['level']])-1 else None
        LOCKS.append((mi['level'],x,y,cell,se,wo))
LOCKS.sort(key=lambda r:(r[0],r[1],r[2],r[3]))
BYKEY=collections.Counter(r[4]['data'] for r in LOCKS)
BYTYPE=collections.Counter(r[4]['type'] for r in LOCKS)
ORN=collections.Counter(r[5] for r in LOCKS)
ORNKEYS=collections.defaultdict(set)
for r in LOCKS: ORNKEYS[r[5]].add(r[4]['data'])

UNUSED=[k for k in range(176,192) if KEYS.get(k,0)==0 and BYKEY.get(k,0)==0]
ONCE=sum(1 for r in LOCKS if r[4]['onceOnly'])
CONSUMING=sum(1 for r in LOCKS if r[4]['type'] in (4,11,17))

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240); CYAN=(120,230,225)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12); f_xs=F(10)
im=Image.new('RGB',(3500,3400),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the keys and the locks",fill=FG,font=f_t)
d.text((40,68),"Sixteen keys, sixty-four locks, and a keyhole picture that usually will not tell you which key it wants.",fill=DIM,font=f_s)
def box(x,y,wd,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
X=40; Y=118
d.text((X,Y),"The sixteen keys  -  icons 176 to 191",fill=ACC,font=f_sh); Y+=32
S=4
for k in range(16):
    ic=176+k; gx=X+k*(16*S+30)
    im.paste(toimg(icon(ic),S,transp=1),(gx,Y))
    d.rectangle([gx,Y,gx+16*S-1,Y+16*S-1],outline=(100,100,116),width=1)
    n=KEYS.get(ic,0); l=BYKEY.get(ic,0)
    col = RED if (n==0 and l==0) else (GOLD if n else FG)
    d.text((gx,Y+16*S+6),"%d"%ic,fill=col,font=f_l)
    d.text((gx,Y+16*S+20),NAMES[ic].replace(" KEY",""),fill=col,font=f_xs)
    d.text((gx,Y+16*S+33),"%d key / %d lock"%(n,l),fill=col,font=f_xs)
Y+=16*S+56
Y=box(X,Y,16*(16*S+30)-30,None,FG,[
 ("Forty-four key objects are placed in the dungeon and sixty-four locks want one. Every key type that exists somewhere has at least one lock, and every lock's key exists -",FG,f_s),
 ("except two. ONYX KEY (182) and SAPPHIRE KEY (187) appear nowhere at all: no object, no lock, nothing. They exist only as an icon and a name.",RED,f_s),
 ("",DIM,f_s),
 ("GOLD KEY is the workhorse with 13 copies and 15 locks; IRON KEY has 8 and 8. At the other end, SQUARE KEY, WINGED KEY, MASTER KEY-side EMERALD KEY and RUBY KEY",FG,f_s),
 ("each exist in ones and twos. MASTER KEY has a single copy on level 11 and two locks on level 6 - and since a level-6 lock consumes it, only one of the two can ever open.",GOLD,f_s)])
Y+=20
d.text((X,Y),"The sixteen keyholes  -  wall ornaments, front view",fill=ACC,font=f_sh); Y+=32
OL=sorted(ORN)
SO=2
maxh=max(len(g(122+2*o)) for o in OL)
for k,o in enumerate(OL):
    gg=g(122+2*o); gx=X+k*(96*SO+16)
    im.paste(toimg(gg,SO,transp=10),(gx,Y))
    d.rectangle([gx,Y,gx+len(gg[0])*SO-1,Y+len(gg)*SO-1],outline=(100,100,116),width=1)
    ks=sorted(ORNKEYS[o])
    d.text((gx,Y+maxh*SO+8),"ornament %d   %d lock%s"%(o,ORN[o],"" if ORN[o]==1 else "s"),fill=GOLD if len(ks)==1 else FG,font=f_l)
    yy=Y+maxh*SO+22
    for kk in ks[:6]:
        d.text((gx,yy),NAMES[kk],fill=DIM,font=f_xs); yy+=12
Y+=maxh*SO+22+6*12+16
TOPB=Y
d.text((X,Y),"Four of them on the wall",fill=ACC,font=f_sh); Y+=32
VS=2; STEP=224*VS+22
def shot(vp,label,gx,gy,lc=None):
    im.paste(toimg(vp,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=lc or FG,font=f_l)
for k,o in enumerate((5,25,30,1)):
    ks=sorted(ORNKEYS[o])
    lab=", ".join(NAMES[x] for x in ks)
    if len(lab)>44: lab="%d different keys"%len(ks)
    shot(corridor(o),"ornament %d   %d lock%s   %s"%(o,ORN[o],"" if ORN[o]==1 else "s",lab),X+k*STEP,Y,
         GOLD if len(ks)==1 else FG)
Y+=136*VS+34+8
Y=box(X,Y,4*STEP-22,None,FG,[
 ("Ornament 5 is a plain keyhole plate and it is used for six different keys across twelve locks - iron, key of B, solid, gold, topaz and emerald. Ornament 26, the blue",FG,f_s),
 ("crystal, covers gold and solid across thirteen. So for twenty-five of the sixty-four locks the picture on the wall tells you nothing about which key fits.",FG,f_s),
 ("",DIM,f_s),
 ("Six ornaments are key-specific and do tell you: 25 the skull (skeleton key, 7 locks), 30 the sunburst (RA key, 4), 27 (tourquoise, 4), 23 (cross, 3), 21 (key of B, 3),",FG,f_s),
 ("31 (master key, 2). And ornament 1 is not a keyhole at all - it is an ALCOVE. Level 10 (22,19) wants the ruby key put on the shelf rather than turned in a lock.",GOLD,f_s)])
LEFTB=Y

X2=40; Y=LEFTB+20
d.text((X2,Y),"How a lock works",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,1560,None,FG,[
 ("F275_aszz_SENSOR_IsTriggeredByClickOnWall, for sensor types 3, 4, 11 and 17:",FG,f_s),
 ("",DIM,f_s),
 ("   DoNotTriggerSensor = ((SensorData == F032_aaaY_OBJECT_GetType(LeaderHandObject)) == Sensor->A.RevertEffect);",BLUE,f_m),
 ("",DIM,f_s),
 ("One line. The lock compares its Data against the type of whatever is in the leader's hand, and RevertEffect",FG,f_s),
 ("inverts the answer - so a lock can equally be built to fire when you are holding the wrong thing.",FG,f_s),
 ("",DIM,f_s),
 ("Consuming the key is separate, and happens after the sensor has been accepted:",GOLD,f_s),
 ("",DIM,f_s),
 ("   if (!G415_B_LeaderEmptyHanded && ((SensorType == C004_..._SPECIFIC_OBJECT_REMOVED) ||",BLUE,f_m),
 ("                                     (SensorType == C011_..._REMOVED_ROTATE_SENSORS) ||",BLUE,f_m),
 ("                                     (SensorType == C017_..._REMOVED_REMOVE_SENSOR))) {",BLUE,f_m),
 ("           Generic = (GENERIC*)F156_afzz_DUNGEON_GetThingData(LeaderHandObject);",BLUE,f_m),
 ("           Generic->Next = C0xFFFF_THING_NONE;",BLUE,f_m),
 ("           F298_aqzz_CHAMPION_GetObjectRemovedFromLeaderHand();",BLUE,f_m),
 ("           LeaderHandObject = C0xFFFF_THING_NONE;",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("The key is not stored in the wall and it does not fall on the floor. Its Next is set to THING_NONE and it is",FG,f_s),
 ("taken out of the hand - the object is simply orphaned. A key turned in a type-4 lock is destroyed.",RED,f_s),
 ("",DIM,f_s),
 ("   %d of the %d locks are type 4, 11 or 17 and eat the key"%(CONSUMING,len(LOCKS)),GOLD,f_m),
 ("   %d are once-only and disable themselves the moment they fire"%ONCE,GOLD,f_m),
 ("",DIM,f_s),
 ("Fifty-four locks eat a key and only forty-four keys exist, so most of them are strictly one-shot puzzles - and",FG,f_s),
 ("fifty-nine set OnceOnly as well, rewriting their own sensor type to 0 so that a second identical key would find",FG,f_s),
 ("nothing there at all.",FG,f_s)])
Y+=18
Y=box(X2,Y,1560,"The other four kinds of lock",VIOLET,[
 ("   type  3   click with specific object            8 locks   tests the key but does not take it",VIOLET,f_m),
 ("   type  4   click with specific object removed   54 locks   takes it and destroys it",VIOLET,f_m),
 ("   type 13   single object storage, rotate sensors 1 lock    level 3 (10,30), a gold key",VIOLET,f_m),
 ("   type  2   click with any object                 1 lock    level 10 (22,19), the ruby key alcove",VIOLET,f_m),
 ("",DIM,f_s),
 ("Type 13 is the only one that gives the key back. An empty-handed click takes the stored object out of the wall",FG,f_s),
 ("and puts it in the leader's hand; a click holding the right object puts it in. Either way the sensors on that",FG,f_s),
 ("cell are rotated, so the wall shows a different face afterwards.",FG,f_s),
 ("",DIM,f_s),
 ("Type 2 is not a click at all here. On an alcove square F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval reads it",FG,f_s),
 ("as 'an object of type Data was put on this square', so level 10 (22,19) is a shelf that wants the ruby key laid",FG,f_s),
 ("on it - and it will notice when you take it back.",FG,f_s),
 ("",DIM,f_s),
 ("Eight locks of type 3 test the key without consuming it. Four of them are stacked on one cell at level 10 (0,5),",FG,f_s),
 ("where a single solid key fires four sensors at four different targets - and then a fifth sensor on the same cell,",GOLD,f_s),
 ("type 4, takes the key away. Five sensors, one click.",GOLD,f_s)])
Y+=18
Y=box(X2,Y,1560,"Keys cannot be thrown through doors",BLUE,[
 ("PROJEXPL.C, in the test that lets a projectile through a closed door:",FG,f_s),
 ("",DIM,f_s),
 ("   && ((ProjectileAssociatedThingType != C10_THING_TYPE_JUNK)",BLUE,f_m),
 ("       || ((IconIndex = F033_aaaz_OBJECT_GetIconIndex(Thing)) < 0)",BLUE,f_m),
 ("       || (!((IconIndex >= C176_ICON_JUNK_IRON_KEY) && (IconIndex <= C191_ICON_JUNK_MASTER_KEY))))",BLUE,f_m),
 ("",DIM,f_s),
 ("Added in DM 1.1 as CHANGE2_04_IMPROVEMENT. The comment gives the reason outright: in earlier versions this",FG,f_s),
 ("could prevent the player from completing the game when throwing a required key through a locked door. The whole",FG,f_s),
 ("key range 176 to 191 is named in one test, which is the only place in the engine that treats keys as a class.",FG,f_s)])

X3=1990; Y=TOPB
d.text((X3,Y),"Every key in the dungeon",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"  icon  key               copies  locks",fill=DIM,font=f_m); Y+=20
for ic in range(176,192):
    n=KEYS.get(ic,0); l=BYKEY.get(ic,0)
    col = RED if (n==0 and l==0) else (GOLD if n>=8 else FG)
    d.text((X3,Y),"   %3d  %-16s   %3d    %3d"%(ic,NAMES[ic],n,l),fill=col,font=f_m); Y+=18
d.text((X3,Y),"  --------------------------------------",fill=BOXED,font=f_m); Y+=18
d.text((X3,Y),"  TOTAL                     %3d    %3d"%(sum(KEYS.values()),len(LOCKS)),fill=CYAN,font=f_m); Y+=28
d.text((X3,Y),"All 64 locks",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"  level  pos     cell  type  key              orn  target",fill=DIM,font=f_m); Y+=20
for lv,x,y,cell,se,wo in LOCKS:
    tgt = "local" if se['localEffect'] else "(%2d,%2d)c%d"%(se['targetX'],se['targetY'],se['targetCell'])
    col = GOLD if se['type']!=4 else FG
    d.text((X3,Y),"   %2d   (%2d,%2d)   %d   t%-3d %-16s %3s  %s%s"%(lv,x,y,cell,se['type'],NAMES[se['data']],str(wo),tgt,
           "  once" if se['onceOnly'] else ""),fill=col,font=f_m); Y+=17

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("keys.png"); print("ok",im2.size)
