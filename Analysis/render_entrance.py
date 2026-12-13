import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PALS=palettes_from_item562(items,st,un)
PENT=[st_to_rgb(c) for c in PALS[6]]        # G020 entrance
PTIT=[st_to_rgb(c) for c in PALS[7]]        # G019 credits / title
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i))
    return w,h,[[px[r*stride+c] for c in range(w)] for r in range(h)]
W4,H4,G4=grid(4); W5,H5,G5=grid(5); W1,H1,G1=grid(1)
WL,HL,DOORL=grid(2); WR,HR,DOORR=grid(3)

G562=raw(562)
L=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[("G038",76),
 ("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),("G045",16),
 ("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),("G052",2),("G053",6),
 ("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),
 ("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
t=0;o={}
for n,s in L:
    if s>1 and t&1: t+=1
    o[n]=t; t+=s
O={n:len(G562)-(o[n]+s) for n,s in L}
def B(i): return list(struct.unpack_from('>4h',G562,O["G%03d"%i]))   # X1 X2 Y1 Y2
BOX_VIEW,BOX_OPENL,BOX_OPENR,BOX_DOORS,BOX_CLOSEDL,BOX_CLOSEDR = (B(i) for i in range(6,12))
G561=raw(561)
L1=[("G445",48),("G446",24),("G447",192),("G448",108),("G449",456),("G450",36),("G451",36),
 ("G452",60),("G453",60),("G454",108),("G455",156),("G456",108),("G457",48),("G458",28),("G459",28),
 ("G460",12),("G461",8),("G462",16),("G463",32),("G464",56),("G465",8),("G466",8),("G467",8),("G468",8),
 ("G469",8),("G470",8),("G471",24),("G472",36),("G473",48),("G474",60),("G475",24),("G476",36),
 ("G477",48),("G478",60)]
t=0;o1={}
for n,s in L1:
    if s>1 and t&1: t+=1
    o1[n]=t; t+=s
O1={n:len(G561)-(o1[n]+s) for n,s in L1}
ENTRANCE_MI=[struct.unpack_from('>6h',G561,O1["G445"]+12*i) for i in range(3)]

def blank(w,h): return [[0]*w for _ in range(h)]
def blit(src,dst,box,sx,sy):
    x1,x2,y1,y2=box
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            if 0<=sy+r<len(src) and 0<=sx+c<len(src[0]) and 0<=y1+r<len(dst) and 0<=x1+c<len(dst[0]):
                dst[y1+r][x1+c]=src[sy+r][sx+c]

# --- the closed entrance, exactly as F439 draws it ---
CLOSED=[r[:] for r in G4]
blit(DOORL,CLOSED,BOX_CLOSEDL,0,0)
blit(DOORR,CLOSED,BOX_CLOSEDR,0,0)

# --- the pre-shifted door frames, as F441 builds them ---
STEPS=[None]*10
STEPS[0]=[r[:] for r in DOORL]; STEPS[4]=[r[:] for r in DOORR]
bx=[0,100,0,160]
for k in (1,2,3):
    STEPS[k]=blank(128,161); blit(STEPS[0],STEPS[k],bx,k<<2,0); bx[1]-=4
bx=[0,127,0,160]
for k in (5,6,7):
    bx[0]+=4
    STEPS[k]=blank(128,161); blit(STEPS[4],STEPS[k],bx,0,0)
# buffer 8: the screen behind the doors, taken from the entrance graphic at y = 30
STEPS[8]=blank(256,161); blit(G4,STEPS[8],BOX_DOORS,0,30)

def open_frames(want):
    L7=BOX_OPENL[:]; R8=BOX_OPENR[:]
    out={}
    for step in range(1,32):
        b9=[r[:] for r in STEPS[8]]
        if L7[1]>=0:
            blit(STEPS[step&3],b9,L7,(step&0xFC)<<2,0); L7[1]-=4
        blit(STEPS[4+(step&3)],b9,R8,(step&3)<<2,0); R8[0]+=4
        if step in want:
            scr=[r[:] for r in G4]
            for r in range(161):
                for c in range(232): scr[30+r][c]=b9[r][c]
            out[step]=scr
    return out
WANT=[1,6,12,18,24,31]
FRAMES=open_frames(WANT)

def toimg(g,pal,scale=1):
    h=len(g); w=len(g[0])
    im=Image.new('RGB',(w,h)); im.putdata([pal[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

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
im=Image.new('RGB',(3260,2400),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the entrance screen",fill=FG,font=f_t)
d.text((40,68),"Two doors on a 320 x 200 backdrop, pre-shifted four ways so they can slide open a pixel at a time - over a five-by-five dungeon built on the stack.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"The screen as it waits",fill=ACC,font=f_sh); Y+=34
S=3
im.paste(toimg(CLOSED,PENT,S),(X,Y))
d.rectangle([X,Y,X+320*S-1,Y+200*S-1],outline=(110,110,128),width=1)
CMDN={200:"ENTER DUNGEON",201:"RESUME",202:"DRAW CREDITS"}
for cmd,x1,x2,y1,y2,btn in ENTRANCE_MI:
    d.rectangle([X+x1*S,Y+y1*S,X+(x2+1)*S-1,Y+(y2+1)*S-1],outline=GREEN,width=3)
    d.text((X+x1*S,Y+(y2+1)*S+3),"%d %s"%(cmd,CMDN[cmd]),fill=GREEN,font=f_l)
d.ellipse([X+251*S-7,Y+51*S-7,X+251*S+7,Y+51*S+7],outline=GOLD,width=3)
d.text((X+300*S,Y+40*S),"the pointer starts here, (251,51)",fill=GOLD,font=f_l)
for nm,bx2,col in (("G010 closed left door",BOX_CLOSEDL,BLUE),("G011 closed right door",BOX_CLOSEDR,VIOLET)):
    d.rectangle([X+bx2[0]*S,Y+bx2[2]*S,X+(bx2[1]+1)*S-1,Y+(bx2[3]+1)*S-1],outline=col,width=2)
Y+=200*S+16
d.text((X,Y),"Graphic 4 is 320 x 200 and covers the whole screen; graphics 2 and 3 are 128 x 161 each, blitted as a",fill=FG,font=f_s); Y+=18
d.text((X,Y),"105-wide and a 127-wide slice into x 0-104 and x 105-231, y 30-190. Palette G020, the only screen that uses it.",fill=FG,font=f_s); Y+=28
LEFTB=Y

X2=1180; Y=118
d.text((X2,Y),"Opening, six of thirty-one steps",fill=ACC,font=f_sh); Y+=34
S2=2
for k,stp in enumerate(WANT):
    gx=X2+(k%3)*(320*S2+30); gy=Y+(k//3)*(200*S2+58)
    im.paste(toimg(FRAMES[stp],PENT,S2),(gx,gy))
    d.rectangle([gx,gy,gx+320*S2-1,gy+200*S2-1],outline=(100,100,116),width=1)
    d.rectangle([gx+BOX_VIEW[0]*S2,gy+(30+BOX_VIEW[2])*S2,gx+(BOX_VIEW[1]+1)*S2-1,gy+(30+BOX_VIEW[3]+1)*S2-1],outline=RED,width=2)
    d.text((gx,gy+200*S2+5),"step %d"%stp,fill=FG,font=f_h)
Y+=2*(200*S2+58)+2
d.text((X2,Y),"The solid red behind the doors is real: graphic 4 fills that whole area with colour 9, pure red in the entrance",fill=RED,font=f_s); Y+=18
d.text((X2,Y),"palette. No player ever sees it, because the 224 x 136 dungeon view is composited over it - the thin outline is",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"G006_Entrance_DungeonView, x 0-223 y 3-138 inside the door buffer. The 3D view is left out here.",fill=DIM,font=f_s); Y+=28
MIDB=Y

X3=1180; Y=MIDB
Y=box(X3,Y,1980,"A five-by-five dungeon on the stack",GOLD,[
 ("The real dungeon is not loaded yet, so F439_xxxx_STARTEND_DrawEntrance builds one as two local",FG,f_s),
 ("variables - unsigned char[25] for the squares and unsigned char*[32] for the column pointers - fills",FG,f_s),
 ("it with wall, carves a corridor, and calls the ordinary dungeon-view renderer at it:",FG,f_s),
 ("",DIM,f_s),
 ("        x = 0  1  2  3  4",BLUE,f_m),
 ("  y = 0     W  W  C  W  W        squares[column * 5 + row]",BLUE,f_m),
 ("  y = 1     W  W  C  W  W        all wall, then squares[10..14] = corridor",BLUE,f_m),
 ("  y = 2     W  C  C  W  W        and squares[7] = corridor",BLUE,f_m),
 ("  y = 3     W  W  C  W  W",BLUE,f_m),
 ("  y = 4     W  W  C  W  W        F128_DUNGEONVIEW_Draw(SOUTH, 2, 0)",BLUE,f_m),
 ("",DIM,f_s),
 ("A corridor running away from the viewer with one side opening two squares in - enough to look like a",FG,f_s),
 ("real dungeon through an opening door, and it costs 57 bytes of stack. ReDMCSB flags one detail as",FG,f_s),
 ("harmless: G269_ps_CurrentMap is pointed at an uninitialised local MAP struct, which is only read when",FG,f_s),
 ("checking whether random ornaments are allowed, and no square here allows them.",FG,f_s)])
RIGHTB=Y

X4=40; Y=LEFTB+10
d.text((X4,Y),"Four copies of each door",fill=ACC,font=f_sh); Y+=34
S3=2
for k in range(8):
    gx=X4+(k%4)*(128*S3+18); gy=Y+(k//4)*(161*S3+30)
    im.paste(toimg(STEPS[k],PENT,S3),(gx,gy))
    d.rectangle([gx,gy,gx+128*S3-1,gy+161*S3-1],outline=(90,90,106),width=1)
    d.text((gx,gy+161*S3+4),"steps[%d]  %s %d px"%(k,"left <-" if k<4 else "right ->",(k&3)*4),fill=DIM,font=f_l)
Y+=2*(161*S3+30)+6
Y=box(X4,Y,4*(128*S3+18)-18,None,FG,[
 ("Graphics 2 and 3 are loaded into steps[0] and steps[4], then each is blitted onto itself three more",FG,f_s),
 ("times at 4, 8 and 12 pixels of offset. During the animation the step number picks the sub-shift with",FG,f_s),
 ("step & 3 and the whole-word part with (step & 0xFC) << 2, so the door moves exactly four pixels per",FG,f_s),
 ("frame without a single shift at run time. Thirty-one frames, four pixels each: 124 pixels of travel.",FG,f_s),
 ("",DIM,f_s),
 ("The composite is built in steps[9], a 256 x 161 scratch buffer, and copied to the screen by an inline",FG,f_s),
 ("movem loop that moves 112 bytes plus four odd bytes per line - 232 pixels, the exact door width.",FG,f_s)])
LEFTB2=Y

YY=max(RIGHTB,LEFTB2)+24
d.text((X4,YY),"What the three buttons do",fill=ACC,font=f_sh); YY+=34
YY=box(X4,YY,1080,None,FG,[
 ("  200  ENTRANCE_ENTER_DUNGEON   x 244-298  y  45-58",BLUE,f_m),
 ("  201  ENTRANCE_RESUME          x 244-298  y  76-93",BLUE,f_m),
 ("  202  ENTRANCE_DRAW_CREDITS    x 248-293  y 187-199",BLUE,f_m),
 ("",DIM,f_s),
 ("The credits button is the only one that comes back: F441 loops around DrawEntrance until the",FG,f_s),
 ("command is something other than 202. Graphic 5 stays up for 1800 vertical blanks - 36 seconds",FG,f_s),
 ("at 50 Hz - or until any click or key, then the entrance is redrawn from scratch.",FG,f_s),
 ("",DIM,f_s),
 ("Either way a switch click plays and a 20-tick delay follows. But the doors only open for a NEW",FG,f_s),
 ("game: command 200 sets G298_B_NewGame to C001_MODE_LOAD_DUNGEON = 1, command 201 sets it to",FG,f_s),
 ("C000_MODE_LOAD_SAVED_GAME = 0, and the call is guarded by if (G298_B_NewGame). Resuming a saved",FG,f_s),
 ("game skips the animation entirely. Every third frame of an opening plays the door rattle again.",FG,f_s),
 ("",DIM,f_s),
 ("BUG0_71 is annotated on the Vsync in that loop: the doors open too fast on a quick machine,",RED,f_s),
 ("because one Vsync per frame is the only thing limiting the speed.",RED,f_s)])
YY+=16
YY=box(X4,YY,1080,"The two sound constants are crossed",RED,[
 ("  C534_GRAPHIC_SOUND_DOOR_RATTLE  534        loaded into  ..._Sound01Switch",BLUE,f_m),
 ("  C535_GRAPHIC_SOUND_SWITCH       535        loaded into  ..._Sound02DoorRattle",BLUE,f_m),
 ("",DIM,f_s),
 ("G060_as_Graphic562_Sounds settles it: sound 1, C01_SOUND_SWITCH, uses graphic 534, and sound 2,",FG,f_s),
 ("C02_SOUND_DOOR_RATTLE, uses graphic 535. So the two constant names in DEFS.H are the wrong way",FG,f_s),
 ("round, and the entrance code is correct precisely because it uses them crossed.",FG,f_s)])

# credits + title
gx=1180; gy=YY-  (YY-max(RIGHTB,LEFTB2)) + 0
gy=max(RIGHTB,LEFTB2)+24
d.text((gx,gy),"The other two full-screen graphics",fill=ACC,font=f_sh); gy+=34
S4=3
for k,(g,pal,lab) in enumerate(((G5,PTIT,"graphic 5, the credits - command 202 shows it and returns here"),
                                (G1,PTIT,"graphic 1, the title screen"))):
    px2=gx+k*(320*S4+40)
    im.paste(toimg(g,pal,S4),(px2,gy))
    d.rectangle([px2,gy,px2+320*S4-1,gy+200*S4-1],outline=(100,100,116),width=1)
    d.text((px2,gy+200*S4+6),lab,fill=DIM,font=f_s)

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("entrance_screen.png"); print("ok",im.size)
