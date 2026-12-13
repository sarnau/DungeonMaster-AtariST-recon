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
G558=raw(558); G559=raw(559)
VSQ=["D3C","D3L","D3R","D2C","D2L","D2R","D1C","D1L","D1R","D0C","D0L","D0R","D3R2","D3L2"]
WF={VSQ[k]:list(G558[4172+8*k:4172+8*k+8]) for k in range(14)}
GW={"D3C":88,"D3L":88,"D3R":88,"D2C":87,"D2L":87,"D2R":87,"D1C":86,"D1L":86,"D1R":86,
    "D0L":85,"D0R":84,"D3L2":89,"D3R2":89}
FRM={"DoorFrameTop_D1C":(4060,82,False),"DoorFrameLeft_D1C":(4116,78,False),"DoorFrameRight_D1C":(4108,78,True)}
DOORF={}   # G187..G179 ascending offsets = D1R,D1C,D1L,D2R,D2C,D2L,D3R,D3C,D3L
for k,nm in enumerate(["D1R","D1C","D1L","D2R","D2C","D2L","D3R","D3C","D3L"]):
    o=3332+80*k
    DOORF[nm]=[list(G558[o+8*j:o+8*j+8]) for j in range(10)]
SUB=["ClosedOrDestroyed","Vertical0","Vertical1","Vertical2","Left0","Left1","Left2","Right0","Right1","Right2"]
DOORINFO=[(G559[580+2*k],G559[580+2*k+1]) for k in range(4)]
DOORGFX={s:{'D3':108+3*s,'D2':109+3*s,'D1':110+3*s} for s in range(4)}
CACHE={}
def g(i):
    if i not in CACHE: CACHE[i]=grid(i)
    return CACHE[i]
FLOOR=grid(75); CEIL=grid(76)
def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29): vp[r]=list(CEIL[r])
    for r in range(70): vp[66+r]=list(FLOOR[r])
    return vp
def blit(vp,src,fr,transp=10):
    x1,x2,y1,y2,bw,h,sx,sy=fr
    if bw==0: return
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            v=src[sy+r][sx+c]
            if v!=transp: vp[y1+r][x1+c]=v
def wall(vp,name,fliph=False):
    gg=g(GW[name]); src=[row[::-1] for row in gg] if fliph else gg
    blit(vp,src,WF[name])
def frame(vp,name):
    o,gi,fl=FRM[name]; gg=g(gi); src=[row[::-1] for row in gg] if fl else gg
    blit(vp,src,list(G558[o:o+8]))
def door_view(doorset,state,vertical=True,destroyed=False,flip=(0,0)):
    vp=background()
    wall(vp,"D3L2"); wall(vp,"D3R2",True)
    wall(vp,"D3L"); wall(vp,"D3R"); wall(vp,"D3C")
    wall(vp,"D2L"); wall(vp,"D2R")
    wall(vp,"D1L"); wall(vp,"D1R")
    frame(vp,"DoorFrameTop_D1C"); frame(vp,"DoorFrameLeft_D1C"); frame(vp,"DoorFrameRight_D1C")
    wall(vp,"D0L"); wall(vp,"D0R")
    if state==0: return vp
    tmp=[list(r) for r in g(DOORGFX[doorset]['D1'])]           # 96x88
    if flip[0]: tmp=[r[::-1] for r in tmp]
    if flip[1]: tmp=tmp[::-1]
    if destroyed:
        m=g(301)
        for r in range(88):
            for c in range(96):
                if m[r][c]!=9: tmp[r][c]=m[r][c]
    F=DOORF["D1C"]
    if destroyed or state==4:
        blit(vp,tmp,F[0])
    elif vertical:
        blit(vp,tmp,F[1+(state-1)])
    else:
        blit(vp,tmp,F[4+(state-1)]); blit(vp,tmp,F[7+(state-1)])
    return vp
