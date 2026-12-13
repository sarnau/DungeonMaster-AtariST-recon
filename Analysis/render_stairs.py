import sys, os, collections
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
FR=["StairsUpFront_D3L","StairsUpFront_D3C","StairsUpFront_D3R","StairsUpFront_D2L","StairsUpFront_D2C","StairsUpFront_D2R",
"StairsUpFront_D1L","StairsUpFront_D1C","StairsUpFront_D1R","StairsUpFront_D0L","StairsUpFront_D0R",
"StairsDownFront_D3L","StairsDownFront_D3C","StairsDownFront_D3R","StairsDownFront_D2L","StairsDownFront_D2C","StairsDownFront_D2R",
"StairsDownFront_D1L","StairsDownFront_D1C","StairsDownFront_D1R","StairsDownFront_D0L","StairsDownFront_D0R",
"StairsSide_D2L","StairsSide_D2R","StairsUpSide_D1L","StairsUpSide_D1R","StairsDownSide_D1L","StairsDownSide_D1R",
"StairsSide_D0L","StairsSide_D0R"]
FRAME={FR[k]:list(G558[4692-8*k:4692-8*k+8]) for k in range(30)}
CN=["SIDE_D0L","DOWN_SIDE_D1L","UP_SIDE_D1L","SIDE_D2L","DOWN_FRONT_D0C_LEFT","DOWN_FRONT_D1C","DOWN_FRONT_D1L",
"DOWN_FRONT_D2C","DOWN_FRONT_D2L","DOWN_FRONT_D3C","DOWN_FRONT_D3L","UP_FRONT_D0C_LEFT","UP_FRONT_D1C","UP_FRONT_D1L",
"UP_FRONT_D2C","UP_FRONT_D2L","UP_FRONT_D3C","UP_FRONT_D3L"]
BM={17-k:90+k for k in range(18)}          # G079 is filled backwards
GFX={i:grid(BM[i]) for i in range(18)}
FLOOR=grid(75); CEIL=grid(76)
def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29): vp[r]=list(CEIL[r])
    for r in range(70): vp[66+r]=list(FLOOR[r])
    return vp
def blit(vp,bmi,frname,fliph=False):
    x1,x2,y1,y2,bw,h,sx,sy=FRAME[frname]
    if bw==0: return
    g=GFX[bmi]
    src=[row[::-1] for row in g] if fliph else g
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            v=src[sy+r][sx+c]
            if v!=10: vp[y1+r][x1+c]=v
