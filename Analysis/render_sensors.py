import sys, os, struct, collections
exec(open("sensor_data.py").read())

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102); CARD=(46,46,56)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90)
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

FLOORN={0:'disabled',1:'theron / party / creature / object',2:'theron / party / creature',
 3:'party',4:'object',5:'party on stairs',6:'group generator',7:'creature',
 8:'party possession',9:'version checker'}
WALLN={0:'disabled',1:'ornament click',2:'click with any object',
 3:'click with specific object',4:'click with specific object removed',
 5:'and / or gate',6:'countdown',7:'single launcher, new object',
 8:'single launcher, explosion',9:'double launcher, new object',
 10:'double launcher, explosion',11:'click w/ object removed, rotate sensors',
 12:'object generator, rotate sensors',13:'single object storage, rotate sensors',
 14:'single launcher, square object',15:'double launcher, square object',
 16:'object exchanger',17:'click w/ object removed, remove sensor',
 18:'end game',127:'champion portrait'}
FTRIG={0:'-',1:'F276',2:'F276',3:'F276',4:'F276',5:'F276',6:'F245 event 5',7:'F276',8:'F276',9:'F276'}
WTRIG={0:'-',1:'F275',2:'F275',3:'F275',4:'F275',5:'F248 event 6',6:'F248 event 6',
 7:'F248 event 6',8:'F248 event 6',9:'F248 event 6',10:'F248 event 6',11:'F275',12:'F275',
 13:'F275',14:'F248 event 6',15:'F248 event 6',16:'F275',17:'F275',18:'F248 - CSB only',127:'F275'}
FC=collections.Counter(s['type'] for s in FLOOR); FLV=collections.defaultdict(set)
for s in FLOOR: FLV[s['type']].add(s['level'])
WC=collections.Counter(s['type'] for s in WALL); WLV=collections.defaultdict(set)
for s in WALL: WLV[s['type']].add(s['level'])

IMW,IMH=3400,1640
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the sensors",fill=FG,font=f_t)
d.text((40,72),"683 of them, all eight bytes wide, and the same eight bytes mean four different things depending on what kind of sensor it turns out to be.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- A: struct
CA,CB,CC=40,1180,2320; CW=1060
y1=118
d.text((CA,y1),"Eight bytes, read four ways",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("typedef struct {",BLUE,f_m),
 ("        THING Next;",BLUE,f_m),
 ("        unsigned int Type_Data;            /* M39_TYPE = & 0x7F,  M40_DATA = >> 7 */",BLUE,f_m),
 ("        struct {  unsigned int Unreferenced    :2;",BLUE,f_m),
 ("                  unsigned int OnceOnly        :1;",BLUE,f_m),
 ("                  unsigned int Effect          :2;   /* set, clear, toggle, hold */",BLUE,f_m),
 ("                  unsigned int RevertEffect    :1;",BLUE,f_m),
 ("                  unsigned int Audible         :1;",BLUE,f_m),
 ("                  unsigned int Value           :4;   /* ticks - or a count, or a delay */",BLUE,f_m),
 ("                  unsigned int LocalEffect     :1;",BLUE,f_m),
 ("                  unsigned int OrnamentOrdinal :4;   /* what the wall or floor looks like */",BLUE,f_m),
 ("        } A;",BLUE,f_m),
 ("        union {",BLUE,f_m),
 ("                struct { ... TargetCell :2; TargetMapX :5; TargetMapY :5; } A;   /* remote */",VIOLET,f_m),
 ("                struct { ... Multiple :12; } B;   /* local effect, launcher, generator */",VIOLET,f_m),
 ("        } B;",BLUE,f_m),
 ("} SENSOR;",BLUE,f_m),
 ("",FG,f_s),
 ("M45_HEALTH_MULTIPLIER  Multiple & 0x0F     M47_KINETIC_ENERGY  Multiple & 0xFF   /* launcher */",GOLD,f_m2),
 ("M46_TICKS              Multiple >> 4       M48_STEP_ENERGY     Multiple >> 8     /* launcher */",GOLD,f_m2),
 ("M49_LOCAL_EFFECT       Multiple            /* generator uses the first pair */",GOLD,f_m2),
 ("",FG,f_s),
 ("The comment in DEFS.H names the four kinds: regular with a local target, regular with a remote target,",FG,f_s),
 ("group generator, and launcher. Nothing in the structure says which kind it is - the sensor's TYPE and the",GOLD,f_s),
 ("ELEMENT of the square it sits on decide that between them, and the same field is a target square, a pair",GOLD,f_s),
 ("of energies or a rotation instruction depending on the answer.",GOLD,f_s)])
