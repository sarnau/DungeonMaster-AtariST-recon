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
_gc={}
def gfx(i):
    if i not in _gc:
        w,h,stride,px,_=expand(raw(i)); _gc[i]=(w,h,stride,px)
    return _gc[i]
FONT=raw(557)

# ---------- graphic 562 (reverse declaration order) ----------
G=raw(562)
LAY=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030_SlotBoxes",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[
 ("G038",76),("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),
 ("G045",16),("G046_ChampionColor",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),
 ("G052",2),("G053",6),("G054_IconBoxes",32),("G055_BarMasks",48),("G056_BarOffsets",24),
 ("G057",60),("G058",2),("G059",7),("G060",176),("G061",8),("G062",8),("G063",8),("G064",16),
 ("G065",16),("G066",2)]
t=0;_o={}
for n,s in LAY:
    if s>1 and t&1: t+=1
    _o[n]=t; t+=s
assert t==len(G)
O={n:len(G)-(_o[n]+s) for n,s in LAY}
SLOTBOX=[struct.unpack_from('>3h',G,O["G030_SlotBoxes"]+6*i) for i in range(46)]
CCOL=list(G[O["G046_ChampionColor"]:O["G046_ChampionColor"]+4])
ICONBOX=struct.unpack_from('>16h',G,O["G054_IconBoxes"])
BMASK=struct.unpack_from('>24H',G,O["G055_BarMasks"])
BOFF=struct.unpack_from('>12H',G,O["G056_BarOffsets"])

# ---------- a 320 x 33 slice of the screen ----------
SW,SH=320,33
def newscr(): return [[0]*SW for _ in range(SH)]
scr=newscr()
def blit(gi,x,y,transp=None,sx=0,sy=0,w=None,h=None,dst=None):
    dst=dst if dst is not None else scr
    gw,gh,stride,px=gfx(gi)
    w=w if w is not None else gw; h=h if h is not None else gh
    for r in range(h):
        for c in range(w):
            v=px[(sy+r)*stride+sx+c]
            if transp is not None and v==transp: continue
            if 0<=y+r<SH and 0<=x+c<SW: dst[y+r][x+c]=v
def fill(x1,y1,x2,y2,col,dst=None):
    dst=dst if dst is not None else scr
    for r in range(y1,y2+1):
        for c in range(x1,x2+1):
            if 0<=r<SH and 0<=c<SW: dst[r][c]=col
def text(x,y,col,bg,s,dst=None):
    dst=dst if dst is not None else scr
    y-=4                                    # F040_aacZ_TEXT_Print: subq.w #4,D0
    for ch in s:
        c=ord(ch)
        for r in range(6):
            b=FONT[r*128+c]
            for k in range(5):
                if 0<=y+r<SH and 0<=x+k<SW:
                    dst[y+r][x+k]=col if (b>>(4-k))&1 else bg
        x+=6
def icon(idx,x,y,dst=None):
    ICONFIRST=(0,32,64,96,128,160,192)
    k=0
    while k<7 and ICONFIRST[k]<=idx: k+=1
    k-=1
    blit(42+k,x,y,None,((idx-ICONFIRST[k])&15)<<4,(idx-ICONFIRST[k])&0x0FF0,16,16,dst)
def bars(ci,heights,dst=None):
    dst=dst if dst is not None else scr
    for b in range(3):
        m1,m2=BMASK[(ci*3+b)*2],BMASK[(ci*3+b)*2+1]
        x0=(BOFF[ci*3+b]%160)//8*16
        xs=[x0+k for k in range(16) if (m1>>(15-k))&1]+[x0+16+k for k in range(16) if (m2>>(15-k))&1]
        for li in range(25):                 # D1 = 24 down to 0, one line each, top first
            y=2+li
            on = heights[b] > (24-li)
            for x in xs:
                if 0<=y<SH: dst[y][x]= CCOL[ci] if on else 12

PARTY=[("HALK","THE BARBARIAN",1,90,90,75,75,0,0),
       ("SYRA","CHILD OF NATURE",2,53,53,72,72,15,15),
       ("ELIJA","LION OF YAITOPYA",0,60,60,58,58,22,22),
       ("TIGGY","TAMAL",18,25,25,45,45,35,35)]
def barheight(cur,mx):
    if cur<=0: return 0
    v=(cur*1024*25)//mx
    return (v>>10)+(1 if v&0x3FF else 0)
