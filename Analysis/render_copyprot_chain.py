import os, math
from PIL import Image, ImageDraw, ImageFont
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240)
f_t=F(32,True); f_h=F(18,True); f_st=F(21,True); f_s=F(13.5) if False else F(14); f_m=F(12.5) if False else F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(2400,1720),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the copy protection chain",fill=FG,font=f_t)
d.text((40,68),"Six independent mechanisms, lettered A to F by the naming convention in the ReDMCSB source: every function and global that belongs to one carries the suffix "
               "COPYPROTECTION plus its letters. Verified against the six original STX images.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines,edge=BOXED):
    h=46+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=edge,width=2)
    d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+42
    for t,c,f in lines:
        d.text((x+15,yy),t,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
def arrow(x1,y1,x2,y2,col=BLUE):
    d.line([x1,y1,x2,y2],fill=col,width=3)
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    d.polygon([(x2,y2),(x2-ux*13-uy*7,y2-uy*13+ux*7),(x2-ux*13+uy*7,y2-uy*13-ux*7)],fill=col)
W=740; X1,X2,X3=40,820,1600
# --- the disk ---
y=118
y=box(X1,y,W,"The disk   -   track 0, side 0, sector 7",GOLD,[
 ("FDC flags 0x88: fuzzy bits plus a data-field CRC error.",FG,f_s),
 ("512 bytes, and the slot after it is renumbered 247 so an",FG,f_s),
 ("ordinary Read Sector 8 returns Record-Not-Found.",FG,f_s),
 ("Both live inside BOOTER, a file the FAT thinks is 1024 bytes.",FG,f_s),
 ("",DIM,f_s),
 ("  07 'PACE/FB'   09 'Seri'+5-byte serial   ..  E9 01",GOLD,f_m),
 ("  bytes 20..508 : only 0x68 and 0xE8   (489 bytes)",GOLD,f_m),
 ("  bytes 510,511 : 'F' 'B'",GOLD,f_m),
 ("",DIM,f_s),
 ("0xE9 0x01 is 489 little-endian - the sector states its own",FG,f_s),
 ("payload length. 0x68 and 0xE8 are the same character with",FG,f_s),
 ("bit 7 flipped: the bit the check reads.",FG,f_s),
 ("",DIM,f_s),
 ("Identical scheme in all six releases. The serial and the mix",GREEN,f_s),
 ("of 0x68/0xE8 differ in every one.",GREEN,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"E   -   is sector 7 real?",VIOLET,[
 ("Three validators, in COPYPROT.C:",FG,f_s),
 ("",DIM,f_s),
 ("  F210  ProcessEvent22_IsSector7Valid_NormalBytes",BLUE,f_m),
 ("        checks the PACE/FB signature and the trailing FB",DIM,f_m),
 ("  F277  IsSector7Valid_FuzzyBits",BLUE,f_m),
 ("        harvests bit 7 of bytes 20..508, packs them 16 at a",DIM,f_m),
 ("        time, compares each word with the PREVIOUS read",DIM,f_m),
 ("  F356  IsSector7Valid_ByteValuesAndFuzzyBitCount",BLUE,f_m),
 ("",DIM,f_s),
 ("The test wants the bits to DISAGREE between two reads.",RED,f_s),
 ("Zero differing words means a copier read the sector once and",RED,f_s),
 ("wrote a stable result: G418_LastEvent22Time = 0.",RED,f_s),
 ("",DIM,f_s),
 ("Scheduled on the ordinary timeline as event type 22.",FG,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"F   -   the check is hidden in the artwork",VIOLET,[
 ("Three GRAPHICS.DAT items are 68000 code, not bitmaps:",FG,f_s),
 ("",DIM,f_s),
 ("   21   CHECK_FUZZY_BITS_SECTOR_7   (nominally 16x12)",GOLD,f_m),
 ("  538   READ_SECTOR_7",GOLD,f_m),
 ("  548   a further protection blob",GOLD,f_m),
 ("",DIM,f_s),
 ("F137_PatchFunctionWithHiddenCodeLauncher patches a",FG,f_s),
 ("dungeon-view drawing function so the check runs as a side",FG,f_s),
 ("effect of rendering - and picks which one at random:",FG,f_s),
 ("",DIM,f_s),
 ("  M05_RANDOM(2) ? &F124_DrawSquareD1C",GOLD,f_m),
 ("                : &F125_DrawSquareD0L",GOLD,f_m),
 ("",DIM,f_s),
 ("There is no single call site to remove.",RED,f_s)])
Y1=y
# --- column 2 ---
y=118
y=box(X2,y,W,"A   -   you must be launched by START.PRG",VIOLET,[
 ("  F458_START_GetCommandLineParameters_COPYPROTECTIONA",BLUE,f_m),
 ("  F447_STARTEND_HangIfFalse_COPYPROTECTIONA:",BLUE,f_m),
 ("      if (!CommandLineParameterIsAUTO) for(;;);",RED,f_m),
 ("",DIM,f_s),
 ("Run DM.PRG straight from the desktop and it hangs in an",FG,f_s),
 ("infinite loop before drawing anything.",FG,f_s)])
y+=22
y=box(X2,y,W,"B   -   what disk is in the drive?",VIOLET,[
 ("  F452_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB",BLUE,f_m),
 ("",DIM,f_s),
 ("Closes GRAPHICS.DAT, forces media-change detection, and",FG,f_s),
 ("reads the disk raw into a scratch buffer to decide what it is.",FG,f_s)])
y+=22
y=box(X2,y,W,"D   -   the reads go around the OS",VIOLET,[
 ("  S080_CheckDMATransferCompletion_COPYPROTECTIONDF",BLUE,f_m),
 ("      btst #5,0xFA01     <- the MFP GPIP, directly",GOLD,f_m),
 ("",DIM,f_s),
 ("Sector reads are done by hand, polling the DMA line on the",FG,f_s),
 ("MFP rather than asking GEMDOS. G315_SectorsReadFailure and",FG,f_s),
 ("G316_SectorsReadPreviousFailure are then consulted by the",FG,f_s),
 ("main loop every 64 game ticks.",FG,f_s)])
y+=22
y=box(X2,y,W,"C   -   the code checksums itself",VIOLET,[
 ("Three routines in COPYPROT.C, each walking words from a",FG,f_s),
 ("function's entry until it meets 4E5E 4E75 - unlk A6 / rts:",FG,f_s),
 ("",DIM,f_s),
 ("  F079_GetChecksumAdd   seed 100, add",BLUE,f_m),
 ("  F413_GetChecksumEor   seed 10,  add then eor",BLUE,f_m),
 ("  F464_GetChecksumSub   seed 27,  subtract",BLUE,f_m),
 ("",DIM,f_s),
 ("Each first checks whether it was handed a jump-table entry",FG,f_s),
 ("(cmpi.w #0x4EF9) and follows it, so patching the table does",FG,f_s),
 ("not help. Three of the four checks run over the SAVE GAME",FG,f_s),
 ("function; touch it anywhere and all three fail.",FG,f_s)])
Y2=y
# --- column 3 ---
y=118
y=box(X3,y,W,"C   -   four checks, four consequences",RED,[
 ("MOVE.C:449      CHECKSUM_A  (Eor over SaveGame)",GOLD,f_m),
 ("  on any move to map > 2 where x%8==0 and y%4==0:",DIM,f_m),
 ("      x += y;  y -= x;      <- destination corrupted",RED,f_m),
 ("",DIM,f_s),
 ("COMMAND.C:128   CHECKSUM_B  (Sub over ProcessQueue)",GOLD,f_m),
 ("  on every mouse click:",DIM,f_m),
 ("      G440_StopSearchingMouseInput++",RED,f_m),
 ("",DIM,f_s),
 ("COMMAND.C:969   CHECKSUM_C  (Sub over SaveGame)",GOLD,f_m),
 ("  on the SAVE GAME command:",DIM,f_m),
 ("      close the inventory and return - no save happens",RED,f_m),
 ("",DIM,f_s),
 ("STARTND2.C:840  CHECKSUM_D  (Add over SaveGame)",GOLD,f_m),
 ("  while loading the dungeon, if it does NOT match:",DIM,f_m),
 ("      DungeonMapData is never allocated",RED,f_m)])
y+=22
y=box(X3,y,W,"The four constants, all six releases",ACC,[
 ("                   A       B       C       D",DIM,f_m),
 ("  1987-12-08    47601   58754   31843   45547",FG,f_m),
 ("  1987-12-11    15503    1707   23354    6293",FG,f_m),
 ("  v1.1          12275   40907   23228    6419",FG,f_m),
 ("  v1.2 EN       55317    1074   63073   57677",FG,f_m),
 ("  v1.2 DE       11857   64703   65173   55577",FG,f_m),
 ("  v1.3 FR       13781   58928    5414   59831",FG,f_m),
 ("",DIM,f_s),
 ("Read out of the six binaries: every constant changes in every",GREEN,f_s),
 ("release, which is exactly what a checksum over recompiled",GREEN,f_s),
 ("code must do. This was one of only four kinds of change",GREEN,f_s),
 ("between the two 1.0 builds three days apart.",GREEN,f_s)])
y+=22
y=box(X3,y,W,"Failure is never announced",RED,[
 ("No dialog, no message, nothing stops. A failed check sets one",FG,f_s),
 ("of several innocuous-looking flags:",FG,f_s),
 ("",DIM,f_s),
 ("  G189_StopAddingEvents      doors freeze, projectiles hang",RED,f_m),
 ("                             in the air, spells never expire",RED,f_m),
 ("  G073_StopFreeingMemory     the heap is never released",RED,f_m),
 ("  G022_IndirectStopExpiring  events stop expiring on movement",RED,f_m),
 ("  G240_Graphic559_State      acted on by odd/even, and nudged",RED,f_m),
 ("                             from unrelated code - the sound",RED,f_m),
 ("                             player adds 3, the sector check 4",RED,f_m),
 ("",DIM,f_s),
 ("G189 is set from five different places, each writing a",FG,f_s),
 ("different non-zero value: C00136_TRUE, C01113_TRUE,",FG,f_s),
 ("C65152_TRUE. The game breaks minutes later, somewhere else.",FG,f_s)])
arrow(X1+W+10,300,X2-10,300); arrow(X2+W+10,300,X3-10,300)
import numpy as np
a=np.array(im); bg=np.array(BG)
r=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=1))[0]
c=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=0))[0]
im.crop((0,0,int(c.max())+40,int(r.max())+34)).save("copyprotection_chain.png")
print("ok",Image.open("copyprotection_chain.png").size)
