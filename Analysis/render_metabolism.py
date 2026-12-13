import sys, os, struct, collections
exec(open("metabolism_data.py").read())
exec(open("inventory_base.py").read())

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

# ---------------------------------------------------------------- game bitmaps
def crop(x1,y1,x2,y2,scale):
    im2=Image.new('RGB',(x2-x1+1,y2-y1+1))
    im2.putdata([PAL[vp[r][c]] for r in range(y1,y2+1) for c in range(x1,x2+1)])
    return im2.resize(((x2-x1+1)*scale,(y2-y1+1)*scale),Image.NEAREST)

def panel_img(food,water,poisoned=False,scale=3):
    blit(17,0,0)                       # restore the inventory background under the panel
    b=BOX("G032_Box_Panel");  blit(20,b[0],b[2],8)
    bf=BOX("G035_Box_Food");  blit(30,bf[0],bf[2],12)
    bw=BOX("G036_Box_Water"); blit(31,bw[0],bw[2],12)
    if poisoned:
        bp=BOX("G037_Box_Poisoned"); blit(32,bp[0],bp[2],12)
    def bar2(amount,y,col):
        c = 8 if amount < -512 else (11 if amount < 0 else col)   # F344: RED / YELLOW / own
        w=min(amount+1024,3071)>>5
        fill(115,y+2,115+w,y+8,0); fill(113,y,113+w,y+6,c)
    bar2(food,69,5); bar2(water,92,14)
    return crop(b[0],b[2],b[1],b[3],scale)

def icon_img(idx,scale=3):
    fill(0,0,17,17,0); icon(idx,1,1)
    return crop(0,0,17,17,scale)

PANELS=[panel_img(1500,1500),panel_img(-260,700),panel_img(-900,-620),
        panel_img(900,900,True)]
FOODICONS=[icon_img(168+i) for i in range(8)]
WSKIN=icon_img(9); MOUTH=icon_img(205)

