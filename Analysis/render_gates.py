import sys, os, struct, collections, csv
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from PIL import Image, ImageDraw, ImageFont
import numpy as np
SRC="DM v1.2 English"
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
SQT={}
for m in w0.maps_info(): SQT[m['level']]=(m['start'],m['h'],m['w'])
def sqtype(lv,x,y):
    st,h,wd=SQT[lv]
    if not(0<=x<wd and 0<=y<h): return None
    return T.SQ[(w0.d[st+x*h+y]>>5)&7]
G=[]
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3 or (sq>>5)&7 not in (0,6): continue
    se=w0.sensor(ti)
    if se['type']!=5: continue
    G.append(dict(lv=mi['level'],x=x,y=y,cell=cell,se=se))
G.sort(key=lambda g:(g['lv'],g['x'],g['y'],g['cell']))
gsq={(g['lv'],g['x'],g['y']) for g in G}
inp=collections.defaultdict(list)
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3: continue
    se=w0.sensor(ti)
    if se['localEffect']: continue
    k=(mi['level'],se['targetX'],se['targetY'])
    if k in gsq: inp[k].append((x,y,cell,(sq>>5)&7,se))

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
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12); f_b=F(15,True)
im=Image.new('RGB',(3200,2500),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the and/or gates",fill=FG,font=f_t)
d.text((40,68),"Twenty-nine four-bit comparators wired into the walls. One of them is a Gray-code counter driving four pits.",fill=DIM,font=f_s)
def box(x,y,wd,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
X=40; Y=118
Y=box(X,Y,1560,"What the sensor actually is",BLUE,[
 ("The Data field of a wall sensor is nine bits. An and/or gate uses eight of them as two nibbles:",FG,f_s),
 ("",DIM,f_s),
 ("   #define M40_DATA(sensor)   ((sensor)->Type_Data >> 7)",BLUE,f_m),
 ("   #define M42_MASK1(data)    ((data) & 0x000F)          /* the four input lines, live state */",BLUE,f_m),
 ("   #define M43_MASK2(data)    (((data) & 0x00F0) >> 4)   /* the pattern it is waiting for   */",BLUE,f_m),
 ("",DIM,f_s),
 ("F248_xxxx_TIMELINE_ProcessEvent6_Square_Wall, for every type 5 sensor on the square:",FG,f_s),
 ("",DIM,f_s),
 ("   BitMask = 1 << (Event->C.A.Cell);",BLUE,f_m),
 ("   if (Event->C.A.Effect == C02_EFFECT_TOGGLE) {",BLUE,f_m),
 ("           if (M07_GET(SensorData, BitMask)) M09_CLEAR(SensorData, BitMask);",BLUE,f_m),
 ("           else                              M08_SET(SensorData, BitMask);",BLUE,f_m),
 ("   } else {",BLUE,f_m),
 ("           if (Event->C.A.Effect) M09_CLEAR(SensorData, BitMask);   /* CLEAR or HOLD */",BLUE,f_m),
 ("           else                   M08_SET(SensorData, BitMask);     /* SET           */",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("   M41_SET_DATA(Sensor, SensorData);",BLUE,f_m),
 ("   TriggerSetEffect = (M42_MASK1(SensorData) == M43_MASK2(SensorData)) != Sensor->A.RevertEffect;",BLUE,f_m),
 ("   if (Sensor->A.Effect == C03_EFFECT_HOLD) {",BLUE,f_m),
 ("           F272_xxxx_SENSOR_TriggerEffect(Sensor, TriggerSetEffect ? C00_EFFECT_SET : C01_EFFECT_CLEAR, ...);",BLUE,f_m),
 ("   } else {",BLUE,f_m),
 ("           if (TriggerSetEffect) F272_xxxx_SENSOR_TriggerEffect(Sensor, Sensor->A.Effect, ...);",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("The incoming event's cell picks which of the four input lines is written; the sensor's own Data remembers the",FG,f_s),
 ("state of all four. It fires when the four bits equal the stored pattern - it is an equality comparator, not a",GOLD,f_s),
 ("gate in the usual sense, and MASK2 is fixed in the dungeon file and never written back.",GOLD,f_s),
 ("",DIM,f_s),
 ("Two things follow that make it far more powerful than it looks. The cell test that the launcher and text",FG,f_s),
 ("branches apply is absent here, so ONE event to a square updates EVERY and/or gate on it. And several gates on",GOLD,f_s),
 ("the same square with different MASK2 values decode the same four bits into different outputs.",GOLD,f_s),
 ("",DIM,f_s),
 ("With Effect = HOLD the gate reports continuously, setting its target while the pattern matches and clearing it",FG,f_s),
 ("when it stops. With SET, CLEAR or TOGGLE it fires only on the transition into the matching pattern.",FG,f_s)])
LEFTB=Y

# ---------- diagram helpers ----------
def node(x,y,w,h,label,sub,col,fill=BOXBG):
    d.rounded_rectangle([x,y,x+w,y+h],6,fill=fill,outline=col,width=2)
    d.text((x+10,y+7),label,fill=col,font=f_b)
    yy=y+26
    for s in sub: d.text((x+10,yy),s,fill=DIM,font=f_l); yy+=14
def arrow(x1,y1,x2,y2,col,lab=None,dash=False):
    d.line([x1,y1,x2,y2],fill=col,width=2)
    import math
    a=math.atan2(y2-y1,x2-x1)
    for s in (2.6,-2.6):
        d.line([x2,y2,x2+9*math.cos(a+s),y2+9*math.sin(a+s)],fill=col,width=2)
    if lab: d.text(((x1+x2)//2-10,(y1+y2)//2-16),lab,fill=col,font=f_l)

X2=1660; Y=118
d.text((X2,Y),"Level 10  -  four inputs, fourteen gates, four waves",fill=ACC,font=f_sh); Y+=34
Y0=Y
INS=[("(0,14) wall","click holding the DIAMOND EDGE","line 0"),
     ("(2,14) floor","still carrying the DIAMOND EDGE","line 1"),
     ("(4,14) floor","still carrying the DIAMOND EDGE","line 2"),
     ("(6,14) floor","still carrying the DIAMOND EDGE","line 3")]
for k,(a,b,c) in enumerate(INS):
    node(X2,Y+k*74,300,58,a,[b,c+"   effect SET, once"],CYAN)
GX=X2+360
node(GX,Y+80,250,150,"L10 (2,12) c0",["fourteen and/or gates","stacked on one cell","","MASK1 accumulates","0001 -> 0011 -> 0111 -> 1111"],GOLD)
for k in range(4):
    arrow(X2+300,Y+k*74+29,GX,Y+90+k*30,CYAN)
WAVES=[("MASK1 = 0001","3 gates","(1,15) (2,15) (3,15)"),
       ("MASK1 = 0011","3 gates","(4,15) (5,15) (7,14)c3 darts"),
       ("MASK1 = 0111","4 gates","(5,13) (6,12)c2 (6,15) (8,13)"),
       ("MASK1 = 1111","4 gates","(6,12)c1 (7,11) (7,14)c0 + one CLEAR")]
WX=GX+310
for k,(a,b,c) in enumerate(WAVES):
    node(WX,Y+k*74,420,58,a,[b+"  fire   "+c],[GREEN,GOLD,(255,170,90),RED][k])
    arrow(GX+250,Y+155,WX,Y+k*74+29,[GREEN,GOLD,(255,170,90),RED][k])
Y=Y0+4*74+18
Y=box(X2,Y,1090,None,FG,[
 ("The poison-gas room is a thermometer decoder. One wall click and three floor sensors set input lines 0 to 3 in",FG,f_s),
 ("turn, each of them asking whether the party is carrying the DIAMOND EDGE, and each of them once-only. Fourteen",FG,f_s),
 ("gates share the square, four different MASK2 patterns among them, so every new bit sets off a larger volley of",FG,f_s),
 ("poison-cloud launchers than the last. Trip the lines out of order and MASK1 never matches anything.",GOLD,f_s)])
Y+=22
TOPR=Y
Y=TOPR
d.text((X2,Y),"Level 11  -  a two-bit Gray-code counter driving four pits",fill=ACC,font=f_sh); Y+=46
SY=Y
ST=[("00","(15,11) open","0000"),("01","(16,11) open","0001"),("11","(16,12) open","0011"),("10","(15,12) open","0010")]
CX=[X2+120,X2+470,X2+470,X2+120]
CY=[SY+20,SY+20,SY+180,SY+180]
for k,(a,b,m) in enumerate(ST):
    d.ellipse([CX[k]-52,CY[k]-34,CX[k]+52,CY[k]+34],fill=BOXBG,outline=GOLD,width=2)
    d.text((CX[k]-16,CY[k]-22),"MASK1",fill=DIM,font=f_l)
    d.text((CX[k]-14,CY[k]-8),a,fill=GOLD,font=F(18,True))
    d.text((CX[k]-46,CY[k]+12),b,fill=GREEN,font=f_l)
ORD=[0,1,2,3]
for i in range(4):
    a=ORD[i]; b=ORD[(i+1)%4]
    x1,y1,x2,y2=CX[a],CY[a],CX[b],CY[b]
    import math
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
    x1+=dx/L*54; y1+=dy/L*54; x2-=dx/L*58; y2-=dy/L*58
    arrow(x1,y1,x2,y2,CYAN,"toggle bit %d"%(0 if i in (0,2) else 1))
node(X2+640,SY-10,430,120,"the four cell-0 gates  (next state)",
     ["MASK2 0000 -> TOGGLE cell 0    every 2 ticks","MASK2 0001 -> TOGGLE cell 1","MASK2 0011 -> TOGGLE cell 0","MASK2 0010 -> TOGGLE cell 1","","they target their own square, so it free-runs"],VIOLET)
node(X2+640,SY+130,430,120,"the four cell-2 gates  (output)",
     ["MASK2 0000 -> HOLD (15,11)  a pit","MASK2 0001 -> HOLD (16,11)  a pit","MASK2 0011 -> HOLD (16,12)  a pit","MASK2 0010 -> HOLD (15,12)  a pit","","HOLD sets the match and clears the rest"],GREEN)
Y=SY+270
Y=box(X2,Y,1090,None,FG,[
 ("Eight gates on one square, four on cell 0 and four on cell 2, all reading the same four bits. The cell-0 four",FG,f_s),
 ("are the next-state logic and target their own square, so once started the machine free-runs, one step every",FG,f_s),
 ("two ticks. The cell-2 four are the output decoder, and their four targets are the four open pits at (15,11),",FG,f_s),
 ("(16,11), (15,12) and (16,12).",FG,f_s),
 ("",DIM,f_s),
 ("The cycle is 00 -> 01 -> 11 -> 10 -> 00. Exactly one bit changes per step - a two-bit Gray code, built out of",GOLD,f_s),
 ("wall sensors in 1987. One ornament click at (19,9) starts it and nothing ever stops it.",GOLD,f_s)])
Y+=22
d.text((X2,Y),"The other seven",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,1090,None,FG,[
 ("L1  (17,20)  MASK2 0011, HOLD          two ornament clicks on lines 0 and 1 -> the door at (18,20)",GOLD,f_m),
 ("             A plain AND, and the only one in the game: the door stands open exactly while both switches are on.",FG,f_s),
 ("",DIM,f_s),
 ("L5  (21,24)  MASK2 0000, starts 0011   four ornament clicks, one per line, all TOGGLE -> the fake wall at (20,21)",GOLD,f_m),
 ("             A combination lock. Two of the four switches begin on and must be turned off; touch either of the",FG,f_s),
 ("             other two and the pattern is wrong again.",FG,f_s),
 ("",DIM,f_s),
 ("L2  ( 4,27)  two gates, MASK2 0000     one clears its own square after 4 ticks, the other toggles the teleporter",GOLD,f_m),
 ("             at (4,28). A self-resetting latch: one party sensor at (10,28) starts it, and the pair keeps",FG,f_s),
 ("             re-arming itself.",FG,f_s),
 ("",DIM,f_s),
 ("L0  (10, 1)  two gates, MASK2 0001     one fires the Grey Lord fireball launcher after 15 ticks, the other",GOLD,f_m),
 ("             re-triggers itself after 1. A loop with a delay - the picture keeps shooting.",FG,f_s),
 ("",DIM,f_s),
 ("L5  (13,19)  MASK2 0000, local effect  fed by a type 6 countdown sensor at (13,23)",GOLD,f_m),
 ("             The only gate in the game whose input is another timing sensor rather than the player.",FG,f_s)])
Y+=22
d.text((X2,Y),"All 29",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"  level  pos     cell  MASK1  MASK2  effect  val  rev  target",fill=DIM,font=f_m); Y+=20
for g in G:
    se=g['se']; d1=se['data']
    tgt="local" if se['localEffect'] else "(%2d,%2d)c%d  %s"%(se['targetX'],se['targetY'],se['targetCell'],
                                                             sqtype(g['lv'],se['targetX'],se['targetY']) or "?")
    col = GOLD if se['effect']==3 else FG
    d.text((X2,Y),"   %2d   (%2d,%2d)   %d   %s   %s   %-6s  %2d   %s  %s"%(
        g['lv'],g['x'],g['y'],g['cell'],format(d1&15,'04b'),format((d1>>4)&15,'04b'),
        T.EFFECT[se['effect']],se['value'],"y" if se['revertEffect'] else " ",tgt),fill=col,font=f_m); Y+=17
RIGHTB=Y

Y=LEFTB+20
d.text((X,Y),"What the twenty-nine are wired to",fill=ACC,font=f_sh); Y+=32
tg=collections.Counter()
for g in G:
    se=g['se']
    tg["local" if se['localEffect'] else (sqtype(g['lv'],se['targetX'],se['targetY']) or "?")]+=1
for k,v in sorted(tg.items(),key=lambda kv:-kv[1]):
    d.text((X,Y),"   %2d   %s"%(v,k),fill=GOLD if k=="wall" else FG,font=f_m); Y+=18
Y+=10
Y=box(X,Y,1560,None,FG,[
 ("Twenty of the twenty-nine target a wall square - which is how a gate feeds a launcher, or another gate. The",FG,f_s),
 ("rest drive pits, doors, teleporters and fake walls directly.",FG,f_s),
 ("",DIM,f_s),
 ("Only seven squares in Dungeon Master carry an and/or gate at all: L0 (10,1), L1 (17,20), L2 (4,27), L5 (13,19),",FG,f_s),
 ("L5 (21,24), L10 (2,12) and L11 (19,11). Two of those seven account for twenty-two of the twenty-nine gates.",GOLD,f_s),
 ("",DIM,f_s),
 ("None of them wears a wall ornament. An and/or gate is always invisible - there is nothing on the wall to click,",FG,f_s),
 ("and nothing to see. It is pure machinery, and the only clue the player ever gets is what it does.",GOLD,f_s)])
Y+=18
Y=box(X,Y,1560,"Effects, and what they mean here",GREEN,[
 ("   %2d  SET      fires once when the pattern becomes true"%sum(1 for g in G if g['se']['effect']==0),GREEN,f_m),
 ("   %2d  CLEAR    fires once when the pattern becomes true, sending a clear"%sum(1 for g in G if g['se']['effect']==1),GREEN,f_m),
 ("   %2d  TOGGLE   fires once when the pattern becomes true, sending a toggle"%sum(1 for g in G if g['se']['effect']==2),GREEN,f_m),
 ("   %2d  HOLD     reports continuously: set while it matches, clear while it does not"%sum(1 for g in G if g['se']['effect']==3),GREEN,f_m),
 ("   %2d  RevertEffect set - the comparison is inverted"%sum(1 for g in G if g['se']['revertEffect']),GREEN,f_m),
 ("",DIM,f_s),
 ("Not one of the twenty-nine uses RevertEffect. The whole inverted-logic half of the mechanism is dead code in",FG,f_s),
 ("this dungeon, alongside launcher types 7, 14 and 15, sensor types 11 and 12, imaginary pits, and floor sensor",FG,f_s),
 ("types 0, 5, 7 and 9.",GOLD,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("gates.png"); print("ok",im2.size)
