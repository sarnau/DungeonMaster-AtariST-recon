import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
w1,h1,stride,px,_=expand(raw(1))
TITLE=[[px[r*stride+c] for c in range(w1)] for r in range(h1)]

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
BOX_SBDEST,BOX_SBSRC,BOX_PRESENTS = B(3),B(4),B(5)

# the palette F437 builds, stage by stage
def pal(stage):
    p=[0x002]*16
    if stage>=1: p[15]=0x777
    if stage>=2: p[15]=0x002
    if stage>=3:
        p[3]=0x541; p[4]=0x421; p[5]=0x651; p[6]=0x531; p[8]=0x772; p[15]=0x700
        p[10]=0x002; p[12]=0x002
    if stage>=4: p[10]=0x000; p[12]=0x700
    return [st_to_rgb(c) for c in p]
P_PRESENTS,P_ZOOM,P_FINAL=pal(1),pal(3),pal(4)

def blank(w,h): return [[0]*w for _ in range(h)]
def blit(src,dst,box,sx,sy,transp=None):
    x1,x2,y1,y2=box
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            if 0<=sy+r<len(src) and 0<=sx+c<len(src[0]) and 0<=y1+r<len(dst) and 0<=x1+c<len(dst[0]):
                v=src[sy+r][sx+c]
                if transp is not None and v==transp: continue
                dst[y1+r][x1+c]=v
