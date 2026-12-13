import sys, os, struct, collections, math
sys.path.insert(0,"../decomp/tools")
from PIL import Image, ImageDraw, ImageFont
import dmthings as T
b='DM v1.2 English/files/'
W=T.Walk(b+'DUNGEON.DAT',b+'GRAPHICS.DAT')
import dmgfx
from dmgfx import read_dat
items,st,un=read_dat(b+'GRAPHICS.DAT')
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
G559=raw(559)
CI=[]
for i in range(27):
    o=676+26*i
    attr,gi=struct.unpack_from('>2H',G559,o+2)
    mv,at,de,bh,ak,pa,dx=G559[o+6:o+13]
    rng,prop,res,anim,wp=struct.unpack_from('>5H',G559,o+14)
    CI.append(dict(i=i,attr=attr,mv=mv,at=at,rng=rng,prop=prop,anim=anim,
                   sight=rng&0xF,smell=(rng>>8)&0xF,atkrange=rng>>12,
                   fear=(prop>>4)&0xF,wary=prop>>12,
                   sideatk=(attr>>2)&1,levit=(attr>>5)&1,nonmat=(attr>>6)&1,
                   height=(attr>>7)&3,seeinv=(attr>>11)&1,night=(attr>>12)&1,arch=(attr>>13)&1))
CNAMES=['Giant Scorpion','Swamp Slime','Giggler','Wizard Eye','Pain Rat','Ruster','Screamer',
 'Rock pile','Ghost','Stone Golem','Mummy','Black Flame','Skeleton','Couatl','Vexirk',
 'Magenta Worm','Trolin','Giant Wasp','Animated Armour','Materializer','Water Elemental',
 'Oitu','Demon','Lord Chaos','Red Dragon','Lord Order','Grey Lord']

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
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(17,True)

