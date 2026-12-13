import sys, os, struct, collections, math
sys.path.insert(0,"../decomp/tools")
from PIL import Image, ImageDraw, ImageFont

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
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True); f_m3=F(15,mono=True)

IMW,IMH=3400,1850
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the timeline and events",fill=FG,font=f_t)
d.text((40,72),"467 event slots, a binary heap to order them, and a clock that ticks eleven vertical blanks at a time. Everything that happens later happens here.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

CA,CB,CC=40,1180,2320; CW=1060
# ---------------------------------------------------------------- A: struct
y1=118
d.text((CA,y1),"An event is twelve bytes and three unions",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("typedef struct {",BLUE,f_m),
 ("        long Map_Time;                     /* map index in bits 31-24, time in bits 23-0 */",BLUE,f_m),
 ("        union { struct { unsigned char Type; unsigned char Priority; } A;",BLUE,f_m),
 ("                unsigned int Type_Priority;         /* compared as one word when times tie */",BLUE,f_m),
 ("        } A;",BLUE,f_m),
 ("        union { struct { unsigned char MapX; unsigned char MapY; } Location;",BLUE,f_m),
 ("                int MapXY; int Attack; int Defense; int LightPower;",VIOLET,f_m),
 ("                THING Slot; char SlotOrdinal;",VIOLET,f_m),
 ("        } B;",BLUE,f_m),
 ("        union { struct { unsigned char Cell; unsigned char Effect; } A;",BLUE,f_m),
 ("                struct { unsigned int MapX :5; MapY :5; Direction :2; StepEnergy :4; } Projectile;",VIOLET,f_m),
 ("                THING Slot; int SoundIndex; unsigned char Ticks;",VIOLET,f_m),
 ("        } C;",BLUE,f_m),
 ("} EVENT;",BLUE,f_m),
 ("",FG,f_s),
 ("Map and time share one long: M29_MAP is >> 24 and M30_TIME is & 0x00FFFFFF. Every event therefore",FG,f_s),
 ("belongs to a map, and F261 calls F173_DUNGEON_SetCurrentMap before processing it and again afterwards to",FG,f_s),
 ("put the party's map back - which is how a door on level 7 can close while you are standing on level 3.",GOLD,f_s),
 ("Fields B and C are reused for everything: a square location, a projectile's position and heading, a light",FG,f_s),
 ("power, a defence value, a sound index or a THING. The type byte is the only thing that says which.",FG,f_s)])
y1+=20
y1=box(CA,y1,CW,"The order events come out in - F234",ACC,[
 ("return (TIME(a) < TIME(b))",BLUE,f_m2),
 ("    || (TIME(a) == TIME(b) && a->A.Type_Priority > b->A.Type_Priority)",BLUE,f_m2),
 ("    || (TIME(a) == TIME(b) && a->A.Type_Priority == b->A.Type_Priority && a <= b);",BLUE,f_m2),
 ("",FG,f_s),
 ("Earliest time wins. On a tie the HIGHER Type_Priority wins - and Type_Priority is the type byte and the",FG,f_s),
 ("priority byte compared as a single word, so the event TYPE is the high half of the comparison. A door",GOLD,f_s),
 ("event (10) always beats a corridor event (5) scheduled for the same tick, whatever the priority bytes say.",GOLD,f_s),
 ("The final tiebreak is the events' memory addresses, so the order is total and deterministic: the same save",FG,f_s),
 ("game replays identically.",FG,f_s)])
y1+=20
y1=box(CA,y1,CW,"F238 merges before it inserts",ACC,[
 ("Adding a square event of type 5 to 10 first walks the whole event pool looking for one that would",FG,f_s),
 ("collide, and quietly folds the new one into it:",FG,f_s),
 ("   same Map_Time, same square, another square event      -> overwrite its Effect, return that index",BLUE,f_m2),
 ("   same Map_Time, same square, a door ANIMATION event     -> flip a TOGGLE into the opposite of the",BLUE,f_m2),
 ("                                                             animation's effect, delete the animation",BLUE,f_m2),
 ("Adding a door animation looks the other way round, and adding a door DESTRUCTION deletes every door and",FG,f_s),
 ("door-animation event on that square outright.",FG,f_s),
 ("",FG,f_s),
 ("So two pressure pads that fire the same door on the same tick do not queue two events - the second one",GOLD,f_s),
 ("finds the first and replaces its effect. It is a hand-written coalescing pass, run linearly over the whole",GOLD,f_s),
 ("pool, every time an event is added.",GOLD,f_s)])

