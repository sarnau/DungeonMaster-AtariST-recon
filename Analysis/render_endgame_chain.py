import os, math
from PIL import Image, ImageDraw, ImageFont
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240)
f_t=F(32,True); f_h=F(19,True); f_st=F(22,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(2160,1360),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the endgame chain, sensor by sensor",fill=FG,font=f_t)
d.text((40,68),"Read out of the v1.2 English dungeon and the ReDMCSB engine source. There is no 'end game' sensor in Dungeon Master - sensor type 18 exists only in "
               "Chaos Strikes Back. The win is decided in code, by F225_GROUP_FuseAction.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=48+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    d.text((x+16,y+12),title,fill=tcol,font=f_h)
    yy=y+44
    for t,c,f in lines:
        d.text((x+16,yy),t,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
def arrow(x1,y1,x2,y2,col=BLUE,label=None,anchor='l'):
    d.line([x1,y1,x2,y2],fill=col,width=3)
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    d.polygon([(x2,y2),(x2-ux*14-uy*8,y2-uy*14+ux*8),(x2-ux*14+uy*8,y2-uy*14-ux*8)],fill=col)
    if label:
        tw=d.textlength(label,font=f_l)
        mx,my=(x1+x2)/2,(y1+y2)/2
        d.text((mx-tw/2 if anchor=='c' else mx+10, my-8),label,fill=col,font=f_l)
W=660
X1,X2,X3=40,760,1480
# ---- column 1 ----
y=126
d.text((X1,y),"1.  Take the staff",fill=VIOLET,font=f_st); y+=36
y=box(X1,y,W,"Level 6 (14,16) - the Tomb of the Firestaff",ACC,[
 ("One wall face, cell 0, holding THE FIRESTAFF",FG,f_s),
 ("(weapon type 7, icon 27) and five sensors:",FG,f_s),
 ("",DIM,f_s),
 ("  5 x  type 2  click with any object,  data 27",BLUE,f_m),
 ("        -> (13,15) door       -> (15,15) door",FG,f_m),
 ("        -> (14,17) fake wall",FG,f_m),
 ("        -> (12,17) teleporter -> (16,17) teleporter",FG,f_m),
 ("",DIM,f_s),
 ("A Stone Golem stands on each of those two teleporters.",RED,f_s),
 ("Taking the staff seals the tomb and brings them in.",RED,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
d.text((X1,y),"2.  Trade it",fill=VIOLET,font=f_st); y+=36
y=box(X1,y,W,"Level 13 (24,3) cell 2 - the dragon's lair",ACC,[
 ("Three sensors in one chain, with the empowered staff",FG,f_s),
 ("(weapon 45, icon 28) resting on the square:",FG,f_s),
 ("",DIM,f_s),
 ("  type 0   disabled                     ornament 8",DIM,f_m),
 ("  type 16  OBJECT EXCHANGER   data 27   ornament 9",GOLD,f_m),
 ("  type 17  click w/ obj removed,        ornament 10",DIM,f_m),
 ("           remove sensor",DIM,f_m),
 ("",DIM,f_s),
 ("SENSOR.C:320 - if the leader's hand object has icon 27",FG,f_s),
 ("and something is on the square, the two are swapped.",FG,f_s),
 ("The only object exchanger in the whole dungeon.",GOLD,f_s),
 ("",DIM,f_s),
 ("Guarded by 1 Red Dragon, 2700 health.",RED,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"Level 13 (24,7) - the way home opens",ACC,[
 ("  type 8  party possession  data 28  once",BLUE,f_m),
 ("      -> SET (23,1)",FG,f_m),
 ("",DIM,f_s),
 ("Icon 28 is the empowered Firestaff. Carrying it opens the",FG,f_s),
 ("closed teleporter at (23,1), which goes to map 12 (5,9),",FG,f_s),
 ("scope objects + groups + party.",FG,f_s)])
Y1END=y
# ---- column 2 ----
y=126
d.text((X2,y),"3.  Cage him",fill=VIOLET,font=f_st); y+=36
y=box(X2,y,W,"Level 12 (15,0) - Lord Chaos, 10 000 health",ACC,[
 ("The empowered staff carries action set 1:",FG,f_s),
 ("",DIM,f_s),
 ("      INVOKE        FUSE        FLUXCAGE",GOLD,f_m),
 ("",DIM,f_s),
 ("The plain staff has action set 11 - PARRY, BRANDISH,",DIM,f_s),
 ("FIRESHIELD - and cannot do this.",DIM,f_s),
 ("",DIM,f_s),
 ("Cast FLUXCAGE on all four squares orthogonally around",FG,f_s),
 ("him, then face him and use FUSE.",FG,f_s),
 ("",DIM,f_s),
 ("Level 12 is the only level where Lord Chaos, Lord Order",RED,f_s),
 ("and the Grey Lord are permitted creatures.",RED,f_s)])
arrow(X2+W/2,y+6,X2+W/2,y+40); y+=46
d.text((X2,y),"4.  The win, in code",fill=VIOLET,font=f_st); y+=36
y=box(X2,y,W,"F225_GROUP_FuseAction   (GROUP2.C)",GREEN,[
 ("  EXPLOSION_Create(HARM_NON_MATERIAL, 255, front)",FG,f_m),
 ("  if LordChaosOnSquare(front):",FG,f_m),
 ("      count Fluxcages on the 4 neighbours",FG,f_m),
 ("      while count < 4:",FG,f_m),
 ("          pick a free neighbour and MOVE HIM THERE",RED,f_m),
 ("          (corridor, teleporter, pit or door)",RED,f_m),
 ("          return                <- he escapes",RED,f_m),
 ("      F446_STARTEND_FuseSequence()",GREEN,f_m),
 ("",DIM,f_s),
 ("F446 then, in order:",FG,f_s),
 ("  G302_B_GameWon = TRUE",GREEN,f_m),
 ("  MagicalLightAmount = 200",FG,f_m),
 ("  Fire / Spell / Shield defense = 100",FG,f_m),
 ("  Lord Chaos health forced to 10000, centred on his",FG,f_m),
 ("  square and turned to face the party",FG,f_m),
 ("  the fuse animation runs",FG,f_m),
 ("",DIM,f_s),
 ("BUG0_17: FUSE while facing a wall on the map boundary",RED,f_s),
 ("writes the explosion out of bounds and crashes. The 1.3",RED,f_s),
 ("French build added the bounds check (CHANGE5_02_FIX).",RED,f_s)])
arrow(X2+W/2,y+6,X2+W/2,y+40); y+=46
y=box(X2,y,W,"Level 12 (0,0) - the four endgame texts",ACC,[
 ("Four TEXT things parked on one corner square, ordered",FG,f_s),
 ("by their leading letter:",FG,f_s),
 ("",DIM,f_s),
 ("  A  THANK YOU MY FRIENDS...",GOLD,f_m),
 ("  B  ONLY BY LEARNING THE TRUTH...",GOLD,f_m),
 ("  C  BY YOUR BRAVE DEEDS...",GOLD,f_m),
 ("  D  YOUR NAMES WILL BE RECORDED...",GOLD,f_m)])
# ---- column 3 ----
y=126
d.text((X3,y),"The other ending",fill=VIOLET,font=f_st); y+=36
y=box(X3,y,W,"Level 0  (9,0) / (9,1) / (10,1)",RED,[
 ("(9,1) is a closed teleporter carrying the text:",FG,f_s),
 ("",DIM,f_s),
 ("  IT IS TOO BAD YOU DID NOT DISCOVER THE TRUE",RED,f_m),
 ("  SECRET OF THE FIRESTAFF. NOW THAT I HAVE IT",RED,f_m),
 ("  I HAVE NO FURTHER NEED FOR YOU!",RED,f_m),
 ("",DIM,f_s),
 ("  (9,1)   type 3   party  HOLD -> (9,1) c2",BLUE,f_m),
 ("  (9,1)   type 1   any    SET  -> (10,1)",BLUE,f_m),
 ("  (10,1)  2 x type 5  and/or gate  data 17",BLUE,f_m),
 ("               -> (9,0)  and itself",FG,f_m),
 ("  (9,0)   type 10  DOUBLE LAUNCHER (explosion)",RED,f_m),
 ("",DIM,f_s),
 ("The only projectile launcher on level 0.",DIM,f_s)])
y+=24
y=box(X3,y,W,"Level 0  (1,3) and (1,4) - the entrance check",ACC,[
 ("  3 x type 8  party possession  data 27  once",BLUE,f_m),
 ("      (1,3) -> SET (1,3)    the start teleporter",FG,f_m),
 ("      (1,3) -> SET (1,2)    a door",FG,f_m),
 ("      (1,4) -> SET (1,4)",FG,f_m),
 ("",DIM,f_s),
 ("Icon 27 is the plain Firestaff. The party starts on (1,3),",FG,f_s),
 ("itself a closed teleporter, and (1,4) is where WELCOME",FG,f_s),
 ("BACK BRAVE ADVENTURERS is written.",FG,f_s)])
y+=24
y=box(X3,y,W,"What is not here",DIM,[
 ("No sensor type 18 anywhere in the dungeon. The end-game",FG,f_s),
 ("sensor was added for Chaos Strikes Back, and the comment",FG,f_s),
 ("in TIMELINE.C says outright that it is not used in the",FG,f_s),
 ("original dungeon.",FG,f_s),
 ("",DIM,f_s),
 ("No ZOKATHRA object is placed either - it exists only as",FG,f_s),
 ("the product of a spell.",FG,f_s)])
arrow(X1+W+16,Y1END-40,X2-16,300,GOLD)
d.text((X1+W+30,Y1END-72),"carry icon 28 through",fill=GOLD,font=f_l)
d.text((X1+W+30,Y1END-56),"the teleporter",fill=GOLD,font=f_l)
import numpy as np
a=np.array(im); bg=np.array(BG)
r=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=1))[0]
c=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=0))[0]
im.crop((0,0,int(c.max())+40,int(r.max())+34)).save("endgame_chain.png")
print("ok",Image.open("endgame_chain.png").size)