IMW,IMH=3400,2010
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the creature AI",fill=FG,font=f_t)
d.text((40,72),"Four behaviours, one enormous function, and a monster that can see you better because you are carrying a torch.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h
def arrow(x1,y1,x2,y2,col,w=2):
    d.line([x1,y1,x2,y2],fill=col,width=w)
    a=math.atan2(y2-y1,x2-x1)
    for s in (-2.6,2.6): d.line([x2,y2,x2+12*math.cos(a+s),y2+12*math.sin(a+s)],fill=col,width=w)

CA,CB,CC=40,1180,2320; CW=1060
# ---------------------------------------------------------------- A
y1=118
d.text((CA,y1),"The state machine",fill=ACC,font=f_sh); y1+=34
d.rounded_rectangle([CA,y1,CA+CW,y1+430],8,fill=CARD,outline=BOXED,width=1)
NP={'WANDER':(CA+180,y1+80),'APPROACH':(CA+180,y1+250),'ATTACK':(CA+800,y1+250),'FLEE':(CA+800,y1+80)}
NC={'WANDER':BLUE,'APPROACH':CYAN,'ATTACK':RED,'FLEE':VIOLET}
NN={'WANDER':'0  WANDER','APPROACH':'7  APPROACH','ATTACK':'6  ATTACK','FLEE':'5  FLEE'}
def nd(k):
    x,y=NP[k]
    d.rounded_rectangle([x-96,y-30,x+96,y+30],10,fill=(40,40,50),outline=NC[k],width=3)
    d.text((x-72,y-11),NN[k],fill=NC[k],font=f_n)
for k in NP: nd(k)
arrow(CA+180,y1+112,CA+180,y1+216,CYAN)
d.text((CA+196,y1+140),"sees the party but is",fill=CYAN,font=f_xs)
d.text((CA+196,y1+154),"not in range to attack",fill=CYAN,font=f_xs)
arrow(CA+278,y1+238,CA+700,y1+238,RED)
d.text((CA+300,y1+214),"in attack range and on the same row or column",fill=RED,font=f_xs)
arrow(CA+700,y1+268,CA+278,y1+268,GOLD)
d.text((CA+300,y1+276),"danger on the square, reaction 29 - it moves away first",fill=GOLD,font=f_xs)
arrow(CA+270,y1+100,CA+712,y1+224,RED)
d.text((CA+360,y1+140),"the party bumps into it or attacks it",fill=RED,font=f_xs)
d.text((CA+360,y1+154),"in melee   (reaction 31)",fill=RED,font=f_xs)
arrow(CA+800,y1+216,CA+800,y1+114,VIOLET)
d.text((CA+816,y1+146),"frightened, hurt,",fill=VIOLET,font=f_xs)
d.text((CA+816,y1+160),"or it just stole",fill=VIOLET,font=f_xs)
d.text((CA+816,y1+174),"something",fill=VIOLET,font=f_xs)
arrow(CA+702,y1+62,CA+280,y1+62,BLUE)
d.text((CA+330,y1+36),"far enough away, or the fright wears off",fill=BLUE,font=f_xs)
d.text((CA+20,y1+320),"WANDER   moves toward the party if it can smell it, or follows its scent trail; otherwise moves at random",fill=BLUE,font=f_s)
d.text((CA+20,y1+344),"APPROACH moves toward the square where the party was last seen",fill=CYAN,font=f_s)
d.text((CA+20,y1+368),"ATTACK   casts if it is in range and lined up, otherwise closes for melee",fill=RED,font=f_s)
d.text((CA+20,y1+392),"FLEE     runs from its target square",fill=VIOLET,font=f_s)
y1+=446
y1=box(CA,y1,CW,None,FG,[
 ("Behaviours 1, 2, 3 and 4 do not exist. The reconstruction marks 2, 3 and 4 as C2_BEHAVIOR_USELESS and so",GOLD,f_s),
 ("on, and F209 still tests for them in four places - conditions that can never be true and that make the",GOLD,f_s),
 ("real logic read as something more complicated than it is.",GOLD,f_s),
 ("",FG,f_s),
 ("typedef struct {                         Behavior lives in the GROUP thing, which is saved with the",BLUE,f_m2),
 ("        int  GroupThingIndex;            dungeon. Everything else lives in an ACTIVE_GROUP, which only",BLUE,f_m2),
 ("        unsigned char Directions;        exists while the group is on the party's map - and which is NOT",BLUE,f_m2),
 ("        unsigned char Cells;             saved (BUG0_63: behaviours and directions are reinitialised when",BLUE,f_m2),
 ("        unsigned char LastMoveTime;      a saved game is loaded).",BLUE,f_m2),
 ("        unsigned char DelayFleeingFromTarget;",BLUE,f_m2),
 ("        unsigned char TargetMapX, TargetMapY;    /* where the party was last seen */",BLUE,f_m2),
 ("        unsigned char PriorMapX, PriorMapY;      /* where it came from */",BLUE,f_m2),
 ("        unsigned char HomeMapX, HomeMapY;",BLUE,f_m2),
 ("        unsigned char Aspect[4];         /* one per creature, bit 7 = is attacking */",BLUE,f_m2),
 ("} ACTIVE_GROUP;",BLUE,f_m2),
 ("",FG,f_s),
 ("The group's Cells byte packs two bits per creature, and the special value 255 means one creature centred",FG,f_s),
 ("on the whole square. Directions packs two bits per creature as well, so a group of four can face four ways.",FG,f_s)])

# ---------------------------------------------------------------- B
y2=118
d.text((CB,y2),"Seeing - F200_xxxx_GROUP_GetDistanceToVisibleParty",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("if (Party.Event71Count_Invisibility && !SEE_INVISIBLE) return 0;",BLUE,f_m2),
 ("if (SIDE_ATTACK) -> sees in all four directions, otherwise only where each creature is facing",BLUE,f_m2),
 ("sightRange = M54_SIGHT_RANGE(CreatureInfo->Ranges);",BLUE,f_m2),
 ("if (!NIGHT_VISION) sightRange -= G304_i_DungeonViewPaletteIndex >> 1;",BLUE,f_m2),
 ("if (distanceToParty > max(1, sightRange)) return 0;",BLUE,f_m2),
 ("return F199_GetDistanceBetweenUnblockedSquares(..., &F197_IsViewPartyBlocked);",BLUE,f_m2),
 ("",FG,f_s),
 ("G304_i_DungeonViewPaletteIndex is the dungeon brightness - 0 in full light, higher as it gets darker. So",GOLD,f_s),
 ("a creature without night vision sees FURTHER the brighter your torches are, and darkness genuinely hides",GOLD,f_s),
 ("you, down to a floor of one square. Carrying light is a trade.",GOLD,f_s),
 ("Every creature in the group looks in its own direction, and duplicate directions are only tested once.",FG,f_s),
 ("F197 blocks sight on walls, closed fake walls, and doors more than half shut whose DoorInfo does not have",FG,f_s),
 ("MASK0x0001_CREATURES_CAN_SEE_THROUGH.",FG,f_s)])