# ---------------------------------------------------------------- B: the heap
y2=118
d.text((CB,y2),"The timeline is a binary heap",fill=ACC,font=f_sh); y2+=34
HX=CB+20; HY=y2+16
d.rounded_rectangle([CB,y2,CB+CW,y2+300],8,fill=CARD,outline=BOXED,width=1)
NODES=[(0,520,40),(1,300,110),(2,740,110),(3,190,180),(4,410,180),(5,630,180),(6,850,180),
       (7,135,250),(8,245,250),(9,355,250),(10,465,250)]
POS={}
for i,x,y in NODES: POS[i]=(CB+x,HY+y)
for i,x,y in NODES:
    p=(i-1)>>1
    if i: d.line([POS[p][0],POS[p][1]+14,POS[i][0],POS[i][1]-14],fill=(100,102,112),width=2)
for i,x,y in NODES:
    cx,cy=POS[i]
    d.ellipse([cx-22,cy-16,cx+22,cy+16],fill=(40,40,50),outline=GOLD if i==0 else BOXED,width=2)
    d.text((cx-12,cy-8),"%d"%i,fill=GOLD if i==0 else FG,font=f_b)
d.text((CB+20,HY+2),"G371_pi_Timeline[] - array indices, heap order",fill=DIM,font=f_xs)
d.text((CB+20,HY+286),"parent = (i - 1) >> 1        children = 2i + 1 and 2i + 2        root = the next event to expire",fill=CYAN,font=f_m2)
y2+=316
y2=box(CB,y2,CW,None,FG,[
 ("G370_ps_Events[467]   the pool - Type == C00_EVENT_NONE marks a free slot",BLUE,f_m2),
 ("G371_pi_Timeline[467] the heap - indices into the pool, kept in chronological order",BLUE,f_m2),
 ("G372_ui_EventCount    how many are live      G373_ui_FirstUnusedEventIndex  free-slot hint",BLUE,f_m2),
 ("",FG,f_s),
 ("F236_pzzz_TIMELINE_FixChronology is the sift: it first tries to move the entry UP towards the root, and",FG,f_s),
 ("only if it did not move at all does it try to move it DOWN. That one function serves both insertion and",FG,f_s),
 ("deletion.",FG,f_s),
 ("F238 appends at G372_ui_EventCount and sifts up. F237 overwrites the hole with the last entry and sifts.",FG,f_s),
 ("F239 copies Timeline[0] out and deletes it. F240 just asks whether Timeline[0] has expired yet.",FG,f_s),
 ("A proper priority queue, hand-written in 1987.  The size is not a constant: STARTND2 sets it to 100 and",GOLD,f_s),
 ("then adds one slot for every GROUP, PROJECTILE and EXPLOSION record the dungeon will hold - 100 + 257 + 60",GOLD,f_s),
 ("+ 50 = 467 for Dungeon Master.  Every creature and every projectile is guaranteed a slot.",GOLD,f_s),
 ("",FG,f_s),
 ("F235_bzzz_TIMELINE_GetIndex finds an event's position by scanning every entry linearly - the heap is",FG,f_s),
 ("never asked where something is, so deletion is O(n) and only insertion and extraction are O(log n).",FG,f_s)])
y2+=20
y2=box(CB,y2,CW,"The clock",ACC,[
 ("The main loop increments G313_ul_GameTime once per iteration, and the loop will not go round until the",FG,f_s),
 ("player does something or the vertical-blank handler gives up waiting:",FG,f_s),
 ("   G318_i_WaitForInputMaximumVerticalBlankCount = 10;   /* 'every 11 vertical blank cycles' */",BLUE,f_m2),
 ("",FG,f_s),
 ("So a tick is eleven vertical blanks - about 0.22 seconds on a 50 Hz machine, four and a half ticks a",GOLD,f_s),
 ("second. Everything the game measures is in those ticks:",GOLD,f_s),
 ("   every    64 ticks   champion time effects - health, stamina, food, water, poison  (16 while asleep)",FG,f_m2),
 ("   every   300 ticks   the watchdog reschedules itself",FG,f_m2),
 ("   every   512 ticks   every torch in the party's hands loses one point of light power",FG,f_m2),
 ("        2500 ticks     the Yew Staff's LIGHT action, about nine minutes",FG,f_m2),
 ("       10000 ticks +   the LIGHT spell, about thirty-seven minutes at LO",FG,f_m2),
 ("",FG,f_s),
 ("Pressing Escape clears G301_B_GameTimeTicking, and the do-while at the bottom of the main loop then never",FG,f_s),
 ("exits until you press something - the clock simply stops. That is the whole pause mechanism.",FG,f_s)])