# ---------------------------------------------------------------- canvas
IMW,IMH=3400,2470
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - champion metabolism",fill=FG,font=f_t)
d.text((40,72),"F331_auzz_CHAMPION_ApplyTimeEffects: one function, fired every 64 ticks, that feeds, waters, rests, heals, poisons and starves the whole party.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip: the panel itself
sy=112
d.rounded_rectangle([40,sy,3360,sy+322],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"The only place the player ever sees it - F345_xxxx_INVENTORY_DrawPanel_FoodWaterPoisoned, drawn from the real game bitmaps",fill=ACC,font=f_h)
PCAP=[("Food 1500  Water 1500","fresh out of the mirror: 1500 + rnd(0..255) each",GREEN),
      ("Food -260  Water 700","below zero the food bar turns yellow - no more stamina bonus",GOLD),
      ("Food -900  Water -620","below -512 both bars turn red and start draining stamina",RED),
      ("POISONED","C032_GRAPHIC_POISONED_LABEL, drawn while PoisonEventCount != 0",VIOLET)]
px=62
for (p,(t1,t2,col)) in zip(PANELS,PCAP):
    im.paste(p,(px,sy+52))
    d.text((px,sy+52+p.size[1]+8),t1,fill=col,font=f_b)
    d.text((px,sy+52+p.size[1]+28),t2,fill=DIM,font=f_l)
    px+=p.size[0]+52
# food icons
fx=2010
d.text((fx,sy+52),"G242_ai_Graphic559_FoodAmounts[8] - eight 16-bit values at offset 1378 of graphic 559",fill=FG,font=f_b)
ix=fx
for (nm,val),ic in zip(FOODTBL,FOODICONS):
    im.paste(ic,(ix,sy+84))
    d.text((ix,sy+84+ic.size[1]+6),"%d"%val,fill=GOLD,font=f_b)
    ix+=ic.size[0]+62
ix=fx
for (nm,val),ic in zip(FOODTBL,FOODICONS):
    w=d.textlength(nm,font=f_xs)
    d.text((ix+ic.size[0]/2-w/2,sy+84+ic.size[1]+26),nm,fill=DIM,font=f_xs)
    ix+=ic.size[0]+62
im.paste(WSKIN,(fx,sy+206)); im.paste(MOUTH,(fx+80,sy+206))
d.text((fx+150,sy+210),"WATERSKIN: three charges, +800 water each, refilled to 3 at a fountain.  WATER FLASK potion: +1600.",fill=FG,font=f_s)
d.text((fx+150,sy+232),"Both capped at 2048.  Anything reaching the mouth needs MASK0x0001_MOUTH in its ObjectInfo.AllowedSlots.",fill=FG,font=f_s)
d.text((fx+150,sy+254),"Eating a piece of food destroys the object; drinking only empties the flask (Type becomes EMPTY FLASK).",fill=DIM,font=f_s)

CA,CB,CC=40,1180,2320; CW=1060
TOP=478

# ================================================================ column A
y1=TOP
d.text((CA,y1),"The clock",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("G313_ul_GameTime++;                                        /* once round the main loop */",BLUE,f_m),
 ("if (!((int)G313_ul_GameTime & (G300_B_PartyIsSleeping ? 15 : 63)))",BLUE,f_m),
 ("        F331_auzz_CHAMPION_ApplyTimeEffects_COPYPROTECTIONF();",BLUE,f_m),
 ("",FG,f_s),
 ("The main loop will not go round again until the vertical blank handler has counted past",FG,f_s),
 ("G318_i_WaitForInputMaximumVerticalBlankCount, which is 10 while awake - so a tick is 11 vertical blanks,",FG,f_s),
 ("0.22 s on a PAL machine. Sleeping sets that counter to 0, and a tick becomes a single vertical blank.",FG,f_s),
 ("",FG,f_s),
 ("                         awake                 asleep",DIM,f_m2),
 ("   one tick             11 vbl = 0.22 s        1 vbl = 0.02 s",GOLD,f_m2),
 ("   F331 fires every     64 ticks = 14.1 s      16 ticks = 0.32 s",GOLD,f_m2),
 ("   ratio                                       44x faster",GOLD,f_m2),
 ("",FG,f_s),
 ("Everything below therefore runs forty-four times faster in real time while the party is asleep - the",GOLD,f_s),
 ("healing, and the hunger, and the poison.",GOLD,f_s)])
y1+=20

d.text((CA,y1),"The eight-slot rotor",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("L1012_ui_TimeCriteria = (((GameTime & 0x0080) + ((GameTime & 0x0100) >> 2))",BLUE,f_m),
 ("                                            + ((GameTime & 0x0040) << 2)) >> 2;",BLUE,f_m),
 ("",FG,f_s),
 ("Three bits of the clock, permuted and rescaled. Over 512 ticks - eight calls - it walks a bit-reversed",FG,f_s),
 ("sequence through the eight multiples of 16:",FG,f_s),
 ("",FG,f_s),
 ("   call    0    1    2    3    4    5    6    7",DIM,f_m2),
 ("   value   0   64   32   96   16   80   48  112",GOLD,f_m2),
 ("",FG,f_s),
 ("Regeneration only happens on a call whose value is below a threshold, so a statistic does not set a rate",FG,f_s),
 ("- it sets a DUTY CYCLE, how many of those eight slots you get. Health uses Vitality + 12:",FG,f_s),
 ("",FG,f_s),
 ("   Vitality  21-36    37-52    53-68    69-84    85-100    101+",DIM,f_m2),
 ("   slots      3/8      4/8      5/8      6/8      7/8       8/8",GOLD,f_m2),
 ("",FG,f_s),
 ("The rate is a staircase with sixteen-point steps. Fifteen points of Vitality can be worth nothing at all,",GOLD,f_s),
 ("and one point can be worth a quarter more healing - which is what a NETA potion is really buying.",GOLD,f_s),
 ("Of the twenty-four champions in the mirrors, 7 start on 3/8, 16 on 4/8, and only HAWK (Vitality 55) on 5/8.",FG,f_s)])
