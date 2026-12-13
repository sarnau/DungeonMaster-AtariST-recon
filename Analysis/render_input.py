import sys, os, struct, collections
exec(open("input_data.py").read())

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
FAMCOL={"slot":CYAN,"move":GREEN,"inventory":GOLD,"spell":VIOLET,"action":ORANGE,
        "dialog":PINK,"icon":BLUE,"leader":GOLD,"other":(190,192,205)}

SHORTMAP={1:"TURN L",2:"TURN R",3:"FWD",4:"RIGHT",5:"BACK",6:"LEFT",11:"CLOSE",
 80:"DUNGEON VIEW",81:"PANEL",83:"INV LEADER",100:"SPELL AREA",111:"ACTION AREA",
 140:"SAVE",145:"SLEEP",146:"WAKE UP",147:"FREEZE",148:"UNFREEZE",70:"MOUTH",71:"EYE"}
def SHORT(c,nm):
    if c in SHORTMAP: return SHORTMAP[c]
    if 7<=c<=10:   return "INV %d"%(c-7)
    if 12<=c<=15:  return "STATUS %d"%(c-12)
    if 16<=c<=19:  return "LEADER %d"%(c-16)
    if 125<=c<=128:return "ICON"
    if 20<=c<=65:  return ""
    if 210<=c<=213:return "CHOICE %d"%(c-209)
    return nm.replace("CLICK_IN_","").replace("CLICK_ON_","")

