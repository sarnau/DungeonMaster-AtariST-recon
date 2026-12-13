import sys, os, struct, collections
exec(open("spell_data.py").read())

# ---------------------------------------------------------------- pixel helpers
G9=grid(9); G11=grid(11)
def fontglyph(c):
    return [[(FONT[r*128+c]>>(4-k))&1 for k in range(5)] for r in range(6)]
def rune_img(c,scale=6,fg=(120,230,225),bg=None):
    g=fontglyph(c)
    im2=Image.new('RGBA',(5*scale,6*scale),(0,0,0,0) if bg is None else bg+(255,))
    d2=ImageDraw.Draw(im2)
    for r in range(6):
        for k in range(5):
            if g[r][k]: d2.rectangle([k*scale,r*scale,k*scale+scale-1,r*scale+scale-1],fill=fg+(255,))
    return im2
def prt(buf,x,y,col,ch):
    """F040_aacZ_TEXT_Print of a single character into a palette-index buffer."""
    y-=4
    g=fontglyph(ch)
    for r in range(6):
        for k in range(5):
            if g[r][k] and 0<=y+r<len(buf) and 0<=x+k<len(buf[0]): buf[y+r][x+k]=col
def spell_area(step,syms):
    """Rebuild the 96x33 spell area exactly as F394/F392/F393 do."""
    a=[row[:] for row in G9]                         # C009 background
    for y in range(0,8):                             # F393 fills the controls box with black
        for x in range(96): a[y][x]=0
    # line 2 - available symbols, from band 1 of graphic 11
    ln=[G11[12+r][:] for r in range(12)]
    x=1
    for k in range(6):
        x+=14; prt(ln,x,8,4,96+step*6+k)
    for r in range(1,12): a[9+r-1]=ln[r][:]          # screen y 51..61
    # line 3 - the champion's own symbols, from band 2
    ln=[G11[24+r][:] for r in range(12)]
    x=8
    for k,c in enumerate(syms):
        x+=9; prt(ln,x,8,4,c)
    for r in range(1,12): a[21+r-1]=ln[r][:]         # screen y 63..73
    return a
