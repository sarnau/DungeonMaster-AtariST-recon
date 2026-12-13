import sys, os, struct, collections
exec(open("projexpl_data.py").read())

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
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

def gfx_img(gi,scale=2,transp=10,bg=(46,46,56)):
    g=grid(gi); h=len(g); w=len(g[0])
    im2=Image.new('RGB',(w,h))
    im2.putdata([bg if g[r][c]==transp else PAL[g[r][c]] for r in range(h) for c in range(w)])
    return im2.resize((w*scale,h*scale),Image.NEAREST)

IMW,IMH=3400,1720
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - projectiles and explosions",fill=FG,font=f_t)
d.text((40,72),"Sixty projectile slots, fifty explosion slots, and a flight model where every step costs the same energy that does the damage.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

CA,CB,CC=40,1180,2320; CW=1060
# ---------------------------------------------------------------- A
y1=118
d.text((CA,y1),"Two small things, and pools that are not in the file",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("typedef struct {                       typedef struct {",BLUE,f_m),
 ("        THING Next;                            THING Next;",BLUE,f_m),
 ("        THING Slot;   /* what is flying */     unsigned int Type     :7;",BLUE,f_m),
 ("        unsigned char KineticEnergy;           unsigned int Centered :1;",BLUE,f_m),
 ("        unsigned char Attack;                  unsigned int Attack   :8;",BLUE,f_m),
 ("        int EventIndex;                } EXPLOSION;           /* 4 bytes */",BLUE,f_m),
 ("} PROJECTILE;          /* 8 bytes */",BLUE,f_m),
 ("",FG,f_s),
 ("DUNGEON.DAT contains no PROJECTILE and no EXPLOSION things at all - their ThingCount entries are zero.",GOLD,f_s),
 ("The pools are created at load time from G236_auc_Graphic559_AdditionalThingCounts, sixteen bytes at offset",FG,f_s),
 ("3038 of graphic 559, which pads every thing type with spare records:",FG,f_s),
 ("   group +75   weapon +100   armour +120   potion +5   junk +140   projectile +60   explosion +50",GOLD,f_m2),
 ("   everything else +0, and the whole lot capped at 1024 (768 for explosions)",GOLD,f_m2),
 ("",FG,f_s),
 ("So the game runs with %d groups, %d weapons, %d armour, %d junk, and exactly %d projectiles and %d"%(RT[4],RT[5],RT[6],RT[10],RT[14],RT[15]),FG,f_s),
 ("explosions in flight at once. Each new record has Next = C0xFFFF_THING_NONE so F166 can hand it out.",FG,f_s),
 ("The same loop sets the size of the timeline:",FG,f_s),
 ("   G369_ui_EventMaximumCount = 100;  then += ThingCount[GROUP], [PROJECTILE] and [EXPLOSION]",BLUE,f_m2),
 ("   100 + %d + %d + %d = %d events"%(RT[4],RT[14],RT[15],EVENTMAX),GOLD,f_m2),
 ("- one event slot reserved for every creature group and every projectile and explosion that could exist,",FG,f_s),
 ("plus a hundred for everything else.",FG,f_s),
 ("",FG,f_s),
 ("BUG0_16  if all 60 projectile slots are in use the thrown object is simply orphaned - it vanishes. Chaos",RED,f_s),
 ("Strikes Back 2.1 drops it on the floor instead.",RED,f_s)])
