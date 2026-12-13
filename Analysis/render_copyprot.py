import sys, os
from PIL import Image, ImageDraw, ImageFont

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90)
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200); ORANGE=(255,168,96)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

IMW,IMH=3400,3200
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the six copy protection chains",fill=FG,font=f_t)
d.text((40,72),"90 guarded blocks across 18 files, protection code in 27 of the 37 source files, 46 functions and 47 globals - and not one of them tells you that you have been caught.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip: the six lanes
sy=112; SH=520
d.rounded_rectangle([40,sy,3360,sy+SH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"Six independent chains, each with its own trigger, its own check, its own latch, and its own way of ruining the game later",fill=ACC,font=f_h)
CH=[("A",VIOLET,"the command line",
     "F458 reads the base page;\nF447 hangs unless it starts AUTO",
     "immediate",
     "an infinite loop before anything is drawn"),
    ("B",CYAN,"which disk is in the drive",
     "F452 needs sector 10, sector 247\nand two signature strings",
     "immediate",
     "PUT THE GAME DISK IN DRIVE A, forever"),
    ("C",GOLD,"the machine code itself",
     "three checksums over the bytes of\nF433_SaveGame, compared to constants",
     "on use",
     "the map table is never allocated, the party\nteleports to nonsense, the mouse dies,\nsaving silently closes the inventory"),
    ("D",ORANGE,"every 88th sound played",
     "S465 reads sector 247 with the\nhardware directly, from the sound code",
     "seconds",
     "the disk-failure bits stay set and the\nmain loop keeps demanding the game disk"),
    ("E",PINK,"event 22, every 500 ticks",
     "F210, F277 and F356 check the header,\nthe fuzzy bits and the byte values",
     "one move later",
     "G330 reaches 2 and the timeline stops\nexpiring events - the world freezes"),
    ("F",RED,"drawing a teleporter at D3C",
     "a state machine patches the renderer to\nrun graphics 538 and 21 from inside itself",
     "about 70 seconds",
     "G328 counts down and F324 deals 4096\ndamage to everyone, with restart disabled")]
LW=(3320-40)//6
for i,(letter,col,trig,chk,delay,cons) in enumerate(CH):
    x=64+i*LW
    d.rounded_rectangle([x,sy+52,x+LW-24,sy+SH-56],10,fill=(26,26,32),outline=col,width=2)
    d.text((x+16,sy+62),"chain "+letter,fill=col,font=F(26,True))
    d.text((x+16,sy+100),"TRIGGER",fill=DIM,font=f_xs)
    d.text((x+16,sy+116),trig,fill=FG,font=f_b)
    d.text((x+16,sy+146),"CHECK",fill=DIM,font=f_xs)
    yy=sy+162
    for l in chk.split("\n"):
        d.text((x+16,yy),l,fill=BLUE,font=f_s); yy+=18
    d.text((x+16,sy+230),"DELAY TO SYMPTOM",fill=DIM,font=f_xs)
    d.text((x+16,sy+246),delay,fill=col,font=F(17,True))
    d.text((x+16,sy+282),"CONSEQUENCE",fill=DIM,font=f_xs)
    yy=sy+298
    for l in cons.split("\n"):
        d.text((x+16,yy),l,fill=col,font=f_s); yy+=18
d.text((64,sy+SH-38),"Not one chain prints a message, and none of them fires where it was triggered. Every consequence is a plausible bug somewhere else in the game.",fill=GOLD,font=f_b)

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+SH+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"A - you cannot just run the program",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("F458_xxxx_START_GetCommandLineParameters_COPYPROTECTIONA(parameters);",BLUE,f_m),
 ("        commandLineParameters = _base + 128;   /* the base page */",BLUE,f_m),
 ("...",BLUE,f_m),
 ("isAUTO = (p[0]=='A') && (p[1]=='U') && (p[2]=='T') && (p[3]=='O');",BLUE,f_m),
 ("F447_xxxx_STARTEND_HangIfFalse_COPYPROTECTIONA(isAUTO);",BLUE,f_m),
 ("        { if (!isAUTO) for(;;); }",BLUE,f_m),
 ("",FG,f_s),
 ("The first thing F448 does after hiding the text cursor is read the command line out of the process base",FG,f_s),
 ("page and hang if it does not begin with AUTO. Copy the program off the disk and double-click it and the",GOLD,f_s),
 ("machine simply stops - no message, no error, a black screen and a locked keyboard.",GOLD,f_s),
 ("",FG,f_s),
 ("The argument comes from the game's own loader. A pirate copying files rather than the whole disk gets a",FG,f_s),
 ("program that does nothing at all, and no clue why.",FG,f_s)])