y1+=20

d.text((CA,y1),"Health",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("if ((CurrentHealth < MaximumHealth) && (CurrentStamina >= (MaximumStamina >> 2))",BLUE,f_m),
 ("                 && (timeCriteria < (Statistics[VITALITY][CURRENT] + 12))) {",BLUE,f_m),
 ("        healthGain = (MaximumHealth >> 7) + 1;",BLUE,f_m),
 ("        if (PartyIsSleeping)                       healthGain <<= 1;",BLUE,f_m),
 ("        if (neck == EKKHARD CROSS)                 healthGain += (healthGain >> 1) + 1;",BLUE,f_m),
 ("        CurrentHealth += min(healthGain, MaximumHealth - CurrentHealth);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Three gates: you must be hurt, you must have at least a QUARTER of your stamina, and the rotor must",FG,f_s),
 ("be in one of your Vitality slots. Stamina is the interesting one - an exhausted champion does not heal.",FG,f_s),
 ("",FG,f_s),
 ("The gain is proportional to maximum health, so healing takes about the same wall-clock time whatever",GOLD,f_s),
 ("your health pool is. All twenty-four starting champions have MaximumHealth under 128, so for every one",GOLD,f_s),
 ("of them (MaximumHealth >> 7) + 1 is exactly 1.",GOLD,f_s),
 ("",FG,f_s),
 ("   HALK   90 hp, Vitality 46, 4/8      near-death to full:   41m46s awake      28s asleep",GOLD,f_m2),
 ("   SYRA   53 hp, Vitality 45, 4/8                            24m24s awake      16s asleep",GOLD,f_m2),
 ("   a late-game 999 hp champion, Vit 80                       39m01s awake      26s asleep",GOLD,f_m2),
 ("",FG,f_s),
 ("EKKHARD CROSS on the neck turns a gain of 1 into 2, and a sleeping gain of 2 into 4 - it literally",VIOLET,f_s),
 ("doubles regeneration for a starting champion. In 1.0 and 1.1 it was a flat +1.",VIOLET,f_s)])
y1+=20

d.text((CA,y1),"Mana, and what it costs",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("wizardSkillLevel = GetSkillLevel(WIZARD) + GetSkillLevel(PRIEST);          /* the SUM */",BLUE,f_m),
 ("if ((CurrentMana < MaximumMana) && (timeCriteria < (WISDOM + wizardSkillLevel))) {",BLUE,f_m),
 ("        manaGain = MaximumMana / 40;",BLUE,f_m),
 ("        if (PartyIsSleeping) manaGain <<= 1;",BLUE,f_m),
 ("        manaGain++;",BLUE,f_m),
 ("        F325_bzzz_CHAMPION_DecrementStamina(i, manaGain * max(7, 16 - wizardSkillLevel));",BLUE,f_m),
 ("        CurrentMana += min(manaGain, MaximumMana - CurrentMana);",BLUE,f_m),
 ("} else if (CurrentMana > MaximumMana) CurrentMana--;                /* EE potion overflow bleeds off */",BLUE,f_m),
 ("",FG,f_s),
 ("Mana is the only thing in the function that is BOUGHT rather than given: every point costs between 7 and",GOLD,f_s),
 ("14 stamina, and stamina is paid for in food. A starting wizard at Wizard 1 + Priest 1 pays 14 stamina per",GOLD,f_s),
 ("mana point; at a combined level of 9 the price bottoms out at 7. The mana duty cycle uses Wisdom plus",FG,f_s),
 ("that same sum, so wisdom widens the window and skill lowers the price.",FG,f_s),
 ("",FG,f_s),
 ("Twelve of the twenty-four champions start on 3/8 mana slots, eleven on 4/8, and HALK - Wisdom 30, no",FG,f_s),
 ("magic at all - on 2/8, regenerating a maximum mana of 0.",FG,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"One loop does stamina, food and water",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("cycles = 4;  magnitude = MaximumStamina;",BLUE,f_m),
 ("while (CurrentStamina < (magnitude >>= 1)) cycles += 2;      /* +2 per halving you are under */",BLUE,f_m),
 ("",BLUE,f_m),
 ("amount = bounded(1, (MaximumStamina >> 8) - 1, 6);",BLUE,f_m),
 ("if (PartyIsSleeping) amount <<= 1;",BLUE,f_m),
 ("delay = GameTime - G362_l_LastPartyMovementTime;",BLUE,f_m),
 ("if (delay >  80) amount++;",BLUE,f_m),
 ("if (delay > 250) amount++;                       /* stand still and you recover faster */",BLUE,f_m),
 ("",BLUE,f_m),
 ("do {  aboveHalf = (cycles <= 4);",BLUE,f_m),
 ("      if (Food  < -512) { if (aboveHalf) { loss += amount; Food  -= 2; } }",BLUE,f_m),
 ("      else { if (Food  >= 0) loss -= amount;  Food  -= aboveHalf ? 2 : cycles >> 1; }",BLUE,f_m),
 ("      if (Water < -512) { if (aboveHalf) { loss += amount; Water -= 1; } }",BLUE,f_m),
 ("      else { if (Water >= 0) loss -= amount;  Water -= aboveHalf ? 1 : cycles >> 2; }",BLUE,f_m),
 ("} while (--cycles && ((CurrentStamina - loss) < MaximumStamina));",BLUE,f_m),
 ("F325_bzzz_CHAMPION_DecrementStamina(i, loss);           /* loss is NEGATIVE when you are fed */",BLUE,f_m),
 ("",FG,f_s),
 ("A negative decrement is a gain. Food and water are a battery: while both are above zero each iteration",GOLD,f_s),
 ("hands back 2 x amount stamina and burns a little of each. The lower your stamina, the more iterations",GOLD,f_s),
 ("run - so recovery is fast, and expensive. Exertion is paid for in food, immediately.",GOLD,f_s)])