def draw_party(dst,inventory=-1,dead=-1,border=None):
    for i,(nm,ti,pi,hc,hm,sc,sm,mc,mm) in enumerate(PARTY):
        x0=i*69
        if i==dead:
            blit(8,x0,0,None,0,0,67,29,dst)
            text(x0+1,5,13,1,nm,dst)
            continue
        fill(x0,0,x0+66,28,12,dst)
        if border is not None:
            blit(border,x0,0,10,0,0,67,29,dst)
        if i==inventory:
            blit(26,x0+7,0,None,(pi&7)<<5,(pi>>3)*29,32,29,dst)
        else:
            fill(x0,0,x0+42,6,1,dst)
            text(x0+1,5,9 if i==0 else 13,1,nm,dst)
            for s in (0,1):
                sb=SLOTBOX[2*i+s]
                blit(33,sb[0]-1,sb[1]-1,12,0,0,18,18,dst)
                icon(212+(s<<1),sb[0],sb[1],dst)
        bars(i,[barheight(hc,hm),barheight(sc,sm),barheight(mc,mm) if mm else 0],dst)
    for i in range(len(PARTY)):
        b=ICONBOX[i*4:i*4+4]
        fill(b[0],b[2],b[1],b[3],CCOL[i],dst)
        blit(28,b[0],b[2],12,0,0,19,14,dst)   # M26(Direction, partyDirection) = 0 while facing forward
def toimg(dst):
    im=Image.new('RGB',(SW,SH)); im.putdata([PAL[dst[y][x]] for y in range(SH) for x in range(SW)]); return im
A=newscr(); draw_party(A)
B=newscr(); draw_party(B,inventory=1)
C=newscr(); draw_party(C,dead=2)
D=newscr(); draw_party(D,border=37)
IMA,IMB,IMC,IMD=toimg(A),toimg(B),toimg(C),toimg(D)

