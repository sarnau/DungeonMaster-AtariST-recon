import sys, os, struct, collections
exec(open("armour_data.py").read())

ICONF=(0,32,64,96,128,160,192)
def icon_img(idx,scale=2,bg=(46,46,56)):
    k=0
    while k<7 and ICONF[k]<=idx: k+=1
    k-=1
    g=grid(42+k); li=idx-ICONF[k]; sx=(li&15)<<4; sy=li&0x0FF0
    im2=Image.new('RGB',(16,16))
    im2.putdata([bg if g[sy+r][sx+c]==0 else PAL[g[sy+r][sx+c]] for r in range(16) for c in range(16)])
    return im2.resize((16*scale,16*scale),Image.NEAREST)
def gfx_img(gi,scale=3,transp=10,bg=(46,46,56)):
    g=grid(gi); h=len(g); w=len(g[0])
    im2=Image.new('RGB',(w,h))
    im2.putdata([bg if g[r][c]==transp else PAL[g[r][c]] for r in range(h) for c in range(w)])
    return im2.resize((w*scale,h*scale),Image.NEAREST)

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
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200)
SLOTCOL={'head':CYAN,'torso':GOLD,'legs':GREEN,'feet':PINK,'neck/torso':VIOLET,'hands':BLUE,'-':BLUE}
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True)

MAGIC={53:('DEXHELM','dexterity +10'),24:('CROWN OF NERRA','wisdom +10'),
       55:('POWERTOWERS','strength +10'),54:('FLAMEBAIN','anti-fire +12'),
       1:('CLOAK OF NIGHT','dexterity +8, in the torso slot or on the neck'),
       15:('ELVEN BOOTS','maximum load +1/16'),56:('BOOTS OF SPEED','one movement tick faster')}

