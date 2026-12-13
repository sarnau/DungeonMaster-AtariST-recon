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
FONT=raw(557)
VW,VH=224,136
gw,gh,stride,px,_ok=expand(raw(0))
assert (gw,gh)==(VW,VH),(gw,gh)
BASE=[[px[r*stride+c] for c in range(VW)] for r in range(VH)]

G561=raw(561)
L561=[("G445",48),("G446",24),("G447",192),("G448",108),("G449",456),("G450",36),("G451",36),
 ("G452",60),("G453",60),("G454",108),("G455",156),("G456",108),("G457",48),("G458",28),
 ("G459",28),("G460",12),("G461",8),("G462",16),("G463",32),("G464",56),("G465",8),("G466",8),
 ("G467_PatchA",8),("G468_PatchB",8),("G469_Patch2",8),("G470_Patch4",8),
 ("G471_VP1",24),("G472_VP2",36),("G473_VP3",48),("G474_VP4",60),
 ("G475_SC1",24),("G476_SC2",36),("G477_SC3",48),("G478_SC4",60)]
t=0;o={}
for n,s in L561:
    if s>1 and t&1: t+=1
    o[n]=t; t+=s
assert t==len(G561)
O={n:len(G561)-(o[n]+s) for n,s in L561}
def BOX(n): return struct.unpack_from('>4h',G561,O[n])       # X1 X2 Y1 Y2
def MI(n,cnt): return [struct.unpack_from('>6h',G561,O[n]+12*i) for i in range(cnt)]
VPBOX={1:MI("G471_VP1",1),2:MI("G472_VP2",2),3:MI("G473_VP3",3),4:MI("G474_VP4",4)}

def put(buf,x,y,col,bg,s):
    y-=4
    for ch in s:
        c=ord(ch)
        for r in range(6):
            b=FONT[r*128+c]
            for k in range(5):
                if 0<=y+r<VH and 0<=x+k<VW: buf[y+r][x+k]=col if (b>>(4-k))&1 else bg
        x+=6
def centred(buf,s,cx,cy):
    if s is None: return
    put(buf,cx-((len(s)*6)>>1),cy,9,5,s)                     # GOLD on LIGHT_BROWN
def blit(buf,box,sx,sy,src=None):
    src=src if src is not None else [r[:] for r in buf]
    x1,x2,y1,y2=box
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            if 0<=sy+r<len(src) and 0<=sx+c<VW and 0<=y1+r<VH and 0<=x1+c<VW:
                buf[y1+r][x1+c]=src[sy+r][sx+c]

def dialog(msg1,msg2,choices,version="V1.2"):
    buf=[r[:] for r in BASE]
    put(buf,192,7,2,1,version)                               # LIGHT_GRAY on DARK_GRAY
    n=1+sum(1 for c in choices[1:] if c is not None)
    if n==1:
        snap=[r[:] for r in buf]
        patch=[[0]*VW for _ in range(75)]
        a=BOX("G467_PatchA")
        for r in range(75):
            for c in range(VW): patch[r][c]=snap[14+r][c]
        b=BOX("G468_PatchB")
        for r in range(b[3]-b[2]+1):
            for c in range(b[1]-b[0]+1): buf[b[2]+r][b[0]+c]=patch[r][c]
        centred(buf,choices[0],112,114)
    elif n==2:
        blit(buf,BOX("G469_Patch2"),102,52)
        centred(buf,choices[0],112,77); centred(buf,choices[1],112,114)
    elif n==3:
        centred(buf,choices[0],112,77); centred(buf,choices[1],59,114); centred(buf,choices[2],166,114)
    else:
        blit(buf,BOX("G470_Patch4"),102,99)
        centred(buf,choices[0],59,77);  centred(buf,choices[1],166,77)
        centred(buf,choices[2],59,114); centred(buf,choices[3],166,114)
    y=29
    if msg1 is not None:
        put(buf,113-((len(msg1)*6)>>1),y,11,5,msg1); y+=8    # YELLOW on LIGHT_BROWN
    if msg2 is not None:
        put(buf,113-((len(msg2)*6)>>1),y,9,5,msg2)           # GOLD on LIGHT_BROWN
    return buf,n
def toimg(buf,scale=1):
    im=Image.new('RGB',(VW,VH)); im.putdata([PAL[buf[y][x]] for y in range(VH) for x in range(VW)])
    return im.resize((VW*scale,VH*scale),Image.NEAREST) if scale>1 else im

DIALOGS=[(None,"GAME LOADED, READY TO PLAY.",["OK",None,None,None],"START.C:279   1 choice"),
         ("THAT'S A GAME SAVE DISK!","FORMAT DISK ANYWAY?",["OK","CANCEL",None,None],"STARTND2.C:105   2 choices"),
         ("SAVE GAME?","PUT GAME SAVE DISK IN DRIVE A:",["SAVE AND PLAY","SAVE AND QUIT",None,None],"the 3-choice layout - nothing uses it"),
         ("SAVE GAME?","PUT GAME SAVE DISK IN DRIVE A:",["SAVE AND PLAY","SAVE AND QUIT","FORMAT FLOPPY","CANCEL"],"STARTND2.C:257   4 choices")]
