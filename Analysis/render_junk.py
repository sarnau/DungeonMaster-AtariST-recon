import sys, os, struct, collections
exec(open("junk_data.py").read())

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
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200); GREY=(120,122,132)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True)

FAM={}
for t in range(9,25): FAM[t]='key'
for t in range(29,37): FAM[t]='food'
for t in (2,3,37,38,39,40,41,48): FAM[t]='worn'
for t in (6,7,8): FAM[t]='coin'
for t in (26,27,28): FAM[t]='gem'
for t in (4,5,25,51,52): FAM[t]='remains'
for t in range(53): FAM.setdefault(t,'tool')
FAMCOL={'key':GOLD,'food':GREEN,'worn':VIOLET,'coin':CYAN,'gem':PINK,'remains':GREY,'tool':BLUE}
FAMORD=['tool','worn','key','coin','gem','food','remains']
EFF={
 0:"the icon rotates with the party's direction",
 1:"3 charges of 800 water; refilled at a fountain",
 2:"on the neck: anti-magic +15",
 3:"on the neck: +12 magical light",
 5:"a dead champion - ChargeCount is the champion index",
 25:"created by F167 when a Rock pile is killed",
 37:"on the neck: Heal skill +1",
 38:"on the neck: Defend skill +1, and faster healing",
 39:"on the neck: Influence skill +1, and mana +3",
 41:"on the neck: Wizard skill +1",
 42:"action FREEZE LIFE, one charge",
 43:"action FREEZE LIFE, one charge",
 45:"action CLIMB DOWN",
 46:"Luck +10 - BUG0_37, even inside a chest",
 51:"conjured by ZO KATH RA; AllowedSlots is 0",
}
for t in range(29,37): EFF[t]="food: %d"%FOOD[t-29]
for t in (6,7,8): EFF[t]="opens sensors by object type"
SENSED={125,126,127,129,131,134,176,177,178,179,180,181,183,184,185,186,188,189,190,191,197}
def sensed(t): return OINFO[127+t]['type'] in SENSED
SLOTN=[(0x0001,'mouth'),(0x0002,'head'),(0x0004,'neck'),(0x0008,'torso'),(0x0010,'legs'),
       (0x0020,'feet'),(0x0040,'quiver'),(0x0080,'quiver small'),(0x0100,'pouch'),
       (0x0200,'hands'),(0x0400,'chest')]
def slots2(v): return ", ".join(n for m,n in SLOTN if v&m) or "-"