IMW,IMH=3400,2240
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the armour",fill=FG,font=f_t)
d.text((40,72),"Fifty-eight pieces, four bytes of definition each, and a defence system that only ever asks what you are wearing on the part that was hit.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- A: the table
X=40; Y=118
d.text((X,Y),"All fifty-eight - ARMOUR_INFO, 58 records of 4 bytes at offset 1450 of graphic 559",fill=ACC,font=f_sh); Y+=34
HW=760
COLS=[(38,"name"),(196,"worn on"),(282,"wt"),(322,"def"),(366,"sharp"),(414,"vs sharp"),(482,"chest"),(534,"in dungeon")]
for half in (0,1):
    for x,t in COLS: d.text((X+half*HW+x,Y),t,fill=DIM,font=f_xs)
Y+=18
for half in (0,1): d.line([(X+half*HW,Y),(X+half*HW+700,Y)],fill=(70,70,82))
Y+=6
RH=31
order=sorted(range(58),key=lambda t:(('head','torso','legs','feet','neck/torso','hands','-').index(wornslot(OINFO[69+t]['slots'])),-AI[t]['defense']))
for n,t in enumerate(order):
    half=n//29; row=n%29
    gx=X+half*HW; y=Y+row*RH
    a=AI[t]; oi=OINFO[69+t]; cnt=ACNT.get(t,0)
    if row%2: d.rectangle([gx-8,y-3,gx+700,y+RH-6],fill=(26,26,32))
    im.paste(icon_img(oi['type'],2,(26,26,32) if row%2 else BG),(gx,y))
    col=FG if cnt else RED
    d.text((gx+38,y+1),aname(t),fill=col,font=f_b)
    d.text((gx+38,y+16),"type %d   icon %d   aspect %d"%(t,oi['type'],oi['aspect']),fill=(105,107,117),font=f_xs)
    ws=wornslot(oi['slots'])
    lbl = "shield" if a['isShield'] else ws
    d.text((gx+196,y+6),lbl,fill=SLOTCOL.get(ws,FG) if not a['isShield'] else BLUE,font=f_s)
    d.text((gx+282,y+7),"%d"%a['weight'],fill=FG,font=f_m2)
    d.text((gx+322,y+7),"%d"%a['defense'],fill=GOLD,font=f_m2)
    d.text((gx+366,y+7),"%d"%a['sharp'],fill=(150,152,164),font=f_m2)
    sd=sharpdef(t)
    d.text((gx+414,y+7),"%d"%sd,fill=GREEN if sd>a['defense'] else (RED if sd<a['defense'] else FG),font=f_m2)
    d.text((gx+482,y+7),"yes" if oi['slots']&0x0400 else "no",
           fill=(150,152,164) if oi['slots']&0x0400 else (110,90,90),font=f_m2)
    d.text((gx+534,y+7),("%d"%cnt) if cnt else "never placed",fill=FG if cnt else RED,font=f_m2)
    if t in MAGIC: d.text((gx+664,y+6),"*",fill=VIOLET,font=f_h)
Y+=29*RH+12

# ---------------------------------------------------------------- floor bitmaps
d.text((X,Y),"Nineteen bitmaps for fifty-eight pieces",fill=ACC,font=f_sh); Y+=32
asp=collections.defaultdict(list)
for t in range(58): asp[OINFO[69+t]['aspect']].append(t)
xx=X; yy=Y; ROWH=0
for a in sorted(asp):
    o=OASPECT[a]; g=gfx_img(360+o[0],2)
    wd=max(150,g.width+20)
    if xx+wd>X+1500: xx=X; yy+=140
    d.rounded_rectangle([xx,yy,xx+wd-10,yy+128],6,fill=CARD,outline=BOXED,width=1)
    im.paste(g,(xx+(wd-10-g.width)//2,yy+8))
    d.text((xx+8,yy+96),"gfx %d"%(360+o[0]),fill=FG,font=f_xs)
    d.text((xx+8,yy+110),"%d piece%s"%(len(asp[a]),"" if len(asp[a])==1 else "s"),fill=DIM,font=f_xs)
    xx+=wd
Y=yy+150

# ---------------------------------------------------------------- right column
RX=1620; RW=1740
y1=118
d.text((RX,y1),"The structure, and the one number that matters",fill=ACC,font=f_sh); y1+=32
y1=box(RX,y1,RW,None,FG,[
 ("typedef struct {                        typedef struct {",BLUE,f_m),
 ("        THING Next;                             unsigned char Weight;",BLUE,f_m),
 ("        unsigned int Type         :7;           unsigned char Defense;",BLUE,f_m),
 ("        unsigned int DoNotDiscard :1;           unsigned char Attributes;  /* + 1 pad byte */",BLUE,f_m),
 ("        unsigned int Cursed       :1;   } ARMOUR_INFO;        /* 58 x 4 bytes at 1450 */",BLUE,f_m),
 ("        unsigned int ChargeCount  :4;",BLUE,f_m),
 ("        unsigned int Broken       :1;   MASK0x0080_IS_A_SHIELD    0x0080",BLUE,f_m),
 ("        unsigned int Unreferenced :2;   MASK0x0007_SHARP_DEFENSE  0x0007   /* bits 6-3 unused */",BLUE,f_m),
 ("} ARMOUR;              /* 4 bytes */",BLUE,f_m),
 ("",FG,f_s),
 ("Not one of the 121 pieces of armour in the dungeon is Cursed or Broken, none carries a charge, and every",GOLD,f_s),
 ("single one has DoNotDiscard set. The three flags exist and the dungeon never uses them.",GOLD,f_s),
 ("Unlike a weapon, armour has no Class, no Strength and no action set except the shields' - the whole of what",FG,f_s),
 ("a piece of armour does is one Defense byte and three bits of sharp resistance.",FG,f_s)])
y1+=18
y1=box(RX,y1,RW,"Sharp defence - F143_mzzz_DUNGEON_GetArmourDefense",ACC,[
 ("defense = ArmourInfo->Defense;",BLUE,f_m2),
 ("if (useSharpDefense)",BLUE,f_m2),
 ("        defense = (defense * (M07_GET(ArmourInfo->Attributes, MASK0x0007_SHARP_DEFENSE) + 4)) >> 3;",BLUE,f_m2),
 ("",FG,f_s),
 ("Against a sharp attack the defence is rescaled by (sharp + 4) / 8. Sharp 4 is the neutral point: the",FG,f_s),
 ("armour behaves exactly the same. Below it the piece is worse against blades - SILK SHIRT at sharp 0 keeps",FG,f_s),
 ("half its value - and above it, better: MITHRAL AKETON at sharp 7 turns 70 into 96, and ARMET turns 40",FG,f_s),
 ("into 55. Nothing with sharp 3 or below reaches a defence above 20, so cloth and leather are always the",FG,f_s),
 ("losers against a blade and plate never is: every plate piece sits at exactly sharp 4.",FG,f_s),
 ("Sharp attacks come from ten creatures - the scorpions, worms, skeletons, deth knights and the dragon among",FG,f_s),
 ("them - and from every non-explosion projectile the party throws back.",FG,f_s)])
y1+=18
y1=box(RX,y1,RW,"What actually stops a blow - F313_xxxx_CHAMPION_GetWoundDefense",ACC,[
 ("A creature does not attack a champion, it attacks a LOCATION on a champion. Everything is computed per",FG,f_s),
 ("wound index: 0 ready hand, 1 action hand, 2 head, 3 torso, 4 legs, 5 feet.",FG,f_s),
 ("",FG,f_s),
 ("defense  = random(vitality >> 3 + 1);            /* halved again for a sharp attack */",BLUE,f_m2),
 ("defense += ActionDefense + champion ShieldDefense + party ShieldDefense;",BLUE,f_m2),
 ("for each hand holding a SHIELD:",BLUE,f_m2),
 ("        defense += ((GetStrength(hand) + GetArmourDefense(shield))",BLUE,f_m2),
 ("                    * G050_WoundDefenseFactor[woundIndex]) >> (hand == woundIndex ? 4 : 5);",BLUE,f_m2),
 ("if (woundIndex > ACTION_HAND && armour worn there)",BLUE,f_m2),
 ("        defense += GetArmourDefense(that piece);   /* ONLY that piece */",BLUE,f_m2),
 ("if (that location is already wounded) defense -= 8 + random(4);",BLUE,f_m2),
 ("return bounded(0, defense >> 1, 100);",BLUE,f_m2),
 ("",FG,f_s),
 ("So a PLATE OF DARC does nothing whatsoever for a bite on the legs. Only the piece on the struck location",GOLD,f_s),
 ("counts, plus whatever shields are in the hands, plus the champion's own vitality roll - and the whole sum",GOLD,f_s),
 ("is halved and capped at 100 before it is used.",GOLD,f_s),
 ("G050_auc_Graphic562_WoundDefenseFactor = { 5, 5, 4, 6, 3, 1 }",GOLD,f_m2),
 ("A shield is worth most against a torso hit and almost nothing against a hit on the feet, and it is worth",FG,f_s),
 ("twice as much (>> 4 rather than >> 5) defending the hand that is holding it. A shield's contribution also",FG,f_s),
 ("scales with the champion's STRENGTH, which no worn piece does.",FG,f_s)])
y1+=18
y1=box(RX,y1,RW,"The seven pieces that do something else",ACC,[
 ("%-16s %-6s %s"%("POWERTOWERS","legs","strength +10"),VIOLET,f_m),
 ("%-16s %-6s %s"%("CROWN OF NERRA","head","wisdom +10"),VIOLET,f_m),
 ("%-16s %-6s %s"%("DEXHELM","head","dexterity +10"),VIOLET,f_m),
 ("%-16s %-6s %s"%("FLAMEBAIN","torso","anti-fire +12"),VIOLET,f_m),
 ("%-16s %-6s %s"%("CLOAK OF NIGHT","torso","dexterity +8 - and the same +8 again if worn on the neck"),VIOLET,f_m),
 ("%-16s %-6s %s"%("ELVEN BOOTS","feet","maximum load + 1/16, in F309_awzz_CHAMPION_GetMaximumLoad"),VIOLET,f_m),
 ("%-16s %-6s %s"%("BOOTS OF SPEED","feet","one movement tick faster, in F310_AA08_CHAMPION_GetMovementTicks"),VIOLET,f_m),
 ("",FG,f_s),
 ("The first five go through F299, the same statistic-modifier path as the magic weapons and jewellery, and",FG,f_s),
 ("all five are recognised by ICON index rather than by armour type. CLOAK OF NIGHT is checked twice, once",FG,f_s),
 ("for the torso slot and once for the neck, so it is the only object in the game with two separate entries",GOLD,f_s),
 ("in that function.",GOLD,f_s),
 ("ELVEN BOOTS and BOOTS OF SPEED are not modifiers at all - they are two hard-coded icon comparisons buried",FG,f_s),
 ("in the load and movement functions, which is why neither shows anything in the inventory.",FG,f_s)])

# ---------------------------------------------------------------- bottom
BY=max(Y,y1)+40
d.text((X,BY),"Where it all is",fill=ACC,font=f_sh)
by=collections.defaultdict(list)
for a in ARM: by[a['level']].append(a)
crows=[]
for lv in range(14):
    ws=by[lv]; c=collections.Counter(aname(w['type']) for w in ws)
    items=["%s%s"%(k,"" if v==1 else " x%d"%v) for k,v in sorted(c.items())]
    pref="level %-2d %3d   "%(lv,len(ws)); cur=""; first=True
    for it in items:
        t2=(cur+", "+it) if cur else it
        if d.textlength(pref+t2,font=f_m2)<=1460 or not cur: cur=t2
        else:
            crows.append((pref+cur,FG,f_m2)); pref=" "*14; cur=it
    crows.append((pref+cur,FG,f_m2))
e1=box(X,BY+32,1500,None,FG,crows+[
 ("",FG,f_s),
 ("121 ARMOUR records in DUNGEON.DAT and every single one is placed - armour is the only object type with no",GOLD,f_s),
 ("spare record in the file at all. Weapons keep one free ROCK, potions a free DES POTION, junk two LOCK PICKS.",GOLD,f_s),
 ("It makes no difference in play: at load time STARTND2 pads every thing type from",FG,f_s),
 ("G236_auc_Graphic559_AdditionalThingCounts, and armour gets the largest padding of all - +120, against +140",FG,f_s),
 ("for junk, +100 for weapons and +5 for potions. The game runs with 241 armour records, 120 of them free.",FG,f_s)])

d.text((RX,BY),"Odd corners",fill=ACC,font=f_sh)
e2=box(RX,BY+32,RW,None,FG,[
 ("CAPE, DEXHELM and POWERTOWERS are fully defined - name, icon, floor bitmap, weight, defence, and in two",RED,f_s),
 ("cases a statistic bonus - and not one of them exists anywhere in Dungeon Master. They are Chaos Strikes",RED,f_s),
 ("Back items whose definitions shipped with the first game.",RED,f_s),
 ("",FG,f_s),
 ("ROBE and FINE ROBE each occupy two armour types, one for the torso and one for the legs, with different",FG,f_s),
 ("icons and identical statistics. The object-name list holds the name twice.",FG,f_s),
 ("",FG,f_s),
 ("The BUCKLER is the only shield whose AllowedSlots has bit 0x0400, so it is the only shield that will go",GOLD,f_s),
 ("inside a chest. The other six carry bit 0x0200, MASK0x0200_HANDS - and no entry in",GOLD,f_s),
 ("G038_ai_Graphic562_SlotMasks is 0x0200, so that bit is never tested by anything. Hands and backpack take",GOLD,f_s),
 ("any object regardless, which is what makes the difference invisible in play.",GOLD,f_s),
 ("",FG,f_s),
 ("The plate torso and leg pieces - TORSO PLATE, LEG PLATE, the LYTE and DARC plates and POWERTOWERS - have",FG,f_s),
 ("only their one worn-slot bit and nothing else, so they cannot be put in a chest either.",FG,f_s),
 ("",FG,f_s),
 ("Heaviest object in the game: PLATE OF DARC at 14.1 kg, which is also the best defence at 160. Lightest",FG,f_s),
 ("armour: HALTER at 0.2 kg for 3 points. CALISTA has a defence of 1, the lowest in the game, at sharp 4 -",FG,f_s),
 ("exactly as useless against a blade as against a club.",FG,f_s),
 ("",FG,f_s),
 ("Shields are the only armour with an action set: 41, BLOCK then HIT at minimum Fight level 2. HIT is the",FG,f_s),
 ("only melee action in the game delivered by something that is not a weapon.",FG,f_s)])

im.save("armour.png"); print("ok",im.size,"left",Y,"right",y1,"bottom",max(e1,e2))
