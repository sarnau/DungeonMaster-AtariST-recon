import sys, os, struct, csv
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
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}

def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}
G560=raw(560)
L560=[("G485",24),("G486",6),("G487",200),("G488",2),("G489_ActionSets",352),
 ("G490_Names",300),("G491_Ticks",44),("G492_Damage",44),("G493_Hit",44),("G494_Stamina",44),
 ("G495_Defense",44),("G496_Skill",44),("G497_Exp",44),("G498_PaletteChanges",16),
 ("G499_Box3",8),("G500_Box2",8),("G501_Box1",8),("G502_BoxMed",8),("G503_BoxSmall",8),("G504",8)]
O560=revlayout(G560,L560)
G562=raw(562)
L562=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[("G038",76),
 ("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),("G045",16),
 ("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),("G052",2),("G053",6),
 ("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),
 ("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
O562=revlayout(G562,L562)
G559=raw(559)
OBJINFO=len(G559)-(48+180*6)

ANAMES=[x.decode('latin-1') for x in G560[O560["G490_Names"]:O560["G490_Names"]+300].split(b'\x00')]
TICKS=list(G560[O560["G491_Ticks"]:O560["G491_Ticks"]+44])
DMGF =list(G560[O560["G492_Damage"]:O560["G492_Damage"]+44])
HIT  =list(G560[O560["G493_Hit"]:O560["G493_Hit"]+44])
STAM =list(G560[O560["G494_Stamina"]:O560["G494_Stamina"]+44])
DEF  =list(struct.unpack_from('>44b',G560,O560["G495_Defense"]))
SKI  =list(G560[O560["G496_Skill"]:O560["G496_Skill"]+44])
EXP  =list(G560[O560["G497_Exp"]:O560["G497_Exp"]+44])
PCH  =list(G560[O560["G498_PaletteChanges"]:O560["G498_PaletteChanges"]+16])
def BOX(n): return struct.unpack_from('>4h',G560,O560[n])
BOXA=struct.unpack_from('>4h',G562,O562["G001"])
HID=["Fighter","Ninja","Priest","Wizard","Swing","Thrust","Club","Parry","Steal","Fight",
     "Throw","Shoot","Identify","Heal","Influence","Defend","Fire","Air","Earth","Water"]
ASB=O560["G489_ActionSets"]
def setdesc(i):
    a=G560[ASB+8*i:ASB+8*i+8]; out=[]
    for k in range(3):
        if a[k]==255: continue
        p=a[k+3]
        out.append(ANAMES[a[k]]+(" %d"%(p&0x7F) if (p&0x7F)>1 else "")+("*" if p&0x80 else ""))
    return " / ".join(out) if out else "-"
def setactions(i):
    a=G560[ASB+8*i:ASB+8*i+8]
    return [(a[k],a[k+3]) for k in range(3) if a[k]!=255]
SETS={}
for idx in range(180):
    icon,asp,act,slots=struct.unpack_from('>HBBH',G559,OBJINFO+6*idx)
    if act: SETS.setdefault(act,[]).append(NAMES.get(icon,"icon %d"%icon))

# ---------- screen slice: x 224-319, y 77-121 ----------
OX,OY=224,77
SW,SH=96,45
def newscr(): return [[0]*SW for _ in range(SH)]
def blit(gi,x,y,dst,sx=0,sy=0,w=None,h=None,pch=None):
    gw,gh,stride,px=gfx(gi)
    w=w if w is not None else gw; h=h if h is not None else gh
    for r in range(h):
        for c in range(w):
            v=px[(sy+r)*stride+sx+c]
            if pch is not None: v=pch[v]//10
            yy,xx=y+r-OY,x+c-OX
            if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]=v
def blitshrink(gi,x,y,dw,dh,dst,pch=None):
    gw,gh,stride,px=gfx(gi)
    for r in range(dh):
        sy=(r*gh)//dh
        for c in range(dw):
            sx=(c*gw)//dw
            v=px[sy*stride+sx]
            if pch is not None: v=pch[v]//10
            yy,xx=y+r-OY,x+c-OX
            if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]=v
def blit_icon(idx,x,y,dst,pch=None):
    F=(0,32,64,96,128,160,192); k=0
    while k<7 and F[k]<=idx: k+=1
    k-=1
    blit(42+k,x,y,dst,((idx-F[k])&15)<<4,(idx-F[k])&0x0FF0,16,16,pch)
def fill(x1,y1,x2,y2,col,dst):
    for r in range(y1,y2+1):
        for c in range(x1,x2+1):
            yy,xx=r-OY,c-OX
            if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]=col
def text(x,y,col,bg,s,dst,pad=None):
    if pad is not None: s=(s+" "*pad)[:pad]
    y-=4
    for ch in s:
        c=ord(ch)
        for r in range(6):
            b=FONT[r*128+c]
            for k in range(5):
                yy,xx=y+r-OY,x+k-OX
                if 0<=yy<SH and 0<=xx<SW: dst[yy][xx]=col if (b>>(4-k))&1 else bg
        x+=6
def toimg(dst):
    im=Image.new('RGB',(SW,SH)); im.putdata([PAL[dst[y][x]] for y in range(SH) for x in range(SW)]); return im

# variant 1: icons
A=newscr(); fill(BOXA[0],BOXA[2],BOXA[1],BOXA[3],0,A)
HELD=[34,42,201,44]      # SWORD, AXE, empty hand, MACE
for ci in range(4):
    x1=ci*22+233; x2=x1+19
    fill(x1,86,x2,120,4,A)
    blit_icon(HELD[ci],x1+2,95,A,PCH)
IM_ICONS=toimg(A)
# variant 2/3/4: the action menu
def menu(nactions,name,acts):
    B=newscr(); fill(BOXA[0],BOXA[2],BOXA[1],BOXA[3],0,B)
    bx=BOX({3:"G499_Box3",2:"G500_Box2",1:"G501_Box1"}[nactions])
    blit(10,bx[0],bx[2],B,0,0,bx[1]-bx[0]+1,bx[3]-bx[2]+1)
    text(235,83,0,4,name,B,7)
    for k in range(3):
        text(241,93+12*k,4,0,acts[k] if k<len(acts) else "",B,12)
    return toimg(B)
IM_M3=menu(3,"HALK",["SWING","THRUST","BERZERK"])
IM_M2=menu(2,"SYRA",["BLOCK","HIT"])
IM_M1=menu(1,"TIGGY",["SHOOT"])
# variant 5/6/7/8: damage
def damage(v):
    C=newscr(); fill(BOXA[0],BOXA[2],BOXA[1],BOXA[3],0,C)
    if v>40:   blit(14,BOX("G499_Box3")[0],BOX("G499_Box3")[2],C)
    elif v>15: b=BOX("G502_BoxMed");   blitshrink(14,b[0],b[2],64,37,C)
    else:      b=BOX("G503_BoxSmall"); blitshrink(14,b[0],b[2],42,37,C)
    s=str(v); text(274-3*len(s),100,4,0,s,C)
    return toimg(C)
IM_D_BIG,IM_D_MED,IM_D_SML=damage(96),damage(28),damage(9)
E=newscr(); fill(BOXA[0],BOXA[2],BOXA[1],BOXA[3],0,E); text(242,100,4,0,"CAN'T REACH",E)
IM_REACH=toimg(E)
F2=newscr(); fill(BOXA[0],BOXA[2],BOXA[1],BOXA[3],0,F2); text(248,100,4,0,"NEED AMMO",F2)
IM_AMMO=toimg(F2)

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
CY=(120,225,235)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(3160,2200),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the action area",fill=FG,font=f_t)
d.text((40,68),"Ninety-six by forty-five pixels between the spell area and the movement arrows, and the only part of the interface that shows four different things in the same rectangle.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"Four things in one rectangle",fill=ACC,font=f_sh); Y+=34
S=4
PANES=[(IM_ICONS,"idle - one tile per champion","G509_B_ActionAreaContainsIcons = TRUE",GOLD),
       (IM_M3,"three actions","graphic 10 into G499, 96 x 45",VIOLET),
       (IM_M2,"two actions","G500, 96 x 33 - the bitmap is clipped",VIOLET),
       (IM_M1,"one action","G501, 96 x 21",VIOLET),
       (IM_D_BIG,"damage 96","graphic 14 full size into G499",RED),
       (IM_D_MED,"damage 28","shrunk to 64 x 37, cached",RED),
       (IM_D_SML,"damage 9","shrunk to 42 x 37, cached",RED),
       (IM_REACH,"out of range","printed at x 242, y 100",BLUE),
       (IM_AMMO,"no ammunition","printed at x 248, y 100",BLUE)]
for k,(img,lab,sub,col) in enumerate(PANES):
    gx=X+(k%3)*(SW*S+34); gy=Y+(k//3)*(SH*S+62)
    im.paste(img.resize((SW*S,SH*S),Image.NEAREST),(gx,gy))
    d.rectangle([gx,gy,gx+SW*S-1,gy+SH*S-1],outline=col,width=2)
    d.text((gx,gy+SH*S+6),lab,fill=col,font=f_h)
    d.text((gx,gy+SH*S+26),sub,fill=DIM,font=f_l)
Y+=3*(SH*S+62)+6
Y=box(X,Y,3*(SW*S+34)-34,None,FG,[
 ("The whole area is one FillBox to black followed by whatever mode is current. F387_hzzz_MENUS_DrawActionArea does",FG,f_s),
 ("the first two; F385_xxxx_MENUS_DrawActionDamage does the last two and replaces the area for one game loop.",FG,f_s),
 ("",DIM,f_s),
 ("The menu is one bitmap in three sizes. Graphic 10 is 96 x 45, and the two shorter menus simply blit fewer rows of it -",FG,f_s),
 ("G500 stops at y 109 and G501 at y 97 - so the same artwork gives a three-row, two-row and one-row menu with no",FG,f_s),
 ("second graphic. All three names are always printed, padded to 12 characters with trailing spaces; for a one-action",FG,f_s),
 ("menu the other two are twelve spaces printed onto the black below the box, which costs nothing and needs no branch.",FG,f_s)])
LEFTB=Y

X2=2160; Y=118
d.text((X2,Y),"The idle tiles are a palette trick",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,860,None,FG,[
 ("Each champion gets a 20 x 35 tile at x = index * 22 + 233, filled C04_COLOR_CYAN, with the",FG,f_s),
 ("action-hand object's 16 x 16 icon blitted into the middle at y 95-110 with no transparency.",FG,f_s),
 ("",DIM,f_s),
 ("  G498_auc_Graphic560_PaletteChanges_ActionAreaObjectIcon",BLUE,f_m),
 ("  = %s"%str(PCH),GREEN,f_m),
 ("",DIM,f_s),
 ("Palette-change tables store colour * 10, so this maps every colour to 0 and only colour 12 to",FG,f_s),
 ("4. The icon becomes a flat black silhouette, and its DARKEST_GRAY pixels turn cyan and vanish",FG,f_s),
 ("into the tile. One table, no per-object artwork.",FG,f_s),
 ("",DIM,f_s),
 ("An object whose ActionSetIndex is 0 never gets that far: the icon buffer is filled with cyan",FG,f_s),
 ("instead, so the tile shows as empty. A champion who cannot act gets the tile shaded black.",FG,f_s)])
Y+=16
Y=box(X2,Y,860,"What the damage number costs",RED,[
 ("  damage > 40    graphic 14 at full size, 96 x 45, straight into G499",BLUE,f_m),
 ("  damage > 15    shrunk to 64 x 37, into G502 at 242-305, 81-117",BLUE,f_m),
 ("  otherwise      shrunk to 42 x 37, into G503 at 251-292, 81-117",BLUE,f_m),
 ("",DIM,f_s),
 ("The two shrunk versions are built once with BlitShrinkWithPaletteChanges and kept in the",FG,f_s),
 ("derived-bitmap cache, so the second hit of the same size costs nothing. The number is",FG,f_s),
 ("converted digit by digit and right-aligned by walking x back three pixels per digit from 274 -",FG,f_s),
 ("three, not six, so the digits deliberately overlap into a tighter group than normal text.",FG,f_s)])
Y+=16
Y=box(X2,Y,860,"Which actions you are offered",GREEN,[
 ("F389 picks the action set from the object in the action hand -",FG,f_s),
 ("G237_as_Graphic559_ObjectInfo[...].ActionSetIndex - or set 2 for an empty hand. An object",FG,f_s),
 ("whose index is 0 cannot be used to act at all and the click is dropped.",FG,f_s),
 ("",DIM,f_s),
 ("F383_xxxx_MENUS_SetActionList then filters. Slot 0 is always offered at minimum skill 1.",FG,f_s),
 ("Slots 1 and 2 carry a property byte: bit 7 means the object must still have a charge, and",FG,f_s),
 ("bits 6-0 are the minimum level in that action's own skill. Anything that fails is dropped and",FG,f_s),
 ("the list closes up, which is what decides between the three menu sizes.",FG,f_s)])
RIGHTB=Y

# middle: the 44 actions
X3=1310; Y=118
d.text((X3,Y),"All 44 actions",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"Seven parallel arrays in graphic 560, one entry each.",fill=DIM,font=f_s); Y+=24
d.text((X3,Y),"  #  name          ticks  dmg  hit  sta  def  skill       exp",fill=DIM,font=f_m); Y+=20
for i in range(44):
    nm=ANAMES[i]
    dead = nm in ("N","X")
    col=(96,98,108) if dead else (GOLD if DMGF[i]==0 else FG)
    d.text((X3,Y),"  %2d  %-13s %4d %4d %4d %4d %4d  %-10s %3d"%(i,nm,TICKS[i],DMGF[i],HIT[i],STAM[i],DEF[i],HID[SKI[i]],EXP[i]),fill=col,font=f_m)
    Y+=17
Y+=10
Y=box(X3,Y,800,None,FG,[
 ("Grey rows are placeholders - the names are literally \"N\" and \"X\" and every column is zero.",FG,f_s),
 ("Gold rows do no melee damage: spells, shields, and the odd ones like BLOW HORN and FLIP.",FG,f_s),
 ("\"def\" is signed and mostly negative - most actions leave you more exposed while they run.",FG,f_s),
 ("PARRY at +29 and BLOCK at +36 are the only ones that really defend.",FG,f_s)])
MIDB=Y

# bottom: action sets
YY=max(LEFTB,MIDB,RIGHTB)+30
d.text((X,YY),"The 44 action sets, and every object that offers one",fill=ACC,font=f_sh); YY+=34
col=0; y0=YY; ymax=YY
for a in sorted(SETS):
    objs=", ".join(dict.fromkeys(SETS[a]))
    if len(objs)>52: objs=objs[:49]+"..."
    gx=X+col*1560
    d.text((gx,YY),"  set %2d   %-40s  %s"%(a,setdesc(a),objs),fill=FG,font=f_m)
    YY+=18
    if YY>y0+18*18 and col==0: col=1; ymax=max(ymax,YY); YY=y0
ymax=max(ymax,YY)
YY=ymax+14
YY=box(X,YY,3080,None,FG,[
 ("  set  2   PUNCH / KICK / WAR CRY                    the empty hand - hard-coded in F389, not reached through any object",GOLD,f_m),
 ("",DIM,f_s),
 ("Sets 0, 3, 4 and 25 are placeholders. Set 34 is not: it is a complete, working entry - SWING / PARRY / SPIT at level 3,",FG,f_s),
 ("requiring a charge - and no object in the game points at it. The only thing that can SPIT is the Dragon Spit, and that",FG,f_s),
 ("weapon is wired to set 5, plain SWING. An entire weapon behaviour is sitting in the data with nothing to trigger it.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("action_area.png"); print("ok",im.size)
