import sys, os, struct
exec(open("interrupt_data.py").read())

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

IMW,IMH=3400,3200
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the interrupt and timing layer",fill=FG,font=f_t)
d.text((40,72),"Seven hooks into the machine, two of them replacing TOS outright, and a screen that carries two colour palettes at once by counting horizontal blanks.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip
sy=112; SH=772
d.rounded_rectangle([40,sy,3360,sy+SH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"One screen, two palettes: MFP Timer B counts scan lines and swaps all sixteen colours twice a frame",fill=ACC,font=f_h)

SX,SY,SW,S=180,sy+64,320,2.9
def line_y(l): return SY+int(l*S)
d.rectangle([SX,SY,SX+SW*S,SY+200*S],fill=(26,26,32),outline=BOXED,width=2)
BANDS=[(0,SPLIT_TOP,"top / bottom palette",(64,60,84)),
       (SPLIT_TOP,SPLIT_BOTTOM,"middle palette - G346_aui_Palette_MiddleScreen",(52,74,90)),
       (SPLIT_BOTTOM,200,"top / bottom palette",(64,60,84))]
for a,b,nm,col in BANDS:
    d.rectangle([SX,line_y(a),SX+SW*S,line_y(b)],fill=col,outline=(40,40,50))
for a,b,nm,col in BANDS:
    tw=d.textlength(nm,font=f_b)
    d.text((SX+SW*S/2-tw/2,(line_y(a)+line_y(b))/2-8),nm,fill=(210,212,225),font=f_b)
REG=[(0,28,"champion status boxes"),(33,168,"viewport - the dungeon view"),(172,199,"message area")]
for a,b,nm in REG:
    d.rectangle([SX+10,line_y(a),SX+SW*S-10,line_y(b)],outline=(150,152,170),width=2)
    d.text((SX+18,line_y(a)+4),nm,fill=(190,192,210),font=f_xs)
for l,nm,col in ((0,"line 0",DIM),(SPLIT_TOP,"line 31   Timer B fires, middle palette written, counter reloaded with 139",GOLD),
                 (SPLIT_BOTTOM,"line 170   Timer B fires again, top/bottom palette written, Timer B disabled",GOLD),
                 (200,"line 199",DIM)):
    y=line_y(min(l,199))
    d.line([SX-14,y,SX+SW*S+14,y],fill=col,width=2 if col==GOLD else 1)
    d.text((SX+SW*S+22,y-8),nm,fill=col,font=f_b if col==GOLD else f_xs)
d.text((SX-150,SY-26),"320 x 200, 4 bitplanes",fill=DIM,font=f_xs)

# palettes
PX=SX+SW*S+660; PY=SY+8; SWW,SWH=40,32
d.text((PX,PY-30),"G021_aaui_Graphic562_Palette_DungeonView - six light levels, sixteen colours each",fill=GOLD,font=f_b)
for p in range(6):
    for c in range(16):
        d.rectangle([PX+c*SWW,PY+p*SWH,PX+c*SWW+SWW-3,PY+p*SWH+SWH-3],fill=PALETTES[p][c],outline=(60,60,72))
    d.text((PX+16*SWW+12,PY+p*SWH+8),"palette %d"%p,fill=DIM,font=f_xs)
d.text((PX,PY+6*SWH+10),"G304_i_DungeonViewPaletteIndex picks one of these from the party's light level; the vertical blank",fill=FG,font=f_s)
d.text((PX,PY+6*SWH+30),"handler copies the chosen 32 bytes into G346_aui_Palette_MiddleScreen with a single movem.l of eight",fill=FG,font=f_s)
d.text((PX,PY+6*SWH+50),"registers, and Timer B writes them to 0xFF8240 on line 31. Colour 4 is identical in all six - it is the",FG,f_s) if False else None
d.text((PX,PY+6*SWH+50),"registers, and Timer B writes them to 0xFF8240 on line 31. Colour 4 never changes across the six - it is",fill=FG,font=f_s)
d.text((PX,PY+6*SWH+70),"the one that stays lit when everything else fades to black.",fill=FG,font=f_s)

d.text((PX,PY+6*SWH+110),"The status boxes and the message area keep their own fixed palette, so the game gets a bright interface",fill=GOLD,font=f_s)
d.text((PX,PY+6*SWH+130),"above and below a dungeon view that dims as the torches burn down - on hardware with one palette register.",fill=GOLD,font=f_s)

d.text((PX,PY+6*SWH+170),"E015_xxxx_MAIN_Exception72Handler_TimerB_PaletteSwitcher:",fill=GOLD,font=f_b)
for i,l in enumerate([
  "        movea.w #0xFA00,A0                    /* the MFP */",
  "        tst.w   G350_B_SwitchToTopBottomPalette(A4)",
  "        bne.s   T015_001",
  "        clr.b   27(A0)                        /* stop Timer B */",
  "        move.b  #139,33(A0)                   /* the middle screen is 139 lines */",
  "        move.b  #8,27(A0)                     /* event count mode */",
  "        movem.l G346_aui_Palette_MiddleScreen(A4),D0-D7",
  "        movem.l D0-D7,0x00FF8240              /* 32 bytes, sixteen colours, one instruction */",
  "        addq.w  #TRUE,G350_B_SwitchToTopBottomPalette(A4)",
  "T015_001:",
  "        movem.l G347_aui_Palette_TopAndBottomScreen(A4),D0-D7",
  "        movem.l D0-D7,0x00FF8240",
  "        andi.b  #0xFE,19(A0)                  /* mask Timer B  */",
  "        andi.b  #0xFE,7(A0)                   /* disable it until the next vertical blank */"]):
    d.text((PX,PY+6*SWH+196+i*19),l,fill=BLUE,font=f_m)

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+SH+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"Taking over the machine",fill=ACC,font=f_sh); y1+=34
VL=[("   address   what it was                       what it becomes",DIM,f_m2)]
for a,nm,what,handler,rate,does in VECTORS:
    VL.append(("   %-9s %-33s %s"%("0x%04X"%a if a else "-",what,handler.replace("E0","E0").split("_")[0]+"..."),GOLD,f_m2))
y1=box(CA,y1,CW,None,FG,[
 ("lea     E013_xxxx_MAIN_Exception69Handler_TimerC_DoNothing(PC),A0",BLUE,f_m),
 ("move.l  A0,C0x0114_ADDRESS_INTERRUPT_VECTOR_5_MFP_TIMER_C",BLUE,f_m),
 ("lea     V014_1_xxx_JMPTargetAddress(PC),A0",BLUE,f_m),
 ("move.l  C0x0118_ADDRESS_INTERRUPT_VECTOR_6_KEYBOARD_MIDI,(A0)     /* keep the old one */",BLUE,f_m),
 ("lea     E014_xxxx_MAIN_Exception70Handler_KeyboardMIDI(PC),A0",BLUE,f_m),
 ("move.l  A0,C0x0118_ADDRESS_INTERRUPT_VECTOR_6_KEYBOARD_MIDI",BLUE,f_m),
 ("lea     E015_xxxx_MAIN_Exception72Handler_TimerB_PaletteSwitcher(PC),A0",BLUE,f_m),
 ("move.l  A0,C0x0120_ADDRESS_INTERRUPT_VECTOR_8_TIMER_B_HORIZONTAL_BLANK",BLUE,f_m),
 ("lea     V017_1_xxx_JMPTargetAddress(PC),A0",BLUE,f_m),
 ("move.l  C0x0070_ADDRESS_INTERRUPT_AUTOVECTOR_4_VERTICAL_BLANK,(A0)  /* keep the old one */",BLUE,f_m),
 ("lea     E017_xxxx_MAIN_Exception28Handler_VerticalBlank(PC),A0",BLUE,f_m),
 ("move.l  A0,C0x0070_ADDRESS_INTERRUPT_AUTOVECTOR_4_VERTICAL_BLANK",BLUE,f_m),
 ("",FG,f_s),
 ("   vector   source                          rate                what it does",DIM,f_m2),
 ("   0x0070   vertical blank                  50 / 60 Hz          the whole screen update, the game clock",GOLD,f_m2),
 ("   0x0114   MFP Timer C, 200 Hz clock       never               replaced by a single rte instruction",RED,f_m2),
 ("   0x0118   IKBD / MIDI                     every packet        lowers the mask to 5, chains to TOS",GOLD,f_m2),
 ("   0x0120   MFP Timer B, HBL counter        twice per frame     the palette split above",GOLD,f_m2),
 ("   Timer A  the sound player                %.0f Hz            one 4-bit sample to the PSG"%TIMERA_HZ,GOLD,f_m2),
 ("   0x0404   GEMDOS critical error           on a disk error     returns -1, so TOS draws no dialog",GOLD,f_m2),
 ("   mousevec IKBD mouse packet               every packet        pointer position and buttons",GOLD,f_m2),
 ("",FG,f_s),
 ("F018 installs the first four. Timer A comes from Xbtimer in F062_aalz_SOUND_Initialize, the mouse vector",DIM,f_s),
 ("from Kbdvecs->mousevec in F066_aalz_MOUSE_Initialize, and etv_critic from a Supexec in MEMINIT.",DIM,f_s),
 ("",FG,f_s),
 ("Two of them are hooked with a prefix and a jmp back to the original: the game does its work first, then",FG,f_s),
 ("lets TOS have the interrupt. Two are replaced outright. The 200 Hz system clock is the interesting",GOLD,f_s),
 ("casualty - Jdisint(C05_INTERRUPT_TIMER_C) turns it off and the vector is pointed at a bare rte, so TOS's",GOLD,f_s),
 ("own timekeeping stops for as long as the game runs.",GOLD,f_s),
 ("",FG,f_s),
 ("A4 and A5 - the base registers Megamax C uses for DATA/BSS and the jump table - are saved to",DIM,f_s),
 ("V011_1_xxx_RegisterA4Backup and V012_1_xxx_RegisterA5Backup and restored by every handler, because an",DIM,f_s),
 ("interrupt can arrive while TOS code is running with different values in them.",DIM,f_s)])
y1+=20

d.text((CA,y1),"The priority ladder",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("   level 2   horizontal blank",DIM,f_m2),
 ("   level 4   vertical blank",DIM,f_m2),
 ("   level 6   everything on the MFP - Timer A, Timer B, IKBD",DIM,f_m2),
 ("",FG,f_s),
 ("The 68000 raises the mask to the interrupting level automatically, so a vertical blank handler runs at 4",FG,f_s),
 ("and cannot be interrupted by another vertical blank - only by the MFP. Both custom MFP handlers lower it",FG,f_s),
 ("again on entry:",FG,f_s),
 ("",FG,f_s),
 ("move    SR,D0   andi.w #0xF8FF,D0   ori.w #0x0500,D0   move D0,SR   /* IKBD: down to 5 */",BLUE,f_m2),
 ("",FG,f_s),
 ("so the keyboard handler, which is long and chains into TOS, can still be preempted by the sound timer.",FG,f_s),
 ("Sound is the one thing in the game that must never be late.",GOLD,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"What the vertical blank handler actually does",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("   1  if the viewport is due to be drawn, latch the palette-switching request",GOLD,f_m2),
 ("   2  if palette switching is on: stop Timer B, load 31, set event count mode, unmask and",GOLD,f_m2),
 ("      enable its interrupt - arming the raster split for this frame",GOLD,f_m2),
 ("   3  if a champion icon is being dragged and the pointer has left the icon area, drop it",GOLD,f_m2),
 ("   4  erase the mouse pointer if the screen is about to change under it",GOLD,f_m2),
 ("   5  scroll the message area by one pixel row, up to seven frames per new line",GOLD,f_m2),
 ("   6  if the dungeon view changed: copy the new palette into place, then blit the whole",GOLD,f_m2),
 ("      224 x 136 viewport bitmap into video memory",GOLD,f_m2),
 ("   7  invert the highlight box if a movement arrow was pressed or released",GOLD,f_m2),
 ("   8  draw the mouse pointer back, or rebuild its saved background",GOLD,f_m2),
 ("   9  poll the floppy DMA transfer and turn the drive motor off when it is idle",GOLD,f_m2),
 ("  10  increment G317_i_WaitForInputVerticalBlankCount and, when it passes",GOLD,f_m2),
 ("      G318_i_WaitForInputMaximumVerticalBlankCount, set G321_B_StopWaitingForPlayerInput",GOLD,f_m2),
 ("  11  jmp to the original TOS handler",GOLD,f_m2),
 ("",FG,f_s),
 ("Step 10 is the game clock. The main loop spins until that flag is set, so one game tick is",FG,f_s),
 ("G318 + 1 vertical blanks - eleven while awake, one while the party sleeps. Everything the engine measures",GOLD,f_s),
 ("in ticks is ultimately measured in frames of the video signal, which is why the whole game runs 20 %",GOLD,f_s),
 ("faster on a 60 Hz machine.",GOLD,f_s)])
y2+=20

d.text((CB,y2),"The blit",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("movea.l G296_puc_Bitmap_Viewport(A4),A0",BLUE,f_m),
 ("movea.l G348_pl_Bitmap_LogicalScreenBase(A4),A1",BLUE,f_m),
 ("adda.w  #5280,A1                    /* 5280 / 160 = screen line 33 */",BLUE,f_m),
 ("move.w  #135,D0",BLUE,f_m),
 ("T017_015:",BLUE,f_m),
 ("        movem.l (A0)+,D1-D7/A2-A4   /* 11 registers, 44 bytes... */",BLUE,f_m),
 ("        movem.l D1-D7/A2-A4,(A1)",BLUE,f_m),
 ("        movem.l (A0)+,D1-D7/A2-A4",BLUE,f_m),
 ("        movem.l D1-D7/A2-A4,40(A1)",BLUE,f_m),
 ("        movem.l (A0)+,D1-D7/A2      /* ...then 8 registers, 32 bytes */",BLUE,f_m),
 ("        movem.l D1-D7/A2,80(A1)     /* 40 + 40 + 32 = 112 bytes = 224 pixels */",BLUE,f_m),
 ("        lea     160(A1),A1",BLUE,f_m),
 ("        dbf     D0,T017_015",BLUE,f_m),
 ("",FG,f_s),
 ("Eleven registers at a time, three movem pairs per scan line, %d lines. Note it clobbers A4 - the"%BLIT_LINES,FG,f_s),
 ("compiler's own data base register - which is why the whole block is bracketed by movem.l D0-D7/A0-A4.",FG,f_s),
 ("",FG,f_s),
 ("   %s bytes copied every frame the view changes"%("{:,}".format(BLIT_BYTES)),GOLD,f_m2),
 ("   %d processor cycles by the instruction timings, about %.1f ms at 8 MHz"%(CYC_BLIT,BLIT_MS),GOLD,f_m2),
 ("   roughly %.0f %% of a %.0f ms PAL frame, before any bus contention with the video shifter"%(100*BLIT_MS/FRAME_MS_PAL,FRAME_MS_PAL),GOLD,f_m2),
 ("",FG,f_s),
 ("It runs inside the vertical blank interrupt, at priority 4, with the MFP still able to interrupt it. That",FG,f_s),
 ("is the whole reason the sound player sits on Timer A at level 6.",FG,f_s)])