y2+=20

d.text((CB,y2),"What one call actually costs",fill=ACC,font=f_sh); y2+=34
BT=[]
for f in (1.0,0.90,0.60,0.49,0.24,0.12,0.06,0.02,0.0):
    t=burn(750,f)
    BT.append(("   %5.0f%%      %2d        %2d        %4d      %4d       %+4d"%(
        f*100,t['cycles'],t['iters'],t['food'],t['water'],t['stam']),GOLD,f_m2))
y2=box(CB,y2,CW,None,FG,[
 ("HALK, MaximumStamina 750, amount = 1, food and water both healthy:",FG,f_s),
 ("",FG,f_s),
 ("   stamina    cycles    loops      food     water    stamina",DIM,f_m2)]+BT+[
 ("",FG,f_s),
 ("At full stamina the loop runs ONCE and the whole call costs 2 food and 1 water. Flat on your face it",FG,f_s),
 ("runs eighteen times, costs 85 food and 39 water, and hands back 36 stamina. Sleeping doubles amount;",FG,f_s),
 ("standing still for 250 ticks adds 2 to it - a stationary sleeping champion recovers four times as fast",FG,f_s),
 ("per call, and forty-four times as fast per second.",FG,f_s),
 ("",FG,f_s),
 ("amount = bounded(1, (MaximumStamina >> 8) - 1, 6) needs 768 stamina for 2 and 1792 for the cap of 6.",DIM,f_s),
 ("Twenty-one of the twenty-four champions start on 1; HAWK, STAMM and AZIZI start on 2.",DIM,f_s)])
y2+=20