y1+=20
y1=box(CA,y1,CW,"Flying - F219_xxxx_PROJECTILE_ProcessEvents48To49",ACC,[
 ("A projectile occupies a CELL, and each step moves it to the next cell round the square:",FG,f_s),
 ("if ((direction & 1) == (cell & 1)) cell--; else cell++;      cell &= 3;",BLUE,f_m2),
 ("",FG,f_s),
 ("so it crosses a square in two steps, on the near pair of cells and then the far pair. It moves to the next",FG,f_s),
 ("square only when its cell equals the direction or M17_NEXT(direction) - the far edge.",FG,f_s),
 ("",FG,f_s),
 ("if (KineticEnergy <= StepEnergy) { unlink; delete; return; }   /* out of energy - it falls */",BLUE,f_m2),
 ("KineticEnergy -= StepEnergy;",BLUE,f_m2),
 ("Attack = (Attack < StepEnergy) ? 0 : Attack - StepEnergy;",BLUE,f_m2),
 ("",FG,f_s),
 ("Every step costs StepEnergy out of BOTH the kinetic energy and the attack, so range and damage decay",GOLD,f_s),
 ("together and a low step energy buys both. Throwing sets StepEnergy = max(5, 11 - throwSkillLevel), so a",GOLD,f_s),
 ("skilled thrower's dagger flies further AND lands harder.",GOLD,f_s),
 ("",FG,f_s),
 ("Event 48 is the first move only: it turns itself into event 49 and skips all impact checks, because the",FG,f_s),
 ("projectile was created on the thrower's own square. Launcher sensors use event 49 from the start - their",FG,f_s),
 ("projectile is linked onto the wall square rather than moved onto it, so it passes straight through.",FG,f_s),
 ("",FG,f_s),
 ("Map_Time += (currentMap == partyMap) ? 1 : 3;",BLUE,f_m2),
 ("Projectiles on any other level move at a third of the speed - an optimisation, fixed in CSB 2.0.",GOLD,f_s)])

