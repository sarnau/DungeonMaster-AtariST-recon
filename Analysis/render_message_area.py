import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
FONT=raw(557)

# ---- the message area: screen lines 169..199 ----
TOP,H,W=169,31,320
def newbuf(h=H): return [[0]*W for _ in range(h)]
def putc(buf,x,y,col,bg,ch):
    y-=4                                   # F040_aacZ_TEXT_Print: subq.w #4,D0
    c=ord(ch)
    for r in range(6):
        b=FONT[r*128+c]
        for k in range(5):
            if 0<=y+r<len(buf) and 0<=x+k<W: buf[y+r][x+k]=col if (b>>(4-k))&1 else bg
def puts(buf,col,row,colour,s,yofs=TOP):
    x=col*6; y=row*7+177-yofs
    for ch in s:
        putc(buf,x,y,colour,0,ch); x+=6

CC=[7,11,8,14]                             # G046_auc_Graphic562_ChampionColor
ROWS=[(15,"SMALL DETAILS CAN HIDE GREAT REWARDS"),
      ( 4,"HALK NEEDS MORE PRACTICE WITH THIS FIGHTER"),
      (CC[0],"HALK JUST GAINED A FIGHTER LEVEL!"),
      ( 4,"IT COMES UP HEADS.")]
NEWROW_TEXT=(CC[1],"SYRA JUST GAINED A WIZARD LEVEL!")
base=newbuf()
for r,(c,s) in enumerate(ROWS): puts(base,0,r,c,s)
def toimg(buf,scale=1):
    h=len(buf)
    im=Image.new('RGB',(W,h)); im.putdata([PAL[buf[y][x]] for y in range(h) for x in range(W)])
    return im.resize((W*scale,h*scale),Image.NEAREST) if scale>1 else im

# the incoming row buffer: 320 x 7, text printed at y = 5
NEW=newbuf(7)
x=0
for ch in NEWROW_TEXT[1]:
    putc(NEW,x,5,NEWROW_TEXT[0],0,ch); x+=6

# simulate the vertical blank scroll, one line per frame
def scroll_frames():
    scr=[row[:] for row in base]           # lines 169..199
    frames=[[row[:] for row in scr]]
    count=0
    while count>=0:
        n=27-count                         # lines copied from 173 to 172
        src=172-TOP+1
        for k in range(n): scr[172-TOP+k]=scr[src+k][:]
        count+=1
        if count==7: cnt,count=7,-1
        else: cnt=count
        for k in range(cnt):               # newRow lines 0..cnt-1 -> screen (200-cnt)..199
            scr[(200-cnt)-TOP+k]=NEW[k][:]
        frames.append([row[:] for row in scr])
    return frames
