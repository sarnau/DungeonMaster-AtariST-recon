import sys, os, struct, collections, math
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from PIL import Image, ImageDraw, ImageFont
import numpy as np
SRC="DM v1.2 English"
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
M={}
for m in w0.maps_info():
    r=w0.maps[m['index']]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',r)
    W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1; diff=(Cf>>12)&0xF
    M[m['level']]=dict(W=W,H=H,start=m['start'],diff=diff)
def sq(lv,x,y): return w0.d[M[lv]['start']+x*M[lv]['H']+y]
GG=[]
for mi,x,y,s,cell,tt,ti in w0.things():
    if tt!=3: continue
    st=(s>>5)&7
    if st in (0,6): continue
    se=w0.sensor(ti)
    if se['type']!=6: continue
    B=struct.unpack_from('>H',w0.d,w0.thingOff[3]+8*ti+6)[0]; mult=B>>4
    v=se['value']
    GG.append(dict(lv=mi['level'],x=x,y=y,se=se,hm=mult&0x0F,ticks=mult>>4,rnd=bool(v&8),cnt=v&7,st=T.SQ[st]))
GG.sort(key=lambda g:(g['lv'],g['x'],g['y']))
gsq={(g['lv'],g['x'],g['y']) for g in GG}
trig=collections.defaultdict(list)
for mi,x,y,s,cell,tt,ti in w0.things():
    if tt!=3: continue
    se=w0.sensor(ti)
    if se['localEffect']: continue
    k=(mi['level'],se['targetX'],se['targetY'])
    if k in gsq: trig[k].append((x,y,(s>>5)&7,se))