# force the third one to the 3-choice layout
def dialog3(msg1,msg2,c1,c2,c3):
    buf=[r[:] for r in BASE]
    put(buf,192,7,2,1,"V1.2")
    centred(buf,c1,112,77); centred(buf,c2,59,114); centred(buf,c3,166,114)
    y=29
    put(buf,113-((len(msg1)*6)>>1),y,11,5,msg1); y+=8
    put(buf,113-((len(msg2)*6)>>1),y,9,5,msg2)
    return buf
PANELS=[]
b,_=dialog(*DIALOGS[0][:3]); PANELS.append((b,1,DIALOGS[0][3]))
b,_=dialog(*DIALOGS[1][:3]); PANELS.append((b,2,DIALOGS[1][3]))
PANELS.append((dialog3("SAVE GAME?","PUT GAME SAVE DISK IN DRIVE A:","SAVE AND PLAY","OK","CANCEL"),3,DIALOGS[2][3]))
b,_=dialog(*DIALOGS[3][:3]); PANELS.append((b,4,DIALOGS[3][3]))
BAREBUF=[r[:] for r in BASE]
put(BAREBUF,192,7,2,1,"V1.2")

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
im=Image.new('RGB',(2460,2200),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the dialog boxes",fill=FG,font=f_t)
d.text((40,68),"One 224 x 136 bitmap, patched into four different button layouts by copying pieces of itself, and stamped with the engine version in the corner.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"Four layouts out of one bitmap",fill=ACC,font=f_sh); Y+=34
S=3
for k,(buf,n,lab) in enumerate(PANELS):
    gx=X+(k%2)*(VW*S+40); gy=Y+(k//2)*(VH*S+70)
    im.paste(toimg(buf,S),(gx,gy))
    d.rectangle([gx,gy,gx+VW*S-1,gy+VH*S-1],outline=(110,110,128),width=1)
    for cmd,x1,x2,y1,y2,btn in VPBOX[n]:
        d.rectangle([gx+x1*S,gy+(y1-33)*S,gx+(x2+1)*S-1,gy+(y2-33+1)*S-1],outline=GREEN if n!=3 else RED,width=2)
    d.text((gx,gy+VH*S+8),"%d choice%s"%(n,"" if n==1 else "s"),fill=FG if n!=3 else RED,font=f_h)
    d.text((gx,gy+VH*S+28),lab,fill=DIM if n!=3 else RED,font=f_l)
Y+=2*(VH*S+70)+4
d.text((X,Y),"Green boxes are the click regions from graphic 561; the choice text is centred inside them.",fill=DIM,font=f_s); Y+=26
LEFTB=Y

X2=1470; Y=118
d.text((X2,Y),"The artwork is the three-choice layout",fill=ACC,font=f_sh); Y+=34
S2=4
im.paste(toimg(BAREBUF,S2),(X2,Y))
d.rectangle([X2,Y,X2+VW*S2-1,Y+VH*S2-1],outline=(110,110,128),width=1)
for nm,col,lab in (("G469_Patch2",BLUE,"2 choices: copy rows 52-88 down to 89-125"),
                   ("G470_Patch4",VIOLET,"4 choices: copy rows 99-134 up to 62-97")):
    b=BOX(nm)
    d.rectangle([X2+b[0]*S2,Y+b[2]*S2,X2+(b[1]+1)*S2-1,Y+(b[3]+1)*S2-1],outline=col,width=3)
Y+=VH*S2+14
d.text((X2,Y),"C000_GRAPHIC_DIALOG_BOX, 224 x 136, exactly the size of the viewport bitmap.",fill=FG,font=f_s); Y+=22
Y=box(X2,Y,VW*S2,"Every layout is a copy of a piece of this",GOLD,[
 ("  3 choices   nothing at all - the bitmap as drawn",BLUE,f_m),
 ("  4 choices   copy the 21 x 36 divider at (102,99) up to (102,62)",VIOLET,f_m),
 ("              splitting the wide top button in two",FG,f_s),
 ("  2 choices   copy the 21 x 37 plain plate at (102,52) down to (102,89)",BLUE,f_m),
 ("              merging the two bottom buttons into one",FG,f_s),
 ("  1 choice    copy rows 14-88 of the whole 224-wide box down to rows 51-125,",GREEN,f_m),
 ("              sliding the upper half over the lower and leaving one button",FG,f_s),
 ("",DIM,f_s),
 ("Only the one-choice case needs scratch memory: 224 x 75 allocated on top of the heap",FG,f_s),
 ("and freed immediately. The other two are viewport-to-viewport blits of a 21-pixel strip,",FG,f_s),
 ("and their source and destination ranges never overlap, so they need no temporary at all.",FG,f_s)])
Y+=16
Y=box(X2,Y,VW*S2,"Nothing in the game uses three choices",RED,[
 ("Seventeen call sites, all of them in DIALOG.C, START.C and STARTND2.C:",FG,f_s),
 ("",DIM,f_s),
 ("  1 choice    10 calls   OK on an error - and four with no choice string at all,",BLUE,f_m),
 ("                         the SAVING / LOADING / FORMATTING progress boxes",BLUE,f_m),
 ("  2 choices    5 calls   FORMAT FLOPPY / CANCEL, LOAD SAVED GAME / CANCEL, OK / CANCEL",BLUE,f_m),
 ("  3 choices    0 calls",RED,f_m),
 ("  4 choices    2 calls   SAVE AND PLAY / SAVE AND QUIT / FORMAT FLOPPY / CANCEL",BLUE,f_m),
 ("",DIM,f_s),
 ("The layout that needs no patching is the one nothing asks for. It still has its own two",FG,f_s),
 ("mouse tables, G473 for a dialog over the viewport and G477 for one centred on the screen,",FG,f_s),
 ("both fully populated. The third panel above is that layout, drawn by hand.",FG,f_s)])
MIDB=Y

X3=40; Y=LEFTB+18
d.text((X3,Y),"The version is in the corner",fill=ACC,font=f_sh); Y+=34
Y=box(X3,Y,1384,None,FG,[
 ("  TEXT_Print(viewport, 112, 192, 7, LIGHT_GRAY, DARK_GRAY, \"V1.2\")",BLUE,f_m),
 ("",DIM,f_s),
 ("Every dialog box carries the engine version at (192, 7) in the top right corner. v1.0a is the",FG,f_s),
 ("only build without it - it was added in v1.0b as CHANGE1_01_IMPROVEMENT and every release",FG,f_s),
 ("since has its own literal: V1.0, V1.1, V1.2, V1.3, V2.0, V2.1. Any screenshot of a dialog",FG,f_s),
 ("identifies the build exactly.",FG,f_s)])
Y+=16
Y=box(X3,Y,1384,"Text placement",VIOLET,[
 ("  message 1   y 29    C11_COLOR_YELLOW on C05_COLOR_LIGHT_BROWN",BLUE,f_m),
 ("  message 2   y 37    C09_COLOR_GOLD   on C05_COLOR_LIGHT_BROWN",BLUE,f_m),
 ("  choices             C09_COLOR_GOLD   on C05_COLOR_LIGHT_BROWN",BLUE,f_m),
 ("",DIM,f_s),
 ("  centring    messages   x = 113 - (length * 6) / 2",BLUE,f_m),
 ("              choices    x = centre - (length * 6) / 2",BLUE,f_m),
 ("",DIM,f_s),
 ("The two messages centre on 113 and the choices on 112, 59 and 166. The odd 113 is the",FG,f_s),
 ("true centre of a 224-wide box less half a character; the buttons use 112. Nobody would",FG,f_s),
 ("ever notice the one-pixel difference, and it has survived every release.",FG,f_s)])
Y+=16
Y=box(X3,Y,1384,"Two placements",BLUE,[
 ("  over the viewport   drawn through DUNGEONVIEW_DrawViewport, x 0-223, y 33-168",BLUE,f_m),
 ("  over the screen     blitted to x 47-270, y 33-168, after clearing to black",BLUE,f_m),
 ("",DIM,f_s),
 ("The same 224 x 136 bitmap, moved 47 pixels right to sit centred on the 320-wide screen.",FG,f_s),
 ("That single offset is the only difference between the two mouse tables: G471-G474 use",FG,f_s),
 ("x 16-207, and G475-G478 use x 63-254 - exactly 47 more, with the y values identical.",FG,f_s),
 ("A screen dialog also fades the palette to black first and back afterwards.",FG,f_s)])
Y+=16
Y=box(X3,Y,1384,"The button press is drawn line by line",GREEN,[
 ("F424_xxxx_DIALOG_GetChoice swaps the whole input state out, points the primary mouse table",FG,f_s),
 ("at G480_aaps_PrimaryMouseInput_DialogSets[set][count - 1], and spins on Vsync until a",FG,f_s),
 ("choice arrives. Commands 210 to 213 are the four buttons; with one choice, Return works too.",FG,f_s),
 ("",DIM,f_s),
 ("Then it animates the press by hand. It saves the button plus a 3-pixel margin, draws four",FG,f_s),
 ("one-pixel FillBox lines to invert the bevel - light brown moved to the bottom and right,",FG,f_s),
 ("black to the top and left - waits 5 ticks, draws the released bevel with a lightest-grey",FG,f_s),
 ("highlight, waits 5 more, and blits the saved copy back. Eight FillBox calls and two delays,",FG,f_s),
 ("for a button that pushes in and pops out.",FG,f_s)])
RIGHTB=Y

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("dialog_boxes.png"); print("ok",im.size)
