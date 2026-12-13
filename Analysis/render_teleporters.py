import sys, os, struct, collections, random
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings as T
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np
random.seed(7)

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=raw(558)

NM=["D3C","D3L","D3R","D2C","D2L","D2R","D1C","D1L","D1R","D0C","D0L","D0R","D3R2","D3L2"]
WALLBOX=[list(G558[4172+8*k:4172+8*k+4]) for k in range(14)]
ASPECT=[dict(zip("nb base tc mask bw h x useless".split(),list(G558[3236+8*k:3236+8*k+8]))) for k in range(12)]

FIELD=grid(73); FLUX=grid(74)
MASKS={i:grid(69+i) for i in range(4)}
FLOOR=grid(75); CEIL=grid(76)

def flip(g):
    return [row[::-1] for row in g]

def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29):  vp[r]=list(CEIL[r])
    for r in range(70):  vp[66+r]=list(FLOOR[r])
    return vp

def draw_field(vp, ai, fieldgfx=None, rndstart=None, rndlast=None):
    a=ASPECT[ai]; x1,x2,y1,y2=WALLBOX[ai]
    src=fieldgfx or FIELD
    buw=((x2-x1)//16)+1; W=buw*16; H=y2-y1+1; count=H*buw
    last=a['base']+(rndlast if rndlast is not None else random.randrange(2))
    first=rndstart if rndstart is not None else random.randrange(32)
    tc=a['tc']; usemask = (a['mask']!=255) and not (tc&0x80)
    tcol=tc&0x7F
    if a['mask']!=255:
        m=MASKS[a['mask']&0x7F]
        if a['mask']&0x80: m=flip(m)
    tmp=[[0]*W for _ in range(H)]
    u=first
    for i in range(count):
        dr=i//buw; dc=(i%buw)*16
        sr=u//2; sc=(u%2)*16
        for k in range(16):
            v=src[sr][sc+k]
            if usemask and m[dr][dc+k]==0: v=tcol
            tmp[dr][dc+k]=v
        u+=1
        if u==last: u=0
    for r in range(H):
        for c in range(x2-x1+1):
            v=tmp[r][a['x']+c]
            if v!=tcol: vp[y1+r][x1+c]=v
    return vp

def toimg(g,scale=1):
    h=len(g); w=len(g[0])
    im=Image.new('RGB',(w,h)); im.putdata([PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

# ---- census -------------------------------------------------------------
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
mi={m['index']:m for m in w0.maps_info()}
per={}; n=op=vis=0
for m in w0.maps_info():
    a=b=c=0
    for x in range(m['w']):
        for y in range(m['h']):
            s=w0.d[m['start']+x*m['h']+y]
            if (s>>5)&7!=5: continue
            a+=1; b+= bool(s&8); c+= bool(s&8 and s&4)
    if a: per[m['level']]=(a,b,c)
    n+=a; op+=b; vis+=c
rows=[]
for m,x,y,sq,cell,tt,ti in w0.things():
    if (sq>>5)&7!=5 or tt!=1: continue
    rows.append((m['level'],x,y,sq,T.teleporter(w0,ti)))
scope=collections.Counter(t['scope'] for _,_,_,_,t in rows)
rotc =collections.Counter(t['rotation'] for _,_,_,_,t in rows)
absc =collections.Counter(t['absoluteRotation'] for _,_,_,_,t in rows)
audc =collections.Counter(t['audible'] for _,_,_,_,t in rows)
selft=[r for r in rows if (r[4]['targetX'],r[4]['targetY'])==(r[1],r[2]) and mi[r[4]['targetMapIndex']]['level']==r[0]]
cross=[(r[0],r[1],r[2],r[3],r[4],mi[r[4]['targetMapIndex']]['level']) for r in rows if mi[r[4]['targetMapIndex']]['level']!=r[0]]

# ---- poster -------------------------------------------------------------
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
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12); f_xs=F(11,mono=True)
im=Image.new('RGB',(3000,3200),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the teleporters",fill=FG,font=f_t)
d.text((40,68),"A 32x32 texture, four trapezoid masks, and a random start offset every frame. 179 squares, and not one of them goes down.",fill=DIM,font=f_s)

def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"The source art",fill=ACC,font=f_sh); Y+=32
S=4
lbl=["73  field","74  fluxcage"]
for k,g in enumerate((FIELD,FLUX)):
    gx=X+k*(32*S+30); im.paste(toimg(g,S),(gx,Y))
    d.rectangle([gx,Y,gx+32*S-1,Y+32*S-1],outline=(100,100,116),width=1)
    d.text((gx,Y+32*S+6),lbl[k],fill=FG,font=f_l)
d.text((X+2*(32*S+30),Y),"32 x 32 pixels = 64 units",fill=FG,font=f_s)
d.text((X+2*(32*S+30),Y+20),"of 16 pixels each.",fill=FG,font=f_s)
d.text((X+2*(32*S+30),Y+46),"field   colours 4, 10, 14",fill=CYAN,font=f_m)
d.text((X+2*(32*S+30),Y+65),"        cyan, flesh, blue",fill=DIM,font=f_m)
d.text((X+2*(32*S+30),Y+88),"flux    colours 7, 10, 11",fill=GREEN,font=f_m)
d.text((X+2*(32*S+30),Y+107),"        l.green, flesh, yellow",fill=DIM,font=f_m)
d.text((X+2*(32*S+30),Y+130),"10 = FLESH is transparent",fill=GOLD,font=f_m)
Y+=32*S+30
MS=1
d.text((X,Y),"The four side-wall masks - graphics 69, 70, 71, 72",fill=DIM,font=f_s); Y+=20
gx=X
for k in range(4):
    g=MASKS[k]; im.paste(toimg(g,MS),(gx,Y))
    d.rectangle([gx,Y,gx+len(g[0])*MS-1,Y+len(g)*MS-1],outline=(100,100,116),width=1)
    d.text((gx,Y+142),"%d  %dx%d"%(69+k,len(g[0]),len(g)),fill=FG,font=f_l)
    gx+=len(g[0])*MS+16
Y+=140+22
Y=box(X,Y,600,"F113 / F133 - how the shimmer is made",CYAN,[
 ("The field is not blitted as a picture. F133 walks the destination box one 16-pixel unit at a",FG,f_s),
 ("time and pulls each unit from the 32x32 field bitmap in sequence, wrapping back to unit 0",FG,f_s),
 ("when it reaches LastUnitIndex. Both ends are randomised on every single draw:",FG,f_s),
 ("",DIM,f_s),
 ("   FirstUnitIndex = M03_RANDOM(32)                 0 .. 31",BLUE,f_m),
 ("   LastUnitIndex  = M05_RANDOM(2) + BaseStartUnit  base or base+1",BLUE,f_m),
 ("",DIM,f_s),
 ("so the texture is re-phased every frame, and the wrap point moves too. That is the whole",FG,f_s),
 ("animation - one static bitmap, two random numbers, no frame counter and no timer.",FG,f_s),
 ("",DIM,f_s),
 ("Where the mask bit is 1 the field pixel survives; where it is 0 the pixel is forced to the",FG,f_s),
 ("transparent colour, which the final blit then skips. The masks are the perspective trapezoids",FG,f_s),
 ("of the side walls, and the left-hand views reuse the right-hand mask with the flip bit set.",FG,f_s)])
LEFT_BOTTOM=Y

# --- rendered viewports ---
X2=640; Y=118
d.text((X2,Y),"What it looks like, at the engine's own coordinates",fill=ACC,font=f_sh); Y+=32
VS=2
def shot(ai_list,label,gx,gy,seedstart=None):
    vp=background()
    for ai in ai_list: draw_field(vp,ai,rndstart=seedstart)
    im.paste(toimg(vp,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=FG,font=f_l)
for k,(al,lab) in enumerate((([0],"D3C - three squares ahead"),([3],"D2C - two ahead"),([6],"D1C - one ahead"),
                             ([9],"D0C - standing on it: the whole viewport"),
                             ([7,8],"D1L + D1R - masked to the side walls"),
                             ([10,11],"D0L + D0R - the 32-pixel edge strips"))):
    gx=X2+(k%3)*(224*VS+26); gy=Y+(k//3)*(136*VS+34)
    shot(al,lab,gx,gy)
Y+=2*(136*VS+34)+8
d.text((X2,Y),"Three consecutive draws of the same D1C field - only the two random numbers change:",fill=DIM,font=f_s); Y+=22
for k in range(3):
    gx=X2+k*(224*VS+26)
    shot([6],"FirstUnitIndex = %d"%[3,17,29][k],gx,Y,seedstart=[3,17,29][k])
Y+=136*VS+34+8

# --- field aspect table ---
d.text((X2,Y),"G188_as_Graphic558_FieldAspects[12]   -   graphic 558, offset 3236",fill=ACC,font=f_sh); Y+=32
hdr="  view   gfx  base  transp   mask        byteW  height   X    wall box"
d.text((X2,Y),hdr,fill=DIM,font=f_m); Y+=20
for k in range(12):
    a=ASPECT[k]; b=WALLBOX[k]
    mk = "none" if a['mask']==255 else ("%d %s"%(69+(a['mask']&0x7F),"flipped" if a['mask']&0x80 else ""))
    tc = "%d%s"%(a['tc']&0x7F," (no mask)" if a['tc']&0x80 else "")
    col = GOLD if a['mask']==255 else FG
    d.text((X2,Y),"  %-5s  %2d   %3d   %-11s %-12s %3d    %3d   %3d   x %3d-%3d y %3d-%3d"%(
        NM[k],73+a['nb'],a['base'],tc,mk,a['bw'],a['h'],a['x'],b[0],b[1],b[2],b[3]),fill=col,font=f_m); Y+=18
Y+=8
Y=box(X2,Y,1180,None,FG,[
 ("The four centre views carry no mask at all: their box is the whole square and the field simply fills it, with colour 10 in",FG,f_s),
 ("the bitmap itself doing the cutting out. Bit 7 of TransparentColor is the 'no mask' flag; F133 strips it before passing the",FG,f_s),
 ("colour on to the blit. D0C's box is the entire 224x136 viewport - stand on an open, visible teleporter and the whole world",FG,f_s),
 ("shimmers. The Fluxcage spell reuses this same table, copying an aspect and incrementing NativeBitmapRelativeIndex by one",FG,f_s),
 ("so that graphic 74 is drawn instead of 73.",FG,f_s)])
RIGHT_TOP_BOTTOM=Y


# ================= part 2 =================
Y=LEFT_BOTTOM+20
Y=box(X,Y,600,"TELEPORTER  -  6 bytes, one per square",VIOLET,[
 ("typedef struct {",VIOLET,f_m),
 ("    THING Next;",VIOLET,f_m),
 ("    struct {",VIOLET,f_m),
 ("        unsigned int TargetMapX       :5;",VIOLET,f_m),
 ("        unsigned int TargetMapY       :5;",VIOLET,f_m),
 ("        unsigned int Rotation         :2;",VIOLET,f_m),
 ("        unsigned int AbsoluteRotation :1;",VIOLET,f_m),
 ("        unsigned int Scope            :2;",VIOLET,f_m),
 ("        unsigned int Audible          :1;",VIOLET,f_m),
 ("    } A;",VIOLET,f_m),
 ("    struct {",VIOLET,f_m),
 ("        unsigned int Unreferenced     :8;",VIOLET,f_m),
 ("        unsigned int TargetMapIndex   :8;",VIOLET,f_m),
 ("    } B;",VIOLET,f_m),
 ("} TELEPORTER;",VIOLET,f_m),
 ("",DIM,f_s),
 ("179 teleporter squares in the dungeon, and exactly 179 TELEPORTER things - never a square",FG,f_s),
 ("without one, never a spare. Scope: 0 objects, 1 groups, 2 objects + party, 3 all three. The",FG,f_s),
 ("whole destination - map, x, y and facing - fits in four bytes.",FG,f_s)])
Y+=18
d.text((X,Y),"Every teleporter square, by level",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"  level   squares   open   open + visible",fill=DIM,font=f_m); Y+=20
for lvl in sorted(per):
    a,b,c=per[lvl]
    d.text((X,Y),"   %2d        %3d     %3d        %3d"%(lvl,a,b,c),
           fill=DIM if c==0 else (GOLD if c>=10 else FG),font=f_m); Y+=18
d.text((X,Y),"  ---------------------------------------",fill=BOXED,font=f_m); Y+=18
d.text((X,Y),"  TOTAL      %3d     %3d        %3d"%(n,op,vis),fill=CYAN,font=f_m); Y+=26
Y=box(X,Y,600,None,FG,[
 ("DUNGEON.C:1161 -  SquareAspect[C2_TELEPORTER_VISIBLE] = OPEN && VISIBLE",BLUE,f_m),
 ("",DIM,f_s),
 ("A closed teleporter never shimmers, whatever its visible bit says, and it never teleports either -",FG,f_s),
 ("F267 breaks out of the move chain the moment it finds the OPEN bit clear. So of the 115 open",FG,f_s),
 ("teleporters in the game, 58 give the player no warning at all.",FG,f_s)])
Y+=18
Y=box(X,Y,600,"Three bugs",RED,[
 ("BUG0_22   F249, when a teleporter or pit opens",RED,f_m),
 ("          Opening a teleporter that targets itself while two or more things stand on it puts the",FG,f_s),
 ("          engine into an infinite loop - a hard hang. The same happens on a pit with two levitating",FG,f_s),
 ("          things. The dungeon has exactly one closed self-targeting teleporter: level 0, (9,1).",FG,f_s),
 ("",DIM,f_s),
 ("BUG0_01   F113 call sites at D2C, D1L, D1R and D1C",RED,f_m),
 ("          Called with three arguments instead of two. Harmless - the extra one is ignored - but it",FG,f_s),
 ("          is there in four of the twelve call sites and absent in the other eight.",FG,f_s),
 ("",DIM,f_s),
 ("BUG0_00   FIELD_ASPECT.Useless",RED,f_m),
 ("          The eighth byte of every field aspect is read and never used. All twelve hold 0x40.",FG,f_s)])

# ---- right column part 2 ----
Y=RIGHT_TOP_BOTTOM+20
d.text((X2,Y),"Going through one",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,1180,None,FG,[
 ("F267_dzzz_MOVE_GetMoveResult walks a chain of destinations with a hard cap:",FG,f_s),
 ("",DIM,f_s),
 ("   L0728_i_ChainedMoveCount = 1000;  /* No more than 1000 chained moves at once */",BLUE,f_m),
 ("",DIM,f_s),
 ("Each turn of the loop looks at the destination square. If it is a teleporter and the OPEN bit is set and the scope admits",FG,f_s),
 ("whatever is moving, the destination becomes the teleporter's target and the loop goes round again - which is how a chain of",FG,f_s),
 ("teleporters and pits resolves in a single move, and why the cap exists at all. The loop also stops immediately when the",FG,f_s),
 ("teleporter's target is the teleporter's own square.",FG,f_s),
 ("",DIM,f_s),
 ("Rotation is applied on the way through, and what it turns depends on what is travelling:",FG,f_s),
 ("",DIM,f_s),
 ("   the party      F284_CHAMPION_SetPartyDirection - absolute sets the facing, relative adds to it",BLUE,f_m),
 ("   an object      its cell within the square is rotated (relative only)",BLUE,f_m),
 ("   a projectile   F263 rotates both the flight direction and the cell",BLUE,f_m),
 ("   a group        F262 rotates every creature's direction and cell, one at a time",BLUE,f_m),
 ("",DIM,f_s),
 ("If Audible is set the party hears C17_SOUND_BUZZ, played immediately for the party and only if prioritised for a creature.",FG,f_s),
 ("79 of the 179 teleporters are audible. A wary creature (wariness >= 10) refuses to step onto an open teleporter whose target",FG,f_s),
 ("map would not accept its own type - the one place in the engine where a monster reads a teleporter before using it.",FG,f_s)])
Y+=18
d.text((X2,Y),"What the designers actually built with them",fill=ACC,font=f_sh); Y+=32
CW=560
yA=Y
d.text((X2,Y),"Scope",fill=FG,font=f_h); Y+=26
for k,lab in ((3,"objects + groups + party"),(1,"groups only"),(0,"objects only"),(2,"objects + party")):
    d.text((X2,Y),"  %3d   %s"%(scope.get(k,0),lab),fill=GOLD if k==1 else FG,font=f_m); Y+=18
Y+=10
d.text((X2,Y),"Rotation",fill=FG,font=f_h); Y+=26
for k,lab in ((0,"none"),(1,"quarter turn right"),(2,"half turn"),(3,"quarter turn left")):
    d.text((X2,Y),"  %3d   %s"%(rotc.get(k,0),lab),fill=FG,font=f_m); Y+=18
d.text((X2,Y),"   13   absolute rather than relative",fill=FG,font=f_m); Y+=18
d.text((X2,Y),"   79   audible",fill=FG,font=f_m); Y+=18
yA_end=Y
Y=yA
X3=X2+CW+40
d.text((X3,Y),"30 creature fences",fill=GOLD,font=f_h); Y+=26
for t in ["Thirty teleporters have scope 'groups only', and 29 of",
          "the 30 are invisible. 28 of them target a square exactly",
          "one step away. They are not transport - they are a wall",
          "that only monsters can see, shoving a creature back the",
          "instant it steps across a line the party can walk over",
          "freely."]:
    d.text((X3,Y),t,fill=FG,font=f_s); Y+=18
Y+=10
d.text((X3,Y),"22 spinners",fill=GOLD,font=f_h); Y+=26
for t in ["Twenty-two teleporters name their own square as the",
          "target. F267 applies the rotation and then breaks out of",
          "the chain, so nothing moves and everything turns. Level 7",
          "has 13 of them, all visible, 11 turning a quarter to the",
          "left - the floor that spins you around until you lose the",
          "map you were drawing."]:
    d.text((X3,Y),t,fill=FG,font=f_s); Y+=18
Y=max(Y,yA_end)+22
d.text((X2,Y),"16 teleporters cross a level boundary - and every one of them goes up",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"  from                     to            scope                       ",fill=DIM,font=f_m); Y+=20
for lvl,x,y2,sq,t,tl in sorted(cross,key=lambda r:(r[0],r[1],r[2])):
    d.text((X2,Y),"  level %2d (%2d,%2d) %-9s ->  level %2d (%2d,%2d)   %-26s %s"%(
        lvl,x,y2,"open" if sq&8 else "CLOSED",tl,t['targetX'],t['targetY'],
        T.TELE_SCOPE[t['scope']],"audible" if t['audible'] else ""),
        fill=RED if not (sq&8) else FG,font=f_m); Y+=18
Y+=10
Y=box(X2,Y,1180,None,FG,[
 ("Nine of the fourteen levels have a teleporter out of them, and all nine point at a lower level number - one step nearer the",FG,f_s),
 ("surface in every case but level 9, which skips back two to level 7. Not a single teleporter in Dungeon Master carries you",FG,f_s),
 ("deeper. Every metre of descent is walked: down the stairs, or down a pit. The teleporters are the way back.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("teleporters.png"); print("ok",im2.size)
import pickle
pickle.dump(dict(per=per,n=n,op=op,vis=vis,scope=dict(scope),rotc=dict(rotc),absc=dict(absc),audc=dict(audc),
                 selft=[(r[0],r[1],r[2],r[3],r[4]) for r in selft],
                 cross=[(r[0],r[1],r[2],r[3],r[4],mi[r[4]['targetMapIndex']]['level']) for r in cross]),
            open("_tele_census.pkl","wb"))
print("census total",n,op,vis,"scope",dict(scope),"self",len(selft),"cross",len(cross))