def realticks(t): return t if t<=127 else ((t-126)<<6)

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
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(3300,2600),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the group generators",fill=FG,font=f_t)
d.text((40,68),"Fifty of them, every one armed by the party stepping on a square, every one re-arming itself. One of them can never fire.",fill=DIM,font=f_s)
def box(x,y,wd,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
# ---- level map ----
def levelmap(lv,gx,gy,cs=13):
    m=M[lv]
    gset={(g['x'],g['y']) for g in GG if g['lv']==lv}
    tset=set()
    for g in GG:
        if g['lv']!=lv: continue
        for x,y,st,se in trig.get((lv,g['x'],g['y']),[]): tset.add((x,y))
    for x in range(m['W']):
        for y in range(m['H']):
            s=sq(lv,x,y); ty=(s>>5)&7
            col={0:(40,40,48),1:(96,96,108),2:(70,70,90),3:(120,110,70),4:(140,110,70),5:(70,110,130),6:(60,60,72)}.get(ty,(40,40,48))
            d.rectangle([gx+x*cs,gy+y*cs,gx+x*cs+cs-2,gy+y*cs+cs-2],fill=col)
    for (x,y) in tset:
        d.rectangle([gx+x*cs,gy+y*cs,gx+x*cs+cs-2,gy+y*cs+cs-2],fill=CYAN)
    for (x,y) in gset:
        d.rectangle([gx+x*cs,gy+y*cs,gx+x*cs+cs-2,gy+y*cs+cs-2],fill=RED)
    for g in GG:
        if g['lv']!=lv: continue
        for x,y,st,se in trig.get((lv,g['x'],g['y']),[]):
            x1=gx+x*cs+cs//2; y1=gy+y*cs+cs//2; x2=gx+g['x']*cs+cs//2; y2=gy+g['y']*cs+cs//2
            d.line([x1,y1,x2,y2],fill=(255,205,110),width=1)
    return m['W']*cs, m['H']*cs
X=40; Y=118
d.text((X,Y),"Where they are   -   red = generator square,  cyan = the party sensor that arms it,  gold = the link",fill=ACC,font=f_sh); Y+=32
COL=480
d.text((X,Y),"level 12  -  eleven, all Black Flame",fill=GOLD,font=f_s)
d.text((X+COL,Y),"level 3  -  eight",fill=GOLD,font=f_s)
d.text((X+2*COL,Y),"level 7  -  six",fill=GOLD,font=f_s)
d.text((X+3*COL,Y),"level 5  -  six",fill=GOLD,font=f_s)
Y+=22
wpx,hpx=levelmap(12,X,Y)
w2,h2=levelmap(3,X+COL,Y)
w3,h3=levelmap(7,X+2*COL,Y)
w4,h4=levelmap(5,X+3*COL,Y)
Y=Y+max(hpx,h2,h3,h4)+30
Y=box(X,Y,1500,None,FG,[
 ("Every one of the sixty triggers in the game is the same thing: a type 3 floor sensor - the party, and only the",FG,f_s),
 ("party - with effect SET. Fifty-two sit on corridor squares, six on teleporters and two on open pits. No creature,",FG,f_s),
 ("no object, no timer, no wall click ever starts a generator.",GOLD,f_s),
 ("",DIM,f_s),
 ("The sensor sends a C05_EVENT_CORRIDOR to the generator's square, and F245_xxxx_TIMELINE_ProcessEvent5_Square_",FG,f_s),
 ("Corridor picks it up. That is the same event that makes a TEXT thing visible - which is why the two live in the",FG,f_s),
 ("same function.",FG,f_s)])
TOPB=Y+20
Y=TOPB
d.text((X,Y),"Generating a group",fill=ACC,font=f_sh); Y+=32
Y=box(X,Y,1560,None,FG,[
 ("F245_xxxx_TIMELINE_ProcessEvent5_Square_Corridor, for a type 6 sensor on the square:",FG,f_s),
 ("",DIM,f_s),
 ("   CreatureCount = Sensor->A.Value;",BLUE,f_m),
 ("   if (M07_GET(CreatureCount, MASK0x0008_RANDOMIZE_GENERATED_CREATURE_COUNT)) {",BLUE,f_m),
 ("           CreatureCount = M02_RANDOM(M07_GET(CreatureCount, MASK0x0007_GENERATED_CREATURE_COUNT));",BLUE,f_m),
 ("   } else {",BLUE,f_m),
 ("           CreatureCount--;",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("   if ((HealthMultiplier = M45_HEALTH_MULTIPLIER(Sensor)) == 0) {",BLUE,f_m),
 ("           HealthMultiplier = G269_ps_CurrentMap->C.Difficulty;",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("   F185_auzz_GROUP_GetGenerated(M40_DATA(Sensor), HealthMultiplier, CreatureCount, M04_RANDOM(4), MapX, MapY);",BLUE,f_m),
 ("",DIM,f_s),
 ("The four-bit Value is a flag and a count: bit 3 randomises, bits 0-2 hold the number. Fixed means Value - 1",FG,f_s),
 ("creatures beyond the first; random means RANDOM(count) extra. The creature type is the sensor's Data, and the",FG,f_s),
 ("group's facing is a fresh random direction.",FG,f_s),
 ("",DIM,f_s),
 ("The health multiplier defaults to the map's own Difficulty when the sensor leaves it at zero - and 44 of the 50",GOLD,f_s),
 ("do. Difficulty climbs 1, 2, 2, 2, 3, 3, 4, 5, 5, 6 as you descend, so the same generator design gets harder with",FG,f_s),
 ("depth without anyone writing a number down. Six sensors override it: three on level 10 ask for 6 on a map whose",FG,f_s),
 ("difficulty is 5, and level 9 (5,12) and level 12 (2,18) and (7,1) ask for less than their map would give.",FG,f_s),
 ("",DIM,f_s),
 ("Inside F185 the health of each creature is",FG,f_s),
 ("   Group->Health[i] = (BaseHealth * HealthMultiplier) + M02_RANDOM((BaseHealth >> 2) + 1);",BLUE,f_m),
 ("",DIM,f_s),
 ("and the whole thing is abandoned if the active group count is within five of the maximum while the generator is",FG,f_s),
 ("on the party's map, or if no GROUP thing is free. A crowded level throttles its own spawners.",GOLD,f_s)])
Y+=18
Y=box(X,Y,1560,"Re-arming itself",VIOLET,[
 ("   if (Sensor->A.OnceOnly) {",BLUE,f_m),
 ("           M44_SET_TYPE_DISABLED(Sensor);",BLUE,f_m),
 ("   } else {",BLUE,f_m),
 ("           if ((Ticks = M46_TICKS(Sensor)) != 0) {",BLUE,f_m),
 ("                   M44_SET_TYPE_DISABLED(Sensor);",BLUE,f_m),
 ("                   if (Ticks > 127) Ticks = (Ticks - 126) << 6;",BLUE,f_m),
 ("                   Event.A.A.Type = C65_EVENT_ENABLE_GROUP_GENERATOR;",BLUE,f_m),
 ("                   M33_SET_MAP_AND_TIME(Event.Map_Time, CurrentMapIndex, GameTime + Ticks);",BLUE,f_m),
 ("                   ... AddEvent ...",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("The generator disables itself by rewriting its own type to 0, then books an event to turn itself back on. The",FG,f_s),
 ("eight-bit delay is piecewise: 1 to 127 are ticks, and 128 to 255 mean (n - 126) * 64, so one field covers both a",FG,f_s),
 ("two-second pause and a twenty-minute one.",FG,f_s),
 ("",DIM,f_s),
 ("Not one of the fifty is once-only, and all fifty carry a delay. Every generator in Dungeon Master re-arms.",GOLD,f_s),
 ("",DIM,f_s),
 ("VOID F246_xxxx_TIMELINE_ProcessEvent65_EnableGroupGenerator(Event)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        for (Thing = GetSquareFirstThing(MapX, MapY); Thing != C0xFFFF_THING_NONE; Thing = GetNextThing(Thing)) {",BLUE,f_m),
 ("                if (M12_TYPE(Thing) == C03_THING_TYPE_SENSOR) {",BLUE,f_m),
 ("                        Sensor = GetThingData(Thing);",BLUE,f_m),
 ("                        if (M39_TYPE(Sensor) == C000_SENSOR_DISABLED) {",BLUE,f_m),
 ("                                Sensor->Type_Data |= C006_SENSOR_FLOOR_GROUP_GENERATOR;",BLUE,f_m),
 ("                                return;",BLUE,f_m),
 ("                        }",BLUE,f_m),
 ("                }",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",DIM,f_s),
 ("Two things to notice. It re-enables the FIRST disabled sensor it finds, not the one that disabled itself - so a",RED,f_s),
 ("square carrying a generator and any other disabled sensor would wake the wrong one. And the loop tests against",RED,f_s),
 ("C0xFFFF_THING_NONE where it means C0xFFFE_THING_ENDOFLIST, the same slip as BUG0_19 in the launchers.",RED,f_s),
 ("",DIM,f_s),
 ("Neither can bite here: no generator square in Dungeon Master carries a second sensor.",GREEN,f_s)])
LEFTB=Y

X2=1640; Y=TOPB
d.text((X2,Y),"All fifty",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"  level  pos      creature                    count       health   re-arm   trig",fill=DIM,font=f_m); Y+=20
for g in GG:
    se=g['se']
    cd = ("RANDOM(%d)+1"%g['cnt']) if g['rnd'] else str(g['cnt'])
    hm = str(g['hm']) if g['hm'] else "map %d"%M[g['lv']]['diff']
    n=len(trig.get((g['lv'],g['x'],g['y']),[]))
    col = RED if n==0 else (GOLD if g['hm'] else FG)
    d.text((X2,Y),"   %2d   (%2d,%2d)  %2d %-24s %-11s %-8s %5d    %d%s"%(
        g['lv'],g['x'],g['y'],se['data'],T.CREATURE.get(se['data'],'?'),cd,hm,realticks(g['ticks']),n,
        "   never fires" if n==0 else ""),fill=col,font=f_m); Y+=17
Y+=12
Y=box(X2,Y,1560,None,FG,[
 ("Level 12 (12,10) is a group generator that nothing in the dungeon points at. It sits on a corridor square with",RED,f_s),
 ("no other sensor on it, and no sensor anywhere on level 12 targets that square. It is a Black Flame spawner that",RED,f_s),
 ("can never be armed - the only dead generator in the game.",RED,f_s),
 ("",DIM,f_s),
 ("Eighteen of the twenty-seven creature types are spawned by a generator somewhere. Black Flame accounts for",FG,f_s),
 ("eleven of the fifty, all of them on level 12; Magenta Worm and Skeleton five each. Seventeen generators",FG,f_s),
 ("randomise the count and thirty-three are fixed. Every one is on a corridor square.",FG,f_s),
 ("",DIM,f_s),
 ("The re-arm delays span 127 to 5824 ticks. The slowest is level 7 (2,19), a skeleton spawner; the fastest four",FG,f_s),
 ("are level 9 (27,15) and the three level 10 wasp and ant-man generators at 192 ticks, which is why that corner",FG,f_s),
 ("of level 10 feels endless.",GOLD,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("generators.png"); print("ok",im2.size)