y1+=20
y1=box(CA,y1,CW,"Which type number means what depends on the square",ACC,[
 ("There is no floor-sensor bit and no wall-sensor bit. A sensor on a wall or fake-wall square is reached by",FG,f_s),
 ("F275_aszz_SENSOR_IsTriggeredByClickOnWall when the player clicks it, or by the wall event; a sensor on any",FG,f_s),
 ("other square is reached by F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval when something steps on or off it.",FG,f_s),
 ("Type 3 on a wall is 'click with a specific object'. Type 3 on a corridor is 'party'. Same byte.",GOLD,f_s),
 ("",FG,f_s),
 ("Floor sensors do not only live on corridors. Of the %d in the dungeon:"%len(FLOOR),FG,f_s)]+[
 ("      %-12s %4d"%(SQ[e],n),FG,f_m) for e,n in sorted(collections.Counter(s['el'] for s in FLOOR).items())]+[
 ("",FG,f_s),
 ("Forty-three sensors sit on pit squares and fifty on teleporters - a pit or a teleporter is a floor you can",FG,f_s),
 ("stand on, so F276 finds them exactly as it finds the ones in corridors.",FG,f_s)])

# ---------------------------------------------------------------- B: type tables
y2=118
d.text((CB,y2),"The ten floor sensor types",fill=ACC,font=f_sh); y2+=34
rows=[("  #  what triggers it   name                                  n   levels",DIM,f_m)]
for t in range(10):
    n=FC.get(t,0)
    rows.append(("%3d  %-16s %-36s %4s  %s"%(t,FTRIG[t],FLOORN[t],n if n else "-",
        ",".join(str(v) for v in sorted(FLV[t])) if n else "never used"),
        FG if n else RED,f_m2))
y2=box(CB,y2,CW,None,FG,rows)
y2+=20
d.text((CB,y2),"The twenty wall sensor types",fill=ACC,font=f_sh); y2+=34
rows=[("  #  what triggers it   name                                  n   levels",DIM,f_m)]
for t in list(range(19))+[127]:
    n=WC.get(t,0)
    rows.append(("%3d  %-16s %-36s %4s  %s"%(t,WTRIG[t],WALLN[t],n if n else "-",
        ",".join(str(v) for v in sorted(WLV[t])) if n else ("CSB only" if t==18 else "never used")),
        FG if n else RED,f_m2))
y2=box(CB,y2,CW,None,rows and FG,rows)

# ---------------------------------------------------------------- C: effect
y3=118
d.text((CC,y3),"What a sensor actually does - F272",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("if (sensor->A.OnceOnly) M44_SET_TYPE_DISABLED(sensor);      /* type &= 0xFF80 */",BLUE,f_m2),
 ("time = G313_ul_GameTime + sensor->A.Value;",BLUE,f_m2),
 ("if (sensor->A.LocalEffect) {",BLUE,f_m2),
 ("        F270_TriggerLocalEffect(M49_LOCAL_EFFECT(sensor), mapX, mapY, cell);",BLUE,f_m2),
 ("} else {",BLUE,f_m2),
 ("        squareType = M34_SQUARE_TYPE(map[sensor->B.A.TargetMapX][sensor->B.A.TargetMapY]);",BLUE,f_m2),
 ("        cell = (squareType == C00_ELEMENT_WALL) ? sensor->B.A.TargetCell : C00_CELL_NORTHWEST;",BLUE,f_m2),
 ("        F268_SENSOR_AddEvent(G059_SquareTypeToEventType[squareType], targetX, targetY, cell,",BLUE,f_m2),
 ("                             effect, time);",BLUE,f_m2),
 ("}",BLUE,f_m2),
 ("",FG,f_s),
 ("A sensor never does anything itself. It schedules an event on a target square, and the KIND of event is",FG,f_s),
 ("looked up from what that square is made of:",FG,f_s),
 ("G059_auc_Graphic562_SquareTypeToEventType = { 6, 5, 9, 0, 10, 8, 7, 0 }",GOLD,f_m2),
 ("   wall 6   corridor 5   pit 9   stairs 0   door 10   teleporter 8   fake wall 7   ?7 0",GOLD,f_m2),
 ("",FG,f_s),
 ("Stairs map to event type 0, which is not a square event at all - a sensor aimed at a staircase does nothing",RED,f_s),
 ("whatsoever. Not one sensor in the dungeon aims at one.",RED,f_s),
 ("",FG,f_s),
 ("Value is the delay in ticks before the event fires; OnceOnly rewrites the sensor's own type to 0 so it can",FG,f_s),
 ("never fire again - the only self-modifying thing in the dungeon file.",FG,f_s)])