d.text((CB,y2),"The two bars",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("pixelWidth = (min(Amount + 1024, 3071)) >> 5;      /* 0..95 pixels */",BLUE,f_m),
 ("colour = Amount < -512 ? RED : Amount < 0 ? YELLOW : (LIGHT BROWN | BLUE);",BLUE,f_m),
 ("",FG,f_s),
 ("Food and Water are plain signed ints running from +2048 down to a hard floor of -1024, and the bar shows",FG,f_s),
 ("the whole range - the visible bar is already a third full when you are at zero. Three zones:",FG,f_s),
 ("",FG,f_s),
 ("   +2048 .. 0     fed         the battery pays out stamina",GREEN,f_m2),
 ("   0 .. -512      hungry      still draining, but no stamina bonus       bar turns yellow",GOLD,f_m2),
 ("   -512 .. -1024  starving    now draining stamina every call            bar turns red",RED,f_m2),
 ("",FG,f_s),
 ("At rest - full stamina, one loop per call - the timings come out in round numbers:",FG,f_s),
 ("",FG,f_s),
 ("                     full to yellow      yellow to red       and asleep",DIM,f_m2),
 ("   food              4h 00m              1h 00m              5m27s  /  1m21s",GOLD,f_m2),
 ("   water             8h 00m              2h 00m             10m55s  /  2m43s",GOLD,f_m2),
 ("",FG,f_s),
 ("A DRAGON STEAK is 1400 of the 3072-point range: a little under half of everything a champion can hold.",FG,f_s),
 ("The mouth indicator in the status box (G048_Box_Mouth) switches to C034_GRAPHIC_SLOT_BOX_WOUNDED as",DIM,f_s),
 ("soon as Food or Water goes below zero, or PoisonEventCount is non-zero.",DIM,f_s)])
y2+=20

