import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np
SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL0=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=raw(558); G559=raw(559)
ASP=[]
for k in range(27):
    b=G558[832+12*k:832+12*k+12]
    nb,db=struct.unpack_from('>2H',b,0)
    ASP.append(dict(nb=nb,bwF=b[4],hF=b[5],bwS=b[6],hS=b[7],bwA=b[8],hA=b[9],
                    cs=(b[10]>>4)&0xF,tc=b[10]&0xF,r9=b[11]&0xF,r10=(b[11]>>4)&0xF))
RSET=[]
for k in range(13):
    o=650+14*k
    RSET.append(dict(rgb=list(struct.unpack_from('>6H',G558,o)),d2=G558[o+12],d3=G558[o+13]))
NAMES={0:'Giant Scorpion / Scorpion',1:'Swamp Slime / Slime Devil',2:'Giggler',3:'Wizard Eye / Flying Eye',
4:'Pain Rat / Hellhound',5:'Ruster',6:'Screamer',7:'Rock / Rockpile',8:'Ghost / Rive',9:'Stone Golem',
10:'Mummy',11:'Black Flame',12:'Skeleton',13:'Couatl',14:'Vexirk',15:'Magenta Worm / Worm',
16:'Trolin / Ant Man',17:'Giant Wasp / Muncher',18:'Animated Armour / Deth Knight',19:'Materializer / Zytaz',
20:'Water Elemental',21:'Oitu',22:'Demon',23:'Lord Chaos',24:'Red Dragon',25:'Lord Order',26:'Grey Lord'}
CI=[]
for i in range(27):
    o=676+26*i
    attr,gi=struct.unpack_from('>2H',G559,o+2)
    mt,at,de,bh,ak,pa,dx=G559[o+6:o+13]
    rng,prop,res,anim,wp=struct.unpack_from('>5H',G559,o+14)
    CI.append(dict(i=i,name=NAMES[i],asp=G559[o],snd=G559[o+1],attr=attr,gfx=gi,mv=mt,atk=at,dfn=de,hp=bh,
                   att=ak,psn=pa,dex=dx,rng=rng,prop=prop,res=res,anim=anim,wound=wp,atype=G559[o+24]))
def creature_pal(a):
    p=list(PAL0)
    p[9]=st_to_rgb(RSET[8]['rgb'][0]); p[10]=st_to_rgb(RSET[12]['rgb'][0])
    if a['r9']:  p[9] =st_to_rgb(RSET[a['r9']-1]['rgb'][0])
    if a['r10']: p[10]=st_to_rgb(RSET[a['r10']-1]['rgb'][0])
    return p
def front_img(ci,scale=1,bgcol=(46,46,56)):
    a=ASP[ci['asp']]; gg=grid(446+a['nb']); p=creature_pal(a); tc=a['tc']
    h=len(gg); w=len(gg[0])
    im2=Image.new('RGB',(w,h))
    im2.putdata([bgcol if gg[y][x]==tc else p[gg[y][x]] for y in range(h) for x in range(w)])
    return im2.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im2

# ---- where they are ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
placed=collections.Counter(); lvls=collections.defaultdict(set); groups=0; creatures=0
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=4: continue
    gr=w0.group(ti); groups+=1
    placed[gr['type']]+=gr['count']; creatures+=gr['count']
    lvls[gr['type']].add(mi['level'])
gen=collections.Counter(); genlv=collections.defaultdict(set)
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=3 or (sq>>5)&7 in (0,6): continue
    se=w0.sensor(ti)
    if se['type']==6: gen[se['data']]+=1; genlv[se['data']].add(mi['level'])