IMW,IMH=3400,3100
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the input and command system",fill=FG,font=f_t)
d.text((40,72),"Every click and every keypress is resolved against a table of screen rectangles held in graphic 561, turned into a small integer, and queued.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- the screen map
S=3
def screenmap(px,py,tables,caption,label=True):
    """draw a 320x200 schematic at scale S with every mouse box of `tables` overlaid"""
    ov=Image.new('RGBA',(320*S,200*S),(0,0,0,0)); od=ImageDraw.Draw(ov)
    d.rectangle([px,py,px+320*S,py+200*S],fill=(24,24,30),outline=BOXED,width=2)
    for nm,x1,y1,x2,y2 in REGIONS:
        d.rectangle([px+x1*S,py+y1*S,px+x2*S,py+y2*S],fill=(34,34,42),outline=(60,60,72))
        d.text((px+x1*S+5,py+y1*S+3),nm,fill=(96,98,112),font=f_xs)
    for tname,t in tables:
        right = "secondary" in tname
        for e in t:
            if not e['cmd']: continue
            c=FAMCOL[family(e['name'])]
            X1,Y1,X2,Y2=px+e['x1']*S,py+e['y1']*S,px+e['x2']*S,py+e['y2']*S
            if e['btn']==1:
                od.rectangle([e['x1']*S,e['y1']*S,e['x2']*S,e['y2']*S],outline=PINK+(255,),width=3)
            else:
                od.rectangle([e['x1']*S,e['y1']*S,e['x2']*S,e['y2']*S],fill=c+(58,),outline=c+(230,),width=1)
    im.paste(Image.alpha_composite(im.crop((px,py,px+320*S,py+200*S)).convert('RGBA'),ov).convert('RGB'),(px,py))
    if label:
        for tname,t in tables:
            for e in t:
                if not e['cmd'] or e['btn']==1: continue
                w=(e['x2']-e['x1'])*S; h=(e['y2']-e['y1'])*S
                if w<52 or h<18: continue
                nm=SHORT(e['cmd'],e['name'])
                tw=d.textlength(nm,font=f_xs)
                if tw<=w-4:
                    d.text((px+e['x1']*S+w/2-tw/2, py+e['y1']*S+h/2-7),nm,fill=(250,250,255),font=f_xs)
    d.text((px,py+200*S+8),caption,fill=ACC,font=f_h)

sy=112
d.rounded_rectangle([40,sy,3360,sy+766],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"Every clickable rectangle on the 320 x 200 screen, straight out of graphic 561 - filled boxes are left-button, pink outlines are right-button",fill=ACC,font=f_h)
IF=[t for t in MOUSE_TABLES if t[0].startswith("G447")]
MV=[t for t in MOUSE_TABLES if t[0].startswith("G448")]
IV=[t for t in MOUSE_TABLES if t[0].startswith("G449")]
screenmap(64,sy+52,IF+MV,"normal play:  primary G447 Interface  +  secondary G448 Movement")
screenmap(64+320*S+70,sy+52,IF+IV,"inventory open:  primary G447 Interface  +  secondary G449 ChampionInventory")
for px0 in (64, 64+320*S+70):
    hx=px0+0*S; hy=sy+52+198*S
    d.rectangle([hx-2,hy-2,hx+2*S+2,hy+2*S+2],outline=RED,width=3)
    d.line([hx+2*S+4,hy+S,hx+120,hy-30],fill=RED,width=2)
    d.text((px0+126,sy+52+198*S-44),"FREEZE_GAME, 2 x 2 pixels",fill=RED,font=f_b)

tx=64+2*(320*S)+150
d.text((tx,sy+56),"F358_xxxx_COMMAND_GetCommandFromMouseInput",fill=GOLD,font=f_b)
for i,l in enumerate([
  "while (command = mouseInput->Command) {",
  "        if ((x <= mouseInput->Box.X2) && (x >= mouseInput->Box.X1) &&",
  "            (y >= mouseInput->Box.Y1) && (y <= mouseInput->Box.Y2) &&",
  "            (buttonsStatus & mouseInput->Button)) break;",
  "        mouseInput++;",
  "}",
  "return command;"]):
    d.text((tx,sy+80+i*19),l,fill=BLUE,font=f_m)
d.text((tx,sy+230),"A linear scan, first match wins, terminated by a zero Command. There is no",fill=FG,font=f_s)
d.text((tx,sy+250),"z-order and no hit-testing tree - just an ordered list of rectangles, and the",fill=FG,font=f_s)
d.text((tx,sy+270),"primary table is always searched before the secondary one.",fill=FG,font=f_s)
d.text((tx,sy+300),"%d rectangles across %d tables, %d left-button and %d right-button, covering"%(
    sum(len([e for e in t if e['cmd']]) for _,t in MOUSE_TABLES),len(MOUSE_TABLES),
    sum(1 for _,t in MOUSE_TABLES for e in t if e['btn']==2),
    sum(1 for _,t in MOUSE_TABLES for e in t if e['btn']==1)),fill=GOLD,font=f_s)
d.text((tx,sy+320),"%d of the %d defined commands. The only one no table produces is"%(
    len({e['cmd'] for _,t in MOUSE_TABLES for e in t if e['cmd']} | {e['cmd'] for _,t in KB_TABLES for e in t if e['cmd']}),len(CMD)),fill=GOLD,font=f_s)
d.text((tx,sy+340),"C000_COMMAND_NONE, which is the terminator. No key rebinding, no modifiers, no repeat.",fill=GOLD,font=f_s)
d.text((tx,sy+366),"The whole keyboard - all fifteen bindings:",fill=GOLD,font=f_b)
yy=sy+390
for nm,t in KB_TABLES:
    d.text((tx,yy),nm,fill=DIM,font=f_b); yy+=19
    for e in t:
        if not e['cmd']: continue
        d.text((tx+18,yy),"%-30s %s"%(e['name'],keyname(e['code'])),fill=CYAN,font=f_m2); yy+=18
    yy+=6

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+766+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"Where a click comes from",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("S075_aaak_MOUSE_Exception70Handler_IKBD_MIDI_MouseStatus:",BLUE,f_m),
 ("        move.b  (A0),D0            /* mouse status from the IKBD controller */",BLUE,f_m),
 ("        andi.w  #0x0003,D0         /* bit 0 = right button, bit 1 = left button */",BLUE,f_m),
 ("        cmp.w   G588_i_MouseButtonsStatus(A4),D0",BLUE,f_m),
 ("        beq.s   T075_001           /* nothing changed */",BLUE,f_m),
 ("        jsr     S076_aaal_MOUSE_OnMouseButtonsStatusChange(PC)",BLUE,f_m),
 ("T075_001:",BLUE,f_m),
 ("        move.b  1(A0),D0           /* DeltaX, a signed byte of accumulated motion */",BLUE,f_m),
 ("        add.w   G589_i_MousePointerHotspotX(A4),D0    /* clamped to 0..319 */",BLUE,f_m),
 ("        move.b  2(A0),D0           /* DeltaY, clamped to 0..199 */",BLUE,f_m),
 ("",FG,f_s),
 ("Exception 70 is the Atari's IKBD packet interrupt. The handler is pure assembly, keeps the pointer",FG,f_s),
 ("position in two globals, and clamps it to the screen itself - there is no operating system mouse here.",FG,f_s),
 ("",FG,f_s),
 ("S076 is guarded by a test-and-set semaphore so a click is processed exactly once, and it only calls",FG,f_s),
 ("F359_hzzz_COMMAND_ProcessClick when a button goes DOWN. Releasing a button instead sets",GOLD,f_s),
 ("G332_B_StopPressingEye or G334_B_StopPressingMouth for the main loop to notice - which is why the eye",GOLD,f_s),
 ("and the mouth are the only two controls in the game that respond to being held.",GOLD,f_s)])