y2+=20

d.text((CB,y2),"BUG0_03, and how Chaos Strikes Back fixed it",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("If a vertical blank interrupt arrives while the previous one is still being processed, the 68000's",FG,f_s),
 ("automatic mask at level 4 makes the processor ignore it. The palette-switching arm-up in step 2 is then",FG,f_s),
 ("skipped for that frame and the dungeon view is drawn with the interface palette - a flash of wrong",RED,f_s),
 ("colours that clears on the next scan.",RED,f_s),
 ("",FG,f_s),
 ("The source is explicit about when: heavy interrupt load from the sound player, which fires %.0f times a"%TIMERA_HZ,FG,f_s),
 ("second, and from the mouse. And it notes that North American machines are worse hit, because a 60 Hz",FG,f_s),
 ("frame leaves less time to finish.",FG,f_s),
 ("",FG,f_s),
 ("Chaos Strikes Back 2.0 rewrote the handler around a counter (CHANGE7_01_FIX):",FG,f_s),
 ("",FG,f_s),
 ("if (G351_i_ConcurrentVerticalBlankExceptionCount) { count++; rte; }   /* already inside */",BLUE,f_m2),
 ("count++;",BLUE,f_m2),
 ("T017_004_Loop:  set the mask to 3 so further vertical blanks are NOT ignored;",BLUE,f_m2),
 ("                ...do everything...",BLUE,f_m2),
 ("                trap #4;                       /* the original TOS handler */",BLUE,f_m2),
 ("                set the mask back to 4;",BLUE,f_m2),
 ("                if (--count) goto T017_004_Loop;",BLUE,f_m2),
 ("",FG,f_s),
 ("so a missed frame is counted and processed as soon as the current one finishes. The jmp to the old",FG,f_s),
 ("handler also became a trap #4, purely so that execution comes back afterwards.",FG,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"Timer A - the sound player",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("Xbtimer(C0_TIMER_A, C1_DELAY_MODE_4_PRESCALE, 112,",BLUE,f_m),
 ("        (char*)&E061_aAA6_SOUND_Exception77Handler_TimerA_SoundPlayer);",BLUE,f_m),
 ("",FG,f_s),
 ("   MFP input clock            %s Hz"%("{:,}".format(MFP_CLOCK)),GOLD,f_m2),
 ("   prescale                   %d"%TIMERA_PRESCALE,GOLD,f_m2),
 ("   data register              %d"%TIMERA_DATA,GOLD,f_m2),
 ("   interrupt rate             %s / (%d x %d) = %.0f Hz"%("{:,}".format(MFP_CLOCK),TIMERA_PRESCALE,TIMERA_DATA,TIMERA_HZ),GOLD,f_m2),
 ("   one sample every           %.1f microseconds"%(1e6/TIMERA_HZ),GOLD,f_m2),
 ("",FG,f_s),
 ("The Atari ST has no sample playback hardware - only a three-voice square-wave PSG. Dungeon Master plays",FG,f_s),
 ("digitised sound by writing an amplitude to all three PSG channels five and a half thousand times a",GOLD,f_s),
 ("second, from an interrupt, for the whole duration of the sound.",GOLD,f_s),
 ("",FG,f_s),
 ("Samples are four bits, two per byte, and the format is run-length encoded in a way that costs nothing to",FG,f_s),
 ("decode: a sample value of ZERO means 'repeat the previous one', and the repeat count that follows is",GOLD,f_s),
 ("packed three bits at a time, bit 3 of each nibble saying 'another nibble follows'.",GOLD,f_s),
 ("",FG,f_s),
 ("move.l  -64(A0,D7.w),(A1)     /* channel A: PSG register select AND value, in one long */",BLUE,f_m2),
 ("move.l    0(A0,D7.w),(A1)     /* channel B */",BLUE,f_m2),
 ("move.l   64(A0,D7.w),(A1)     /* channel C */",BLUE,f_m2),
 ("",FG,f_s),
 ("Three long writes to 0xFF8800 set all three amplitudes, because the PSG's register-select and data ports",FG,f_s),
 ("are adjacent words - so a single move.l does both halves of one register write. The table is indexed by",FG,f_s),
 ("the sample value times four, and the three channel tables are 64 bytes apart.",FG,f_s)])
