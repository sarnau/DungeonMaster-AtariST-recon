import sys, os, struct, collections, csv
exec(open("exchanger_base.py").read())
import dmthings as T, dmtext
EXPL={0:'FIREBALL',1:'SLIME',2:'LIGHTNING BOLT',3:'HARM NON MATERIAL',4:'OPEN DOOR',6:'POISON BOLT',
      7:'POISON CLOUD',40:'SMOKE',50:'FLUXCAGE',100:'REBIRTH 1',101:'REBIRTH 2'}
DIRN=['north','east','south','west']
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
M={}
for m in w0.maps_info():
    r=w0.maps[m['index']]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',r)
    W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1; wo=Bf&0xF; ct=(Cf>>4)&0xF
    meta=w0.rawMapOff+rawo+W*H+ct
    M[m['level']]=dict(W=W,H=H,start=m['start'],lst=list(w0.d[meta:meta+wo]))
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}
L=[]
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3 or (sq>>5)&7 not in (0,6): continue
    se=w0.sensor(ti)
    if se['type'] not in (7,8,9,10,14,15): continue
    B=struct.unpack_from('>H',w0.d,w0.thingOff[3]+8*ti+6)[0]
    mult=B>>4; ke=mult&0xFF; step=mult>>8
    o=se['ornamentOrdinal']; wo=M[mi['level']]['lst'][o-1] if o and o-1<len(M[mi['level']]['lst']) else None
    L.append(dict(lv=mi['level'],x=x,y=y,cell=cell,se=se,orn=wo,ke=ke,step=step))