y1+=20

d.text((CA,y1),"The queue, and the interrupt that fills it",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("COMMAND G432_as_CommandQueue[5];   /* circular; holds at most 4 actual commands */",BLUE,f_m),
 ("int G433_i_CommandQueueFirstIndex;",BLUE,f_m),
 ("int G434_i_CommandQueueLastIndex = 4;",BLUE,f_m),
 ("BOOLEAN G435_B_CommandQueueLocked = TRUE;",BLUE,f_m),
 ("",BLUE,f_m),
 ("asm {   tas     G435_B_CommandQueueLocked(A4)",BLUE,f_m),
 ("        beq.s   T359_002        /* branch if the queue was NOT already being accessed */ }",BLUE,f_m),
 ("G436_B_PendingClickPresent = TRUE;    /* ...otherwise park the click and return */",BLUE,f_m),
 ("G437_i_PendingClickX = x;  G438_i_PendingClickY = y;  G439_i_...ButtonsStatus = buttons;",BLUE,f_m),
 ("return;",BLUE,f_m),
 ("",FG,f_s),
 ("A five-slot ring that can only ever hold four commands, written from an interrupt and read from the main",FG,f_s),
 ("loop. If the main loop happens to hold the lock, the click is not lost - it is stashed in four globals and",FG,f_s),
 ("replayed by F360_xxxx_COMMAND_ProcessPendingClick, which the main loop calls at every point where it",FG,f_s),
 ("releases the lock. Exactly one click can be pending.",FG,f_s),
 ("",FG,f_s),
 ("BUG0_73: the 68000 tas instruction operates on the MOST significant byte of the word, while every C",RED,f_s),
 ("assignment to G435_B_CommandQueueLocked writes the LEAST significant byte. The lock does not actually",RED,f_s),
 ("exclude anything. If a mouse interrupt lands inside F361_nzzz_COMMAND_ProcessKeyPress between choosing",RED,f_s),
 ("the queue slot and writing it, both commands go to the same slot and the click is overwritten.",RED,f_s)])
y1+=20

