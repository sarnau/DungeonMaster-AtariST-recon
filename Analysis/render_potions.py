import sys, os, struct, collections
exec(open("spell_data.py").read())       # PAL, raw, grid, FONT, SPELLS, ROWS, POTION names...
SPELLNAMES=dict((s['type'],s['text']) for s in SPELLS if s['kind']=='potion')
SPELLSKILL=dict((s['type'],(s['skillname'],s['base'])) for s in SPELLS if s['kind']=='potion')
exec(open("potion_data.py").read())      # POT, PNAME, W, CNT

# ---------------------------------------------------------------- object data
G558=raw(558)
OASPECT=[list(G558[1642+6*a:1642+6*a+6]) for a in range(85)]
import csv as _csv
OI={}
for r in _csv.DictReader(open("DM v1.2 English/object_info.csv")):
    if r['thingType']=='potion': OI[int(r['type'])]=r
ICONF=(0,32,64,96,128,160,192)
def icon_img(idx,scale=4,bg=(46,46,56)):
    k=0
    while k<7 and ICONF[k]<=idx: k+=1
    k-=1
    g=grid(42+k); li=idx-ICONF[k]; sx=(li&15)<<4; sy=li&0x0FF0
    im2=Image.new('RGB',(16,16))
    im2.putdata([bg if g[sy+r][sx+c]==0 else PAL[g[sy+r][sx+c]] for r in range(16) for c in range(16)])
    return im2.resize((16*scale,16*scale),Image.NEAREST)
def gfx_img(gi,scale=4,transp=10,bg=(46,46,56)):
    g=grid(gi); h=len(g); w=len(g[0])
    im2=Image.new('RGB',(w,h))
    im2.putdata([bg if g[r][c]==transp else PAL[g[r][c]] for r in range(h) for c in range(w)])
    return im2.resize((w*scale,h*scale),Image.NEAREST)
def rune_img(c,scale=5,fg=(120,230,225)):
    im2=Image.new('RGBA',(5*scale,6*scale),(0,0,0,0)); d2=ImageDraw.Draw(im2)
    for r in range(6):
        for k in range(5):
            if (FONT[r*128+c]>>(4-k))&1: d2.rectangle([k*scale,r*scale,k*scale+scale-1,r*scale+scale-1],fill=fg+(255,))
    return im2
RUNE=['_','LO','UM','ON','EE','PAL','MON']
def powrune(p): return RUNE[min(6,p//40)]

BLANKICONS={148,149,150,164,165,166}
CNTP=collections.Counter(p['type'] for p in POT)
LEVELS=collections.defaultdict(set)
for p in POT: LEVELS[p['type']].add(p['level'])

# ---------------------------------------------------------------- style
def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102); CARD=(46,46,56)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90)
VIOLET=(182,162,240); CYAN=(120,230,225)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(17,True)

