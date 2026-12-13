import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
from PIL import Image, ImageDraw, ImageFont
import levels_data as L
import dmthings as T
exec(open("junk_data.py").read())          # ONAMES, OINFO, PAL, grid, raw ...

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
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200); ORANGE=(255,168,96)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

WD,HT=3400,4200
im=Image.new('RGB',(WD,HT),BG); d=ImageDraw.Draw(im)
def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

d.text((40,26),"Dungeon Master - the fourteen levels as a designed whole",fill=FG,font=f_t)
d.text((40,72),"12,087 squares, 6,108 of them floor. 29 staircases, and every one of them lands exactly where it should.",fill=DIM,font=f_s)

# ------------------------------------------------------------------ colours
COL_WALL=(38,38,46); COL_FLOOR=(96,96,110); COL_PIT=(150,110,205); COL_STAIRD=(90,200,255)
COL_STAIRU=(60,130,175); COL_DOOR=(230,150,70); COL_TELE=(120,225,150); COL_FAKE=(64,60,74)
COL_CREAT=(255,110,100); COL_OBJ=(255,215,90)

OB={5:23,6:69,7:0,8:2,10:127,9:1}
def oname(tt,sub):
    i=OB[tt]+sub
    return ONAMES[OINFO[i]['type']] if 0<=i<len(OINFO) else "?"
KINDS=collections.defaultdict(collections.Counter); FIRSTOBJ={}
for li,x,y,cell,tt,ti in L.THINGS:
    if tt not in OB or tt==9: continue
    n=oname(tt,L.objtype(tt,ti)); lv=L.LEV[li]['level']
    KINDS[lv][n]+=1
    if n not in FIRSTOBJ or lv<FIRSTOBJ[n]: FIRSTOBJ[n]=lv
NEWOBJ={lv:sorted(n for n in KINDS[lv] if FIRSTOBJ[n]==lv) for lv in range(14)}

CRE=collections.defaultdict(list); OBJ=collections.defaultdict(list)
for li,x,y,cell,tt,ti in L.THINGS:
    if tt==4: CRE[li].append((x,y))
    elif tt in (5,6,7,8,10): OBJ[li].append((x,y))