y3+=20

d.text((CC,y3),"The two clocks the game actually uses",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("addq.w  #1,G317_i_WaitForInputVerticalBlankCount(A4)",BLUE,f_m),
 ("move.w  G317_i_WaitForInputVerticalBlankCount(A4),D0",BLUE,f_m),
 ("cmp.w   G318_i_WaitForInputMaximumVerticalBlankCount(A4),D0",BLUE,f_m),
 ("bls.s   T017_022",BLUE,f_m),
 ("move.w  #TRUE,G321_B_StopWaitingForPlayerInput(A4)",BLUE,f_m),
 ("",FG,f_s),
 ("   G318 = 10   normal play        a tick is 11 vertical blanks = 0.22 s on PAL",GOLD,f_m2),
 ("   G318 =  0   the party sleeps   a tick is 1 vertical blank   = 0.02 s",GOLD,f_m2),
 ("",FG,f_s),
 ("and the only other timing primitive in the whole engine:",FG,f_s),
 ("",FG,f_s),
 ("VOID F022_aaaU_MAIN_Delay(unsigned int verticalBlankCount)",BLUE,f_m),
 ("{ while (verticalBlankCount--) Vsync(); }",BLUE,f_m),
 ("",FG,f_s),
 ("There is no other time source. With Timer C disabled the game cannot read a wall clock at all - every",GOLD,f_s),
 ("duration in Dungeon Master, from a door closing to a poison chain to how long the mouth animation takes,",GOLD,f_s),
 ("is counted in frames of the video signal.",GOLD,f_s),
 ("",FG,f_s),
 ("BUG0_71 is the consequence: the fall-through-a-pit animation calls the renderer in a loop with no delay",RED,f_s),
 ("at all, so on anything faster than an 8 MHz 68000 it is over before you see it.",RED,f_s)])
