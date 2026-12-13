import sys, os, struct, collections
exec(open("damage_data.py").read())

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

IMW,IMH=3400,2900
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - attack and damage",fill=FG,font=f_t)
d.text((40,72),"Two pipelines that are not each other's mirror image, and a shared five-line smoothing chain that both of them run their result through.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip: wound profiles
sy=112; SH=396
d.rounded_rectangle([40,sy,3360,sy+SH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"Where each creature hits you - CREATURE_INFO.WoundProbabilities, four cumulative nibbles resolved through G024_ac_Graphic562_WoundProbabilityIndexToWoundMask = { FEET, LEGS, TORSO, HEAD }",fill=ACC,font=f_h)
PC=[(GOLD,"feet"),(GREEN,"legs"),(BLUE,"torso"),(PINK,"head")]
BW=108; BX=64; BY=sy+58; BH=196
for i,c in enumerate(CI):
    x=BX+i*BW; yy=BY+BH
    for k in range(4):
        h=int(c['wprofile'][k]/16.0*BH)
        d.rectangle([x,yy-h,x+BW-26,yy],fill=PC[k][0])
        if c['wprofile'][k]>=2:
            t="%d"%c['wprofile'][k]; w=d.textlength(t,font=f_xs)
            d.text((x+(BW-26)/2-w/2, yy-h/2-7),t,fill=(20,20,26),font=f_xs)
        yy-=h
    im2=Image.new('RGB',(1,1))
    lbl=c['name']
    tw=d.textlength(lbl,font=f_xs)
    txt=Image.new('RGB',(int(tw)+4,16),BOXBG); ImageDraw.Draw(txt).text((0,1),lbl,fill=DIM,font=f_xs)
    im.paste(txt.rotate(90,expand=True),(x+(BW-26)//2-8,BY+BH+8))
lx=2560
for col,nm in PC:
    d.rectangle([lx,sy+16,lx+16,sy+28],fill=col); d.text((lx+22,sy+14),nm,fill=DIM,font=f_b); lx+=110
d.text((64,sy+SH-24),"Sixteenths. Ruster and Magenta Worm never reach the head; the Giant Wasp reaches it half the time; the Giggler puts eleven sixteenths in the torso. One creature attack in eight skips this table entirely.",fill=DIM,font=f_s)

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+SH+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"Reach - who can even swing",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("switch (M21_NORMALIZE(Champion->Cell + 4 - Champion->Direction)) {",BLUE,f_m),
 ("        case C02_VIEW_CELL_BACK_RIGHT: cellDelta = 3; goto T402_005;",BLUE,f_m),
 ("        case C03_VIEW_CELL_BACK_LEFT:  cellDelta = 1;",BLUE,f_m),
 ("        T402_005:",BLUE,f_m),
 ("                if (F285_szzz_CHAMPION_GetIndexInCell(NORMALIZE(cell + cellDelta)) != NONE) {",BLUE,f_m),
 ("                        G513_i_ActionDamage = CM1_DAMAGE_CANT_REACH; return FALSE; }",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Only the two back-row view cells are ever blocked, and only by a living champion in the cell directly in",FG,f_s),
 ("front. 1.0 and 1.1 computed the same test as a chain of normalized comparisons and got it wrong",FG,f_s),
 ("(BUG0_55): a champion with a cell-to-direction delta of 2 could strike straight through an ally.",RED,f_s),
 ("1.2 replaced the whole thing with this switch (CHANGE3_14_FIX).",FG,f_s)])
y1+=20

d.text((CA,y1),"The hit roll, and why the weapon action decides it",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("if ((!NON_MATERIAL || hitsNonMaterial) &&",BLUE,f_m),
 ("    ((F311_wzzz_CHAMPION_GetDexterity(champion) > (M03_RANDOM(32) + creature->Dexterity",BLUE,f_m),
 ("                                                   + (difficulty << 1) - 16))",BLUE,f_m),
 ("     || (!M04_RANDOM(4))",BLUE,f_m),
 ("     || (F308_vzzz_CHAMPION_IsLucky(champion, 75 - actionHitProbability))))",BLUE,f_m),
 ("",FG,f_s),
 ("F311 halves the champion's Dexterity before returning it, and the creature's Dexterity is compared raw.",GOLD,f_s),
 ("A champion with Dexterity 55 therefore rolls about 25, and the first clause essentially never fires",GOLD,f_s),
 ("against anything with Dexterity above 40. What actually lands the blow is the flat one-in-four, and the",GOLD,f_s),
 ("luck roll - whose percentage is 75 minus the action's own hit probability.",GOLD,f_s),
 ("",FG,f_s),
 ("So the ACTION, not the champion, sets the hit rate:",FG,f_s),
 ("",FG,f_s),
 ("Which is why JAB exists on the Rapier and the Vorpal Blade at hit 70, and why SWING at hit 32 is the",FG,f_s),
 ("action you stop using. DISRUPT and the VORPAL BLADE are the only two things in the game that set",FG,f_s),
 ("MASK0x8000_HIT_NON_MATERIAL_CREATURES.",FG,f_s)])
y1+=14
CHT=y1+22
d.rounded_rectangle([CA,y1,CA+CW,y1+250],10,fill=BOXBG,outline=BOXED,width=2)
y1=y1+250

# hit-chance chart drawn into the reserved space
CX,CY,CWD,CHH=CA+120,CHT+30,520,150
d.rectangle([CX,CY,CX+CWD,CY+CHH],fill=(26,26,32),outline=BOXED)
for g in range(0,101,25):
    yy=CY+CHH-int(g/100.0*CHH); d.line([CX,yy,CX+CWD,yy],fill=(52,52,62))
    d.text((CX-32,yy-7),"%d%%"%g,fill=DIM,font=f_xs)
pts=[]
for hp in range(0,72,4):
    p=p_champion_hits2(55,200,580,12,3,hp,n=4000)
    pts.append((CX+int(hp/72.0*CWD), CY+CHH-int(p*CHH)))
d.line(pts,fill=GOLD,width=3)
for hp,nm in ((18,"PARRY"),(32,"SWING"),(48,"CHOP"),(57,"THRUST"),(64,"MELEE"),(70,"JAB")):
    x=CX+int(hp/72.0*CWD); p=p_champion_hits2(55,200,580,12,3,hp,n=4000)
    yy=CY+CHH-int(p*CHH)
    d.ellipse([x-4,yy-4,x+4,yy+4],fill=CYAN)
    d.text((x-14,yy-24),nm,fill=CYAN,font=f_xs)
d.text((CX,CY+CHH+6),"ActionHitProbability  0                                                    70",fill=DIM,font=f_xs)
d.text((CX+CWD+30,CY+10),"Champion Dexterity 55, Luck 45,",fill=DIM,font=f_s)
d.text((CX+CWD+30,CY+30),"load 200 of 580, difficulty 3,",fill=DIM,font=f_s)
d.text((CX+CWD+30,CY+50),"target Skeleton (Dexterity 80).",fill=DIM,font=f_s)
d.text((CX+CWD+30,CY+82),"The floor at 34% is the flat",fill=GOLD,font=f_s)
d.text((CX+CWD+30,CY+102),"one-in-four plus IsLucky(75).",fill=GOLD,font=f_s)
y1+=20

d.text((CA,y1),"Weapons have a weight sweet spot",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("strength = M03_RANDOM(16) + Statistics[STRENGTH][CURRENT];",BLUE,f_m),
 ("if (weight <= (one16 = GetMaximumLoad(champion) >> 4))      strength += weight - 12;",BLUE,f_m),
 ("else if (weight <= (thr = one16 + ((one16 - 12) >> 1)))     strength += (weight - one16) >> 1;",BLUE,f_m),
 ("else                                                        strength -= (weight - thr) << 1;",BLUE,f_m),
 ("if (thing is a WEAPON) { strength += WeaponInfo->Strength; strength += skillLevel << 1; }",BLUE,f_m),
 ("strength = F306_xxxx_CHAMPION_GetStaminaAdjustedValue(champion, strength);",BLUE,f_m),
 ("if (Wounds & (slot == READY_HAND ? MASK0x0001 : MASK0x0002)) strength >>= 1;",BLUE,f_m),
 ("return F026_a003_MAIN_GetBoundedValue(0, strength >> 1, 100);",BLUE,f_m),
 ("",FG,f_s),
 ("Below one sixteenth of your maximum load, HEAVIER IS BETTER, with 12 as the neutral point. Past that,",GOLD,f_s),
 ("gains halve. Past the second threshold the penalty is doubled and it falls off a cliff - and a strength of",GOLD,f_s),
 ("zero short-circuits straight to the consolation path, which is what a STONE CLUB (weight 110) does in the",GOLD,f_s),
 ("hands of a champion whose maximum load is under about 800.",GOLD,f_s)])
y1+=14
WCH=y1+22
d.rounded_rectangle([CA,y1,CA+CW,y1+250],10,fill=BOXBG,outline=BOXED,width=2)
y1=y1+250

WX,WY,WWD,WHH=CA+120,WCH+30,520,150
d.rectangle([WX,WY,WX+WWD,WY+WHH],fill=(26,26,32),outline=BOXED)
d.line([WX,WY+WHH-int(12/60.0*WHH),WX+WWD,WY+WHH-int(12/60.0*WHH)],fill=(52,52,62))
d.text((WX-26,WY+WHH-int(12/60.0*WHH)-7),"0",fill=DIM,font=f_xs)
for ml,col,lbl in ((580,GOLD,"maxLoad 580"),(1200,CYAN,"maxLoad 1200")):
    one16=ml>>4; thr=one16+((one16-12)>>1); pts=[]
    for wt in range(0,130,2):
        if wt<=one16: v=wt-12
        elif wt<=thr: v=(wt-one16)>>1
        else: v=-((wt-thr)<<1)
        v=max(-48,min(12,v))
        pts.append((WX+int(wt/130.0*WWD), WY+WHH-int((v+48)/60.0*WHH)))
    d.line(pts,fill=col,width=3)
    d.text((WX+WWD+30,WY+(10 if ml==580 else 34)),lbl,fill=col,font=f_s)
for wt,nm in ((5,"DAGGER"),(31,"MACE"),(37,"DIAMOND EDGE"),(65,"HARDCLEAVE"),(110,"STONE CLUB")):
    x=WX+int(wt/130.0*WWD); d.line([x,WY,x,WY+WHH],fill=(70,70,84))
    d.text((x+3,WY+4),nm,fill=DIM,font=f_xs)
d.text((WX,WY+WHH+6),"object weight  0                                                          130",fill=DIM,font=f_xs)
d.text((WX+WWD+30,WY+70),"the term added to Strength",fill=DIM,font=f_s)
d.text((WX+WWD+30,WY+90),"before the weapon's own",fill=DIM,font=f_s)
d.text((WX+WWD+30,WY+110),"Strength and 2 x skill level.",fill=DIM,font=f_s)

# ================================================================ column B
y2=TOP
d.text((CB,y2),"Champion damage - F231_izzz_GROUP_GetMeleeActionDamage",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("damage  = F312_xzzz_CHAMPION_GetStrength(i, C01_SLOT_ACTION_HAND);",BLUE,f_m),
 ("if (!damage) goto consolation;",BLUE,f_m),
 ("damage += M02_RANDOM((damage >> 1) + 1);",BLUE,f_m),
 ("damage  = ((long)damage * (long)ActionDamageFactor) >> 5;",BLUE,f_m),
 ("defense = M03_RANDOM(32) + creature->Defense + (difficulty << 1);",BLUE,f_m),
 ("if (icon == DIAMOND EDGE)             defense -= defense >> 2;    /* 25 % pierce */",BLUE,f_m),
 ("else if (icon == HARDCLEAVE)          defense -= defense >> 3;    /* 12.5 %    */",BLUE,f_m),
 ("damage = M03_RANDOM(32) + damage - defense;",BLUE,f_m),
 ("if (damage <= 1) { consolation: ...a small random number instead... }",BLUE,f_m),
 ("<the shared spread>",VIOLET,f_m),
 ("if (icon == VORPAL BLADE && !NON_MATERIAL && !(damage >>= 1)) return 0;",BLUE,f_m),
 ("if (M03_RANDOM(64) < skillLevel) damage += damage + 10;           /* triple, +10 */",BLUE,f_m),
 ("",FG,f_s),
 ("The damage factor is a 32nds multiplier, so BERZERK at 96 is three times SWING at 16. Exactly two weapons",FG,f_s),
 ("pierce creature defence and both are matched by ICON INDEX, the same special-casing used for ELVEN BOOTS",FG,f_s),
 ("and BOOTS OF SPEED. The VORPAL BLADE HALVES its damage against material creatures - it is a weapon for",GOLD,f_s),
 ("ghosts, not for skeletons.",GOLD,f_s),
 ("",FG,f_s),
 ("The last line is the critical: a skill level in 64 chance to TRIPLE the damage and add ten. At Swing level",GOLD,f_s),
 ("12 that is nearly one blow in five.",GOLD,f_s)])
