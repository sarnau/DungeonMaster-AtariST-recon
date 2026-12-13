import sys, os, struct, collections, csv
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T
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
VSQ=["D3C","D3L","D3R","D2C","D2L","D2R","D1C","D1L","D1R","D0C","D0L","D0R","D3R2","D3L2"]
WF={VSQ[k]:list(G558[4172+8*k:4172+8*k+8]) for k in range(14)}
GW={"D3C":88,"D3L":88,"D3R":88,"D2C":87,"D2L":87,"D2R":87,"D1C":86,"D1L":86,"D1R":86,
    "D0L":85,"D0R":84,"D3L2":89,"D3R2":89}
G191=list(G558[3212:3212+9])                       # view -> bitmap increment
G195=list(G558[3136:3136+9])                       # ornament -> coordinate set
def fset(cs,view):
    o=2248+(cs*9+view)*6; return list(G558[o:o+6])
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
VIEW_D1C=7
def ornament(vp,n):
    cs=G195[n]; b=fset(cs,VIEW_D1C)
    gg=g(247+6*n+G191[VIEW_D1C])
    for r in range(b[5]):
        for c in range(b[1]-b[0]+1):
            v=gg[r][c]
            if v!=10: vp[b[2]+r][b[0]+c]=v
def corridor(orn=None):
    vp=background()
    wall(vp,"D3L2"); wall(vp,"D3R2",True)
    wall(vp,"D3L"); wall(vp,"D3R"); wall(vp,"D3C")
    wall(vp,"D2L"); wall(vp,"D2R")
    wall(vp,"D1L"); wall(vp,"D1R")
    if orn is not None: ornament(vp,orn)
    wall(vp,"D0L"); wall(vp,"D0R")
    return vp
