import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
from PIL import Image, ImageDraw, ImageFont
import groups_data as G
import dmgfx
from dmgfx import expand
from dmgfx_png import st_to_rgb, palettes_from_item562

items,st,un = G.items, G.st, G.un
PAL0=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def grid(i):
    w,h,stride,px,_=expand(G.raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=G.raw(558)
ASP=[]
for k in range(27):
    b=G558[832+12*k:832+12*k+12]
    nb,db=struct.unpack_from('>2H',b,0)
    ASP.append(dict(nb=nb,tc=b[10]&0xF,r9=b[11]&0xF,r10=(b[11]>>4)&0xF))
RSET=[]
for k in range(13):
    o=650+14*k; RSET.append(list(struct.unpack_from('>6H',G558,o)))
def creature_pal(a):
    p=list(PAL0); p[9]=st_to_rgb(RSET[8][0]); p[10]=st_to_rgb(RSET[12][0])
    if a['r9']:  p[9] =st_to_rgb(RSET[a['r9']-1][0])
    if a['r10']: p[10]=st_to_rgb(RSET[a['r10']-1][0])
    return p
def front_img(k,scale=1,bgcol=(32,32,40)):
    a=ASP[G.CI[k]['aspect']]; gg=grid(446+a['nb']); p=creature_pal(a); tc=a['tc']
    h=len(gg); w=len(gg[0])
    im2=Image.new('RGB',(w,h))
    im2.putdata([bgcol if gg[y][x]==tc else p[gg[y][x]] for y in range(h) for x in range(w)])
    return im2.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im2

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

W,H=3400,3320
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

CA,CB,CC=40,1180,2320; CW=1060

d.text((40,26),"Dungeon Master - creature groups and line of sight",fill=FG,font=f_t)
d.text((40,72),"Four creatures share one square and one byte; what they can see is a cone, a ray and a number that shrinks in the dark.",fill=DIM,font=f_s)

# ============================================================ top strip: the cone
sy=112; SH=545
d.rounded_rectangle([30,sy,W-30,sy+SH],14,fill=(26,26,32),outline=(70,70,84),width=2)
d.text((56,sy+16),"F227_qzzz_GROUP_IsDestinationVisibleFromSource  -  one test, written for west, rotated by exchanging registers",fill=ACC,font=f_sh)

R=6; CS=27
DIRCOL=[BLUE,GOLD,PINK,GREEN]
def conegrid(ox,oy,direction,label,col):
    c=G.cone(direction,R)
    d.text((ox,oy-24),label,fill=col,font=f_b)
    for gy in range(-R,R+1):
        for gx in range(-R,R+1):
            X=ox+(gx+R)*CS; Y=oy+(gy+R)*CS
            inside=(gx,gy) in c
            if gx==0 and gy==0:
                d.rectangle([X,Y,X+CS-2,Y+CS-2],fill=(96,96,112))
            else:
                d.rectangle([X,Y,X+CS-2,Y+CS-2],fill=tuple(int(v*0.42) for v in col) if inside else (34,34,42))
    # facing arrow
    ax,ay=ox+R*CS+CS//2-1, oy+R*CS+CS//2-1
    dv=[(0,-1),(1,0),(0,1),(-1,0)][direction]
    d.line([ax,ay,ax+dv[0]*CS*1.4,ay+dv[1]*CS*1.4],fill=(255,255,255),width=4)
    return ox+(2*R+1)*CS

x=70; y=sy+82
for dd in range(4):
    conegrid(x,y,dd,["facing north","facing east","facing south","facing west"][dd],DIRCOL[dd])
    x+=(2*R+1)*CS+38

# overlap grid
cv=G.cone_cover(R)
d.text((x,y-24),"all four together",fill=CYAN,font=f_b)
for gy in range(-R,R+1):
    for gx in range(-R,R+1):
        X=x+(gx+R)*CS; Y=y+(gy+R)*CS
        n=cv[(gx,gy)]
        sh={1:(48,58,72),2:(78,104,124),3:(120,168,190),4:(190,225,235)}[n]
        d.rectangle([X,Y,X+CS-2,Y+CS-2],fill=sh)
        if n>1: d.text((X+CS//2-4,Y+CS//2-8),str(n),fill=(16,16,20),font=f_xs)
x2=x+(2*R+1)*CS+40

CODE=[("BOOLEAN F227_qzzz_GROUP_IsDestinationVisibleFromSource(dir, sx, sy, dx, dy)",BLUE,f_m2),
 ("{",BLUE,f_m2),
 ("        switch (dir) {           /* rotate the problem onto the west case */",DIM,f_m2),
 ("           case SOUTH: asm { exg sx,dy   exg dx,sy }  break;",DIM,f_m2),
 ("           case EAST:  asm { exg sx,dx   exg sy,dy }  break;",DIM,f_m2),
 ("           case NORTH: asm { exg sx,sy   exg dx,dy }        }",DIM,f_m2),
 ("        return ((sx -= (dx - 1)) > 0) && (abs(sy - dy) <= sx);",GREEN,f_m2),
 ("}",BLUE,f_m2)]
yy=y-24
for t,c,f in CODE:
    d.text((x2,yy),t,fill=c,font=f); yy+=19
yy+=14
for t,c,f in [
 ("The four cases are the same arithmetic with the register pairs swapped, so there is exactly one",FG,f_s),
 ("visibility rule in the game and it costs three instructions to rotate.",FG,f_s),
 ("",FG,f_s),
 ("Width at distance d is 2d + 3 - so a creature also sees the two squares beside it, and the four",GOLD,f_s),
 ("cones overlap along both diagonals. Every offset belongs to at least one cone: 100 of the 169",GOLD,f_s),
 ("squares within six belong to exactly one, 64 to two, 4 to three, and only the creature's own",GOLD,f_s),
 ("square to all four. Turning never blinds a creature - it only moves the blind spot.",GOLD,f_s)]:
    d.text((x2,yy),t,fill=c,font=f); yy+=19

# funnel
n,D,C,S=G.funnel()
fy=yy+26
d.text((x2,fy),"What survives, over all %d directional groups placed in the dungeon"%n,fill=ACC,font=f_b)
bars=[("sight range (Manhattan disk)",D,DIM),("inside the facing cone",C,GOLD),("still visible past the walls",S,GREEN)]
BW=620
for i,(lab,v,col) in enumerate(bars):
    Y=fy+30+i*34
    d.text((x2,Y),lab,fill=FG,font=f_s)
    d.rectangle([x2+330,Y+2,x2+330+int(BW*v/D),Y+18],fill=col)
    d.text((x2+330+int(BW*v/D)+10,Y),"%s squares   %d%%"%("{:,}".format(v),round(100*v/D)),fill=col,font=f_b)
d.text((56,sy+SH-38),"Range is Manhattan distance (F226 / M38_DISTANCE), not Euclidean - and it is checked before the cone, so a creature two squares away round a corner is out of range before it is out of view.",fill=DIM,font=f_s)

# ============================================================ column A
y=sy+SH+34
d.text((CA,y),"A  -  one byte with two meanings",fill=FG,font=f_sh); y+=34
y=box(CA,y,CW,"GROUP is saved, ACTIVE_GROUP is not",VIOLET,[
 ("typedef struct {                        typedef struct {",BLUE,f_m2),
 ("        THING Next;                             int  GroupThingIndex;   /* -1 = free slot */",BLUE,f_m2),
 ("        THING Slot;                             unsigned char Directions;  /* 2 bits x 4 */",BLUE,f_m2),
 ("        unsigned char Type;                     unsigned char Cells;       /* 2 bits x 4 */",BLUE,f_m2),
 ("        unsigned char Cells;                    unsigned char LastMoveTime;",BLUE,f_m2),
 ("#define ActiveGroupIndex Cells                  unsigned char DelayFleeingFromTarget;",GOLD,f_m2),
 ("        unsigned int  Health[4];                unsigned char TargetMapX, TargetMapY;",BLUE,f_m2),
 ("        unsigned int  Behavior     :4;          unsigned char PriorMapX, PriorMapY;",BLUE,f_m2),
 ("        unsigned int  Count        :2;          unsigned char HomeMapX, HomeMapY;",BLUE,f_m2),
 ("        unsigned int  Direction    :2;          unsigned char Aspect[4];",BLUE,f_m2),
 ("        unsigned int  DoNotDiscard :1;  } ACTIVE_GROUP;      /* 16 bytes, never saved */",BLUE,f_m2),
 ("} GROUP;   /* 16 bytes, saved */",BLUE,f_m2),
 ("",FG,f_s),
 ("The same byte is the packed cells when the group is off the party's map and an index into the",FG,f_s),
 ("ACTIVE_GROUP pool when it is on it. F145 / F146 / F147 / F148 are the only four functions that know:",FG,f_s),
 ("",FG,f_s),
 ("unsigned int F145_rzzz_DUNGEON_GetGroupCells(group, mapIndex) {",CYAN,f_m2),
 ("        cells = group->Cells;",CYAN,f_m2),
 ("        if (mapIndex == G309_i_PartyMapIndex)",CYAN,f_m2),
 ("                cells = G375_ps_ActiveGroups[cells].Cells;      /* it was an index all along */",GREEN,f_m2),
 ("        return cells; }",CYAN,f_m2),
 ("",FG,f_s),
 ("Directions is overloaded the other way round: off-map a group stores one 2-bit Direction and",FG,f_s),
 ("F147 expands it through G258_auc_Graphic559_GroupDirections = { %s }"%", ".join("0x%02X"%v for v in G.G258_GroupDirections),GOLD,f_s),
 ("- the four bytes that mean 'all four creatures facing north / east / south / west'. Individual",FG,f_s),
 ("facings only exist while the party is on the same level.",FG,f_s)])
y+=18
y=box(CA,y,CW,"The pool is 60 slots and nothing checks twice",RED,[
 ("F196 allocates 60 ACTIVE_GROUP structures once, permanently, and marks them free with",FG,f_s),
 ("GroupThingIndex = -1. F183 linear-searches for the first free one:",FG,f_s),
 ("",FG,f_s),
 ("while (activeGroup->GroupThingIndex >= 0) {",BLUE,f_m2),
 ("        if (++index >= G376_ui_MaximumActiveGroupCount) return;    /* BUG0_11 */",RED,f_m2),
 ("        activeGroup++; }",BLUE,f_m2),
 ("",FG,f_s),
 ("That early return leaves the group without a slot - and every other function assumes one exists,",FG,f_s),
 ("so the Cells byte is then used as an index into the pool anyway and writes land in the timeline",FG,f_s),
 ("arrays allocated just before it. Three things keep the original dungeons safe: F185 refuses to",FG,f_s),
 ("generate a group on the party map with fewer than 5 slots left, creatures will not walk into an",FG,f_s),
 ("open pit, and no cross-map teleporter in Dungeon Master can carry a group somewhere it is allowed.",FG,f_s),
 ("",FG,f_s),
 ("Measured on the real dungeon: the busiest level holds %d groups. The margin is %d."%(G.MAXGROUPS,60-G.MAXGROUPS),GOLD,f_b)])
y+=18
SZ=G.size_census(); single,packed=G.cells_census()
y=box(CA,y,CW,"Every group the designers placed",GOLD,[
 ("%d GROUP things holding %d creatures, across 14 levels."%(G.TOTAL_GROUPS,G.TOTAL_CREATURES),FG,f_s),
 ("",FG,f_s),
 ("   creatures per group     1: %-4d  2: %-4d  3: %-4d  4: %-4d"%(SZ.get(1,0),SZ.get(2,0),SZ.get(3,0),SZ.get(4,0)),CYAN,f_m),
 ("   Cells = 255 (one centred creature)   %d      packed cells   %d"%(single,packed),CYAN,f_m),
 ("   stored Behavior                      wander, all %d of them"%G.TOTAL_GROUPS,CYAN,f_m),
 ("   stored Direction                     north %d, west %d, east %d, south %d"%(
        sum(1 for g in G.GROUPS if g['direction']==0),sum(1 for g in G.GROUPS if g['direction']==3),
        sum(1 for g in G.GROUPS if g['direction']==1),sum(1 for g in G.GROUPS if g['direction']==2)),CYAN,f_m),
 ("   DoNotDiscard                         set on all %d"%G.TOTAL_GROUPS,CYAN,f_m),
 ("",FG,f_s),
 ("Single-creature groups and Cells = 255 agree exactly, which is the invariant F176 relies on when",FG,f_s),
 ("it answers 'creature 1' for every cell of the square. Behaviour and facing are effectively not",FG,f_s),
 ("authored at all - both are set by the engine the moment the party arrives, in F195 -> F183 -> F180.",FG,f_s)])
y+=18
y=box(CA,y,CW,"Packing four creatures into eight bits",CYAN,[
 ("#define M50_CREATURE_VALUE(groupvalue, creatureindex) \\\\",BLUE,f_m2),
 ("                (((groupvalue) >> ((creatureindex) << 1)) & 0x0003)",BLUE,f_m2),
 ("",FG,f_s),
 ("Cells and Directions are the same two-bits-per-creature format, and F178 is the only writer:",FG,f_s),
 ("it masks the new value to 2 bits, shifts it into place and clears the old field. Cell 255 is the",FG,f_s),
 ("escape hatch for a single creature that occupies the whole square.",FG,f_s),
 ("",FG,f_s),
 ("Half-square creatures - %s - occupy two adjacent cells,"%", ".join(G.SHORT[k] for k in G.HALFSQ),GOLD,f_s),
 ("and F176 handles them by rounding the query cell down to the pair before searching:",FG,f_s),
 ("",FG,f_s),
 ("if ((F147_aawz_DUNGEON_GetGroupDirections(group, map) & 1) == (cell & 1))",BLUE,f_m2),
 ("        cell = M20_PREVIOUS(cell);",BLUE,f_m2),
 ("do { creatureCell = M50_CREATURE_VALUE(groupCells, i);",BLUE,f_m2),
 ("     if ((creatureCell == cell) || (creatureCell == M17_NEXT(cell)))",BLUE,f_m2),
 ("             return M00_INDEX_TO_ORDINAL(i); } while (i--);",BLUE,f_m2),
 ("",FG,f_s),
 ("F205 pairs them again when they turn: setting the direction of creature i also sets creature i^1,",FG,f_s),
 ("and a static (time, group) pair stops it happening twice in the same tick.",FG,f_s)])

y+=18
y=box(CA,y,CW,"Arriving on a level, and leaving it",GREEN,[
 ("F003_MAIN_ProcessNewPartyMap runs on every level change and does the swap in one breath:",FG,f_s),
 ("",FG,f_s),
 ("F194_hzzz_GROUP_RemoveAllActiveGroups();     /* write Cells and Direction back */",BLUE,f_m2),
 ("F174_aozz_DUNGEON_SetCurrentMapAndPartyMap(mapIndex);",BLUE,f_m2),
 ("...",DIM,f_m2),
 ("F195_akzz_GROUP_AddAllActiveGroups();        /* scan every square of the new map */",BLUE,f_m2),
 ("",FG,f_s),
 ("F184 folds the live state back into the saved thing - Cells from the pool, and Directions",FG,f_s),
 ("collapsed to a single M21_NORMALIZE(directions), so three of the four facings are thrown away.",FG,f_s),
 ("Behaviour above C4_BEHAVIOR_USELESS is reset to wander on the way out.",FG,f_s),
 ("",FG,f_s),
 ("F195 then walks the whole new map column by column, and for each GROUP it finds calls F181 to",FG,f_s),
 ("delete any stale events, F183 to hand out a pool slot, and F180 to schedule the first behaviour",FG,f_s),
 ("update one tick later. That is BUG0_63: because F195 always runs, a group's directions and",RED,f_s),
 ("active state are reinitialised even when the state came straight out of a saved game.",RED,f_s)])

# ============================================================ column B
y=sy+SH+34
d.text((CB,y),"B  -  which way, and which cell",fill=FG,font=f_sh); y+=34
y=box(CB,y,CW,"F228: a primary direction and a secondary one",GOLD,[
 ("int F228_uzzz_GROUP_GetDirectionsWhereDestinationIsVisibleFromSource(sx, sy, dx, dy)",BLUE,f_m2),
 ("{",BLUE,f_m2),
 ("        if (sx == dx) {                       /* same column: answer is exact */",DIM,f_m2),
 ("                G363_SecondaryDirection = (M06_RANDOM(65536) & 2) + 1;   /* east or west */",CYAN,f_m2),
 ("                return (sy > dy) ? NORTH : SOUTH; }",CYAN,f_m2),
 ("        if (sy == dy) {",DIM,f_m2),
 ("                G363_SecondaryDirection = (M06_RANDOM(65536) & 2) + 0;   /* north or south */",CYAN,f_m2),
 ("                return (sx > dx) ? WEST : EAST; }",CYAN,f_m2),
 ("        direction = NORTH;",DIM,f_m2),
 ("        do { if (F227(direction, sx,sy, dx,dy)) {",GREEN,f_m2),
 ("                     if (!F227(G363 = M17_NEXT(direction), ...)) {",GREEN,f_m2),
 ("                             if ((direction != NORTH) || !F227(G363 = M19_PREVIOUS(direction), ...)) {",GREEN,f_m2),
 ("                                     G363 = M17_NEXT((M06_RANDOM(65536) & 2) + direction);",GREEN,f_m2),
 ("                                     return direction; } }",GREEN,f_m2),
 ("                     if (M05_RANDOM(2)) { swap primary and secondary; }",GOLD,f_m2),
 ("                     return direction; }",GREEN,f_m2),
 ("             direction++; } while ();          /* no bound - the cones always cover */",RED,f_m2),
 ("}",BLUE,f_m2),
 ("",FG,f_s),
 ("The loop has no exit condition. It is safe only because the four cones cover the whole plane, which",FG,f_s),
 ("the overlap grid above confirms: there is no offset outside all four. When the target sits on a",FG,f_s),
 ("diagonal it is inside two adjacent cones, and the coin flip decides which one is called primary -",FG,f_s),
 ("that single M05_RANDOM(2) is why a creature approaching diagonally weaves instead of stair-stepping.",FG,f_s),
 ("",FG,f_s),
 ("The previous-direction test is guarded by (direction != NORTH) because for any later direction the",DIM,f_s),
 ("loop has already tested and rejected the one before it.",DIM,f_s)])
y+=18
y=box(CB,y,CW,"F205: creatures cannot turn round in one step",PINK,[
 ("if (M21_NORMALIZE(M50_CREATURE_VALUE(directions, i) - newDirection) == 2)",BLUE,f_m2),
 ("        newDirection = M17_NEXT((M06_RANDOM(65536) & 2) + newDirection);",GREEN,f_m2),
 ("",FG,f_s),
 ("If the new facing is the opposite of the current one, it is replaced by one of the two",FG,f_s),
 ("perpendicular directions at random, so a full about-face always takes two updates. F206 walks",FG,f_s),
 ("the group and gives each creature a 50/50 chance of following - except creature 0, which always",FG,f_s),
 ("does - so a group turning to face you visibly ripples rather than snapping.",FG,f_s)])
y+=18
# ordered cells diagram
OCY=y
lines=[("F229 turns 'where is the attacker' into a search order over the four cells:",FG,f_s),
 ("",FG,f_s),
 ("index = F228_GetDirectionsWhereDestinationIsVisible(target, attacker) << 1;",BLUE,f_m2),
 ("if (!(index & 2)) championCell++;             /* north / south */",BLUE,f_m2),
 ("index += (championCell >> 1) & 1;",BLUE,f_m2),
 ("F007_CopyBytes(G023_aac_Graphic562_OrderedCellsToAttack[index], out, 4);",BLUE,f_m2),
 ("",FG,f_s)]
for i,r in enumerate(G.ORDEREDCELLS):
    lines.append(("   %d   from the %-5s   %s      %s"%(i,G.DIRNAME[i>>1],"near cell A" if not (i&1) else "near cell B",
        "  ".join(str(v) for v in r)),GOLD if i&1 else CYAN,f_m))
lines += [("",FG,f_s),
 ("F177 walks that list and returns the first cell that holds a creature, so a blow always lands on",FG,f_s),
 ("whatever is nearest to the champion who threw it - and a single centred creature (Cells = 255)",FG,f_s),
 ("answers on the very first probe, which is why big monsters are never missed.",FG,f_s)]
y=box(CB,y,CW,"G023_OrderedCellsToAttack  -  8 rows of 4, in graphic 562",CYAN,lines)
# 2x2 cell diagram to the right inside that box
cx=CB+CW-250; cy=OCY+56
for c,(dx0,dy0) in enumerate([(0,0),(1,0),(1,1),(0,1)]):
    X=cx+dx0*84; Y=cy+dy0*84
    d.rounded_rectangle([X,Y,X+76,Y+76],8,fill=CARD,outline=BOXED,width=2)
    d.text((X+30,Y+26),str(c),fill=GOLD,font=f_n)
d.text((cx,cy+176),"cell numbering",fill=DIM,font=f_xs)
d.text((cx,cy-24),"north",fill=DIM,font=f_xs)
y+=18
y=box(CB,y,CW,"Fluxcage, and the only way to win",RED,[
 ("F221 IsFluxcageOnSquare      an EXPLOSION thing of type C050_EXPLOSION_FLUXCAGE",CYAN,f_m),
 ("F222 IsLordChaosOnSquare     a GROUP thing whose Type is C23_CREATURE_LORD_CHAOS",CYAN,f_m),
 ("F224 FluxCageAction          creates one, and counts the cages around Lord Chaos",CYAN,f_m),
 ("F225 FuseAction              the endgame",CYAN,f_m),
 ("",FG,f_s),
 ("A Fluxcage is an explosion that lives 100 ticks and blocks movement - but only for the three",FG,f_s),
 ("creatures with MASK0x2000_ARCHENEMY: %s. F202 checks the flag"%", ".join(G.SHORT[k] for k in G.ARCHENEMY),GOLD,f_s),
 ("before it even looks at the square's thing list, so every other creature walks straight through.",FG,f_s),
 ("",FG,f_s),
 ("F225 counts the cages on the four squares around Lord Chaos. While fewer than four, it picks a",FG,f_s),
 ("random missing side, and if that square is a corridor, teleporter, pit or door it moves him there",FG,f_s),
 ("and returns - he escapes. Only when all four are cages, and every escape square is a wall, does it",FG,f_s),
 ("fall through to F446_zzzz_STARTEND_FuseSequence.",FG,f_s),
 ("",FG,f_s),
 ("F224 also fires the alarm: after a cage is placed next to him, if exactly two of the three cages",FG,f_s),
 ("that would complete a corner are present, it raises EVENT 29 DANGER ON SQUARE - the creature",FG,f_s),
 ("reaction that makes Lord Chaos bolt one move before the trap closes.",FG,f_s),
 ("",FG,f_s),
 ("An archenemy moves two squares at a time, and F209 widens his options as the cages go in: the",FG,f_s),
 ("primary direction to the party, then the secondary, then - once he has bumped into one cage - the",FG,f_s),
 ("opposite, and after two cages the opposite of the primary as well. The F203 call just above that",FG,f_s),
 ("test is BUG0_00, its result thrown away, so nothing ever checks the square he passes over:",RED,f_s),
 ("when Lord Chaos jumps two squares he jumps through walls.",RED,f_s),
 ("",FG,f_s),
 ("F225 creates its explosion with no bounds check - BUG0_17: cast Fuse at a wall on the edge of the",RED,f_s),
 ("map and the game crashes. Bounds were added for 1.3 FR and CSB, not for 1.2.",RED,f_s)])

y+=18
y=box(CB,y,CW,"F202: four different ways to be stopped",ORANGE,[
 ("F202_GROUP_IsMovementPossible returns one boolean and sets four globals saying why, which is",FG,f_s),
 ("how F209 decides what to do instead of moving:",FG,f_s),
 ("",FG,f_s),
 ("G387_B_GroupMovementBlockedByWallStairsPitFakeWallFluxcageTeleporter",GOLD,f_m2),
 ("G388_T_GroupMovementBlockedByGroupThing",GOLD,f_m2),
 ("G389_B_GroupMovementBlockedByDoor",GOLD,f_m2),
 ("G390_B_GroupMovementBlockedByParty",GOLD,f_m2),
 ("",FG,f_s),
 ("The tests, in order: MovementTicks == C255_IMMOBILE (only the Black Flame); off the map, a wall,",FG,f_s),
 ("stairs, an open pit unless the creature levitates, an unopened fake wall; a Fluxcage, but only",FG,f_s),
 ("for an archenemy; an open teleporter whose scope includes creatures and whose target map does not",FG,f_s),
 ("allow this one, but only if M59_WARINESS >= 10; the party's own square; a door closed higher than",FG,f_s),
 ("M51_HEIGHT unless the creature is non-material; and finally another group already standing there.",FG,f_s),
 ("",FG,f_s),
 ("Wariness >= 10 is met by %s - the only"%", ".join(G.SHORT[k] for k in range(27) if G.CI[k]['wariness']>=10),GOLD,f_s),
 ("creatures in the game that will not walk into a teleporter that would strand them.",GOLD,f_s),
 ("",FG,f_s),
 ("G384_ac_GroupMovementTestedDirections caches which of the four have already been tried this tick,",FG,f_s),
 ("so F203 - 'the first direction that works' - never tests the same one twice.",FG,f_s)])

# ============================================================ column C
y=sy+SH+34
d.text((CC,y),"C  -  the ray, and what it leaves",fill=FG,font=f_sh); y+=34
y=box(CC,y,CW,"F199: walk back from the party to the creature",GREEN,[
 ("The cone says a square is in front of the creature. F199 then walks the line between the two",FG,f_s),
 ("squares backwards, from the party towards the creature, one step at a time, and asks a callback",FG,f_s),
 ("whether each square blocks. It never tests either endpoint.",FG,f_s),
 ("",FG,f_s),
 ("C = ((dominantAxisDelta) << 6) / otherAxisDelta       /* the ideal slope, x64 */",BLUE,f_m2),
 ("A = |slope(step in x) - C| ;  B = |slope(step in y) - C| ;",BLUE,f_m2),
 ("if (A < B) pathX += xstep; else pathY += ystep;",BLUE,f_m2),
 ("if (blocked(pathX,pathY) && ((A != B) || blocked(pathX += xstep, pathY -= ystep)))",GREEN,f_m2),
 ("        return 0;",GREEN,f_m2),
 ("",FG,f_s),
 ("Fixed point, 6 fractional bits, no multiplication in the inner test. When the two candidate steps",FG,f_s),
 ("are equally good the line is exactly between two squares, and the sight squeezes through if",FG,f_s),
 ("either of them is open. On an exact diagonal a different branch runs: both orthogonal neighbours",FG,f_s),
 ("must be blocked to stop the ray, so creatures can see - and shoot - through a doorway corner.",FG,f_s),
 ("",FG,f_s),
 ("The callback is the whole difference between the two senses:",FG,f_s),
 ("",FG,f_s),
 ("   F197_GROUP_IsViewPartyBlocked    wall, unopened fake wall, or a door closed 3/4 or more",GOLD,f_m),
 ("                                    unless MASK0x0001_CREATURES_CAN_SEE_THROUGH is set",GOLD,f_m),
 ("   F198_GROUP_IsSmellPartyBlocked   wall or unopened fake wall - a door never blocks a smell",GOLD,f_m)])
y+=18

# demo map
mi,mg,bl,grp,seen,cone_n,disk=G.demo()
import statistics
MEDIAN=int(statistics.median(len(G.visible_squares(q)[0]) for q in G.GROUPS if not G.CI[q['type']]['sideAttack']))
_sr=G.CI[grp['type']]['sightRange']
AMBER=[(x,y) for x in range(mi['w']) for y in range(mi['h'])
       if 0<abs(x-grp['x'])+abs(y-grp['y'])<=_sr and G.visible(grp['direction'],grp['x'],grp['y'],x,y)
       and not bl(x,y) and (x,y) not in seen]
WALLCONE=sum(1 for x in range(mi['w']) for y in range(mi['h'])
       if 0<abs(x-grp['x'])+abs(y-grp['y'])<=_sr and G.visible(grp['direction'],grp['x'],grp['y'],x,y) and bl(x,y))
sr=G.CI[grp['type']]['sightRange']
DMY=y
DMH=560
d.rounded_rectangle([CC,y,CC+CW,y+DMH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((CC+15,y+11),"A real one: level %d, the %s at (%d,%d)"%(grp['level'],grp['short'],grp['x'],grp['y']),fill=ACC,font=f_h)
CSZ=33
x0=max(0,grp['x']-sr-1); x1=min(mi['w'],grp['x']+sr+2)
y0=max(0,grp['y']-sr-1); y1=min(mi['h'],grp['y']+sr+2)
gx0=CC+30; gy0=y+56
for gy in range(y0,y1):
    for gx in range(x0,x1):
        X=gx0+(gx-x0)*CSZ; Y=gy0+(gy-y0)*CSZ
        man=abs(gx-grp['x'])+abs(gy-grp['y'])
        incone=man<=sr and man>0 and G.visible(grp['direction'],grp['x'],grp['y'],gx,gy)
        if (gx,gy)==(grp['x'],grp['y']): col=(120,120,140)
        elif bl(gx,gy): col=(62,52,52)
        elif (gx,gy) in seen: col=(70,150,92)
        elif incone: col=(140,110,58)
        elif man<=sr: col=(46,46,56)
        else: col=(30,30,38)
        d.rectangle([X,Y,X+CSZ-2,Y+CSZ-2],fill=col)
        if bl(gx,gy): d.rectangle([X,Y,X+CSZ-2,Y+CSZ-2],outline=(96,84,84),width=1)
cim=front_img(grp['type'],1,(120,120,140))
_m=CSZ-6
if max(cim.width,cim.height)>_m:
    _s=_m/max(cim.width,cim.height); cim=cim.resize((max(1,int(cim.width*_s)),max(1,int(cim.height*_s))),Image.NEAREST)
im.paste(cim,(gx0+(grp['x']-x0)*CSZ+(CSZ-2-cim.width)//2, gy0+(grp['y']-y0)*CSZ+(CSZ-2-cim.height)//2))
lx=gx0+(x1-x0)*CSZ+30; ly=gy0+4
for col,lab in [((70,150,92),"visible: in the cone, in range, and the ray got through"),
                ((140,110,58),"in the cone and in range, but the ray hit something"),
                ((62,52,52),"wall, closed door or unopened fake wall - blocks the ray"),
                ((46,46,56),"open, within sight range, but behind the creature"),
                ((30,30,38),"out of range")]:
    d.rectangle([lx,ly+3,lx+22,ly+21],fill=col); d.text((lx+32,ly+2),lab,fill=FG,font=f_s); ly+=28
ly+=14
for t,c,f in [("sight range %d, facing %s"%(sr,G.DIRNAME[grp['direction']]),GOLD,f_b),
   ("",FG,f_s),
   ("   %3d squares within Manhattan range %d"%(disk,sr),DIM,f_m),
   ("   %3d of them inside the facing cone"%cone_n,GOLD,f_m),
   ("   %3d still visible once the walls are traced"%len(seen),GREEN,f_m),
   ("",FG,f_s),
   ("Across every directional group in the dungeon the",FG,f_s),
   ("median is %d squares. Half the monsters in Dungeon"%MEDIAN,FG,f_s),
   ("Master can see %s squares or fewer."%("three" if MEDIAN==3 else str(MEDIAN)),FG,f_s),
   ("",FG,f_s),
   ("Of the %d squares the cone keeps, %d are wall and %d are"%(cone_n,WALLCONE,len(AMBER)),FG,f_s),
   ("the amber pair at the top right: open floor, in range, in",FG,f_s),
   ("front of it - and one wall corner on the way is enough.",FG,f_s)]:
    d.text((lx,ly),t,fill=c,font=f); ly+= 19 if f is f_m else 18
y=DMY+DMH+18

# creature sight table
rows=[]
for k in range(27):
    ci=G.CI[k]
    fl=[]
    if ci['sideAttack']: fl.append("all-round")
    if ci['nightVision']: fl.append("night")
    if ci['seeInvisible']: fl.append("see-invis")
    rows.append((k,ci,", ".join(fl)))
TH=72+len(rows)*26+5*18+18
d.rounded_rectangle([CC,y,CC+CW,y+TH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((CC+15,y+11),"Every creature's senses  -  CREATURE_INFO.Ranges and .Attributes",fill=ACC,font=f_h)
yy=y+50
d.text((CC+80,yy),"creature",fill=DIM,font=f_m)
d.text((CC+330,yy),"sight",fill=DIM,font=f_m); d.text((CC+400,yy),"smell",fill=DIM,font=f_m)
d.text((CC+472,yy),"attack",fill=DIM,font=f_m); d.text((CC+552,yy),"wary",fill=DIM,font=f_m)
d.text((CC+625,yy),"sees",fill=DIM,font=f_m)
yy+=22
for k,ci,fl in rows:
    ii=front_img(k,1,BOXBG)
    _m=max(ii.width,ii.height)
    if _m<=12: ii=ii.resize((ii.width*2,ii.height*2),Image.NEAREST); _m*=2
    if _m>24:
        _s=24/_m; ii=ii.resize((max(1,int(ii.width*_s)),max(1,int(ii.height*_s))),Image.NEAREST)
    im.paste(ii,(CC+22+ (40-ii.width)//2, yy+max(0,(24-ii.height)//2)))
    d.text((CC+80,yy+4),G.SHORT[k],fill=FG,font=f_s)
    mv="imm" if ci['movementTicks']==255 else str(ci['movementTicks'])
    d.text((CC+336,yy+4),str(ci['sightRange']),fill=GREEN if ci['sightRange']>=5 else FG,font=f_m)
    d.text((CC+406,yy+4),str(ci['smellRange']),fill=GOLD if ci['smellRange']>=4 else FG,font=f_m)
    d.text((CC+478,yy+4),str(ci['attackRange']),fill=RED if ci['attackRange']>1 else FG,font=f_m)
    d.text((CC+558,yy+4),str(ci['wariness']),fill=FG,font=f_m)
    d.text((CC+625,yy+4),fl,fill=CYAN,font=f_s)
    yy+=26
yy+=8
for t in ["F200 subtracts G304_i_DungeonViewPaletteIndex >> 1 from the sight range unless the creature has night vision. That index is the",
          "party's own light level - 0 with torches blazing, 5 in the dark - so walking around lit lets every ordinary monster see you two",
          "squares further than walking in the dark does. The ten night-vision creatures are unaffected either way.",
          "Five creatures ignore the cone entirely (MASK0x0004_SIDE_ATTACK) and see the whole diamond: a Ghost with sight 3 sees all 24",
          "squares within three, while a Skeleton with the same 3 sees eleven."]:
    d.text((CC+22,yy),t,fill=DIM,font=f_s); yy+=18
y=y+TH+18

im.crop((0,0,W,y+20)).save("creature_groups.png")
print("creature_groups.png",(W,y+20))