IMW,IMH=3400,1990
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the potions",fill=FG,font=f_t)
d.text((40,72),"Twenty-one potion types, four bytes each, one hidden strength value - and eight of the twenty-one can never exist in the game at all.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- A: the 21 types
X=40; Y=118
d.text((X,Y),"All twenty-one types - green is placed in the dungeon, gold can only be brewed, red can never exist",fill=ACC,font=f_sh); Y+=34
CW=477; CH_=196
for t in range(21):
    gx=X+(t%7)*CW; gy=Y+(t//7)*CH_
    w=CW-14; h=CH_-14
    n=CNTP.get(t,0); brew=SPELLNAMES.get(t)
    col = GREEN if n else (GOLD if brew else RED)
    fillc = CARD if n else ((40,38,28) if brew else (44,28,28))
    d.rounded_rectangle([gx,gy,gx+w,gy+h],8,fill=fillc,outline=col if not n else BOXED,width=1)
    ic=int(OI[t]['icon']); asp=int(OI[t]['aspect'])
    g=icon_img(ic,4,fillc); im.paste(g,(gx+12,gy+14))
    if ic in BLANKICONS:
        d.rectangle([gx+12,gy+14,gx+75,gy+77],outline=(150,80,80),width=1)
        d.line([gx+12,gy+14,gx+75,gy+77],fill=(150,80,80)); d.line([gx+12,gy+77,gx+75,gy+14],fill=(150,80,80))
        d.text((gx+90,gy+66),"the icon tile is blank - no artwork",fill=(190,120,120),font=f_xs)
    tx=gx+90
    d.text((tx,gy+12),PNAME[t],fill=col,font=f_n)
    d.text((tx,gy+34),"type %d   icon %d   aspect %d"%(t,ic,asp),fill=(112,114,124),font=f_xs)
    drink = 'mouth' in OI[t]['slots']
    d.text((tx,gy+50),"drinkable" if drink else "cannot be drunk",fill=GREEN if drink else (150,120,120),font=f_xs)
    yy=gy+84
    if brew:
        d.text((gx+12,yy),"brewed by  %s"%brew,fill=CYAN,font=f_b)
        sk,bl=SPELLSKILL[t]
        d.text((gx+12,yy+18),"%s, level %d with LO"%(sk,bl+1),fill=DIM,font=f_xs)
    else:
        d.text((gx+12,yy),"no spell makes it",fill=(150,120,120),font=f_b)
        d.text((gx+12,yy+18),"-",fill=DIM,font=f_xs)
    yy=gy+128
    if n:
        d.text((gx+12,yy),"%d in the dungeon"%n,fill=FG,font=f_b)
        d.text((gx+12,yy+18),"levels "+", ".join(str(v) for v in sorted(LEVELS[t])),fill=DIM,font=f_xs)
        pw=sorted(set(p['power'] for p in POT if p['type']==t))
        if t not in (15,20):
            d.text((gx+12,yy+34),"power "+", ".join(str(v) for v in pw),fill=GOLD,font=f_xs)
    else:
        d.text((gx+12,yy),"never placed",fill=(190,140,140),font=f_b)
        if not brew: d.text((gx+12,yy+18),"unreachable in Dungeon Master",fill=RED,font=f_xs)
Y+=3*CH_+18

# ---------------------------------------------------------------- columns
C1,C2,C3=40,1160,2280; CWID=1040
y1=Y
d.text((C1,y1),"On the floor there are only four pictures",fill=ACC,font=f_sh); y1+=32
FL=[(363,2,"aspect 2 - every drinkable potion",[6,7,8,9,10,11,12,13,14,15]),
    (428,67,"aspect 67 - the six rune potions",[0,1,2,3,4,5]),
    (429,68,"aspect 68 - the four bombs",[16,17,18,19]),
    (441,80,"aspect 80 - the empty flask",[20])]
xx=C1
for gi,asp,cap,ts in FL:
    g=gfx_img(gi,5)
    d.rounded_rectangle([xx,y1,xx+250,y1+150],8,fill=CARD,outline=BOXED,width=1)
    im.paste(g,(xx+(250-g.width)//2,y1+10))
    d.text((xx+10,y1+112),"graphic %d"%gi,fill=FG,font=f_b)
    d.text((xx+10,y1+128),cap.split(' - ')[1],fill=DIM,font=f_xs)
    xx+=262
y1+=164
y1=box(C1,y1,CWID,None,FG,[
 ("G209_as_Graphic558_ObjectAspects[85] at offset 1642 of graphic 558 gives each object one bitmap for the",FG,f_s),
 ("dungeon view. All ten drinkable potions share aspect 2, all four bombs share aspect 68, and the six rune",FG,f_s),
 ("potions share aspect 67 - so a flask lying on the floor tells you nothing but which family it belongs to.",GOLD,f_s),
 ("The inventory icons go further. Icons 148, 149 and 150 - MON, UM and DES POTION - and 164, 165 and 166 -",GOLD,f_s),
 ("the KATH, PEW and RA BOMB - are blank 16 x 16 tiles. Not placeholders: nothing was ever drawn there, and",GOLD,f_s),
 ("those six are six of the eight objects that can never exist in the game.",GOLD,f_s)])
y1+=20
y1=box(C1,y1,CWID,"The POTION thing - four bytes",ACC,[
 ("typedef struct {",BLUE,f_m),
 ("        THING Next;",BLUE,f_m),
 ("        unsigned int Power        :8;    /* 0..255 */",BLUE,f_m),
 ("        unsigned int Type         :7;",BLUE,f_m),
 ("        unsigned int DoNotDiscard :1;",BLUE,f_m),
 ("} POTION;",BLUE,f_m),
 ("",FG,f_s),
 ("Weight is not in ObjectInfo at all - F140_yzzz_DUNGEON_GetObjectWeight hard-codes it: 3 for any potion,",FG,f_s),
 ("1 for an EMPTY FLASK. Filling a flask therefore adds exactly 0.2 kg to the champion's load, and the code",FG,f_s),
 ("that brews or fills one always measures the weight before and after and adjusts Load by the difference.",FG,f_s),
 ("Every one of the 55 potions placed in the dungeon has DoNotDiscard set - not one can be garbage-collected.",GOLD,f_s)])

y2=Y
d.text((C2,y2),"Strength is a rune, and only a priest can read it",fill=ACC,font=f_sh); y2+=32
d.rounded_rectangle([C2,y2,C2+CWID,y2+150],10,fill=BOXBG,outline=BOXED,width=2)
d.text((C2+15,y2+12),"String[0] = '_' + Power / 40;      /* F342_xxxx_INVENTORY_DrawPanel_Object */",fill=BLUE,font=f_m2)
xr=C2+22
for k in range(7):
    ch=95+k
    g=rune_img(ch,6,CYAN if k else (200,140,140)); im.paste(g,(xr+8,y2+48),g)
    d.text((xr,y2+92),RUNE[k],fill=FG,font=f_b)
    lo=k*40; hi=min(255,k*40+39)
    d.text((xr,y2+110),"%d-%d"%(lo,hi) if k else "0-39",fill=DIM,font=f_xs)
    d.text((xr,y2+126),"char %d"%ch,fill=(100,102,112),font=f_xs)
    xr+=140
y2+=164
y2=box(C2,y2,CWID,None,FG,[
 ("Character 95 is a plain underscore; 96 to 101 are the six power runes of the spell system. So a potion's",FG,f_s),
 ("name in the object panel reads ON VI POTION or PAL YA POTION, with the strength drawn as a rune in front.",FG,f_s),
 ("The line is only built when the champion whose inventory is open has PRIEST level 2 or better - at level 1",GOLD,f_s),
 ("the potion shows no strength at all.",GOLD,f_s),
 ("BUG0_49  the exception that suppresses the rune is written for the WATER FLASK only, not the EMPTY FLASK.",RED,f_s),
 ("Drinking a potion sets Type to EMPTY FLASK but never clears Power, so an emptied flask keeps showing the",RED,f_s),
 ("rune of whatever it last held - and a flask that was always empty shows a stray underscore.",RED,f_s)])
y2+=20
y2=box(C2,y2,CWID,"Brewing, and what the strength is worth",ACC,[
 ("F412 sets  Potion->Type = M68_SPELL_TYPE(spell);  Potion->Power = random(16) + powerOrdinal * 40;",BLUE,f_m2),
 ("",FG,f_s),
 ("so a LO potion is 40-55 and a MON potion 240-255 - the power rune you cast with is exactly the rune the",FG,f_s),
 ("potion then displays. Ten of the fifteen numbered potions can be brewed; MON, UM, DES, SAR and ZO cannot.",FG,f_s),
 ("",FG,f_s),
 ("adjusted = Power / 25 + 8            /* 8..18, used by ROS, DANE, NETA and YA */",BLUE,f_m2),
 ("counter  = ((511 - Power) / (32 + (Power + 1) / 8)) >> 1   /* 6 at LO, 3 at ON, 2 at MON */",BLUE,f_m2),
 ("",FG,f_s),
 ("VI and MA restore MaximumHealth / counter and MaximumStamina / counter, so a MON potion is worth half a",FG,f_s),
 ("champion's bar and a LO one a sixth of it. F348 caps every statistic at 170 in version 1.2 and halves the",FG,f_s),
 ("gain above 120 and again above 150 - in the 1.0 releases the cap was 255 with no diminishing returns at all.",GOLD,f_s)])

y3=Y
d.text((C3,y3),"Drinking - F349_dzzz_INVENTORY_ProcessCommand70_ClickOnMouth",fill=ACC,font=f_sh); y3+=32
y3=box(C3,y3,CWID,None,FG,[
 ("The very first thing it does is refuse anything without the mouth bit:",FG,f_s),
 ("if (!M07_GET(ObjectInfo[...].AllowedSlots, MASK0x0001_MOUTH)) return;",BLUE,f_m2),
 ("",FG,f_s),
 ("ROS POTION    dexterity += Power/25 + 8",GREEN,f_m2),
 ("KU POTION     strength  += Power/35 + 5        /* 5..12, the stingiest of the four */",GREEN,f_m2),
 ("DANE POTION   wisdom    += Power/25 + 8",GREEN,f_m2),
 ("NETA POTION   vitality  += Power/25 + 8",GREEN,f_m2),
 ("BRO POTION    F323_lzzz_CHAMPION_Unpoison - cures poison outright, Power is ignored",GREEN,f_m2),
 ("MA POTION     stamina   += min(max - current, MaximumStamina / counter)",GREEN,f_m2),
 ("YA POTION     shield defense += adjusted * 1.5, quartered if already over 50, (v*v) ticks",GREEN,f_m2),
 ("EE POTION     mana = min(900, current + adjusted + (adjusted - 8)), excess over the maximum halved",GREEN,f_m2),
 ("VI POTION     health += MaximumHealth / counter, then heals wounds max(1, Power/42) times",GREEN,f_m2),
 ("WATER FLASK   water += 1600, capped at 2048",GREEN,f_m2),
 ("MON UM DES VEN SAR ZO   no mouth slot - the game will not let you drink them",RED,f_m2),
 ("KATH PEW RA FUL BOMB    no mouth slot",RED,f_m2),
 ("",FG,f_s),
 ("Whatever it was, the flask becomes an EMPTY FLASK afterwards and can be refilled at a fountain or reused",FG,f_s),
 ("for a potion spell. VI is the only potion that touches Wounds, and it clears them by ANDing the wound mask",FG,f_s),
 ("with a random word, retrying up to ten times until at least one wound actually goes.",FG,f_s)])
y3+=20
y3=box(C3,y3,CWID,"Throwing - the two potions with an action",ACC,[
 ("VEN POTION and FUL BOMB are the only potions with a non-zero ActionSet, and it is set 42: a single THROW",FG,f_s),
 ("action, skill Throw, 5 experience, no stamina cost and no cooldown.",FG,f_s),
 ("On impact PROJEXPL swaps the potion for an explosion and uses the potion's Power as the attack value:",FG,f_s),
 ("case C03_POTION_VEN_POTION: ExplosionThing = C0xFF87_THING_EXPLOSION_POISON_CLOUD;",BLUE,f_m2),
 ("case C19_POTION_FUL_BOMB:   ExplosionThing = C0xFF80_THING_EXPLOSION_FIREBALL;",BLUE,f_m2),
 ("        ExplosionAttack = Potion->Power;   /* not the projectile's kinetic energy */",BLUE,f_m2),
 ("",FG,f_s),
 ("A thrown VEN POTION is therefore the OH VEN spell and a FUL BOMB is FUL IR, at a strength written into the",GOLD,f_s),
 ("dungeon rather than rolled from the caster. The potion object is destroyed; the flask is not recovered.",GOLD,f_s),
 ("The twelve FUL BOMBs in the dungeon run from power 120 to 255 - the four at 255 on levels 9, 10 and 11 hit",FG,f_s),
 ("as hard as a MON FUL IR from an archmage.",FG,f_s)])


# ---------------------------------------------------------------- E: census
BY=max(y1,y2,y3)+40
d.text((C1,BY),"Every potion in the dungeon - 55 objects on twelve of the fourteen levels",fill=ACC,font=f_sh)
by=collections.defaultdict(list)
for p in POT: by[p['level']].append(p)
SHORT={3:'VEN',6:'ROS',7:'KU',8:'DANE',9:'NETA',10:'BRO',12:'YA',14:'VI',15:'WATER FLASK',19:'FUL BOMB',20:'EMPTY FLASK'}
rows=[]
for lv in range(14):
    ps=sorted(by[lv],key=lambda p:(p['type'],-p['power']))
    if not ps:
        rows.append(("level %-2d   -    nothing at all"%lv,(120,120,132),f_m)); continue
    parts=[]
    for p in ps:
        s2=SHORT[p['type']]
        if p['type'] not in (15,20): s2+=" "+powrune(p['power'])
        if p['inchest']: s2+="*"
        if p['oncreature']: s2+="~"
        parts.append(s2)
    rows.append(("level %-2d  %2d    %s"%(lv,len(ps),", ".join(parts)),FG,f_m))
e1=box(C1,BY+32,2260,None,FG,rows+[
 ("",FG,f_s),
 ("* inside a chest      ~ carried by a creature      the rune is the strength the object panel would show",DIM,f_s),
 ("Levels 12 and 13 have no potion of any kind, and level 0 has exactly one - the EMPTY FLASK in WUUF THE",FG,f_s),
 ("BIKA's starting kit. Sixteen of the fifty-five are empty flasks and twelve are FUL BOMBs, so barely half",FG,f_s),
 ("the potions in Dungeon Master are potions.",FG,f_s)])

d.text((C3,BY),"Odd corners",fill=ACC,font=f_sh)
e2=box(C3,BY+32,CWID,None,FG,[
 ("DUNGEON.DAT holds 56 POTION records and 55 of them are placed. The odd one out is record 37, whose Next",GOLD,f_s),
 ("field is C0xFFFF_THING_NONE - the marker F166_szzz_DUNGEON_GetUnusedThing looks for. It is a free slot, and",GOLD,f_s),
 ("the type left lying in it says DES POTION: the only DES POTION in the game, in a record nothing points to.",GOLD,f_s),
 ("",FG,f_s),
 ("Eight types can never exist: MON, UM, DES, SAR and ZO POTION and the KATH, PEW and RA BOMB. No spell brews",RED,f_s),
 ("them and none is placed. MA POTION and EE POTION are never placed either, but YA and ZO BRO RA make them.",RED,f_s),
 ("",FG,f_s),
 ("A fountain refills things. F377 checks the object in the leader's hand: a WATER or WATERSKIN gets",FG,f_s),
 ("ChargeCount = 3, and an EMPTY FLASK becomes a WATER FLASK. Anything else falls through to an ordinary",FG,f_s),
 ("touch of the front wall. That is the only way to make a WATER FLASK - no spell produces one.",FG,f_s),
 ("",FG,f_s),
 ("VEN POTION is the only potion that is both undrinkable and throwable, and the only one whose spell",FG,f_s),
 ("(ZO VEN) makes something the caster cannot use on themselves.",FG,f_s),
 ("",FG,f_s),
 ("The KU POTION is the meanest of the four statistic potions: Power/35 + 5 gives 5 to 12 points where the",FG,f_s),
 ("other three give Power/25 + 8, that is 8 to 18. Strength is the expensive statistic.",FG,f_s)])

im.save("potions.png"); print("ok",im.size,"end",max(e1,e2))