d.text((CA,y1),"Discarding input",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("VOID F357_qzzz_COMMAND_DiscardAllInput()",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        while (Cconis()) { Crawcin(); }        /* read and throw away every pending key */",BLUE,f_m),
 ("        G435_B_CommandQueueLocked = TRUE;",BLUE,f_m),
 ("        G433_i_CommandQueueFirstIndex = 0;",BLUE,f_m),
 ("        G434_i_CommandQueueLastIndex = 4;      /* first + 1 == last -> empty */",BLUE,f_m),
 ("        G435_B_CommandQueueLocked = FALSE;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Called whenever the input context changes - falling asleep, waking up, freezing, unfreezing, taking",FG,f_s),
 ("stairs, arriving on a new map, and every time a move is blocked. That last one is why holding a direction",GOLD,f_s),
 ("against a wall does not queue up a burst of steps that all fire the moment the wall opens.",GOLD,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"Four pointers are the entire input state",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("MOUSE_INPUT*    G441_ps_PrimaryMouseInput;",BLUE,f_m),
 ("MOUSE_INPUT*    G442_ps_SecondaryMouseInput;",BLUE,f_m),
 ("KEYBOARD_INPUT* G443_ps_PrimaryKeyboardInput;",BLUE,f_m),
 ("KEYBOARD_INPUT* G444_ps_SecondaryKeyboardInput;",BLUE,f_m),
 ("",FG,f_s),
 ("Changing what the game responds to means assigning four pointers. There is no state machine, no modal",FG,f_s),
 ("stack and no event routing - the tables ARE the modes:",FG,f_s),
 ("",FG,f_s),
 ("   context               primary mouse        secondary mouse       primary keyboard",DIM,f_m2),
 ("   normal play           G447 Interface       G448 Movement         G458 Interface",GOLD,f_m2),
 ("   inventory open        G447 Interface       G449 Inventory        G458 Interface",GOLD,f_m2),
 ("   party asleep          G450 PartySleeping   NULL                  G460 PartySleeping",GOLD,f_m2),
 ("   game frozen           G451 FrozenGame      NULL                  G461 FrozenGame",GOLD,f_m2),
 ("   entrance screen       G445 Entrance        NULL                  NULL",GOLD,f_m2),
 ("   after death           G446 RestartGame     NULL                  NULL",GOLD,f_m2),
 ("   a dialog box          G471..G478           NULL                  NULL",GOLD,f_m2),
 ("",FG,f_s),
 ("F358 returns C000_COMMAND_NONE for a NULL table, so a NULL secondary simply means 'nothing else is",FG,f_s),
 ("clickable'. Freezing the game is the clearest case: F380 saves all four pointers into four statics,",FG,f_s),
 ("installs the two-entry FrozenGame tables, and restores them on unfreeze.",FG,f_s),
 ("",FG,f_s),
 ("The secondary keyboard table is used for exactly one thing in the whole game: G459, the six movement",GOLD,f_s),
 ("keys. Everything else is primary.",GOLD,f_s)])
y2+=20

d.text((CB,y2),"Eight tables inside the viewport",fill=ACC,font=f_sh); y2+=34
SUB=[]
for nm,t in MOUSE_TABLES:
    if nm.startswith(("G452","G453","G454","G455","G456","G457")):
        n=len([e for e in t if e['cmd']])
        SUB.append(("   %-36s %2d entries"%(nm,n),GOLD,f_m2))
y2=box(CB,y2,CW,None,FG,[
 ("Six more tables are never installed as G441 or G442 at all. They are searched directly by the handler",FG,f_s),
 ("for a command that has already been dispatched - a second level of hit testing inside one rectangle:",FG,f_s),
 ("",FG,f_s)]+SUB+[
 ("",FG,f_s),
 ("C100_COMMAND_CLICK_IN_SPELL_AREA covers (233,42)-(319,73) as a single box, and",BLUE,f_m2),
 ("F370_xxxx_COMMAND_ProcessType100_ClickInSpellArea then runs F358 again against G454 to find out which",BLUE,f_m2),
 ("of the six rune boxes, CAST or RECANT was hit.",BLUE,f_m2),
 ("",FG,f_s),
 ("The same trick handles the action area (names or icons depending on what is drawn), the champion names",FG,f_s),
 ("and hand boxes in the status bar, the eight chest slots, and the resurrect / reincarnate panel. It keeps",FG,f_s),
 ("the always-scanned primary table down to sixteen entries.",FG,f_s)])
y2+=20

d.text((CB,y2),"And one that is not a table at all",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("if (G285_i_SquareAheadElement == C17_ELEMENT_DOOR_FRONT) { ...door button, or throw... }",BLUE,f_m),
 ("if (G415_B_LeaderEmptyHanded) {",BLUE,f_m),
 ("        for (viewCell = FRONT_LEFT; viewCell <= DOOR_BUTTON_OR_WALL_ORNAMENT; viewCell++)",BLUE,f_m),
 ("                if (F376_xxxx_COMMAND_IsPointInBox(G291_aauc_DungeonViewClickableBoxes[viewCell],",BLUE,f_m),
 ("                                                   x, y - 33)) { ...grab, or touch the wall... }",BLUE,f_m),
 ("        return;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("for (viewCell = FRONT_LEFT; viewCell <= BACK_LEFT; viewCell++)",BLUE,f_m),
 ("        if (F376_xxxx_COMMAND_IsPointInBox(&G462_as_Graphic561_Box_ObjectPiles[viewCell], x, y))",BLUE,f_m),
 ("                F374_..._DropLeaderHandObject(viewCell);",BLUE,f_m),
 ("",FG,f_s),
 ("C080_COMMAND_CLICK_IN_DUNGEON_VIEW is one rectangle covering the whole 224 x 136 viewport, and",FG,f_s),
 ("F377 unpicks it by hand. The boxes it tests are not fixed: G291_aauc_DungeonViewClickableBoxes is",GOLD,f_s),
 ("rebuilt by the renderer every frame from what is actually visible, so what you can click on depends on",GOLD,f_s),
 ("what was drawn. The four object-pile boxes in graphic 561 are fixed, though:",GOLD,f_s),
 ("",FG,f_s),
 ("   G462_as_Graphic561_Box_ObjectPiles = { " + ", ".join("(%d,%d)-(%d,%d)"%(b[0],b[2],b[1],b[3]) for b in OBJECTPILES[:2]) + ",",BLUE,f_m2),
 ("                                          " + ", ".join("(%d,%d)-(%d,%d)"%(b[0],b[2],b[1],b[3]) for b in OBJECTPILES[2:]) + " }",BLUE,f_m2),
 ("",FG,f_s),
 ("- front left, front right, back right, back left, in that order, and note they are stored as BOX_BYTE",FG,f_s),
 ("(four bytes) rather than BOX_WORD, in SCREEN coordinates, while the clickable boxes above them are in",FG,f_s),
 ("viewport coordinates and need the y - 33.",FG,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"F380 - the dispatcher",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("G435_B_CommandQueueLocked = TRUE;",BLUE,f_m),
 ("if (queue empty) { unlock; F360_ProcessPendingClick(); return; }",BLUE,f_m),
 ("command = G432_as_CommandQueue[G433_i_CommandQueueFirstIndex].Command;",BLUE,f_m),
 ("if (command is a MOVE && (G310_i_DisabledMovementTicks || projectile block))",BLUE,f_m),
 ("        { unlock; F360_ProcessPendingClick(); return; }     /* leave it in the queue */",BLUE,f_m),
 ("x = ...X;  y = ...Y;  advance first index;  unlock;  F360_ProcessPendingClick();",BLUE,f_m),
 ("if (command == TURN_RIGHT || command == TURN_LEFT)   F365(...);",BLUE,f_m),
 ("if (command >= MOVE_FORWARD && command <= MOVE_LEFT) F366(...);",BLUE,f_m),
 ("if (command >= CLICK_IN_CHAMPION_0_STATUS_BOX && ... <= ..._3_...) F367(...);",BLUE,f_m),
 ("if (command >= CLICK_ON_SLOT_BOX_08 && command <= CLICK_ON_SLOT_BOX_45) F302(...);",BLUE,f_m),
 ("... twenty more range tests, in a flat if-chain ...",BLUE,f_m),
 ("",FG,f_s),
 ("One long chain of range tests. The command numbering is the dispatch table: the four status boxes are",FG,f_s),
 ("12..15, the four champion icons 125..128, the thirty-eight slot boxes 20..65, the four dialog choices",FG,f_s),
 ("210..213 - each contiguous run is one if with a subtraction to recover the index.",FG,f_s),
 ("",FG,f_s),
 ("A blocked move is the only command that is examined and then LEFT in the queue, so it fires the moment",GOLD,f_s),
 ("G310_i_DisabledMovementTicks reaches zero. Everything else is consumed whether or not it does anything.",GOLD,f_s),
 ("",FG,f_s),
 ("Three commands are gated on G299_ui_CandidateChampionOrdinal - the inventory of a champion still in his",FG,f_s),
 ("mirror - and three on G411_i_LeaderIndex being a real champion.",FG,f_s)])
y3+=20

d.text((CC,y3),"The 2 x 2 pixel secret",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   G447_as_Graphic561_PrimaryMouseInput_Interface[14] =",DIM,f_m2),
 ("        { C147_COMMAND_FREEZE_GAME, { 0, 1, 198, 199 }, MASK0x0002_MOUSE_LEFT_BUTTON }",GOLD,f_m2),
 ("",FG,f_s),
 ("The last real entry in the always-active table is a four-pixel box in the very bottom-left corner of the",FG,f_s),
 ("screen, inside the message area, with no marking of any kind. Clicking it freezes the game exactly as",GOLD,f_s),
 ("Esc does. It is the only mouse target in Dungeon Master that is completely invisible.",GOLD,f_s),
 ("",FG,f_s),
 ("Two other entries are quietly generous rather than hidden: a right-click ANYWHERE in (0,33)-(319,199)",FG,f_s),
 ("is C083_COMMAND_TOGGLE_INVENTORY_LEADER, and while the party sleeps both buttons anywhere in the",FG,f_s),
 ("viewport wake it up. Right-clicking a champion's status box opens that champion's inventory - which is",FG,f_s),
 ("why the right-button boxes in the status bar are wider than the left-button ones next to them.",FG,f_s)])
y3+=20

d.text((CC,y3),"Structures",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("typedef struct {              typedef struct {            typedef struct {",BLUE,f_m),
 ("        int Command;                  int Command;                int X;",BLUE,f_m),
 ("        BOX_WORD Box;                 int Code;                   int Y;",BLUE,f_m),
 ("        int Button;           } KEYBOARD_INPUT;  /* 4 */          int Command;",BLUE,f_m),
 ("} MOUSE_INPUT;    /* 12 */                                } COMMAND;      /* 6 */",BLUE,f_m),
 ("",BLUE,f_m),
 ("#define MASK0x0001_MOUSE_RIGHT_BUTTON 0x0001",BLUE,f_m),
 ("#define MASK0x0002_MOUSE_LEFT_BUTTON  0x0002",BLUE,f_m),
 ("",FG,f_s),
 ("Button is a MASK, not a value, and the test is (buttonsStatus & mouseInput->Button) - so an entry with",FG,f_s),
 ("both bits set would match either button. No table in Dungeon Master uses that; the sleeping and frozen",FG,f_s),
 ("tables list the same rectangle twice instead, once per button.",FG,f_s),
 ("",FG,f_s),
 ("A keyboard Code is whatever Crawcin() returned, narrowed to a word. GEMDOS packs the scan code in the",FG,f_s),
 ("high word and the ASCII value in the low byte, so F361 does:",FG,f_s),
 ("",FG,f_s),
 ("   if ((int)P728_l_KeyCode == 0) P728_l_KeyCode >>= 8;",BLUE,f_m2),
 ("",FG,f_s),
 ("which leaves an ordinary key as its ASCII code and a function or arrow key as scanCode << 8. That is why",FG,f_s),
 ("the movement table stores 0x4800 for the up arrow and 0x13 for Ctrl-S.",FG,f_s)])