# ---------------------------------------------------------------- B
y2=118
d.text((CB,y2),"The fourteen projectile aspects",fill=ACC,font=f_sh); y2+=34
d.rounded_rectangle([CB,y2,CB+CW,y2+560],8,fill=CARD,outline=BOXED,width=1)
yy=y2+12
TYPEN={0:"back + rotation",1:"back, no rotation",2:"no back, rotation",3:"no back, no rotation"}
for a in PASP:
    n=3 if a['type']<2 else (2 if a['i']<10 else 1)
    xx=CB+14
    for k in range(1 if a['i']>=10 else 3):
        try:
            g=gfx_img(316+a['nb']+k,1,10,CARD)
            if g.width>150 or g.height>36:
                g=g.resize((g.width//2,g.height//2),Image.NEAREST)
            im.paste(g,(xx,yy+ (36-g.height)//2)); xx+=g.width+8
        except Exception: pass
    who=", ".join(BYASP.get(a['i'],[])) or ("explosion projectile" if a['i']>=10 or a['i']==3 else "unused")
    if len(who)>46: who=who[:43]+"..."
    d.text((CB+330,yy+2),"aspect %-2d  gfx %3d  %2dx%2d"%(a['i'],316+a['nb'],a['bw']*2,a['h']),fill=FG,font=f_m2)
    d.text((CB+330,yy+20),"%s%s"%(TYPEN[a['type']]," + scales with power" if a['scaleKE'] else ""),fill=(130,132,142),font=f_xs)
    d.text((CB+640,yy+8),who,fill=GOLD if a['i']>=10 or a['i']==3 else BLUE,font=f_s)
    yy+=39
y2+=576
y2=box(CB,y2,CW,None,FG,[
 ("Aspects 0 to 9 are thrown objects and have three bitmaps each - front, side and back. Aspect 3, the",FG,f_s),
 ("lightning bolt, belongs to no weapon: it is reached only through F142 when an EXPLOSION is in flight.",GOLD,f_s),
 ("Aspects 10 to 13 are the magic projectiles - fireball, default spell, slime and poison - single bitmaps",FG,f_s),
 ("with no back view and no rotation, scaled by the projectile's own power instead of by distance.",FG,f_s),
 ("A weapon with ProjectileAspectOrdinal 0 has no aspect of its own and flies as its floor bitmap: a thrown",FG,f_s),
 ("MACE, TORCH or MORNINGSTAR is drawn exactly as it looks lying on the ground.",FG,f_s),
 ("Ten of the forty-six weapons share aspect 8, the tumbling sword.",FG,f_s)])

# ---------------------------------------------------------------- C
y3=118
d.text((CC,y3),"Explosions",fill=ACC,font=f_sh); y3+=34
d.rounded_rectangle([CC,y3,CC+CW,y3+212],8,fill=CARD,outline=BOXED,width=1)
for k,(nm,gi) in enumerate((("FIRE",348),("SPELL",349),("POISON / SMOKE",350))):
    xx=CC+16+k*330
    g=gfx_img(gi,1,10,CARD)
    g=g.resize((g.width*2//3,g.height*2//3),Image.NEAREST)
    im.paste(g,(xx,y3+16))
    d.text((xx,y3+96),"%s"%nm,fill=FG,font=f_b)
    d.text((xx,y3+112),"graphic %d   %dx%d"%(gi,EASP[k][0]*2,EASP[k][1]),fill=DIM,font=f_xs)
xx=CC+16
for k in range(9):
    g=gfx_img(351+k,1,10,CARD)
    im.paste(g,(xx,y3+134)); xx+=g.width+4
d.text((CC+16,y3+172),"C351_GRAPHIC_FIRST_EXPLOSION_PATTERN - nine 48 x 31 patterns, three sizes each for fire,",fill=DIM,font=f_xs)
d.text((CC+16,y3+186),"spell and poison. Smoke borrows the poison set with palette changes. Masked over the whole viewport.",fill=DIM,font=f_xs)
y3+=228
y3=box(CC,y3,CW,None,FG,[
 ("Four EXPLOSION_ASPECTs, and only three bitmaps: SMOKE reuses the POISON bitmap with",FG,f_s),
 ("G212_auc_Graphic558_PaletteChanges_Smoke applied. The aspect struct is two bytes, a byte width and a",FG,f_s),
 ("height, and nothing else.",FG,f_s),
 ("At full size the native bitmap is blitted directly; at any other scale F129_VIDEO_BlitShrinkWithPalette-",FG,f_s),
 ("Changes builds a derived bitmap - C438_DERIVED_BITMAP_FIRST_EXPLOSION reserves 3 x 14 of them for fire,",FG,f_s),
 ("spell and poison at scales 4 to 30, plus 15 more for smoke at those scales + 32.",FG,f_s),
 ("On the party's OWN square an explosion is not drawn as a sprite at all: one of nine full-width patterns",GOLD,f_s),
 ("from C351_GRAPHIC_FIRST_EXPLOSION_PATTERN is masked over the whole viewport at a random offset, three",GOLD,f_s),
 ("patterns per aspect chosen by (Attack >> 5) - small, medium and large.",GOLD,f_s)])
y3+=20
y3=box(CC,y3,CW,"What an explosion does - F220, event 25",ACC,[
 ("attack = (Explosion->Attack >> 1) + 1;  attack += random(attack) + 1;    /* except poison cloud */",BLUE,f_m2),
 ("poison cloud:  attack = max(1, min(Attack >> 5, 4) + random(2));         /* 1 to 5 */",BLUE,f_m2),
 ("",FG,f_s),
 ("FIREBALL          damages a door it lands on, through F232_IsDoorDestroyedByAttack",FG,f_m2),
 ("LIGHTNING BOLT    the same, at half attack - and nothing at all if that halves to zero",FG,f_m2),
 ("HARM NON-MATERIAL only touches creatures with MASK0x0040_NON_MATERIAL",FG,f_m2),
 ("POISON CLOUD      damages party or creatures, then Attack -= 3 and reschedules; dies below 6",FG,f_m2),
 ("SMOKE             Attack -= 40 and reschedules while above 55; pure decoration",FG,f_m2),
 ("REBIRTH STEP1     turns itself into STEP2 and reschedules",FG,f_m2),
 ("",FG,f_s),
 ("Only the poison cloud and the smoke persist - everything else is a single tick. A cloud thrown at full",FG,f_s),
 ("strength lingers for (255-6)/3 = about eighty ticks, some twenty seconds, poisoning whatever stands in it.",GOLD,f_s),
 ("The Materializer is the one creature with its own clause: HARM NON-MATERIAL can only hurt it while it is",FG,f_s),
 ("actually attacking, and then only on the party's own map.",FG,f_s)])


BY=max(y1,y2,y3)+40
d.text((CA,BY),"Impacts - F217_xxxx_PROJECTILE_HasImpactOccured",fill=ACC,font=f_sh)
e1=box(CA,BY+34,CW,None,FG,[
 ("Every step, in this order:",FG,f_s),
 ("   -2  CM2_ELEMENT_CHAMPION   the party is on this square",FG,f_m2),
 ("   -1  CM1_ELEMENT_CREATURE   a group is on this square",FG,f_m2),
 ("    0  C00_ELEMENT_WALL       and a closed, non-imaginary fake wall counts as one",FG,f_m2),
 ("    3  C03_ELEMENT_STAIRS     only when leaving a stairs square for another stairs square",FG,f_m2),
 ("    4  C04_ELEMENT_DOOR       checked only when the projectile stays on its own square",FG,f_m2),
 ("",FG,f_s),
 ("The two negative values exist purely as impact types - they are not square elements at all, and reuse the",GOLD,f_s),
 ("same parameter that otherwise carries M34_SQUARE_TYPE.",GOLD,f_s),
 ("On impact the projectile's Slot decides what happens: a VEN POTION becomes a POISON CLOUD and a FUL BOMB a",FG,f_s),
 ("FIREBALL, each at the potion's own Power; an EXPLOSION thing becomes that explosion at the projectile's",FG,f_s),
 ("kinetic energy; anything else just lands, with a metallic thud for a weapon and a wooden one for the rest.",FG,f_s),
 ("A lightning bolt halves its attack on impact and vanishes silently if that reaches zero.",FG,f_s),
 ("A door only stops a projectile if it is more than a quarter closed, or if MASK0x0002_PROJECTILES_CAN_PASS",FG,f_s),
 ("_THROUGH is clear - and since version 1.1 a KEY can no longer be thrown through a closed door, because",GOLD,f_s),
 ("throwing a required key past a locked door could make the game unfinishable.",GOLD,f_s)])

d.text((CB,BY),"Odd corners",fill=ACC,font=f_sh)
e2=box(CB,BY+34,CW+CW+140,None,FG,[
 ("A projectile is LINKED onto the square it starts on rather than MOVED onto it. For a launcher sensor in a",FG,f_s),
 ("wall that means the projectile appears inside the wall square and leaves it without an impact - and a",GOLD,f_s),
 ("teleporter on that square will not redirect it either. Champions and creatures standing there are still hit.",GOLD,f_s),
 ("",FG,f_s),
 ("The projectile's EventIndex points back into the timeline, so MOVE.C can read a flying projectile's current",FG,f_s),
 ("direction straight out of its pending event - the event IS the projectile's velocity.",FG,f_s),
 ("",FG,f_s),
 ("Event 48 versus 49 is the only difference between a champion's shot and a launcher's: a champion's ignores",FG,f_s),
 ("impacts on its first move because it is created on the champion's own square, and a launcher's does not.",FG,f_s),
 ("BUG0_46 falls out of the same design - throwing sets ProjectileDisabledMovementTicks so the party cannot",GOLD,f_s),
 ("walk into its own throw, but shooting and spell-casting never do, so you can run into your own fireball.",GOLD,f_s),
 ("",FG,f_s),
 ("The FLUXCAGE explosion is never drawn as an explosion at all - F115 spots it and remembers it separately so",FG,f_s),
 ("the four-post cage can be drawn round the square instead. It is also the only explosion with an event that",FG,f_s),
 ("REMOVES it later, event 24, rather than expiring on its own.",FG,f_s),
 ("",FG,f_s),
 ("An explosion created with cell C255_SINGLE_CENTERED_CREATURE sets Centered instead of taking a cell - that",FG,f_s),
 ("is how a poison cloud fills a whole square rather than sitting in one quarter of it.",FG,f_s),
 ("",FG,f_s),
 ("REBIRTH STEP1 waits five ticks before its first event where every other explosion waits one, and it draws",FG,f_s),
 ("itself with the LIGHTNING BOLT projectile bitmap rather than any explosion graphic.",FG,f_s)])

im.save("projectiles.png"); print("ok",im.size,"end",max(e1,e2))