y3+=20
y3=box(CC,y3,CW,"Local effects, and the sensor carousel",ACC,[
 ("if (localEffect == C10_EFFECT_ADD_EXPERIENCE)    /* value 10 */",BLUE,f_m2),
 ("        F269_AddSkillExperience(C08_SKILL_STEAL, 300, cell != CM1_CELL_ANY);",BLUE,f_m2),
 ("else { G403_SensorRotationEffect = localEffect;  ...remember the square and cell... }",BLUE,f_m2),
 ("",FG,f_s),
 ("A local-effect sensor has no target square. Instead it asks for the list of sensors on its own cell to be",FG,f_s),
 ("ROTATED once the whole list has been walked: F271 unlinks the first sensor and relinks it after the last,",FG,f_s),
 ("so the next click sees a different sensor first - and, because F172 takes the LAST sensor's ornament, a",FG,f_s),
 ("different picture on the wall. That is the whole mechanism behind torch brackets, alcove exchangers and",GOLD,f_s),
 ("every wall button that changes appearance when you press it.",GOLD,f_s),
 ("The rotation is deliberately deferred to one call per square, so a run of sensors can only rotate once.",FG,f_s),
 ("",FG,f_s),
 ("%d of the %d regular sensors use a local effect: %d ask for rotate-and-set and %d for rotate-and-clear."%(
     sum(1 for s in SENS if s['localEffect'] and not((s['wall'] and s['type'] in (7,8,9,10,14,15)) or (not s['wall'] and s['type']==6))),
     616,44,65),FG,f_s),
 ("The 300-experience Steal reward is never used by any sensor in Dungeon Master.",RED,f_s),
 ("The other %d have a target square, and %d of those point straight back at the square they are standing on."%(507,81),FG,f_s)])


# ---------------------------------------------------------------- D: second band
BY=max(y1,y2,y3)+40
d.text((CA,BY),"Being clicked - F275_aszz_SENSOR_IsTriggeredByClickOnWall",fill=ACC,font=f_sh)
e1=box(CA,BY+34,CW,None,FG,[
 ("Before it will look at a sensor at all:",FG,f_s),
 ("   the sensor type must not be 0",FG,f_m2),
 ("   there must be a leader - unless the type is 127, the champion portrait",GOLD,f_m2),
 ("   the sensor's cell must be the cell that was clicked",FG,f_m2),
 ("",FG,f_s),
 ("That single exception for type 127 is what lets you recruit the very first champion, when there is nobody",GOLD,f_s),
 ("to be the leader yet.",GOLD,f_s),
 ("Types 11, 12, 13, 16 and 17 - the ones that rotate or remove sensors - additionally only fire when they are",FG,f_s),
 ("the LAST sensor in the cell's run, because anything after them would be rotated away underneath them.",FG,f_s),
 ("The whole run is walked first to count how many sensors each cell has, and only that many are processed:",FG,f_s),
 ("a sensor added to the cell during the walk is not seen until the next click.",FG,f_s)])
e1+=20
d.text((CA,e1),"Being stepped on - F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval",fill=ACC,font=f_sh)
e1=box(CA,e1+34,CW,None,FG,[
 ("Called whenever anything is added to or removed from a square, with a flag saying whether this is the party",FG,f_s),
 ("square. Each floor sensor type asks a different question of what is now standing there:",FG,f_s),
 ("   1  theron, party, creature or object      2  theron, party or creature",FG,f_m2),
 ("   3  the party only                         4  an object of the sensor's Data type",FG,f_m2),
 ("   5  the party, on a staircase              7  a creature",FG,f_m2),
 ("   8  the party carrying an object of that type, anywhere - F274 walks every slot and every chest",FG,f_m2),
 ("   9  a version check                        6  the group generator, which the corridor event drives",FG,f_m2),
 ("",FG,f_s),
 ("Types 5, 7 and 9 are never used in the dungeon, and neither is 0. Type 8, the party-possession sensor,",RED,f_s),
 ("appears seven times: on level 0, level 10 and level 13.",RED,f_s),
 ("F274_IsObjectInPartyPossession searches all four champions' thirty slots and the contents of every chest",FG,f_s),
 ("they carry, then the leader's hand - and it is the one sensor that can fire without anything moving.",FG,f_s)])

