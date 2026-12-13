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
FR=["FloorPit_D3L","FloorPit_D3C","FloorPit_D3R","FloorPit_D2L","FloorPit_D2C","FloorPit_D2R",
    "FloorPit_D1L","FloorPit_D1C","FloorPit_D1R","FloorPit_D0L","FloorPit_D0C","FloorPit_D0R",
    "CeilingPit_D2L","CeilingPit_D2C","CeilingPit_D2R","CeilingPit_D1L","CeilingPit_D1C","CeilingPit_D1R",
    "CeilingPit_D0L","CeilingPit_D0C","CeilingPit_D0R"]
FRAME={FR[k]:list(G558[4452-8*k:4452-8*k+8]) for k in range(21)}   # G140..G160, reverse layout
FLOOR=grid(75); CEIL=grid(76)
def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29): vp[r]=list(CEIL[r])
    for r in range(70): vp[66+r]=list(FLOOR[r])
    return vp
def blit(vp,g,fr,fliph=False):
    x1,x2,y1,y2,bw,h,sx,sy=fr
    if bw==0: return
    src=[row[::-1] for row in g] if fliph else g
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            v=src[sy+r][sx+c]
            if v!=10: vp[y1+r][x1+c]=v
def toimg(g,scale=1):
    h=len(g); w=len(g[0]); im=Image.new('RGB',(w,h))
    im.putdata([PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

GF={49:grid(49),50:grid(50),51:grid(51),52:grid(52),53:grid(53),54:grid(54),55:grid(55),56:grid(56),
    57:grid(57),58:grid(58),59:grid(59),60:grid(60),61:grid(61),62:grid(62),
    63:grid(63),64:grid(64),65:grid(65),66:grid(66),67:grid(67),68:grid(68)}

def view_centre(invisible=False):
    vp=background()
    if not invisible: blit(vp,GF[50],FRAME["FloorPit_D3C"])
    blit(vp,GF[58 if invisible else 52],FRAME["FloorPit_D2C"])
    blit(vp,GF[60 if invisible else 54],FRAME["FloorPit_D1C"])
    blit(vp,GF[62 if invisible else 56],FRAME["FloorPit_D0C"])
    return vp
def view_sides(invisible=False):
    vp=background()
    if not invisible:
        blit(vp,GF[49],FRAME["FloorPit_D3L"]); blit(vp,GF[49],FRAME["FloorPit_D3R"],True)
    blit(vp,GF[57 if invisible else 51],FRAME["FloorPit_D2L"]); blit(vp,GF[57 if invisible else 51],FRAME["FloorPit_D2R"],True)
    blit(vp,GF[59 if invisible else 53],FRAME["FloorPit_D1L"]); blit(vp,GF[59 if invisible else 53],FRAME["FloorPit_D1R"],True)
    blit(vp,GF[61 if invisible else 55],FRAME["FloorPit_D0L"]); blit(vp,GF[61 if invisible else 55],FRAME["FloorPit_D0R"],True)
    return vp
def view_ceiling():
    vp=background()
    blit(vp,GF[64],FRAME["CeilingPit_D2C"]); blit(vp,GF[66],FRAME["CeilingPit_D1C"]); blit(vp,GF[68],FRAME["CeilingPit_D0C"])
    blit(vp,GF[63],FRAME["CeilingPit_D2L"]); blit(vp,GF[63],FRAME["CeilingPit_D2R"],True)
    blit(vp,GF[65],FRAME["CeilingPit_D1L"]); blit(vp,GF[65],FRAME["CeilingPit_D1R"],True)
    blit(vp,GF[67],FRAME["CeilingPit_D0L"]); blit(vp,GF[67],FRAME["CeilingPit_D0R"],True)
    return vp
def view_both():
    vp=view_centre()
    blit(vp,GF[64],FRAME["CeilingPit_D2C"]); blit(vp,GF[66],FRAME["CeilingPit_D1C"]); blit(vp,GF[68],FRAME["CeilingPit_D0C"])
    return vp

# ---- census ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
MAPS=[dict(m,ox=w0.maps[m['index']][6],oy=w0.maps[m['index']][7]) for m in w0.maps_info()]
bylvl=collections.defaultdict(list)
for m in MAPS: bylvl[m['level']].append(m)
def sq_global(level,gx,gy):
    for m in bylvl.get(level,[]):
        if m['ox']<=gx<=m['ox']+m['w']-1 and m['oy']<=gy<=m['oy']+m['h']-1:
            return w0.d[m['start']+(gx-m['ox'])*m['h']+(gy-m['oy'])]
    return None
per={}; pits=[]
for m in MAPS:
    a=o=iv=imag=0
    for x in range(m['w']):
        for y in range(m['h']):
            s=w0.d[m['start']+x*m['h']+y]
            if (s>>5)&7!=2: continue
            a+=1; o+=bool(s&8); iv+=bool(s&4); imag+=bool(s&1); pits.append((m,x,y,s))
    if a: per[m['level']]=(a,o,iv,imag)
NP=len(pits); NO=sum(1 for p in pits if p[3]&8); NI=sum(1 for p in pits if p[3]&4); NM=sum(1 for p in pits if p[3]&1)
und=collections.Counter()
for m,x,y,s in pits:
    if not s&8: continue
    b=sq_global(m['level']+1,m['ox']+x,m['oy']+y)
    und[T.SQ[(b>>5)&7] if b is not None else "no map below"]+=1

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
d.text((40,26),"Dungeon Master - the pits",fill=FG,font=f_t)
d.text((40,68),"Eight bitmaps for the hole, six more for the one you are not supposed to see, six for the hole in your ceiling. 67 squares, 31 of them open.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"What the party sees",fill=ACC,font=f_sh); Y+=32
VS=2
def shot(vp,label,gx,gy):
    im.paste(toimg(vp,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=FG,font=f_l)
def shot_marked(vp,base,label,gx,gy,marker=(255,60,60)):
    img=toimg(vp,VS).convert("RGB"); px=img.load()
    for r in range(136):
        for c in range(224):
            if vp[r][c]!=base[r][c]:
                for a in range(VS):
                    for b in range(VS): px[c*VS+b,r*VS+a]=marker
    im.paste(img,(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=FG,font=f_l)
BASE=background()
shot(view_centre(),      "open pits straight ahead at D3C, D2C, D1C and D0C",              X,Y)
shot(view_centre(True),  "the same four squares with the INVISIBLE bit set",               X+(224*VS+26),Y)
shot_marked(view_centre(True),BASE,"every pixel the invisible pits actually draw - 275 of 30464",X+2*(224*VS+26),Y)
Y+=136*VS+34
shot(view_sides(),       "open pits in the side lanes - D3L/R, D2L/R, D1L/R, D0L/R",       X,Y)
shot(view_ceiling(),     "holes in the CEILING: open pits on the level above",             X+(224*VS+26),Y)
shot(view_both(),        "both at once - a shaft you can see up and down",                 X+2*(224*VS+26),Y)
Y+=136*VS+34+10
Y=box(X,Y,3*(224*VS+26)-26,None,FG,[
 ("Every one of these is a straight F132 blit with colour 10 (FLESH) as the transparency - no mask, no scaling, no shading. There are only",FG,f_s),
 ("eight floor-pit bitmaps for twelve view positions: D3L, D3C, D2L, D2C, D1L, D1C, D0L, D0C. Each right-hand view reuses its left-hand",FG,f_s),
 ("bitmap through F105, which copies it into the scratch buffer and calls F130_xxxx_VIDEO_FlipHorizontal first.",FG,f_s),
 ("",DIM,f_s),
 ("An invisible pit is not merely subtle, it is 275 pixels of dark grey - graphics 57 to 62 are drawn in colours 1 and 12 only, and at",FG,f_s),
 ("D3 nothing is drawn at all. The middle picture above is what the player sees; the right-hand one marks in red exactly which pixels",FG,f_s),
 ("changed. Four squares out of 67 in the whole game are built this way.",FG,f_s)])
Y+=20

# frames table
COL2_TOP=Y
d.text((X,Y),"The 21 frames  -  G140..G160, graphic 558, offsets 4452 down to 4292",fill=ACC,font=f_sh); Y+=32
GN={"FloorPit_D3L":"49","FloorPit_D3C":"50","FloorPit_D3R":"49 flipped","FloorPit_D2L":"51 / 57","FloorPit_D2C":"52 / 58",
"FloorPit_D2R":"51 / 57 flip","FloorPit_D1L":"53 / 59","FloorPit_D1C":"54 / 60","FloorPit_D1R":"53 / 59 flip",
"FloorPit_D0L":"55 / 61","FloorPit_D0C":"56 / 62","FloorPit_D0R":"55 / 61 flip",
"CeilingPit_D2L":"63","CeilingPit_D2C":"64","CeilingPit_D2R":"63 flipped","CeilingPit_D1L":"65","CeilingPit_D1C":"66",
"CeilingPit_D1R":"65 flipped","CeilingPit_D0L":"67","CeilingPit_D0C":"68","CeilingPit_D0R":"67 flipped"}
d.text((X,Y),"  global  frame              graphic        size        viewport box",fill=DIM,font=f_m); Y+=20
for k,nm in enumerate(FR):
    x1,x2,y1,y2,bw,h,sx,sy=FRAME[nm]
    col = VIOLET if nm.startswith("Ceiling") else (GOLD if nm.endswith("C") else FG)
    d.text((X,Y),"  G%-3d    %-18s %-13s %3d x %-3d   x %3d-%3d  y %3d-%3d"%(140+k,nm,GN[nm],bw*2,h,x1,x2,y1,y2),fill=col,font=f_m); Y+=18
Y+=10
Y=box(X,Y,900,None,FG,[
 ("Note what is missing: there is no invisible-pit bitmap for D3, and no ceiling-pit bitmap for D3 either. A pit",FG,f_s),
 ("three squares away with its INVISIBLE bit set draws nothing at all, and no pit ever puts a hole in the ceiling",FG,f_s),
 ("of the square three ahead.",FG,f_s),
 ("",DIM,f_s),
 ("F112_xxxx_DUNGEONVIEW_DrawCeilingPit tests the square directly above for C02_ELEMENT_PIT and MASK0x0008_PIT_OPEN",BLUE,f_m),
 ("and nothing else. It never looks at the INVISIBLE bit - so an invisible pit that is open still shows its hole",FG,f_s),
 ("in the ceiling of the level below. You cannot see the trap from above; you can see it from underneath.",FG,f_s)])
Y+=18
Y=box(X,Y,900,"Three flags in one square byte",VIOLET,[
 ("MASK0x0001_PIT_IMAGINARY   looks like a pit, is not one - nothing ever falls",VIOLET,f_m),
 ("MASK0x0004_PIT_INVISIBLE   drawn with the faint bitmaps 57-62, or not at all at D3",VIOLET,f_m),
 ("MASK0x0008_PIT_OPEN        the only bit that makes anything fall",VIOLET,f_m),
 ("",DIM,f_s),
 ("Dungeon Master contains 67 pit squares and not one of them is imaginary. The whole imaginary-pit branch -",FG,f_s),
 ("in the draw code, in F267's fall test, and in the creature movement test - is dead code in this dungeon.",FG,f_s),
 ("There are exactly four invisible pits, all on level 11, at (10,26) through (10,29), and all four are closed",FG,f_s),
 ("in the shipped dungeon. A single party sensor at (12,25) toggles all four at once - step on that square and",FG,f_s),
 ("the corridor you were about to walk down opens up. Those four squares are the only reason graphics 57 to 62",FG,f_s),
 ("exist in the file at all.",FG,f_s)])
LEFTB=Y

# ------------- right column -------------
X2=980; Y=COL2_TOP
d.text((X2,Y),"Every pit in the dungeon",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"  level   pits   open   invisible   imaginary",fill=DIM,font=f_m); Y+=20
for lvl in sorted(per):
    a,o,iv,imag=per[lvl]
    d.text((X2,Y),"   %2d      %3d    %3d       %3d         %3d"%(lvl,a,o,iv,imag),
           fill=GOLD if a>=10 else (CYAN if iv else FG),font=f_m); Y+=18
d.text((X2,Y),"  ------------------------------------------",fill=BOXED,font=f_m); Y+=18
d.text((X2,Y),"  TOTAL    %3d    %3d       %3d         %3d"%(NP,NO,NI,NM),fill=CYAN,font=f_m); Y+=26
d.text((X2,Y),"What is directly below each of the 31 open pits:",fill=DIM,font=f_s); Y+=20
for k,v in sorted(und.items(),key=lambda kv:-kv[1]):
    d.text((X2,Y),"   %2d   %s"%(v,k),fill=GOLD if k!="corridor" else FG,font=f_m); Y+=18
Y+=8
Y=box(X2,Y,880,None,FG,[
 ("Not one open pit drops the party into a wall. Twenty-eight land on plain corridor, two land on an open",FG,f_s),
 ("teleporter - fall and teleport resolved inside the same move - and one lands on another open pit, so the",FG,f_s),
 ("party falls two levels in a single step. That is what F267's chained-move loop is for.",FG,f_s)])
Y+=18
Y=box(X2,Y,880,"Falling",RED,[
 ("F267 checks four things before anything drops:",FG,f_s),
 ("",DIM,f_s),
 ("   square type == C02_ELEMENT_PIT",BLUE,f_m),
 ("   && !ThingLevitates",BLUE,f_m),
 ("   && MASK0x0008_PIT_OPEN",BLUE,f_m),
 ("   && !MASK0x0001_PIT_IMAGINARY",BLUE,f_m),
 ("",DIM,f_s),
 ("Then GetLocationAfterLevelChange(+1) picks the map below and the loop goes round again, so a pit over a pit",FG,f_s),
 ("over a teleporter all resolves at once.",FG,f_s),
 ("",DIM,f_s),
 ("Landing without a rope:",GOLD,f_s),
 ("   F324_aezz_CHAMPION_DamageAll_GetDamagedChampionCount(20,",BLUE,f_m),
 ("            MASK0x0010_LEGS | MASK0x0020_FEET, C2_ATTACK_SELF)",BLUE,f_m),
 ("F324 turns the 20 into 17 + RANDOM(6), so every champion takes an attack of 17 to 22 against legs and feet -",FG,f_s),
 ("armour on those two slots is the only thing that reduces it. If anyone was hurt, C06_SOUND_SCREAM plays.",FG,f_s),
 ("",DIM,f_s),
 ("Landing on a rope (ACTION_CLIMB_DOWN):",GOLD,f_s),
 ("   F325_bzzz_CHAMPION_DecrementStamina(i, ((Load * 25) / GetMaximumLoad(champion)) + 1)",BLUE,f_m),
 ("No damage at all - only stamina, and only in proportion to how heavily that champion is loaded. A champion",FG,f_s),
 ("carrying nothing loses 1 point.",FG,f_s),
 ("",DIM,f_s),
 ("Creatures fall too, and take the same base 20 through F191_aayz_GROUP_GetDamageAllCreaturesOutcome. A group",FG,f_s),
 ("wiped out by the fall drops its possessions on the square below.",FG,f_s)])
Y+=18
Y=box(X2,Y,880,"An open pit is also a creature barrier",GREEN,[
 ("GROUP1.C, the movement test:",FG,f_s),
 ("",DIM,f_s),
 ("   (SquareType != C02_ELEMENT_PIT)",BLUE,f_m),
 ("   || (IMAGINARY && AllowMovementOverImaginaryPitsAndFakeWalls)",BLUE,f_m),
 ("   || !PIT_OPEN",BLUE,f_m),
 ("   || MASK0x0020_LEVITATION",BLUE,f_m),
 ("",DIM,f_s),
 ("A creature refuses to step onto an open pit unless it levitates. Open a pit in a corridor and you have built",FG,f_s),
 ("a wall that only flying monsters can cross - and a hole the party can jump down to escape through.",FG,f_s)])
Y+=18
Y=box(X2,Y,880,"The pit field on level 4",GOLD,[
 ("        x 13 14 15 16 17",DIM,f_m),
 ("   y  5   p  p  p  p  p        25 pit squares in a 5 x 5 block,",GOLD,f_m),
 ("   y  6   p  p  p  p  p        every one of them closed in the",GOLD,f_m),
 ("   y  7   p  p  p  p  p        shipped dungeon.",GOLD,f_m),
 ("   y  8   p  p  p  p  p",GOLD,f_m),
 ("   y  9   p  p  p  p  p",GOLD,f_m),
 ("",DIM,f_s),
 ("47 sensors on level 4 target a pit square, and 40 of them stand on the pit squares themselves: 19 set, 11",FG,f_s),
 ("clear, 17 toggle - 46 of the 47 triggered by the party alone. Walking across the block rewrites it underneath",FG,f_s),
 ("you. It is 26 of the dungeon's 67 pits in one room.",FG,f_s)])

Y=LEFTB+18
Y=box(X,Y,900,"Five bugs the pits carry",RED,[
 ("BUG0_64   Floor ornaments are drawn over open pits - the draw code falls straight through from the pit case",FG,f_s),
 ("          into the corridor case and calls DrawFloorOrnament with no test.",FG,f_s),
 ("BUG0_27   In DM 1.0 to 1.1, if a pit opens under a sleeping party the dungeon view is drawn during the fall,",FG,f_s),
 ("          without floor or ceiling, even though the party is asleep and should see nothing. Fixed in 1.2.",FG,f_s),
 ("BUG0_28   Falling through several pits redraws the view for each map traversed, but with the graphics loaded",FG,f_s),
 ("          for the map you started on - creature and ornament bitmaps are simply wrong on the way down.",FG,f_s),
 ("BUG0_56   You can climb down a pit with the rope even when a group is levitating over it. Fixed in the",FG,f_s),
 ("          French 1.3b and in Chaos Strikes Back, which also checks the square for a group.",FG,f_s),
 ("BUG0_22   Opening a pit with two levitating things on it - two projectiles, or a group and a projectile -",FG,f_s),
 ("          hangs the engine in F249's thing-moving loop, exactly as a self-targeting teleporter does.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("pits.png"); print("ok",im2.size)
