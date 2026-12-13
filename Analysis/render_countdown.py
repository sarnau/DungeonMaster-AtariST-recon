import sys, os, struct, collections, csv, math
exec(open("exchanger_base.py").read())
import dmthings as T
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
M={}
for m in w0.maps_info():
    r=w0.maps[m['index']]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',r)
    W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1; wo=Bf&0xF; ct=(Cf>>4)&0xF
    meta=w0.rawMapOff+rawo+W*H+ct
    M[m['level']]=dict(W=W,H=H,start=m['start'],lst=list(w0.d[meta:meta+wo]))
def sqt(lv,x,y):
    m=M[lv]
    if not(0<=x<m['W'] and 0<=y<m['H']): return "?"
    return T.SQ[(w0.d[m['start']+x*m['H']+y]>>5)&7]
CD=[]
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3 or (sq>>5)&7 not in (0,6): continue
    se=w0.sensor(ti)
    if se['type']!=6: continue
    CD.append(dict(lv=mi['level'],x=x,y=y,cell=cell,se=se))
CD.sort(key=lambda c:(c['lv'],c['x'],c['y'],c['se']['data']))
IF=(0,32,64,96,128,160,192)
def icon(idx):
    k=0
    while k<7 and IF[k]<=idx: k+=1
    k-=1
    g2=g(42+k); li=idx-IF[k]
    sx,sy=((li&15)<<4, li&0x0FF0)
    return [[g2[sy+r][sx+c] for c in range(16)] for r in range(16)]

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
im=Image.new('RGB',(3600,2400),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the countdown sensors",fill=FG,font=f_t)
d.text((40,68),"Four of them in the whole game. Two are the Riddle Room's scorekeeper, and one of them makes an alcove appear in a blank wall.",fill=DIM,font=f_s)
def box(x,y,wd,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
def node(x,y,wd,h,label,sub,col):
    d.rounded_rectangle([x,y,x+wd,y+h],6,fill=BOXBG,outline=col,width=2)
    d.text((x+10,y+7),label,fill=col,font=f_b)
    yy=y+26
    for s in sub: d.text((x+10,yy),s,fill=DIM,font=f_l); yy+=14
def arrow(x1,y1,x2,y2,col,lab=None):
    d.line([x1,y1,x2,y2],fill=col,width=2)
    a=math.atan2(y2-y1,x2-x1)
    for s in (2.6,-2.6):
        d.line([x2,y2,x2+9*math.cos(a+s),y2+9*math.sin(a+s)],fill=col,width=2)
    if lab: d.text(((x1+x2)//2-24,(y1+y2)//2-16),lab,fill=col,font=f_l)
X=40; Y=118
Y=box(X,Y,1420,"An up/down counter with a floor at zero",BLUE,[
 ("F248_xxxx_TIMELINE_ProcessEvent6_Square_Wall, for every type 6 sensor on the square:",FG,f_s),
 ("",DIM,f_s),
 ("   if (SensorData > 0) {",BLUE,f_m),
 ("           if (Event->C.A.Effect == C00_EFFECT_SET) {",BLUE,f_m),
 ("                   if (SensorData < 511) SensorData++;",BLUE,f_m),
 ("           } else {",BLUE,f_m),
 ("                   SensorData--;",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("           M41_SET_DATA(Sensor, SensorData);",BLUE,f_m),
 ("           if (Sensor->A.Effect == C03_EFFECT_HOLD) {",BLUE,f_m),
 ("                   TriggerSetEffect = ((SensorData == 0) != Sensor->A.RevertEffect);",BLUE,f_m),
 ("                   F272_xxxx_SENSOR_TriggerEffect(Sensor, TriggerSetEffect ? C00_EFFECT_SET : C01_EFFECT_CLEAR, ...);",BLUE,f_m),
 ("           } else {",BLUE,f_m),
 ("                   if (SensorData == 0) F272_xxxx_SENSOR_TriggerEffect(Sensor, Sensor->A.Effect, ...);",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("The count lives in the sensor's own nine-bit Data field, so it is saved with the game. A SET event counts up,",FG,f_s),
 ("saturating at 511; anything else counts down. It fires when it reaches zero.",FG,f_s),
 ("",DIM,f_s),
 ("And then it stops for good. The whole body is inside if (SensorData > 0), so once the count hits zero the",GOLD,f_s),
 ("sensor ignores every event thereafter - it cannot be wound back up. A countdown is a one-way latch that",GOLD,f_s),
 ("happens to take several pushes.",GOLD,f_s),
 ("",DIM,f_s),
 ("Like the and/or gate, it has no cell test: one event to the square steps every countdown sensor on it. That is",FG,f_s),
 ("exactly what the Riddle Room needs.",FG,f_s)])
Y+=20
d.text((X,Y),"All four",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"  level  pos      cell  count  effect  target",fill=DIM,font=f_m); Y+=20
for c in CD:
    se=c['se']
    tgt="local" if se['localEffect'] else "(%2d,%2d)c%d  %s"%(se['targetX'],se['targetY'],se['targetCell'],sqt(c['lv'],se['targetX'],se['targetY']))
    d.text((X,Y),"   %2d   (%2d,%2d)    %d     %d    %-6s  %s%s"%(c['lv'],c['x'],c['y'],c['cell'],se['data'],
           T.EFFECT[se['effect']],tgt,"   once" if se['onceOnly'] else ""),fill=GOLD if c['lv']==5 else FG,font=f_m); Y+=18
Y+=12
Y=box(X,Y,1420,None,FG,[
 ("Four sensors, three puzzles. Level 2 (10,13) counts two GOLD COINs and opens the door at (9,13) - the wall",FG,f_s),
 ("beside it is inscribed YOU MUST PAY FOR YOUR ENTRANCE. Level 11 (27,7) counts three passes over the corridor",FG,f_s),
 ("square at (26,7) and opens the fake wall at (27,6); it is once-only, so it can never be re-armed.",FG,f_s),
 ("",DIM,f_s),
 ("The other two share one cell on level 5, and they are the interesting ones.",GOLD,f_s)])
LEFTB=Y

X2=1500; Y=118
d.text((X2,Y),"Level 5  -  the Riddle Room",fill=ACC,font=f_sh); Y+=34
RID=[("(8,17) c2","I AM ALL / I AM NONE","(9,17) c2","MIRROR OF DAWN","line 0"),
     ("(8,23) c0","HARD AS ROCKS / BLUE AS SKY /\nTWINKLE IN WOMANS EYE","(9,23) c0","BLUE GEM","line 3"),
     ("(11,17) c2","A GOLDEN / HEAD AND TAIL /\nBUT NO BODY","(12,17) c2","GOLD COIN","line 1"),
     ("(11,23) c0","I ARCH YET / HAVE NO BACK","(12,23) c0","BOW","line 2")]
ICONS={"MIRROR OF DAWN":134,"BLUE GEM":129,"GOLD COIN":127,"BOW":49}
Y0=Y
for k,(insc,riddle,alc,ans,line) in enumerate(RID):
    yy=Y+k*96
    d.rounded_rectangle([X2,yy,X2+430,yy+80],6,fill=BOXBG,outline=CYAN,width=2)
    d.text((X2+10,yy+7),"inscription "+insc,fill=CYAN,font=f_b)
    for j,ln in enumerate(riddle.split("\n")):
        d.text((X2+10,yy+27+j*15),ln,fill=DIM,font=f_l)
    d.rounded_rectangle([X2+520,yy,X2+930,yy+80],6,fill=BOXBG,outline=GOLD,width=2)
    d.text((X2+530,yy+7),"alcove "+alc,fill=GOLD,font=f_b)
    d.text((X2+530,yy+27),"wants "+ans,fill=FG,font=f_l)
    d.text((X2+530,yy+43),"type 2, effect HOLD, RevertEffect",fill=DIM,font=f_l)
    d.text((X2+530,yy+58),"-> L5 (13,23) "+line,fill=VIOLET,font=f_l)
    ic=icon(ICONS[ans])
    sub=Image.new('RGB',(16,16)); sub.putdata([(46,46,56) if ic[y2][x2]==1 else PAL[ic[y2][x2]] for y2 in range(16) for x2 in range(16)])
    im.paste(sub.resize((48,48),Image.NEAREST),(X2+870,yy+16))
    arrow(X2+430,yy+40,X2+520,yy+40,DIM)
Y=Y0+4*96+6
GX=X2+990
node(GX,Y0+20,470,175,"L5 (13,23) c3   two countdown sensors",
     ["count 4, effect CLEAR -> (13,19) c3, a wall",
      "count 3, effect SET   -> (13,20) c0, a door","",
      "one event steps both, because a countdown",
      "sensor has no cell test either","",
      "RevertEffect on the four alcoves means",
      "PLACED sends CLEAR, so each right answer",
      "counts one down and taking it back counts up"],GOLD)
for k in range(4):
    arrow(X2+930,Y0+k*96+40,GX,Y0+60+k*26,VIOLET)
arrow(GX+235,Y0+195,GX+235,Y0+235,GREEN,"3 right")
node(GX,Y0+235,470,52,"the door at (13,20) opens",["three of the four riddles is enough"],GREEN)
arrow(GX+235,Y0+287,GX+235,Y0+327,GOLD,"all 4")
node(GX,Y0+327,470,60,"L5 (13,19) c3  -  the and/or gate fires",["local effect 1: rotate the sensors on that cell"],GOLD)
Y=Y0+4*96+40
d.text((X2,Y),"and a blank wall becomes an alcove",fill=ACC,font=f_sh); Y+=32
VS=2; STEP=224*VS+22
def shot(vp,label,gx,gy,lc=None):
    im.paste(toimg(vp,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=lc or FG,font=f_l)
shot(corridor(None),"before  -  the gate is last in the list and wears no ornament",X2,Y,DIM)
shot(corridor(1),"after   -  the rotation puts the alcove ornament last",X2+STEP,Y,GOLD)
ic=icon(176)
sub=Image.new('RGB',(16,16)); sub.putdata([(46,46,56) if ic[y2][x2]==1 else PAL[ic[y2][x2]] for y2 in range(16) for x2 in range(16)])
im.paste(sub.resize((96,96),Image.NEAREST),(X2+2*STEP+20,Y+40))
d.text((X2+2*STEP+20,Y+146),"and there is an IRON KEY",fill=GOLD,font=f_l)
d.text((X2+2*STEP+20,Y+161),"sitting on that square",fill=GOLD,font=f_l)
Y+=136*VS+34+8
Y=box(X2,Y,1420,None,FG,[
 ("L5 (13,19) cell 3 holds three things: a disabled sensor wearing wall ornament 1 - an alcove - with local effect",FG,f_s),
 ("0, the and/or gate with no ornament at all and local effect 1, and a JUNK thing that is an IRON KEY.",FG,f_s),
 ("",DIM,f_s),
 ("F172_awzz_DUNGEON_SetSquareAspect takes the ornament of the LAST sensor it walks, and that is the gate, whose",FG,f_s),
 ("ornament ordinal is 0. So the wall is blank and the key is invisible - ornament 0 draws nothing, and only an",FG,f_s),
 ("alcove ornament makes the engine draw the objects on a wall square at all.",FG,f_s),
 ("",DIM,f_s),
 ("Answer all four riddles, the count-4 sensor reaches zero and sends CLEAR to that cell. The gate's MASK1 and",FG,f_s),
 ("MASK2 are both 0000, so it matches, fires, and its local effect rotates the two sensors. The disabled one is",FG,f_s),
 ("now last, its alcove ornament wins, and an alcove appears in what was a featureless wall with an iron key in it.",GOLD,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("countdown.png"); print("ok",im2.size)