y1+=20

d.text((CA,y1),"B - what the disk has to be",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("if (!Floprd(buffer, ..., C010_SECTOR_10,  C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR)",BLUE,f_m),
 (" && !Floprd(buffer, ..., C247_SECTOR_247, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR)",BLUE,f_m),
 (' && !strcmp(buffer,       "Copyright (c) 1987, Software Heaven, Inc.")',BLUE,f_m),
 (' && !strcmp(&buffer[128], "DungeonMaster"))',BLUE,f_m),
 ("        diskType = C0_DISK_TYPE_GAME_DISK;",BLUE,f_m),
 ("",FG,f_s),
 ("Sector 10 on a nine-sector track and sector 247 in slot 8 both have to read, and sector 247 has to carry",FG,f_s),
 ("the vendor's signature. A file-by-file copy has neither, so F452 classifies it as a save disk and",FG,f_s),
 ("F428_AA39_DIALOG_RequireGameDiskInDrive_NoDialogDrawn - which is a while loop over exactly this test -",GOLD,f_s),
 ("never exits. The dialog is real, the disk is right there, and the game will not accept it.",GOLD,f_s)])
y1+=20

d.text((CA,y1),"C - the code checksums its own bytes",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("moveq   #100,D0                       /* F079 GetChecksumAdd */",BLUE,f_m),
 ("move.l  #0x4E5E4E75,D1                /* unlk A6 / rts - the end of the function */",BLUE,f_m),
 ("T079_002_Loop:",BLUE,f_m),
 ("        add.w   (A0)+,D0",BLUE,f_m),
 ("        cmp.l   (A0),D1",BLUE,f_m),
 ("        bne.s   T079_002_Loop",BLUE,f_m),
 ("",FG,f_s),
 ("Three routines, three different accumulators, all walking a function's machine code until they hit the",FG,f_s),
 ("bytes for unlk A6 / rts. All three checksum the SAME function - F433, the save routine - and each is",GOLD,f_s),
 ("compared somewhere else entirely:",GOLD,f_s),
 ("",FG,f_s),
 ("   F079 GetChecksumAdd,  seed 100, add        != CHECKSUM_D  in F434_IsLoadDungeonSuccessful",GOLD,f_m2),
 ("        -> G279_pppuc_DungeonMapData is never allocated",RED,f_m2),
 ("   F413 GetChecksumEor,  seed 10, add and eor != CHECKSUM_A  in F267_GetMoveResult",GOLD,f_m2),
 ("        -> on any map above 2, at x&7==0 and y&3==0:  destX += destY; destY -= destX;",RED,f_m2),
 ("   F464 GetChecksumSub,  seed 27, sub         != CHECKSUM_B  in F359_ProcessClick",GOLD,f_m2),
 ("        -> G440 set, F358 returns COMMAND_NONE for every click ever after",RED,f_m2),
 ("   F464 GetChecksumSub                        != CHECKSUM_C  in F380_ProcessQueue",GOLD,f_m2),
 ("        -> CTRL-S closes the inventory instead of saving the game",RED,f_m2),
 ("",FG,f_s),
 ("So patching out the save routine's disk check breaks the dungeon loader, breaks movement in a way that",GOLD,f_s),
 ("looks like a memory corruption bug, kills the mouse, and quietly stops the game saving. Four unrelated",GOLD,f_s),
 ("symptoms from one edit, and the constants differ in every release so a crack for 1.0 fails on 1.2.",GOLD,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"D - the sound code reads the disk",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("G586_i_ImmediateSoundCount_COPYPROTECTIOND++;",BLUE,f_m),
 ("if (((unsigned int)G586_i_ImmediateSoundCount_COPYPROTECTIOND >= 88)",BLUE,f_m),
 (" && !G625_i_FloppyDriveDMATimeout_COPYPROTECTIONDF) {",BLUE,f_m),
 ("        G586_i_ImmediateSoundCount_COPYPROTECTIOND = 0;",BLUE,f_m),
 ("        G240_i_Graphic559_State_COPYPROTECTIOND += 3;          /* now ODD */",BLUE,f_m),
 ("        M08_SET(G644_i_FloppyDiskReadBufferContentType, MASK0x0002_BUFFER_CONTAINS_SECTOR247);",BLUE,f_m),
 ("        S465_qzzz_COPYPROTECTIOND_ReadSector247(G643_puc_FloppyDiskReadBuffer + 512);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Every eighty-eighth sound the game plays kicks off a raw sector 247 read, straight at the floppy",GOLD,f_s),
 ("controller, from inside F064_aadz_SOUND_RequestPlay. Nothing about the call site suggests the disk.",GOLD,f_s),
 ("",FG,f_s),
 ("The result is collected in the OTHER sound function:",FG,f_s),
 ("",FG,f_s),
 ("if ((G240_i_Graphic559_State_COPYPROTECTIOND & 0x0001) && !G625_i_FloppyDriveDMATimeout) {",BLUE,f_m2),
 ("        if (M07_GET(G316_i_SectorsReadPreviousFailure, MASK0x0004_SECTOR247)) {",BLUE,f_m2),
 ("                M09_CLEAR(G316_..., MASK0x0004_SECTOR247);",BLUE,f_m2),
 ("                M09_CLEAR(G315_i_SectorsReadFailure, MASK0x0004_SECTOR247);",BLUE,f_m2),
 ("        }",BLUE,f_m2),
 ("        G240_i_Graphic559_State_COPYPROTECTIOND++;             /* even again */",BLUE,f_m2),
 ("}",BLUE,f_m2),
 ("",FG,f_s),
 ("The whole handshake is carried in the PARITY of a variable that is loaded out of graphic 559 - odd means",GOLD,f_s),
 ("a read is outstanding. F210, which belongs to chain E, adds 4 to the same variable, which changes nothing",GOLD,f_s),
 ("because it preserves parity: two chains sharing one word, and only one of them meaning anything by it.",GOLD,f_s),
 ("",FG,f_s),
 ("If the read never succeeds the failure bit in G315 stays set, and the bottom of the main loop notices:",FG,f_s),
 ("",FG,f_s),
 ("if (!((int)G313_ul_GameTime & 63) && (G315_i_SectorsReadFailure & ~G316_i_SectorsReadPreviousFailure)) {",BLUE,f_m2),
 ("        F456_vzzz_START_DrawDisabledMenus();",BLUE,f_m2),
 ("        F428_AA39_DIALOG_RequireGameDiskInDrive_NoDialogDrawn(C1_FORCE_DIALOG_DM, FALSE);",BLUE,f_m2),
 ("        F457_AA08_START_DrawEnabledMenus_COPYPROTECTIONF();",BLUE,f_m2),
 ("}",BLUE,f_m2),
 ("",FG,f_s),
 ("- the game stops every fourteen seconds and asks for a disk that is already in the drive.",FG,f_s)])