y2+=20

d.text((CB,y2),"The spread - shared by both pipelines, verbatim",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("x >>= 1;",VIOLET,f_m),
 ("x += M02_RANDOM(x) + M04_RANDOM(4);",VIOLET,f_m),
 ("x += M02_RANDOM(x);",VIOLET,f_m),
 ("x >>= 2;",VIOLET,f_m),
 ("x += M04_RANDOM(4) + 1;",VIOLET,f_m),
 ("",FG,f_s),
 ("Five lines, inlined identically in F231 (champion hits creature) and F230 (creature hits champion) - the",FG,f_s),
 ("engine has one idea of what a damage roll should look like and uses it in both directions. Net effect is",FG,f_s),
 ("roughly 0.44x the input plus about 3, with a long tail: it compresses big numbers and puts a floor under",FG,f_s),
 ("small ones, so nothing ever does literally nothing and nothing ever does exactly what the formula said.",FG,f_s)])
y2+=20

d.text((CB,y2),"What a blow is actually worth",fill=ACC,font=f_sh); y2+=34
S,ML,SK,DF,MS=60,580,5,3,700
ROWS=[]
for nm in ("DAGGER","FALCHION","SWORD","MACE","AXE","RAPIER","SABRE","SAMURAI SWORD","DELTA",
           "DIAMOND EDGE","VORPAL BLADE","HARDCLEAVE","THE INQUISITOR","STONE CLUB"):
    t=[k for k in range(46) if wname_of(k)==nm][0]
    si=actionset_of(t); acts=[a for a,mn,ic in actions(si)]
    best=max(acts,key=lambda a:A_DMG[a])
    kw=dict(diamondEdge=(nm=="DIAMOND EDGE"),hardcleave=(nm=="HARDCLEAVE"),vorpal=(nm=="VORPAL BLADE"))
    r=[mean_melee(S,t,ML,ci,DF,best,SK,n=4000,maxstam=MS,**kw) for ci in (12,4,22,9)]
    ROWS.append(("   %-15s %-8s %3d  %5.1f %5.1f %5.1f %5.1f"%(nm,ANAMES[best],WI[t]['weight'],*r),GOLD,f_m2))