def toimg(g,scale=1):
    h=len(g); w=len(g[0]); im=Image.new('RGB',(w,h))
    im.putdata([PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im
def V(fn):
    vp=background(); fn(vp); return vp

# ---- census ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
MAPS=[dict(m,ox=w0.maps[m['index']][6],oy=w0.maps[m['index']][7]) for m in w0.maps_info()]
bylvl=collections.defaultdict(list)
for m in MAPS: bylvl[m['level']].append(m)
def gsq(level,gx,gy):
    for m in bylvl.get(level,[]):
        if m['ox']<=gx<=m['ox']+m['w']-1 and m['oy']<=gy<=m['oy']+m['h']-1:
            return w0.d[m['start']+(gx-m['ox'])*m['h']+(gy-m['oy'])]
    return None
def styp(m,x,y):
    if not(0<=x<m['w'] and 0<=y<m['h']): return 0
    return (w0.d[m['start']+x*m['h']+y]>>5)&7
per={}; stairs=[]
for m in MAPS:
    a=up=ns=0
    for x in range(m['w']):
        for y in range(m['h']):
            s=w0.d[m['start']+x*m['h']+y]
            if (s>>5)&7!=3: continue
            a+=1; up+=bool(s&4); ns+=bool(s&8); stairs.append((m,x,y,s))
    if a: per[m['level']]=(a,up,a-up,ns,a-ns)
NS=len(stairs); NUP=sum(1 for _,_,_,s in stairs if s&4); NNS=sum(1 for _,_,_,s in stairs if s&8)
paired=sum(1 for m,x,y,s in stairs if (lambda b: b is not None and (b>>5)&7==3)(gsq(m['level']+(-1 if s&4 else 1),m['ox']+x,m['oy']+y)))
DIR=["north","east","south","west"]
exitd=collections.Counter(); oneblocked=0
for m,x,y,s in stairs:
    b = 0 if (s&8) else 1
    px,py=(x+1,y) if b else (x,y-1)
    nx,ny=(x-1,y) if b else (x,y+1)
    t1=styp(m,px,py); t2=styp(m,nx,ny)
    if (t1 in(0,3)) != (t2 in(0,3)): oneblocked+=1
    exitd[DIR[((t1 in (0,3))<<1)+b]]+=1
adj=sum(1 for m,x,y,s in stairs for dx,dy in ((1,0),(0,1)) if styp(m,x+dx,y+dy)==3)
onstairs=sum(1 for mi,x,y,sq,c,tt,ti in w0.things() if (sq>>5)&7==3)
ft=collections.Counter()
for mi,x,y,sq,c,tt,ti in w0.things():
    if tt==3 and (sq>>5)&7 not in (0,6): ft[w0.sensor(ti)['type']]+=1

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
im=Image.new('RGB',(3000,2900),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the stairs",fill=FG,font=f_t)
d.text((40,68),"Eighteen bitmaps loaded backwards, thirty frames, and a facing that is never stored - it is worked out from the walls each time you arrive.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

VS=2
def shot(vp,label,gx,gy,lc=None):
    im.paste(toimg(vp,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=lc or FG,font=f_l)
X=40; Y=118
d.text((X,Y),"What the party sees",fill=ACC,font=f_sh); Y+=32
STEP=224*VS+22
shot(V(lambda v: blit(v,16,"StairsUpFront_D3C")),   "UP, three squares ahead",X,Y,GOLD)
shot(V(lambda v: blit(v,14,"StairsUpFront_D2C")),   "UP, two ahead",X+STEP,Y,GOLD)
shot(V(lambda v: blit(v,12,"StairsUpFront_D1C")),   "UP, one ahead",X+2*STEP,Y,GOLD)
shot(V(lambda v:(blit(v,11,"StairsUpFront_D0L"),blit(v,11,"StairsUpFront_D0R",True))),
                                                     "UP, standing on it - one bitmap and its mirror",X+3*STEP,Y,GOLD)
Y+=136*VS+32
shot(V(lambda v: blit(v,9,"StairsDownFront_D3C")),  "DOWN, three squares ahead",X,Y,CYAN)
shot(V(lambda v: blit(v,7,"StairsDownFront_D2C")),  "DOWN, two ahead",X+STEP,Y,CYAN)
shot(V(lambda v: blit(v,5,"StairsDownFront_D1C")),  "DOWN, one ahead",X+2*STEP,Y,CYAN)
shot(V(lambda v:(blit(v,4,"StairsDownFront_D0L"),blit(v,4,"StairsDownFront_D0R",True))),
                                                     "DOWN, standing on it",X+3*STEP,Y,CYAN)
Y+=136*VS+32
shot(V(lambda v:(blit(v,17,"StairsUpFront_D3L"),blit(v,10,"StairsDownFront_D3R",True))),
     "three ahead in the side lanes - UP left, DOWN right",X,Y)
shot(V(lambda v:(blit(v,15,"StairsUpFront_D2L"),blit(v,8,"StairsDownFront_D2R",True))),
     "two ahead in the side lanes - UP left, DOWN right",X+STEP,Y)
shot(V(lambda v:(blit(v,13,"StairsUpFront_D1L"),blit(v,6,"StairsDownFront_D1R",True))),
     "one ahead in the side lanes - UP left, DOWN right",X+2*STEP,Y)
shot(V(lambda v:(blit(v,3,"StairsSide_D2L"),blit(v,3,"StairsSide_D2R",True),
                 blit(v,2,"StairsUpSide_D1L"),blit(v,1,"StairsDownSide_D1R",True),
                 blit(v,0,"StairsSide_D0L"),blit(v,0,"StairsSide_D0R",True))),
     "edge-on: the SIDE views at D2, D1 and D0 - UP left, DOWN right",X+3*STEP,Y)
Y+=136*VS+32+8
Y=box(X,Y,4*STEP-22,None,FG,[
 ("A stairs square is drawn as C19_ELEMENT_STAIRS_FRONT or C18_ELEMENT_STAIRS_SIDE depending on whether its orientation bit matches the direction you are looking:",FG,f_s),
 ("",DIM,f_s),
 ("   SquareAspect[C0_ELEMENT] = ((Square & MASK0x0008_STAIRS_NORTH_SOUTH_ORIENTATION) >> 3) == M16_IS_ORIENTED_WEST_EAST(Direction) ? C18_STAIRS_SIDE : C19_STAIRS_FRONT;",BLUE,f_m),
 ("",DIM,f_s),
 ("There is no side view at D3 and no separate centre frame at D0. Standing on a staircase, the engine draws the D0C_LEFT bitmap into the D0L box and the same bitmap flipped into",FG,f_s),
 ("the D0R box - which is why the stairwell around you is perfectly symmetric. At D2 and D0 the edge-on view uses one bitmap for up and down alike; only D1 has a separate pair.",FG,f_s)])
TOPB=Y+20

# ---------------- lower half ----------------
Y=TOPB
d.text((X,Y),"18 graphics, loaded backwards",fill=ACC,font=f_sh); Y+=32
Y0=Y
d.text((X,Y),"  graphic   G079[]   constant                       size",fill=DIM,font=f_m); Y+=20
for k in range(18):
    idx=17-k; g=90+k; h=len(GFX[idx]); wdt=len(GFX[idx][0])
    col = GOLD if CN[idx].startswith("UP") else (CYAN if CN[idx].startswith("DOWN") else VIOLET)
    d.text((X,Y),"    %3d       %2d     C%02d_STAIRS_BITMAP_%-20s %3d x %-3d"%(g,idx,idx,CN[idx],wdt,h),fill=col,font=f_m); Y+=18
Y+=10
Y=box(X,Y,900,None,FG,[
 ("F096 walks the eighteen graphics forwards and the array backwards:",FG,f_s),
 ("",DIM,f_s),
 ("   GraphicIndex = &G079_ai_StairsNativeBitmapIndices[C17_STAIRS_BITMAP_UP_FRONT_D3L];",BLUE,f_m),
 ("   Counter = (CurrentMap->D.WallSet * C018_STAIRS_GRAPHIC_COUNT) + C090_GRAPHIC_FIRST_STAIRS;",BLUE,f_m),
 ("   while (Counter < Counter + 18) { *(GraphicIndex--) = Counter++; }",BLUE,f_m),
 ("",DIM,f_s),
 ("so graphic 90 lands in slot 17 and graphic 107 in slot 0. The set is chosen by the map's WallSet field -",FG,f_s),
 ("and every map in Dungeon Master has WallSet 0 and FloorSet 0, so graphics 90 to 107 are the only stairs",FG,f_s),
 ("in the game. The next set would start at 108, which is where the door sets already live.",FG,f_s)])
Y+=18
d.text((X,Y),"30 frames  -  G110..G139, graphic 558, offsets 4692 down to 4460",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"  global  frame                 bitmap                    size       viewport box",fill=DIM,font=f_m); Y+=20
USED={"StairsUpFront_D3L":(17,0),"StairsUpFront_D3C":(16,0),"StairsUpFront_D3R":(17,1),
"StairsUpFront_D2L":(15,0),"StairsUpFront_D2C":(14,0),"StairsUpFront_D2R":(15,1),
"StairsUpFront_D1L":(13,0),"StairsUpFront_D1C":(12,0),"StairsUpFront_D1R":(13,1),
"StairsUpFront_D0L":(11,0),"StairsUpFront_D0R":(11,1),
"StairsDownFront_D3L":(10,0),"StairsDownFront_D3C":(9,0),"StairsDownFront_D3R":(10,1),
"StairsDownFront_D2L":(8,0),"StairsDownFront_D2C":(7,0),"StairsDownFront_D2R":(8,1),
"StairsDownFront_D1L":(6,0),"StairsDownFront_D1C":(5,0),"StairsDownFront_D1R":(6,1),
"StairsDownFront_D0L":(4,0),"StairsDownFront_D0R":(4,1),
"StairsSide_D2L":(3,0),"StairsSide_D2R":(3,1),"StairsUpSide_D1L":(2,0),"StairsUpSide_D1R":(2,1),
"StairsDownSide_D1L":(1,0),"StairsDownSide_D1R":(1,1),"StairsSide_D0L":(0,0),"StairsSide_D0R":(0,1)}
for k,nm in enumerate(FR):
    x1,x2,y1,y2,bw,h,sx,sy=FRAME[nm]
    bi,fl=USED[nm]
    col = GOLD if "Up" in nm else (CYAN if "Down" in nm else VIOLET)
    d.text((X,Y),"  G%-3d    %-21s %3d%-11s %3d x %-3d   x %3d-%3d  y %3d-%3d"%(
        110+k,nm,BM[bi]," flipped" if fl else "",bw*2,h,x1,x2,y1,y2),fill=col,font=f_m); Y+=18
LEFTB=Y

X2=1000; Y=TOPB
d.text((X2,Y),"Which way is out?",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,900,None,FG,[
 ("A staircase stores one orientation bit and no facing at all. The direction you step out in is recomputed",FG,f_s),
 ("from the surrounding walls every time:",FG,f_s),
 ("",DIM,f_s),
 ("int F155_ahzz_DUNGEON_GetStairsExitDirection(MapX, MapY)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("    if (b = !M07_GET(GetSquare(MapX,MapY), MASK0x0008_STAIRS_NORTH_SOUTH_ORIENTATION)) {",BLUE,f_m),
 ("        MapX += DirectionToStepEastCount[C1_DIRECTION_EAST];   /* probe east  */",BLUE,f_m),
 ("    } else {",BLUE,f_m),
 ("        MapY += DirectionToStepNorthCount[C0_DIRECTION_NORTH]; /* probe north */",BLUE,f_m),
 ("    }",BLUE,f_m),
 ("    t = M34_SQUARE_TYPE(GetSquare(MapX, MapY));",BLUE,f_m),
 ("    return (((t == C00_ELEMENT_WALL) || (t == C03_ELEMENT_STAIRS)) << 1) + b;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",DIM,f_s),
 ("Probe one of the two axis neighbours; if it is solid the exit is the other way. Four lines, no stored",FG,f_s),
 ("facing, and it produces a direction in the same 0=north 1=east 2=south 3=west encoding the party uses.",FG,f_s),
 ("",DIM,f_s),
 ("The step tables it leans on sit in the last sixteen bytes of graphic 559 - the first two globals declared",FG,f_s),
 ("in DUNGEON.C, and therefore the last two in a blob laid out in reverse:",FG,f_s),
 ("",DIM,f_s),
 ("   G234_ai_Graphic559_DirectionToStepNorthCount = {-1, 0, 1, 0}   at offset 3070",VIOLET,f_m),
 ("   G233_ai_Graphic559_DirectionToStepEastCount  = { 0, 1, 0,-1}   at offset 3078",VIOLET,f_m)])
Y+=18
Y=box(X2,Y,900,"Taking them",GREEN,[
 ("VOID F364_xxxx_COMMAND_TakeStairs(P733_B_StairsGoDown)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("    F267_dzzz_MOVE_GetMoveResult(THING_PARTY, PartyMapX, PartyMapY, NOT_ON_A_SQUARE, 0);",BLUE,f_m),
 ("    NewPartyMapIndex = F154_afzz_DUNGEON_GetLocationAfterLevelChange(",BLUE,f_m),
 ("                           PartyMapIndex, P733_B_StairsGoDown ? -1 : 1, &PartyMapX, &PartyMapY);",BLUE,f_m),
 ("    F173_gzzz_DUNGEON_SetCurrentMap(NewPartyMapIndex);",BLUE,f_m),
 ("    F284_czzz_CHAMPION_SetPartyDirection(F155_ahzz_DUNGEON_GetStairsExitDirection(PartyMapX, PartyMapY));",BLUE,f_m),
 ("    F173_gzzz_DUNGEON_SetCurrentMap(PartyMapIndex);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",DIM,f_s),
 ("Both call sites pass MASK0x0004_STAIRS_UP as the argument, and the delta is -1 when it is set - lower map",FG,f_s),
 ("index means nearer the surface. The parameter's name in the reconstruction reads the opposite way round.",FG,f_s),
 ("",DIM,f_s),
 ("Three separate things take the stairs, and only one of them is walking onto them:",GOLD,f_s),
 ("   move onto a stairs square    F366 spots the destination type and calls TakeStairs at once",FG,f_s),
 ("   turn left or right on them   F365 checks the square before it even turns",FG,f_s),
 ("   move backward on them        arrow index 2, checked before the step is computed",FG,f_s),
 ("",DIM,f_s),
 ("So you never actually stand on a staircase and look around: any turn takes you to the other end of it, and",FG,f_s),
 ("your facing on arrival is whatever GetStairsExitDirection says. You cannot walk up stairs backwards.",FG,f_s)])
Y+=18
Y=box(X2,Y,900,"Everything else is pushed off",VIOLET,[
 ("F267, for anything that is not the party and not a projectile:",FG,f_s),
 ("",DIM,f_s),
 ("   if (DestinationSquareType == C03_ELEMENT_STAIRS && Thing != PARTY && ThingType != PROJECTILE) {",BLUE,f_m),
 ("       if (!M07_GET(DestinationSquare, MASK0x0004_STAIRS_UP))",BLUE,f_m),
 ("           MapIndexDestination = GetLocationAfterLevelChange(MapIndexDestination, 1, &x, &y);",BLUE,f_m),
 ("       Direction = F155_ahzz_DUNGEON_GetStairsExitDirection(x, y);",BLUE,f_m),
 ("       x += DirectionToStepEastCount[Direction], y += DirectionToStepNorthCount[Direction];",BLUE,f_m),
 ("       ...",BLUE,f_m),
 ("   } else break;",BLUE,f_m),
 ("",DIM,f_s),
 ("An object thrown at a down staircase falls to the level below and slides one square out of the far end.",FG,f_s),
 ("Nothing ever comes to rest on a staircase - and the dungeon bears that out: across all 58 stairs squares",FG,f_s),
 ("there is not a single thing of any type.",FG,f_s),
 ("",DIM,f_s),
 ("Creatures cannot enter one at all. GROUP1.C requires SquareType != C03_ELEMENT_STAIRS before a creature",FG,f_s),
 ("may step, and GROUP2.C's pathing treats a staircase exactly as it treats a wall.",FG,f_s),
 ("",DIM,f_s),
 ("Projectiles pass over a staircase freely, except that PROJEXPL.C makes one impact when it would fly from",FG,f_s),
 ("a stairs square to another stairs square. No two stairs squares in Dungeon Master are adjacent, so that",FG,f_s),
 ("clause never fires - nor does the '|| t == C03_ELEMENT_STAIRS' half of GetStairsExitDirection's test.",FG,f_s)])
RIGHTB=Y

X3=1940; Y=TOPB
d.text((X3,Y),"Every staircase",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"  level  stairs  up  down  N-S  E-W",fill=DIM,font=f_m); Y+=20
for l in sorted(per):
    d.text((X3,Y),"   %2d      %3d  %3d   %3d  %3d  %3d"%(l,*per[l]),fill=FG,font=f_m); Y+=18
d.text((X3,Y),"  ---------------------------------",fill=BOXED,font=f_m); Y+=18
d.text((X3,Y),"  TOTAL    %3d  %3d   %3d  %3d  %3d"%(NS,NUP,NS-NUP,NNS,NS-NNS),fill=CYAN,font=f_m); Y+=26
Y=box(X3,Y,900,None,FG,[
 ("29 up and 29 down. Every level in the game has at least one staircase, including level 13, which has two",FG,f_s),
 ("and both go up.",FG,f_s),
 ("",DIM,f_s),
 ("Two invariants the data honours without exception:",GOLD,f_s),
 ("",DIM,f_s),
 ("   %d of %d   a staircase lands on a staircase on the target level"%(paired,NS),GREEN,f_m),
 ("   %d of %d   exactly one of the two axis neighbours is solid"%(oneblocked,NS),GREEN,f_m),
 ("",DIM,f_s),
 ("The first means no staircase in Dungeon Master leads anywhere but to its partner. The second means the",FG,f_s),
 ("runtime probe in GetStairsExitDirection is never ambiguous - there is always exactly one way out, and it",FG,f_s),
 ("was never necessary to store it.",FG,f_s),
 ("",DIM,f_s),
 ("Resulting exit directions:  %d north, %d east, %d south, %d west."%(exitd['north'],exitd['east'],exitd['south'],exitd['west']),FG,f_s),
 ("Adjacent pairs of stairs squares anywhere in the dungeon: %d."%adj,FG,f_s),
 ("Things sitting on a stairs square: %d."%onstairs,FG,f_s)])
Y+=18
Y=box(X3,Y,900,"BUG0_31  -  the sensor that never fires",RED,[
 ("C005_SENSOR_FLOOR_PARTY_ON_STAIRS exists, is documented, and can never trigger:",FG,f_s),
 ("",DIM,f_s),
 ("   if ((L0771_ui_ThingType != CM1_THING_TYPE_PARTY) || (SQUARE_TYPE(Square) != C03_ELEMENT_STAIRS))",BLUE,f_m),
 ("",DIM,f_s),
 ("The wrong local is tested. L0771 is not the thing type the surrounding code is working with - L0767 is,",FG,f_s),
 ("and the correct variable is used two lines later in the sibling branch. The first half of the condition is",FG,f_s),
 ("always TRUE, so the sensor is skipped every time.",FG,f_s),
 ("",DIM,f_s),
 ("It costs nothing here. The floor sensor types actually placed in Dungeon Master are:",FG,f_s),
 ("",DIM,f_s)]
 + [("   %d  %-30s x%d"%(k,T.FLOOR_SENSOR.get(k,'?'),v),VIOLET,f_m) for k,v in sorted(ft.items())]
 + [("",DIM,f_s),
 ("and type 5 is not among them. Nor are types 0, 5, 7 and 9 - four of the ten documented floor sensors are",FG,f_s),
 ("never used anywhere in the game.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("stairs.png"); print("ok",im2.size)