y3+=20

d.text((CC,y3),"Handshakes with the hardware",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   0xFFFA00 + 7    Interrupt Enable Register A",DIM,f_m2),
 ("   0xFFFA00 + 15   Interrupt In-Service Register A",DIM,f_m2),
 ("   0xFFFA00 + 19   Interrupt Mask Register A",DIM,f_m2),
 ("   0xFFFA00 + 27   Timer B control register",DIM,f_m2),
 ("   0xFFFA00 + 33   Timer B data register",DIM,f_m2),
 ("   0xFF8240        the sixteen video colour registers",DIM,f_m2),
 ("   0xFF8800        PSG register select, and the data port in the next word",DIM,f_m2),
 ("",FG,f_s),
 ("Every MFP handler ends by clearing its own bit in the In-Service Register - bit 0 for Timer B, bit 5 for",FG,f_s),
 ("Timer A - which is what tells the MFP the interrupt has been dealt with. Miss that and the interrupt",FG,f_s),
 ("never fires again.",FG,f_s),
 ("",FG,f_s),
 ("Timer B is not a timer here at all: mode 8 is EVENT COUNT, so it decrements once per horizontal blank",GOLD,f_s),
 ("rather than on a clock. It is being used as a scan-line counter.",GOLD,f_s),
 ("",FG,f_s),
 ("The video address 0x00FF8240 in the Dungeon Master code is missing its top byte. It works on a 68000,",DIM,f_s),
 ("whose address bus is 24 bits wide, and it still works on a 68030 because the memory management unit maps",DIM,f_s),
 ("the short form through. Chaos Strikes Back changed it to 0xFFFF8240 anyway.",DIM,f_s)])
