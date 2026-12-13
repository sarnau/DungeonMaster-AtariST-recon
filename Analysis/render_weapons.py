import sys, os, struct, collections
exec(open("weapon_data.py").read())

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
CLSCOL={'swing':GOLD,'throw':GREEN,'bow':CYAN,'sling':CYAN,'magic/special':VIOLET,'?':RED}
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

IMW,IMH=3400,2700
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the weapons",fill=FG,font=f_t)
d.text((40,72),"Forty-six weapons, six bytes of definition each, and a three-button action menu that decides almost everything about how they feel.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- A: the table
X=40; Y=118
d.text((X,Y),"All forty-six - graphic 559: WEAPON_INFO at 1682, OBJECT_INFO at 1958",fill=ACC,font=f_sh); Y+=34
HDR=[(46,"name"),(238,"class"),(372,"wt"),(418,"str"),(464,"KE"),(512,"shoot"),(568,"fits in"),
     (790,"actions   (minimum skill level, + needs a charge)"),(1352,"in dungeon")]
for x,t in HDR: d.text((X+x,Y),t,fill=DIM,font=f_xs)
Y+=18; d.line([(X,Y),(X+1470,Y)],fill=(70,70,82)); Y+=6
RH=34
SLOTN=[(0x0001,'mouth'),(0x0002,'head'),(0x0004,'neck'),(0x0008,'torso'),(0x0010,'legs'),
       (0x0020,'feet'),(0x0040,'quiver big'),(0x0080,'quiver small'),(0x0100,'pouch'),
       (0x0200,'hands'),(0x0400,'chest')]
def slots2(v):
    s=[n for m,n in SLOTN if v&m]
    return ", ".join(s) if s else "-"
order=sorted(range(46),key=lambda t:(0 if WI[t]['cls']==0 else (1 if WI[t]['cls']<16 else (2 if WI[t]['cls']<112 else 3)),-WI[t]['strength']))
for n,t in enumerate(order):
    w=WI[t]; oi=OINFO[23+t]; y=Y+n*RH
    if n%2: d.rectangle([X-8,y-3,X+1470,y+RH-6],fill=(26,26,32))
    im.paste(icon_img(oi['type'],2,(26,26,32) if n%2 else BG),(X,y+1))
    cnt=CNT.get(t,0)
    col=FG if cnt else RED
    d.text((X+46,y+2),wname(t),fill=col,font=f_b)
    d.text((X+46,y+17),"type %d   icon %d   set %d"%(t,oi['type'],oi['actionSet']),fill=(105,107,117),font=f_xs)
    cn=CLASSNAME(w['cls'])
    d.text((X+238,y+7),cn,fill=CLSCOL[cn],font=f_s)
    d.text((X+336,y+8),"%3d"%w['cls'],fill=(120,122,132),font=f_m2)
    for dx,v in ((372,w['weight']),(418,w['strength']),(464,w['ke'])):
        d.text((X+dx,y+7),str(v),fill=FG,font=f_m2)
    d.text((X+512,y+7),str(w['shoot']) if w['shoot'] else "-",fill=GOLD if w['shoot'] else (90,92,102),font=f_m2)
    d.text((X+568,y+7),slots2(oi['slots']),fill=(150,152,164),font=f_xs)
    acts=[]
    for k,(ai,ml,ch) in enumerate(actions(oi['actionSet'])):
        s2=ANAMES[ai]
        if k: s2+="(%d)"%ml
        if ch: s2+="+"
        acts.append(s2)
    d.text((X+790,y+7)," / ".join(acts),fill=BLUE,font=f_m2)
    d.text((X+1352,y+7),("%d"%cnt) if cnt else "never placed",fill=FG if cnt else RED,font=f_m2)
Y+=46*RH+10

# ---------------------------------------------------------------- right column
RX=1560; RW=1800
y1=118
d.text((RX,y1),"The two structures",fill=ACC,font=f_sh); y1+=32
y1=box(RX,y1,RW,None,FG,[
 ("typedef struct {                       typedef struct {",BLUE,f_m),
 ("        THING Next;                            unsigned char Weight;",BLUE,f_m),
 ("        unsigned int Type         :7;          unsigned char Class;",BLUE,f_m),
 ("        unsigned int DoNotDiscard :1;          unsigned char Strength;",BLUE,f_m),
 ("        unsigned int Cursed       :1;          unsigned char KineticEnergy;",BLUE,f_m),
 ("        unsigned int Poisoned     :1;          unsigned int  Attributes;",BLUE,f_m),
 ("        unsigned int ChargeCount  :4;  } WEAPON_INFO;                  /* 6 bytes x 46 */",BLUE,f_m),
 ("        unsigned int Broken       :1;",BLUE,f_m),
 ("        unsigned int Lit          :1;  M65_SHOOT_ATTACK(a)              ((a) & 0x00FF)",BLUE,f_m),
 ("} WEAPON;              /* 4 bytes */  M66_PROJECTILE_ASPECT_ORDINAL(a) (((a) >> 8) & 0x1F)",BLUE,f_m),
 ("",FG,f_s),
 ("Not one weapon in the dungeon starts Cursed, Poisoned, Broken or Lit - all four of those bits are zero on all",GOLD,f_s),
 ("106 of them - and every single one has DoNotDiscard set, so none can ever be taken by the garbage collector.",GOLD,f_s),
 ("OBJECT_INFO is separate, six bytes at 1958 + 6*(23 + weaponType): Type is the icon index AND the object-name",FG,f_s),
 ("index, ObjectAspectIndex picks the dungeon-view bitmap, ActionSetIndex picks the three-button menu, and",FG,f_s),
 ("AllowedSlots says which specialised slots will take it. Hands and backpack take anything; a chest only takes",FG,f_s),
 ("objects with bit 0x0400, which is why a SWORD will not go in one but a MORNINGSTAR will.",FG,f_s)])
y1+=18
y1=box(RX,y1,RW,"Class decides which skill carries the weapon",ACC,[
 ("C000_CLASS_SWING_WEAPON          0        swing weapons - trained with SWING",GOLD,f_m2),
 ("C002_CLASS_DAGGER_AND_AXES       2        class 1..15 are THROW weapons",GREEN,f_m2),
 ("C010_CLASS_BOW_AMMUNITION       10        ammunition a bow will fire",GREEN,f_m2),
 ("C011_CLASS_SLING_AMMUNITION     11        ammunition a sling will fire",GREEN,f_m2),
 ("C012_CLASS_POISON_DART          12",GREEN,f_m2),
 ("C016..C031_CLASS_BOW         16-31        class 16..111 are SHOOT weapons",CYAN,f_m2),
 ("C032..C047_CLASS_SLING       32-47",CYAN,f_m2),
 ("C112_CLASS_FIRST_MAGIC_WEAPON  112        class 112..255 - magic and special",VIOLET,f_m2),
 ("",FG,f_s),
 ("F312_xzzz_CHAMPION_GetStrength adds two skill levels of bonus for the right skill: SWING for class 0 and 2,",FG,f_s),
 ("THROW for every other class below 16, SHOOT for 16 to 111. Classes 112 and up get no skill bonus at all -",GOLD,f_s),
 ("a magic staff swings on raw strength. That is the whole of what Class does to damage.",GOLD,f_s),
 ("The classes are also matched at shoot time: a bow (16-31) only fires class 10 and a sling (32-47) only fires",FG,f_s),
 ("class 11, and the shot's step energy is the weapon's class minus the class base - so within the sixteen bow",FG,f_s),
 ("values a higher class number means a slower projectile. BOW is 20, CROSSBOW 30, SPEEDBOW 26, SLING 39.",FG,f_s)])
y1+=18
y1=box(RX,y1,RW,"What a blow is worth - F231_izzz_GROUP_GetMeleeActionDamage",ACC,[
 ("damage = F312_xzzz_CHAMPION_GetStrength(champion, ACTION_HAND);       /* 0 means a total miss */",BLUE,f_m2),
 ("damage += random((damage >> 1) + 1);",BLUE,f_m2),
 ("damage  = ((long)damage * ActionDamageFactor) >> 5;                   /* the action's factor */",BLUE,f_m2),
 ("defense = random(32) + CreatureInfo->Defense + (mapDifficulty << 1);",BLUE,f_m2),
 ("if (DIAMOND EDGE)  defense -= defense >> 2;      /* ignores a quarter of the armour */",BLUE,f_m2),
 ("if (HARDCLEAVE)    defense -= defense >> 3;      /* ignores an eighth */",BLUE,f_m2),
 ("damage  = random(32) + damage - defense;",BLUE,f_m2),
 ("",FG,f_s),
 ("and F312 itself is  random(16) + Strength statistic  +/- a load penalty for the weapon's weight",FG,f_s),
 ("+ WeaponInfo->Strength + (skill level << 1), the whole thing then scaled by stamina.",FG,f_s),
 ("So a weapon contributes three separate numbers: WeaponInfo->Strength to the blow, its Weight against the",FG,f_s),
 ("blow, and its ActionSet - which is where the damage factor of 16, 48, 60, 66 or 96 comes from.",FG,f_s),
 ("DIAMOND EDGE and HARDCLEAVE are the only two weapons named in the damage code at all, and VORPAL BLADE is",GOLD,f_s),
 ("the only one named in the hit code - its icon grants MASK0x8000_HIT_NON_MATERIAL_CREATURES on every action.",GOLD,f_s)])
y1+=18
y1=box(RX,y1,RW,"Shooting and throwing",ACC,[
 ("SHOOT   F326_ozzz_CHAMPION_ShootProjectile(champion, ammunition,",BLUE,f_m2),
 ("                actionHand->KineticEnergy + readyHand->KineticEnergy,",BLUE,f_m2),
 ("                (M65_SHOOT_ATTACK(actionHand->Attributes) + shootSkillLevel) << 1, stepEnergy);",BLUE,f_m2),
 ("THROW   kinetic = GetStrength(...) + (class <= 12 ? WeaponInfo->KineticEnergy : 1);",BLUE,f_m2),
 ("        kinetic += random(16) + (kinetic >> 1) + throwSkillLevel;",BLUE,f_m2),
 ("        attack   = bounded(40, (throwSkillLevel << 3) + random(32), 200);",BLUE,f_m2),
 ("        step     = max(5, 11 - throwSkillLevel);",BLUE,f_m2),
 ("",FG,f_s),
 ("The bow and the arrow both contribute kinetic energy, so a SPEEDBOW (220) with a SLAYER (28) is worth 248",FG,f_s),
 ("against a BOW (50) with an ARROW (10) at 60. Only the bow's ShootAttack counts, and only the throw skill",FG,f_s),
 ("scales a thrown object's attack - the object itself contributes nothing to accuracy.",FG,f_s),
 ("A thrown weapon of class 12 or below also adds a quarter of its kinetic energy as throwing experience.",FG,f_s),
 ("BUG0_46  the party can walk into its own shot. Throwing sets ProjectileDisabledMovementTicks; shooting and",GOLD,f_s),
 ("spell-casting do not, so SHOOT, LIGHTNING, DISPELL, FIREBALL, SPIT, INVOKE and every projectile spell can",GOLD,f_s),
 ("be run into by the party that fired them.",GOLD,f_s)])
y1+=18
y1=box(RX,y1,RW,"Charges",ACC,[
 ("ChargeCount is four bits and means three different things. On a TORCH it is the light power, read straight",FG,f_s),
 ("out by the palette code: the four brightest torches in the party's eight hands, plus a fifth arbitrary one,",FG,f_s),
 ("set the dungeon brightness. Twenty-two of the twenty-three torches in the game start at 15 and one at 13.",FG,f_s),
 ("On a magic weapon it is the number of times its charged action will fire. Only actions 1 and 2 of a set can",FG,f_s),
 ("carry MASK0x0080_ACTION_REQUIRES_CHARGE, and F383 hides them entirely when the count reaches zero; action 0",FG,f_s),
 ("is always offered, at minimum skill level 1, whatever the properties byte says.",FG,f_s),
 ("F405_xxxx_MENUS_DecrementCharges is called by exactly six kinds of action: the projectile spells, CONFUSE,",FG,f_s),
 ("SPELLSHIELD and FIRESHIELD, FREEZE LIFE, LIGHT and WINDOW.",FG,f_s),
 ("And on some weapons it means nothing at all. A VORPAL BLADE in the dungeon carries 14 charges, but its set",GOLD,f_s),
 ("is JAB / CLEAVE / DISRUPT - no charge bit, no decrement, and icon 40 has no charged variant. The count is",GOLD,f_s),
 ("invisible and unread.",GOLD,f_s),
 ("Six weapons do show it: EYE OF TIME, STORMRING, FLAMITT, STAFF OF CLAWS, BOLT BLADE and FURY each own two",FG,f_s),
 ("consecutive icons, and F033 adds one to the icon index while the count is non-zero.",FG,f_s),
 ("BUG0_65  a TORCH made by an object generator or a projectile launcher has no charges: F167 only sets them",GOLD,f_s),
 ("if the torch is already Lit, which a freshly created one never is.",GOLD,f_s)])

# ---------------------------------------------------------------- bottom: actions
BY=max(Y,y1)+40
d.text((X,BY),"The thirty-two actions a weapon can offer - seven parallel arrays of 44 bytes in graphic 560",fill=ACC,font=f_sh)
used=sorted({ai for t in range(46) for ai,ml,ch in actions(OINFO[23+t]['actionSet'])})
lines=[("  #  action        ticks  dmg  hit  stam  def  skill      exp   offered by",DIM,f_m)]
for ai in used:
    ws=[wname(t) for t in range(46) if ai in [a for a,_,_ in actions(OINFO[23+t]['actionSet'])]]
    s=", ".join(ws)
    if len(s)>62: s=s[:59]+"..."
    lines.append(("%3d  %-12s  %5d %4d %4d %5d %4d  %-9s %4d   %s"%(
        ai,ANAMES[ai],A_TICKS[ai],A_DMG[ai],A_HIT[ai],A_STAM[ai],A_DEF[ai],SKN[A_SKILL[ai]],A_EXP[ai],s),
        GOLD if A_DMG[ai]>=60 else FG,f_m))
e1=box(X,BY+32,1470,None,FG,lines)

CX=1560
d.text((CX,BY),"Where they are, and what never was",fill=ACC,font=f_sh)
by=collections.defaultdict(list)
for w in WEP: by[w['level']].append(w)
crows=[]
for lv in range(14):
    ws=sorted(by[lv],key=lambda w:wname(w['type']))
    cnt=collections.Counter(wname(w['type']) for w in ws)
    crows.append(("level %-2d %3d   %s"%(lv,len(ws),", ".join("%s%s"%(k,"" if v==1 else " x%d"%v) for k,v in sorted(cnt.items()))),FG,f_m2))
e2=box(CX,BY+32,RW,None,FG,crows+[
 ("",FG,f_s),
 ("107 WEAPON records, 106 of them placed. The spare is record 105, a ROCK whose Next is C0xFFFF_THING_NONE -",GOLD,f_s),
 ("a free slot waiting for the first object a sensor or a spell needs to create.",GOLD,f_s),
 ("Three weapons are fully defined and never placed anywhere: STONE CLUB, STICK and THE CONDUIT. STONE CLUB is",RED,f_s),
 ("the heaviest weapon in the game at 11.0 kg - only PLATE OF DARC at 14.1 kg is heavier - and shares CLUB's",RED,f_s),
 ("THROW / BASH menu; THE CONDUIT is the only weapon that would offer WINDOW.",RED,f_s),
  ("",FG,f_s),
 ("Action set 34 - SWING / PARRY / SPIT - is complete, with a minimum skill level and a charge requirement, and",GOLD,f_s),
 ("no object in the game points at it. DRAGON SPIT, the obvious candidate, was given set 5 instead: a single",GOLD,f_s),
 ("SWING. The weapon called DRAGON SPIT cannot spit, and SPIT is one of eight actions that appear in no set",GOLD,f_s),
 ("any object uses - the others are N, X, X, KICK, WAR CRY, a second STAB and HACK.",GOLD,f_s),
 ("KICK and WAR CRY are not lost, though: set 2, PUNCH / KICK / WAR CRY, is hard-coded in F389 for a champion",FG,f_s),
 ("whose action hand is empty. Sets 0, 3, 4 and 25 are all zeroes.",FG,f_s),
 ("",FG,f_s),
 ("THE FIRESTAFF appears twice, as weapon type 7 and type 45, with different icons, aspects and action sets:",VIOLET,f_s),
 ("type 7 is PARRY / BRANDISH / FIRESHIELD and type 45 is INVOKE / FUSE / FLUXCAGE. Type 45 also has the",VIOLET,f_s),
 ("highest Strength in the game at 100, against 65 for HARDCLEAVE, the best ordinary weapon.",VIOLET,f_s)])

im.save("weapons.png"); print("ok",im.size,"table",Y,"right",y1,"bottom",max(e1,e2))