y3+=20

d.text((CC,y3),"The highlight, and the vertical blank",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("VOID F362_xxxx_COMMAND_HighlightBoxEnable(x1, x2, y1, y2)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        while (G340_B_HighlightBoxInversionRequested);    /* spin until the last one is done */",BLUE,f_m),
 ("        G336..G339 = the box;",BLUE,f_m),
 ("        G340_B_HighlightBoxInversionRequested = TRUE;",BLUE,f_m),
 ("        Vsync();",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Pressing a movement arrow inverts it, and the inversion is not done by the caller: it sets four globals",FG,f_s),
 ("and a flag, and the vertical blank handler exclusive-ors the rectangle on the next frame. F363 turns it",FG,f_s),
 ("off the same way, and the main loop calls F363 twice per iteration.",FG,f_s),
 ("",FG,f_s),
 ("The same handler owns the mouse pointer. F077_aA39_MOUSE_HidePointer and F078_xzzz_MOUSE_ShowPointer are",FG,f_s),
 ("a counted pair - G587_i_HideMousePointerRequestCount - so nested hide/show calls nest correctly, and the",FG,f_s),
 ("pointer is only actually erased when the count goes from 0 to 1.",FG,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: COMMAND.C F357 / F358 / F359 / F360 / F361 / F362 / F363 / F377 / F380, MOUSE.C F066-F078 and the exception 70 handler, DEFS.H MOUSE_INPUT / KEYBOARD_INPUT / COMMAND and the 109 command constants.  "
                "Data: graphic 561 - twenty-one mouse tables, four keyboard tables, the movement-arrow and spell-symbol boxes and the four object-pile boxes, all decoded from the reverse-declaration-order layout.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("input_command.png")
print("input_command.png", im.size)