IMW,IMH=3400,2300
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the junk",fill=FG,font=f_t)
d.text((40,72),"Fifty-three odds and ends in one four-byte structure - keys, food, jewellery, coins, a compass, a rope, and half a dozen things that do nothing at all.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

X=40; Y=118
d.text((X,Y),"All fifty-three - JUNK weights are G241_ac_Graphic559_JunkInfo[53] at offset 1394 of graphic 559",fill=ACC,font=f_sh); Y+=34
for x,t in ((40,"name"),(216,"family"),(300,"wt"),(346,"fits in"),(556,"in dungeon"),(700,"what it does")):
    d.text((X+x,Y),t,fill=DIM,font=f_xs)
Y+=18; d.line([(X,Y),(X+1490,Y)],fill=(70,70,82)); Y+=6
RH=30
order=sorted(range(53),key=lambda t:(FAMORD.index(FAM[t]),t))
for n,t in enumerate(order):
    y=Y+n*RH; oi=OINFO[127+t]; cnt=JCNT.get(t,0)
    if n%2: d.rectangle([X-8,y-3,X+1490,y+RH-6],fill=(26,26,32))
    im.paste(icon_img(oi['type'],2,(26,26,32) if n%2 else BG),(X,y))
    col=FG if cnt else RED
    d.text((X+40,y+1),jname(t),fill=col,font=f_b)
    d.text((X+40,y+16),"type %d   icon %d   aspect %d"%(t,oi['type'],oi['aspect']),fill=(105,107,117),font=f_xs)
    d.text((X+216,y+6),FAM[t],fill=FAMCOL[FAM[t]],font=f_s)
    d.text((X+300,y+7),"%d"%JW[t],fill=FG,font=f_m2)
    d.text((X+346,y+7),slots2(oi['slots']),fill=(150,152,164),font=f_xs)
    tot=JTOTAL.get(t,0)
    lab=("%d"%cnt) if cnt else ("%d free"%tot if tot else ("made at runtime" if t in (5,51) else "never exists"))
    d.text((X+556,y+7),lab,fill=FG if cnt else (GOLD if tot else (BLUE if t in (5,51) else RED)),font=f_m2)
    e=EFF.get(t)
    if e: d.text((X+700,y+7),e,fill=VIOLET if t in (2,3,37,38,39,41,46) else FG,font=f_s)
    elif sensed(t): d.text((X+700,y+7),"opens sensors keyed to its object type",fill=GOLD,font=f_s)
    else: d.text((X+700,y+7),"nothing at all - no code, no sensor",fill=RED,font=f_s)
Y+=53*RH+12

# ---------------------------------------------------------------- right column
RX=1580; RW=1780
y1=118
d.text((RX,y1),"The structure",fill=ACC,font=f_sh); y1+=32
y1=box(RX,y1,RW,None,FG,[
 ("typedef struct {                        char G241_ac_Graphic559_JunkInfo[53];   /* just the weights */",BLUE,f_m),
 ("        THING Next;                     int  G242_ai_Graphic559_FoodAmounts[8];",BLUE,f_m),
 ("        unsigned int Type         :7;",BLUE,f_m),
 ("        unsigned int DoNotDiscard :1;   There is no JUNK_INFO structure at all. A junk object has a weight",BLUE,f_m),
 ("        unsigned int Cursed       :1;   and nothing else; everything it does is a hard-coded comparison",BLUE,f_m),
 ("        unsigned int Unreferenced :5;   against its ICON index somewhere in the engine.",BLUE,f_m),
 ("        unsigned int ChargeCount  :2;",BLUE,f_m),
 ("} JUNK;                /* 4 bytes */",BLUE,f_m),
 ("",FG,f_s),
 ("ChargeCount is only two bits, and it means three things: 0 to 3 sips of water in a WATERSKIN, a flag that a",FG,f_s),
 ("JEWEL SYMAL or ILLUMULET is equipped on the neck, and - in the one case where two bits are not enough - the",GOLD,f_s),
 ("index of the dead champion whose BONES these are.",GOLD,f_s),
 ("None of the 278 junk objects in the dungeon is Cursed, and all 278 have DoNotDiscard set.",FG,f_s)])
y1+=18
y1=box(RX,y1,RW,"Food - eight items, one array",ACC,[
 ("if (iconIndex >= C168_ICON_JUNK_APPLE && iconIndex < C176_ICON_JUNK_IRON_KEY)",BLUE,f_m2),
 ("        champion->Food = min(champion->Food + G242_FoodAmounts[iconIndex - 168], 2048);",BLUE,f_m2),
 ("",FG,f_s)]+[
 ("  %-16s %5d food   %4.1f kg   %5.0f food per kg%s"%(jname(29+i),FOOD[i],JW[29+i]/10,FOOD[i]/(JW[29+i]/10),
   "   <- the best" if i==7 else ("   <- the worst" if i==5 else "")),
  GOLD if i in (5,7) else FG,f_m) for i in range(8)]+[
 ("",FG,f_s),
 ("The food range is exactly the eight icons between APPLE and IRON KEY, so the boundary between 'food' and",FG,f_s),
 ("'key' in this system is nothing but the order of the icon sheet. A DRAGON STEAK is worth four WORM ROUNDs",FG,f_s),
 ("and weighs half as much; a champion's Food caps at 2048 either way.",FG,f_s),
 ("SCREAMER SLICE and WORM ROUND are the only two foods that cannot go in a pouch - they are backpack only.",FG,f_s)])
y1+=18
y1=box(RX,y1,RW,"The seven things worn on the neck",ACC,[
 ("%-16s %s"%("JEWEL SYMAL","anti-magic +15, through F299"),VIOLET,f_m),
 ("%-16s %s"%("ILLUMULET","+12 magical light while worn"),VIOLET,f_m),
 ("%-16s %s"%("GEM OF AGES","Heal skill +1 - not cumulative with SCEPTRE OF LYF"),VIOLET,f_m),
 ("%-16s %s"%("EKKHARD CROSS","Defend skill +1, and +50%+1 health regeneration"),VIOLET,f_m),
 ("%-16s %s"%("MOONSTONE","Influence skill +1, and mana +3"),VIOLET,f_m),
 ("%-16s %s"%("PENDANT FERAL","Wizard skill +1"),VIOLET,f_m),
 ("%-16s %s"%("THE HELLION","nothing whatsoever"),RED,f_m),
 ("%-16s %s"%("CHOKER","nothing whatsoever"),RED,f_m),
 ("",FG,f_s),
 ("JEWEL SYMAL and ILLUMULET are the only two junk objects with an equipped/unequipped pair of icons, and the",FG,f_s),
 ("only two whose ChargeCount is set and cleared as they go on and off the neck. The four skill amulets are",FG,f_s),
 ("checked inside F303_AA09_CHAMPION_GetSkillLevel itself, so their +1 is applied to the level, not to any",FG,f_s),
 ("experience total, and it disappears the moment the amulet comes off.",FG,f_s),
 ("THE HELLION and CHOKER share the neck slot and the look of the others and do nothing at all - two of the",GOLD,f_s),
 ("six inert objects that actually exist in the dungeon.",GOLD,f_s)])
y1+=18
y1=box(RX,y1,RW,"Bones, and the VI ALTAR",ACC,[
 ("When a champion dies F317 drops everything they carried and then asks for a JUNK thing with bit 15 set:",FG,f_s),
 ("thing = F166_szzz_DUNGEON_GetUnusedThing(MASK0x8000_CHAMPION_BONES | C10_THING_TYPE_JUNK);",BLUE,f_m2),
 ("junk->Type = C05_JUNK_BONES;  junk->DoNotDiscard = TRUE;  junk->ChargeCount = championIndex;",BLUE,f_m2),
 ("",FG,f_s),
 ("F166 normally scans only ThingCount - 3 records, keeping the last three JUNK slots in reserve so that a",FG,f_s),
 ("dying champion can always be given bones. That bit 15 is the only thing that unlocks them.",FG,f_s),
 ("BUG0_10  the bit is never cleared before ThingCount[thingType] is indexed - an out-of-bounds array read",GOLD,f_s),
 ("that is harmless only because the Megamax compiler truncates the index to 16 bits.",GOLD,f_s),
 ("Dropping the bones into an alcove while facing a VI ALTAR schedules C13_EVENT_VI_ALTAR_REBIRTH with the",FG,f_s),
 ("champion index in the event's Priority field. That is the whole resurrection mechanism, and it works",FG,f_s),
 ("because ChargeCount survived in the bones object all along.",FG,f_s),
 ("There are two BONES types: type 5, icon 147, which is the champion's, and type 52, icon 198, which is",GOLD,f_s),
 ("scenery. Neither exists in DUNGEON.DAT - type 5 is only ever created at runtime and type 52 never at all.",GOLD,f_s)])
y1+=18
y1=box(RX,y1,RW,"What a key really is",ACC,[
 ("Sixteen key types, and not one line of code anywhere knows what a key is. A lock is a wall SENSOR of type 4,",FG,f_s),
 ("'click with specific object', whose Data field holds an object type - and F275 simply compares:",FG,f_s),
 ("if (F032_aaaY_OBJECT_GetType(leaderHandObject) != sensorData) goto ProceedToNextThing;",BLUE,f_m2),
 ("",FG,f_s),
 ("So a key is only a key because some sensor was authored to want it, and the same machinery makes a COPPER",FG,f_s),
 ("COIN, a BLUE GEM or a MIRROR OF DAWN into a key on the levels where that was wanted. Coins open ten, two and",FG,f_s),
 ("four locks respectively - more than most actual keys.",GOLD,f_s),
 ("GOLD KEY is the busiest with fifteen sensors, then COPPER COIN with ten, SOLID KEY with nine and IRON KEY",FG,f_s),
 ("with eight. ONYX KEY and SAPPHIRE KEY are wanted by nothing and exist nowhere: two of the four key types",RED,f_s),
 ("that were drawn, named, given a weight and then never used.",RED,f_s)])

# ---------------------------------------------------------------- bottom
BY=max(Y,y1)+40
d.text((X,BY),"Where it all is",fill=ACC,font=f_sh)
by=collections.defaultdict(list)
for j in JNK: by[j['level']].append(j)
crows=[]
for lv in range(14):
    ws=by[lv]; c=collections.Counter(jname(w['type']) for w in ws)
    items=["%s%s"%(k,"" if v==1 else " x%d"%v) for k,v in sorted(c.items())]
    pref="level %-2d %3d   "%(lv,len(ws)); cur=""
    for it in items:
        t2=(cur+", "+it) if cur else it
        if d.textlength(pref+t2,font=f_m2)<=1450 or not cur: cur=t2
        else: crows.append((pref+cur,FG,f_m2)); pref=" "*14; cur=it
    crows.append((pref+cur,FG,f_m2))
e1=box(X,BY+32,1490,None,FG,crows+[
 ("",FG,f_s),
 ("Level 13, where Lord Chaos waits, holds seven ASHES, five BOULDERs, eight COPPER COINs and a SQUARE KEY -",FG,f_s),
 ("and nothing to eat. Level 12 holds exactly one junk object in the whole level: THE HELLION.",FG,f_s)])

d.text((RX,BY),"Odd corners",fill=ACC,font=f_sh)
e2=box(RX,BY+32,RW,None,FG,[
 ("280 JUNK records and 278 placed. Both spares are LOCK PICKS, both marked free with Next = C0xFFFF_THING_NONE,",GOLD,f_s),
 ("and neither is anywhere in the dungeon. That is the fingerprint of a version change: version 1.1 took the",GOLD,f_s),
 ("LOCK PICKS out of ALEX ANDER's starting kit on level 0 and out of the alcove on level 6, and the two records",GOLD,f_s),
 ("were left behind with their type intact. LOCK PICKS exist in Dungeon Master only as two ghosts in the free",GOLD,f_s),
 ("list - and they never did anything even when they were placed.",GOLD,f_s),
 ("",FG,f_s),
 ("Six junk types exist in the dungeon and do nothing at all - no engine code reads them and no sensor wants",RED,f_s),
 ("them: ASHES (8 of them), CORBAMITE (2), CHOKER (2), MAGNIFIER (2), ORANGE GEM (1) and THE HELLION (1).",RED,f_s),
 ("Four more do nothing and do not exist: ONYX KEY, SAPPHIRE KEY, WORM ROUND and the scenery BONES.",RED,f_s),
 ("",FG,f_s),
 ("BOULDER is the heaviest junk at 8.1 kg and the only one whose AllowedSlots is MASK0x0200_HANDS - a bit no",FG,f_s),
 ("slot mask ever tests. CORBAMITE and ZOKATHRA SPELL weigh nothing at all, and ZOKATHRA SPELL is the only",FG,f_s),
 ("object in the game with AllowedSlots 0: hands and backpack only, because those two accept anything.",FG,f_s),
 ("",FG,f_s),
 ("The COMPASS is the only object in the game whose icon depends on the world rather than on itself: F033 adds",FG,f_s),
 ("G308_i_PartyDirection to the icon index, so icons 0 to 3 are one object seen four ways.",FG,f_s),
 ("",FG,f_s),
 ("MAGICAL BOX is two types, blue and green, with different weights (0.6 and 0.9 kg) and different floor",FG,f_s),
 ("bitmaps, sharing action set 38 - a single FREEZE LIFE with one charge. Nineteen of them are in the dungeon,",FG,f_s),
 ("more than any other magical object.",FG,f_s)])

im.save("junk.png"); print("ok",im.size,"table",Y,"right",y1,"bottom",max(e1,e2))