y2+=20
y2=box(CB,y2,CW,"Smelling - F201, and the scent trail",ACC,[
 ("if (!(smellRange = M55_SMELL_RANGE(info->Ranges))) return 0;",BLUE,f_m2),
 ("if (((smellRange + 1) >> 1) >= distanceToParty && unblockedPath(..., &F198_IsSmellPartyBlocked))",BLUE,f_m2),
 ("        return ordinal(primaryDirectionToParty);          /* smelled the party directly */",BLUE,f_m2),
 ("if ((scent = F315_CHAMPION_GetScentOrdinal(mapX, mapY))",BLUE,f_m2),
 ("    && (Party.ScentStrengths[scent-1] + random(4) > 30 - (smellRange << 1)))",BLUE,f_m2),
 ("        return ordinal(directionTowards(Party.Scents[scent].Location));   /* followed the trail */",BLUE,f_m2),
 ("",FG,f_s),
 ("A wandering creature that cannot see you can still find you two ways: by smelling you directly through",FG,f_s),
 ("half its smell range, or by standing on a square you have walked over recently and heading the way you",GOLD,f_s),
 ("went. The scent array it reads is exactly the one the FOOTPRINTS spell draws - the spell shows you what",GOLD,f_s),
 ("the monsters are already using.",GOLD,f_s),
 ("F198 blocks smell on walls and closed fake walls only: a closed door stops sight but not scent.",GOLD,f_s)])
y2+=20
y2=box(CB,y2,CW,"Moving - F202_xxxx_GROUP_IsMovementPossible",ACC,[
 ("A creature cannot step onto:  the edge of the map,  a wall,  a STAIRCASE (never, by any creature),",FG,f_s),
 ("an open pit unless it has LEVITATION,  a closed fake wall,  the party's square,  another group's square,",FG,f_s),
 ("or a door shut further than its own height allows:",FG,f_s),
 ("if (doorState > (door->Vertical ? M51_HEIGHT(attributes) : 1) && state != DESTROYED && !NON_MATERIAL)",BLUE,f_m2),
 ("",FG,f_s),
 ("Height is two bits, so a creature squeezes under a vertical door shut by up to its own height - and a",GOLD,f_s),
 ("horizontal door always has to be at a quarter or less, whatever the creature is. Non-material creatures",GOLD,f_s),
 ("ignore doors entirely.",GOLD,f_s),
 ("MovementTicks 255 means immobile: F202 returns FALSE before it looks at anything else.",FG,f_s),
 ("A creature with Wariness 10 or more refuses to walk into an open teleporter if it is not allowed on the",FG,f_s),
 ("destination map - the Vexirk, Materializer, Demon, Lord Chaos and Red Dragon.",FG,f_s),
 ("And the ARCHENEMY - Lord Chaos - is the only creature a FLUXCAGE blocks. F202 counts the cages around him",RED,f_s),
 ("as it tests each direction, which is exactly how the endgame trap is detected.",RED,f_s)])

# ---------------------------------------------------------------- C
y3=118
d.text((CC,y3),"Attacking - F207_xxxx_GROUP_IsCreatureAttacking",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("The target cell is worked out from the attacker's own cell and the direction to the party, so a creature",FG,f_s),
 ("on the left attacks the champion on the left. A single centred creature picks one of the two front cells",FG,f_s),
 ("at random.",FG,f_s),
 ("If M56_ATTACK_RANGE > 1 and either the party is more than one square away or a coin comes up heads, the",FG,f_s),
 ("creature casts instead of striking:",FG,f_s),
 ("   VEXIRK, LORD CHAOS   half the time a FIREBALL; otherwise one of HARM NON-MATERIAL, LIGHTNING BOLT,",VIOLET,f_m2),
 ("                        POISON CLOUD or OPEN DOOR, picked at random",VIOLET,f_m2),
 ("   SWAMP SLIME          SLIME",VIOLET,f_m2),
 ("   WIZARD EYE           LIGHTNING BOLT, but one time in eight OPEN DOOR",VIOLET,f_m2),
 ("",FG,f_s),
 ("   MATERIALIZER         half POISON CLOUD, half FIREBALL",VIOLET,f_m2),
 ("   DEMON, RED DRAGON    FIREBALL",VIOLET,f_m2),
 ("",FG,f_s),
 ("So a Vexirk can throw a door open at you, and a Wizard Eye will occasionally do it by accident - the same",GOLD,f_s),
 ("explosion the ZO spell fires. Nothing in the game tells the player that a monster just cast ZO.",GOLD,f_s),
 ("",FG,f_s),
 ("kinetic = (Attack >> 2) + 1;  kinetic += random(kinetic);  kinetic += random(kinetic);",BLUE,f_m2),
 ("F212_PROJECTILE_Create(thing, ..., bounded(20, kinetic, 255), CreatureInfo->Dexterity, 8);",BLUE,f_m2),
 ("A creature's spell is aimed with its DEXTERITY and always flies at step energy 8.",FG,f_s),
 ("",FG,f_s),
 ("In melee, a creature with MASK0x0010_ATTACK_ANY_CHAMPION picks a random living champion; everything else",FG,f_s),
 ("hits whoever is standing in the target cell, and gives up if that cell is empty. A GIGGLER does not attack",FG,f_s),
 ("at all - F193_GROUP_StealFromChampion runs instead, and the Giggler then flees.",GOLD,f_s)])