y2=box(CB,y2,CW,None,FG,[
 ("Strength 60, maximum load 580, skill level 5, difficulty 3, best action of each weapon, mean damage per",FG,f_s),
 ("LANDED blow over 4000 rolls:",FG,f_s),
 ("",FG,f_s),
 ("   weapon          action    wt   Skel  PainR Demon Golem",DIM,f_m2),
 ("   creature defence                  22    45    68   240",DIM,f_m2)]+ROWS+[
 ("",FG,f_s),
 ("Against the Stone Golem every weapon collapses to the same three points. Defence 240 plus a random 32 is",GOLD,f_s),
 ("larger than any damage a champion can roll, so every blow falls into the consolation path and the weapon",GOLD,f_s),
 ("stops mattering at all. Only BERZERK, damage factor 96, escapes it often enough to be worth swinging.",GOLD,f_s),
 ("The STONE CLUB row is the weight cliff: at maximum load 580 it does nothing, at 1400 it averages 33.",GOLD,f_s)])

y2+=20
d.text((CB,y2),"The action tables - graphic 560, 44 entries each",fill=ACC,font=f_sh); y2+=34
AR=[i for i in range(44) if A_DMG[i]>0]
AR.sort(key=lambda i:-A_DMG[i])
ARL=[("   %-12s %4d %4d %5d %5d %5d  %-9s %3d"%(ANAMES[i],A_DMG[i],A_HIT[i],A_TICKS[i],A_STAM[i],A_DEF[i],SKN[A_SKILL[i]],A_EXP[i]),GOLD,f_m2) for i in AR]
y2=box(CB,y2,CW,None,FG,[
 ("   action        dmg  hit ticks  stam   def  skill      exp",DIM,f_m2)]+ARL+[
 ("",FG,f_s),
 ("Only nineteen of the forty-four actions do melee damage; the rest fire projectiles, cast, or do nothing at",FG,f_s),
 ("all to a creature. dmg is the 32nds factor, hit feeds IsLucky(75 - hit), ticks is how long the action icon",FG,f_s),
 ("stays grey, stam is charged unconditionally, and def is added to the champion's ActionDefense for exactly",FG,f_s),
 ("those ticks - which is what PARRY (+29) and BLOCK (+36) are for, and why STAB (-20) leaves you open.",FG,f_s),
 ("",FG,f_s),
 ("BERZERK is the extreme in every column: three times SWING's damage, 30 ticks of recharge, 40 stamina and",GOLD,f_s),
 ("40 experience - the most of any action in the game.",GOLD,f_s),
 ("",FG,f_s),
 ("BUG0_54: the modifier is added when the action starts and removed by C11_EVENT_ENABLE_CHAMPION_ACTION.",RED,f_s),
 ("An action with a non-zero defence and zero ticks would never be un-applied. No shipped action has that",RED,f_s),
 ("combination, but a customised data file could.",RED,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"Creature damage - F230_ezzz_GROUP_GetChampionDamage",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("if (G300_B_PartyIsSleeping) F314_gzzz_CHAMPION_WakeUp();",BLUE,f_m),
 ("F304_apzz_CHAMPION_AddSkillExperience(i, C07_SKILL_PARRY, M58_EXPERIENCE(info.Properties));",BLUE,f_m),
 ("if (sleeping || (((GetDexterity(champion) < (RANDOM(32) + info.Dexterity + 2*difficulty - 16))",BLUE,f_m),
 ("                  || !M04_RANDOM(4)) && !F308_vzzz_CHAMPION_IsLucky(champion, 60))) {",BLUE,f_m),
 ("        ... choose the wound location ...",BLUE,f_m),
 ("        attack = (M03_RANDOM(16) + info.Attack + 2*difficulty) - (parryLevel << 1);",BLUE,f_m),
 ("        if (attack <= 1) { if (M05_RANDOM(2)) return 0;  attack = M04_RANDOM(4) + 2; }",BLUE,f_m),
 ("        <the shared spread>",VIOLET,f_m),
 ("        if (M05_RANDOM(2)) attack -= M02_RANDOM((attack >> 1) + 1) - 1;",BLUE,f_m),
 ("        damage = F321_AA29_CHAMPION_AddPendingDamageAndWounds_GetDamage(i, attack, wound, type);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Being attacked is worth Parry experience whether or not the blow lands, and every Parry level subtracts",FG,f_s),
 ("TWO from the raw attack before the spread. A sleeping party is woken and hit automatically - the",GOLD,f_s),
 ("dexterity test is skipped entirely.",GOLD,f_s),
 ("",FG,f_s),
 ("Against a champion of Dexterity 55 almost every creature lands about 80 % of its attacks; the missing 20 %",FG,f_s),
 ("is IsLucky(60), not dexterity. Only the Screamer, with Dexterity 5, is genuinely easy to dodge.",FG,f_s)])
y3+=20

d.text((CC,y3),"Choosing where it lands",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("if ((woundTest = M06_RANDOM(65536)) & 0x0070) {",BLUE,f_m),
 ("        woundTest &= 0x000F;   probabilities = info.WoundProbabilities;   index = 0;",BLUE,f_m),
 ("        while (woundTest > (probabilities & 0x000F)) { probabilities >>= 4; index++; }",BLUE,f_m),
 ("        allowedWound = G024_ac_Graphic562_WoundProbabilityIndexToWoundMask[index];",BLUE,f_m),
 ("} else {",BLUE,f_m),
 ("        allowedWound = woundTest & 0x0001;      /* 0 or 1 */",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("The four nibbles are CUMULATIVE thresholds against a 0..15 roll, and the mask table is",FG,f_s),
 ("{ FEET, LEGS, TORSO, HEAD } - so the low nibble is the feet and the high nibble the head. (The comment in",FG,f_s),
 ("DEFS.H has Legs and Torso the other way round; the data says otherwise - the Ruster, which crawls, puts",GOLD,f_s),
 ("7/16 in each of the first two slots and nothing in the last.)",GOLD,f_s),
 ("",FG,f_s),
 ("The else branch is the interesting one. One attack in eight skips the table, and the allowed-wound value",RED,f_s),
 ("is then 0 or 1 - used as a MASK, so it means 'nothing' or 'ready hand only'. No creature MELEE attack can",RED,f_s),
 ("ever wound the action hand; only explosions and closing horizontal doors pass that bit. Worse, F321",RED,f_s),
 ("averages the wound defence over the allowed slots, and with a mask of",RED,f_s),
 ("zero there are no slots, so the defence is zero and the damage is scaled by (130 - 0) / 64 - a little over",RED,f_s),
 ("double. One creature attack in sixteen ignores your armour completely and hits twice as hard.",RED,f_s)])
y3+=20

d.text((CC,y3),"F321 - the defence pipeline",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("if (attackType != C0_ATTACK_NORMAL) {",BLUE,f_m),
 ("        for each allowed wound slot: defense += F313_xxxx_CHAMPION_GetWoundDefense(i, slot);",BLUE,f_m),
 ("        if (woundCount) defense /= woundCount;",BLUE,f_m),
 ("        switch (attackType) {",BLUE,f_m),
 ("          case PSYCHIC: attack = (115 - WISDOM <= 0) ? 0 : scaled(attack, 6, 115 - WISDOM); goto skip;",BLUE,f_m),
 ("          case MAGIC:   attack = adjusted(ANTIMAGIC); attack -= SpellShieldDefense;      goto skip;",BLUE,f_m),
 ("          case FIRE:    attack = adjusted(ANTIFIRE);  attack -= FireShieldDefense;       break;",BLUE,f_m),
 ("          case SELF:    defense >>= 1;",BLUE,f_m),
 ("          case BLUNT: case SHARP: case LIGHTNING: ;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("        attack = F030_aaaW_MAIN_GetScaledProduct(attack, 6, 130 - defense);",BLUE,f_m),
 ("        skip: ...wound roll... if (PartyIsSleeping) F314_gzzz_CHAMPION_WakeUp();",BLUE,f_m),
 ("}",BLUE,f_m),
 ("G409_ai_ChampionPendingDamage[i] += attack;",BLUE,f_m),
 ("",FG,f_s),
 ("PSYCHIC and MAGIC jump PAST the (130 - defence) scaling, and NORMAL skips the whole block. So armour",GOLD,f_s),
 ("reduces BLUNT, SHARP, FIRE and SELF and does nothing whatever against MAGIC, PSYCHIC or NORMAL. Wisdom",GOLD,f_s),
 ("115 or above is total immunity to psychic attacks. BUG0_41 - a Megamax code-generation fault in F307 -",RED,f_s),
 ("makes Antifire and Antimagic read as zero, so those two statistics do nothing at all and a fire or magic",RED,f_s),
 ("attack is multiplied by 170/128 regardless.",RED,f_s),
 ("",FG,f_s),
 ("F313 sums the armour in the wounded slot plus any SHIELD held in either hand, weighted by",FG,f_s),
 ("G050_auc_Graphic562_WoundDefenseFactor = { %d, %d, %d, %d, %d, %d } over ready hand, action hand, head,"%tuple(WOUNDDEFFACTOR),BLUE,f_m2),
 ("torso, legs and feet - which is how a shield in your hand protects your head. Sleeping halves the result.",FG,f_s)])
y3+=20

d.text((CC,y3),"What it costs to be hit",fill=ACC,font=f_sh); y3+=34
CR=[]
for i in (0,4,9,11,12,17,18,21,22,24,6,2):
    c=CI[i]
    r=[mean_creature(i,3,4,dv,n=4000) for dv in (0,30,60)]
    CR.append(("   %-16s %-8s %3d  %5.1f %5.1f %5.1f"%(c['name'],c['atkTypeName'],c['attack'],*r),GOLD,f_m2))
y3=box(CC,y3,CW,None,FG,[
 ("Difficulty 3, Parry level 4, mean damage per LANDED attack over 4000 rolls:",FG,f_s),
 ("",FG,f_s),
 ("   creature         type     atk   def0 def30 def60",DIM,f_m2)]+CR+[
 ("",FG,f_s),
 ("The Wizard Eye, the Vexirk, the Materializer and the three ARCHENEMY lords do the same damage through",GOLD,f_s),
 ("plate as through nothing - they are all MAGIC. The Screamer and the Giggler are harmless.",GOLD,f_s),
 ("",FG,f_s),
 ("if (M07_GET(CreatureInfo->Attributes, MASK0x2000_ARCHENEMY)) { /* Lord Chaos cannot be damaged */ }",BLUE,f_m),
 ("",FG,f_s),
 ("F190_zzzz_GROUP_GetDamageCreatureOutcome opens with an empty branch. All three ARCHENEMY creatures -",RED,f_s),
 ("Lord Chaos, Lord Order and the Grey Lord - are outright invulnerable to every weapon and every spell.",RED,f_s),
 ("The only answer is FLUXCAGE then FUSE, and those two actions exist on exactly one action set: the",RED,f_s),
 ("complete Firestaff. The endgame is a locked door, not a difficulty wall.",RED,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: GROUP2.C F229 / F230 / F231, GROUP1.C F190 / F191, CHAMPION.C F306 / F307 / F308 / F311 / F312 / F313 / F321, MENUS.C F402.  "
                "Data: graphic 559 (CreatureInfo at 676, WeaponInfo at 1682, ArmourInfo at 1450), graphic 560 (action tables), graphic 562 (G023 ordered cells, G024 wound masks, G050 wound defence factors).  "
                "All damage figures are Monte Carlo over a faithful reimplementation of the two pipelines.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("attack_damage.png")
print("attack_damage.png", im.size)
