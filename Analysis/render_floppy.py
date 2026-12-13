import sys, os, struct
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
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90)
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200); ORANGE=(255,168,96)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

TRACKS=80; SPT=9; SECSZ=512
CAPACITY=TRACKS*SPT*SECSZ
SAVE_BYTES=48850

IMW,IMH=3400,3000
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the floppy layer",fill=FG,font=f_t)
d.text((40,72),"Four sector reads tell the game what disk is in the drive, a failed write tells it whether it can save, and the game formats blank disks itself.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip
sy=112; SH=560
d.rounded_rectangle([40,sy,3360,sy+SH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"F452_xxxx_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB - four probes, and everything the game knows about a disk",fill=ACC,font=f_h)

# --- the decision tree
NX,NY,NW,NH,GAPY=90,sy+64,470,64,34
def node(x,y,w,h,text,col,sub=None):
    d.rounded_rectangle([x,y,x+w,y+h],8,fill=(26,26,32),outline=col,width=2)
    d.text((x+14,y+10 if sub else y+h/2-9),text,fill=col,font=f_b)
    if sub: d.text((x+14,y+30),sub,fill=DIM,font=f_xs)
    return y+h
def arrow(x,y1,y2,label=None,col=DIM):
    d.line([x,y1,x,y2],fill=col,width=2)
    d.polygon([(x-5,y2-8),(x+5,y2-8),(x,y2)],fill=col)
    if label: d.text((x+10,(y1+y2)/2-8),label,fill=col,font=f_xs)
y=NY
y=node(NX,y,NW,NH,"Floprd  track 0, sector 1, TWO sectors",BLUE,"the boot sector and the one after it")
arrow(NX+40,y,y+GAPY,"succeeds")
node(NX+NW+80,y+2,300,44,"UNFORMATTED DISK",RED)
d.line([NX+NW,y-NH/2,NX+NW+80,y+24],fill=RED,width=2)
d.text((NX+NW+8,y-NH/2-18),"fails",fill=RED,font=f_xs)
y=node(NX,y+GAPY,NW,NH,"Floprd  track 0, sector 10",BLUE,"a normal 9-sector track has no sector 10")
arrow(NX+40,y,y+GAPY,"succeeds")
y2=node(NX+NW+80,y+2,300,44,"a SAVE DISK - keep going",GOLD)
d.line([NX+NW,y-NH/2,NX+NW+80,y+24],fill=GOLD,width=2)
d.text((NX+NW+8,y-NH/2-18),"fails",fill=GOLD,font=f_xs)
y=node(NX,y+GAPY,NW,NH,"Floprd  track 0, sector 247",BLUE,"slot 8 of track 0, renumbered")
arrow(NX+40,y,y+GAPY,"succeeds")
d.line([NX+NW,y-NH/2,NX+NW+80,y-NH/2],fill=GOLD,width=2)
d.text((NX+NW+8,y-NH/2-18),"fails",fill=GOLD,font=f_xs)
y=node(NX,y+GAPY,NW,NH,'strcmp(buffer,      "Copyright (c) 1987, Software Heaven, Inc.")',GREEN,'and strcmp(&buffer[128], "DungeonMaster")')
arrow(NX+40,y,y+GAPY,"both match")
d.line([NX+NW,y-NH/2,NX+NW+80,y-NH/2],fill=GOLD,width=2)
d.text((NX+NW+8,y-NH/2-18),"either differs",fill=GOLD,font=f_xs)
y=node(NX,y+GAPY,NW,NH,"GAME DISK",GREEN,"cannot be written to, and the game refuses to try")
# the write-protect branch
WX=NX+NW+80
d.text((WX,sy+300),"F449_xxxx_FLOPPY_IsDiskWriteProtected",fill=GOLD,font=f_b)
for i,l in enumerate([
 "Floprd (buffer, ..., SECTOR_1, TRACK_0, SIDE_0, ONE_SECTOR);",
 "return (Flopwr(buffer, ..., SECTOR_1, TRACK_0, SIDE_0, ONE_SECTOR)",
 "        == CM13_ERROR_EWRPRO_MEDIUM_WRITE_PROTECTED);"]):
    d.text((WX,sy+324+i*19),l,fill=BLUE,font=f_m)
d.text((WX,sy+392),"It reads the boot sector and writes it straight back. There is no",fill=FG,font=f_s)
d.text((WX,sy+412),"status line to ask - the only way to find out whether a disk is",fill=FG,font=f_s)
d.text((WX,sy+432),"write protected is to try to write to it and read the error code.",fill=FG,font=f_s)
d.text((WX,sy+462),"SAVE DISK WRITE PROTECTED   or   SAVE DISK WRITE ENABLED",fill=GOLD,font=f_b)

# --- the disk map
DX=1900; DY=sy+62
d.text((DX,DY-28),"A save disk as the game formats it: 80 tracks, 9 sectors, ONE side",fill=GOLD,font=f_b)
SW,SHh=104,44
for s in range(SPT):
    x=DX+s*(SW+6)
    lab="%d"%(s+1); col=(60,62,76); tc=DIM
    if s==0: col=(52,74,90); tc=BLUE; lab="1"
    d.rectangle([x,DY,x+SW,DY+SHh],fill=col,outline=(90,92,110))
    d.text((x+SW/2-6,DY+14),lab,fill=tc,font=f_b)
d.text((DX,DY+SHh+8),"track 0 of a formatted blank - sector 1 is the boot sector Protobt writes",fill=DIM,font=f_xs)
DY2=DY+96
d.text((DX,DY2-24),"track 0 of the GAME disk, as the protection made it",fill=GOLD,font=f_b)
GAME=[("1",DIM,(60,62,76)),("2",DIM,(60,62,76)),("3",DIM,(60,62,76)),("4",DIM,(60,62,76)),
      ("5",DIM,(60,62,76)),("6",DIM,(60,62,76)),("7",PINK,(80,50,64)),("247",GREEN,(46,74,56)),
      ("9",DIM,(60,62,76)),("10",CYAN,(46,66,80))]
for s,(lab,tc,col) in enumerate(GAME):
    x=DX+s*(SW+6)
    if x+SW>3340: break
    d.rectangle([x,DY2,x+SW,DY2+SHh],fill=col,outline=(90,92,110))
    d.text((x+SW/2-d.textlength(lab,font=f_b)/2,DY2+14),lab,fill=tc,font=f_b)
d.text((DX,DY2+SHh+8),"sector 7 carries 489 bytes of fuzzy bits; slot 8 is renumbered 247 and holds the",fill=DIM,font=f_xs)
d.text((DX,DY2+SHh+24),"vendor strings; sector 10 exists at all only because the track was custom written.",fill=DIM,font=f_xs)
d.text((DX,DY2+SHh+52),"   80 tracks x 9 sectors x 512 bytes x 1 side = %s bytes"%("{:,}".format(CAPACITY)),fill=GOLD,font=f_m2)
d.text((DX,DY2+SHh+72),"   a saved game is %s bytes, so the .DAT and its .BAK use %.0f %% of it"%("{:,}".format(SAVE_BYTES),200.0*SAVE_BYTES/CAPACITY),fill=GOLD,font=f_m2)
d.text((DX,DY2+SHh+104),"Single sided, in 1987, when every ST sold for two years had been double",fill=FG,font=f_s)
d.text((DX,DY2+SHh+124),"sided - so a save disk written on anyone's machine reads on the earliest",fill=FG,font=f_s)
d.text((DX,DY2+SHh+144),"520ST with a single-sided drive.",fill=FG,font=f_s)
d.text((DX,DY2+SHh+176),"Nine sectors, not the ten or eleven that ST formatters of the era liked to",fill=FG,font=f_s)
d.text((DX,DY2+SHh+196),"squeeze on, and interleave 1 - the safest possible format, on the assumption",fill=FG,font=f_s)
d.text((DX,DY2+SHh+216),"that a player's blank disk might be anything.",fill=FG,font=f_s)

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+SH+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"Asking the drive what it is holding",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("if (referenceCountBackup = G631_i_GraphicsDatFileReferenceCount) {",BLUE,f_m),
 ("        G631_i_GraphicsDatFileReferenceCount = 1;",BLUE,f_m),
 ("        F478_gzzz_MEMORY_CloseGraphicsDat_COPYPROTECTIONDF();",BLUE,f_m),
 ("}",BLUE,f_m),
 ("buffer = F468_ozzz_MEMORY_Allocate(1024L, C0_ALLOCATION_TEMPORARY_ON_TOP_OF_HEAP);",BLUE,f_m),
 ("F450_xxxx_FLOPPY_ForceMediaChangeDetection();",BLUE,f_m),
 ("...the four probes...",BLUE,f_m),
 ("F469_rzzz_MEMORY_FreeAtHeapTop(1024L);",BLUE,f_m),
 ("if (referenceCountBackup) {",BLUE,f_m),
 ("        F477_izzz_MEMORY_OpenGraphicsDat_COPYPROTECTIONDF();",BLUE,f_m),
 ("        G631_i_GraphicsDatFileReferenceCount = referenceCountBackup;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Every call closes GRAPHICS.DAT and reopens it afterwards, restoring the reference count by hand, because",FG,f_s),
 ("the probes go behind GEMDOS straight to the BIOS and a file left open across a disk swap is a file handle",GOLD,f_s),
 ("pointing at the wrong disk. BUG0_62 is what happens when that dance is skipped: pull the game disk at the",RED,f_s),
 ("wrong moment on the entrance screen and you get SYSTEM ERROR 41.",RED,f_s),
 ("",FG,f_s),
 ("The 1024-byte buffer is a temporary heap allocation, taken and released around every single call - which",FG,f_s),
 ("is why F452 can be called from inside a dialog loop that runs once a second while the player hunts for",FG,f_s),
 ("the right floppy.",FG,f_s)])