y2+=20

d.text((CB,y2),"E - an event on the timeline",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("if ((G313_ul_GameTime - G418_l_LastEvent22Time_COPYPROTECTIONE) > 500) {",BLUE,f_m),
 ("        L0000_s_Event.A.A.Type = C22_EVENT_COPYPROTECTIONE;",BLUE,f_m),
 ("        M33_SET_MAP_AND_TIME(..., (G418_l_LastEvent22Time = G313_ul_GameTime) + 2);",BLUE,f_m),
 ("        F238_pzzz_TIMELINE_AddEvent_GetEventIndex_COPYPROTECTIONE(&L0000_s_Event);",BLUE,f_m),
 ("        Floprd(G295_ac_Sector7ReadingBuffer_COPYPROTECTIONE, ..., C007_SECTOR_7, ...);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Changing level schedules a real timeline event, two ticks out, alongside a real sector 7 read. When the",FG,f_s),
 ("event expires the timeline processor calls F210, which checks that the sector begins 0x07 'PACE/FB' and",FG,f_s),
 ("ends 'FB'. PACE is the scheme's vendor tag.",FG,f_s),
 ("",FG,f_s),
 ("Three separate validators, called from three places that have nothing to do with each other:",FG,f_s),
 ("",FG,f_s),
 ("   F210  the header and trailer bytes        from the timeline, event 22",GOLD,f_m2),
 ("   F277  do the fuzzy bits differ between    from clicking CAST SPELL, and from clicking",GOLD,f_m2),
 ("         two readings of the same sector     the second action in the action area",GOLD,f_m2),
 ("   F356  are all 489 bytes 0x68 or 0xE8,     from F077_aA39_MOUSE_HidePointer, whenever a check",GOLD,f_m2),
 ("         and does the count keep changing    has been requested by G488",GOLD,f_m2),
 ("",FG,f_s),
 ("and each sets a different latch. F356 sets G189_i_Graphic558_StopAddingEvents, and F238 then refuses to",RED,f_s),
 ("add any event to the timeline at all - no doors, no spells, no creature moves, forever.",RED,f_s),
 ("",FG,f_s),
 ("F210 sets G022_i_Graphic562_IndirectStopExpiringEvent, which F267 converts into G330 on your next step,",RED,f_s),
 ("and when G330 reaches 2 F240_xxxx_TIMELINE_IsFirstEventExpired_COPYPROTECTIONE starts returning FALSE.",RED,f_s),
 ("The timeline is still full of events. None of them will ever expire again.",RED,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"The trick that carries E and F: patched code",fill=ACC,font=f_sh); y3+=34
DGY=y3+56
y3=box(CC,y3,CW,None,FG,[("",FG,f_s)]*12+[
 ("do { codePatch = codePatches[M02_RANDOM(patchCount)]; } while (codePatch->Used);",BLUE,f_m),
 ("codePatch->Used = TRUE;",BLUE,f_m),
 ("F007_aAA7_MAIN_CopyBytes(&R138_lzzz_COPYPROTECTIONEF_HiddenCodeLauncher, codePatch, 42);",BLUE,f_m),
 ("F007_aAA7_MAIN_CopyBytes(functionToPatch, codePatch->FirstWords, 6);",BLUE,f_m),
 ("move.w  #0x4EF9,(functionToPatch)+          /* jmp */",BLUE,f_m),
 ("move.l  codePatch,(functionToPatch)",BLUE,f_m),
 ("",FG,f_s),
 ("F137 overwrites the first six bytes of a live function with a jump into a 42-byte trampoline it has just",FG,f_s),
 ("built. The trampoline restores those six bytes, fetches a GRAPHIC from the bitmap cache, calls it as",GOLD,f_s),
 ("code, and jumps into the function that was supposed to run. Graphics 21 and 538 are not pictures at all -",GOLD,f_s),
 ("they are 68000 routines living in GRAPHICS.DAT, loaded and cached by exactly the same machinery as the",GOLD,f_s),
 ("wall textures.",GOLD,f_s),
 ("",FG,f_s),
 ("   graphic 538   turns on the drive and starts a raw DMA read of sector 7",GOLD,f_m2),
 ("   graphic 21    walks the 489 fuzzy-bit bytes and compares them with the previous reading",GOLD,f_m2),
 ("",FG,f_s),
 ("Chain E keeps six of these buffers and patches F331_ApplyTimeEffects; chain F keeps three and patches a",FG,f_s),
 ("dungeon-view draw function chosen at random. Which function is patched, and which buffer is used, differ",FG,f_s),
 ("from run to run - so a debugger breakpoint on the check lands somewhere else the next time.",FG,f_s)])
# diagram
DX=CC+30; DW=CW-60
def blk(x,y,w,h,t,col,sub=None):
    d.rounded_rectangle([x,y,x+w,y+h],7,fill=(26,26,32),outline=col,width=2)
    d.text((x+12,y+8 if sub else y+h/2-8),t,fill=col,font=f_b)
    if sub: d.text((x+12,y+26),sub,fill=DIM,font=f_xs)
blk(DX,DGY,300,50,"F124_DrawSquareD1C",GOLD,"first 6 bytes replaced by a jmp")
d.line([DX+300,DGY+25,DX+340,DGY+25],fill=DIM,width=2)
d.polygon([(DX+340,DGY+20),(DX+340,DGY+30),(DX+350,DGY+25)],fill=DIM)
blk(DX+356,DGY,320,50,"a 42-byte trampoline",VIOLET,"restore the 6 bytes, then...")
d.line([DX+676,DGY+25,DX+716,DGY+25],fill=DIM,width=2)
d.polygon([(DX+716,DGY+20),(DX+716,DGY+30),(DX+726,DGY+25)],fill=DIM)
blk(DX+732,DGY,268,50,"graphic 21",CYAN,"code, fetched from the cache")
d.line([DX+866,DGY+50,DX+866,DGY+76],fill=DIM,width=2)
d.line([DX+150,DGY+76,DX+866,DGY+76],fill=DIM,width=2)
d.line([DX+150,DGY+76,DX+150,DGY+96],fill=DIM,width=2)
d.polygon([(DX+145,DGY+88),(DX+155,DGY+88),(DX+150,DGY+98)],fill=DIM)
blk(DX,DGY+100,300,44,"F124, restored, runs",GOLD)
y3+=20

d.text((CC,y3),"F - the one that kills you",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("/* F118, drawing square D3C, when it is a visible teleporter */",DIM,f_m),
 ("if ((G069_ui_State_COPYPROTECTIONF >= 15) && !G625_i_FloppyDriveDMATimeout &&",BLUE,f_m),
 ("    (((G319_ul_LoadGameTime < 66531L) && (G313_ul_GameTime > 65530L))",BLUE,f_m),
 ("     || (G313_ul_GameTime > G319_ul_LoadGameTime + 8192))) {",BLUE,f_m),
 ("        F137_..._PatchFunctionWithHiddenCodeLauncher(one of four draw functions,",BLUE,f_m),
 ("                 ..., C538_GRAPHIC_READ_SECTOR_7, ...);",BLUE,f_m),
 ("        G069_ui_State_COPYPROTECTIONF -= 10;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("/* F120, drawing square D2R, once the read has finished */",DIM,f_m),
 ("if ((G069_ui_State_COPYPROTECTIONF <= 6) && G071_B_Sector7ReadingInitiated && !timeout) {",BLUE,f_m),
 ("        ...patch F124 or F125 to run C021_GRAPHIC_CHECK_FUZZY_BITS_SECTOR_7...",BLUE,f_m),
 ("        G069_ui_State_COPYPROTECTIONF += 5;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("A state machine that only advances while the dungeon view is being drawn, and only on particular squares",GOLD,f_s),
 ("- so it needs you to walk around and see a teleporter, and it will not run at all on a screen you are",GOLD,f_s),
 ("staring at. It also refuses to start until you have played for 8192 ticks, half an hour, since loading.",GOLD,f_s),
 ("",FG,f_s),
 ("Graphic 21 sets G078_B_FuzzyBitFound. The VERTICAL BLANK HANDLER reads it:",FG,f_s),
 ("",FG,f_s),
 ("   tst.w   G078_B_FuzzyBitFound_COPYPROTECTIONF(A4)",BLUE,f_m2),
 ("   bne.s   T017_008                    /* at least one fuzzy bit - fine */",BLUE,f_m2),
 ("   jsr     F106_rzzz_DUNGEONVIEW_TestResetToStep1_COPYPROTECTIONF(PC)",BLUE,f_m2),
 ("   addq.w  #5,G328_i_TimeBombToKillParty_COPYPROTECTIONF(A4)",BLUE,f_m2),
 ("",FG,f_s),
 ("and F331, the metabolism function, counts it down once every 64 ticks:",FG,f_s),
 ("",FG,f_s),
 ("   if (G328_i_TimeBombToKillParty_COPYPROTECTIONF && !(--G328_i_TimeBombToKillParty_COPYPROTECTIONF)) {",BLUE,f_m2),
 ("           G524_B_RestartGameAllowed = FALSE;",BLUE,f_m2),
 ("           F324_aezz_CHAMPION_DamageAll_GetDamagedChampionCount(4096, MASK0x0000_NO_WOUND, C0_ATTACK_NORMAL);",BLUE,f_m2),
 ("   }",BLUE,f_m2),
 ("",FG,f_s),
 ("Five times 64 ticks is 320 ticks, about seventy seconds. Then 4096 points of C0_ATTACK_NORMAL damage -",RED,f_s),
 ("the attack type that skips armour, wounds, statistics and shields entirely - lands on every champion at",RED,f_s),
 ("once, and RestartGameAllowed is cleared first so the end screen will not let you start again.",RED,f_s),
 ("",FG,f_s),
 ("The party dies of nothing, a minute after a check you never saw, in a room where nothing attacked them.",GOLD,f_s)])
y3+=20

d.text((CC,y3),"Why it is shaped like this",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   90 blocks guarded by #ifndef NOCOPYPROTECTION",GOLD,f_m2),
 ("   spread over 18 of the 37 source files",GOLD,f_m2),
 ("   27 of the 37 files carry protection code",GOLD,f_m2),
 ("   46 functions and 47 globals carrying a chain letter in their name",GOLD,f_m2),
 ("   4 checksum constants, different in every release",GOLD,f_m2),
 ("   2 graphics that are executable code",GOLD,f_m2),
 ("   0 messages",GOLD,f_m2),
 ("",FG,f_s),
 ("Every design decision here is about DELAY and MISDIRECTION rather than strength. The check is cheap and",FG,f_s),
 ("easy to find; what is expensive is discovering all six of them, and noticing that the symptom is never in",GOLD,f_s),
 ("the same file, the same subsystem, or the same minute as the test.",GOLD,f_s),
 ("",FG,f_s),
 ("A cracker who finds and defeats chain B still hangs on chain A. One who defeats A and B watches the",FG,f_s),
 ("timeline freeze twenty minutes later from chain E. One who fixes the save routine breaks the dungeon",FG,f_s),
 ("loader, movement and the mouse through chain C without touching them. And chain F waits half an hour",FG,f_s),
 ("before it starts looking at all.",FG,f_s),
 ("",FG,f_s),
 ("The ReDMCSB source builds cleanly with -DNOCOPYPROTECTION, which is how the reconstruction was verified",DIM,f_s),
 ("at all: every one of those 90 blocks is bracketed so the game can be compiled without them.",DIM,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: COPYPROT.C F079 / F137 / R138 / F210 / F211 / F277 / F356 / F413 / F464 / S080 / S081 / S465, GRA21DM.C, GRAPH538.C, DUNVIEW.C F106 / F118 / F120 / F128, "
                "MAIN.C E017 and the game loop, TIMELINE.C F238 / F240, MOVE.C F267, COMMAND.C F358 / F359 / F369 / F371 / F380, SOUND.C F064 / F065, INVNTORY.C F338 / F355, CHAMPION.C F331, "
                "STARTND2.C F433 / F434 / F447, START.C F458, FLOPPY2.C F452, MEMINIT.C F448, DEFS.H the four CHECKSUM constants.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("copy_protection_chains.png")
print("copy_protection_chains.png", im.size)