d.text((CB,y2),"Starving to death",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("VOID F325_bzzz_CHAMPION_DecrementStamina(i, decrement) {",BLUE,f_m),
 ("        if ((stamina = (Champion->CurrentStamina -= decrement)) <= 0) {",BLUE,f_m),
 ("                Champion->CurrentStamina = 0;",BLUE,f_m),
 ("                F321_..._AddPendingDamageAndWounds(i, (-stamina) >> 1, NO_WOUND, C0_ATTACK_NORMAL);",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Below -512 the sign flips: each aboveHalf iteration ADDS amount to the loss instead of subtracting it,",FG,f_s),
 ("and both bars can do it at once. Stamina falls, hits zero, and half of the overshoot becomes damage.",FG,f_s),
 ("",FG,f_s),
 ("That damage is C0_ATTACK_NORMAL, which in F321 skips the whole defence path: no armour, no wound",RED,f_s),
 ("defence, no Vitality, no shield. Starvation cannot be armoured against.",RED,f_s),
 ("",FG,f_s),
 ("And the wake-up call - if (PartyIsSleeping) F314_gzzz_CHAMPION_WakeUp(); - lives INSIDE the",RED,f_s),
 ("attackType != C0_ATTACK_NORMAL branch. Starvation damage does not wake the party. Neither does poison.",RED,f_s),
 ("You can sleep a party to death in under ten minutes of real time and never see it happen.",RED,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"Poison",fill=ACC,font=f_sh); y3+=34
PT=[]
for c in POISONERS:
    p=adjusted_poison(c['poison']); e,dm,tk=poison_chain(p)
    PT.append(("   %-15s %4d %5d %5d %6d   %-7s %s"%(c['name'],c['poison'],p,e,dm,hms(tk*TICK_AWAKE),hms(tk*TICK_ASLEEP)),GOLD,f_m2))
y3=box(CC,y3,CW,None,FG,[
 ("F321(i, max(1, attack >> 6), NO_WOUND, C0_ATTACK_NORMAL);",BLUE,f_m),
 ("if (--attack) {  PoisonEventCount++;",BLUE,f_m),
 ("        event.Type = C75_EVENT_POISON_CHAMPION;  event.B.Attack = attack;",BLUE,f_m),
 ("        SET_MAP_AND_TIME(event.Map_Time, mapIndex, GameTime + 36);  AddEvent(&event);  }",BLUE,f_m),
 ("",FG,f_s),
 ("Poison is a self-rescheduling chain, not a duration. Each link does max(1, attack/64) damage, decrements",FG,f_s),
 ("the attack by one and books itself 36 ticks later - so an attack of N means N events, N-1 x 36 ticks, and",FG,f_s),
 ("only one event slot occupied at a time. A creature's PoisonAttack first goes through F307, which because",FG,f_s),
 ("of BUG0_41 always uses a factor of 170: the stored value is multiplied by 170/128, and Vitality - the one",FG,f_s),
 ("statistic that should have mattered - is ignored entirely. The Megamax compiler made poison worse.",FG,f_s),
 ("",FG,f_s),
 ("   creature          raw   adj  ticks damage   awake   asleep",DIM,f_m2)]+PT+[
 ("",FG,f_s),
 ("A Giant Scorpion sting is a forty-minute, 699-point death sentence that no armour touches and that will",RED,f_s),
 ("not wake a sleeping party - and it is only rolled on a 50/50 after damage lands. ANTIVENIN calls",RED,f_s),
 ("F323_xxxx_CHAMPION_Unpoison, which sweeps all 467 event slots and deletes every POISON_CHAMPION event",FG,f_s),
 ("for that champion; dying does the same.",FG,f_s)])
y3+=20

d.text((CC,y3),"Statistics drift home",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("if (!((int)GameTime & (PartyIsSleeping ? 63 : 255))) {",BLUE,f_m),
 ("        for (s = LUCK; s <= ANTIFIRE; s++) {",BLUE,f_m),
 ("                if (Stat[CURRENT] < Stat[MAXIMUM]) Stat[CURRENT]++;",BLUE,f_m),
 ("                else if (Stat[CURRENT] > Stat[MAXIMUM])",BLUE,f_m),
 ("                        Stat[CURRENT] -= Stat[CURRENT] / Stat[MAXIMUM];",BLUE,f_m),
 ("        } }",BLUE,f_m),
 ("",FG,f_s),
 ("Every 256 ticks awake (56 s) and every 64 asleep, all seven statistics take one step back towards their",FG,f_s),
 ("maximum. Damage to a statistic heals at exactly one point per 56 seconds, for all seven at once.",FG,f_s),
 ("",FG,f_s),
 ("Above the maximum - which is where a KU or ROS or DANE potion puts you - the decay is proportional:",GOLD,f_s),
 ("current / maximum per step. A Strength of 170 over a maximum of 45 loses 3 a step, then 2, then 1, so",GOLD,f_s),
 ("the top of a potion evaporates quickly and the last few points linger. In 1.0 and 1.1 it was a flat -1.",GOLD,f_s),
 ("",FG,f_s),
 ("F348 caps a potion at 170 in 1.2 (255 in 1.0, 250 in 1.1), halves the delta above 120 and halves it again",DIM,f_s),
 ("above 150 - so the same potion that gives +18 at Strength 40 gives +5 at Strength 155.",DIM,f_s)])
y3+=20

d.text((CC,y3),"Experience becomes levels",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("level = 1;  while (experience >= 500) { experience >>= 1; level++; }",BLUE,f_m),
 ("",FG,f_s),
 ("A pure doubling ladder - level L needs 500 << (L-2). 500 for NEOPHYTE, 1000 NOVICE, 2000 APPRENTICE, and",FG,f_s),
 ("on up to 8192000 for ARCHMASTER at level 16. The mirrors hand out 125 << value per hidden skill, so a",FG,f_s),
 ("starting skill value of 3 is 1000 experience; a hidden skill's level averages its own and its base skill's.",FG,f_s),
 ("",FG,f_s),
 ("F304_apzz_CHAMPION_AddSkillExperience gates the award three ways before it counts anything:",FG,f_s),
 ("   no creature has attacked in 150 ticks and the skill is a fighting one   ->  experience >>= 1",GOLD,f_m2),
 ("   experience *= G269_ps_CurrentMap->C.Difficulty      (0 on level 0, 1..6 below)",GOLD,f_m2),
 ("   a creature attacked within the last 25 ticks and the skill is a fighting one  ->  experience <<= 1",GOLD,f_m2),
 ("",FG,f_s),
 ("so the same blow is worth four times as much in a live melee as it is on an already-dead creature, and",GOLD,f_s),
 ("six times as much on level 12 as on level 1. TemporaryExperience takes bounded(1, exp/8, 100) on top,",FG,f_s),
 ("capped at 32000, and decays by one per champion per F331 call - a short-lived boost to the skill LEVEL",FG,f_s),
 ("that the panel deliberately hides (it is read with MASK0x8000_IGNORE_TEMPORARY_EXPERIENCE).",FG,f_s)])
