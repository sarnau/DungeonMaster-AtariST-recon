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

# ---------- graphic 560 (reverse declaration order) ----------
G560=raw(560)
L560=[("G485_BaseManaCost",24),("G486_ManaMultiplier",6),("G487_Spells",200),("G488",2),
 ("G489_ActionSets",352),("G490_ActionNames",300),("G491",44),("G492",44),("G493",44),
 ("G494",44),("G495",44),("G496",44),("G497",44),("G498",16),("G499",8),("G500",8),
 ("G501",8),("G502",8),("G503",8),("G504_Box_SpellAreaControls",8)]
t=0;_o={}
for n,s in L560:
    if s>1 and t&1: t+=1
    _o[n]=t; t+=s
assert t==len(G560),(t,len(G560))
O560={n:len(G560)-(_o[n]+s) for n,s in L560}
BASECOST=[list(G560[O560["G485_BaseManaCost"]+6*r:O560["G485_BaseManaCost"]+6*r+6]) for r in range(4)]
MULT=list(G560[O560["G486_ManaMultiplier"]:O560["G486_ManaMultiplier"]+6])
SPELLS=[struct.unpack_from('>IBBH',G560,O560["G487_Spells"]+8*i) for i in range(25)]
BOXCTL=struct.unpack_from('>4h',G560,O560["G504_Box_SpellAreaControls"])
# ---------- graphic 562 ----------
G562=raw(562)
L562=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[("G038",76),
 ("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),("G045",16),
 ("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),("G052",2),("G053",6),
 ("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),
 ("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
t=0;_o2={}
for n,s in L562:
    if s>1 and t&1: t+=1
    _o2[n]=t; t+=s
O562={n:len(G562)-(_o2[n]+s) for n,s in L562}
BOX_SPELL=struct.unpack_from('>4h',G562,O562["G000"])     # X1 X2 Y1 Y2
BOX_ACTION=struct.unpack_from('>4h',G562,O562["G001"])
BOX_ARROWS=struct.unpack_from('>4h',G562,O562["G002"])

# ---------- a 96 x 127 slice of the screen: x 224-319, y 42-168 ----------
OX,OY=224,42
SW,SH=96,127
scr=[[0]*SW for _ in range(SH)]
def blit(gi,x,y,transp=None,sx=0,sy=0,w=None,h=None,dst=None):
    dst=dst if dst is not None else scr
    gw,gh,stride,px=gfx(gi)
    w=w if w is not None else gw; h=h if h is not None else gh
    for r in range(h):
        for c in range(w):
            v=px[(sy+r)*stride+sx+c]
            if transp is not None and v==transp: continue
            yy,xx=y+r-OY,x+c-OX
            if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]=v
def fill(x1,y1,x2,y2,col,dst=None):
    dst=dst if dst is not None else scr
    for r in range(y1,y2+1):
        for c in range(x1,x2+1):
            yy,xx=r-OY,c-OX
            if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]=col
def highlight(x1,x2,y1,y2,dst=None):
    """F006_aamz_MAIN_HighlightScreenBox: not.w on bitplane 2 -> pixel ^= 4"""
    dst=dst if dst is not None else scr
    for r in range(y1,y2+1):
        for c in range(x1,x2+1):
            yy,xx=r-OY,c-OX
            if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]^=4
def text(x,y,col,bg,s,dst=None):
    dst=dst if dst is not None else scr
    y-=4
    for ch in s:
        c=ord(ch)
        for r in range(6):
            b=FONT[r*128+c]
            for k in range(5):
                yy,xx=y+r-OY,x+k-OX
                if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]=col if (b>>(4-k))&1 else bg
        x+=6

# --- the three panels of the right-hand column ---
blit(9,BOX_SPELL[0],BOX_SPELL[2])            # C009_GRAPHIC_MENU_SPELL_AREA_BACKGROUND
blit(10,BOX_ACTION[0],BOX_ACTION[2])         # C010_GRAPHIC_MENU_ACTION_AREA
blit(13,BOX_ARROWS[0],BOX_ARROWS[2])         # C013_GRAPHIC_MOVEMENT_ARROWS

# --- the spell area, caster = champion 1, "LO FUL IR" typed, step 3 showing ---
CASTER=1; CASTNAME="SYRA"; SYMBOLS=[96,105,111]; STEP=3
fill(BOXCTL[0],BOXCTL[2],BOXCTL[1],BOXCTL[3],0)
CTL=[[(233,277,42,49,"name"),(280,291,42,48,""),(294,305,42,48,""),(308,319,42,48,"")],
     [(233,244,42,48,""),(247,291,42,49,"name"),(294,305,42,48,""),(308,319,42,48,"")],
     [(233,244,42,48,""),(247,258,42,48,""),(261,305,42,49,"name"),(308,319,42,48,"")],
     [(233,244,42,48,""),(247,258,42,48,""),(261,272,42,48,""),(275,319,42,49,"name")]]
NAMEX=(235,249,263,277)
def draw_controls(ci,name,dst=None):
    for x1,x2,y1,y2,k in CTL[ci]: highlight(x1,x2,y1,y2,dst)
    text(NAMEX[ci],48,0,4,name,dst)
draw_controls(CASTER,CASTNAME)
# the two symbol lines, built the way F392 / F394 build them
gw11,gh11,st11,px11=gfx(11)
def line_bitmap(idx):                        # G516[idx], 96 x 12, from graphic 11
    return [[px11[(idx*12+r)*st11+c] for c in range(96)] for r in range(12)]
def print_into(lb,x,y,col,bg,ch):
    y-=4
    for r in range(6):
        b=FONT[r*128+ch]
        for k in range(5):
            if 0<=y+r<12 and 0<=x+k<96: lb[y+r][x+k]=col if (b>>(4-k))&1 else bg
def copy_line(lb,screenY):
    for r in range(1,12):
        for c in range(96):
            yy=screenY+r-1-OY
            if 0<=yy<SH: scr[yy][c]=lb[r][c]
lb=line_bitmap(1); x=1
for k in range(6):
    x+=14; print_into(lb,x,8,4,0,96+6*STEP+k)
copy_line(lb,51)
lb=line_bitmap(2); x=8
for s in SYMBOLS:
    x+=9; print_into(lb,x,8,4,0,s)
copy_line(lb,63)

IMG=Image.new('RGB',(SW,SH)); IMG.putdata([PAL[scr[y][x]] for y in range(SH) for x in range(SW)])
# the four control layouts
CTLIMGS=[]
for ci,nm in enumerate(("HALK","SYRA","ELIJA","TIGGY")):
    sub=[[0]*SW for _ in range(8)]
    def h2(x1,x2,y1,y2):
        for r in range(y1,y2+1):
            for c in range(x1,x2+1):
                if 0<=r-42<8 and 0<=c-224<SW: sub[r-42][c-224]^=4
    for x1,x2,y1,y2,k in CTL[ci]: h2(x1,x2,y1,y2)
    yy=48-4
    xx=NAMEX[ci]
    for ch in nm:
        for r in range(6):
            b=FONT[r*128+ord(ch)]
            for k in range(5):
                if 0<=yy+r-42<8 and 0<=xx+k-224<SW: sub[yy+r-42][xx+k-224]=0 if (b>>(4-k))&1 else 4
        xx+=6
    im2=Image.new('RGB',(SW,8)); im2.putdata([PAL[sub[y][x]] for y in range(8) for x in range(SW)])
    CTLIMGS.append(im2)

# ---------- rune names ----------
RUNES=[["LO","UM","ON","EE","PAL","MON"],
       ["YA","VI","OH","FUL","DES","ZO"],
       ["VEN","EW","KATH","IR","BRO","GOR"],
       ["KU","ROS","DAIN","NETA","RA","SAR"]]
ROWNAME=["Power","Elemental Influence","Form","Class / Alignment"]
def runename(code):
    return RUNES[(code-96)//6][(code-96)%6]
SKILLNAME={0:"Fighter",1:"Ninja",2:"Priest",3:"Wizard",13:"Heal",15:"Defend",
           16:"Fire",17:"Air",18:"Earth",19:"Water",2:"Priest",3:"Wizard"}
HID=["Fighter","Ninja","Priest","Wizard","Swing","Thrust","Club","Parry","Steal","Fight",
     "Throw","Shoot","Identify","Heal","Influence","Defend","Fire","Air","Earth","Water"]
KIND={1:"potion",2:"projectile",3:"other"}
OTHERT={0:"light",1:"darkness",2:"thieves eye",3:"invisibility",4:"party shield",
        5:"magic torch",6:"footprints",7:"zokathra",8:"fire shield"}
POTNAME={3:"VEN (poison)",6:"vitality",7:"dexterity",8:"strength",9:"wisdom",10:"antidote",
         11:"stamina",12:"shield",13:"mana",14:"healing"}
PROJNAME={0:"fireball",2:"lightning bolt",3:"harm non-material",4:"open door",
          6:"poison bolt",7:"poison cloud"}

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
CYAN=(120,225,235)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(2860,2100),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the spell casting area",fill=FG,font=f_t)
d.text((40,68),"Ninety-six pixels wide, thirty-three tall, in the top third of the right-hand column. Four runes make a spell, and the mana is spent as you click them.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

# ---- left: the column ----
X=40; Y=118
d.text((X,Y),"The right-hand column, rebuilt",fill=ACC,font=f_sh); Y+=32
S=5
im.paste(IMG.resize((SW*S,SH*S),Image.NEAREST),(X,Y))
d.rectangle([X,Y,X+SW*S-1,Y+SH*S-1],outline=(110,110,128),width=1)
for x1,x2,y1,y2,lab,col in ((BOX_SPELL[0],BOX_SPELL[1],BOX_SPELL[2],BOX_SPELL[3],"G000 spell area   224-319, 42-74",GOLD),
                            (BOX_ACTION[0],BOX_ACTION[1],BOX_ACTION[2],BOX_ACTION[3],"G001 action area   224-319, 77-121",VIOLET),
                            (BOX_ARROWS[0],BOX_ARROWS[1],BOX_ARROWS[2],BOX_ARROWS[3],"G002 movement arrows   224-319, 124-168",BLUE)):
    d.rectangle([X+(x1-OX)*S,Y+(y1-OY)*S,X+(x2-OX+1)*S-1,Y+(y2-OY+1)*S-1],outline=col,width=2)
    d.text((X+SW*S+14,Y+(y1-OY)*S),lab,fill=col,font=f_l)
for yy,lab in ((42,"controls, y 42-49"),(51,"available symbols, y 51-61"),(63,"champion symbols, y 63-73")):
    d.line([X+SW*S+6,Y+(yy-OY)*S+8,X+SW*S+12,Y+(yy-OY)*S+8],fill=DIM,width=1)
Y+=SH*S+16
d.text((X,Y),"SYRA is the caster; LO FUL IR is half typed, so the top line has moved on to the fourth rune group.",fill=FG,font=f_s); Y+=18
d.text((X,Y),"Graphics 9, 10 and 13 are each exactly the size of their box: 96 x 33, 96 x 45, 96 x 45.",fill=DIM,font=f_s); Y+=28

d.text((X,Y),"The caster buttons",fill=ACC,font=f_sh); Y+=32
S2=5
for ci,nm in enumerate(("HALK","SYRA","ELIJA","TIGGY")):
    im.paste(CTLIMGS[ci].resize((SW*S2,8*S2),Image.NEAREST),(X,Y))
    d.rectangle([X,Y,X+SW*S2-1,Y+8*S2-1],outline=(90,90,106),width=1)
    d.text((X+SW*S2+14,Y+10),"caster %d"%ci,fill=FG,font=f_m)
    Y+=8*S2+8
Y+=8
Y=box(X,Y,SW*S,None,FG,[
 ("The selected champion's tab is 45 pixels wide and carries the name; the other three are 12-pixel stubs, and a",FG,f_s),
 ("dead champion gets no tab at all. The name is printed with the CHAMPION pointer passed straight to",FG,f_s),
 ("TEXT_PrintToLogicalScreen - Name is the first field of the struct, so the struct doubles as its own string.",FG,f_s),
 ("",DIM,f_s),
 ("Nothing here is a bitmap. F006_aamz_MAIN_HighlightScreenBox walks the box doing not.w on bitplane 2 only -",FG,f_s),
 ("every pixel becomes colour ^ 4. The controls are drawn on black, so black (0) becomes cyan (4), and printing",FG,f_s),
 ("the name in black on cyan on top of that needs no second colour anywhere.",FG,f_s)])
LEFTB=Y

# ---- middle: the runes ----
X2=1010; Y=118
d.text((X2,Y),"The 24 runes are 24 font characters",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,880,None,FG,[
 ("F397_xxxx_MENUS_DrawAvailableSymbols builds each symbol as a one-character string:  character = 96 + 6 * SymbolStep",FG,f_s),
 ("The runes are code points 96 to 119 of graphic 557, the interface font - the same symbol region escape 29 reaches",FG,f_s),
 ("and the same one INVNTORY.C uses for potion power. There is no rune bitmap in GRAPHICS.DAT at all.",FG,f_s)])
Y+=16
SR=6
for step in range(4):
    d.text((X2,Y),"%s   step %d   codes %d-%d"%(ROWNAME[step],step,96+6*step,101+6*step),fill=ACC,font=f_h); Y+=26
    for k in range(6):
        gx=X2+k*145
        code=96+6*step+k
        for r in range(6):
            b=FONT[r*128+code]
            for bb in range(5):
                if (b>>(4-bb))&1: d.rectangle([gx+bb*SR,Y+r*SR,gx+bb*SR+SR-1,Y+r*SR+SR-1],fill=CYAN)
        d.text((gx+40,Y+2),RUNES[step][k],fill=FG,font=f_h)
        d.text((gx+40,Y+22),"%d mana"%BASECOST[step][k],fill=DIM,font=f_l)
        d.text((gx,Y+6*SR+4),"%d"%code,fill=(96,98,108),font=F(10))
    Y+=6*SR+24
Y+=6
Y=box(X2,Y,880,"Mana is spent per rune, on the way in",GOLD,[
 ("  cost = G485_aauc_Graphic560_SymbolBaseManaCost[step][rune]",BLUE,f_m),
 ("  if step > 0:  cost = (cost * G486_auc_Graphic560_SymbolManaCostMultiplier[firstRune - 96]) >> 3",BLUE,f_m),
 ("",DIM,f_s),
 ("  multipliers   %s   ->   x %s"%(", ".join(str(v) for v in MULT),", ".join(("%g"%(v/8)) for v in MULT)),GREEN,f_m),
 ("",DIM,f_s),
 ("The power rune you pick first scales every rune after it. F399 subtracts the cost the moment the rune is",FG,f_s),
 ("clicked, and refuses the click outright if the champion cannot afford it - so a half-typed spell has already",FG,f_s),
 ("cost mana. F400_xxxx_MENUS_DeleteChampionSymbol steps back and clears the symbol but never refunds anything.",FG,f_s),
 ("",DIM,f_s),
 ("Names in the first row are the manual's. Nothing in the data uses them: F409 compares only the low three",FG,f_s),
 ("bytes unless a spell definition carries a power rune, and the source notes that never happens.",FG,f_s)])
MIDB=Y

# ---- right: the spell table ----
X3=1950; Y=118
d.text((X3,Y),"All 25 spells, decoded",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"G487_as_Graphic560_Spells - the runes are packed into one long, most significant byte first.",fill=DIM,font=f_s); Y+=24
d.text((X3,Y),"  runes              symbols     skill        lvl  effect",fill=DIM,font=f_m); Y+=20
rows=[]
for sym,skl,ski,att in SPELLS:
    codes=[c for c in ((sym>>24)&255,(sym>>16)&255,(sym>>8)&255,sym&255) if c]
    kind=att&15; typ=(att>>4)&0x3F; dur=(att>>10)&0x3F
    eff = POTNAME.get(typ,"type %d"%typ) if kind==1 else (PROJNAME.get(typ,"type %d"%typ) if kind==2 else OTHERT.get(typ,"type %d"%typ))
    rows.append((" ".join(runename(c) for c in codes), " ".join(str(c) for c in codes),
                 HID[ski], skl, "%-10s %s"%(KIND[kind],eff), kind))
COLK={1:GREEN,2:RED,3:BLUE}
for r in sorted(rows,key=lambda r:(r[5],r[4])):
    d.text((X3,Y),"  %-18s %-11s %-12s %d    %s"%(r[0],r[1],r[2],r[3],r[4]),fill=COLK[r[5]],font=f_m); Y+=18
Y+=12
Y=box(X3,Y,860,None,FG,[
 ("Every rune name above is forced by the data. ZO KATH RA is the only spell whose name the game itself prints,",FG,f_s),
 ("and the dungeon's own scrolls pin down the rest: DES VEN for the poison bolt, OH VEN for the poison cloud,",FG,f_s),
 ("FUL IR for the fireball, OH IR RA for light, DES IR SAR for darkness, YA BRO ROS for the footprints,",FG,f_s),
 ("FUL BRO NETA for the fire shield, ZO BRO RA for the mana potion. Fourteen of the eighteen non-power runes",FG,f_s),
 ("are fixed by those eight lines alone, and the rest follow from the table.",FG,f_s),
 ("",DIM,f_s),
 ("GOR, code 113, appears in no spell at all. It is drawn, it costs 9 mana, and there is nothing to spend it on.",GOLD,f_s),
 ("",DIM,f_s),
 ("SkillIndex is a hidden skill, not a class: potions train Heal, shields train Defend, and the four wizard",FG,f_s),
 ("elements are split across Fire, Air, Earth and Water. F410 folds it back with (skill - 4) / 4 when it needs",FG,f_s),
 ("the base class for a failure message.",FG,f_s)])
RIGHTB=Y

# ---- bottom: the line bitmaps ----
YY=RIGHTB+16
YY2=box(X3,YY,860,"How the two symbol lines get on screen",VIOLET,[
 ("C011_GRAPHIC_MENU_SPELL_AREA_LINES is 96 x 36 - three 96 x 12 strips, loaded whole into G516_aaui_Bitmap_SpellAreaLines[3].",FG,f_s),
 ("Strip 0 is the champion-name line and is never drawn. To refresh a line the engine copies the strip into the scratch",FG,f_s),
 ("buffer G515_aui_Bitmap_SpellAreaLine, prints the symbols into it at byte width 48, and then copies rows 1 to 11 - not 0",FG,f_s),
 ("and not 11 - to the screen a row at a time:",FG,f_s),
 ("",DIM,f_s),
 ("  screen + 8112   = 50 * 160 + 112   ->   x 224, y 50,  first copy lands on y 51    available symbols",BLUE,f_m),
 ("  screen + 10032  = 62 * 160 + 112   ->   x 224, y 62,  first copy lands on y 63    champion symbols",BLUE,f_m),
 ("",DIM,f_s),
 ("Both offsets are written as literals in the source with the coordinates spelled out in a comment. Adding or deleting one",FG,f_s),
 ("rune skips all of that and prints straight to the screen instead - F397 at y 58, F398 at y 70 - which is the same place",FG,f_s),
 ("the line-bitmap path puts them, because printing at y 8 of a strip whose row 1 lands on y 51 gives 51 + 7 = 58.",FG,f_s)])
# the three strips
gy=YY2+18
d.text((X3,gy),"graphic 11, the three strips, at 4x",fill=ACC,font=f_h); gy+=28
S3=4
for i in range(3):
    sub=Image.new('RGB',(96,12))
    sub.putdata([PAL[px11[(i*12+r)*st11+c]] for r in range(12) for c in range(96)])
    gx=X3; gy2=gy+i*(12*S3+30)
    im.paste(sub.resize((96*S3,12*S3),Image.NEAREST),(gx,gy2))
    d.rectangle([gx,gy2,gx+96*S3-1,gy2+12*S3-1],outline=(90,90,106),width=1)
    d.rectangle([gx,gy2+S3,gx+96*S3-1,gy2+12*S3-1-S3],outline=GOLD,width=1)
    d.text((gx+96*S3+16,gy2+14),["strip 0   champion name - never drawn","strip 1   available symbols","strip 2   champion symbols"][i],fill=DIM,font=f_s)
gy+=3*(12*S3+30)+2
d.text((X3,gy),"Gold marks rows 1 to 11, the only ones that reach the screen.",fill=GOLD,font=f_s)

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("spell_area.png"); print("ok",im.size)