def toimg(gr,scale=1):
    h=len(gr); w=len(gr[0]); im=Image.new('RGB',(w,h))
    im.putdata([PAL[gr[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

# ---- census ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}
MAPS=[]
for m in w0.maps_info():
    r=w0.maps[m['index']]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',r)
    W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1; wo=Bf&0xF; fo=(Bf>>8)&0xF; ct=(Cf>>4)&0xF
    meta=w0.rawMapOff+rawo+W*H+ct
    MAPS.append(dict(m,flist=list(w0.d[meta+wo:meta+wo+fo])))
byl={m['level']:m for m in MAPS}
tot=collections.Counter(); sqk=collections.Counter(); ornuse=collections.Counter()
per=collections.Counter(); rows=[]
for mi,x,y,s,cell,tt,ti in w0.things():
    if tt!=3: continue
    stp=(s>>5)&7
    if stp in (0,6): continue
    se=w0.sensor(ti)
    tot[se['type']]+=1; sqk[T.SQ[stp]]+=1; per[(mi['level'],se['type'])]+=1
    if se['ornamentOrdinal']:
        m=byl[mi['level']]; o=se['ornamentOrdinal']
        ornuse[m['flist'][o-1] if o-1<len(m['flist']) else -1]+=1
    rows.append((mi['level'],x,y,se,stp))
NTOT=sum(tot.values()); NORN=sum(ornuse.values())
d3=collections.Counter(r[3]['data'] for r in rows if r[3]['type']==3)
d8=collections.Counter(r[3]['data'] for r in rows if r[3]['type']==8)
d4=collections.Counter(r[3]['data'] for r in rows if r[3]['type']==4)
eff=collections.Counter((r[3]['effect'],r[3]['revertEffect']) for r in rows)
S2E=list(raw(562)[234:242])

# ---- poster ----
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
im=Image.new('RGB',(3000,3400),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the pressure pads",fill=FG,font=f_t)
d.text((40,68),"293 floor sensors across the dungeon. Only %d of them wear anything you can see; the other %d are bare floor."%(NORN,NTOT-NORN),fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
VS=2; STEP=224*VS+22
def shot(vp,label,gx,gy,lc=None):
    im.paste(toimg(vp,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=lc or FG,font=f_l)
X=40; Y=118
d.text((X,Y),"What a pad looks like - the four floor ornaments that sensors actually wear",fill=ACC,font=f_sh); Y+=32
ORD=sorted(ornuse.items(),key=lambda kv:-kv[1])
for k,(o,n) in enumerate(ORD):
    shot(corridor(o),"floor ornament %d   graphic %d   %d sensors"%(o,247+6*o+G191[VIEW_D1C],n),X+k*STEP,Y,GOLD)
shot(corridor(None),"...and %d floor sensors with no ornament at all"%(NTOT-NORN),X+len(ORD)*STEP,Y,RED)
Y+=136*VS+34
BASE0=corridor(None)
d.text((X,Y),"the same five squares, x 72-152 y 86-122 at 5x, with every changed pixel marked",fill=DIM,font=f_s); Y+=22
ZS=5
def zoom(vp,gx,gy,lab,lc):
    sub=[[vp[r][c] for c in range(72,153)] for r in range(86,123)]
    img=toimg(sub,ZS).convert("RGB"); px=img.load()
    n=0
    for r in range(37):
        for c in range(81):
            if vp[86+r][72+c]!=BASE0[86+r][72+c]:
                n+=1
                px[c*ZS,r*ZS]=(255,70,70)
    im.paste(img,(gx,gy))
    d.rectangle([gx,gy,gx+81*ZS-1,gy+37*ZS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+37*ZS+6),lab%n,fill=lc,font=f_l)
for k,(o,n) in enumerate(ORD):
    zoom(corridor(o),X+k*STEP,Y,"%d pixels",GOLD)
zoom(corridor(None),X+len(ORD)*STEP,Y,"%d pixels",RED)
Y+=37*ZS+34
d.text((X,Y),"All nine floor ornaments, at their D1C size",fill=ACC,font=f_sh); Y+=30
S=4; gx=X
for n in range(9):
    gg=g(247+6*n+G191[VIEW_D1C])
    sub=Image.new('RGB',(len(gg[0]),len(gg)))
    sub.putdata([(46,46,56) if gg[y][x]==10 else PAL[gg[y][x]] for y in range(len(gg)) for x in range(len(gg[0]))])
    im.paste(sub.resize((len(gg[0])*S,len(gg)*S),Image.NEAREST),(gx,Y))
    d.rectangle([gx,Y,gx+len(gg[0])*S-1,Y+len(gg)*S-1],outline=(100,100,116),width=1)
    lab="%d   x%d"%(n,ornuse.get(n,0)) if ornuse.get(n) else "%d"%n
    d.text((gx,Y+len(gg)*S+6),lab,fill=GOLD if ornuse.get(n) else DIM,font=f_l)
    gx+=len(gg[0])*S+18
Y+=25*S+34
TOPB=Y

Y=TOPB
d.text((X,Y),"The nine floor sensor types",fill=ACC,font=f_sh); Y+=32
DESC={0:("disabled","never fires; used only to carry a floor ornament"),
1:("theron / party / creature / object","anything at all arriving or leaving"),
2:("theron / party / creature","anything but a dropped object"),
3:("party","the party only, optionally facing one way"),
4:("object","one specific object type only"),
5:("party on stairs","never fires - BUG0_31"),
6:("group generator","spawns creatures; fired by the corridor event, not by F276"),
7:("creature","a creature only, never the party"),
8:("party possession","does the party carry object type Data?"),
9:("version checker","Chaos Strikes Back only")}
d.text((X,Y),"  type   name                                  in DM   what triggers it",fill=DIM,font=f_m); Y+=20
for t in range(10):
    n=tot.get(t,0)
    col = GOLD if n else DIM
    d.text((X,Y),"    %d    %-36s %5s   %s"%(t,DESC[t][0],(str(n) if n else "-"),DESC[t][1]),fill=col,font=f_m); Y+=18
Y+=10
Y=box(X,Y,1140,None,FG,[
 ("Four of the ten never appear in Dungeon Master: 0, 5, 7 and 9. Type 5 could not fire even if it were placed -",FG,f_s),
 ("BUG0_31 tests L0771_ui_ThingType where it means L0767_i_ThingType, and the first half of the condition is",FG,f_s),
 ("always true. Chaos Strikes Back 2.1 is the version that finally swapped the variable.",FG,f_s),
 ("",DIM,f_s),
 ("Type 6 is not a pressure pad at all. It never reaches F276 - the dispatch does 'case C006: continue;' - and is",FG,f_s),
 ("instead read by F245_xxxx_TIMELINE_ProcessEvent5_Square_Corridor when some other sensor sends a corridor event",FG,f_s),
 ("to its square. It reuses the Value field as a creature count with its own bit layout, and takes the health",FG,f_s),
 ("multiplier from the map's Difficulty when its own is zero. 50 of the 293 are generators.",FG,f_s)])
Y+=18
Y=box(X,Y,1140,"Stepping on one",BLUE,[
 ("F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval runs twice for every party step - once on the square being left",FG,f_s),
 ("with AddThing FALSE, once on the square being entered with AddThing TRUE. It first walks the square to work out",FG,f_s),
 ("what is on it (SquareContainsObject, SquareContainsGroup, ...ThingOfSameType, ...OfDifferentType), then walks it",FG,f_s),
 ("again and asks every sensor in turn whether this counts.",FG,f_s),
 ("",DIM,f_s),
 ("   L0768_B_TriggerSensor = P592_B_AddThing;          /* arriving = TRUE, leaving = FALSE */",BLUE,f_m),
 ("   ... per-type tests, 'continue' to ignore this sensor ...",BLUE,f_m),
 ("   L0768_B_TriggerSensor ^= L0769_ps_Sensor->A.RevertEffect;",BLUE,f_m),
 ("   if ((L0778_i_Effect = Sensor->A.Effect) == C03_EFFECT_HOLD) {",BLUE,f_m),
 ("           L0778_i_Effect = L0768_B_TriggerSensor ? C00_EFFECT_SET : C01_EFFECT_CLEAR;",BLUE,f_m),
 ("   } else {",BLUE,f_m),
 ("           if (!L0768_B_TriggerSensor) continue;      /* SET/CLEAR/TOGGLE only fire on arrival */",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("   if (Sensor->A.Audible) F064_aadz_SOUND_RequestPlay(C01_SOUND_SWITCH, MapX, MapY, ...);",BLUE,f_m),
 ("   F272_xxxx_SENSOR_TriggerEffect(Sensor, Effect, MapX, MapY, CM1_CELL_ANY);",BLUE,f_m),
 ("",DIM,f_s),
 ("That is the whole difference between a pad that stays down and one that pops back up. HOLD is the only effect",FG,f_s),
 ("that also does something when you step off, and RevertEffect simply swaps the two ends over. %d of the %d floor"%(sum(v for k,v in eff.items() if k[0]==3),NTOT),FG,f_s),
 ("sensors use HOLD; %d of them additionally set RevertEffect, so they are held down until you stand on them."%(eff.get((3,1),0)),FG,f_s)])
Y+=18
Y=box(X,Y,1140,"What it fires at",VIOLET,[
 ("VOID F272_xxxx_SENSOR_TriggerEffect(Sensor, Effect, MapX, MapY, Cell)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        if (Sensor->A.OnceOnly) M44_SET_TYPE_DISABLED(Sensor);",BLUE,f_m),
 ("        Time = G313_ul_GameTime + Sensor->A.Value;",BLUE,f_m),
 ("        if (Sensor->A.LocalEffect) {",BLUE,f_m),
 ("                F270_xxxx_SENSOR_TriggerLocalEffect(M49_LOCAL_EFFECT(Sensor), MapX, MapY, Cell);",BLUE,f_m),
 ("        } else {",BLUE,f_m),
 ("                SquareType = M34_SQUARE_TYPE(CurrentMapData[Sensor->B.A.TargetMapX][Sensor->B.A.TargetMapY]);",BLUE,f_m),
 ("                TargetCell = (SquareType == C00_ELEMENT_WALL) ? Sensor->B.A.TargetCell : C00_CELL_NORTHWEST;",BLUE,f_m),
 ("                F268_fzzz_SENSOR_AddEvent(G059_auc_Graphic562_SquareTypeToEventType[SquareType],",BLUE,f_m),
 ("                                          TargetMapX, TargetMapY, TargetCell, Effect, Time);",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",DIM,f_s),
 ("A once-only pad disables itself by rewriting its own type to 0 before it does anything else - which is why type 0",FG,f_s),
 ("is 'disabled' and not 'unused'. %d of the %d floor sensors are once-only."%(sum(1 for r in rows if r[3]['onceOnly']),NTOT),FG,f_s),
 ("",DIM,f_s),
 ("Value is a delay in ticks, not a strength: %d pads fire on the next tick, and the rest wait between 0 and 15."%(sum(1 for r in rows if r[3]['value']==1),),FG,f_s),
 ("Exactly 50 floor sensors have LocalEffect set - and they are precisely the 50 group generators, for which the",FG,f_s),
 ("bit is documented as unused. Not one real floor sensor in Dungeon Master acts on its own square; every single",FG,f_s),
 ("one sends an event to somewhere else.",GOLD,f_s),
 ("",DIM,f_s),
 ("   G059_auc_Graphic562_SquareTypeToEventType = { %s }    graphic 562, offset 234"%(", ".join(str(v) for v in S2E)),VIOLET,f_m),
 ("   wall 6   corridor 5   pit 9   stairs 0   door 10   teleporter 8   fake wall 7",VIOLET,f_m),
 ("",DIM,f_s),
 ("Stairs map to event type 0. There is no event 0, so a sensor pointed at a staircase does nothing at all.",GOLD,f_s)])
LEFTB=Y

X2=1220; Y=TOPB
d.text((X2,Y),"293 floor sensors",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"  level    1    2    3    4    6    8   total",fill=DIM,font=f_m); Y+=20
LV=sorted(set(k[0] for k in per))
for l in LV:
    r="   %2d  "%l; tt2=0
    for t in (1,2,3,4,6,8):
        v=per.get((l,t),0); tt2+=v; r+="%5s"%(str(v) if v else "-")
    r+="   %4d"%tt2
    d.text((X2,Y),r,fill=FG,font=f_m); Y+=18
d.text((X2,Y),"  ------------------------------------------",fill=BOXED,font=f_m); Y+=18
d.text((X2,Y),"  TOTAL%s   %4d"%("".join("%5d"%tot.get(t,0) for t in (1,2,3,4,6,8)),NTOT),fill=CYAN,font=f_m); Y+=26
Y=box(X2,Y,1080,None,FG,[
 ("Levels 6 and 13 are the outliers: level 6 has none at all, and level 13 has three. Level 4 has 51, of which 49",FG,f_s),
 ("are plain party sensors - that is the pit field, where nearly every square you can stand on rewrites the floor.",FG,f_s),
 ("",DIM,f_s),
 ("They sit on three square types: %s."%(", ".join("%d %s"%(v,k) for k,v in sorted(sqk.items(),key=lambda kv:-kv[1]))),FG,f_s),
 ("A pad on an open teleporter fires as you are carried away; a pad on a pit fires as you fall through it.",FG,f_s)])
Y+=18
Y=box(X2,Y,1080,"Type 3 - the party pad, and its hidden Data field",GOLD,[
 ("   case C003_SENSOR_FLOOR_PARTY:",BLUE,f_m),
 ("           if ((ThingType != CM1_THING_TYPE_PARTY) || (G305_ui_PartyChampionCount == 0)) continue;",BLUE,f_m),
 ("           if (SensorData == 0) {",BLUE,f_m),
 ("                   if (P591_B_PartySquare) continue;",BLUE,f_m),
 ("           } else {",BLUE,f_m),
 ("                   if (!P592_B_AddThing) { TriggerSensor = FALSE; }",BLUE,f_m),
 ("                   else { TriggerSensor = (SensorData == M00_INDEX_TO_ORDINAL(G308_i_PartyDirection)); }",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("           break;",BLUE,f_m),
 ("",DIM,f_s),
 ("With Data 0 it is an ordinary pad. With Data 1 to 4 it only fires when the party arrives facing that exact",FG,f_s),
 ("direction - a pad you can walk over harmlessly if you approach it the other way round.",FG,f_s),
 ("",DIM,f_s)]+
 [("   Data %d  %-16s  %3d sensors"%(k,["any direction","facing north","facing east","facing south","facing west"][k],v),
   GOLD if k else FG,f_m) for k,v in sorted(d3.items())]+
 [("",DIM,f_s),
 ("Ten direction-sensitive pads in the whole game. Note also the empty-party guard: with no champions alive the",FG,f_s),
 ("party triggers nothing, so a wiped-out party's floating hand cannot work the dungeon's machinery.",FG,f_s)])
Y+=18
Y=box(X2,Y,1080,"Types 4 and 8 - object pads",BLUE,[
 ("Type 4 fires when a specific object type is dropped on the square, and only if nothing of that type is already",FG,f_s),
 ("there. The whole dungeon has exactly one:",FG,f_s),
 ("",DIM,f_s)]+
 [("   Data %3d   %s"%(k,NAMES.get(k,'?')),GOLD,f_m) for k in sorted(d4)]+
 [("",DIM,f_s),
 ("Type 8 asks a different question - not what is on the floor but what the party is carrying. F274 walks every",FG,f_s),
 ("living champion's slots, opens any closed chest it finds, and finally checks the object in the leader's hand:",FG,f_s),
 ("",DIM,f_s)]+
 [("   Data %3d   %-16s  %d sensors"%(k,NAMES.get(k,'?'),v),GOLD,f_m) for k,v in sorted(d8.items())]+
 [("",DIM,f_s),
 ("Seven sensors, and they only ever ask about two things: the Firestaff in both of its forms, and the Diamond",FG,f_s),
 ("Edge. Type 8 is also the only floor sensor whose result can be FALSE without the sensor being skipped - it sets",FG,f_s),
 ("TriggerSensor from the answer, so with HOLD it can drive a door that is open only while you carry the staff.",FG,f_s)])
Y+=18
Y=box(X2,Y,1080,"BUG0_30",RED,[
 ("   case C001_SENSOR_FLOOR_THERON_PARTY_CREATURE_OBJECT:",BLUE,f_m),
 ("           if (P591_B_PartySquare || L0772_B_SquareContainsObject || L0773_B_SquareContainsGroup) continue;",BLUE,f_m),
 ("",DIM,f_s),
 ("The test asks whether a creature is on the square but never whether it is levitating. Not triggering when a",FG,f_s),
 ("creature is standing there is correct - the creature already triggered it. But a Wizard Eye or a Couatl hovering",FG,f_s),
 ("over the square suppresses it too, so dropping an object onto the pad does nothing while anything is floating",FG,f_s),
 ("above it.",FG,f_s)])
Y+=18
Y=box(X2,Y,1080,"Effects",GREEN,[
 ("   %3d  set        %3d  set + revert"%(eff.get((0,0),0),eff.get((0,1),0)),GREEN,f_m),
 ("   %3d  clear      %3d  clear + revert"%(eff.get((1,0),0),eff.get((1,1),0)),GREEN,f_m),
 ("   %3d  toggle     %3d  toggle + revert"%(eff.get((2,0),0),eff.get((2,1),0)),GREEN,f_m),
 ("   %3d  hold       %3d  hold + revert"%(eff.get((3,0),0),eff.get((3,1),0)),GREEN,f_m),
 ("",DIM,f_s),
 ("   %3d  audible - plays C01_SOUND_SWITCH when it fires"%(sum(1 for r in rows if r[3]['audible'])),GREEN,f_m),
 ("   %3d  once only - rewrites its own type to 0 and never fires again"%(sum(1 for r in rows if r[3]['onceOnly'])),GREEN,f_m),
 ("   %3d  local effect - all 50 of them are the group generators"%(sum(1 for r in rows if r[3]['localEffect'])),GREEN,f_m),
 ("",DIM,f_s),
 ("Just over a quarter of the pads announce themselves with a click. The rest are silent, and with no ornament on",FG,f_s),
 ("the floor either there is nothing whatever to tell you that you have just armed something.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("pressurepads.png"); print("ok",im2.size)