d.text((CB,BY),"How they are set up",fill=ACC,font=f_sh)
import collections as _c
eff=_c.Counter(s['effect'] for s in SENS)
val=sorted(_c.Counter(s['value'] for s in SENS).items())
perc=_c.Counter(_c.Counter((s['level'],s['x'],s['y'],s['cell']) for s in SENS).values())
e2=box(CB,BY+34,CW,None,FG,[
 ("effect        set %3d    clear %3d    toggle %3d    hold %3d"%(eff[0],eff[1],eff[2],eff[3]),FG,f_m),
 ("OnceOnly      %3d        Audible     %3d        RevertEffect %3d"%(
   sum(s['onceOnly'] for s in SENS),sum(s['audible'] for s in SENS),sum(s['revertEffect'] for s in SENS)),FG,f_m),
 ("OrnamentOrdinal set on %d of %d - the rest are invisible"%(sum(1 for s in SENS if s['ornamentOrdinal']),len(SENS)),FG,f_m),
 ("",FG,f_s),
 ("Value, the delay in ticks before the event fires:",DIM,f_s),
 ("   "+"   ".join("%d:%d"%(v,n) for v,n in val),GOLD,f_m2),
 ("",FG,f_s),
 ("561 of the 683 sensors fire one tick later - effectively immediately. The eleven at twelve ticks and the",FG,f_s),
 ("five at fifteen are the ones that give you time to walk through before the door shuts behind you.",FG,f_s),
 ("",FG,f_s),
 ("Sensors on the same cell:",DIM,f_s),
 ("   "+"   ".join("%d sensor%s: %d cells"%(k,"" if k==1 else "s",v) for k,v in sorted(perc.items())),GOLD,f_m2),
 ("",FG,f_s),
 ("The record is level 10 at (2,12) cell 0: fourteen and/or gates on one wall cell, with Data masks 240, 112,",GOLD,f_s),
 ("48 and 16 - M42_MASK1 = Data & 0x0F and M43_MASK2 = Data >> 4 - fanning out to eleven different target",GOLD,f_s),
 ("squares. It is a four-bit comparator built entirely out of sensors.",GOLD,f_s),
 ("",FG,f_s),
 ("Sensors per level:",DIM,f_s)]+[
 ("   "+"  ".join("L%-2d %3d"%(lv,n) for lv,n in sorted(_c.Counter(s['level'] for s in SENS).items())[i:i+7]),FG,f_m2)
 for i in (0,7)])

d.text((CC,BY),"Odd corners",fill=ACC,font=f_sh)
e3=box(CC,BY+34,CW,None,FG,[
 ("Ten of the thirty types are never used. On the floor: 0, 5 (party on stairs), 7 (creature) and 9 (version",RED,f_s),
 ("checker). On walls: 7, 11, 12, 14, 15 and 18.",RED,f_s),
 ("Type 18, END GAME, is not merely unused - it does not exist in this engine. It sits behind",RED,f_s),
 ("#ifdef C27_COMPILE_CSB20EN_CSB21EN, a Chaos Strikes Back addition, and Dungeon Master ends instead through",RED,f_s),
 ("F446_zzzz_STARTEND_FuseSequence when Lord Chaos is fused with the Firestaff.",RED,f_s),
 ("",FG,f_s),
 ("All 67 launchers and group generators have the LocalEffect bit set, and for them it means nothing at all -",GOLD,f_s),
 ("those types never reach F272, and their Multiple field is a pair of energies or a health-and-ticks pair.",GOLD,f_s),
 ("The bit is simply how the editor marks a sensor that has no target square.",GOLD,f_s),
 ("",FG,f_s),
 ("A wall sensor with type 0 is not dead weight: 52 of them exist purely to carry an OrnamentOrdinal, which is",FG,f_s),
 ("how a wall gets a picture with no behaviour behind it. F172 takes the LAST sensor's ornament while walking",FG,f_s),
 ("the cell, so a disabled sensor placed after a live one silently changes what the wall looks like.",FG,f_s),
 ("",FG,f_s),
 ("OnceOnly is implemented by M44_SET_TYPE_DISABLED, which ANDs the sensor's type field with 0xFF80 - it",FG,f_s),
 ("overwrites the type with 0 and leaves the Data intact. A spent sensor becomes an ornament.",GOLD,f_s),
 ("",FG,f_s),
 ("The target cell is only honoured when the target square is a wall; anywhere else it is forced to cell 0.",FG,f_s),
 ("81 of the 507 remote sensors aim at their own square, which is how a wall button toggles its own alcove.",FG,f_s)])

im.save("sensors.png"); print("ok",im.size,"end",max(e1,e2,e3))
