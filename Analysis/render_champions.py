import sys, os, struct, json, collections
exec(open("exchanger_base.py").read())
import dmthings as T, dmtext

# ---------------------------------------------------------------- data
C=json.load(open('champ_data.json'))
CH=[C[str(i)] for i in range(24)]
HID=['swing','thrust','club','parry','steal','fight','throw','shoot',
     'identify','heal','influence','defend','fire','air','earth','water']
CLS=['FIGHTER','NINJA','PRIEST','WIZARD']
STN=['LUK','STR','DEX','WIS','VIT','A-M','A-F']
SKN=["NEOPHYTE","NOVICE","APPRENTICE","JOURNEYMAN","CRAFTSMAN","ARTISAN","ADEPT","EXPERT",
     "LO MASTER","UM MASTER","ON MASTER","EE MASTER","PAL MASTER","MON MASTER","ARCHMASTER"]
def lvl(e):
    l=1
    while e>=500: e>>=1; l+=1
    return l
for c in CH:
    sk=c['Skills']
    c['base']=[sum(125<<v if v else 0 for v in sk[4*i:4*i+4]) for i in range(4)]
    c['cl']=[lvl(b) for b in c['base']]
    c['hl']=[lvl((c['base'][i//4]+(125<<sk[i] if sk[i] else 0))>>1) for i in range(16)]

w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
mi0=[m for m in w0.maps_info() if m['level']==0][0]
MW,MH=mi0['w'],mi0['h']
sqgrid={(x,y):w0.d[mi0['start']+x*mi0['h']+y] for x in range(MW) for y in range(MH)}
party=struct.unpack_from('>H',w0.d,8)[0]
PX,PY,PD=party&0x1F,(party>>5)&0x1F,(party>>10)&3

# ---------------------------------------------------------------- pixels
P26=grid(26)
def portrait(p,scale=3,bg=None):
    sx=(p&7)<<5; sy=(p>>3)*29
    im2=Image.new('RGB',(32,29))
    im2.putdata([(bg if bg is not None and P26[sy+r][sx+c]==1 else PAL[P26[sy+r][sx+c]])
                 for r in range(29) for c in range(32)])
    return im2.resize((32*scale,29*scale),Image.NEAREST)
def mirror_vp(p=None):
    vp=corridor(43)
    if p is not None:
        sx=(p&7)<<5; sy=(p>>3)*29
        for r in range(29):
            for c in range(32):
                v=P26[sy+r][sx+c]
                if v!=1: vp[35+r][96+c]=v
    return vp
ICONF=(0,32,64,96,128,160,192)
def icon(idx,scale=2,bg=(46,46,56)):
    k=0
    while k<7 and ICONF[k]<=idx: k+=1
    k-=1
    gg=g(42+k); li=idx-ICONF[k]; sx=(li&15)<<4; sy=li&0x0FF0
    im2=Image.new('RGB',(16,16))
    im2.putdata([bg if gg[sy+r][sx+c]==0 else PAL[gg[sy+r][sx+c]] for r in range(16) for c in range(16)])
    return im2.resize((16*scale,16*scale),Image.NEAREST)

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
CLC=[RED,GREEN,BLUE,VIOLET]
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_n=F(22,True); f_m2=F(12,mono=True)

IMW,IMH=3400,2670
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the twenty-four champions",fill=FG,font=f_t)
d.text((40,72),"Every champion in the game is one 32x29 portrait in graphic 26, one wall sensor of type 127, and one invisible TEXT thing whose 55-to-70 letters encode a whole character sheet.",fill=DIM,font=f_s)

def wrap(txt,f,maxw,n=2):
    words=txt.split(', '); out=[]; cur=''
    for w_ in words:
        t=(cur+', '+w_) if cur else w_
        if d.textlength(t,font=f)<=maxw or not cur: cur=t
        else: out.append(cur); cur=w_
    out.append(cur)
    return out[:n]
def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- the 24 cards
X0,Y0=40,118
d.text((X0,Y0),"All twenty-four, exactly as graphic 26 holds them - portrait index order, which is also the order the sensors carry",fill=ACC,font=f_sh)
Y0+=34
CW,CH_=553,268
for i,c in enumerate(CH):
    gx=X0+(i%6)*CW; gy=Y0+(i//6)*CH_
    w=CW-16; h=CH_-14
    d.rounded_rectangle([gx,gy,gx+w,gy+h],8,fill=CARD,outline=BOXED,width=1)
    im.paste(portrait(i,3),(gx+12,gy+12))
    tx=gx+120
    d.text((tx,gy+10),c['Name'],fill=FG,font=f_n)
    d.text((tx,gy+36),c['Title'] or "(no title)",fill=DIM if c['Title'] else (96,96,106),font=f_s)
    d.text((tx,gy+55),"portrait %d   %s   mirror (%d,%d) cell %d"%(i,'male' if c['Male'] else 'female',c['mx'],c['my'],c['cell']),fill=(112,114,124),font=f_xs)
    xx=tx
    for lab,val,col in (("HEALTH",c['Health'],RED),("STAMINA",c['Stamina'],GREEN),("MANA",c['Mana'],BLUE)):
        d.text((xx,gy+72),lab,fill=(112,114,124),font=f_xs)
        d.text((xx,gy+84),str(val),fill=col,font=f_b); xx+=78
    # statistics
    yy=gy+110
    d.text((gx+12,yy),"  ".join("%s %2d"%(STN[k],c['Stats'][k]) for k in range(4)),fill=FG,font=f_m)
    d.text((gx+12,yy+17),"  ".join("%s %2d"%(STN[k],c['Stats'][k]) for k in range(4,7)),fill=FG,font=f_m)
    # class levels
    xx=gx+12; yy=gy+150
    for k in range(4):
        s="%s %d"%(CLS[k],c['cl'][k])
        d.text((xx,yy),s,fill=CLC[k] if c['cl'][k]>1 else (86,86,96),font=f_b)
        xx+=d.textlength(s,font=f_b)+14
    tr=[("%s %d"%(HID[k],c['Skills'][k])) for k in range(16) if c['Skills'][k]]
    for j,ln in enumerate(wrap(("trained: "+", ".join(tr)) if tr else "trained: nothing",f_xs,w-24,2)):
        d.text((gx+12,yy+19+13*j),ln,fill=(150,152,164),font=f_xs)
    # kit
    yy=gy+206
    kit=c['kit']
    if kit:
        xx=gx+12
        for (cell,kind,nm,ic) in kit[:8]:
            im.paste(icon(ic,2,CARD),(xx,yy)); xx+=36
        seen=[]
        for _,_,nm,_ in kit:
            if seen and seen[-1][0]==nm: seen[-1][1]+=1
            elif nm in [q[0] for q in seen]:
                for q in seen:
                    if q[0]==nm: q[1]+=1
            else: seen.append([nm,1])
        names=", ".join(n2 if k2==1 else "%s x%d"%(n2,k2) for n2,k2 in seen)
        for j,ln in enumerate(wrap(names,f_xs,w-24,2)):
            d.text((gx+12,yy+34+13*j),ln,fill=(168,170,182),font=f_xs)
    else:
        d.text((gx+12,yy+8),"starts with nothing at all",fill=(255,130,120),font=f_b)
Y=Y0+4*CH_+16

# ---------------------------------------------------------------- bottom, column 1
CX1,CX2,CX3=40,1180,2320
CWID=1060
y1=Y
d.text((CX1,y1),"What one mirror looks like",fill=ACC,font=f_sh); y1+=32
sc=2
im.paste(toimg(mirror_vp(),sc),(CX1,y1))
im.paste(toimg(mirror_vp(1),sc),(CX1+224*sc+20,y1))
d.rectangle([CX1,y1,CX1+224*sc-1,y1+136*sc-1],outline=BOXED)
d.rectangle([CX1+224*sc+20,y1,CX1+2*224*sc+19,y1+136*sc-1],outline=BOXED)
d.text((CX1,y1+136*sc+6),"wall ornament 43, the mirror - map 0 ordinal 10",fill=DIM,font=f_l)
d.text((CX1+224*sc+20,y1+136*sc+6),"the same wall with portrait 1 blitted into it",fill=DIM,font=f_l)
y1+=136*sc+30
y1=box(CX1,y1,CWID,"How the portrait gets onto the wall",ACC,[
 ("F172_awzz_DUNGEON_SetSquareAspect walks the thing list of the wall square. Every SENSOR contributes its",FG,f_s),
 ("OrnamentOrdinal to the square aspect, and when the sensor's type is 127 it also stores",FG,f_s),
 ("G289_i_DungeonView_ChampionPortraitOrdinal = M00_INDEX_TO_ORDINAL(M40_DATA(sensor)) - the champion index + 1.",BLUE,f_m2),
 ("F107 then draws the ornament, and only for the D1C front wall:",FG,f_s),
 ("if ((ViewWallIndex == C12_VIEW_WALL_D1C_FRONT) && G289_i_DungeonView_ChampionPortraitOrdinal--)",BLUE,f_m2),
 ("        F132_xzzz_VIDEO_Blit(GRAPHIC_CHAMPION_PORTRAITS, Viewport, &G109_s_Graphic558_Box_ChampionPortraitOnWall,",BLUE,f_m2),
 ("                             (Ordinal & 7) << 5, (Ordinal >> 3) * 29, 128, 112, C01_COLOR_DARK_GRAY);",BLUE,f_m2),
 ("G109 is the last BOX_BYTE in graphic 558, at offset 4700: X 96-127, Y 35-63 - a 32x29 hole in the wall. The sheet's",FG,f_s),
 ("grey background is colour 1, and colour 1 is the transparency colour here, so only the figure is painted.",FG,f_s),
 ("BUG0_05  the ordinal is set by the square aspect, which knows nothing about which side of the wall you are on, so",GOLD,f_s),
 ("a champion portrait is visible from all four sides and is drawn over any other ornament on that wall.",GOLD,f_s),
 ("BUG0_75  the ordinal is only cleared when a wall square is drawn. Walk where no wall is in view and the last",GOLD,f_s),
 ("portrait keeps being drawn on the next wall you see - and the post-decrement can run it negative.",GOLD,f_s)])
y1+=18
y1=box(CX1,y1,CWID,"Clicking the mirror - F280_agzz_CHAMPION_AddCandidateChampionToParty",ACC,[
 ("1   refuses unless the leader's hand is empty and the party has fewer than four champions",FG,f_s),
 ("2   clears the whole CHAMPION record, then blits the 32x29 portrait into Champion->Portrait (464 bytes, part",FG,f_s),
 ("     of the struct on the Atari ST; a pointer on most other platforms)",FG,f_s),
 ("3   Useless1 = 1 and Useless2 = 2 - two bytes nothing ever reads  (BUG0_00)",GOLD,f_s),
 ("4   picks the first free view cell starting at FRONT LEFT, Food and Water = 1500 + random(256)",FG,f_s),
 ("5   walks the party square's thing list to the first TEXT thing and decodes it with",FG,f_s),
 ("     F168_ajzz_DUNGEON_DecodeText(..., C2_TEXT_TYPE_SCROLL | MASK0x8000_DECODE_EVEN_IF_INVISIBLE)",BLUE,f_m2),
 ("6   parses the 78-byte buffer field by field (see the middle column) into the CHAMPION struct",FG,f_s),
 ("7   sets G299_ui_CandidateChampionOrdinal so the party is frozen until you press Resurrect, Reincarnate or Cancel",FG,f_s),
 ("8   walks the MIRROR square's thing list and equips everything on the cell facing the party, M18_OPPOSITE(direction):",FG,f_s),
 ("     armour into head/torso/legs/feet by AllowedSlots, weapons into the action hand, scrolls and potions into the two",FG,f_s),
 ("     pouches, containers and junk onto the neck if allowed - and anything left over into the backpack, in order.",FG,f_s),
 ("     The ready hand is never filled, so every champion arrives with one hand free. The objects stay linked to the",FG,f_s),
 ("     square as well, and are only unlinked by F282 - which is why Cancel puts everything back for nothing.",FG,f_s)])

# ---------------------------------------------------------------- column 2
y2=Y
d.text((CX2,y2),"The champion record - one TEXT thing, 55 to 70 characters",fill=ACC,font=f_sh); y2+=32
raw0=CH[0]['raw'].split('\n')
y2=box(CX2,y2,CWID,None,FG,[
 ("ELIJA               name       read until '\\n', copied into Name[8]",GREEN,f_m),
 ("LION OF YAITOPYA    title      read until the SECOND '\\n', into Title[20]",GREEN,f_m),
 ("                               (a champion with no title is just an empty line)",DIM,f_m),
 ("M                   gender     'M' sets MASK0x0010_MALE, anything else is female",GREEN,f_m),
 ("AADM ACEE AABG      vitals     health, stamina, mana - 4 nibbles each",GOLD,f_m),
 ("DC CK CI CK CE DF CI   stats   luck, strength, dexterity, wisdom, vitality,",CYAN,f_m),
 ("                               anti-magic, anti-fire - 2 nibbles each",CYAN,f_m),
 ("BBCAAAAACBECAAAA    skills     16 hidden skills, one character each",VIOLET,f_m),
 ("",FG,f_m),
 ("F279_xxxx_CHAMPION_GetDecodedValue reads n characters as base-16 digits, digit = c - 'A',",FG,f_s),
 ("so only 'A'..'P' ever appear.  AADM = 0,0,3,12 = 0x003C = 60 health.  DC = 3,2 = 0x32 = 50 luck.",FG,f_s),
 ("A skill character of 'A' (0) means no experience at all; anything else gives 125 << (c - 'A'),",FG,f_s),
 ("so the four values in the game's records, B..E, are worth 250, 500, 1000 and 2000 experience.",FG,f_s),
 ("A base skill's experience is simply the sum of its four hidden skills; the parser writes it in a",FG,f_s),
 ("second pass after the 16 characters are read.",FG,f_s)])
y2+=18
y2=box(CX2,y2,CWID,"Experience to skill level - F303_AA09_CHAMPION_GetSkillLevel",ACC,[
 ("level = 1; while (experience >= 500) { experience >>= 1; level++; }",BLUE,f_m2),
 ("For a hidden skill the base skill's experience is added first and the sum halved, so a hidden",FG,f_s),
 ("skill can never be far ahead of its class. Levels 10 to 15 print as six rune characters the",FG,f_s),
 ("font draws in place of ` a b c d e.",FG,f_s),
 ("",FG,f_s)]+[
 ("  %-2d %-12s from %6d exp        %-2d %-12s from %7d exp"%(2+k,SKN[k],500<<k,9+k,SKN[7+k],500<<(7+k)),
  (GOLD if k>=5 else FG),f_m) for k in range(6)]+[
 ("  %-2d %-12s from %6d exp"%(8,SKN[6],500<<6),FG,f_m),
 ("",FG,f_s),
 ("Nobody in the Hall starts above level 5.  The best single record value is 'E' = 2000 experience;",FG,f_s),
 ("Six of them reach level 5, CRAFTSMAN: HALK, STAMM and SONJA as FIGHTER, LEYLA as NINJA,",GOLD,f_s),
 ("MOPHUS as PRIEST, GOTHMOG as WIZARD - and those same six are the only pure specialists,",GOLD,f_s),
 ("with all three other classes flat at level 1.",GOLD,f_s)])
y2+=18
y2=box(CX2,y2,CWID,"Resurrect or Reincarnate - F282",ACC,[
 ("Both first empty the candidate's 30 slots onto the mirror square and disable the first sensor",FG,f_s),
 ("they find there, which is the type 127 sensor itself - that is why a mirror goes blank and can",FG,f_s),
 ("never be used twice.",FG,f_s),
 ("RESURRECT keeps everything the record said and the champion joins fully equipped.",GREEN,f_s),
 ("REINCARNATE calls F281 to let you type a new name and title, wipes all 20 SKILL records to zero,",VIOLET,f_s),
 ("then adds +1 to a random statistic twelve times. Health, stamina, mana and the statistics",VIOLET,f_s),
 ("themselves are untouched in Dungeon Master - the halving and the 1/8th penalty are a Chaos",VIOLET,f_s),
 ("Strikes Back change (CHANGE7_24_IMPROVEMENT).",VIOLET,f_s),
 ("CANCEL removes the candidate again, but the sensor has not been touched yet, so the mirror",FG,f_s),
 ("still works. BUG0_33: the acting champion's highlight is not cleared first.",GOLD,f_s)])

# ---------------------------------------------------------------- column 3
y3=Y
d.text((CX3,y3),"Where they hang - level 0, the Hall of Champions",fill=ACC,font=f_sh); y3+=32
CELL=34; ox,oy=CX3+26,y3
COL={0:(46,44,42),1:(176,170,158),2:(40,36,70),3:(110,140,215),4:(198,140,60),5:(140,90,200),6:(96,90,86),7:(220,60,60)}
MIR={(c['mx'],c['my']):i for i,c in enumerate(CH)}
TXT={(c['tx_sq'],c['ty_sq']) for c in CH}
for x in range(MW):
    for y in range(MH):
        sq=sqgrid[(x,y)]; e=(sq>>5)&7
        pxx,pyy=ox+x*CELL,oy+y*CELL
        d.rectangle([pxx,pyy,pxx+CELL-1,pyy+CELL-1],fill=COL[e])
        if (x,y) in MIR:
            d.rectangle([pxx+2,pyy+2,pxx+CELL-3,pyy+CELL-3],fill=(88,80,120),outline=(178,158,236),width=2)
            s=str(MIR[(x,y)]); tw=d.textlength(s,font=f_b)
            d.text((pxx+CELL/2-tw/2,pyy+CELL/2-8),s,fill=(242,238,252),font=f_b)
        elif (x,y) in TXT:
            d.ellipse([pxx+CELL//2-4,pyy+CELL//2-4,pxx+CELL//2+4,pyy+CELL//2+4],fill=(120,170,120))
        if (x,y)==(PX,PY):
            d.rectangle([pxx+5,pyy+5,pxx+CELL-6,pyy+CELL-6],outline=(90,200,255),width=3)
for x in range(MW): d.text((ox+x*CELL+11,oy+MH*CELL+4),str(x),fill=(105,107,117),font=f_l)
for y in range(MH): d.text((ox-20,oy+y*CELL+10),str(y),fill=(105,107,117),font=f_l)
y3=oy+MH*CELL+26
d.rectangle([CX3,y3,CX3+18,y3+18],fill=(88,80,120),outline=(178,158,236),width=2)
d.text((CX3+28,y3+2),"a mirror; the number is the champion index in the sensor's Data field",fill=DIM,font=f_l)
d.ellipse([CX3+5,y3+26,CX3+13,y3+34],fill=(120,170,120))
d.text((CX3+28,y3+24),"the invisible TEXT thing holding that champion's record",fill=DIM,font=f_l)
d.rectangle([CX3+3,y3+48,CX3+15,y3+60],outline=(90,200,255),width=3)
d.text((CX3+28,y3+46),"where the party starts, (%d,%d) facing %s"%(PX,PY,['north','east','south','west'][PD]),fill=DIM,font=f_l)
y3+=74
y3=box(CX3,y3,CWID,"Odd corners of the roster",ACC,[
 ("HISSSSA and DAROOU are the only two who arrive with nothing whatsoever in their thirty slots.",FG,f_s),
 ("HISSSSA is also the only seven-letter name - exactly the length the rename keyboard allows, and",FG,f_s),
 ("exactly what Name[8] holds with its terminator.",FG,f_s),
 ("ZED is the only champion with all sixteen hidden skills non-zero, and the only one at level 3 in",GOLD,f_s),
 ("all four classes. HALK has just two: swing 4 and club 4.",GOLD,f_s),
 ("LINFLAS starts with a BOW and has shoot 0. HAWK carries two ARROWs, no bow, shoot 0, and is a",GOLD,f_s),
 ("PRIEST 4 - the fearless archer of the manual is a cleric in the data.",GOLD,f_s),
 ("TIGGY is the frailest (25 health, 450 stamina) and the strongest caster (35 mana). DAROOU has",FG,f_s),
 ("the most health at 100, HAWK the most stamina at 850. HALK and STAMM have 0 mana.",FG,f_s),
 ("Statistics run from 25 (BORIS, luck) to 60 (WUUF, luck) and each sheet totals 270 to 319.",FG,f_s),
 ("Sixteen are male, eight female.",FG,f_s),
 ("Only two mirrors ever changed across the four English releases: NABI was given a STAFF, TUNIC,",VIOLET,f_s),
 ("BLUE PANTS and SANDALS in the December 1987 rebuild - before that he stood there empty-handed -",VIOLET,f_s),
 ("and ALEX lost his LOCK PICKS for a SLING in 1.1. Not one square byte of level 0 ever changed.",VIOLET,f_s),
 ("NABI's sensor is also the only one of the 24 with LocalEffect set instead of a self-target; type",FG,f_s),
 ("127 ignores Effect, Value and target entirely, so none of it matters.",FG,f_s)])
y3+=18
y3=box(CX3,y3,CWID,"The four classes, as the Hall was built",ACC,[
 ("%-9s %s"%(CLS[k],"   ".join("%s %d"%(CH[i]['Name'],CH[i]['cl'][k]) for i in range(24) if CH[i]['cl'][k]>=4)),CLC[k],f_m)
 for k in range(4)]+[
 ("",FG,f_s),
 ("Everyone above is level 4 or 5 in that class on the day you meet them. Twenty-three of the",FG,f_s),
 ("twenty-four have exactly one class at 4 or better and never two; ZED alone has none, sitting at 3",FG,f_s),
 ("in all four. Six are pure specialists at level 5 with nothing else above 1; the other sixteen carry",FG,f_s),
 ("a second class at level 3 behind their strong one.",FG,f_s)])

y1+=18
y1=box(CX1,y1,CWID,"CHAMPION - what the mirror fills in",ACC,[
 ("char Name[8];  char Title[20];              int  Attributes;  int Wounds;",BLUE,f_m2),
 ("unsigned char Direction; Cell;              int  CurrentHealth;  MaximumHealth;",BLUE,f_m2),
 ("char Useless1; Useless2;   /* 1 and 2 */    int  CurrentStamina; MaximumStamina;",BLUE,f_m2),
 ("unsigned char ActionIndex; SymbolStep;      int  CurrentMana;    MaximumMana;",BLUE,f_m2),
 ("char Symbols[5];  char aUnreferenced;       int  ActionDefense;  Food;  Water;",BLUE,f_m2),
 ("unsigned char DirectionMaximumDamageRecvd;  unsigned char Statistics[7][3];",BLUE,f_m2),
 ("unsigned char MaximumDamageReceived;        SKILL Skills[20];   THING Slots[30];",BLUE,f_m2),
 ("char PoisonEventCount; bUnreferenced;       unsigned int Load;  int ShieldDefense;",BLUE,f_m2),
 ("int  EnableActionEventIndex;                char cUnreferenced[44]; dUnreferenced[16];",BLUE,f_m2),
 ("int  HideDamageReceivedEventIndex;          unsigned char Portrait[464];",BLUE,f_m2),
 ("",FG,f_s),
 ("800 bytes on the Atari ST, and 464 of them are the portrait. The compiler inserts one padding byte after",FG,f_s),
 ("Statistics[7][3]; on x86 it does not, which is why saved games from those ports are 799 bytes per champion.",FG,f_s),
 ("Statistics is [statistic][maximum, current, minimum]. F280 sets every minimum to 30 and then puts luck's back",FG,f_s),
 ("to 10, so luck is the one statistic a champion is allowed to lose badly.",FG,f_s),
 ("The 44 unreferenced bytes hold the portrait pointer on ports where the bitmap is not inline, and in Chaos",FG,f_s),
 ("Strikes Back 3.x they carry the four magic-map spell counters.",FG,f_s)])

y2+=18
y2=box(CX2,y2,CWID,"The same 24 pictures, three ways",ACC,[
 ("Graphic 26 is 256 x 87 - eight columns by three rows of 32 x 29, exactly 24 portraits and no spare slot.",FG,f_s),
 ("M27_PORTRAIT_X(index) (((index) & 0x0007) << 5)      M28_PORTRAIT_Y(index) (((index) >> 3) * 29)",BLUE,f_m2),
 ("On the wall the blit uses colour 1 as transparency, so the grey backing plate drops out and the champion",FG,f_s),
 ("appears to be standing in the mirror. Joining the party the same rectangle is copied into Champion->Portrait",FG,f_s),
 ("with CM1_COLOR_NO_TRANSPARENCY, grey and all, because the status box wants an opaque picture.",FG,f_s),
 ("Those are the only four places the pictures are used: F107 paints one on a wall, F280 copies one into the",FG,f_s),
 ("struct, F354_szzz_INVENTORY_DrawStatusBoxPortrait blits the stored copy into the status box at x = index * 69",FG,f_s),
 ("+ 7, and the endgame roll of honour in STARTND2 draws the same stored copy - that one with colour 1",FG,f_s),
 ("transparent again, so the survivors appear against the scroll instead of on a grey plate.",FG,f_s),
 ("The wall blit only ever happens for C12_VIEW_WALL_D1C_FRONT, so you have to be standing one square away",GOLD,f_s),
 ("and facing the mirror squarely before anybody is home.",GOLD,f_s)])

im.save("champions.png"); print("ok",im.size,"cols end",y1,y2,y3)