# ---------------------------------------------------------------- C: the events
y3=118
d.text((CC,y3),"Every event type",fill=ACC,font=f_sh); y3+=34
EV=[(-3,"create reaction event 29","GROUP",VIOLET),(-2,"create reaction event 30","GROUP",VIOLET),
    (-1,"create reaction event 31","GROUP",VIOLET),(0,"none - marks a free slot","",DIM),
    (1,"door animation","F241",BLUE),(2,"door destruction","F243",BLUE),
    (5,"square: corridor","F245",GREEN),(6,"square: wall","F248",GREEN),
    (7,"square: fake wall","F242",GREEN),(8,"square: teleporter","F250",GREEN),
    (9,"square: pit","F251",GREEN),(10,"square: door","F244",GREEN),
    (11,"enable champion action","F253 + F259",GOLD),(12,"hide damage received","F254",GOLD),
    (13,"VI ALTAR rebirth","F255",GOLD),(20,"play sound","F064",DIM),
    (22,"copy protection","F210",RED),(24,"remove fluxcage","inline",DIM),
    (25,"explosion","F220",BLUE),(29,"group reaction: danger on square","F209",VIOLET),
    (30,"group reaction: hit by projectile","F209",VIOLET),
    (31,"group reaction: party is adjacent","F209",VIOLET),
    (32,"update aspect: group","F209",VIOLET),(33,"update aspect: creature 0","F209",VIOLET),
    (34,"update aspect: creature 1","F209",VIOLET),(35,"update aspect: creature 2","F209",VIOLET),
    (36,"update aspect: creature 3","F209",VIOLET),(37,"update behavior: group","F209",VIOLET),
    (38,"update behavior: creature 0","F209",VIOLET),(39,"update behavior: creature 1","F209",VIOLET),
    (40,"update behavior: creature 2","F209",VIOLET),(41,"update behavior: creature 3","F209",VIOLET),
    (48,"move projectile, ignore impacts","F219",CYAN),(49,"move projectile","F219",CYAN),
    (53,"watchdog","F256",RED),(60,"move group, silent","F252",VIOLET),
    (61,"move group, audible","F252",VIOLET),(65,"enable group generator","F246",VIOLET),
    (70,"light","F257",GOLD),(71,"invisibility","inline",GOLD),
    (72,"champion shield","inline",GOLD),(73,"thieves eye","inline",GOLD),
    (74,"party shield","inline",GOLD),(75,"poison champion","F322",GOLD),
    (77,"spellshield","inline",GOLD),(78,"fireshield","inline",GOLD),
    (79,"footprints","inline",GOLD)]
lines=[("  #   name                                  processed by",DIM,f_m2)]
for n,nm,fn,col in EV:
    lines.append(("%3d   %-37s %s"%(n,nm,fn),col,f_m2))
y3=box(CC,y3,CW,None,FG,lines)


BY=max(y1,y2,y3)+40
d.text((CA,BY),"One turn of the main loop",fill=ACC,font=f_sh)
e1=box(CA,BY+34,CW,None,FG,[
 (" 1   draw the dungeon view, unless an inventory is open or the party is asleep",FG,f_s),
 (" 2   play any pending sound, apply and draw pending damage and wounds",FG,f_s),
 (" 3   if the party is dead, return - the main loop is the only place that check is made",GOLD,f_s),
 (" 4   G313_ul_GameTime++",BLUE,f_m2),
 (" 5   every 512 ticks, decrease every torch's light power",FG,f_s),
 (" 6   decrement FreezeLifeTicks; refresh the action area",FG,f_s),
 (" 7   every 64 ticks (16 while asleep) apply champion time effects",FG,f_s),
 (" 8   decrement DisabledMovementTicks and ProjectileDisabledMovementTicks",FG,f_s),
 (" 9   clear expired rows in the message area",FG,f_s),
 ("10   if (G374_l_WatchdogTime < G313_ul_GameTime) DisplayErrorAndStop(C60_ERROR_EVENT_PROCESSING_STOPPED)",RED,f_m2),
 ("11   wait for a keypress, a mouse command, or eleven vertical blanks - then go round again",FG,f_s),
 ("",FG,f_s),
 ("F261_hzzz_TIMELINE_Process is not in that list. It is called from the command processor and from every",FG,f_s),
 ("place that advances the world, and it drains the heap in a while loop until the root has not expired:",FG,f_s),
 ("while (F240_IsFirstEventExpired()) { F239_ExtractFirstEvent(&e); SetCurrentMap(MAP(e.Map_Time)); ...switch... }",BLUE,f_m2),
 ("Events processed inside that loop can add more events, and if they expire immediately the loop keeps going.",FG,f_s)])