y3+=20
y3=box(CC,y3,CW,"Fear - F401_xxxx_MENUS_IsGroupFrightenedByAction",ACC,[
 ("frightAmount is 3 for WAR CRY, 6 for BRANDISH and BLOW HORN, 7 for CALM and 12 for CONFUSE, plus the",FG,f_s),
 ("champion's INFLUENCE skill level, tested against the creature's M57 fear resistance.",FG,f_s),
 ("A frightened group switches to FLEE. So does a Giggler the moment it has stolen something, and so does a",FG,f_s),
 ("creature that survives enough damage.",FG,f_s),
 ("CONFUSE is the strongest fright in the game and it comes from the STAFF OF CLAWS - which is also the only",GOLD,f_s),
 ("weapon that offers it.",GOLD,f_s)])
y3+=20
y3=box(CC,y3,CW,"How often a creature thinks",ACC,[
 ("Events 32-36 update a group's or one creature's ASPECT; events 37-41 update its BEHAVIOUR. Event 32 and 37",FG,f_s),
 ("act on the whole group, 33-36 and 38-41 on one creature each - and those only while the group is attacking.",FG,f_s),
 ("Event.Priority = 255 - CreatureInfo->MovementTicks;",BLUE,f_m2),
 ("so the fastest creatures are processed first when several act on the same tick.",GOLD,f_s),
 ("",FG,f_s),
 ("Off the party's map only events 32, 33, 37 and 38 are processed at all, the group just shuffles in a random",FG,f_s),
 ("direction, and the next event is scheduled",FG,f_s),
 ("   max(abs(currentMap - partyMap) << 4, MovementTicks << 1)",BLUE,f_m2),
 ("ticks away - so a group ten levels from you thinks once every 160 ticks instead of every few. In the 1.0",FG,f_s),
 ("and 1.1 releases it was a flat max(10, MovementTicks << 1).",FG,f_s),
 ("",FG,f_s),
 ("Reactions are not timeline events. Types -1, -2 and -3 are passed to the same function, which schedules a",FG,f_s),
 ("real event 31, 30 or 29 after a delay: one tick for 'party is adjacent', and for the other two",FG,f_s),
 ("   ((MovementTicks + 2) >> 2) - ticksSinceLastMove,",BLUE,f_m2),
 ("floored at 1 - a slow creature reacts slowly, and one that has only just moved reacts more slowly still.",GOLD,f_s)])


BY=max(y1,y2,y3)+40
d.text((CA,BY),"What every creature brings to it - the AI fields of CREATURE_INFO",fill=ACC,font=f_sh)
rows=[("  #  creature            move  atk  sight smell range  fear  wary  height   flags",DIM,f_m)]
FL=[('sideatk','sees all round'),('night','night vision'),('seeinv','sees invisible'),
    ('levit','levitates'),('nonmat','non-material'),('arch','archenemy')]
for c in CI:
    fl=", ".join(n for k,n in FL if c[k])
    rows.append(("%3d  %-20s %4s %4d %5d %5d %5d %5d %5d %6d    %s"%(
        c['i'],CNAMES[c['i']],"imm" if c['mv']==255 else c['mv'],c['at'],c['sight'],c['smell'],
        c['atkrange'],c['fear'],c['wary'],c['height'],fl),
        GOLD if c['arch'] else (VIOLET if c['atkrange']>1 else FG),f_m2))
e1=box(CA,BY+34,2200,None,FG,rows+[
 ("",FG,f_s),
 ("move is MovementTicks - 'imm' is 255, immobile. atk is AttackTicks. sight, smell and range are the three",FG,f_s),
 ("nibbles of Ranges; fear is M57 and wary is M59 out of Properties.",FG,f_s),
 ("Nine creature types have an attack range above 1 and can therefore cast: the Swamp Slime, Wizard Eye,",VIOLET,f_s),
 ("Vexirk, Materializer, Demon, Lord Chaos, Red Dragon, Lord Order and Grey Lord. Everything else has to",VIOLET,f_s),
 ("close to melee. Wariness 10 or more is what makes a creature refuse a teleporter it is not allowed through.",FG,f_s),
 ("BUG0_13  Lord Order and Grey Lord can cast, and F207's switch has no case for either of them - the",RED,f_s),
 ("projectile variable is left uninitialised and the game may crash. It never happens in Dungeon Master,",RED,f_s),
 ("because neither creature is placed anywhere in the dungeon.",RED,f_s)])
im.save("creature_ai.png"); print("ok",im.size,"end",e1)