def toimg(gr,scale=1):
    h=len(gr); w=len(gr[0]); im=Image.new('RGB',(w,h))
    im.putdata([PAL[gr[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

# ---- census ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
SETS={}
for m in w0.maps_info():
    D=struct.unpack_from('>H',w0.maps[m['index']],14)[0]
    SETS[m['level']]=(((D>>8)&0xF),((D>>12)&0xF))
per=collections.Counter(); use=collections.Counter(); perset=collections.Counter()
stt=collections.Counter(); vert=collections.Counter(); btn=collections.Counter(); dest=[]
orn=collections.Counter(); ori=collections.Counter()
for mi,x,y,sq,cell,tt,ti in w0.things():
    if (sq>>5)&7!=4 or tt!=0: continue
    d=T.door(w0,ti); gs=SETS[mi['level']][d['doorSet']]
    per[mi['level']]+=1; use[gs]+=1; perset[(mi['level'],gs)]+=1
    stt[sq&7]+=1; ori[bool(sq&8)]+=1
    vert[(gs,d['vertical'])]+=1; btn[(gs,d['button'])]+=1
    orn[d['ornamentOrdinal']]+=1
    if d['magicDestructible'] or d['meleeDestructible']:
        dest.append((mi['level'],x,y,gs,d))
NDOOR=sum(per.values())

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
im=Image.new('RGB',(3000,4200),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the doors",fill=FG,font=f_t)
d.text((40,68),"Four door sets, three bitmaps each, ten frames per view - and one animation built entirely out of clipping rectangles.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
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
d.text((X,Y),"The four door sets, closed, at D1C",fill=ACC,font=f_sh); Y+=32
LAB=["set 0   graphic 110   defense 110   creatures see through, projectiles pass",
     "set 1   graphic 113   defense  42   solid and opaque",
     "set 2   graphic 116   defense 230   solid and opaque",
     "set 3   graphic 119   defense 255   see through, ANIMATED"]
for s in range(4):
    shot(door_view(s,4),LAB[s],X+s*STEP,Y,[GREEN,FG,BLUE,VIOLET][s])
Y+=136*VS+34
d.text((X,Y),"Opening: a vertical door (150 of the 170)",fill=ACC,font=f_sh); Y+=32
for k,stn in enumerate([(4,"C4_DOOR_STATE_CLOSED"),(3,"C3_DOOR_STATE_CLOSED_THREE_FOURTH"),
                        (2,"C2_DOOR_STATE_CLOSED_HALF"),(1,"C1_DOOR_STATE_CLOSED_ONE_FOURTH")]):
    shot(door_view(1,stn[0],True),stn[1],X+k*STEP,Y)
Y+=136*VS+34
d.text((X,Y),"Opening: a horizontal door (the other 20) - two leaves, two blits",fill=ACC,font=f_sh); Y+=32
for k,stn in enumerate([(4,"C4_DOOR_STATE_CLOSED"),(3,"C3_DOOR_STATE_CLOSED_THREE_FOURTH"),
                        (2,"C2_DOOR_STATE_CLOSED_HALF"),(1,"C1_DOOR_STATE_CLOSED_ONE_FOURTH")]):
    shot(door_view(1,stn[0],False),stn[1],X+k*STEP,Y)
Y+=136*VS+34
d.text((X,Y),"Destroyed, and the animated set",fill=ACC,font=f_sh); Y+=32
shot(door_view(1,4,destroyed=True),"C5_DOOR_STATE_DESTROYED - graphic 301 punches the holes",X,Y,RED)
shot(door_view(0,4,destroyed=True),"the same mask on set 0",X+STEP,Y,RED)
shot(door_view(3,4,flip=(0,0)),"set 3 as stored",X+2*STEP,Y,VIOLET)
shot(door_view(3,4,flip=(1,1)),"set 3, flipped both ways - one of four random results per frame",X+3*STEP,Y,VIOLET)
Y+=136*VS+34+10
TOPB=Y

Y=TOPB
d.text((X,Y),"DOOR_INFO  -  graphic 559, offset 580",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"  set   attributes                                        defense   used by",fill=DIM,font=f_m); Y+=20
AT=["creatures see through","projectiles pass through","ANIMATED"]
USEBY={0:"levels 0-5, 7-11 (DoorSet0)",1:"every level (DoorSet1)",2:"level 13 (DoorSet0)",3:"levels 6 and 12 (DoorSet0)"}
for s in range(4):
    a,df=DOORINFO[s]
    names=" | ".join(AT[i] for i in range(3) if a&(1<<i)) or "none"
    d.text((X,Y),"   %d    0x%02X  %-42s %3d      %s"%(s,a,names,df,USEBY[s]),
           fill=[GREEN,FG,BLUE,VIOLET][s],font=f_m); Y+=18
Y+=10
Y=box(X,Y,1160,None,FG,[
 ("Every map names two door sets and DOOR.Type picks between them with a single bit. Every map in Dungeon",FG,f_s),
 ("Master uses set 1 as its DoorSet1, so the weak wooden door is available everywhere; DoorSet0 varies.",FG,f_s),
 ("",DIM,f_s),
 ("   set 0   70 doors        set 1   85 doors        set 2   2 doors        set 3   13 doors",GOLD,f_m),
 ("",DIM,f_s),
 ("Set 2, defense 230, appears on level 13 alone - two doors, and nothing in the game hits hard enough to",FG,f_s),
 ("matter, because neither is destructible. Set 3 is the only ANIMATED set, and F111 mirrors it at random:",FG,f_s),
 ("",DIM,f_s),
 ("   if (M07_GET(G275_as_CurrentMapDoorInfo[DoorType].Attributes, MASK0x0004_ANIMATED)) {",BLUE,f_m),
 ("           if (M05_RANDOM(2)) F130_xxxx_VIDEO_FlipHorizontal(G074_puc_Bitmap_Temporary, ...);",BLUE,f_m),
 ("           if (M05_RANDOM(2)) F131_xxxx_VIDEO_FlipVertical(G074_puc_Bitmap_Temporary, ...);",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("Two coin flips, four possible images, redrawn every frame. That is the whole shimmer - the same trick as",FG,f_s),
 ("the teleporter field, one bitmap and a random number.",FG,f_s)])
Y+=18
d.text((X,Y),"DOOR_FRAMES  -  G179..G187, graphic 558, offsets 3972 down to 3332",fill=ACC,font=f_sh); Y+=32
d.text((X,Y),"  the ten frames of G186_s_Graphic558_Frames_Door_D1C, at offset 3412:",fill=DIM,font=f_s); Y+=22
d.text((X,Y),"  frame                 viewport box        source offset",fill=DIM,font=f_m); Y+=20
for j in range(10):
    x1,x2,y1,y2,bw,h,sx,sy=DOORF["D1C"][j]
    col = GOLD if j==0 else (CYAN if j<4 else FG)
    d.text((X,Y),"  %-18s x %3d-%3d  y %3d-%3d    %3d, %3d"%(SUB[j],x1,x2,y1,y2,sx,sy),fill=col,font=f_m); Y+=18
Y+=10
Y=box(X,Y,1160,None,FG,[
 ("There is no animation frame anywhere in GRAPHICS.DAT. A door is one 96 x 88 bitmap, and every state is a",FG,f_s),
 ("different rectangle cut out of it:",FG,f_s),
 ("",DIM,f_s),
 ("   P125_i_DoorState--;",BLUE,f_m),
 ("   if (Door->Vertical) {",BLUE,f_m),
 ("           F102_xxxx_DUNGEONVIEW_DrawDoorBitmap(&DoorFrames->Vertical[P125_i_DoorState]);",BLUE,f_m),
 ("   } else {",BLUE,f_m),
 ("           F102_xxxx_DUNGEONVIEW_DrawDoorBitmap(&DoorFrames->LeftHorizontal[P125_i_DoorState]);",BLUE,f_m),
 ("           F102_xxxx_DUNGEONVIEW_DrawDoorBitmap(&DoorFrames->RightHorizontal[P125_i_DoorState]);",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("A vertical door takes the bottom 22, 44 or 66 rows of the bitmap and hangs them from the top of the frame -",FG,f_s),
 ("a portcullis retracting into the ceiling. A horizontal door takes a strip from each end and draws two, so a",FG,f_s),
 ("closing door meets in the middle. In the side lanes only one leaf can be seen and the other three frames are",FG,f_s),
 ("left with ByteWidth 0, which F102 uses as its 'draw nothing' flag.",FG,f_s)])
LEFTB=Y

Y=LEFTB+18
Y=box(X,Y,1160,"Only twelve doors can be broken",RED,[
 ("F232_dzzz_GROUP_IsDoorDestroyedByAttack is the only way a door is destroyed:",FG,f_s),
 ("",DIM,f_s),
 ("   if ((MagicAttack && !Door->MagicDestructible) || (!MagicAttack && !Door->MeleeDestructible)) return FALSE;",BLUE,f_m),
 ("   if (Attack >= G275_as_CurrentMapDoorInfo[Door->Type].Defense) {",BLUE,f_m),
 ("           if (M36_DOOR_STATE(*Square) == C4_DOOR_STATE_CLOSED) { ... C02_EVENT_DOOR_DESTRUCTION ... }",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("A half-open door cannot be destroyed at all - the state must be exactly CLOSED. And of 170 doors only",FG,f_s),
 ("twelve carry either destructible flag; every one of the twelve carries both, and all twelve are vertical:",FG,f_s),
 ("",DIM,f_s)]
 + [("   level %2d  (%2d,%2d)  set %d  defense %3d%s"%(l,x,y,gs,DOORINFO[gs][1]," with button" if dd['button'] else ""),FG,f_m)
    for l,x,y,gs,dd in dest]
 + [("",DIM,f_s),
 ("Ten of them are set 1, whose defense is 42 - the lowest in the table by a long way. The other two are",FG,f_s),
 ("set 0 and need 110. Nothing else in the dungeon can be broken open, whatever you hit it with.",FG,f_s)])

X2=1240; Y=TOPB
d.text((X2,Y),"170 doors",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"  level   doors    set 0  set 1  set 2  set 3",fill=DIM,font=f_m); Y+=20
for l in sorted(per):
    r="   %2d      %3d   "%(l,per[l])
    for s in range(4):
        v=perset.get((l,s),0); r+="   %3s"%(str(v) if v else "-")
    d.text((X2,Y),r,fill=FG,font=f_m); Y+=18
d.text((X2,Y),"  ------------------------------------------",fill=BOXED,font=f_m); Y+=18
d.text((X2,Y),"  TOTAL    %3d      %3d    %3d    %3d    %3d"%(NDOOR,use[0],use[1],use[2],use[3]),fill=CYAN,font=f_m); Y+=26
Y=box(X2,Y,1020,None,FG,[
 ("   %3d vertical (portcullis)      %3d horizontal (two leaves)"%(sum(v for k,v in vert.items() if k[1]),sum(v for k,v in vert.items() if not k[1])),GOLD,f_m),
 ("   %3d with a button              %3d without"%(sum(v for k,v in btn.items() if k[1]),sum(v for k,v in btn.items() if not k[1])),GOLD,f_m),
 ("   %3d open at the start          %3d closed"%(stt.get(0,0),stt.get(4,0)),GOLD,f_m),
 ("   %3d oriented north-south       %3d east-west"%(ori[True],ori[False]),GOLD,f_m),
 ("",DIM,f_s),
 ("No door in the shipped dungeon is saved in a partial state, and none is saved destroyed. Door ornament",FG,f_s),
 ("ordinals run 0 to 4: %d doors carry none, and the other %d carry one of four."%(orn.get(0,0),NDOOR-orn.get(0,0)),FG,f_s)])
Y+=18
Y=box(X2,Y,1020,"Closing on the party",RED,[
 ("F241_xxxx_TIMELINE_ProcessEvent1_DoorAnimation, the CLEAR branch, when the party is on the square:",FG,f_s),
 ("",DIM,f_s),
 ("   M37_SET_DOOR_STATE(*Square, C0_DOOR_STATE_OPEN);",BLUE,f_m),
 ("   if (F324_aezz_CHAMPION_DamageAll_GetDamagedChampionCount(5, MASK0x0008_TORSO | ...HEAD or HANDS...,",BLUE,f_m),
 ("                                                            C2_ATTACK_SELF))",BLUE,f_m),
 ("           F064_aadz_SOUND_RequestPlay(C18_SOUND_PARTY_DAMAGED, ...);",BLUE,f_m),
 ("   Event->Map_Time++;  F238_pzzz_TIMELINE_AddEvent(Event);",BLUE,f_m),
 ("",DIM,f_s),
 ("The door springs fully open again, hits every champion for 4 or 5 (F324 turns the 5 into 4 + RANDOM(2)),",FG,f_s),
 ("and reschedules itself for the next tick. Stand in a closing doorway and it will keep hitting you forever.",FG,f_s),
 ("",DIM,f_s),
 ("The wound slots differ between versions. DM 1.0:",GOLD,f_s),
 ("   MASK0x0008_TORSO | (Door->Vertical ? MASK0x0004_HEAD : MASK0x0001_READY_HAND | MASK0x0002_ACTION_HAND)",BLUE,f_m),
 ("DM 1.1 and later, after the same expression was rewritten around a local variable:",GOLD,f_s),
 ("   MASK0x0008_TORSO | A0602_ui_VerticalDoor ? MASK0x0004_HEAD : MASK0x0001_READY_HAND | MASK0x0002_ACTION_HAND",BLUE,f_m),
 ("",DIM,f_s),
 ("'|' binds tighter than '?:', so the condition became (TORSO | Vertical), which is never zero. From 1.1",FG,f_s),
 ("onward a closing door always wounds the head and never the torso or the hands, whatever kind of door it is.",RED,f_s),
 ("",DIM,f_s),
 ("On a creature the door bounces instead: the group takes 5 damage, a danger reaction fires, the state moves",FG,f_s),
 ("one step back toward open and C04_SOUND_WOODEN_THUD plays. A vertical door only catches a creature whose",FG,f_s),
 ("M51_HEIGHT is at least the current state, so short creatures are simply closed over. Non-material creatures",FG,f_s),
 ("are ignored entirely - the door shuts straight through a ghost.",FG,f_s)])
Y+=18
Y=box(X2,Y,1020,"Passing through",BLUE,[
 ("PROJEXPL.C lets a projectile through when the door is destroyed, or its state is open or one-fourth closed,",FG,f_s),
 ("or the set has MASK0x0002_PROJECTILES_CAN_PASS_THROUGH and:",FG,f_s),
 ("",DIM,f_s),
 ("   an explosion   passes if its type >= C0xFF83_THING_EXPLOSION_HARM_NON_MATERIAL",BLUE,f_m),
 ("   an object      passes if (Attack > M03_RANDOM(128)) and the object carries",BLUE,f_m),
 ("                  MASK0x0100_POUCH_PASS_AND_THROUGH_DOORS in its AllowedSlots",BLUE,f_m),
 ("",DIM,f_s),
 ("Only set 0 has the pass-through bit, so a grating is the only door you can shoot through - and even then a",FG,f_s),
 ("thrown object has to be pouch-sized and win a roll against its own attack value.",FG,f_s),
 ("",DIM,f_s),
 ("CHANGE2_04_IMPROVEMENT, from DM 1.1: keys (icons 176 to 191) can no longer pass through a closed door.",GOLD,f_s),
 ("The comment says why - in earlier versions throwing a required key through a locked door could make the",FG,f_s),
 ("game unfinishable.",FG,f_s),
 ("",DIM,f_s),
 ("And the Open Door spell has a condition nobody advertises:",GOLD,f_s),
 ("",DIM,f_s),
 ("   if ((DoorState != C5_DOOR_STATE_DESTROYED) && (ProjectileAssociatedThing == C0xFF84_THING_EXPLOSION_OPEN_DOOR)) {",BLUE,f_m),
 ("           if (L0494_ps_Door->Button) {",BLUE,f_m),
 ("                   F268_fzzz_SENSOR_AddEvent(C10_EVENT_DOOR, x, y, 0, C02_EFFECT_TOGGLE, GameTime + 1);",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("           break;",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("The spell only works on a door that has a button. %d of the 170 doors do; the other %d are immune to it."%(sum(v for k,v in btn.items() if k[1]),sum(v for k,v in btn.items() if not k[1])),RED,f_s),
 ("",DIM,f_s),
 ("Creature sight follows the same table: a door blocks a creature's view only when it is three-fourths or",FG,f_s),
 ("fully closed AND its set lacks MASK0x0001_CREATURES_CAN_SEE_THROUGH - which sets 0 and 3 both have.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("doors.png"); print("ok",im2.size)
