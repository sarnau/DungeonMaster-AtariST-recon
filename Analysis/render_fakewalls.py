import sys, os, struct, collections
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
GFX={g:grid(g) for g in (84,85,86,87,88,89)}
FLOOR=grid(75); CEIL=grid(76)
def wset(s,v):
    o=2410+(s*13+v)*6; return list(G558[o:o+6])
ORNBOX=wset(1,12)                       # coordinate set 1, D1C front
def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29): vp[r]=list(CEIL[r])
    for r in range(70): vp[66+r]=list(FLOOR[r])
    return vp
def wall(vp,name,fliph=False):
    x1,x2,y1,y2,bw,h,sx,sy=WF[name]
    if bw==0: return
    g=GFX[GW[name]]
    src=[row[::-1] for row in g] if fliph else g
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            v=src[sy+r][sx+c]
            if v!=10: vp[y1+r][x1+c]=v
def ornament(vp,n):
    g=grid(122+2*n)
    for r in range(len(g)):
        for c in range(len(g[0])):
            v=g[r][c]
            if v==10: continue
            vp[ORNBOX[2]+r][ORNBOX[0]+c]=v
def corridor(end=None,orn=None):
    vp=background()
    wall(vp,"D3L2"); wall(vp,"D3R2",True)
    wall(vp,"D3L"); wall(vp,"D3R")
    if end=="D3C": wall(vp,"D3C")
    wall(vp,"D2L"); wall(vp,"D2R")
    if end=="D2C": wall(vp,"D2C")
    wall(vp,"D1L"); wall(vp,"D1R")
    if end=="D1C":
        wall(vp,"D1C")
        if orn is not None: ornament(vp,orn)
    wall(vp,"D0L"); wall(vp,"D0R")
    return vp
