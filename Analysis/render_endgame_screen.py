import sys, os, struct, csv
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings as T
import dmchampions as C
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PALS=palettes_from_item562(items,st,un)
P0=[st_to_rgb(c) for c in PALS[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return w,h,[[px[r*stride+c] for c in range(w)] for r in range(h)]
FONT=raw(557)
_,_,THEEND=grid(6)
_,_,MIRROR=grid(208)
_,_,PORTRAITS=grid(26)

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
def B(i): return list(struct.unpack_from('>4h',G562,O["G%03d"%i]))
BOX_END,BOX_RO,BOX_RI,BOX_MIRROR,BOX_PORT = B(12),B(13),B(14),B(15),B(16)

def blank(w=320,h=200,c=0): return [[c]*w for _ in range(h)]
def blit(src,dst,box,sx=0,sy=0,transp=None):
    x1,x2,y1,y2=box
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            if 0<=sy+r<len(src) and 0<=sx+c<len(src[0]) and 0<=y1+r<len(dst) and 0<=x1+c<len(dst[0]):
                v=src[sy+r][sx+c]
                if transp is not None and v==transp: continue
                dst[y1+r][x1+c]=v
def fill(dst,box,col):
    x1,x2,y1,y2=box
    for r in range(y1,y2+1):
        for c in range(x1,x2+1):
            if 0<=r<len(dst) and 0<=c<len(dst[0]): dst[r][c]=col
def put(dst,x,y,col,bg,s,scroll=False):
    y-=4
    for ch in s:
        c=ord(ch)
        if scroll and 65<=c<=90: c-=64      # F443: same font as scrolls
        for r in range(6):
            b=FONT[r*128+c]
            for k in range(5):
                if 0<=y+r<len(dst) and 0<=x+k<len(dst[0]): dst[y+r][x+k]=col if (b>>(4-k))&1 else bg
        x+=6

# ---------- the death screen ----------
DEATH1=blank(); blit(THEEND,DEATH1,BOX_END)
DEATH2=[r[:] for r in DEATH1]
fill(DEATH2,BOX_RO,1); fill(DEATH2,BOX_RI,0)
put(DEATH2,110,154,4,0,"RESTART THIS GAME")
def dpal(restart):
    p=[0x002]*16; p[15]=0x777
    if restart: p[1]=0x437; p[4]=0x777
    return [st_to_rgb(c) for c in p]

# ---------- the victory screen ----------
SKILLLEVELS=["NEOPHYTE","NOVICE","APPRENTICE","JOURNEYMAN","CRAFTSMAN","ARTISAN","ADEPT",
             "EXPERT","` MASTER","a MASTER","b MASTER","c MASTER","d MASTER","e MASTER","ARCHMASTER"]
BASESKILLS=["FIGHTER","NINJA","PRIEST","WIZARD"]
HID=["Swing","Thrust","Club","Parry","Steal","Fight","Throw","Shoot",
     "Identify","Heal","Influence","Defend","Fire","Air","Earth","Water"]
def level(exp):
    l=1
    while exp>=500: exp>>=1; l+=1
    return l
d0=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
mirrors={}; champs={}
for mi,x,y,s,cell,tt,ti in w0.things():
    if mi['level']!=0: continue
    if tt==3:
        v=struct.unpack_from('>H',w0.d,w0.thingOff[3]+8*ti+2)[0]
        if (v&0x7F)==127: mirrors[(x,y)]=v>>7
    if tt==2:
        try: champs[(x,y)]=C.parse(d0.decode(d0.texts()[ti][3],'scroll'))
        except Exception: pass
BYINDEX={}
for (mx,my),idx in mirrors.items():
    best=min(champs,key=lambda p:abs(p[0]-mx)+abs(p[1]-my))
    if abs(best[0]-mx)+abs(best[1]-my)<=1: BYINDEX[idx]=champs[best]
PARTY=[1,2,0,18]                                  # HALK, SYRA, ELIJA, TIGGY
def base_levels(rec):
    out=[]
    for b in range(4):
        exp=sum(125<<rec[HID[b*4+k]] if rec[HID[b*4+k]]>0 else 0 for k in range(4))
        out.append(level(exp))
    return out
VICT=blank(c=12)
mb=BOX_MIRROR[:]; pb=BOX_PORT[:]
LINES=[]
for i,pi in enumerate(PARTY):
    rec=BYINDEX[pi]; y=i*48
    blit(MIRROR,VICT,mb,0,0,transp=10)
    blit(PORTRAITS,VICT,pb,(pi&7)<<5,(pi>>3)*29,transp=1)
    y+=14
    put(VICT,87,y,9,12,rec['Name'],scroll=True)
    x=6*len(rec['Name'])+87
    if rec['Title'] and rec['Title'][0] not in ',;-': x+=6
    put(VICT,x,y,9,12,rec['Title'],scroll=True); y+=1
    for b,lv in enumerate(base_levels(rec)):
        if lv==1: continue
        y+=8
        put(VICT,105,y,13,12,SKILLLEVELS[lv-2]+" "+BASESKILLS[b],scroll=True)
        LINES.append((rec['Name'],SKILLLEVELS[lv-2]+" "+BASESKILLS[b]))
    mb[2]+=48; mb[3]+=48; pb[2]+=48; pb[3]+=48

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
im=Image.new('RGB',(2820,2300),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the endgame screens",fill=FG,font=f_t)
d.text((40,68),"F444_AA29_STARTEND_Endgame draws one of two completely different screens, and both of them end in an infinite loop.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"If the party dies",fill=ACC,font=f_sh); Y+=34
S=3
for k,(g,pal2,lab) in enumerate(((DEATH1,dpal(False),"THE END, colour 15 white on dark blue"),
                                 (DEATH2,dpal(True),"after 300 ticks, if a saved game exists"))):
    gx=X; gy=Y+k*(200*S+42)
    im.paste(toimg(g,pal2,S),(gx,gy))
    d.rectangle([gx,gy,gx+320*S-1,gy+200*S-1],outline=(100,100,116),width=1)
    d.text((gx,gy+200*S+6),lab,fill=DIM,font=f_s)
    if k==1:
        for bx2,col,l2 in ((BOX_RO,GREEN,"G013 outer, DARK_GRAY"),(BOX_RI,BLUE,"G014 inner, BLACK")):
            d.rectangle([gx+bx2[0]*S,gy+bx2[2]*S,gx+(bx2[1]+1)*S-1,gy+(bx2[3]+1)*S-1],outline=col,width=2)
            d.text((gx+bx2[0]*S+(0 if col is GREEN else 260),gy+(bx2[3]+1)*S+6),l2,fill=col,font=f_l)
    else:
        d.rectangle([gx+BOX_END[0]*S,gy+BOX_END[2]*S,gx+(BOX_END[1]+1)*S-1,gy+(BOX_END[3]+1)*S-1],outline=GOLD,width=2)
        d.text((gx+BOX_END[0]*S-60,gy+(BOX_END[3]+1)*S+6),"G012, graphic 6, 80 x 14 at (120,95)",fill=GOLD,font=f_l)
Y+=2*(200*S+42)+18
Y=box(X,Y,320*S,"The sequence",VIOLET,[
 ("  SOUND_RequestPlay(C06_SOUND_SCREAM, ..., PLAY_IMMEDIATELY)   then Delay(240)",BLUE,f_m),
 ("  darken both palettes over 8 vertical blanks, or fade to blank",BLUE,f_m),
 ("  clear the screen, blit graphic 6 into G012, fade up with only colour 15 white",BLUE,f_m),
 ("  Delay(300)",BLUE,f_m),
 ("  if RestartGameAllowed: draw the button, set colour 1 pink and colour 4 white,",BLUE,f_m),
 ("                         install G446_..._PrimaryMouseInput_RestartGame (command 215),",BLUE,f_m),
 ("                         and wait 600 vertical blanks for a click",BLUE,f_m),
 ("  otherwise, or on timeout: fade out, expand the credits, then for(;;);",BLUE,f_m),
 ("",DIM,f_s),
 ("The button is two nested FillBox calls - dark grey 103-217 x 145-159 with a black 105-215 x 147-157",FG,f_s),
 ("inside it - and the text at (110, 154) in colour 4. Nothing here is a bitmap. The single click region",FG,f_s),
 ("covers the whole outer box.",FG,f_s),
 ("",DIM,f_s),
 ("Twelve seconds at 50 Hz to decide, and then the credits come up and the program stops in an infinite",FG,f_s),
 ("loop. CSB 2.0 added a way back out; Dungeon Master has none.",RED,f_s)])
LEFTB=Y

X2=1060; Y=118
d.text((X2,Y),"If you win",fill=ACC,font=f_sh); Y+=34
S2=3
im.paste(toimg(VICT,P0,S2),(X2,Y))
d.rectangle([X2,Y,X2+320*S2-1,Y+200*S2-1],outline=(100,100,116),width=1)
mb2=BOX_MIRROR[:]; pb2=BOX_PORT[:]
for i in range(4):
    d.rectangle([X2+mb2[0]*S2,Y+mb2[2]*S2,X2+(mb2[1]+1)*S2-1,Y+(mb2[3]+1)*S2-1],outline=VIOLET,width=1)
    mb2[2]+=48; mb2[3]+=48
Y+=200*S2+16
d.text((X2,Y),"Champions as recruited from the Hall - a real winning party would carry far higher levels. Everything",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"here is drawn in the scroll face: F443_xxxx_STARTEND_EndgamePrintString subtracts 64 from every A-Z.",fill=FG,font=f_s); Y+=28
Y=box(X2,Y,320*S2,"What the winning screen is made of",GREEN,[
 ("  FillBitmap(screen, C12_COLOR_DARKEST_GRAY, 320 x 200)",BLUE,f_m),
 ("  per champion, 48 pixels apart:",BLUE,f_m),
 ("    graphic 208 into G015, transparency C10_COLOR_FLESH",BLUE,f_m),
 ("    Champion->Portrait into G016, transparency C01_COLOR_DARK_GRAY",BLUE,f_m),
 ("    name and title at y = index * 48 + 14, C09_COLOR_GOLD",BLUE,f_m),
 ("    each base skill above level 1 at x 105, +8 each, LIGHTEST_GRAY",BLUE,f_m),
 ("  FadeToPalette(the saved top and bottom palette)",BLUE,f_m),
 ("  for(;;);",RED,f_m),
 ("",DIM,f_s),
 ("No credits, no restart button, no way out. Winning Dungeon Master ends with the machine sitting in a",FG,f_s),
 ("hard infinite loop and the player reaching for the power switch.",FG,f_s),
 ("",DIM,f_s),
 ("The skill levels use MASK0x4000_IGNORE_OBJECT_MODIFIERS and MASK0x8000_IGNORE_TEMPORARY_EXPERIENCE, so",FG,f_s),
 ("the Firestaff in someone's hand does not inflate the final tally.",FG,f_s)])
MIDB=Y

X3=2080; Y=118
d.text((X3,Y),"The fifteen skill-level names",fill=ACC,font=f_sh); Y+=34
SR=6
strip=blank(80,7*15+4,12)
for k,nm in enumerate(SKILLLEVELS):
    put(strip,2,7*k+9,13 if k<8 else 9,12,nm,scroll=True)
im.paste(toimg(strip,P0,SR),(X3,Y))
d.rectangle([X3,Y,X3+80*SR-1,Y+len(strip)*SR-1],outline=(100,100,116),width=1)
for k in range(15):
    d.text((X3+80*SR+14,Y+(7*k+1)*SR),"level %2d"%(k+2),fill=DIM,font=f_l)
Y+=len(strip)*SR+16
Y=box(X3,Y,660,None,FG,[
 ("Levels 10 to 15 are stored as \"` MASTER\", \"a MASTER\"",FG,f_s),
 ("... \"e MASTER\". EndgamePrintString only touches A-Z,",FG,f_s),
 ("so those leading characters - ASCII 96 to 101 - go",FG,f_s),
 ("through untouched and land in the symbol region of",FG,f_s),
 ("graphic 557. They are the six power runes from the",FG,f_s),
 ("spell area: LO, UM, ON, EE, PAL, MON, used here as",FG,f_s),
 ("tier markers on the word MASTER. Level 16 is",FG,f_s),
 ("ARCHMASTER and has no rune.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("endgame_screen.png"); print("ok",im.size)