y3+=20

d.text((CC,y3),"And one handler that just says no",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("S058_xxxx_OS_Exception257Handler_CriticalError:",BLUE,f_m),
 ("        moveq   #-1,D0",BLUE,f_m),
 ("        rts",BLUE,f_m),
 ("S059_aaac_OS_SetException257Vector_CriticalError:",BLUE,f_m),
 ("        lea     S058_xxxx_OS_Exception257Handler_CriticalError(PC),A0",BLUE,f_m),
 ("        move.l  A0,C0x0404_ADDRESS_SYSTEM_VARIABLE_etv_critic",BLUE,f_m),
 ("        rts",BLUE,f_m),
 ("",FG,f_s),
 ("etv_critic is what GEMDOS calls when a disk operation fails. TOS would put up a system alert box over",FG,f_s),
 ("the game's screen and wait for a mouse click that the game's own mouse handler is not going to deliver.",FG,f_s),
 ("Two instructions replace all of that with a permanent 'fail the call' - which is why every disk error in",GOLD,f_s),
 ("Dungeon Master surfaces as the game's own dialog instead.",GOLD,f_s),
 ("",FG,f_s),
 ("It is installed through Supexec, the first thing F448_xxxx_MEMINIT_InitializeMemoryManager does after",DIM,f_s),
 ("hiding the text cursor with a VT-52 escape.",DIM,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: MAIN.C E013 / E014 / E015 / E017 / S016 / F018 / F019 / F022, MOUSE.C S075 / S076 / F077 / F078, SOUND.C E061 / F062, OS.C S058 / S059, MEMINIT.C F448, DUNVIEW.C F097.  "
                "Data: graphic 562 G021, the six dungeon-view palettes, drawn as they appear in the file.  Cycle counts are from the 68000 instruction timings for movem.l and are an estimate before bus contention.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("interrupts.png")
print("interrupts.png", im.size)