FRAMES=scroll_frames()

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
im=Image.new('RGB',(2840,2000),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the message area",fill=FG,font=f_t)
d.text((40,68),"Four rows of fifty-three characters at the bottom of the screen, wrapped a word at a time, expiring on a timer, and scrolled one pixel line per frame by the vertical blank interrupt.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

# ---- left: geometry ----
X=40; Y=118
d.text((X,Y),"Four rows, fifty-three columns",fill=ACC,font=f_sh); Y+=34
S=3
im.paste(toimg(base,S),(X,Y))
d.rectangle([X,Y,X+W*S-1,Y+H*S-1],outline=(110,110,128),width=1)
for r in range(4):
    y1=172+r*7; y2=y1+6
    d.rectangle([X,Y+(y1-TOP)*S,X+W*S-1,Y+(y2-TOP)*S+S-1],outline=GOLD,width=1)
Y+=H*S+14
d.text((X,Y),"Screen lines 169-199 at 3x, with the four row boxes marked. The three colour classes are all here: white for dungeon text, cyan for action and",fill=FG,font=f_s); Y+=18
d.text((X,Y),"spell messages, and the champion's own colour from G046 for anything that happened to a champion.",fill=FG,font=f_s); Y+=28
Y=box(X,Y,W*S,None,FG,[
 ("  clear everything      0-319, 169-199        F043_aahz_TEXT_MESSAGEAREA_ClearAllRows",BLUE,f_m),
 ("  clear one row         0-319, 172+7r .. +6   F044_xxxx_..._ClearExpiredRows",BLUE,f_m),
 ("  print a row           x = column * 6        y = row * 7 + 177",BLUE,f_m),
 ("  columns               0 to 52               53 * 6 = 318 of the 320 pixels",BLUE,f_m),
 ("",DIM,f_s),
 ("Every string printed stamps G360_al_MessageAreaRowExpirationTime[row] = GameTime + 70, so a row lives 70 ticks",FG,f_s),
 ("from the last thing written to it, not from when it was created - a long message that wraps keeps its own top",FG,f_s),
 ("rows alive. A row that has never been used holds -1 and is skipped.",FG,f_s)])
Y+=24
d.text((X,Y),"Word wrap, run for real",fill=ACC,font=f_sh); Y+=34
MSG=("IT IS TOO BAD YOU DID NOT DISCOVER THE TRUE SECRET OF THE FIRESTAFF. "
     "NOW THAT I HAVE IT I HAVE NO FURTHER NEED FOR YOU!")
d.text((X,Y),"the level 0 endgame message, decoded and fed to PrintMessage:",fill=DIM,font=f_s); Y+=20
_w=MSG.split(' '); _l="  "
for _t in _w:
    if len(_l)+len(_t)+1>88: d.text((X,Y),_l,fill=(150,152,164),font=f_m); Y+=17; _l="  "
    _l+=_t+" "
d.text((X,Y),_l,fill=(150,152,164),font=f_m); Y+=17
Y+=8
# run F047's algorithm
rows=[[] for _ in range(8)]; col=0; row=0
def newrow():
    global row
    row+=1
i=0
while i<len(MSG):
    if MSG[i]==' ':
        i+=1
        if col!=53: rows[row].append((col," ")); col+=1
        continue
    j=i
    while j<len(MSG) and MSG[j] not in ' \n': j+=1
    w=MSG[i:j]; i=j
    if col+len(w)>53:
        col=2; newrow()
    rows[row].append((col,w)); col+=len(w)
nrows=row+1
wrapbuf=newbuf(7*nrows+5)
for r in range(nrows):
    for c,w in rows[r]:
        x=c*6; y=r*7+5
        for ch in w:
            putc(wrapbuf,x,y,15,0,ch); x+=6
S5=3
im.paste(toimg(wrapbuf,S5),(X,Y))
d.rectangle([X,Y,X+W*S5-1,Y+len(wrapbuf)*S5-1],outline=(110,110,128),width=1)
for r in range(1,nrows):
    d.line([X+2*6*S5,Y+(r*7)*S5,X+2*6*S5,Y+(r*7+7)*S5],fill=GOLD,width=3)
Y+=len(wrapbuf)*S5+12
d.text((X,Y),"Gold marks column 2 - every continuation row starts there, not at column 0.",fill=GOLD,font=f_s); Y+=18
d.text((X,Y),"The message needs %d rows. Each one created while the cursor is already on row 3 scrolls the area."%nrows,fill=FG,font=f_s); Y+=18
d.text((X,Y),"Each row keeps its own GameTime + 70, refreshed by every word that lands on it.",fill=DIM,font=f_s); Y+=20
LEFTB=Y

# ---- middle: the scroll filmstrip ----
X2=1780; Y=118
d.text((X2,Y),"Scrolling is seven frames of vertical blank",fill=ACC,font=f_sh); Y+=34
S2=3
for k,fr in enumerate(FRAMES):
    gy=Y+k*(H*S2+26)
    im.paste(toimg(fr,S2),(X2,gy))
    d.rectangle([X2,gy,X2+W*S2-1,gy+H*S2-1],outline=(90,90,106),width=1)
    lab = "before" if k==0 else ("frame %d   scrolled %d, %d line%s of the new row shown"%(k,k,k," " if k==1 else "s"))
    d.text((X2+W*S2+14,gy+H*S2//2-8),lab,fill=GOLD if k==0 else FG,font=f_l)
Y+=len(FRAMES)*(H*S2+26)+6
Y=box(X2,Y,W*S2,None,FG,[
 ("  copy (27 - count) lines from screen line 173 to 172        the area moves up one pixel",BLUE,f_m),
 ("  count++                                                    stop at 7, then set -1",BLUE,f_m),
 ("  copy count lines of the new row to screen line 200 - count  it slides in from the bottom",BLUE,f_m),
 ("",DIM,f_s),
 ("Both copies shrink and grow as the scroll proceeds, so the total work per frame is constant: 27 lines moved,",FG,f_s),
 ("split between the old area and the incoming row. Seven frames is about a seventh of a second at 50 Hz.",FG,f_s),
 ("The literal 27520 in the source is 172 * 160 - the first byte of screen line 172, written out longhand.",FG,f_s)])
MIDB=Y

# ---- right: wrapping and the rest ----
X3=1060; Y=118
d.text((X3,Y),"How a message becomes rows",fill=ACC,font=f_sh); Y+=34
Y=box(X3,Y,640,"F047_xzzz_TEXT_MESSAGEAREA_PrintMessage",VIOLET,[
 ("  '\\n'   column = 0, new row - unless the",BLUE,f_m),
 ("         cursor is already at 0,0",BLUE,f_m),
 ("  ' '    print one space, unless the cursor",BLUE,f_m),
 ("         is already at column 53",BLUE,f_m),
 ("  else   gather characters up to the next",BLUE,f_m),
 ("         space or newline, then:",BLUE,f_m),
 ("           if column + length > 53:",BLUE,f_m),
 ("             column = 2, new row",BLUE,f_m),
 ("           print the word",BLUE,f_m),
 ("",DIM,f_s),
 ("Wrapping is per word and the continuation is",FG,f_s),
 ("indented: the new row starts at column 2, not",FG,f_s),
 ("0. Every wrapped message in the game is",FG,f_s),
 ("hanging-indented by twelve pixels, and the",FG,f_s),
 ("only place that constant appears is here.",FG,f_s)])
Y+=16
Y=box(X3,Y,640,"A two-byte string on the stack",GOLD,[
 ("  int  L0032_i_SpaceString = 0x2000;",BLUE,f_m),
 ("  ... PrintString(colour, &L0032_i_SpaceString);",BLUE,f_m),
 ("",DIM,f_s),
 ("The space is not a string constant. On a 68000",FG,f_s),
 ("the int 0x2000 is stored most significant byte",FG,f_s),
 ("first, so its address reads as 0x20, 0x00 - a",FG,f_s),
 ("space and a terminator. Two bytes of stack",FG,f_s),
 ("instead of an entry in the data segment.",FG,f_s)])
Y+=16
Y=box(X3,Y,640,"Where the text is written",BLUE,[
 ("F046_..._PrintString has two destinations:",FG,f_s),
 ("",DIM,f_s),
 ("  not scrolling   straight to the screen at",BLUE,f_m),
 ("                  (column * 6, row * 7 + 177)",BLUE,f_m),
 ("  scrolling       into G356_puc_Bitmap_Message-",BLUE,f_m),
 ("                  AreaNewRow at y = 5",BLUE,f_m),
 ("",DIM,f_s),
 ("So text arriving during a scroll lands in the",FG,f_s),
 ("row that is still sliding in, and appears",FG,f_s),
 ("already written when it gets there. The new-row",FG,f_s),
 ("buffer is a full 320 pixels wide and 7 tall -",FG,f_s),
 ("160 * 7 bytes - and is cleared by",FG,f_s),
 ("F045_..._CreateNewRow before each scroll.",FG,f_s)])
Y+=16
Y=box(X3,Y,640,"Everything waits for the scroll",RED,[
 ("  while ((ScrollingLineCount >= 0) ||",BLUE,f_m),
 ("         ScrollMessageArea);",BLUE,f_m),
 ("",DIM,f_s),
 ("ClearAllRows, ClearExpiredRows and CreateNewRow",FG,f_s),
 ("all open with that spin. The main loop simply",FG,f_s),
 ("blocks for up to seven frames rather than try to",FG,f_s),
 ("draw into an area the interrupt is moving.",FG,f_s),
 ("",DIM,f_s),
 ("The mouse pointer is handled the same way: while",FG,f_s),
 ("a scroll is running, the vertical blank handler",FG,f_s),
 ("removes the pointer whenever its y is 151 or",FG,f_s),
 ("more, so the block copy cannot smear it.",FG,f_s)])
Y+=16
Y=box(X3,Y,640,"The three colours",GREEN,[
 ("  C15_COLOR_WHITE   dungeon text - sensors and",BLUE,f_m),
 ("                    timeline events",BLUE,f_m),
 ("  C04_COLOR_CYAN    actions, spells, the coin",BLUE,f_m),
 ("  G046[championIdx] anything about a champion:",BLUE,f_m),
 ("                    7 11 8 14, the same green,",BLUE,f_m),
 ("                    yellow, red and blue as the",BLUE,f_m),
 ("                    status box bars",BLUE,f_m),
 ("",DIM,f_s),
 ("\"@p\" in a message string is replaced by the",FG,f_s),
 ("acting champion's name and a space. It is the",FG,f_s),
 ("only replacement that exists - the else branch",FG,f_s),
 ("for any other letter after @ is empty, and would",FG,f_s),
 ("reuse whatever the last replacement was.",FG,f_s)])
RIGHTB=Y

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("message_area.png"); print("ok",im.size)