def shrink(src,sw,sh,dw,dh):
    out=blank(dw,dh)
    for r in range(dh):
        sy=(r*sh)//dh
        for c in range(dw):
            out[r][c]=src[sy][(c*sw)//dw]
    return out

# 1. the PRESENTS frame
FR_PRESENTS=blank(320,200)
blit(TITLE,FR_PRESENTS,BOX_PRESENTS,0,137)
# 2. the eighteen zoom steps, built exactly as F437 builds them
STEPS=[];COORD=[]
dh,dw=12,48
for k in range(18):
    STEPS.append(shrink(TITLE,320,80,dw,dh))
    x1=(320-dw)//2; y1=(160-dh)//2
    COORD.append((x1,x1+dw-1,y1,y1+dh-1))
    dh+=4; dw+=16
def zoom_frame(k):
    f=blank(320,200)
    blit(STEPS[k],f,list(COORD[k]),0,0)
    return f
# 3. the final screen: full-size title plus the 'MASTER' strip
SB=blank(320,57); blit(TITLE,SB,[0,319,0,56],0,80)
FR_FINAL=zoom_frame(17)
blit(SB,FR_FINAL,BOX_SBDEST,0,0,transp=0)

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
im=Image.new('RGB',(3100,2200),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the title screen",fill=FG,font=f_t)
d.text((40,68),"One 320 x 200 bitmap, eighteen pre-shrunk copies of its top half, page flipping, and a palette that reveals the picture in three stages.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"Graphic 1, and the three pieces taken out of it",fill=ACC,font=f_sh); Y+=34
S=3
im.paste(toimg(TITLE,P_FINAL,S),(X,Y))
d.rectangle([X,Y,X+320*S-1,Y+200*S-1],outline=(110,110,128),width=1)
for y1,y2,lab,col in ((0,79,"rows 0-79   the word that zooms",GOLD),
                      (80,136,"rows 80-136   G004 source, becomes the MASTER strip",VIOLET),
                      (137,152,"rows 137-152   G005 source, FTL GAMES PRESENTS",GREEN)):
    d.rectangle([X,Y+y1*S,X+320*S-1,Y+(y2+1)*S-1],outline=col,width=3)
    d.text((X+6,Y+y1*S+4),lab,fill=col,font=f_l)
Y+=200*S+14
d.text((X,Y),"Shown in the final palette. Rows 153-199 are never used.",fill=DIM,font=f_s); Y+=28
Y=box(X,Y,320*S,"The palette does the reveal",BLUE,[
 ("  all 16 entries = 0x002, dark blue          the screen is a flat colour",BLUE,f_m),
 ("  [15] = 0x777 white                         FTL GAMES PRESENTS appears",BLUE,f_m),
 ("  [15] = 0x002                               and disappears again",BLUE,f_m),
 ("  [3] 0x541  [4] 0x421  [5] 0x651",BLUE,f_m),
 ("  [6] 0x531  [8] 0x772  [15] 0x700           the zoom colours; 10 and 12 stay dark blue",BLUE,f_m),
 ("  [10] = 0x000  [12] = 0x700 red             the MASTER strip appears",BLUE,f_m),
 ("",DIM,f_s),
 ("Nothing is erased between stages. The PRESENTS line is drawn once in colour 15 and then hidden by",FG,f_s),
 ("setting colour 15 back to the background, and the MASTER strip is blitted before its two colours",FG,f_s),
 ("exist. Every transition is F436_xxxx_STARTEND_FadeToPalette walking the RGB components one step at",FG,f_s),
 ("a time, so all of it cross-fades.",FG,f_s)])
LEFTB=Y

X2=1060; Y=118
d.text((X2,Y),"Eighteen pre-shrunk copies, page flipped",fill=ACC,font=f_sh); Y+=34
S2=2
def croprows(g,y1,y2): return [r[:] for r in g[y1:y2+1]]
SHOW=[0,2,4,6,9,12,14,16,17]
CH=100
for k,idx in enumerate(SHOW):
    gx=X2+(k%3)*(320*S2+24); gy=Y+(k//3)*(CH*S2+42)
    im.paste(toimg(croprows(zoom_frame(idx),30,30+CH-1),P_ZOOM,S2),(gx,gy))
    d.rectangle([gx,gy,gx+320*S2-1,gy+CH*S2-1],outline=(90,90,106),width=1)
    x1,x2,y1,y2=COORD[idx]
    d.text((gx,gy+CH*S2+5),"step %2d   %d x %d"%(idx,x2-x1+1,y2-y1+1),fill=FG,font=f_l)
Y+=3*(CH*S2+42)+6
d.text((X2,Y),"cropped to screen rows 30-129; the frames are full 320 x 200 screens",fill=DIM,font=f_l); Y+=24
Y=box(X2,Y,3*(320*S2+24)-24,None,FG,[
 ("F129_szzz_VIDEO_BlitShrinkWithPaletteChanges reduces the top 320 x 80 of the title eighteen times, from",FG,f_s),
 ("48 x 12 up to 320 x 80 in steps of 16 across and 4 down, and each result is kept. Every copy is centred",FG,f_s),
 ("with X1 = (320 - width) / 2 and Y1 = (160 - height) / 2, so the whole set grows out of the same point.",FG,f_s),
 ("",DIM,f_s),
 ("  for k in 0..17:  Vsync()",BLUE,f_m),
 ("                   Blit(step[k], screens[k & 1], coordinates[k], ...)",BLUE,f_m),
 ("                   Setscreen(NO_CHANGE, screens[k & 1], NO_RESOLUTION_CHANGE)",BLUE,f_m),
 ("",DIM,f_s),
 ("Two buffers, alternating: one is on screen while the next is drawn into the other, and Setscreen moves",FG,f_s),
 ("the physical screen base. Neither buffer is ever cleared during the loop - each step is strictly larger",FG,f_s),
 ("than the one two steps before, so it covers it completely.",FG,f_s)])
MIDB=Y

X3=1060; Y=MIDB+18
d.text((X3,Y),"What the sequence actually shows",fill=ACC,font=f_sh); Y+=34
S3=2
for k,(g,pal2,lab) in enumerate(((FR_PRESENTS,P_PRESENTS,"FTL GAMES PRESENTS, colour 15 white on dark blue"),
                                 (zoom_frame(17),P_ZOOM,"the zoom finished - 10 and 12 still dark blue"),
                                 (FR_FINAL,P_FINAL,"[10] black, [12] red: MASTER appears"))):
    gx=X3+k*(320*S3+30)
    im.paste(toimg(g,pal2,S3),(gx,Y))
    d.rectangle([gx,Y,gx+320*S3-1,Y+200*S3-1],outline=(100,100,116),width=1)
    d.text((gx,Y+200*S3+6),lab,fill=DIM,font=f_s)
Y+=200*S3+34
RIGHTB=Y

X4=40; Y=LEFTB+18
Y=box(X4,Y,980,"133 056 bytes, or no title at all",RED,[
 ("  if (AvailableHeapMemoryByteCount < 5004 + 133056) return;",BLUE,f_m),
 ("",DIM,f_s),
 ("F437_xxxx_STARTEND_DrawTitle opens with that test and simply gives up if the heap is short - the game",FG,f_s),
 ("goes straight to the entrance with no title sequence at all. The 133 056 bytes hold the title bitmap",FG,f_s),
 ("(32 000), the MASTER strip (9 120), all eighteen zoom steps, and 256 bytes of slack.",FG,f_s),
 ("",DIM,f_s),
 ("That slack is not padding for its own sake:",FG,f_s),
 ("",DIM,f_s),
 ("  Bitmap_TitleSteps += 256;",BLUE,f_m),
 ("  Bitmap_TitleSteps &= 0xFFFFFF00;",BLUE,f_m),
 ("",DIM,f_s),
 ("The Atari ST's video base register only has byte resolution above bit 8, so a screen buffer has to",FG,f_s),
 ("start on a 256-byte boundary. The title bitmap doubles as the second page-flip buffer, so the whole",FG,f_s),
 ("allocation is rounded up to one.",FG,f_s)])
Y+=16
Y=box(X4,Y,980,"BUG0_71 again",GOLD,[
 ("The only thing pacing the sequence is one Vsync per zoom step and one at the end. On a fast machine",FG,f_s),
 ("the finished title is replaced by the entrance almost immediately - the same annotation the entrance",FG,f_s),
 ("doors carry.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("title_screen.png"); print("ok",im.size)