y1+=20

d.text((CA,y1),"Making GEMDOS forget",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("VOID F450_xxxx_FLOPPY_ForceMediaChangeDetection()",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        Rwabs(C0_READ_WITH_MEDIA_CHANGE, NULL, C2_TWO_SECTORS, C0_LOGICAL_SECTOR_0, C0_FLOPPY_DRIVE_A);",BLUE,f_m),
 ("        Fsfirst(\"F\", C0_FILE_ATTRIBUTES);   /* look for a file called F in the current folder */",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("Two calls, neither of which cares about its result. The Rwabs asks the BIOS to read with media-change",FG,f_s),
 ("checking, and the Fsfirst forces GEMDOS to walk the directory - between them they make the OS throw away",FG,f_s),
 ("everything it has cached about the disk. Without it the game would keep seeing the previous floppy's",GOLD,f_s),
 ("file system after a swap.",GOLD,f_s),
 ("",FG,f_s),
 ("Chaos Strikes Back replaced this with something considerably more aggressive, lifted from Atari's own",FG,f_s),
 ("Rainbow TOS Release Notes: it installs replacement routines over the three BIOS vectors hdv_bpb,",FG,f_s),
 ("hdv_mediach and hdv_rw, calls Fopen on a file that does not exist, and lets its own handlers answer",FG,f_s),
 ("MED_CHANGED and E_CHNG for the drive it cares about before restoring the vectors:",FG,f_s),
 ("",FG,f_s),
 ("   move.l  C0x0472_ADDRESS_SYSTEM_VARIABLE_hdv_bpb, defaultBPBVector",BLUE,f_m2),
 ("   move.l  C0x047E_ADDRESS_SYSTEM_VARIABLE_hdv_mediach, defaultMediaChangeVector",BLUE,f_m2),
 ("   move.l  C0x0476_ADDRESS_SYSTEM_VARIABLE_hdv_rw, defaultRWBlocksVector",BLUE,f_m2),
 ("   ...replace all three, Fopen(\"A:\\\\F\"), restore all three...",BLUE,f_m2),
 ("",FG,f_s),
 ("It is a documented Atari technique, and it is the only place in either game where TOS is lied to rather",DIM,f_s),
 ("than merely bypassed.",DIM,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"The game formats your blank disk for you",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("byteCount = G648_l_AvailableHeapMemoryByteCount;      /* ALL the temporary heap */",BLUE,f_m),
 ("buffer = F468_ozzz_MEMORY_Allocate(byteCount, C0_ALLOCATION_TEMPORARY_ON_TOP_OF_HEAP);",BLUE,f_m),
 ("for (track = 0; track < 80; track++)",BLUE,f_m),
 ("        Flopfmt(buffer, C0L_FILLER, C0_FLOPPY_DRIVE_A, C9_SECTORS_PER_TRACK, track,",BLUE,f_m),
 ("                C0_SIDE_0, C1_INTERLEAVE, C0x87654321_MAGIC,",BLUE,f_m),
 ("                (track <= 1) ? 0 : 0xE5E5);           /* virgin filler byte */",BLUE,f_m),
 ("Protobt(buffer, C0x01000001_SERIAL_RANDOM, C2_80_TRACKS_SINGLE_SIDED, C0_DISK_NOT_EXECUTABLE);",BLUE,f_m),
 ("Flopwr(buffer, C0L_FILLER, C0_FLOPPY_DRIVE_A, C001_SECTOR_1, C0_TRACK_0, C0_SIDE_0, C1_ONE_SECTOR);",BLUE,f_m),
 ("F469_rzzz_MEMORY_FreeAtHeapTop(byteCount);",BLUE,f_m),
 ("",FG,f_s),
 ("FORMAT FLOPPY on the save dialog is not a shell-out to anything - the game formats all eighty tracks",GOLD,f_s),
 ("itself with the XBIOS, builds a boot sector with Protobt and writes it. On a machine with no hard disk",GOLD,f_s),
 ("and no desktop running, that is the difference between being able to save and not.",GOLD,f_s),
 ("",FG,f_s),
 ("Three details worth reading. The buffer is the WHOLE remaining temporary heap, because Flopfmt wants a",FG,f_s),
 ("track's worth of scratch and the game has no idea how much that is. 0x87654321 is the magic number",FG,f_s),
 ("Flopfmt requires as proof the caller means it. And tracks 0 and 1 are filled with zero while every other",FG,f_s),
 ("track is filled with 0xE5E5 - the traditional 'never written' pattern, so a half-formatted disk still",GOLD,f_s),
 ("looks empty rather than looking like data.",GOLD,f_s),
 ("",FG,f_s),
 ("Chaos Strikes Back split this into F453_xxxx_FLOPPY_IsFormatDiskSuccessful, which checks the result of",DIM,f_s),
 ("every Flopfmt and reports failure instead of leaving a half-formatted disk in the drive.",DIM,f_s)])
y2+=20

d.text((CB,y2),"Requiring the game disk",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("BOOLEAN F428_AA39_DIALOG_RequireGameDiskInDrive_NoDialogDrawn(forceDialog, modalDialog)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        noDialogDrawn = TRUE;",BLUE,f_m),
 ("        while (forceDialog || F452_xxxx_FLOPPY_GetDiskTypeInDrive_COPYPROTECTIONB()) {",BLUE,f_m),
 ("                noDialogDrawn = forceDialog = FALSE;",BLUE,f_m),
 ("                F427_xxxx_DIALOG_Draw(message, \"PUT THE GAME DISK IN DRIVE A\", \"OK\", ...);",BLUE,f_m),
 ("                F424_xxxx_DIALOG_GetChoice(C1_ONE_CHOICE, modalDialog);",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("        return noDialogDrawn;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("F452 returns C0_DISK_TYPE_GAME_DISK, which is zero - so the loop condition reads 'while the disk in the",FG,f_s),
 ("drive is NOT the game disk'. The whole disk-swapping experience of Dungeon Master is this one while loop,",GOLD,f_s),
 ("called from eleven places: before loading graphics, before saving, on every map change that needs the",GOLD,f_s),
 ("disk, and at the top and bottom of the save dialog.",GOLD,f_s),
 ("",FG,f_s),
 ("It returns whether it had to ask, and several callers use that to decide whether to fade the palette back",FG,f_s),
 ("in afterwards.",FG,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"Underneath: talking to the drive directly",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("S465_qzzz_COPYPROTECTIOND_ReadSector247:",BLUE,f_m),
 ("        tst.w   C0x043E_ADDRESS_SYSTEM_VARIABLE_flock   /* the OS DMA semaphore */",BLUE,f_m),
 ("        bne.s   T465_001",BLUE,f_m),
 ("        move.w  #1,C0x043E_ADDRESS_SYSTEM_VARIABLE_flock",BLUE,f_m),
 ("        move.w  #259,G625_i_FloppyDriveDMATimeout_COPYPROTECTIONDF(A4)",BLUE,f_m),
 ("        move.w  #TRUE,G624_B_FloppyDriveTurnedOn_COPYPROTECTIONDF(A4)",BLUE,f_m),
 ("        movea.w #0x8800,A1                     /* the PSG */",BLUE,f_m),
 ("        ori     #0x0700,SR                     /* mask ALL interrupts */",BLUE,f_m),
 ("        move.b  #0x0E,(A1)                     /* PSG port A */",BLUE,f_m),
 ("        ...turn on drive 0 and its light, select side 0...",BLUE,f_m),
 ("        move    D1,SR",BLUE,f_m),
 ("",FG,f_s),
 ("The copy protection cannot use the XBIOS, because it needs a sector the file system does not believe in.",FG,f_s),
 ("So it drives the hardware itself: the floppy select lines are on the SOUND CHIP's port A, the sector",GOLD,f_s),
 ("number goes to the FDC through the DMA mode register at 0xFF8606, and the whole sequence runs with the",GOLD,f_s),
 ("interrupt mask at 7 so nothing can preempt it.",GOLD,f_s),
 ("",FG,f_s),
 ("It sets a timeout of 259 vertical blanks - about five seconds - and returns immediately. The transfer is",FG,f_s),
 ("then polled from the vertical blank handler:",FG,f_s),
 ("",FG,f_s),
 ("   btst    #5,0xFA01          /* MFP GPIP bit 5: DMA still running? */",BLUE,f_m2),
 ("   ...",BLUE,f_m2),
 ("   move.w  D0,(A1)            /*  0  the read succeeded            */",BLUE,f_m2),
 ("                              /* -1  the DMA reported an error     */",BLUE,f_m2),
 ("                              /* -2  the read timed out            */",BLUE,f_m2),
 ("                              /* -8  the FDC said RECORD NOT FOUND */",BLUE,f_m2),
 ("",FG,f_s),
 ("and RECORD NOT FOUND is not a failure here - it is the expected answer on a copied disk, and it is what",GOLD,f_s),
 ("the protection is looking for.",GOLD,f_s)])
y3+=20

d.text((CC,y3),"Turning the motor off",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("S081_aaao_COPYPROTECTIONDF_TurnOffFloppyDrive:",BLUE,f_m),
 ("        tst.w   C0x043E_ADDRESS_SYSTEM_VARIABLE_flock",BLUE,f_m),
 ("        bne.s   T081_001                /* the disk is busy - leave it alone */",BLUE,f_m),
 ("        move.w  0x8604,D0               /* DMA data register */",BLUE,f_m),
 ("        btst    #7,D0                   /* 0 = motor on, 1 = motor off */",BLUE,f_m),
 ("        bne.s   T081_001",BLUE,f_m),
 ("        movea.w #0x8800,A0              /* the PSG again */",BLUE,f_m),
 ("        ori     #0x0700,SR",BLUE,f_m),
 ("        move.b  #14,(A0)                /* port A */",BLUE,f_m),
 ("        or.b    (A0),D0                 /* set bits 0-2: deselect both drives */",BLUE,f_m),
 ("        move.b  D0,2(A0)",BLUE,f_m),
 ("        move    D1,SR",BLUE,f_m),
 ("",FG,f_s),
 ("The vertical blank handler calls this every frame while G624_B_FloppyDriveTurnedOn is set. TOS leaves the",FG,f_s),
 ("motor spinning for a couple of seconds after a read; Dungeon Master stops it as soon as the DMA finishes",GOLD,f_s),
 ("- which is why the drive light goes out the instant a level finishes loading, and why the game is quieter",GOLD,f_s),
 ("than most software of its era.",GOLD,f_s)])
y3+=20

d.text((CC,y3),"What Chaos Strikes Back added",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("   F451_xxxx_FLOPPY_Initialize        reads _nflops at 0x04A6; with two drives the save disk",GOLD,f_m2),
 ("                                      lives in B: and the game disk never has to leave A:",GOLD,f_m2),
 ("   F452 takes a drive type            and every message gets its drive letter substituted",GOLD,f_m2),
 ("                                      into it by F414_..._ReplaceTildeByDriveLetterInString",GOLD,f_m2),
 ("   C4_DISK_TYPE_NO_DISK               a fifth disk type, so 'THERE IS NO DISK IN DRIVE B:'",GOLD,f_m2),
 ("                                      can be said instead of 'that disk is unreadable'",GOLD,f_m2),
 ("   F453_..._IsFormatDiskSuccessful    formatting can now fail and say so",GOLD,f_m2),
 ("   F455_xxxx_FLOPPY_DecompressDungeon a second decompressor, for the dungeon this time",GOLD,f_m2),
 ("",FG,f_s),
 ("F455 is worth a look on its own. It is a static Huffman-ish coder with a fixed shape: a two-bit prefix",FG,f_s),
 ("chooses between a table of the four most common bytes, a table of the sixteen next most common, and a",FG,f_s),
 ("raw byte - the two tables being the first twenty bytes of the compressed stream.",FG,f_s),
 ("",FG,f_s),
 ("   0xx          index into the table of 4 most common bytes",BLUE,f_m2),
 ("   10 xxxx      index into the table of 16 less common bytes",BLUE,f_m2),
 ("   11 xxxxxxxx  a literal byte",BLUE,f_m2),
 ("",FG,f_s),
 ("Three bits for the commonest bytes, six for the next sixteen, ten for everything else - which on a",FG,f_s),
 ("dungeon file full of repeated square bytes and 0xFF thing terminators is a very good trade. Dungeon",FG,f_s),
 ("Master ships its dungeon uncompressed; Chaos Strikes Back needed the room.",FG,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: FLOPPY1.C F449 / F450, FLOPPY2.C F451-F455, STARTND2.C F432 / F433 / F435, DIALOG.C F428, COPYPROT.C S465 / S080 / S081, MAIN.C E017.  "
                "Hardware: the PSG port A at 0xFF8800 for drive select, the DMA mode/status register at 0xFF8606, the FDC through 0xFF8604, MFP GPIP bit 5 at 0xFFFA01, and the flock semaphore at 0x043E.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("floppy_layer.png")
print("floppy_layer.png", im.size)