def draw_map(ox,oy,mi,cs):
    g=L.mapgrid(mi)
    for x in range(mi['w']):
        for y in range(mi['h']):
            sq=g[x][y]; t=sq>>5
            c=COL_WALL
            if t==1: c=COL_FLOOR
            elif t==2: c=COL_PIT
            elif t==3: c=COL_STAIRU if sq&4 else COL_STAIRD
            elif t==4: c=COL_DOOR
            elif t==5: c=COL_TELE
            elif t==6: c=COL_FAKE
            d.rectangle([ox+x*cs,oy+y*cs,ox+x*cs+cs-1,oy+y*cs+cs-1],fill=c)
    for x,y in OBJ[mi['index']]:
        d.rectangle([ox+x*cs+cs//2-1,oy+y*cs+cs//2-1,ox+x*cs+cs//2+1,oy+y*cs+cs//2+1],fill=COL_OBJ)
    for x,y in CRE[mi['index']]:
        d.ellipse([ox+x*cs+1,oy+y*cs+1,ox+x*cs+cs-2,oy+y*cs+cs-2],fill=COL_CREAT)

# ------------------------------------------------------------ level thumbnails
CS=13; PITCH=470; TOP=116
for i,mi in enumerate(L.MAPS):
    col=i%7; row=i//7
    ox=44+col*PITCH; oy=TOP+row*(32*CS+72)
    X=L.LEV[i]
    d.text((ox,oy-24),"LEVEL %d"%X['level'],fill=ACC,font=f_n)
    d.text((ox+120,oy-22),"difficulty %d"%X['difficulty'],fill=GOLD if X['difficulty']>=4 else DIM,font=f_b)
    draw_map(ox,oy,mi,CS)
    d.rectangle([ox,oy,ox+mi['w']*CS-1,oy+mi['h']*CS-1],outline=(70,70,84),width=1)
    ly=oy+32*CS+8
    d.text((ox,ly),"%dx%d   %d floor   %d groups / %d creatures"%(mi['w'],mi['h'],X['floor'],X['groups'],X['creatures']),fill=DIM,font=f_s)
    nc=L.NEW_CREATURES[X['level']]
    d.text((ox,ly+18),("new: "+", ".join(L.CNAME[k] for k in nc)) if nc else "no new creature type",
           fill=GREEN if nc else DIM,font=f_s)
STRIPB=TOP+2*(32*CS+72)+6
lx=44
for c,lab in [(COL_FLOOR,"corridor"),(COL_WALL,"wall"),(COL_DOOR,"door"),(COL_PIT,"pit"),
              (COL_STAIRD,"stairs down"),(COL_STAIRU,"stairs up"),(COL_TELE,"teleporter"),
              (COL_FAKE,"fake wall"),(COL_CREAT,"creature group"),(COL_OBJ,"object")]:
    d.rectangle([lx,STRIPB+4,lx+20,STRIPB+20],fill=c); d.text((lx+28,STRIPB+3),lab,fill=DIM,font=f_s)
    lx+=int(d.textlength(lab,font=f_s))+60

# ------------------------------------------------------------------- the stack
y=STRIPB+44
d.rounded_rectangle([30,y,1560,y+880],14,fill=(26,26,32),outline=(70,70,84),width=2)
d.text((56,y+16),"The stack: all fourteen footprints in one coordinate frame",fill=ACC,font=f_sh)
d.text((56,y+46),"Each MAP header carries an OffsetMapX / OffsetMapY. F154_DUNGEON_GetLocationAfterLevelChange adds them, so the levels are",fill=FG,font=f_s)
d.text((56,y+66),"registered against each other - and the dungeon drifts steadily south and east as it goes down.",fill=FG,font=f_s)
SC=13; SX=100; SY=y+108
d.rectangle([SX-2,SY-2,SX+(L.GX1-L.GX0)*SC+1,SY+(L.GY1-L.GY0)*SC+1],outline=(60,60,72),width=1)
HUE=[(90,150,230),(100,175,225),(110,200,215),(120,220,195),(140,230,165),(170,235,140),(205,230,120),
     (235,215,110),(250,190,105),(255,165,105),(255,140,110),(250,120,130),(240,110,160),(225,110,195)]
for mi in L.MAPS:
    ox,oy=L.OFFSET[mi['index']]
    X0=SX+(ox-L.GX0)*SC; Y0=SY+(oy-L.GY0)*SC
    c=HUE[mi['index']]
    d.rectangle([X0,Y0,X0+mi['w']*SC,Y0+mi['h']*SC],outline=c,width=2)
    d.text((X0+5,Y0+3),str(mi['level']),fill=c,font=f_b)
for i,(gx,gy),ok in L.stair_pairs():
    X0=SX+(gx-L.GX0)*SC+SC//2; Y0=SY+(gy-L.GY0)*SC+SC//2
    d.ellipse([X0-5,Y0-5,X0+5,Y0+5],fill=(255,255,255) if ok else RED)
d.text((SX,SY+(L.GY1-L.GY0)*SC+16),"white dots: the 29 down-staircases, at the global coordinate they share with an up-staircase on the level below",fill=DIM,font=f_s)
d.text((SX,SY+(L.GY1-L.GY0)*SC+36),"Level 0 sits in the north-west corner, level 13 in the south-east. The whole tower leans.",fill=GOLD,font=f_s)

# ------------------------------------------------------------------- the ramps
BX=1600; BW2=1770
d.rounded_rectangle([BX,y,BX+BW2,y+880],14,fill=(26,26,32),outline=(70,70,84),width=2)
d.text((BX+26,y+16),"Fourteen levels, five curves",fill=ACC,font=f_sh)
CHW=1520; CHX=BX+180
def chart(cy,title,vals,col,fmt="%d",h=88):
    d.text((BX+26,cy-2),title,fill=col,font=f_b)
    mx=max(vals) or 1
    bw=CHW//14
    for i,v in enumerate(vals):
        X0=CHX+i*bw
        hh=int(h*v/mx)
        d.rectangle([X0+4,cy+h-hh+18,X0+bw-10,cy+h+18],fill=col)
        d.text((X0+4,cy+h+22),str(i),fill=DIM,font=f_xs)
        if v: d.text((X0+4,cy+h-hh+2),fmt%v,fill=FG,font=f_xs)
    return cy+h+44
cy=y+62
cy=chart(cy,"difficulty",[X['difficulty'] for X in L.LEV],GOLD)
cy=chart(cy,"creatures per 100 floor squares",[round(100*X['creatures']/X['floor']) for X in L.LEV],RED)
cy=chart(cy,"sensors per 100 floor squares",[round(100*sum(X['sensors'].values())/X['floor']) for X in L.LEV],CYAN)
cy=chart(cy,"objects placed",[sum(X['objects'].values()) for X in L.LEV],GOLD)
cy=chart(cy,"creature types introduced here",[len(L.NEW_CREATURES[X['level']]) for X in L.LEV],GREEN)
d.text((BX+26,cy-8),"Every level from 1 to 13 introduces at least one creature the party has never met. Twenty-five of the twenty-seven",fill=FG,font=f_s)
d.text((BX+26,cy+10),"types are placed by hand; the other two, Lord Order and the Grey Lord, exist only as what Lord Chaos becomes.",fill=FG,font=f_s)

y=y+880+34

# =========================================================== prose columns
CA,CB,CC=40,1180,2320; CW=1060
ya=y
d.text((CA,ya),"The shape of it",fill=FG,font=f_sh); ya+=34
ya=box(CA,ya,CW,"Eleven levels the same size, three that are not",VIOLET,[
 ("   level      size      squares    floor    floor %%",DIM,f_m),
]+[("   %-8d  %-8s  %6d   %6d   %5d%%"%(X['level'],"%dx%d"%(X['w'],X['h']),X['area'],X['floor'],round(100*X['floor']/X['area'])),
    CYAN if X['area']>900 else GOLD,f_m) for X in L.LEV]+[
 ("   %-8s  %-8s  %6d   %6d   %5d%%"%("total","",L.TOTALS['area'],L.TOTALS['floor'],round(100*L.TOTALS['floor']/L.TOTALS['area'])),FG,f_m),
 ("",FG,f_s),
 ("Levels 1 to 11 are all within a hundred squares of 1,024 - eleven near-identical slabs. Level 0 is a fifth",FG,f_s),
 ("of that, and levels 12 and 13 are half. The body of the game is deliberately uniform in size; the entrance",FG,f_s),
 ("and the endgame are not part of it.",FG,f_s),
 ("",FG,f_s),
 ("Just over half of every level is solid rock. The most open level is 7 at 62%% floor, the tightest is 0 at 40%%.",GOLD,f_s)])
ya+=18
ya=box(CA,ya,CW,"One wall set, one floor set, three door sets",PINK,[
 ("The MAP header's D field chooses the graphics for a level:",FG,f_s),
 ("",FG,f_s),
 ("   struct { unsigned int FloorSet :4;  WallSet :4;  DoorSet0 :4;  DoorSet1 :4; } D;",BLUE,f_m2),
 ("",FG,f_s),
 ("   FloorSet    0 on all fourteen levels",CYAN,f_m),
 ("   WallSet     0 on all fourteen levels",CYAN,f_m),
 ("   DoorSet1    1 on all fourteen levels",CYAN,f_m),
 ("   DoorSet0    0 everywhere except levels 6 and 12 (set 3) and level 13 (set 2)",GOLD,f_m),
 ("",FG,f_s),
 ("Dungeon Master's fourteen levels are visually identical apart from three doors. Everything that makes a",FG,f_s),
 ("level feel different - and they do feel different - comes from its plan, its ornament counts and what it",FG,f_s),
 ("is full of, never from a change of tileset.",FG,f_s),
 ("",FG,f_s),
 ("The header does carry per-level ornament budgets: WallOrnamentCount and FloorOrnamentCount for the ones",FG,f_s),
 ("sensors can reference, RandomWallOrnamentCount and RandomFloorOrnamentCount for the ones F107 sprinkles",FG,f_s),
 ("at random from the square's own coordinates. Level 3 gets 6 random wall ornaments, level 12 gets 1.",FG,f_s)])
ya+=18
ya=box(CA,ya,CW,"145 kinds of object, and every level adds some",GOLD,[
 ("   level      0   1   2   3   4   5   6   7   8   9  10  11  12  13",DIM,f_m),
 ("   kinds   %s"%("".join("%4d"%len(KINDS[i]) for i in range(14))),CYAN,f_m),
 ("   new     %s"%("".join("%4d"%len(NEWOBJ[i]) for i in range(14))),GREEN,f_m),
 ("",FG,f_s),
 ("145 distinct object kinds are placed by hand. Level 0 lays out 49 of them as the champions' starting",FG,f_s),
 ("equipment; every level after it adds between three and seventeen more, and the last level still adds",FG,f_s),
 ("three. Nothing is ever introduced twice and nothing is held back to the end.",FG,f_s),
 ("",FG,f_s),
 ("   level  6   %s"%", ".join(NEWOBJ[6][:6]),GOLD,f_m),
 ("               %s"%", ".join(NEWOBJ[6][6:12]),GOLD,f_m),
 ("               %s"%", ".join(NEWOBJ[6][12:]),GOLD,f_m),
 ("   level 10   %s"%", ".join(NEWOBJ[10][:5]),GOLD,f_m),
 ("               %s"%", ".join(NEWOBJ[10][5:]),GOLD,f_m),
 ("   level 13   %s"%", ".join(NEWOBJ[13]),GOLD,f_m),
 ("",FG,f_s),
 ("Level 6 is where the dungeon pays out: seventeen new kinds in one vault - the Bolt Blade, the Boots of",FG,f_s),
 ("Speed, the Sceptre of Lyf, the Inquisitor, and the tomb of the incomplete Firestaff.",FG,f_s)])
ya+=18
ya=box(CA,ya,CW,"Where the game talks to you",GOLD,[
 ("   level   0   1   2   3   4   5   6   7   8   9  10  11  12  13",DIM,f_m),
 ("   texts %s"%("".join("%4d"%L.TEXTS[i] for i in range(14))),CYAN,f_m),
 ("",FG,f_s),
 ("Twenty-eight of the ninety-one text things are in the Hall of Champions, where every one of them is a",FG,f_s),
 ("champion's name and title. Of the rest, the density is highest on levels 5 and 2 - the levels with the",FG,f_s),
 ("riddles - and levels 7 and 13 have none at all. The dungeon stops explaining itself exactly when it",FG,f_s),
 ("starts being dangerous.",FG,f_s)])

yb=y
d.text((CB,yb),"How it is wired together",fill=FG,font=f_sh); yb+=34
sp=L.stair_pairs(); pl=L.pit_landings()
yb=box(CB,yb,CW,"29 staircases, 29 matches, zero mistakes",GREEN,[
 ("Every down-staircase was checked against the up-staircases on the level below, in the shared",FG,f_s),
 ("coordinate frame the OffsetMapX / OffsetMapY fields define:",FG,f_s),
 ("",FG,f_s),
 ("   down-staircases in the dungeon              %d"%len(sp),GREEN,f_m),
 ("   with an up-staircase at the same global XY  %d"%sum(1 for s in sp if s[2]),GREEN,f_m),
 ("   mismatched                                  %d"%sum(1 for s in sp if not s[2]),GREEN,f_m),
 ("",FG,f_s),
 ("   real pits (not imaginary)                   %d"%len(pl),GREEN,f_m),
 ("   landing on a floor square below             %d"%sum(1 for p in pl if p[6]),GREEN,f_m),
 ("   landing in rock or off the map              %d"%sum(1 for p in pl if not p[6]),GREEN,f_m),
 ("",FG,f_s),
 ("Not one broken connection in the entire fourteen-level stack. The up / down counts balance at every",GOLD,f_s),
 ("boundary too - level 7 has four ways down and level 8 has exactly four ways up.",GOLD,f_s)])
yb+=18
CROSSL=sorted(set((L.LEV[t[0]]['level'],L.LEV[t[3]]['level']) for t in L.CROSS))
yb=box(CB,yb,CW,"Not one teleporter takes you down",RED,[
 ("Sixteen of the dungeon's %d teleporters change level. Every single one goes up:"%len(L.TELE),FG,f_s),
 ("",FG,f_s),
]+[("   from level %-3d  to level %-3d"%(a,b),CYAN,f_m) for a,b in CROSSL]+[
 ("",FG,f_s),
 ("A teleporter in Dungeon Master is never a shortcut deeper. It is a fall backwards - the thing that",FG,f_s),
 ("happens to you when you get a puzzle wrong - and the only ways down are the 29 staircases and the",FG,f_s),
 ("67 pits. Progress is always something you walk into deliberately.",FG,f_s),
 ("",FG,f_s),
 ("Nine of the sixteen carry scope 3 (objects, groups and party); four are objects-only, which is how a",DIM,f_s),
 ("dropped item is returned to the level above without the party following it.",DIM,f_s)])
yb+=18
yb=box(CB,yb,CW,"Each level's own bestiary",GREEN,[
 ("The MAP header's CreatureTypeCount names one to six types, and F096 loads only their graphics:",FG,f_s),
 ("",FG,f_s),
]+[("   L%-3d %s"%(X['level'], ", ".join(L.CNAME[c] for c in X['allowed']) or "(none)"),
    GREEN if L.NEW_CREATURES[X['level']] else DIM,f_m) for X in L.LEV]+[
 ("",FG,f_s),
 ("Read down the column and it is a curriculum. Level 1 pairs a creature that barely moves - the Screamer,",FG,f_s),
 ("120 ticks a step, sight range 1 - with one that does: the Mummy, 17 ticks and sight 4. Level 6 names a",FG,f_s),
 ("single type. Level 11 names three, all of them new. Level 12 names five, and the two the party never",FG,f_s),
 ("meets as placed creatures - Lord Order and the Grey Lord - are there only because Lord Chaos turns into",FG,f_s),
 ("them, and their graphics have to be resident when he does.",FG,f_s)])
yb+=18
yb=box(CB,yb,CW,"Stairs, pits and doors, level by level",CYAN,[
 ("   level     0   1   2   3   4   5   6   7   8   9  10  11  12  13",DIM,f_m),
 ("   down      %s"%("".join("%4d"%sum(1 for x,yy,u in L.stairs(m) if not u) for m in L.MAPS)),CYAN,f_m),
 ("   up        %s"%("".join("%4d"%sum(1 for x,yy,u in L.stairs(m) if u) for m in L.MAPS)),CYAN,f_m),
 ("   pits      %s"%("".join("%4d"%len(L.pits(m)) for m in L.MAPS)),VIOLET,f_m),
 ("   doors     %s"%("".join("%4d"%L.LEV[i]['things'][0] for i in range(14))),ORANGE,f_m),
 ("",FG,f_s),
 ("Level 4 is the pit level: 26 pit squares, 25 of them closed, and 49 floor pressure pads - four times",FG,f_s),
 ("what any other level has. Level 7 is second on pits with 14. Level 6 has no floor sensor at all, and",FG,f_s),
 ("level 7 has three doors in 637 floor squares.",FG,f_s),
 ("",FG,f_s),
 ("Doors peak on levels 1 and 2 at 25 each and then fall away. The early dungeon is a building; the deep",GOLD,f_s),
 ("dungeon is a cave.",GOLD,f_s)])

yc=y
d.text((CC,yc),"What each level is for",fill=FG,font=f_sh); yc+=34
LDESC=[
 (0,"the Hall of Champions",VIOLET,"143 floor squares, no creature, 98 objects and 24 champion-portrait sensors. It is a menu with walls."),
 (1,"the first two",BLUE,"25 doors, 15 groups, 13 party pressure pads. Screamers and Mummies: one that barely moves and one that does."),
 (2,"",BLUE,"47 creatures, the most in the dungeon, and 35 clickable wall ornaments. Difficulty 1, but the busiest level in the game."),
 (3,"the middle",CYAN,"536 floor squares and only 27 creatures, but 8 group generators - the first level that makes monsters instead of holding them."),
 (4,"",CYAN,"26 pits, 49 pressure pads, 14 creatures. Almost nothing here kills you directly."),
 (5,"",CYAN,"88 sensors, 27 ornament clicks, 14 texts. The riddle level."),
 (6,"the vault",GOLD,"5 creatures, one Stone Golem type, no floor sensors, and 17 new object kinds - more treasure than any other level. It also holds the tomb of the incomplete Firestaff."),
 (7,"the turn",ORANGE,"the biggest level: 637 floor squares, 3 doors, no text at all. Four staircases down."),
 (8,"",ORANGE,"11 creatures on 490 squares, the emptiest of the deep levels, and the first Vexirk."),
 (9,"",ORANGE,"32 creatures, 45 sensors, 4 ways down. The dungeon widens again."),
 (10,"the machine",RED,"97 sensors - the most in the game - 14 and/or gates, 12 explosion launchers, 40 creatures, 5 keys. Everything at once."),
 (11,"",RED,"22 creatures, 8 and/or gates, the Lyte and Darc armour sets, and the last stairs down."),
 (12,"Chaos",PINK,"262 floor squares, 11 group generators, 2 objects. It is an arena with a spawner."),
 (13,"the Dragon",PINK,"147 floor squares, one creature, 33 objects. The hoard, and the complete Firestaff in a wall."),
]
lines=[]
for lv,tag,col,txt in LDESC:
    if lines: lines.append(("",FG,f_s))
    lines.append(("LEVEL %-3d %s"%(lv,tag),col,f_b))
    words=txt.split(); cur=""
    for wd in words:
        if len(cur)+len(wd)+1>96: lines.append(("   "+cur,FG,f_s)); cur=wd
        else: cur=(cur+" "+wd).strip()
    if cur: lines.append(("   "+cur,FG,f_s))
yc=box(CC,yc,CW,"",ACC,lines)
yc+=18
yc=box(CC,yc,CW,"One 4-bit field, six consequences",GOLD,[
 ("The Difficulty ramp is 0 1 1 2 2 2 3 3 3 4 5 5 6 6 - four plateaus and two steps - and it is read in",FG,f_s),
 ("six places that between them touch almost everything:",FG,f_s),
 ("",FG,f_s),
 ("   F304_CHAMPION_AddSkillExperience    experience *= difficulty  (skipped when it is 0)",CYAN,f_m),
 ("   F230_GROUP_GetChampionDamage        creature dexterity + 2*d   - harder to dodge",CYAN,f_m),
 ("   F230_GROUP_GetChampionDamage        creature attack    + 2*d   - hits harder",CYAN,f_m),
 ("   F231_GROUP_GetDamageAllCreatures    creature dexterity + 2*d   - harder to hit",CYAN,f_m),
 ("   F231_GROUP_GetDamageAllCreatures    creature defense   + 2*d   - takes less damage",CYAN,f_m),
 ("   TIMELINE.C group generator          health multiplier = difficulty, when the sensor gives none",CYAN,f_m),
 ("   F337_INVENTORY_SetDungeonViewPalette  difficulty 0 forces the brightest palette",CYAN,f_m),
 ("",FG,f_s),
 ("So the same swing of the same axe earns six times the skill experience on level 13 that it earns on",GOLD,f_s),
 ("level 1, and the same Skeleton generated there arrives with six times the health. The reward curve and",GOLD,f_s),
 ("the threat curve are the same number.",GOLD,f_s),
 ("",FG,f_s),
 ("Everything else about how hard a level is comes from which creature types its allowed list names. Each",FG,f_s),
 ("map carries its own short list - one to six types - and F096 loads only those creatures' graphics. That",FG,f_s),
 ("list is also the gate F139_DUNGEON_IsCreatureAllowedOnMap tests, so a creature carried down a pit or",FG,f_s),
 ("through a teleporter is deleted on arrival if the level below does not name it.",FG,f_s),
 ("",FG,f_s),
 ("The lists never repeat a full set and never introduce nothing: 25 creature types, first placed one to",GOLD,f_s),
 ("three at a time, thirteen levels running.",GOLD,f_s)])

y=max(ya,yb,yc)+20
im.crop((0,0,WD,y)).save("dungeon_levels.png")
print("dungeon_levels.png",(WD,y))