L.sort(key=lambda r:(r['lv'],r['x'],r['y'],r['cell']))
BYT=collections.Counter(r['se']['type'] for r in L)
launchset={(r['lv'],r['x'],r['y'],r['cell']) for r in L}
trig=collections.defaultdict(list)
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3: continue
    se=w0.sensor(ti)
    if se['localEffect']: continue
    k=(mi['level'],se['targetX'],se['targetY'],se['targetCell'])
    if k in launchset: trig[k].append((x,y,cell,(sq>>5)&7,se))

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
im=Image.new('RGB',(3100,2700),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the projectile launchers",fill=FG,font=f_t)
d.text((40,68),"Seventeen holes in the wall. Thirteen of them are on one level and all thirteen are fired by a single logic gate.",fill=DIM,font=f_s)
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
d.text((X,Y),"What a launcher looks like",fill=ACC,font=f_sh); Y+=32
for k,(o,cap,col) in enumerate(((40,"ornament 40  -  two square vents   level 7, one fireball",FG),
                                (41,"ornament 41  -  two round holes   14 launchers use this",GOLD),
                                (42,"ornament 42  -  two slots   the only object launcher",VIOLET),
                                (59,"ornament 59  -  level 0 (9,0), a double fireball launcher",RED))):
    shot(corridor(o),cap,X+k*STEP,Y,col)
Y+=136*VS+34+8
Y=box(X,Y,4*STEP-22,None,FG,[
 ("Three of the four are what you would expect - a pair of small holes in a plain wall, easy to miss. The fourth is a full-size picture of the Grey Lord, and it is the",FG,f_s),
 ("only wall ornament in the game that is both a portrait and a weapon.",GOLD,f_s)])
TOPB=Y+20
Y=TOPB
d.text((X,Y),"Firing one",fill=ACC,font=f_sh); Y+=32
Y=box(X,Y,1520,None,FG,[
 ("F248_xxxx_TIMELINE_ProcessEvent6_Square_Wall dispatches a wall event to every sensor on the square, and any of",FG,f_s),
 ("types 7 to 10, 14 or 15 whose cell matches calls F247_xxxx_TIMELINE_TriggerProjectileLauncher.",FG,f_s),
 ("",DIM,f_s),
 ("   ProjectileCell = M18_OPPOSITE(Cell);",BLUE,f_m),
 ("   KineticEnergy  = M47_KINETIC_ENERGY(Sensor);   /* B.B.Multiple & 0x00FF */",BLUE,f_m),
 ("   StepEnergy     = M48_STEP_ENERGY(Sensor);      /* B.B.Multiple >> 8     */",BLUE,f_m),
 ("   LaunchSingleProjectile = (type == 7) || (type == 8) || (type == 14);",BLUE,f_m),
 ("   if ((type == 8) || (type == 10)) {",BLUE,f_m),
 ("           First = Second = SensorData + C0xFF80_THING_FIRST_EXPLOSION;",BLUE,f_m),
 ("   } else { ... fetch or create an object ... }",BLUE,f_m),
 ("   if (LaunchSingleProjectile) ProjectileCell = M21_NORMALIZE(ProjectileCell + M05_RANDOM(2));",BLUE,f_m),
 ("   MapX += DirectionToStepEastCount[Cell], MapY += DirectionToStepNorthCount[Cell];",BLUE,f_m),
 ("   G365_B_CreateLauncherProjectile = TRUE;",BLUE,f_m),
 ("   F212_mzzz_PROJECTILE_Create(First, MapX, MapY, ProjectileCell, Cell, KineticEnergy, 100, 0);",BLUE,f_m),
 ("   if (!LaunchSingleProjectile)",BLUE,f_m),
 ("           F212_mzzz_PROJECTILE_Create(Second, MapX, MapY, M17_NEXT(ProjectileCell), Cell, KineticEnergy, 100, 0);",BLUE,f_m),
 ("",DIM,f_s),
 ("The sensor's own cell is the direction it shoots. A double launcher puts one projectile in each of the two cells",FG,f_s),
 ("on the far side; a single launcher picks one of them at random, so you cannot learn which lane a single hole",FG,f_s),
 ("will use. The projectile is created on the square in front of the wall, not on the wall square itself.",FG,f_s),
 ("",DIM,f_s),
 ("For an explosion launcher the 'projectile associated thing' is not a thing at all - it is SensorData - 128, a",FG,f_s),
 ("negative pseudo-thing that the projectile code reads back as an explosion type. Actual EXPLOSION things are",FG,f_s),
 ("only created when the projectile hits something.",FG,f_s)])
Y+=18
Y=box(X,Y,1520,"Three bugs, and one that cannot bite",RED,[
 ("BUG0_21   The step energy is ignored. F212 is called with 0 where StepEnergy should go, so a launcher",RED,f_s),
 ("          projectile never runs out of kinetic energy and travels until it hits a wall, a creature or the",FG,f_s),
 ("          party. Chaos Strikes Back 2.1 fixed it (CHANGE8_01_FIX).",FG,f_s),
 ("          It changes nothing here: all 17 launchers in Dungeon Master store a step energy of 0 anyway.",GREEN,f_s),
 ("",DIM,f_s),
 ("BUG0_19   The object-launcher search loops test against C0xFFFF_THING_NONE where they mean",RED,f_s),
 ("          C0xFFFE_THING_ENDOFLIST, so a square-object launcher that runs out of objects walks off the end of",FG,f_s),
 ("          the thing list and can crash the game. Types 14 and 15 only - and Dungeon Master uses neither.",FG,f_s),
 ("",DIM,f_s),
 ("BUG0_20   A launcher on the edge of the map firing outwards crashes: MapX and MapY are stepped one square in",RED,f_s),
 ("          the firing direction with no bounds check at all. No launcher in Dungeon Master sits on a boundary",FG,f_s),
 ("          facing out.",FG,f_s),
 ("",DIM,f_s),
 ("All three are latent. The engine ships with them and the dungeon simply never asks.",GOLD,f_s)])
Y+=18
Y=box(X,Y,1520,"Level 10  -  thirteen holes, one switch",VIOLET,[
 ("Thirteen of the seventeen launchers are on level 10, in the block between (1,11) and (8,15). Every single one",FG,f_s),
 ("of them is fired by the same sensor:",FG,f_s),
 ("",DIM,f_s),
 ("   L10 (2,12) c0   wall   type 5   and/or gate",VIOLET,f_m),
 ("",DIM,f_s),
 ("Twelve shoot POISON CLOUD and one shoots a pair of POISON DARTS. Kinetic energies run 140, 150, 160, 160, 170,",FG,f_s),
 ("180, 190, 200, 200, 210, 255, 255, 255 - graded so the far end of the room is hit harder than the near end.",FG,f_s),
 ("",DIM,f_s),
 ("An and/or gate keeps a bitmask in its Data, one bit per cell, and fires when M42_MASK1 == M43_MASK2. It is the",FG,f_s),
 ("engine's only combinational logic, and here it is wired to open fire from every wall in the room at once.",GOLD,f_s),
 ("",DIM,f_s),
 ("Level 8 is built the other way round: two launchers at (22,3) and (22,4), each armed by three separate floor",FG,f_s),
 ("sensors laid along the corridor at x 18, 19 and 20 - so the shot comes as you walk toward it, from the far end",FG,f_s),
 ("of the passage you are walking down. Those two are the only audible launchers in the game.",FG,f_s)])
LEFTB=Y

X2=1600; Y=TOPB
d.text((X2,Y),"All seventeen",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"  level  pos      cell dir     type  fires                   orn   KE  step  triggers",fill=DIM,font=f_m); Y+=20
for r in L:
    se=r['se']
    what = ("explosion %d %s"%(se['data'],EXPL.get(se['data'],'?'))) if se['type'] in (8,10) else \
           ("object %d %s"%(se['data'],NAMES.get(se['data'],'?')))
    n=len(trig.get((r['lv'],r['x'],r['y'],r['cell']),[]))
    col = RED if se['type']==10 else (VIOLET if se['type']==9 else FG)
    d.text((X2,Y),"   %2d    (%2d,%2d)   %d  %-6s t%-3d %-24s %3s  %3d   %d   %d"%(
        r['lv'],r['x'],r['y'],r['cell'],DIRN[r['cell']],se['type'],what,str(r['orn']),r['ke'],r['step'],n),fill=col,font=f_m); Y+=18
Y+=8
Y=box(X2,Y,1440,None,FG,[
 ("   %2d   type  8   single launcher (explosion)"%BYT.get(8,0),CYAN,f_m),
 ("   %2d   type  9   double launcher (new object)"%BYT.get(9,0),CYAN,f_m),
 ("   %2d   type 10   double launcher (explosion)"%BYT.get(10,0),CYAN,f_m),
 ("    0   type  7   single launcher (new object)",DIM,f_m),
 ("    0   type 14   single launcher (square object)",DIM,f_m),
 ("    0   type 15   double launcher (square object)",DIM,f_m),
 ("",DIM,f_s),
 ("Twelve poison clouds, four fireballs and one pair of poison darts. Half the launcher types are never used, and",FG,f_s),
 ("the two square-object types - the ones that pick an object up off their own square and throw it - are exactly",FG,f_s),
 ("the two that carry BUG0_19.",FG,f_s)])
Y+=18
Y=box(X2,Y,1440,"The one on level 0",RED,[
 ("Level 0 is the Hall of Champions, and it has a launcher in it. The wall at (9,0) carries wall ornament 59 - a",FG,f_s),
 ("full-size portrait of the Grey Lord - and a type 10 double fireball launcher pointing south, kinetic energy 120.",FG,f_s),
 ("",DIM,f_s),
 ("The square it fires into, (9,1), is a closed teleporter that targets itself, and it holds:",FG,f_s),
 ("",DIM,f_s),
 ("   c0  TELEPORTER  -> (9,1) on its own map, absolute rotation, scope all",VIOLET,f_m),
 ("   c0  TEXT        visible",VIOLET,f_m),
 ("   c0  SENSOR t3   party, data 1 (facing north), effect HOLD",VIOLET,f_m),
 ("   c0  SENSOR t1   theron/party/creature/object -> (10,1)c0, delay 15",VIOLET,f_m),
 ("",DIM,f_s),
 ("(10,1) is a pair of chained and/or gates; one of them fires the launcher after a fifteen-tick pause. And the",FG,f_s),
 ("text on the square reads:",FG,f_s),
 ("",DIM,f_s),
 ("   IT IS TOO BAD YOU DID NOT DISCOVER THE TRUE SECRET OF THE FIRESTAFF.",GOLD,f_m),
 ("   NOW THAT I HAVE IT I HAVE NO FURTHER NEED FOR YOU!",GOLD,f_m),
 ("",DIM,f_s),
 ("What opens the way in is at (1,3), also a closed teleporter aimed at (9,1), carrying two party-possession",FG,f_s),
 ("sensors - both asking for object icon 27, THE FIRESTAFF. Icon 27 is the plain staff. The finished one, with",FG,f_s),
 ("the Power Gem in it, is icon 28 and does not match.",FG,f_s),
 ("",DIM,f_s),
 ("So this is the losing ending, and it is assembled entirely out of ordinary dungeon parts: a possession sensor,",RED,f_s),
 ("two self-targeting teleporters, two logic gates, a piece of text and a fireball launcher wearing a picture.",RED,f_s),
 ("Nothing in the engine knows about it.",RED,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("launchers.png"); print("ok",im2.size)