def toimg(g,s=1,bg=(18,18,22)):
    h=len(g); w=len(g[0]); im2=Image.new('RGB',(w,h))
    im2.putdata([PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im2.resize((w*s,h*s),Image.NEAREST) if s>1 else im2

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
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200)
KCOL={'potion':GREEN,'projectile':RED,'other':VIOLET}
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(17,True)

IMW,IMH=3400,2420
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the spells",fill=FG,font=f_t)
d.text((40,72),"Twenty-four runes, twenty-five spells, and a 200-byte table in graphic 560. The engine has no idea what any of them are called.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- A: the spell area
X=40; Y=118
d.text((X,Y),"The spell area, 96 x 33 pixels at screen (224,42) - one rune added at each of four steps",fill=ACC,font=f_sh); Y+=34
S=4
STEPS=[(0,[],"empty: the six power runes are offered"),
       (1,[96+0*6+5],"MON chosen: now the elemental influences"),
       (2,[96+0*6+5,96+1*6+3],"MON FUL: now the forms"),
       (3,[96+0*6+5,96+1*6+3,96+2*6+3],"MON FUL IR - a fireball, ready to cast")]
for k,(step,syms,cap) in enumerate(STEPS):
    gx=X+(k%2)*(96*S+120); gy=Y+(k//2)*(33*S+60)
    im.paste(toimg(spell_area(step,syms),S),(gx,gy))
    d.rectangle([gx,gy,gx+96*S-1,gy+33*S-1],outline=BOXED)
    d.text((gx,gy+33*S+6),cap,fill=DIM,font=f_l)
# button map annotation on the last panel
gx=X+(96*S+120); gy=Y+(33*S+60)
for bi,(x1,x2,y1,y2) in enumerate(SPELLBOX):
    rx1=gx+(x1-224)*S; rx2=gx+(x2-224)*S; ry1=gy+(y1-42)*S; ry2=gy+(y2-42)*S
    d.rectangle([rx1,ry1,rx2,ry2],outline=(255,120,120) if bi==6 else (255,205,110),width=1)
d.text((gx,gy+33*S+22),"G464_as_Graphic561_Box_SpellSymbolsAndDelete[7] - six rune buttons and the recant arrow",fill=(255,205,110),font=f_l)
d.text((gx,gy+33*S+38),"the whole lower box, x 234-303 y 63-73, is command 108 CAST",fill=(255,120,120),font=f_l)
Y+=2*(33*S+60)+34

Y=box(X,Y,1100,None,FG,[
 ("Character code = 96 + 6 * SymbolStep + index, so the 24 runes are simply font characters 96 to 119 - the",FG,f_s),
 ("glyphs live in graphic 557 next to the alphabet, 5 x 6 pixels each. Clicking a rune runs F399, which charges",FG,f_s),
 ("its mana immediately, appends the character to Champion->Symbols[] and advances SymbolStep with M17_NEXT -",FG,f_s),
 ("so the fourth rune wraps the step back to 0 and a fifth click starts overwriting the power rune.",GOLD,f_s),
 ("F400 recants a rune but does NOT refund the mana. Neither does a spell that turns out to be meaningless.",GOLD,f_s)])

# ---------------------------------------------------------------- B: the runes
Y+=26
d.text((X,Y),"The twenty-four runes and what each one costs",fill=ACC,font=f_sh); Y+=32
USED=set()
for s in SPELLS:
    for st_,x in s['runes']: USED.add((st_,x))
CW=248; CH_=126
for r in range(4):
    for c in range(6):
        gx=X+c*CW; gy=Y+r*CH_
        used = (r,c) in USED or r==0
        d.rounded_rectangle([gx,gy,gx+CW-14,gy+CH_-16],8,fill=CARD if used else (40,30,30),
                            outline=BOXED if used else (150,80,80),width=1)
        im.paste(rune_img(96+r*6+c,7,CYAN if used else (200,120,120)),(gx+12,gy+12),rune_img(96+r*6+c,7,CYAN if used else (200,120,120)))
        d.text((gx+62,gy+14),ROWS[r][c],fill=FG if used else (230,150,150),font=f_n)
        d.text((gx+62,gy+36),"char %d"%(96+r*6+c),fill=DIM,font=f_xs)
        d.text((gx+62,gy+50),"base %d mana"%BASECOST[r][c],fill=GOLD,font=f_xs)
        if r==0:
            d.text((gx+12,gy+66),"x%.1f on later runes"%(MULT[c]/8),fill=BLUE,font=f_xs)
            d.text((gx+12,gy+80),"+%d to required level"%(c+1),fill=BLUE,font=f_xs)
        else:
            n=sum(1 for s in SPELLS if (r,c) in s['runes'])
            d.text((gx+12,gy+66),("in %d spell%s"%(n,"" if n==1 else "s")) if n else "in NO spell at all",
                   fill=DIM if n else RED,font=f_xs)
    d.text((X+6*CW+4,Y+r*CH_+40),"step %d"%r,fill=ACC,font=f_b)
    d.text((X+6*CW+4,Y+r*CH_+58),ROWNAME[r],fill=DIM,font=f_xs)
Y+=4*CH_+6

# ---------------------------------------------------------------- C: the spell table
TX=1720; TY=118
d.text((TX,TY),"All twenty-five spells - G487_as_Graphic560_Spells, 25 records of 8 bytes",fill=ACC,font=f_sh); TY+=34
COLS=[(0,"runes"),(150,"name"),(360,"skill"),(470,"kind"),(580,"target"),(830,"lvl"),(900,"mana"),(1030,"freeze")]
d.text((TX,TY),"",fill=FG,font=f_s)
for x,t in COLS: d.text((TX+x,TY),t,fill=DIM,font=f_xs)
d.text((TX+830,TY+12),"LO / MON",fill=(96,98,108),font=f_xs)
d.text((TX+900,TY+12),"LO / MON",fill=(96,98,108),font=f_xs)
TY+=28
d.line([(TX,TY),(TX+1160,TY)],fill=(70,70,82)); TY+=6
RH=40
order=sorted(range(25),key=lambda i:(SPELLS[i]['runes'][0][1],len(SPELLS[i]['runes']),SPELLS[i]['runes'][-1][1]))
for n,i in enumerate(order):
    s=SPELLS[i]; y=TY+n*RH
    if n%2: d.rectangle([TX-8,y-4,TX+1160,y+RH-8],fill=(26,26,32))
    xx=TX
    for c in s['chars']:
        g=rune_img(c,5,CYAN); im.paste(g,(xx,y+2),g); xx+=32
    d.text((TX+150,y+4),s['name'],fill=FG,font=f_b)
    d.text((TX+150,y+20),s['text'],fill=(150,152,164),font=f_xs)
    d.text((TX+360,y+8),s['skillname'],fill=BLUE,font=f_s)
    d.text((TX+470,y+8),s['kind'],fill=KCOL[s['kind']],font=f_s)
    d.text((TX+580,y+8),s['target'],fill=KCOL[s['kind']],font=f_s)
    d.text((TX+830,y+8),"%d/%d"%(s['base']+1,s['base']+6),fill=FG,font=f_m2)
    d.text((TX+900,y+8),"%d/%d"%(s['mana'][0],s['mana'][5]),fill=GOLD,font=f_m2)
    d.text((TX+1030,y+8),"%d"%s['dur'],fill=DIM,font=f_m2)
TY+=25*RH+16
TY=box(TX,TY,1160,None,FG,[
 ("typedef struct {                                    Rows sorted by first rune. 'lvl' is the skill level the",BLUE,f_m2),
 ("        long Symbols;   /* MS byte: power rune */    champion needs: BaseRequiredSkillLevel + the power rune's",BLUE,f_m2),
 ("        unsigned char BaseRequiredSkillLevel;        ordinal 1..6. 'freeze' is how many ticks the action icon",BLUE,f_m2),
 ("        unsigned char SkillIndex;                    is greyed out afterwards.",BLUE,f_m2),
 ("        unsigned int  Attributes; /* 15-10 Duration, 9-4 Type, 3-0 Kind */",BLUE,f_m2),
 ("} SPELL;",BLUE,f_m2)])


# ---------------------------------------------------------------- D: the bottom band
BY=max(Y,TY)+40
C1,C2,C3=40,1160,2280; CWID=1040
y1=BY
d.text((C1,y1),"What a spell costs",fill=ACC,font=f_sh); y1+=32
y1=box(C1,y1,CWID,None,FG,[
 ("F399_xxxx_MENUS_AddChampionSymbol - charged the moment a rune is clicked, never at cast time:",FG,f_s),
 ("cost = G485_SymbolBaseManaCost[step][index];",BLUE,f_m2),
 ("if (step) cost = (cost * G486_SymbolManaCostMultiplier[Symbols[0] - 96]) >> 3;",BLUE,f_m2),
 ("if (cost <= champion->CurrentMana) { champion->CurrentMana -= cost; ...append the rune... }",BLUE,f_m2),
 ("",FG,f_s),
 ("G485  power       1  2  3  4  5  6       G486 multiplier   8 12 16 20 24 28",GOLD,f_m),
 ("      elemental   2  3  4  5  6  7            i.e. x1.0 x1.5 x2.0 x2.5 x3.0 x3.5",GOLD,f_m),
 ("      form        4  5  6  7  7  9",GOLD,f_m),
 ("      alignment   2  2  3  4  6  7",GOLD,f_m),
 ("",FG,f_s),
 ("The power rune itself is charged at face value; every rune after it is scaled by that power rune. MON",FG,f_s),
 ("multiplies the rest of the spell by 3.5 and adds 5 to the required skill level over LO. The two form runes",FG,f_s),
 ("at index 3 and 4 cost the same 7 mana, the only flat spot in the whole table.",FG,f_s),
 ("Cheapest spell in the game: LO YA, 3 mana, a stamina potion. Dearest: LO DES IR SAR and LO ZO BRO RA at 21,",GOLD,f_s),
 ("or 75 apiece if you lead with MON - more mana than any champion in the Hall of Champions starts with.",GOLD,f_s)])
y1+=20
y1=box(C1,y1,CWID,"Whether it works - F412_xxxx_MENUS_GetChampionSpellCastResult",ACC,[
 ("powerOrdinal   = Symbols[0] - '_'                         /* 1..6 */",BLUE,f_m2),
 ("required       = spell->BaseRequiredSkillLevel + powerOrdinal",BLUE,f_m2),
 ("experience     = random(8) + (required << 4) + (((powerOrdinal-1) * base) << 3) + required*required",BLUE,f_m2),
 ("for each missing skill level:",BLUE,f_m2),
 ("        if (random(128) > min(wisdom + 15, 115)) -> fail, gain experience >> (required - level)",BLUE,f_m2),
 ("",FG,f_s),
 ("Casting over your level is a per-level coin flip weighted by wisdom, and a wisdom of 100 or more caps the",FG,f_s),
 ("odds at 115/128 per level. Failure still pays experience - shifted right once per missing level - so",FG,f_s),
 ("grinding a spell you cannot yet cast is exactly how you learn it. Success pays the full amount and freezes",FG,f_s),
 ("the action icon for the spell's Duration.",FG,f_s),
 ("A meaningless rune sequence prints ' MUMBLES A MEANINGLESS SPELL.' and costs the full mana anyway; a potion",GOLD,f_s),
 ("spell with no empty flask in hand returns C3_SPELL_CAST_FAILURE_NEEDS_FLASK, which is the one failure that",GOLD,f_s),
 ("leaves the runes on screen so you can put a flask in hand and press CAST again.",GOLD,f_s)])

y1+=20
y1=box(C1,y1,CWID,"How the spell area gets on screen",ACC,[
 ("F394_ozzz_MENUS_SetMagicCasterAndDrawSpellArea blits C009_GRAPHIC_MENU_SPELL_AREA_BACKGROUND into",FG,f_s),
 ("G000_s_Graphic562_Box_SpellArea, x 224-319 y 42-74, then paints the control strip black and highlights the",FG,f_s),
 ("caster's name. The two rune rows are not part of that background: F396 loads C011_GRAPHIC_MENU_SPELL_AREA_LINES",FG,f_s),
 ("- three 96 x 12 strips - and F392 copies strip 1 or strip 2 into a scratch bitmap, prints the runes into it",FG,f_s),
 ("with F040_aacZ_TEXT_Print, and F394 copies rows 1 to 11 of the result to the screen a line at a time.",FG,f_s),
 ("Strip 0 of graphic 11 is never drawn at all, and neither is the first row of the other two.",GOLD,f_s),
 ("The available runes sit 14 pixels apart from x 239, the champion's own runes 9 apart from x 241.",FG,f_s),
 ("The background's top line - a pair of scroll arrows from an earlier design of the game, still visible on the",GOLD,f_s),
 ("photographs on the back of the early Atari ST box - is overwritten by the control strip every single time.",GOLD,f_s),
 ("Press Escape fast enough while unfreezing and you can see them flash.",GOLD,f_s)])

y2=BY
d.text((C2,y2),"The nine OTHER spells and what they actually do",fill=ACC,font=f_sh); y2+=32
y2=box(C2,y2,CWID,None,FG,[
 ("p = (powerOrdinal + 1) * 4, so 8 at LO and 28 at MON.",GOLD,f_s),
 ("",FG,f_s),
 ("LIGHT         OH IR RA    party light += LightPowerToLightAmount[p/2 - 1], 10000 + ((p-8) << 9) ticks",FG,f_m2),
 ("MAGIC TORCH   FUL         party light += LightPowerToLightAmount[p/4 + 1],  2000 + ((p-3) << 7) ticks",FG,f_m2),
 ("DARKNESS      DES IR SAR  party light -= LightPowerToLightAmount[p/4], fixed 98 ticks",FG,f_m2),
 ("THIEVES EYE   OH EW RA    p >>= 1 first, then (p*p) ticks",FG,f_m2),
 ("PARTY SHIELD  YA IR       Party.ShieldDefense += p, quartered if it is already over 50, (p*p) ticks",FG,f_m2),
 ("FOOTPRINTS    YA BRO ROS  shows the party's own scent trail, (p*p) ticks; below PAL only the newest scent",FG,f_m2),
 ("INVISIBILITY  OH EW SAR   p ticks - the case jumps past the squaring the other four go through",RED,f_m2),
 ("FIRE SHIELD   FUL BRO NETA  F403 with (p*p) + 100",FG,f_m2),
 ("ZOKATHRA      ZO KATH RA  makes a JUNK thing of type 51 in the ready hand, else the action hand, else",FG,f_m2),
 ("                          drops it on the floor through F267_GetMoveResult",FG,f_m2),
 ("",FG,f_s),
 ("Invisibility is the outlier: PARTY SHIELD, THIEVES EYE and FOOTPRINTS all reach the shared",FG,f_s),
 ("Ticks = SpellPower * SpellPower line, but the invisibility case jumps straight to the event-scheduling",FG,f_s),
 ("label below it, so its duration is the raw spell power - 8 ticks at LO, 28 at MON, against 64 and 784 for",FG,f_s),
 ("the others. The reconstruction does not mark it as a bug, but nothing else in the switch behaves that way.",FG,f_s)])
y2+=20
y2=box(C2,y2,CWID,"The six projectile spells",ACC,[
 ("F327_kzzz_CHAMPION_IsProjectileSpellCast(champion, SPELL_TYPE + C0xFF80_THING_FIRST_EXPLOSION,",BLUE,f_m2),
 ("        bounded(21, (powerOrdinal + 2) * (4 + (skillLevel << 1)), 255), 0);",BLUE,f_m2),
 ("",FG,f_s),
 ("The spell type IS the explosion index, so the six spells are simply explosions 0, 2, 3, 4, 6 and 7 fired",FG,f_s),
 ("down the corridor. Explosion 1, SLIME, has no spell - it belongs to the Swamp Slime's attack; so do SMOKE,",FG,f_s),
 ("FLUXCAGE and the two REBIRTH steps, which is why Fluxcage is a Chaos Strikes Back spell and not a DM one.",FG,f_s),
 ("ZO gets its skill level doubled before the energy is computed, so doors fly open far harder than a fireball",GOLD,f_s),
 ("of the same rank. The required mana is passed as 0 - projectile spells were already paid for rune by rune.",FG,f_s)])

y3=BY
d.text((C3,y3),"Potions: ten of the fifteen",fill=ACC,font=f_sh); y3+=32
MADE={s['type'] for s in SPELLS if s['kind']=='potion'}
lines=[]
for t in range(15):
    sp=[s for s in SPELLS if s['kind']=='potion' and s['type']==t]
    if sp:
        lines.append(("  %-12s %-14s %s"%(POTION[t],sp[0]['text'],sp[0]['effect']),GREEN,f_m2))
    else:
        lines.append(("  %-12s %-14s found in the dungeon only - no spell makes one"%(POTION[t],"-"),RED,f_m2))
y3=box(C3,y3,CWID,None,FG,lines+[
 ("",FG,f_s),
 ("A potion spell needs an EMPTY FLASK in a hand; F411 checks the action hand first, then the ready hand.",FG,f_s),
 ("The flask is not consumed - its Type is overwritten and Power is set to random(16) + powerOrdinal * 40,",FG,f_s),
 ("so a MON potion is worth 240-255 power and a LO one 40-55. Drinking it turns the flask back into an",FG,f_s),
 ("EMPTY FLASK, which can be filled again.",FG,f_s),
 ("The VEN POTION has no effect at all when drunk - there is no case for it in F349_dzzz_INVENTORY_ProcessCommand70_ClickOnMouth. It exists to be thrown:",GOLD,f_s),
 ("PROJEXPL turns a thrown VEN POTION into a POISON CLOUD, the same explosion the OH VEN spell fires.",GOLD,f_s)])
y3+=20
y3=box(C3,y3,CWID,"Which skills the spells train",ACC,[
 ("PRIEST   12 spells    Heal 7, Defend 4, and the base Priest skill once (ZO BRO RA)",BLUE,f_s),
 ("WIZARD   13 spells    Air 4, Earth 3, Water 3, Fire 2, and the base Wizard skill once (ZO KATH RA)",VIOLET,f_s),
 ("",FG,f_s),
 ("IDENTIFY and INFLUENCE, the other two hidden Priest skills, are trained by no spell whatsoever - they come",GOLD,f_s),
 ("only from looking at objects and from the fighter/ninja actions. FIGHTER and NINJA never appear either.",GOLD,f_s),
 ("The two spells that name a base skill instead of a hidden one are the cheapest to qualify for: ZO KATH RA",FG,f_s),
 ("has BaseRequiredSkillLevel 0, so LO ZO KATH RA needs only Wizard 1 - anyone at all can conjure a Zokathra",FG,f_s),
 ("gem, if they can find 20 mana.",FG,f_s)])
y3+=20
y3=box(C3,y3,CWID,"Odd corners",ACC,[
 ("GOR, form rune 6, appears in no spell in Dungeon Master. Every other rune is used at least once; BRO is in",GOLD,f_s),
 ("nine spells, more than any other.",GOLD,f_s),
 ("All 25 records have 0 in the top byte of Symbols, so no spell is tied to a particular power rune. F409 still",FG,f_s),
 ("carries the branch that would compare the power rune too - the comment calls it 'never used with actual",FG,f_s),
 ("spells'.",FG,f_s),
 ("F409 returns NULL if Symbols[1] is empty, so a lone power rune can never be a spell no matter what.",FG,f_s),
 ("SymbolStep is advanced with M17_NEXT, which wraps 3 back to 0. A fifth click therefore overwrites the power",FG,f_s),
 ("rune of a four-rune spell in place, at power-rune prices, while the other three runes stay put.",FG,f_s),
 ("Four spells are a single rune plus the power rune: FUL, ZO, YA and VI. Thirteen use the full three.",FG,f_s),
 ("The longest action freeze is ZO BRO RA at 63 ticks - brewing mana costs you more time than anything else",FG,f_s),
 ("in the game. The shortest is DES IR SAR at 12.",FG,f_s)])

im.save("spells.png"); print("ok",im.size,"cols",y1,y2,y3)
