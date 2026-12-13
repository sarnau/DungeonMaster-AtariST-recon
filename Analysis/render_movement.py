import sys, os, struct, collections
exec(open("movement_data.py").read())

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

# ---------------------------------------------------------------- arrow panel from graphic 13
L562=[("G000",8),("G001",8),("G002",8)]+[("G%03d"%i,8) for i in range(3,17)]+ \
 [("G017",16),("G018",140),("G019",32),("G020",32),("G021",192),("G022",2),("G023",32),
  ("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),("G029",16),("G030",276),
  ("G031",2),("G032",8),("G033",8),("G034",8),("G035",8),("G036",8),("G037",8),
  ("G038",76),("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),
  ("G045",16),("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),
  ("G052",2),("G053",6),("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),
  ("G059",7),("G060",176),("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),
  ("G066",2)]
O562=revlayout(G562,L562)
BOXM=struct.unpack_from('>4h',G562,O562["G002"])
OX,OY=BOXM[0],BOXM[2]; SW,SH=BOXM[1]-BOXM[0]+1, BOXM[3]-BOXM[2]+1
def arrows(highlight=None,scale=3):
    g=grid(13)
    px=[[g[r][c] for c in range(SW)] for r in range(SH)]
    if highlight is not None:
        x1,x2,y1,y2=highlight
        for r in range(y1-OY,y2-OY+1):
            for c in range(x1-OX,x2-OX+1): px[r][c]^=4
    im2=Image.new('RGB',(SW,SH)); im2.putdata([PAL[px[y][x]] for y in range(SH) for x in range(SW)])
    return im2.resize((SW*scale,SH*scale),Image.NEAREST)
AR=[arrows()]+[arrows(highlight=b) for b in G463_Arrows]
ARTURN=[arrows(highlight=(234,261,125,145)),arrows(highlight=(291,318,125,145))]

# ---------------------------------------------------------------- canvas
IMW,IMH=3400,2760
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - movement and falling",fill=FG,font=f_t)
d.text((40,72),"One step is not one move: F267_dzzz_MOVE_GetMoveResult resolves a chain of up to a thousand relocations before anything comes to rest.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip
sy=112
d.rounded_rectangle([40,sy,3360,sy+296],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"G002_s_Graphic562_Box_MovementArrows, graphic 13, and the four hit boxes in G463_as_Graphic561_Box_MovementArrows - the real bitmap, with F362's exclusive-or highlight",fill=ACC,font=f_h)
CAP=["idle"]+["%s   arrow %d   forward %+d  right %+d"%(ARROWNAME[i],i,G465_Forward[i],G466_Right[i]) for i in range(4)]
px=62
for i,(a,c) in enumerate(zip(AR,CAP)):
    im.paste(a,(px,sy+56))
    d.text((px,sy+56+a.size[1]+10),c,fill=GOLD if i else DIM,font=f_b)
    if i: d.text((px,sy+56+a.size[1]+30),"box (%d,%d)-(%d,%d)"%G463_Arrows[i-1],fill=DIM,font=f_xs)
    px+=a.size[0]+34
im.paste(ARTURN[0],(px,sy+56)); im.paste(ARTURN[1],(px+ARTURN[0].size[0]+34,sy+56))
d.text((px,sy+56+ARTURN[0].size[1]+10),"turn left - box hard-coded in F365",fill=VIOLET,font=f_b)
d.text((px+ARTURN[0].size[0]+34,sy+56+ARTURN[0].size[1]+10),"turn right - (291,318,125,145)",fill=VIOLET,font=f_b)
tx=px+2*ARTURN[0].size[0]+120
d.text((tx,sy+56),"G233_ai_Graphic559_DirectionToStepEastCount  = { %d, %d, %d, %d }"%tuple(G233_StepEast),fill=BLUE,font=F(15,mono=True))
d.text((tx,sy+80),"G234_ai_Graphic559_DirectionToStepNorthCount = { %d, %d, %d, %d }"%tuple(G234_StepNorth),fill=BLUE,font=F(15,mono=True))
d.text((tx,sy+112),"north = -Y, east = +X. F150_wzzz_DUNGEON_UpdateMapCoordinatesAfterRelativeMovement takes a direction, a",fill=FG,font=f_s)
d.text((tx,sy+132),"forward count and a right count, applies the forward step, then normalizes direction+1 and applies the right",fill=FG,font=f_s)
d.text((tx,sy+152),"step - one routine for the party, for creatures, for stairs exits and for the CLIMB DOWN action.",fill=FG,font=f_s)
d.text((tx,sy+184),"There are no diagonal moves anywhere in the engine: the two tables only ever hold 0 and +/-1, and every",fill=GOLD,font=f_s)
d.text((tx,sy+204),"caller passes exactly one non-zero count. Turning is free - it costs no tick and no stamina.",fill=GOLD,font=f_s)
d.text((tx,sy+236),"The party's own facing is G308_i_PartyDirection; a champion's Cell is an absolute compass cell, so turning",fill=DIM,font=f_s)
d.text((tx,sy+256),"the party changes who stands in front without moving anybody.",fill=DIM,font=f_s)

CA,CB,CC=40,1180,2320; CW=1060
TOP=452

# ================================================================ column A
y1=TOP
d.text((CA,y1),"Asking to move - F366_xxxx_COMMAND_ProcessTypes3To6_MoveParty",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("for each champion:",BLUE,f_m),
 ("    F325_bzzz_CHAMPION_DecrementStamina(i, ((Load * 3) / F309_GetMaximumLoad(champion)) + 1);",BLUE,f_m),
 ("",FG,f_s),
 ("Every step costs stamina in proportion to how loaded you are - between 1 and 4 points, paid before",FG,f_s),
 ("the engine even knows whether the move is legal. BUG0_50: dead champions pay too, using the load they",RED,f_s),
 ("had when they died, which is why a Vi Altar hands you back a champion with less stamina than he had.",RED,f_s),
 ("",FG,f_s),
 ("The destination is then computed and tested, in this order:",FG,f_s),
 ("   stairs under you + backward arrow          -> F364_xxxx_COMMAND_TakeStairs, and return",GOLD,f_m2),
 ("   destination is stairs                      -> remove from the square, then TakeStairs, and return",GOLD,f_m2),
 ("   destination is WALL                        -> blocked",GOLD,f_m2),
 ("   destination is DOOR, state not OPEN,       -> blocked",GOLD,f_m2),
 ("      not CLOSED_ONE_FOURTH, not DESTROYED",GOLD,f_m2),
 ("   destination is FAKEWALL, not open,         -> blocked",GOLD,f_m2),
 ("      not imaginary",GOLD,f_m2),
 ("   a group stands there                       -> blocked, and the group gets event 31 'party is adjacent'",GOLD,f_m2),
 ("",FG,f_s),
 ("A door one quarter closed is still walkable - that is the frame you can run under. An imaginary fake wall",FG,f_s),
 ("is walkable in both directions; a real one only when open.",FG,f_s)])
y1+=20

d.text((CA,y1),"Walking into a wall hurts",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("blocked = F321_..._AddPendingDamageAndWounds(F286_hzzz_CHAMPION_GetTargetChampionIndex(",BLUE,f_m),
 ("              destX, destY, NORMALIZE(arrowIndex + partyDirection + 2)),",BLUE,f_m),
 ("              1, MASK0x0008_TORSO | MASK0x0010_LEGS, C2_ATTACK_SELF);",BLUE,f_m),
 ("if (first != (second = F286_..._GetTargetChampionIndex(destX, destY, M17_NEXT(arrowIndex))))",BLUE,f_m),
 ("        blocked |= F321_...(second, 1, TORSO | LEGS, C2_ATTACK_SELF);",BLUE,f_m),
 ("",FG,f_s),
 ("Bumping a wall does one point of C2_ATTACK_SELF damage - the attack type whose wound defence is halved",FG,f_s),
 ("before it is applied - and it can wound the torso or the legs. If either champion actually took damage,",FG,f_s),
 ("C18_SOUND_PARTY_DAMAGED plays.",FG,f_s),
 ("",FG,f_s),
 ("F286 does not simply look at the front cell. It asks F229_hzzz_GROUP_SetOrderedCellsToAttack for the four",FG,f_s),
 ("cells in attack order and returns the first holding a LIVING champion, so the bump always lands on",FG,f_s),
 ("somebody. The two calls start from different cells and usually resolve to two different champions; when",FG,f_s),
 ("they resolve to the same one the second hit is skipped, so a lone survivor takes one point, not two.",FG,f_s),
 ("",FG,f_s),
 ("The damage return value is then reused as the blocked flag. A party of zero champions - the hall of",GOLD,f_s),
 ("champions before anyone is recruited - takes the empty branch instead and keeps the square-type verdict,",GOLD,f_s),
 ("so it is still stopped by the wall but never hurt by it.",GOLD,f_s),
 ("Being blocked also flushes the command queue with F357_qzzz_COMMAND_DiscardAllInput.",FG,f_s)])
y1+=20

d.text((CA,y1),"Speed - the party moves at its slowest member",fill=ACC,font=f_sh); y1+=34
TT=[]
for lo,mx in ((0.30,1),(0.60,1),(0.63,1),(0.90,1),(1.00,1),(1.25,1),(1.50,1),(2.00,1)):
    load=int(500*lo); t=movement_ticks(load,500)
    TT.append(("   %4d / 500   %4.0f%%     %d ticks     %5.2f s"%(load,lo*100,t,t*0.22),GOLD,f_m2))
y1=box(CA,y1,CW,None,FG,[
 ("if (maximumLoad > load) {                    /* BUG0_72: should be >= */",BLUE,f_m),
 ("        ticks = 2;",BLUE,f_m),
 ("        if ((load << 3) > (maximumLoad * 5)) ticks++;        /* above 62.5 % */",BLUE,f_m),
 ("        woundTicks = 1;",BLUE,f_m),
 ("} else {",BLUE,f_m),
 ("        ticks = 4 + (((load - maximumLoad) << 2) / maximumLoad);",BLUE,f_m),
 ("        woundTicks = 2;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("if (Wounds & MASK0x0020_FEET)        ticks += woundTicks;",BLUE,f_m),
 ("if (feet == BOOT OF SPEED)           ticks--;",BLUE,f_m),
 ("",FG,f_s),
 ("   load           of max    speed      real time",DIM,f_m2)]+TT+[
 ("",FG,f_s),
 ("F366 takes the MAXIMUM of these across every living champion and stores it in G310_i_DisabledMovementTicks,",FG,f_s),
 ("which the main loop decrements once per tick and F380 tests before it will dequeue another move command.",FG,f_s),
 ("One overloaded champion slows the whole party. BOOT OF SPEED subtracts a tick from that champion's",GOLD,f_s),
 ("figure, so it only helps if he was the slowest.",GOLD,f_s),
 ("",FG,f_s),
 ("maximumLoad = (STRENGTH * 8 + 100), stamina-adjusted, minus 1/4 if the legs are wounded or 1/8 for any",FG,f_s),
 ("other wound, plus 1/16 for ELVEN BOOTS, rounded up to a multiple of ten. Being tired makes you weaker,",FG,f_s),
 ("which makes you slower, which is the only feedback loop in the movement code.",FG,f_s)])
y1+=20

d.text((CA,y1),"Throwing something also stops you",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("G311_i_ProjectileDisabledMovementTicks = 4;",BLUE,f_m),
 ("G312_i_LastProjectileDisabledMovementDirection = G308_i_PartyDirection;",BLUE,f_m),
 ("",FG,f_s),
 ("F380 refuses a move command if G310 is non-zero, OR if G311 is non-zero and the requested direction",FG,f_s),
 ("equals the direction the last object was thrown in - four ticks, just under a second, so the party cannot",FG,f_s),
 ("chase its own dagger and be hit by it.",FG,f_s),
 ("",FG,f_s),
 ("BUG0_46: only F328_nzzz_CHAMPION_IsObjectThrown sets it. Shooting a bow, casting a projectile spell,",RED,f_s),
 ("Lightning, Dispell, Fireball, Spit and Invoke all leave G311 at zero - so you CAN run into your own",RED,f_s),
 ("fireball. Chaos Strikes Back 2.1 added the same two lines to F326_ozzz_CHAMPION_ShootProjectile.",RED,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"F267 - one function that relocates anything",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("BOOLEAN F267_dzzz_MOVE_GetMoveResult_COPYPROTECTIONCE(",BLUE,f_m),
 ("        THING thing, int sourceMapX, int sourceMapY, int destMapX, int destMapY)",BLUE,f_m),
 ("",FG,f_s),
 ("The party, a creature group, an object, a projectile, an explosion - everything that ever changes square",FG,f_s),
 ("goes through this one function, and the two coordinate pairs double as a mode selector:",FG,f_s),
 ("",FG,f_s),
 ("   source >= 0, dest >= 0     move from one square to another",GOLD,f_m2),
 ("   source <  0, dest >= 0     place on the destination square (create, or arrive from nowhere)",GOLD,f_m2),
 ("   source >= 0, dest <  0     remove from the source square (destroy, or take the stairs)",GOLD,f_m2),
 ("   source == CM2_MAPX_PROJECTILE_ASSOCIATED_OBJECT   place, but ignore absolute teleporter rotation",GOLD,f_m2),
 ("",FG,f_s),
 ("It returns FALSE when the thing was moved. A non-zero return means the caller's GROUP is gone or its",FG,f_s),
 ("ACTIVE_GROUP index has changed - killed by a projectile on the way, killed by the fall, not allowed on",FG,f_s),
 ("the destination map, blocked by the party, or teleported on or off the party map. Every group caller has",FG,f_s),
 ("to check it; the party never does, because for the party it is always FALSE.",FG,f_s),
 ("",FG,f_s),
 ("The result is left in five globals rather than returned: G397_i_MoveResultMapX, G398_i_MoveResultMapY,",DIM,f_s),
 ("G399_ui_MoveResultMapIndex, G400_i_MoveResultDirection and G401_ui_MoveResultCell.",DIM,f_s)])
y2+=20

d.text((CB,y2),"The chain",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("L0728_i_ChainedMoveCount = 1000;   /* No more than 1000 chained moves at once */",BLUE,f_m),
 ("while (--L0728_i_ChainedMoveCount) {",BLUE,f_m),
 ("        square = CurrentMapData[destMapX][destMapY];",BLUE,f_m),
 ("        if (type == TELEPORTER)  { ... destination = teleporter target; continue; }",BLUE,f_m),
 ("        else if (type == PIT && !levitates && OPEN && !IMAGINARY) { ... fall one level; continue; }",BLUE,f_m),
 ("        else if (type == STAIRS && thing is not the party and not a projectile) { ... step off; continue; }",BLUE,f_m),
 ("        else break;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Arriving somewhere can move you again, and the loop keeps going until it lands on something inert. Four",FG,f_s),
 ("things break it: an ordinary square, a closed teleporter or pit, a scope that does not admit what is",FG,f_s),
 ("moving, and a teleporter that names its own square as its target.",FG,f_s),
 ("",FG,f_s),
 ("In the real dungeon the loop is genuinely exercised. Of %d teleporters, %d point at a square that is itself"%(len(TELEPORTER_TT),sum(1 for t in TELEPORTER_TT if t['chained'])),GOLD,f_s),
 ("a teleporter, and %d name their own square - those turn the party and stop. Of the %d open pits, two drop"%(sum(1 for t in TELEPORTER_TT if t['self']),sum(1 for p in PITS if p['open'])),GOLD,f_s),
 ("onto a teleporter square and one drops onto another pit. Nothing in Dungeon Master loops forever, so the",GOLD,f_s),
 ("guard of a thousand is there for the dungeons the engine was expected to be given later.",GOLD,f_s),
 ("",FG,f_s),
 ("Stairs are the odd one out: the party never enters a stairs square through F267 - COMMAND handles that -",FG,f_s),
 ("but an object thrown at stairs is bounced back off them:",FG,f_s),
 ("   if (!STAIRS_UP) fall one level first;",BLUE,f_m2),
 ("   direction = F155_ahzz_DUNGEON_GetStairsExitDirection(destX, destY);",BLUE,f_m2),
 ("   destX += StepEast[direction];  destY += StepNorth[direction];",BLUE,f_m2),
 ("   direction = M18_OPPOSITE(direction);",BLUE,f_m2),
 ("   cell = NORMALIZE((((cell - direction + 1) & 0x0002) >> 1) + direction);",BLUE,f_m2),
 ("so it ends up on the square in front of the stairs, in one of the two cells nearest them. Nothing can",FG,f_s),
 ("come to rest on a staircase.",FG,f_s)])
y2+=20

d.text((CB,y2),"Impacts happen mid-step",fill=ACC,font=f_sh); y2+=34
DY=y2+52
y2=box(CB,y2,CW,None,FG,[
 ("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),("",FG,f_s),
 ("F266_xxxx_MOVE_IsKilledByProjectileImpact runs BEFORE anything is moved, and it tests three positions,",FG,f_s),
 ("not two: the source square, an imaginary intermediary square, and the destination square. Without the",FG,f_s),
 ("middle one a champion in the trailing cell would slide diagonally past a projectile in the leading cell",FG,f_s),
 ("of the next square and never touch it - the case drawn above, straight out of the source comment.",FG,f_s),
 ("",FG,f_s),
 ("The intermediary array is only built when the two squares are ADJACENT: the test is",FG,f_s),
 ("abs(srcX-dstX) + abs(srcY-dstY) == 1, so a teleport is never checked for impacts on the way.",FG,f_s),
 ("",FG,f_s),
 ("Impact processing restarts the whole square scan with a goto every time a projectile is consumed,",DIM,f_s),
 ("because deleting the projectile's event mutates the list being walked.",DIM,f_s)])

# --- the intermediary diagram, drawn into the space reserved above
def cellsq(x,y,sz,marks,label,lcol=DIM):
    d.rectangle([x,y,x+sz,y+sz],fill=(26,26,32),outline=BOXED,width=2)
    d.line([x+sz//2,y,x+sz//2,y+sz],fill=(60,60,72)); d.line([x,y+sz//2,x+sz,y+sz//2],fill=(60,60,72))
    for cell,(txt,col) in marks.items():
        cx=x+(sz//4 if cell in (0,3) else 3*sz//4); cy=y+(sz//4 if cell in (0,1) else 3*sz//4)
        w=d.textlength(txt,font=f_n); d.text((cx-w/2,cy-10),txt,fill=col,font=f_n)
    w=d.textlength(label,font=f_xs); d.text((x+sz/2-w/2,y+sz+6),label,fill=lcol,font=f_xs)
SZ=84; bx=CB+40; GAP=46
cellsq(bx,DY,SZ,{2:("C",GREEN)},"source, cell 2")
d.text((bx+SZ+GAP//2-8,DY+SZ//2-12),">",fill=DIM,font=f_n)
cellsq(bx+SZ+GAP,DY,SZ,{3:("C",GREEN)},"intermediary, cell 3")
d.text((bx+2*SZ+GAP+GAP//2-8,DY+SZ//2-12),">",fill=DIM,font=f_n)
cellsq(bx+2*(SZ+GAP),DY,SZ,{3:("P",RED)},"destination, P in cell 3")
tx2=bx+3*SZ+2*GAP+40
d.text((tx2,DY+2),"C = a champion standing in the trailing cell of the party square.",fill=FG,font=f_s)
d.text((tx2,DY+22),"P = a projectile already sitting in the leading cell of the square ahead.",fill=FG,font=f_s)
d.text((tx2,DY+50),"F266 copies the champion into the cell he will occupy halfway through the",fill=FG,font=f_s)
d.text((tx2,DY+70),"step - PREVIOUS(primary) and NEXT(secondary) - and only then scans the",fill=FG,font=f_s)
d.text((tx2,DY+90),"destination square. Without that middle position C slides diagonally past P",fill=FG,font=f_s)
d.text((tx2,DY+110),"and never touches it - he would arrive in cell 3 only after the scan. The",fill=FG,font=f_s)
d.text((tx2,DY+130),"diagram is the one drawn in the source comment.",fill=FG,font=f_s)

# ================================================================ column C
y3=TOP
d.text((CC,y3),"Falling",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("if ((type == C02_ELEMENT_PIT) && !levitates && OPEN && !IMAGINARY) {",BLUE,f_m),
 ("        if (drawWhileFalling && !G402_B_UseRopeToClimbDownPit)",BLUE,f_m),
 ("                F128_rzzz_DUNGEONVIEW_Draw(direction, destX, destY);",BLUE,f_m),
 ("        mapIndexDest = F154_afzz_DUNGEON_GetLocationAfterLevelChange(mapIndexDest, 1, &destX, &destY);",BLUE,f_m),
 ("        if (thing == PARTY) {",BLUE,f_m),
 ("                if (G402_B_UseRopeToClimbDownPit)",BLUE,f_m),
 ("                        for each living champion",BLUE,f_m),
 ("                                DecrementStamina(i, ((Load * 25) / GetMaximumLoad(champion)) + 1);",BLUE,f_m),
 ("                else if (F324_aezz_CHAMPION_DamageAll(20, LEGS | FEET, C2_ATTACK_SELF))",BLUE,f_m),
 ("                        Play(C06_SOUND_SCREAM);",BLUE,f_m),
 ("        } else if (type == GROUP)",BLUE,f_m),
 ("                outcome = F191_aayz_GROUP_GetDamageAllCreaturesOutcome(group, srcX, srcY, 20, FALSE);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("A fall is attack 20 to legs and feet, at C2_ATTACK_SELF so the wound defence is halved, spread over the",FG,f_s),
 ("party by F324 as 17 + rnd(0..5) per champion, so 17 to 22 each. Creatures take 20 through",FG,f_s),
 ("F191_aayz_GROUP_GetDamageAllCreaturesOutcome. Every extra level in a chain is another full 20.",FG,f_s),
 ("",FG,f_s),
 ("The ROPE turns the same code into a climb: no view redraw, no damage, and instead a stamina charge of",GOLD,f_s),
 ("(Load * 25 / maximumLoad) + 1 - up to twenty-five times the cost of an ordinary step, paid by everyone.",GOLD,f_s),
 ("F407 sets G402 only if the square AHEAD is a pit; the flag is cleared inside F267 the moment it is used,",FG,f_s),
 ("so exactly one level of a chain is climbed and any pit below it is fallen into normally.",FG,f_s),
 ("",FG,f_s),
 ("A level change is pure arithmetic on the map headers: every MAP carries OffsetMapX, OffsetMapY and a",FG,f_s),
 ("Level, and F154 converts local coordinates to world coordinates, adds the level delta, and looks for the",FG,f_s),
 ("map whose rectangle contains the result. Fall off the edge of the map below and you get MAP_INDEX_NONE.",FG,f_s)])
y3+=20

d.text((CC,y3),"Where the dungeon's pits actually go",fill=ACC,font=f_sh); y3+=34
PL=collections.Counter((p['lvl'],p['open']) for p in PITS)
LV=sorted({p['lvl'] for p in PITS})
rows=[("   level        "+"  ".join("%3d"%l for l in LV),DIM,f_m2),
      ("   pits         "+"  ".join("%3d"%(PL[(l,True)]+PL[(l,False)]) for l in LV),GOLD,f_m2),
      ("   open         "+"  ".join("%3d"%PL[(l,True)] for l in LV),GOLD,f_m2)]
y3=box(CC,y3,CW,None,FG,rows+[
 ("",FG,f_s),
 ("%d pit squares, %d of them open at the start. Level 4 is the pit level - 26 of them, and 25 are shut,"%(len(PITS),sum(1 for p in PITS if p['open'])),FG,f_s),
 ("waiting for a sensor. Level 7 is where you actually fall: 8 of its 14 are open.",FG,f_s),
 ("",FG,f_s),
 ("Of the %d open pits, 28 drop you onto plain corridor, two drop onto a teleporter square, and one drops"%sum(1 for p in PITS if p['open']),GOLD,f_s),
 ("onto another pit:",GOLD,f_s),
 ("   level 1 (13,15)  ->  level 2 (8,19)   teleporter",GOLD,f_m2),
 ("   level 2 (6,16)   ->  level 3 (11,26)  teleporter",GOLD,f_m2),
 ("   level 7 (1,1)    ->  level 8 (9,7)    pit  ->  level 9",GOLD,f_m2),
 ("",FG,f_s),
 ("That last one is the only two-level fall in the game, and it is the only place BUG0_28 and BUG0_71 can",FG,f_s),
 ("be seen: the view is redrawn for each map traversed, but with the graphics of the map you started on,",RED,f_s),
 ("and with no delay at all on a fast machine.",RED,f_s),
 ("",FG,f_s),
 ("Not one pit in Dungeon Master is imaginary, and only four are invisible - all on level 11.",DIM,f_s)])
y3+=20

d.text((CC,y3),"The trail you leave",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("for (i = ScentCount; i >= 24; i--) F316_aizz_CHAMPION_DeleteScent(0);",BLUE,f_m),
 ("if (i) F317_adzz_CHAMPION_AddScentStrength(srcX, srcY, GameTime - LastPartyMovementTime);",BLUE,f_m),
 ("G362_l_LastPartyMovementTime = GameTime;   G407_s_Party.ScentCount++;",BLUE,f_m),
 ("Scents[i].Location = { destX, destY, mapIndexDest };   ScentStrengths[i] = 0;",BLUE,f_m),
 ("F317_adzz_CHAMPION_AddScentStrength(destX, destY, MASK0x8000_MERGE_CYCLES | 24);",BLUE,f_m),
 ("",FG,f_s),
 ("Only the party writes scents, and only on a real change of square. The ring holds 24 packed locations -",FG,f_s),
 ("five bits of X, five of Y and six of map index - so the trail crosses levels.",FG,f_s),
 ("",FG,f_s),
 ("F317 is stranger than it looks. Its two coordinate parameters are never used - the whole SCENT it builds",GOLD,f_s),
 ("from them is dead code - and the strength it computes from the LAST entry is then written to EVERY entry",GOLD,f_s),
 ("in the ring. So after each step the entire trail carries the same number, 24, and F331 decays all of them",GOLD,f_s),
 ("except the newest by one per call. The trail a creature smells has no gradient: every square the party",GOLD,f_s),
 ("has visited in the last 24 moves smells exactly as strong as every other, until it ages out.",GOLD,f_s),
 ("",FG,f_s),
 ("The first AddScentStrength call, the one carrying the elapsed time, is therefore overwritten a few lines",DIM,f_s),
 ("later by the second - it changes nothing at all.",DIM,f_s)])
y3+=20

d.text((CC,y3),"Departure and arrival",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval(x, y, thing, partySquare, addThing)",BLUE,f_m),
 ("",FG,f_s),
 ("The move ends with two sensor calls - one on the source square with addThing = FALSE, one on the",FG,f_s),
 ("destination with TRUE. That pair is what makes pressure pads work, and the order is what makes a",FG,f_s),
 ("stepped-off pad release before the stepped-on pad fires.",FG,f_s),
 ("",FG,f_s),
 ("Levitating things skip it entirely - F163/F164 link and unlink them from the square list without ever",FG,f_s),
 ("touching a sensor, which is why a Wizard Eye can cross a pressure pad unnoticed.",FG,f_s),
 ("",FG,f_s),
 ("BUG0_26 / BUG0_29: F264_avzz_MOVE_IsLevitating returns TRUE for projectiles but not for explosions.",RED,f_s),
 ("An explosion therefore falls into a pit opened under it, and an explosion moved by a teleporter or a pit",RED,f_s),
 ("triggers floor sensors on its destination square.",RED,f_s),
 ("",FG,f_s),
 ("If the party lands on a square holding a creature group, the group is simply deleted and its possessions",FG,f_s),
 ("dropped. If a GROUP tries to move onto the party or onto another group, it is removed from the dungeon",FG,f_s),
 ("and F265 books a C60/C61_EVENT_MOVE_GROUP five ticks later to try again - which is how a creature",FG,f_s),
 ("teleported into an occupied square eventually appears.",FG,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: MOVE.C F262-F267, COMMAND.C F364 / F365 / F366 / F380, CHAMPION.C F286 / F309 / F310 / F317 / F325, DUNGEON.C F150 / F154 / F155, "
                "SENSOR.C F276, TIMELINE.C F249 / F251 / F252, GROUP1.C F202, MENUS.C C010_ACTION_CLIMB_DOWN.  "
                "Data: graphic 559 (direction step tables at 3070 and 3078), graphic 561 (arrow step tables and hit boxes), graphic 562 (G002 arrow box), graphic 13, DUNGEON.DAT map headers and squares.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("movement.png")
print("movement.png", im.size)
