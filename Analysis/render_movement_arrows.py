import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def gfx(i):
    w,h,stride,px,_=expand(raw(i)); return w,h,stride,px
def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}
G561=raw(561)
L561=[("G445",48),("G446",24),("G447",192),("G448_Move",108),("G449",456),("G450",36),
 ("G451",36),("G452",60),("G453",60),("G454",108),("G455",156),("G456",108),("G457",48),
 ("G458",28),("G459_KbMove",28),("G460",12),("G461",8),("G462",16),("G463_BoxArrows",32),
 ("G464",56),("G465_StepFwd",8),("G466_StepRight",8),("G467",8),("G468",8),("G469",8),
 ("G470",8),("G471",24),("G472",36),("G473",48),("G474",60),("G475",24),("G476",36),
 ("G477",48),("G478",60)]
O561=revlayout(G561,L561)
MOVEIN=[struct.unpack_from('>6h',G561,O561["G448_Move"]+12*i) for i in range(9)]
ARROWBOX=[struct.unpack_from('>4h',G561,O561["G463_BoxArrows"]+8*i) for i in range(4)]
STEPF=struct.unpack_from('>4h',G561,O561["G465_StepFwd"])
STEPR=struct.unpack_from('>4h',G561,O561["G466_StepRight"])
KB=[struct.unpack_from('>2h',G561,O561["G459_KbMove"]+4*i) for i in range(7)]
G562=raw(562)
L562=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[("G038",76),
 ("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),("G045",16),
 ("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),("G052",2),("G053",6),
 ("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),
 ("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
O562=revlayout(G562,L562)
BOXM=struct.unpack_from('>4h',G562,O562["G002"])          # 224 319 124 168

OX,OY=BOXM[0],BOXM[2]
SW,SH=BOXM[1]-BOXM[0]+1, BOXM[3]-BOXM[2]+1                # 96 x 45
def panel(highlight=None,shade=False):
    gw,gh,stride,px=gfx(13)
    d=[[px[r*stride+c] for c in range(SW)] for r in range(SH)]
    if highlight is not None:
        x1,x2,y1,y2=highlight
        for r in range(y1-OY,y2-OY+1):
            for c in range(x1-OX,x2-OX+1): d[r][c]^=4     # F006 inverts bitplane 2
    if shade:
        # F135 with MASK0x8000_SHADE: only every other pixel column is written
        ph = 0 if (OY & 1) else 1
        for r in range(SH):
            for c in range(SW):
                if (c & 1)==ph: d[r][c]=0
    im=Image.new('RGB',(SW,SH)); im.putdata([PAL[d[y][x]] for y in range(SH) for x in range(SW)])
    return im
IM_PLAIN=panel()
IM_HL=panel(highlight=(263,289,125,145))
IM_TURN=panel(highlight=(234,261,125,145))
IM_SHADE=panel(shade=True)

CMD={0:"NONE",1:"TURN_LEFT",2:"TURN_RIGHT",3:"MOVE_FORWARD",4:"MOVE_RIGHT",
     5:"MOVE_BACKWARD",6:"MOVE_LEFT",80:"CLICK_IN_DUNGEON_VIEW",83:"TOGGLE_INVENTORY_LEADER"}
KEYNAME={0x52:"Insert",0x47:"Clr/Home",0x48:"Up arrow",0x4B:"Left arrow",
         0x50:"Down arrow",0x4D:"Right arrow",0:"-"}

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(2900,1900),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the movement arrows",fill=FG,font=f_t)
d.text((40,68),"The simplest panel on screen: one 96 x 45 bitmap that is never redrawn, six rectangles in a table, and a click flash done by the vertical blank interrupt.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

# ---- left: the panel with click regions ----
X=40; Y=118
d.text((X,Y),"Six rectangles over one bitmap",fill=ACC,font=f_sh); Y+=34
S=9
im.paste(IM_PLAIN.resize((SW*S,SH*S),Image.NEAREST),(X,Y))
d.rectangle([X,Y,X+SW*S-1,Y+SH*S-1],outline=(110,110,128),width=1)
LAB={1:("turn left",GOLD),2:("turn right",GOLD),3:("forward",GREEN),
     4:("right",GREEN),5:("back",GREEN),6:("left",GREEN)}
for cmd,x1,x2,y1,y2,btn in MOVEIN:
    if cmd not in LAB: continue
    lab,col=LAB[cmd]
    d.rectangle([X+(x1-OX)*S,Y+(y1-OY)*S,X+(x2-OX+1)*S-1,Y+(y2-OY+1)*S-1],outline=col,width=3)
    d.text((X+(x1-OX)*S+8,Y+(y1-OY)*S+6),"%d %s"%(cmd,lab),fill=col,font=F(15,True))
    d.text((X+(x1-OX)*S+8,Y+(y2-OY+1)*S-24),"x %d-%d"%(x1,x2),fill=col,font=F(12))
Y+=SH*S+16
d.text((X,Y),"Graphic 13 is 96 x 45, exactly G002_s_Graphic562_Box_MovementArrows at 224-319, 124-168, drawn here at 9x.",fill=FG,font=f_s); Y+=18
d.text((X,Y),"The six boxes are 28 x 21 and 27 x 21 with a one-pixel gap between them; columns 224-233 are the panel's left border",fill=DIM,font=f_s); Y+=18
d.text((X,Y),"and belong to no region at all.",fill=DIM,font=f_s); Y+=30

d.text((X,Y),"Three states",fill=ACC,font=f_sh); Y+=32
S2=4
for k,(img,lab,sub) in enumerate([
  (IM_PLAIN,"idle","graphic 13, blitted once by F395"),
  (IM_HL,"forward clicked","the box inverted by the VBL handler"),
  (IM_SHADE,"an inventory is open","ShadeScreenBox, every other column blacked")]):
    gx=X+k*(SW*S2+22)
    im.paste(img.resize((SW*S2,SH*S2),Image.NEAREST),(gx,Y))
    d.rectangle([gx,Y,gx+SW*S2-1,Y+SH*S2-1],outline=(110,110,128),width=1)
    d.text((gx,Y+SH*S2+6),lab,fill=FG,font=f_h)
    d.text((gx,Y+SH*S2+26),sub,fill=DIM,font=f_l)
Y+=SH*S2+52
Y=box(X,Y,3*(SW*S2+22)-22,"The click flash is an interrupt",VIOLET,[
 ("F362_xxxx_COMMAND_HighlightBoxEnable does not draw anything. It stores the four coordinates, sets",FG,f_s),
 ("G340_B_HighlightBoxInversionRequested and calls Vsync(). The vertical blank handler picks the request up,",FG,f_s),
 ("clears it, flips G341_B_HighlightBoxEnabled between 0x0000 and 0xFFFF, and calls the same",FG,f_s),
 ("F006_aamz_MAIN_HighlightScreenBox the spell-area tabs use - not.w on bitplane 2, so every pixel becomes",FG,f_s),
 ("colour ^ 4.",FG,f_s),
 ("",DIM,f_s),
 ("The same routine both turns the flash on and takes it off again, because XOR is its own inverse. There is no",FG,f_s),
 ("saved background and no second bitmap, and the flash is aligned to a frame boundary for free.",FG,f_s)])
LEFTB=Y

# ---- middle: the tables ----
X2=1290; Y=118
d.text((X2,Y),"G448_as_Graphic561_SecondaryMouseInput_Movement[9]",fill=ACC,font=f_sh); Y+=34
d.text((X2,Y),"  cmd  name                        x          y        button",fill=DIM,font=f_m); Y+=20
for cmd,x1,x2,y1,y2,btn in MOVEIN:
    col=GOLD if cmd in (1,2) else (GREEN if 3<=cmd<=6 else (DIM if cmd==0 else BLUE))
    d.text((X2,Y),"  %3d  %-24s %3d-%3d   %3d-%3d      %d"%(cmd,CMD.get(cmd,"?"),x1,x2,y1,y2,btn),fill=col,font=f_m); Y+=18
Y+=8
Y=box(X2,Y,900,None,FG,[
 ("The list is scanned in order and the first box that contains the pointer wins, so the two catch-all entries have",FG,f_s),
 ("to come last: command 80 is any left click inside the dungeon viewport, and 83 is a right click anywhere on",FG,f_s),
 ("screen. The final all-zero row is the terminator.",FG,f_s),
 ("",DIM,f_s),
 ("This is the *secondary* table. It is installed by F355 when the inventory closes and replaced by",FG,f_s),
 ("G449_as_Graphic561_SecondaryMouseInput_ChampionInventory[38] when one opens - which is why the arrows stop",FG,f_s),
 ("responding while an inventory is up, and why they are shaded rather than erased.",FG,f_s)])
Y+=16
d.text((X2,Y),"G459_as_Graphic561_SecondaryKeyboardInput_Movement[7]",fill=ACC,font=f_sh); Y+=34
d.text((X2,Y),"  cmd  name                 scancode   key",fill=DIM,font=f_m); Y+=20
for cmd,code in KB:
    sc=(code>>8)&0xFF
    col=GOLD if cmd in (1,2) else (GREEN if 3<=cmd<=6 else DIM)
    d.text((X2,Y),"  %3d  %-20s 0x%02X       %s"%(cmd,CMD.get(cmd,"?"),sc,KEYNAME.get(sc,"?")),fill=col,font=f_m); Y+=18
Y+=8
Y=box(X2,Y,900,None,FG,[
 ("The four cursor keys are the four moves and the two keys above them, Insert and Clr/Home, are the two turns -",FG,f_s),
 ("the Atari ST's cursor cluster mapped onto the same two-by-three grid as the on-screen arrows. The high byte of",FG,f_s),
 ("the Code field is the scan code and the low byte the ASCII value, which is zero for all six.",FG,f_s)])
Y+=16
d.text((X2,Y),"G463 / G465 / G466 - the four move arrows only",fill=ACC,font=f_sh); Y+=34
d.text((X2,Y),"  index  arrow      box                    forward  right",fill=DIM,font=f_m); Y+=20
for i,nm in enumerate(("forward","right","backward","left")):
    b=ARROWBOX[i]
    d.text((X2,Y),"    %d    %-10s x %3d-%3d y %3d-%3d      %+2d     %+2d"%(i,nm,b[0],b[1],b[2],b[3],STEPF[i],STEPR[i]),fill=GREEN,font=f_m); Y+=18
Y+=8
Y=box(X2,Y,900,None,FG,[
 ("F366 turns the command straight into an index with  arrowIndex = command - C003_COMMAND_MOVE_FORWARD,  looks the",FG,f_s),
 ("box up in G463 to flash it, and looks the step vector up in G465 and G466 to move the party. The two turn arrows",FG,f_s),
 ("are not in the table: F365 passes their coordinates as literals, 234,261,125,145 and 291,318,125,145.",FG,f_s)])
MIDB=Y

# ---- right: what a move does ----
X3=2250; Y=118
d.text((X3,Y),"What one click does",fill=ACC,font=f_sh); Y+=34
Y=box(X3,Y,600,"F365 - turn",GOLD,[
 ("  flash the arrow box",BLUE,f_m),
 ("  if standing on stairs  ->  take them",BLUE,f_m),
 ("  sensors: party leaves the square",BLUE,f_m),
 ("  SetPartyDirection(+1 or +3)",BLUE,f_m),
 ("  sensors: party arrives on the square",BLUE,f_m),
 ("",DIM,f_s),
 ("Turning on a staircase walks it. The square is",FG,f_s),
 ("left and re-entered so that any sensor keyed to",FG,f_s),
 ("the party's facing fires again.",FG,f_s)])
Y+=16
Y=box(X3,Y,600,"F366 - move",GREEN,[
 ("  every champion loses stamina:",BLUE,f_m),
 ("    (Load * 3) / MaximumLoad + 1",BLUE,f_m),
 ("  flash the arrow box",BLUE,f_m),
 ("  backward while on stairs -> take them",BLUE,f_m),
 ("  destination is stairs   -> take them",BLUE,f_m),
 ("  wall, shut door or solid fake wall,",BLUE,f_m),
 ("    or a creature standing there",BLUE,f_m),
 ("                          -> blocked",BLUE,f_m),
 ("  otherwise               -> move",BLUE,f_m),
 ("",DIM,f_s),
 ("Walking into a wall is not free. The two champions",FG,f_s),
 ("in the leading cells take C2_ATTACK_SELF damage to",FG,f_s),
 ("torso and legs, and C18_SOUND_PARTY_DAMAGED plays",FG,f_s),
 ("immediately.",FG,f_s),
 ("",DIM,f_s),
 ("BUG0_50: the stamina loop runs over dead champions",FG,f_s),
 ("too, using the load they were carrying when they",FG,f_s),
 ("died - so a champion revived at a Vi Altar comes",FG,f_s),
 ("back with less stamina than he had.",FG,f_s)])
Y+=16
Y=box(X3,Y,600,"When the arrows do nothing",RED,[
 ("A move command is dropped before it is dequeued if",FG,f_s),
 ("G310_i_DisabledMovementTicks is still running, or",FG,f_s),
 ("if G311_i_ProjectileDisabledMovementTicks is and the",FG,f_s),
 ("direction matches the one a projectile came from.",FG,f_s),
 ("",DIM,f_s),
 ("So a fireball to the face pins the party against",FG,f_s),
 ("that one direction while leaving the other three",FG,f_s),
 ("free - the arrows still flash, the party does not",FG,f_s),
 ("move.",FG,f_s)])
RIGHTB=Y

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("movement_arrows.png"); print("ok",im.size)