allowed=collections.defaultdict(set)
for m in w0.maps_info():
    for c in w0.allowed_creatures(m): allowed[c].add(m['level'])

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
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12); f_b=F(14,True); f_xs=F(11)
im=Image.new('RGB',(3400,3000),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the creatures",fill=FG,font=f_t)
d.text((40,68),"Twenty-seven types, 303 of them placed by hand. Two are never placed at all, and one of those three is the same monster three times over.",fill=DIM,font=f_s)
def box(x,y,wd,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
X=40; Y=118
d.text((X,Y),"All twenty-seven, front view, with their own replacement colours applied",fill=ACC,font=f_sh); Y+=32
CW=240; CH=250; PERROW=7
for i in range(27):
    c=CI[i]; a=ASP[c['asp']]
    gx=X+(i%PERROW)*CW; gy=Y+(i//PERROW)*CH
    img=front_img(c,2)
    d.rounded_rectangle([gx,gy,gx+CW-16,gy+CH-26],6,fill=(46,46,56),outline=BOXED,width=1)
    px=gx+(CW-16-img.width)//2; py=gy+(CH-26-40-img.height)//2+4
    if img.width>CW-20:
        img=front_img(c,1); px=gx+(CW-16-img.width)//2
    im.paste(img,(max(gx+2,px),max(gy+2,py)))
    col = RED if placed.get(i,0)==0 else (GOLD if placed.get(i,0)>=30 else FG)
    d.text((gx+6,gy+CH-26-38),"%d  %s"%(i,NAMES[i].split(" / ")[0]),fill=col,font=f_b)
    if " / " in NAMES[i]: d.text((gx+6,gy+CH-26-24),"aka "+NAMES[i].split(" / ")[1],fill=DIM,font=f_xs)
    d.text((gx+6,gy+CH-26-10),"gfx %d   %d placed   %d gen"%(446+a['nb'],placed.get(i,0),gen.get(i,0)),fill=DIM,font=f_xs)
Y+=4*CH+10
Y=box(X,Y,PERROW*CW-16,None,FG,[
 ("Each creature's bitmaps start at C446_GRAPHIC_FIRST_CREATURE + FirstNativeBitmapRelativeIndex and run front, side, back, attack - whichever of those the",FG,f_s),
 ("GraphicInfo word says exist. Colours 9 and 10 in every creature bitmap are placeholders: F093_xxxx_DUNGEONVIEW_ApplyCreatureReplacementColors rewrites",FG,f_s),
 ("those two palette entries per creature from G220_as_Graphic558_CreatureReplacementColorSets, thirteen sets of six ST colours - one per dungeon brightness -",FG,f_s),
 ("plus two more entries used as palette changes when the creature is drawn shrunk at D2 and D3. The pictures above have that substitution applied; without it",FG,f_s),
 ("the worms would be gold and the demons flesh-coloured.",GOLD,f_s)])
TOPB=Y+20
ATYPE={0:'normal',1:'fire',2:'self',3:'blunt',4:'sharp',5:'magic',6:'psychic',7:'lightning'}
SIZE={0:'1/4',1:'1/2',2:'full'}
X2=1800; Y=118
d.text((X2,Y),"CREATURE_INFO  -  graphic 559, offset 676, 27 records of 26 bytes",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,1560,None,FG,[
 ("typedef struct {                          Ranges       M54 sight (0-3)  M55 smell (8-11)  M56 attack (12-15)",BLUE,f_m),
 ("        unsigned char CreatureAspectIndex;  Properties   M57 fear resist   M58 experience    M59 wariness",BLUE,f_m),
 ("        unsigned char AttackSoundOrdinal;   Resistances  M60 fire (4-7)    M61 poison (8-11)",BLUE,f_m),
 ("        unsigned int  Attributes;           Attributes   size, side attack, prefer back row, attack any",BLUE,f_m),
 ("        unsigned int  GraphicInfo;                       champion, levitation, non-material, drop fixed",BLUE,f_m),
 ("        unsigned char MovementTicks;   /* 255 = immobile */   possessions, keep thrown sharp weapons, see",BLUE,f_m),
 ("        unsigned char AttackTicks;                       invisible, night vision, archenemy, M51 height",BLUE,f_m),
 ("        unsigned char Defense;              WoundProb    four nibbles: head, legs, torso, feet",BLUE,f_m),
 ("        unsigned char BaseHealth;",BLUE,f_m),
 ("        unsigned char Attack;",BLUE,f_m),
 ("        unsigned char PoisonAttack;",BLUE,f_m),
 ("        unsigned char Dexterity;  /* 1 byte of padding */",BLUE,f_m),
 ("        unsigned int  Ranges; Properties; Resistances; AnimationTicks; WoundProbabilities;",BLUE,f_m),
 ("        unsigned char AttackType; /* 1 byte of padding */",BLUE,f_m),
 ("} CREATURE_INFO;",BLUE,f_m),
 ("",DIM,f_s),
 ("The offset falls out of the reverse-declaration layout of graphic 559 and closes on the known anchors:",FG,f_s),
 ("G258 at 0, G257 at 4, G256 at 260, G255 at 324, G254 at 580, ... G243 at 676, G242 at 1378, G241 at 1394,",FG,f_s),
 ("G240 at 1448, G239 at 1450, G238 at 1682, G237 at 1958, G236 at 3038, G235 at 3054, G234 at 3070.",FG,f_s)])
Y+=18
d.text((X2,Y),"Every creature, every number",fill=ACC,font=f_sh); Y+=32
d.text((X2,Y),"   # creature                       mv  atk  def   hp  att psn dex  sight smell rng  fear  exp  wary  fire psn  type      size hgt  placed gen",fill=DIM,font=f_m); Y+=20
for c in CI:
    rng=c['rng']; prop=c['prop']; res=c['res']; a=c['attr']
    sight=rng&0xF; smell=(rng>>8)&0xF; arng=rng>>12
    fear=(prop>>4)&0xF; exp=(prop>>8)&0xF; wary=prop>>12
    fire=(res>>4)&0xF; psn=(res>>8)&0xF
    mv = "IMM" if c['mv']==255 else str(c['mv'])
    col = RED if placed.get(c['i'],0)==0 else (GOLD if c['i'] in (23,25,26) else FG)
    d.text((X2,Y),"  %2d %-28s %4s %4d %4d %4d %4d %3d %3d   %2d    %2d   %2d   %3s  %3s   %3s   %3s %3s  %-9s %-4s %d   %4d %3d"%(
        c['i'],c['name'],mv,c['atk'],c['dfn'],c['hp'],c['att'],c['psn'],c['dex'],sight,smell,arng,
        "IMM" if fear==15 else str(fear),str(exp),str(wary),
        "IMM" if fire==15 else str(fire),"IMM" if psn==15 else str(psn),
        ATYPE.get(c['atype'],'?'),SIZE.get(a&3,'?'),(a>>7)&3,placed.get(c['i'],0),gen.get(c['i'],0)),
        fill=col,font=f_m); Y+=17
Y+=10
Y=box(X2,Y,1560,"Three creatures that are one creature",GOLD,[
 ("   23 Lord Chaos    attr 38AA  gfx 0038   mv 12  atk 22  def 255  hp 180  att 210  dex 130  rng 6369",GOLD,f_m),
 ("   25 Lord Order    attr 38AA  gfx 0000   mv 12  atk 22  def 255  hp 180  att 210  dex 130  rng 6369",GOLD,f_m),
 ("   26 Grey Lord     attr 38AA  gfx 0000   mv 12  atk 22  def 255  hp 180  att 210  dex 130  rng 6369",GOLD,f_m),
 ("",DIM,f_s),
 ("Identical in all twenty-six bytes except the GraphicInfo word, which for Lord Order and the Grey Lord is zero -",FG,f_s),
 ("they have a front bitmap and nothing else: no side view, no back view, no attack frame. They can only ever be",FG,f_s),
 ("seen head on.",FG,f_s),
 ("",DIM,f_s),
 ("Neither is placed anywhere in the dungeon and no generator makes one - 0 groups, 0 spawners. But both appear in",RED,f_s),
 ("level 12's allowed-creature list, so their graphics are loaded with the level. They exist only as what Lord",FG,f_s),
 ("Chaos becomes when the Firestaff is used on him.",GOLD,f_s),
 ("",DIM,f_s),
 ("Attributes 0x38AA sets MASK0x2000_ARCHENEMY, and GROUP1.C checks that flag twice: to give up processing the",FG,f_s),
 ("creature's events once G302_B_GameWon is set, and to count the Fluxcages around it.",FG,f_s)])
Y+=18
Y=box(X2,Y,1560,"Where they are allowed to be",VIOLET,[
 ("Every map carries a short list of allowed creature types, and F096 loads only those creatures' graphics. That",FG,f_s),
 ("list is also what F139_aqzz_DUNGEON_IsCreatureAllowedOnMap tests, so a creature carried through a teleporter",FG,f_s),
 ("onto a map that does not list it is destroyed on arrival.",FG,f_s),
 ("",DIM,f_s),
 ("Nineteen of the twenty-seven appear on exactly one level. Only four are allowed on three: the Giggler (7, 9, 10),",FG,f_s),
 ("the Screamer (1, 3, 4), the Skeleton (5, 7, 9) and the Giant Wasp (3, 5, 10). The Mummy is the only one on four",FG,f_s),
 ("(1, 2, 3, 7).",FG,f_s),
 ("",DIM,f_s),
 ("182 groups holding 303 creatures are placed by hand. The commonest is the Trolin at 47, then the Skeleton at 42,",GOLD,f_s),
 ("the Mummy at 38 and the Screamer at 30. There is exactly one Lord Chaos and exactly one Red Dragon in the game.",GOLD,f_s),
 ("",DIM,f_s),
 ("Five types have no generator at all and exist only where the designers put them: the Ruster, the Stone Golem,",FG,f_s),
 ("the Vexirk, the Animated Armour and the Demon - plus the three Lords and the Dragon.",FG,f_s)])
Y+=18
Y=box(X2,Y,1560,"Odd numbers",CYAN,[
 ("   MovementTicks 255 means immobile - GROUP1.C refuses the move outright. Only the Black Flame is.",CYAN,f_m),
 ("   The Screamer (120) and the Rock (185) are not immobile, merely almost.",CYAN,f_m),
 ("",DIM,f_s),
 ("   Defense 255 - Lord Chaos, Lord Order, the Grey Lord.  Next highest is the Stone Golem at 240.",CYAN,f_m),
 ("   BaseHealth 255 and Attack 255 - the Red Dragon, the only creature maxed in both.",CYAN,f_m),
 ("   Dexterity 150 - the Giant Wasp, which also has Defense 180 and BaseHealth 8. It is very hard to hit",CYAN,f_m),
 ("   and dies to one blow.",CYAN,f_m),
 ("",DIM,f_s),
 ("   Poison attack: only six creatures carry one - the Giant Scorpion (240), the Couatl (100), the Magenta",CYAN,f_m),
 ("   Worm (35), the Giant Wasp (20), the Swamp Slime (15) and the Rock (5).",CYAN,f_m),
 ("",DIM,f_s),
 ("   Attack range above 1 means it can strike without closing. Nine of the twenty-seven can: the Swamp Slime,",CYAN,f_m),
 ("   Wizard Eye, Materializer and Red Dragon at 3, the Vexirk and Demon at 4, and the three Lords at 6.",CYAN,f_m)])

a2=np.array(im); mask=(np.abs(a2.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("creatures.png"); print("ok",im2.size)