e1+=20
e1=box(CA,BY+34+ (e1-BY-34) + 20,CW,"The watchdog",ACC,[
 ("VOID F256_xxxx_TIMELINE_ProcessEvent53_Watchdog() {",BLUE,f_m2),
 ("        Event.A.A.Type = C53_EVENT_WATCHDOG;",BLUE,f_m2),
 ("        Event.Map_Time = G374_l_WatchdogTime = G313_ul_GameTime + 300;",BLUE,f_m2),
 ("        F238_AddEvent(&Event);  }",BLUE,f_m2),
 ("",FG,f_s),
 ("The one event that schedules itself. It is created once at F233_TIMELINE_Initialize and every time it",FG,f_s),
 ("fires it puts another one 300 ticks ahead - so the timeline is never empty, and G374_l_WatchdogTime is",FG,f_s),
 ("always a little over a minute in the future.",FG,f_s),
 ("The main loop compares that deadline against the clock every single tick. If event processing has stalled",GOLD,f_s),
 ("for more than 300 ticks the game does not limp on: it stops with C60_ERROR_EVENT_PROCESSING_STOPPED.",GOLD,f_s),
 ("Its Map_Time carries whatever map index happened to be in the top byte, and it never reads it.",FG,f_s)])

d.text((CB,BY),"Odd corners",fill=ACC,font=f_sh)
e2=box(CB,BY+34,CW,None,FG,[
 ("The pool is allocated once at startup and never grows. BUG0_18: in the 1.0 and 1.1 releases F238 simply",RED,f_s),
 ("returns 0 when they are all in use, and the event is silently dropped - a projectile freezes in the air,",RED,f_s),
 ("an explosion never clears, a Light spell never expires, a champion's action icon stays greyed out for",RED,f_s),
 ("ever. Version 1.2 replaced the silent drop with C45_ERROR_TIMELINE_FULL and a full stop.",RED,f_s),
 ("",FG,f_s),
 ("BUG0_02: time is 24 bits inside the 32-bit Map_Time, so it wraps at 16777216 ticks - roughly 1000 hours",RED,f_s),
 ("of play. Past that, events scheduled for the future land in the past and expire at once; and when the",RED,f_s),
 ("clock passes 16777200 the watchdog reschedules itself to tick 284, expires immediately, and F261 spins",RED,f_s),
 ("on the same event for ever. The game hangs.",RED,f_s),
 ("",FG,f_s),
 ("Event type 0 is not an event: it is the marker for a free slot in the pool, which is why F237 deletes an",FG,f_s),
 ("event by writing C00_EVENT_NONE into its type and why F238 scans for the next free slot by looking for",FG,f_s),
 ("that same value.",FG,f_s),
 ("",FG,f_s),
 ("Types -1, -2 and -3 are never stored in the timeline at all. They are passed to the group code as an",VIOLET,f_s),
 ("instruction to CREATE a reaction event of type 31, 30 or 29 - the party bumping into a group, a projectile",VIOLET,f_s),
 ("hitting one, or a poison cloud or closing door hurting one. The negative numbers exist so one parameter",VIOLET,f_s),
 ("can mean either 'here is an event type' or 'go and make one'.",VIOLET,f_s),
 ("",FG,f_s),
 ("Event 22 is pure copy protection: entering a new map schedules one two ticks ahead, and processing it",FG,f_s),
 ("reads sector 7 of the floppy and checks its fuzzy bits. Fail it and G330_i_StopExpiringEvents rises above",FG,f_s),
 ("1, F240 stops reporting expired events, and the whole timeline quietly freezes - no message, no crash,",GOLD,f_s),
 ("just a world where doors never finish opening.",GOLD,f_s),
 ("",FG,f_s),
 ("Thirteen of the forty-seven types are handled inline in F261's switch rather than by a function of their",FG,f_s),
 ("own - the spell timers mostly just decrement a counter in the PARTY structure and redraw a status box.",FG,f_s)])

im.save("timeline.png"); print("ok",im.size,"end",max(e1,e2))