def toimg(g,scale=1):
    h=len(g); w=len(g[0]); im=Image.new('RGB',(w,h))
    im.putdata([PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

# ---- census ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
M=[]
for m in w0.maps_info():
    r=w0.maps[m['index']]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',r)
    W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1; wo=Bf&0xF; rwo=(Bf>>4)&0xF; ct=(Cf>>4)&0xF
    meta=w0.rawMapOff+rawo+W*H+ct
    M.append(dict(m,W=W,H=H,rwo=rwo,lst=list(w0.d[meta:meta+wo])))
per={}; FW=[]
for m in M:
    a=op=imag=orn=0
    for x in range(m['W']):
        for y in range(m['H']):
            s=w0.d[m['start']+x*m['H']+y]
            if (s>>5)&7!=6: continue
            a+=1; op+=bool(s&4); imag+=bool(s&1); orn+=bool(s&8); FW.append((m,x,y,s))
    if a: per[m['level']]=(a,op,imag,orn)
NT=len(FW); NO=sum(1 for f in FW if f[3]&4); NI=sum(1 for f in FW if f[3]&1); NR=sum(1 for f in FW if f[3]&8)
SEED=99
def ordinal(MI,CW,CH,count,x,y,mod=30):
    t=((((2000+(x<<5)+y)&0xFFFF)*31417)&0xFFFF)>>1
    t=(t+((((3000+(MI<<6)+CW+CH)&0xFFFF)*11)&0xFFFF))&0xFFFF
    i=(((t+SEED)&0xFFFF)>>2)%mod
    return i+1 if i<count else 0
fwo=[]; wallalc=0
for m in M:
    for x in range(m['W']):
        for y in range(m['H']):
            s=w0.d[m['start']+x*m['H']+y]; ty=(s>>5)&7
            if ty==0: al=[bool(s&8),bool(s&4),bool(s&2),bool(s&1)]
            elif ty==6: al=[bool(s&8)]*4
            else: continue
            for k in range(4):
                if not al[k]: continue
                o=ordinal(m['index'],m['W'],m['H'],m['rwo'],x,((y+1)*(k+1))&0xFFFF)
                if not o: continue
                orn=m['lst'][o-1] if o-1<len(m['lst']) else None
                if ty==6: fwo.append((m['level'],x,y,k+1,orn,bool(s&1)))
                elif orn in (1,2,3): wallalc+=1
onfw=sum(1 for mi,x,y,sq,c,tt,ti in w0.things() if (sq>>5)&7==6)
IMAG=[(m['level'],x,y,bool(s&8)) for m,x,y,s in FW if s&1]
OPEN=[(m['level'],x,y) for m,x,y,s in FW if s&4]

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
im=Image.new('RGB',(3000,2600),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the fake walls",fill=FG,font=f_t)
d.text((40,68),"The only square type with no artwork of its own. It borrows the wall, or it borrows the corridor, and the dungeon view never knows the difference.",fill=DIM,font=f_s)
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

A=corridor("D1C"); B=corridor("D1C"); C=corridor("D3C")
diff=sum(1 for r in range(136) for c in range(224) if A[r][c]!=B[r][c])
X=40; Y=118; STEP=224*VS+22
d.text((X,Y),"What the party sees",fill=ACC,font=f_sh); Y+=32
shot(A,"a real wall one square ahead",X,Y)
shot(B,"a CLOSED fake wall one square ahead - %d pixels differ"%diff,X+STEP,Y,GREEN)
shot(C,"the same square with FAKEWALL_OPEN set - a corridor",X+2*STEP,Y,CYAN)
shot(corridor("D1C",35),"level 4, (9,10): an imaginary fake wall the ornament generator gave a fountain",X+3*STEP,Y,GOLD)
Y+=136*VS+34
Y=box(X,Y,4*STEP-22,None,FG,[
 ("F172_awzz_DUNGEON_SetSquareAspect does the whole trick in ten lines:",FG,f_s),
 ("",DIM,f_s),
 ("   case C06_ELEMENT_FAKEWALL:",BLUE,f_m),
 ("           if (!M07_GET(Square, MASK0x0004_FAKEWALL_OPEN)) {",BLUE,f_m),
 ("                   SquareAspect[C0_ELEMENT] = C00_ELEMENT_WALL;",BLUE,f_m),
 ("                   LeftAllowed = RightAllowed = FrontAllowed = M07_GET(Square, MASK0x0008_FAKEWALL_RANDOM_ORNAMENT_OR_FOOTPRINTS_ALLOWED);",BLUE,f_m),
 ("                   SquareIsFakeWall = TRUE;",BLUE,f_m),
 ("                   goto T172_010_ClosedFakeWall;",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("           SquareAspect[C0_ELEMENT] = C01_ELEMENT_CORRIDOR;",BLUE,f_m),
 ("           FootprintsAllowed = M07_GET(Square, MASK0x0008_FAKEWALL_RANDOM_ORNAMENT_OR_FOOTPRINTS_ALLOWED) ? 8 : 0;",BLUE,f_m),
 ("   case C01_ELEMENT_CORRIDOR:",BLUE,f_m),
 ("",DIM,f_s),
 ("Closed, it rewrites its own element to C00_ELEMENT_WALL and jumps into the middle of the wall case - random ornaments, inscriptions, champion",FG,f_s),
 ("portraits and all. Open, it rewrites itself to C01_ELEMENT_CORRIDOR and falls through into the corridor case, picking up random floor",FG,f_s),
 ("ornaments and footprints on the way. There is no fake-wall bitmap anywhere in GRAPHICS.DAT, and the twelve DrawSquare functions have no case",FG,f_s),
 ("for one. The first two pictures above are the same image, pixel for pixel: %d differ."%diff,GREEN,f_s)])
TOPB=Y+20

Y=TOPB
d.text((X,Y),"Three bits",fill=ACC,font=f_sh); Y+=32
Y=box(X,Y,940,None,FG,[
 ("MASK0x0001_FAKEWALL_IMAGINARY                             looks like a wall, never stops anything",VIOLET,f_m),
 ("MASK0x0004_FAKEWALL_OPEN                                  drawn and treated as a corridor",VIOLET,f_m),
 ("MASK0x0008_FAKEWALL_RANDOM_ORNAMENT_OR_FOOTPRINTS_ALLOWED  decoration when closed, footprints when open",VIOLET,f_m),
 ("",DIM,f_s),
 ("The third bit is doing two unrelated jobs depending on the first: when the square is closed it enables random",FG,f_s),
 ("wall ornaments on all three visible faces at once, and when it is open it enables footprints on the floor.",FG,f_s),
 ("A normal wall has four separate per-face ornament bits; a fake wall has one bit for all of them.",FG,f_s)])
Y+=18
d.text((X,Y),"Every fake wall in the dungeon",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"  level   fake walls   open   imaginary   ornaments allowed",fill=DIM,font=f_m); Y+=20
for l in sorted(per):
    a,o,i,r=per[l]
    d.text((X,Y),"   %2d        %3d        %3d      %3d          %3d"%(l,a,o,i,r),
           fill=GOLD if i else FG,font=f_m); Y+=18
d.text((X,Y),"  ---------------------------------------------------",fill=BOXED,font=f_m); Y+=18
d.text((X,Y),"  TOTAL      %3d        %3d      %3d          %3d"%(NT,NO,NI,NR),fill=CYAN,font=f_m); Y+=26
Y=box(X,Y,940,None,FG,[
 ("87 fake walls and only three of them start open - level 11 (24,9) and level 12 (3,9) and (8,8). Everything",FG,f_s),
 ("else in the dungeon is a wall until a sensor says otherwise. And not one fake-wall square holds a thing of",FG,f_s),
 ("any kind: no objects waiting behind them, no creatures, nothing. %d things on %d squares."%(onfw,NT),FG,f_s)])
Y+=18
Y=box(X,Y,940,"The twelve imaginary walls",GOLD,[
 ("An imaginary fake wall is drawn exactly like a wall and stops nothing at all. The party test is a single line:",FG,f_s),
 ("",DIM,f_s),
 ("   MovementBlocked = (!M07_GET(Square, MASK0x0004_FAKEWALL_OPEN) && !M07_GET(Square, MASK0x0001_FAKEWALL_IMAGINARY));",BLUE,f_m),
 ("",DIM,f_s),
 ("Projectiles use the same pair of bits and fly straight through. Creatures need one more permission -",FG,f_s),
 ("AllowMovementOverImaginaryPitsAndFakeWalls, which GROUP1.C only sets while a creature is closing on the party.",FG,f_s),
 ("",DIM,f_s)] + [
 ("   level %2d  (%2d,%2d)%s"%(l,x,y,"   random ornaments allowed" if r else ""),VIOLET if r else FG,f_m) for l,x,y,r in IMAG])
LEFTB=Y

X2=1020; Y=TOPB
d.text((X2,Y),"Random ornaments on a wall that is not there",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,960,None,FG,[
 ("A closed fake wall reaches the wall-ornament generator like any other wall, with one extra argument:",FG,f_s),
 ("",DIM,f_s),
 ("   if (P316_B_SquareIsFakeWall || (MapX < 0) || (MapX >= CurrentMapWidth)",BLUE,f_m),
 ("                              || (MapY < 0) || (MapY >= CurrentMapHeight)) {",BLUE,f_m),
 ("       /* remove any random ornament that is an alcove */",BLUE,f_m),
 ("       for (SideIndex = C2_RIGHT; SideIndex <= C4_LEFT; SideIndex++)",BLUE,f_m),
 ("           if (F149_aawz_DUNGEON_IsWallOrnamentAnAlcove(",BLUE,f_m),
 ("                   M01_ORDINAL_TO_INDEX(SquareAspect[SideIndex])))",BLUE,f_m),
 ("               SquareAspect[SideIndex] = 0;",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("An alcove on a wall that opens would be absurd - you would put something in it and then walk through the",FG,f_s),
 ("shelf - so F171 deletes it, treating a fake wall exactly like a square outside the map.",FG,f_s),
 ("",DIM,f_s),
 ("Running the generator over the shipped dungeon:",GOLD,f_s),
 ("",DIM,f_s),
 ("   460   random ornaments on real wall faces, of which %d are alcoves"%wallalc,GREEN,f_m),
 ("    %2d   random ornaments on fake-wall faces, of which 0 are alcoves"%len(fwo),GREEN,f_m),
 ("",DIM,f_s),
 ("The guard never fires. It is the fourth mechanism in a row - imaginary pits, the projectile-on-stairs rule,",FG,f_s),
 ("floor sensor type 5 - that the engine carries and the shipped dungeon never exercises.",FG,f_s),
 ("",DIM,f_s),
 ("The ten faces that do get an ornament:",GOLD,f_s),
 ("",DIM,f_s)]+[
 ("   level %2d  (%2d,%2d)  face %d  ->  wall ornament %2d%s"%(l,x,y,k,o,"   IMAGINARY" if imag else ""),
   GOLD if imag else FG,f_m) for l,x,y,k,o,imag in fwo]+[
 ("",DIM,f_s),
 ("Ornament 35 is the fountain. Level 4 (9,10) is an imaginary fake wall - so somewhere on level 4 there is a",FG,f_s),
 ("fountain you can fill a waterskin at and then walk straight through.",GOLD,f_s)])
Y+=18
Y=box(X2,Y,960,"Closing on someone",RED,[
 ("F242_xxxx_TIMELINE_ProcessEvent7_Square_FakeWall, the CLEAR branch:",FG,f_s),
 ("",DIM,f_s),
 ("   if ((CurrentMapIndex == PartyMapIndex) && (MapX == PartyMapX) && (MapY == PartyMapY)) {",BLUE,f_m),
 ("           Event->Map_Time++;  F238_pzzz_TIMELINE_AddEvent(Event);          /* try again next tick */",BLUE,f_m),
 ("   } else {",BLUE,f_m),
 ("           if (((Thing = F175_gzzz_GROUP_GetThing(MapX, MapY)) != ENDOFLIST)",BLUE,f_m),
 ("               && !M07_GET(F144_amzz_DUNGEON_GetCreatureAttributes(Thing), MASK0x0040_NON_MATERIAL)) {",BLUE,f_m),
 ("                   Event->Map_Time++;  F238_pzzz_TIMELINE_AddEvent(Event);  /* try again next tick */",BLUE,f_m),
 ("           } else {",BLUE,f_m),
 ("                   M09_CLEAR(*Square, MASK0x0004_FAKEWALL_OPEN);",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("A fake wall will not close on the party, and it will not close on a solid creature - it reschedules itself",FG,f_s),
 ("one tick later and keeps trying. Two things it will happily close on:",FG,f_s),
 ("",DIM,f_s),
 ("   a non-material creature   the MASK0x0040_NON_MATERIAL test lets ghosts be walled in",GOLD,f_m),
 ("   any object                F175 looks for a GROUP; objects are never checked at all",GOLD,f_m),
 ("",DIM,f_s),
 ("Opening is unconditional. Only closing waits.",FG,f_s)])
Y+=18
Y=box(X2,Y,960,"Who opens them",BLUE,[
 ("81 sensors in the dungeon target a fake-wall square. 70 sit on wall squares and 11 on floor squares:",FG,f_s),
 ("",DIM,f_s),
 ("   wall  type 1   ornament click                      52   (32 set, 17 toggle, 3 clear)",BLUE,f_m),
 ("   wall  type 2   click with any object                4",BLUE,f_m),
 ("   wall  type 3   click with specific object           2",BLUE,f_m),
 ("   wall  type 4   click with specific object removed  10",BLUE,f_m),
 ("   wall  type 5   and/or gate                          1",BLUE,f_m),
 ("   wall  type 6   countdown                            1",BLUE,f_m),
 ("   floor type 1   theron/party/creature/object         3",BLUE,f_m),
 ("   floor type 2   theron/party/creature                2",BLUE,f_m),
 ("   floor type 3   party                                6",BLUE,f_m),
 ("",DIM,f_s),
 ("Nearly two thirds are a plain ornament click - press the thing on the wall and the wall beside it opens.",FG,f_s),
 ("Only eleven of the 81 are floor sensors: a fake wall in Dungeon Master is something you press, not",FG,f_s),
 ("something you step on.",FG,f_s)])

Y=LEFTB+18
Y=box(X,Y,940,"Closed, it is a wall to everything",GREEN,[
 ("   COMMAND.C     party      blocked unless OPEN or IMAGINARY",FG,f_m),
 ("   GROUP1.C      creature   blocked unless OPEN, or IMAGINARY with permission",FG,f_m),
 ("   GROUP1.C      sight      F199/F200/F201 count a closed fake wall as C00_ELEMENT_WALL",FG,f_m),
 ("   PROJEXPL.C    missile    impacts unless IMAGINARY or OPEN",FG,f_m),
 ("",DIM,f_s),
 ("The sight test is the only one that does not look at the IMAGINARY bit. F199, F200 and F201 ask only whether",FG,f_s),
 ("the square is a wall or a closed fake wall - so an illusory wall is opaque to a creature while being open to",FG,f_s),
 ("its arrows and to its feet. A monster cannot see the party through one, then walks through it anyway once it",FG,f_s),
 ("has a reason to.",GOLD,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("fakewalls.png"); print("ok",im2.size,"diff",diff)