# ================= poster =================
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
im=Image.new('RGB',(3020,2400),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the champion status boxes",fill=FG,font=f_t)
d.text((40,68),"Four boxes 69 pixels apart across the top 29 scanlines. Everything here is drawn straight to the logical screen - the status boxes never go through the viewport bitmap.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
S=4
for lab,img in (("The party bar as the game draws it - HALK is the leader, so his name is gold",IMA),
                ("SYRA's inventory is open: her box becomes a 32 x 29 portrait, name and hands move into the panel",IMB),
                ("ELIJA is dead: graphic 8 replaces the whole box, and only the name survives",IMC),
                ("With a party shield up: graphic 37 is blitted over every box with C10_COLOR_FLESH transparent",IMD)):
    d.text((X,Y),lab,fill=FG,font=f_s); Y+=22
    im.paste(img.resize((SW*S,SH*S),Image.NEAREST),(X,Y))
    d.rectangle([X,Y,X+SW*S-1,Y+SH*S-1],outline=(110,110,128),width=1)
    Y+=SH*S+20
d.text((X,Y-6),"320 x 33 of the real screen, at 4x. Party: HALK, SYRA, ELIJA, TIGGY, straight out of the Hall of Champions.",fill=DIM,font=f_s)
Y+=22
LEFT_TOP=Y

# annotated single box
d.text((X,Y),"One box, measured",fill=ACC,font=f_sh); Y+=34
S2=9
one=newscr()
fill(0,0,66,28,12,one)
fill(0,0,42,6,1,one)
text(1,5,9,1,"HALK",one)
for s in (0,1):
    sb=SLOTBOX[s]; blit(33,sb[0]-1,sb[1]-1,12,0,0,18,18,one); icon(212+(s<<1),sb[0],sb[1],one)
bars(0,[25,24,0],one)
oneim=Image.new('RGB',(70,30)); oneim.putdata([PAL[one[y][x]] for y in range(30) for x in range(70)])
im.paste(oneim.resize((70*S2,30*S2),Image.NEAREST),(X,Y))
d.rectangle([X,Y,X+70*S2-1,Y+30*S2-1],outline=(110,110,128),width=1)
ann=[(0,0,43,7,"name box, DARK_GRAY fill, text at x+1 y+5",GOLD),
     (3,9,18,18,"slot box 0, READY HAND",GREEN),
     (23,9,18,18,"slot box 1, ACTION HAND",GREEN),
     (46,2,4,25,"health",RED),(53,2,4,25,"stamina",RED),(60,2,4,25,"mana",RED)]
for ax,ay,aw,ah,lab,col in ann:
    d.rectangle([X+ax*S2,Y+ay*S2,X+(ax+aw)*S2-1,Y+(ay+ah)*S2-1],outline=col,width=2)
Y+=30*S2+14
for ax,ay,aw,ah,lab,col in ann:
    d.rectangle([X,Y+3,X+12,Y+15],fill=col); d.text((X+18,Y),"x %d..%d  y %d..%d   %s"%(ax,ax+aw-1,ay,ay+ah-1,lab),fill=FG,font=f_s); Y+=20
Y+=10
Y=box(X,Y,70*S2,None,FG,[
 ("Box i covers x = i * 69 to i * 69 + 66, y = 0 to 28. Four boxes end at x = 277; the last 42 columns hold the",FG,f_s),
 ("four party-position icons. The hand slot boxes are entries 0 to 7 of the same G030 table the inventory uses,",FG,f_s),
 ("at x = i * 69 + 4 and + 24 - the only difference is that these go to the screen at byte width 160 instead of",FG,f_s),
 ("to the viewport at 112.",FG,f_s)])
Y+=26
d.text((X,Y),"The party-position icons, and a trick",fill=ACC,font=f_sh); Y+=34
d.text((X,Y),"G054 puts four 19 x 14 boxes in the last 42 columns: (281,0) (301,0) (301,15) (281,15) - the same 2 x 2 as the",fill=FG,font=f_s); Y+=18
d.text((X,Y),"party formation. Which box a champion gets is M26_CHAMPION_ICON_INDEX(Cell, partyDirection); which of the four",fill=FG,font=f_s); Y+=18
d.text((X,Y),"cells of graphic 28 is drawn there is M26(Champion->Direction, partyDirection) - normally 0 for everyone.",fill=FG,font=f_s); Y+=28
S5=7
gw5,gh5,stride5,px5=gfx(28)
d.text((X,Y),"graphic 28, 80 x 14, four 19-pixel cells",fill=DIM,font=f_l); Y+=18
for i in range(4):
    gx=X+i*(19*S5+18)
    sub=Image.new('RGB',(19,14))
    sub.putdata([(190,60,60) if px5[r*stride5+i*19+c]==12 else PAL[px5[r*stride5+i*19+c]] for r in range(14) for c in range(19)])
    im.paste(sub.resize((19*S5,14*S5),Image.NEAREST),(gx,Y))
    d.rectangle([gx,Y,gx+19*S5-1,Y+14*S5-1],outline=(90,90,106),width=1)
d.text((X+4*(19*S5+18)+6,Y+8),"colour 12 in red -",fill=RED,font=f_l)
d.text((X+4*(19*S5+18)+6,Y+26),"that is the whole figure",fill=RED,font=f_l)
Y+=14*S5+22
d.text((X,Y),"as drawn: fill the box with the champion colour, then blit with 12 transparent",fill=DIM,font=f_l); Y+=18
for i in range(4):
    gx=X+i*(19*S5+18)
    sub=Image.new('RGB',(19,14))
    sub.putdata([PAL[CCOL[i]] if px5[r*stride5+i*19+c]==12 else PAL[px5[r*stride5+i*19+c]] for r in range(14) for c in range(19)])
    im.paste(sub.resize((19*S5,14*S5),Image.NEAREST),(gx,Y))
    d.rectangle([gx,Y,gx+19*S5-1,Y+14*S5-1],outline=(90,90,106),width=1)
    d.text((gx,Y+14*S5+4),["facing forward","turned right","turned back","turned left"][i],fill=DIM,font=f_l)
Y+=14*S5+26
Y=box(X,Y,70*S2,None,FG,[
 ("The figure itself is painted in C12_COLOR_DARKEST_GRAY - the colour the blit treats as transparent. So the",FG,f_s),
 ("body is never drawn at all: the box is filled with G046_auc_Graphic562_ChampionColor first, and the figure",FG,f_s),
 ("is the hole the champion's colour shows through. Only the head, the hand and the weapon are real pixels.",FG,f_s),
 ("One 80 x 14 bitmap gives four differently-coloured figures with no palette work. The colours above are the",FG,f_s),
 ("four party slots - green, yellow, red, blue - not the four facings.",FG,f_s),
 ("",DIM,f_s),
 ("Cell and Direction both rotate by the same delta when the party turns, so M26 cancels the rotation out and",FG,f_s),
 ("both stay put. A champion only ever shows a turned icon after MENUS.C:387 swings them round to face the",FG,f_s),
 ("direction they took the most damage from - which is why a creature attacking from behind makes one of the",FG,f_s),
 ("little figures spin around.",FG,f_s)])
LEFTB=Y

# ---- middle column: the bar graphs ----
X2=1370; Y=118
d.text((X2,Y),"The bar graphs are not blitted",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,740,None,FG,[
 ("F287_xxxx_CHAMPION_DrawBarGraphs writes the three bars straight into video memory with AND and OR, one",FG,f_s),
 ("16-bit word per bitplane per line. There is no source bitmap and no clipping - the bars are 4 pixels wide",FG,f_s),
 ("and always in the same twelve places, so the spans are precomputed as masks.",FG,f_s)])
Y+=16
d.text((X2,Y),"G056_aaui_Graphic562_BarGraphByteOffsets and G055_aaaui_Graphic562_BarGraphMasks[4][3][2]",fill=DIM,font=f_s); Y+=24
hdr="  champion  bar        offset   mask 1  mask 2   x range"
d.text((X2,Y),hdr,fill=DIM,font=f_m); Y+=20
for ci in range(4):
    for b,nm in enumerate(("health","stamina","mana")):
        m1,m2=BMASK[(ci*3+b)*2],BMASK[(ci*3+b)*2+1]
        x0=(BOFF[ci*3+b]%160)//8*16
        xs=[x0+k for k in range(16) if (m1>>(15-k))&1]+[x0+16+k for k in range(16) if (m2>>(15-k))&1]
        col=GOLD if (m1 and m2) else FG
        d.text((X2,Y),"      %d     %-8s   %5d    %04X    %04X    %3d..%3d"%(ci,nm,BOFF[ci*3+b],m1,m2,xs[0],xs[-1]),fill=col,font=f_m); Y+=17
    Y+=6
Y+=4
Y=box(X2,Y,740,None,FG,[
 ("Two masks because a bar can straddle a 16-pixel word boundary - the gold rows are the two that do, HALK's",FG,f_s),
 ("health bar (46-49) and SYRA's stamina bar (191-194). Everything else fits in one word and the second mask",FG,f_s),
 ("is zero, so the second AND/OR pair is a no-op rather than a special case.",FG,f_s)])
Y+=16
d.text((X2,Y),"The inner loop, per line",fill=ACC,font=f_h); Y+=28
Y=box(X2,Y,740,None,FG,[
 ("  D1 = 24                          index of the line being drawn, counting down",BLUE,f_m),
 ("  if height > D1:                  this line is inside the bar",BLUE,f_m),
 ("      four OR / AND pairs           one per bitplane, chosen by the champion's colour bits",BLUE,f_m),
 ("  else:                            this line is background",BLUE,f_m),
 ("      AND plane 0, AND plane 1      clear",BLUE,f_m),
 ("      OR  plane 2, OR  plane 3      set   ->  0b1100 = colour 12, DARKEST_GRAY",BLUE,f_m),
 ("  address += 160                   next scanline",BLUE,f_m),
 ("",DIM,f_s),
 ("The colour is not looked up per pixel: the four bits of G046_auc_Graphic562_ChampionColor are unrolled into",FG,f_s),
 ("two longs before the loop, and each plane is set or cleared by a branch. Champion 0 is LIGHT_GREEN (7),",FG,f_s),
 ("1 YELLOW (11), 2 RED (8), 3 BLUE (14).",FG,f_s),
 ("",DIM,f_s),
 ("The base address is screen + 320, i.e. line 2, and the loop runs 25 lines, so the bars occupy y = 2 to 26.",FG,f_s),
 ("Height is (current << 10) * 25 / maximum, rounded up if anything survives in the low ten bits - so one hit",FG,f_s),
 ("point of damage always moves the bar.",FG,f_s)])
MIDB=Y

# ---- right column: portraits ----
X3=2180; Y=118
d.text((X3,Y),"The 24 portraits - graphic 26",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"256 x 87, eight columns of 32 x 29. M27_PORTRAIT_X(i) = (i & 7) << 5, M28_PORTRAIT_Y(i) = (i >> 3) * 29.",fill=DIM,font=f_s); Y+=24
NAMES=["ELIJA","HALK","SYRA","HISSSSA","ZED","CHANI","HAWK","BORIS","MOPHUS","LEIF","WU TSE","ALEX",
       "LINFLAS","AZIZI","IAIDO","GANDO","STAMM","LEYLA","TIGGY","SONJA","NABI","GOTHMOG","WUUF","DAROOU"]
S3=3
gw,gh,stride,px=gfx(26)
for i in range(24):
    cx,cy=(i&7)*32,(i>>3)*29
    sub=Image.new('RGB',(32,29))
    sub.putdata([PAL[px[(cy+r)*stride+cx+c]] for r in range(29) for c in range(32)])
    gx=X3+(i%6)*(32*S3+8); gy=Y+(i//6)*(29*S3+30)
    im.paste(sub.resize((32*S3,29*S3),Image.NEAREST),(gx,gy))
    d.rectangle([gx,gy,gx+32*S3-1,gy+29*S3-1],outline=(90,90,106),width=1)
    d.text((gx+1,gy+29*S3+3),"%d %s"%(i,NAMES[i]),fill=DIM,font=F(10))
Y+=4*(29*S3+30)+6
Y=box(X3,Y,780,None,FG,[
 ("The index is not the champion's position in the dungeon text: it is the value in the",FG,f_s),
 ("mirror's own sensor. Each of the 24 mirrors on level 0 carries a type-127 sensor whose",FG,f_s),
 ("data field is the portrait index, and the champion record is the TEXT thing on the",FG,f_s),
 ("adjacent square. Matching the two gives the order above.",FG,f_s),
 ("",DIM,f_s),
 ("When a champion joins, F280 blits their 32 x 29 out of graphic 26 into a per-champion",FG,f_s),
 ("Portrait buffer, which is all the status box ever draws from afterwards.",FG,f_s)])
Y+=16
Y=box(X3,Y,780,"The three border overlays",VIOLET,[
 ("  C037_GRAPHIC_BORDER_PARTY_SHIELD        party or personal shield defense",BLUE,f_m),
 ("  C038_GRAPHIC_BORDER_PARTY_FIRESHIELD    party fire shield",BLUE,f_m),
 ("  C039_GRAPHIC_BORDER_PARTY_SPELLSHIELD   party spell shield",BLUE,f_m),
 ("",DIM,f_s),
 ("All three are 80 x 29 and blitted into the 67 x 29 box with C10_COLOR_FLESH transparent,",FG,f_s),
 ("so only the frame lands. They are collected into an array and drawn back to front, which",FG,f_s),
 ("means with all three up the plain shield is on the outside and the fire shield innermost.",FG,f_s)])
Y+=16
S4=3
gx=X3
for gi,lab in ((37,"37  shield"),(38,"38  fire"),(39,"39  spell")):
    gw2,gh2,stride2,px2=gfx(gi)
    sub=Image.new('RGB',(67,29))
    sub.putdata([(44,44,52) if px2[r*stride2+c]==10 else PAL[px2[r*stride2+c]] for r in range(29) for c in range(67)])
    im.paste(sub.resize((67*S4,29*S4),Image.NEAREST),(gx,Y))
    d.rectangle([gx,Y,gx+67*S4-1,Y+29*S4-1],outline=(90,90,106),width=1)
    d.text((gx,Y+29*S4+4),lab,fill=DIM,font=f_l)
    gx+=67*S4+26
d.text((X3,Y+29*S4+22),"flesh, the transparent colour, shown here as dark grey - only the frame is actually drawn.",fill=DIM,font=f_l)
Y+=29*S4+44
RIGHTB=Y

# bottom: the redraw mask
YY=max(LEFTB,MIDB,RIGHTB)+30
YY=box(X,YY,2900,"What actually gets redrawn",GOLD,[
 ("F292_arzz_CHAMPION_DrawState is the only entry point, and it returns immediately unless one of nine bits is set on Champion.Attributes:",FG,f_s),
 ("",DIM,f_s),
 ("  0x0080 NAME_TITLE    0x0100 STATISTICS   0x0200 LOAD    0x0400 ICON    0x0800 PANEL    0x1000 STATUS_BOX    0x2000 WOUNDS    0x4000 VIEWPORT    0x8000 ACTION_HAND",BLUE,f_m),
 ("",DIM,f_s),
 ("STATUS_BOX is the expensive one: it refills the box, redraws the shield borders, and then sets NAME_TITLE, STATISTICS, WOUNDS and ACTION_HAND so all four",FG,f_s),
 ("run in the same pass. For the champion whose inventory is open it sets STATISTICS only and draws the portrait instead - name, hands and wounds are already",FG,f_s),
 ("visible in the panel, so redrawing them in the status box would be wasted work. Every branch that touches the viewport bitmap sets VIEWPORT, and the single",FG,f_s),
 ("blit at the end is conditional on it. All nine bits are cleared on the way out.",FG,f_s),
 ("",DIM,f_s),
 ("A dead champion short-circuits the whole thing: graphic 8 is blitted over the box with no transparency, the name is reprinted on top, the action icon is",FG,f_s),
 ("blanked, and control jumps straight to the exit label. That is why a dead champion's box keeps the name but loses the bars, the hands and the borders.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("champion_status_boxes.png"); print("ok",im.size)
