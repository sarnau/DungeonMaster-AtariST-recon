import sys, os, struct, collections, csv
exec(open("exchanger_base.py").read())
import dmthings as T, dmtext

w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
BC=dmtext.BYTECOUNT
BASEI={7:0,9:1,10:127,5:23,6:69,8:2}
M={}
for m in w0.maps_info():
    r=w0.maps[m['index']]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',r)
    W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1; wo=Bf&0xF; ct=(Cf>>4)&0xF
    meta=w0.rawMapOff+rawo+W*H+ct
    M[m['level']]=list(w0.d[meta:meta+wo])
def gorn(lv,ordn): return M[lv][ordn-1] if ordn and ordn-1<len(M[lv]) else None
cells=collections.defaultdict(list)
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3 or (sq>>5)&7 not in (0,6): continue
    cells[(mi['level'],x,y,cell)].append(w0.sensor(ti))
FAM={}
for k,v in cells.items():
    for s in v:
        if s['type'] in (11,12,13,16,17): FAM.setdefault(k,[]).append(s)
BYTYPE=collections.Counter()
for k,v in cells.items():
    for s in v: BYTYPE[s['type']]+=1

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
im=Image.new('RGB',(3000,2600),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the alcove object exchangers",fill=FG,font=f_t)
d.text((40,68),"Three sensor types move objects in and out of a wall. There is exactly one exchanger in the game, and it is the last thing you do.",fill=DIM,font=f_s)
def box(x,y,wd,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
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
d.text((X,Y),"Level 13, (24,3) cell 2 - the only object exchanger in Dungeon Master",fill=ACC,font=f_sh); Y+=32
LAB=[("ornament 56  -  the sensor list ends with the type 17",GOLD),
     ("ornament 57  -  after the Zokathra spell removes that sensor",CYAN),
     ("ornament 58  -  after the exchange rotates the pair",GREEN)]
for k,o in enumerate((56,57,58)):
    shot(corridor(o),LAB[k][0],X+k*STEP,Y,LAB[k][1])
shot(corridor(46),"level 1 (15,8) - a torch bracket, ornament 46",X+3*STEP,Y,VIOLET)
Y+=136*VS+34+8
d.text((X,Y),"and the six ornaments involved",fill=DIM,font=f_s); Y+=22
S=3
for k,(o,cap) in enumerate(((56,"56  gem sealed"),(57,"57  gem freed"),(58,"58  amalgam burnt"),
                            (38,"38  bracket empty"),(46,"46  bracket full"),(12,"12  gold key"))):
    gg=g(122+2*o); gx=X+k*(96*S+26)
    im.paste(toimg(gg,S,transp=10),(gx,Y))
    d.rectangle([gx,Y,gx+len(gg[0])*S-1,Y+len(gg)*S-1],outline=(100,100,116),width=1)
    d.text((gx,Y+len(gg)*S+6),cap,fill=FG,font=f_l)
Y+=56*S+52
TOPB=Y
Y=TOPB
d.text((X,Y),"Type 16  -  the exchanger",fill=ACC,font=f_sh); Y+=32
Y=box(X,Y,1420,None,FG,[
 ("case C016_SENSOR_WALL_OBJECT_EXCHANGER:",BLUE,f_m),
 ("        if (SensorCountToProcessPerCell[Cell]) {   /* only when it is the last sensor on the cell */",BLUE,f_m),
 ("                goto T275_058_ProceedToNextThing;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("        ThingOnSquare = F162_afzz_DUNGEON_GetSquareFirstObject(MapX, MapY);",BLUE,f_m),
 ("        if ((F032_aaaY_OBJECT_GetType(LeaderHandObject) != SensorData) || (ThingOnSquare == C0xFFFF_THING_NONE)) {",BLUE,f_m),
 ("                goto T275_058_ProceedToNextThing;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("        F164_dzzz_DUNGEON_UnlinkThingFromList(ThingOnSquare, 0, MapX, MapY);",BLUE,f_m),
 ("        F298_aqzz_CHAMPION_GetObjectRemovedFromLeaderHand();",BLUE,f_m),
 ("        F163_amzz_DUNGEON_LinkThingToList(M15_THING_WITH_NEW_CELL(LeaderHandObject, Cell), 0, MapX, MapY);",BLUE,f_m),
 ("        F297_atzz_CHAMPION_PutObjectInLeaderHand(ThingOnSquare, TRUE);",BLUE,f_m),
 ("        DoNotTriggerSensor = FALSE;",BLUE,f_m),
 ("        break;",BLUE,f_m),
 ("",DIM,f_s),
 ("Click the wall holding an object of type Data and the two swap: the first object on the square goes into the",FG,f_s),
 ("leader's hand and the object from the hand is linked onto the square at the sensor's cell. Nothing is created",FG,f_s),
 ("and nothing is destroyed. Note F162 fetches the first object on the whole square, not on the sensor's cell -",FG,f_s),
 ("with objects in more than one cell of the same wall the exchange would take from the wrong recess.",FG,f_s)])
Y+=18
Y=box(X,Y,1420,"What that one exchanger actually is",GOLD,[
 ("Level 13, (24,3), cell 2 holds three sensors and one object:",FG,f_s),
 ("",DIM,f_s),
 ("   c2  SENSOR type  0  disabled                                ornament 58",VIOLET,f_m),
 ("   c2  SENSOR type 16  object exchanger      THE FIRESTAFF     ornament 57   once",VIOLET,f_m),
 ("   c2  SENSOR type 17  click w/ obj removed, ZOKATHRA SPELL    ornament 56",VIOLET,f_m),
 ("                       remove sensor",VIOLET,f_m),
 ("   c2  WEAPON type 45                        THE FIRESTAFF     icon 28",GOLD,f_m),
 ("",DIM,f_s),
 ("Weapon type 7 is THE FIRESTAFF, icon 27 - the plain one, lying in the Tomb of the Firestaff at level 6 (14,16).",FG,f_s),
 ("Weapon type 45 is THE FIRESTAFF, icon 28 - the one with the Power Gem in it. Both share the name.",FG,f_s),
 ("",DIM,f_s),
 ("The completed Firestaff has been sitting inside that wall since the dungeon was built. Nothing in the endgame",RED,f_s),
 ("transforms your staff or attaches a gem to it. You cast Zokathra, which fires the type 17 and removes that",FG,f_s),
 ("sensor from the list; then you touch the wall with the plain staff and the exchanger swaps it for the finished",FG,f_s),
 ("one, leaving yours in the hole. The whole of it is a two-step object swap.",GOLD,f_s),
 ("",DIM,f_s),
 ("The scroll on the same level says as much: ONLY THE TOUCH OF THE PROPER SPELL WILL FREE THE GEM AND ONLY THE",FG,f_s),
 ("FIRESTAFF CAN POSSESS IT.",DIM,f_s)])
Y+=18
Y=box(X,Y,1420,"Type 17  -  the sensor that deletes itself",RED,[
 ("case C017_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED_REMOVE_SENSOR:",BLUE,f_m),
 ("case C011_SENSOR_WALL_ORNAMENT_CLICK_WITH_SPECIFIC_OBJECT_REMOVED_ROTATE_SENSORS:",BLUE,f_m),
 ("        if (SensorCountToProcessPerCell[Cell]) goto T275_058_ProceedToNextThing;",BLUE,f_m),
 ("case C003_..._CLICK_WITH_SPECIFIC_OBJECT:",BLUE,f_m),
 ("case C004_..._CLICK_WITH_SPECIFIC_OBJECT_REMOVED:",BLUE,f_m),
 ("        DoNotTriggerSensor = ((SensorData == GetType(LeaderHandObject)) == Sensor->A.RevertEffect);",BLUE,f_m),
 ("        if (!DoNotTriggerSensor && (SensorType == C017_..._REMOVE_SENSOR)) {",BLUE,f_m),
 ("                if (LastProcessedThing == ThingBeingProcessed) break;   /* the only one on the cell */",BLUE,f_m),
 ("                Sensor2 = GetThingData(LastProcessedThing);",BLUE,f_m),
 ("                Sensor2->Next = Sensor->Next;",BLUE,f_m),
 ("                Sensor->Next  = C0xFFFF_THING_NONE;",BLUE,f_m),
 ("                ThingBeingProcessed = LastProcessedThing;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("",DIM,f_s),
 ("It splices itself out of the square's thing list while the list is being walked. The object in the hand is",FG,f_s),
 ("consumed as well, because type 17 is in the same 'removed' family as types 4 and 11. One use, and the sensor",FG,f_s),
 ("is gone for good - which is what makes the wall show the next picture.",FG,f_s),
 ("",DIM,f_s),
 ("Dungeon Master uses type 17 exactly once, on that same cell, for the Zokathra spell.",GOLD,f_s)])
LEFTB=Y

X2=1500; Y=TOPB
d.text((X2,Y),"Type 13  -  the single object storage",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,1420,None,FG,[
 ("case C013_SENSOR_WALL_SINGLE_OBJECT_STORAGE_ROTATE_SENSORS:",BLUE,f_m),
 ("        if (G415_B_LeaderEmptyHanded) {",BLUE,f_m),
 ("                if ((LeaderHandObject = F273_xxxx_SENSOR_GetObjectOfTypeInCell(MapX, MapY, Cell, SensorData))",BLUE,f_m),
 ("                     == C0xFFFF_THING_NONE) goto T275_058_ProceedToNextThing;",BLUE,f_m),
 ("                F164_dzzz_DUNGEON_UnlinkThingFromList(LeaderHandObject, 0, MapX, MapY);",BLUE,f_m),
 ("                F297_atzz_CHAMPION_PutObjectInLeaderHand(LeaderHandObject, TRUE);",BLUE,f_m),
 ("        } else {",BLUE,f_m),
 ("                if ((GetType(LeaderHandObject) != SensorData) ||",BLUE,f_m),
 ("                    (F273_..._GetObjectOfTypeInCell(MapX, MapY, Cell, SensorData) != C0xFFFF_THING_NONE))",BLUE,f_m),
 ("                        goto T275_058_ProceedToNextThing;",BLUE,f_m),
 ("                F298_aqzz_CHAMPION_GetObjectRemovedFromLeaderHand();",BLUE,f_m),
 ("                F163_amzz_DUNGEON_LinkThingToList(M15_THING_WITH_NEW_CELL(LeaderHandObject, Cell), 0, MapX, MapY);",BLUE,f_m),
 ("                LeaderHandObject = C0xFFFF_THING_NONE;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("        F270_xxxx_SENSOR_TriggerLocalEffect(C02_EFFECT_TOGGLE, MapX, MapY, Cell);",BLUE,f_m),
 ("",DIM,f_s),
 ("Empty hand takes the object out; the right object in hand puts it in, but only if the recess is empty. Either",FG,f_s),
 ("way it asks for a rotation of the sensors on that cell - and that rotation is the whole point.",FG,f_s),
 ("",DIM,f_s),
 ("Fourteen of these exist. Thirteen hold a TORCH and one holds a GOLD KEY.",GOLD,f_s)])
Y+=18
Y=box(X2,Y,1420,"The thirteen wall torches",VIOLET,[
 ("Every torch bracket is a pair of sensors on the same cell, wearing two different ornaments:",FG,f_s),
 ("",DIM,f_s),
 ("   SENSOR type  0   disabled                      ornament 38   an empty iron bracket",VIOLET,f_m),
 ("   SENSOR type 13   single object storage, TORCH  ornament 46   a bracket with a torch in it",VIOLET,f_m),
 ("   WEAPON type  2                                 icon   4      TORCH",VIOLET,f_m),
 ("",DIM,f_s),
 ("F172_awzz_DUNGEON_SetSquareAspect assigns the ornament ordinal from every sensor it walks, so the last one in",FG,f_s),
 ("the list wins. Take the torch and the storage sensor asks for a rotation; F271 moves the first sensor on the",FG,f_s),
 ("cell to the end of the run, the other ornament becomes the last one, and the bracket is drawn empty. Put a",FG,f_s),
 ("torch back and it rotates again.",FG,f_s),
 ("",DIM,f_s),
 ("Neither ornament 38 nor 46 is in G192_auc_Graphic558_AlcoveOrnamentIndices, so the TORCH object sitting in the",FG,f_s),
 ("wall is never actually drawn. The torch you see is painted into the ornament. Six of the thirteen have the two",FG,f_s),
 ("sensors stored the other way round, which simply means those brackets start empty.",GOLD,f_s),
 ("",DIM,f_s),
 ("   L0 (3,14)c1  L1 (5,29)c1  L1 (15,8)c3  L1 (15,13)c1  L1 (30,26)c0  L2 (28,29)c1  L2 (31,29)c3",VIOLET,f_m),
 ("   L4 (13,17)c0  L4 (22,6)c3  L5 (2,26)c0  L5 (3,12)c1  L5 (10,2)c3  L9 (16,17)c1",VIOLET,f_m),
 ("",DIM,f_s),
 ("The fourteenth is level 3 (10,30), a GOLD KEY in ornament 12 - and it is the only one with no partner sensor,",FG,f_s),
 ("so its rotation does nothing at all: F271 gives up when it cannot find a second sensor on the cell.",FG,f_s)])
Y+=18
Y=box(X2,Y,1420,"How the wall changes picture",GREEN,[
 ("VOID F271_xxxx_SENSOR_ProcessRotationEffect()",BLUE,f_m),
 ("   ... find the first sensor on the cell, and the last one ...",BLUE,f_m),
 ("   if (LastSensorThing == C0xFFFE_THING_ENDOFLIST) break;      /* nothing to rotate with */",BLUE,f_m),
 ("   F164_dzzz_DUNGEON_UnlinkThingFromList(FirstSensorThing, 0, MapX, MapY);",BLUE,f_m),
 ("   ... walk on to the true last sensor on the cell ...",BLUE,f_m),
 ("   FirstSensor->Next = LastSensor->Next;",BLUE,f_m),
 ("   LastSensor->Next  = FirstSensorThing;",BLUE,f_m),
 ("",DIM,f_s),
 ("The first sensor on the cell is moved to the end of that cell's run. Because the drawing code takes the last",FG,f_s),
 ("ornament it sees, and because F275 only lets types 11, 12, 16 and 17 fire when they are the last sensor on the",FG,f_s),
 ("cell, one list splice changes both what the wall looks like and what it does.",FG,f_s),
 ("",DIM,f_s),
 ("It is deferred, not immediate: the sensor sets G403_i_SensorRotationEffect and F271 runs once at the end of",FG,f_s),
 ("F275 and of F276, after every sensor on the square has been processed.",FG,f_s)])
Y+=18
Y=box(X2,Y,1420,"The whole family, counted",CYAN,[
 ("   type 11   click with specific object removed, rotate sensors      %2d"%BYTYPE.get(11,0),CYAN,f_m),
 ("   type 12   object generator, rotate sensors                        %2d"%BYTYPE.get(12,0),CYAN,f_m),
 ("   type 13   single object storage, rotate sensors                   %2d"%BYTYPE.get(13,0),CYAN,f_m),
 ("   type 16   object exchanger                                        %2d"%BYTYPE.get(16,0),CYAN,f_m),
 ("   type 17   click with specific object removed, remove sensor       %2d"%BYTYPE.get(17,0),CYAN,f_m),
 ("",DIM,f_s),
 ("Types 11 and 12 are never used in Dungeon Master. Type 12 is the object generator - click a wall with an empty",FG,f_s),
 ("hand and it hands you a new object of type Data, endlessly - which would have been a vending machine, and the",FG,f_s),
 ("engine still carries the code for it. Chaos Strikes Back uses them.",FG,f_s),
 ("",DIM,f_s),
 ("Sixteen of the game's wall sensors move objects; one of them ends the game.",GOLD,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("exchangers.png"); print("ok",im2.size)