y3+=20

d.text((CC,y3),"What a level costs the body",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   class     health/level   stamina/level   major       minor      mana",DIM,f_m2),
 ("   FIGHTER   3 x L          MaxStam / 16    Strength    Dexterity  -",GOLD,f_m2),
 ("   NINJA     2 x L          MaxStam / 21    Dexterity   Strength   -",GOLD,f_m2),
 ("   PRIEST    1.5 x L        MaxStam / 25    -           Wisdom     L + rnd(0..3)",GOLD,f_m2),
 ("   WIZARD    1 x L          MaxStam / 32    Wisdom      -          1.5 x L + rnd(0..3)",GOLD,f_m2),
 ("",FG,f_s),
 ("major = 1 + rnd(2), minor = rnd(2). Health then takes L' + rnd(L'/2 + 1) and stamina takes S + rnd(S/2+1),",FG,f_s),
 ("so the printed figures are floors. Vitality gains rnd(2), ANDed with the new level for everything except",FG,f_s),
 ("Priest - which means a Fighter, Ninja or Wizard can only gain Vitality on ODD levels, while a Priest can",GOLD,f_s),
 ("gain it on every one. Anti-fire is the mirror image: rnd(2) & ~level, so only on EVEN levels.",GOLD,f_s),
 ("",FG,f_s),
 ("Stamina is a percentage of what you already have, so it compounds: a Fighter gains about 7.7% a level and",GOLD,f_s),
 ("a Wizard about 4.7%. Health is linear in the level, so it does not. Maximum health is clamped at 999,",FG,f_s),
 ("stamina at 9999 and mana at 900.",FG,f_s)])
y3+=20

d.text((CC,y3),"1.0 / 1.1  ->  1.2",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   F331 while sleeping      every 64 ticks          every 16 ticks",GOLD,f_m2),
 ("   mana gain               MaxMana/64 + 1          MaxMana/40 + 1, doubled asleep",GOLD,f_m2),
 ("   mana stamina cost       max(7, 16 - level)      x the gain",GOLD,f_m2),
 ("   sleeping stamina        += max(1, amount/2)     amount <<= 1",GOLD,f_m2),
 ("   standing-still bonus    at 100 and 500 ticks    at 80 and 250 ticks",GOLD,f_m2),
 ("   sleeping health         += max(1, gain/2)       gain <<= 1",GOLD,f_m2),
 ("   EKKHARD CROSS           += 1                    += gain/2 + 1",GOLD,f_m2),
 ("   statistics recover      every 256 ticks         every 64 while sleeping",GOLD,f_m2),
 ("   over-maximum decay      -1                      -= current / maximum",GOLD,f_m2),
 ("   potion cap              255 (1.0) / 250 (1.1)   170, halved above 120 and 150",GOLD,f_m2),
 ("",FG,f_s),
 ("Every one of these is marked CHANGE3_00_IMPROVEMENT 'Faster regeneration' in the source. Version 1.2",FG,f_s),
 ("did not rebalance the dungeon - it rebalanced the body, and made sleeping the intended way to recover.",FG,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: CHAMPION.C F331 / F304 / F303 / F322 / F323 / F325 / F319 / F321, MAIN.C main loop and the vertical blank handler, INVNTORY.C F344 / F345 / F348 / F349, "
                "TIMELINE.C C75_EVENT_POISON_CHAMPION, COMMAND.C C145_COMMAND_SLEEP.  Data: graphic 559 (FoodAmounts at 1378, CreatureInfo at 676), graphic 562 (panel boxes), DUNGEON.DAT champion texts.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("champion_metabolism.png")
print("champion_metabolism.png", im.size)
