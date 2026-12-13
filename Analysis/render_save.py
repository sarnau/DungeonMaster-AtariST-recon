import sys, os, struct, collections
exec(open("save_data.py").read())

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

IMW,IMH=3400,3000
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - saving and loading",fill=FG,font=f_t)
d.text((40,72),"A saved game is a 512-byte self-checking header, five obfuscated state blocks, and then the entire dungeon in exactly the DUNGEON.DAT layout.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

# ---------------------------------------------------------------- strip 1: the file
sy=112; SH=372
d.rounded_rectangle([40,sy,3360,sy+SH],10,fill=BOXBG,outline=BOXED,width=2)
d.text((60,sy+12),"ADMGAME.DAT for the shipped Dungeon Master dungeon - %s bytes, computed from DUNGEON.DAT and the loader's own padding rules"%("{:,}".format(SAVE_BYTES)),fill=ACC,font=f_h)

X0,X1=64,3336; BW=X1-X0
def bar(y,h,segs,total,cols,labels_above):
    x=X0
    for i,(nm,sz) in enumerate(segs):
        w=BW*sz/total
        d.rectangle([x,y,x+max(2,w),y+h],fill=cols[i%len(cols)],outline=(20,20,26))
        x+=w
    return
TOPSEGS=[("512-byte header",512)]+PARTS+[("the dungeon, DUNGEON.DAT layout",DUNGEON_BYTES)]
TC=[PINK,GOLD,ORANGE,GREEN,CYAN,VIOLET,BLUE]
bar(sy+56,44,TOPSEGS,SAVE_BYTES,TC,None)
def place(segs,total,y0,rows,font,cols,shorten=None):
    """leader lines from segment centres to non-overlapping labels on `rows` staggered rows"""
    items=[]; x=X0
    for i,(nm,sz) in enumerate(segs):
        w=BW*sz/total
        items.append((i,nm,sz,x+w/2,w)); x+=w
    last=[X0-10]*rows
    for k,(i,nm,sz,cx,w) in enumerate(items):
        t=shorten(nm,sz) if shorten else "%s  %s"%(nm,"{:,}".format(sz))
        if t is None: continue
        tw=d.textlength(t,font=font)
        r=k%rows
        lx=max(cx-tw/2, last[r]+14)
        lx=min(lx, X1-tw)
        last[r]=lx+tw
        ly=y0+r*20
        d.line([cx,y0-14,cx,ly-2],fill=(70,70,84))
        if abs(lx+tw/2-cx)>3: d.line([cx,ly-2,lx+tw/2,ly-2],fill=(70,70,84))
        d.text((lx,ly),t,fill=cols[i%len(cols)],font=font)
place(TOPSEGS,SAVE_BYTES,sy+114,3,f_b,TC)
# second bar: the dungeon expanded
d.text((64,sy+182),"the dungeon section, expanded:",fill=DIM,font=f_s)
DC=[BLUE,(96,160,210),CYAN,(96,190,180),GREEN,(110,180,120),GOLD,(210,180,80),ORANGE,
    (210,140,90),VIOLET,(150,130,200),PINK,(210,130,170),RED,(210,110,100),(140,150,170),(110,120,140),(255,255,255)]
bar(sy+204,40,DUNGEON_SECTIONS,DUNGEON_BYTES,DC,None)
def short(nm,sz):
    if BW*sz/DUNGEON_BYTES < 26: return None
    return nm.split(" x")[0].replace("ThingData ","").replace("ColumnsCumulativeSquareThingCount","ColumnCumulative").replace("SquareFirstThings","SquareFirstThings")
place(DUNGEON_SECTIONS,DUNGEON_BYTES,sy+258,3,f_xs,DC,short)
d.text((64,sy+SH-26),"DUNGEON.DAT itself is %s bytes; the saved copy is %s bytes larger because the loader pads every thing pool and adds 300 spare square-first-thing slots before the game starts."%("{:,}".format(DUNGEON_SIZE),"{:,}".format(DUNGEON_BYTES-DUNGEON_SIZE)),fill=DIM,font=f_s)

CA,CB,CC=40,1180,2320; CW=1060
TOP=sy+SH+40

# ================================================================ column A
y1=TOP
d.text((CA,y1),"F433 - the save dialog",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("F456_vzzz_START_DrawDisabledMenus();",BLUE,f_m),
 ("...read sector 7 of the game disk twice and compare its fuzzy bits...",BLUE,f_m),
 ("do {",BLUE,f_m),
 ("        F427_xxxx_DIALOG_Draw(message, \"PUT THE GAME SAVE DISK IN DRIVE A\",",BLUE,f_m),
 ("                              \"SAVE AND PLAY\", \"SAVE AND QUIT\", \"FORMAT FLOPPY\", \"CANCEL\", ...);",BLUE,f_m),
 ("        switch (F452_xxxx_FLOPPY_GetDiskTypeInDrive()) {",BLUE,f_m),
 ("                case C0_DISK_TYPE_GAME_DISK:                 \"CAN'T MODIFY GAME DISK\"",BLUE,f_m),
 ("                case C2_DISK_TYPE_SAVE_DISK_WRITE_PROTECTED: \"THAT DISK IS WRITE PROTECTED\"",BLUE,f_m),
 ("                case C3_DISK_TYPE_UNFORMATTED_DISK:          \"THAT DISK IS UNREADABLE\"",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("} while (!diskTypeIsSaveDiskWriteEnabled);",BLUE,f_m),
 ("Fdelete(\"A:\\\\DMGAME.BAK\");",BLUE,f_m),
 ("Frename(0, \"A:\\\\DMGAME.DAT\", \"A:\\\\DMGAME.BAK\");",BLUE,f_m),
 ("G521_i_GameFileHandle = Fcreate(\"A:\\\\DMGAME.DAT\", 0);",BLUE,f_m),
 ("",FG,f_s),
 ("Saving always renames the previous save to .BAK first, and the loader falls back to it if the .DAT is",GOLD,f_s),
 ("missing - so there is always one generation of history, and a save interrupted halfway through does not",GOLD,f_s),
 ("cost you the previous one. If the loader does use the backup it renames it back afterwards.",GOLD,f_s),
 ("",FG,f_s),
 ("Before any of that the save code reads track 0 sector 7 of the GAME disk twice in assembly and compares",FG,f_s),
 ("the 489 bytes of weak bits it finds there. If the two reads agree exactly, it loops forever. Saving is",RED,f_s),
 ("gated on the game disk being an original - a copy with stable bits never gets past the first dialog.",RED,f_s)])
y1+=20

d.text((CA,y1),"Save and Quit, Save and Play",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("L1342_ps_SaveHeader->SaveAndPlayChoice = L1338_B_SaveAndPlayChoice;",BLUE,f_m),
 ("...",BLUE,f_m),
 ("Fclose(G521_i_GameFileHandle);",BLUE,f_m),
 ("if (!L1338_B_SaveAndPlayChoice) {",BLUE,f_m),
 ("        F078_xzzz_MOUSE_ShowPointer();",BLUE,f_m),
 ("        F444_AA29_STARTEND_Endgame(FALSE);              /* never returns */",BLUE,f_m),
 ("}",BLUE,f_m),
 ("G524_B_RestartGameAllowed = TRUE;",BLUE,f_m),
 ("",FG,f_s),
 ("The choice is recorded in the header but the engine never reads it back - it only decides whether to fall",FG,f_s),
 ("straight into the endgame screen. What the save DOES set is G524_B_RestartGameAllowed, which is the flag",FG,f_s),
 ("that lets the party restart after dying. You cannot restart a game you have never saved.",GOLD,f_s),
 ("",FG,f_s),
 ("BUG0_57, fixed in 1.0b: the leader's hand object was removed before saving so its weight would not be",RED,f_s),
 ("added twice, and never put back - the object became an orphan. From 1.0b the weight is subtracted and",RED,f_s),
 ("added again around the write instead, and the object stays in hand.",RED,f_s)])
y1+=20

d.text((CA,y1),"GameID locks a save to its playthrough",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("G525_l_GameID = (long)M06_RANDOM(65536) * M06_RANDOM(65536);      /* new game */",BLUE,f_m),
 ("...",BLUE,f_m),
 ("if (G523_B_RestartGameRequested && (SaveHeader.GameID != G525_l_GameID)) {",BLUE,f_m),
 ("        L1367_pc_Message = G546_pc_D094_THATSNOTTHESAMEGAME;",BLUE,f_m),
 ("        goto T435_004;                                            /* ask again */",BLUE,f_m),
 ("}",BLUE,f_m),
 ("G525_l_GameID = SaveHeader.GameID;",BLUE,f_m),
 ("",FG,f_s),
 ("A 32-bit value minted once per playthrough as the product of two 16-bit randoms. After the party dies the",FG,f_s),
 ("restart path will only accept a save carrying that same GameID: you can reload the game you were playing,",FG,f_s),
 ("but you cannot swap in an older or borrowed save disk to undo the wipe. A normal load - one that is not a",FG,f_s),
 ("restart-after-death - skips the test entirely and simply adopts whatever GameID the file carries.",GOLD,f_s)])

y1+=20
d.text((CA,y1),"What the save leaves behind",fill=ACC,font=f_sh); y1+=34
y1=box(CA,y1,CW,None,FG,[
 ("G300_B_PartyIsSleeping = FALSE;",BLUE,f_m),
 ("G506_i_ActingChampionOrdinal = M00_INDEX_TO_ORDINAL(CM1_CHAMPION_NONE);",BLUE,f_m),
 ("G509_B_ActionAreaContainsIcons = TRUE;",BLUE,f_m),
 ("G599_ui_UseChampionIconOrdinalAsMousePointerBitmap = ...NONE;",BLUE,f_m),
 ("G441..G444 = the four default mouse and keyboard input tables;",BLUE,f_m),
 ("F003_aaaS_MAIN_ProcessNewPartyMap_COPYPROTECTIONE(G309_i_PartyMapIndex);",BLUE,f_m),
 ("",FG,f_s),
 ("START.C rebuilds the whole interface after every load. The open inventory, the acting champion, the",FG,f_s),
 ("pointer holding an object, the panel contents and the sleep state are all simply reset - the party wakes",FG,f_s),
 ("up standing, hands full but menus closed. Sleeping cannot be saved at all: the sleeping party gets its",FG,f_s),
 ("own input tables, so the save command never reaches the queue.",FG,f_s),
 ("",FG,f_s),
 ("What IS carried across is more surprising: G349_ul_LastRandomNumber. The random seed is part of",GOLD,f_s),
 ("GLOBAL_DATA, so a reloaded game replays the same rolls from the same point.",GOLD,f_s),
 ("",FG,f_s),
 ("BUG0_63: the ACTIVE_GROUP block survives F196_aozz_GROUP_InitializeActiveGroups - which runs BEFORE the",RED,f_s),
 ("read - only to be wiped a moment later by F194_hzzz_GROUP_RemoveAllActiveGroups inside F003. Creature",RED,f_s),
 ("behaviours, targets and individual directions are written to disk, read back, and then discarded.",RED,f_s),
 ("",FG,f_s),
 ("BUG0_61, fixed in 1.1: G374_l_WatchdogTime was not reset on a restart. Restart from a save whose game",RED,f_s),
 ("time is ahead of the watchdog and the very first main-loop iteration halts with SYSTEM ERROR 60.",RED,f_s)])

# ================================================================ column B
y2=TOP
d.text((CB,y2),"The 512-byte header - 256 words, and one of them is a lie",fill=ACC,font=f_sh); y2+=34
GRIDY=y2+28
y2=box(CB,y2,CW,None,FG,[("",FG,f_s)]*13+[
 ("The header is one disk sector exactly: 298 bytes of noise, then 214 bytes of data, with no padding. Two",FG,f_s),
 ("things hide in the noise. Word 10 is the obfuscation key for the whole second half. And word 127 is not",GOLD,f_s),
 ("noise at all - it is planted so that the fold over the first 128 words comes out equal to the plain sum",GOLD,f_s),
 ("of the second 128.",GOLD,f_s)])
# --- the word grid
GX,GY,CWid,CHt=CB+30,GRIDY,31,22
def wordcolor(w):
    if w==10:  return GOLD
    if w==127: return RED
    if w<128:  return (58,60,74)
    if w<149:  return (72,74,92)
    if w==149: return VIOLET
    if w<152:  return (90,92,110)
    if w==152: return PINK
    if w<155:  return ORANGE
    if w<171:  return GREEN
    if w<187:  return CYAN
    return (90,92,110)
for w in range(256):
    r,c=divmod(w,32)
    x=GX+c*CWid; y=GY+r*CHt
    d.rectangle([x,y,x+CWid-2,y+CHt-2],fill=wordcolor(w))
d.line([GX,GY+4*CHt-1,GX+32*CWid-2,GY+4*CHt-1],fill=(255,255,255),width=2)
LEG=[((58,60,74),"noise, words 0-126"),(GOLD,"word 10 = the key"),(RED,"word 127 = planted"),
     ((72,74,92),"noise 128-148"),(VIOLET,"Useless + Format"),(PINK,"SaveAndPlayChoice"),
     (ORANGE,"GameID"),(GREEN,"Keys[16]"),(CYAN,"Checksums[16]")]
lx=GX; ly=GY+8*CHt+8
for col,nm in LEG:
    d.rectangle([lx,ly,lx+13,ly+11],fill=col); d.text((lx+18,ly-2),nm,fill=DIM,font=f_xs)
    lx+=int(d.textlength(nm,font=f_xs))+38
    if lx>CB+CW-200: lx=GX; ly+=18
d.text((GX+32*CWid+14,GY+1*CHt),"words",fill=DIM,font=f_xs)
d.text((GX+32*CWid+14,GY+2*CHt),"0-127",fill=DIM,font=f_xs)
d.text((GX+32*CWid+14,GY+5*CHt),"words",fill=DIM,font=f_xs)
d.text((GX+32*CWid+14,GY+6*CHt),"128-255",fill=DIM,font=f_xs)
d.text((GX+32*CWid+14,GY+6*CHt+18),"obfuscated",fill=GOLD,font=f_xs)
y2+=20

d.text((CB,y2),"F430 writes it, F429 checks it",fill=ACC,font=f_sh); y2+=34
y2=box(CB,y2,CW,None,FG,[
 ("/* write: checksum is the plain sum of the 128 data words */",DIM,f_m),
 ("checksum = 0;  for (i = 128; i < 256; i++) checksum += buffer[i];",BLUE,f_m),
 ("last = 0;  counter = 32;",BLUE,f_m),
 ("do {  last += *p++ = M06_RANDOM(65536);",BLUE,f_m),
 ("      last ^= *p++ = M06_RANDOM(65536);",BLUE,f_m),
 ("      last -= *p++ = M06_RANDOM(65536);",BLUE,f_m),
 ("      if (--counter) last ^= *p++ = M06_RANDOM(65536);",BLUE,f_m),
 ("      else         { *p++ = last ^ checksum;  break; }        /* word 127 */",BLUE,f_m),
 ("} while ();",BLUE,f_m),
 ("F417_xxxx_SAVEUTIL_GetChecksumAndObfuscate(p, buffer[10], 128);   /* mask the data half */",BLUE,f_m),
 ("",FG,f_s),
 ("/* read: run the SAME fold over all 128 words, including the planted one */",DIM,f_m),
 ("expected = fold(buffer, 128);                       /* + ^ - ^ + ^ - ^ ... */",BLUE,f_m),
 ("F417_xxxx_SAVEUTIL_GetChecksumAndObfuscate(buffer + 128, buffer[10], 128);",BLUE,f_m),
 ("actual = 0;  for (i = 128; i < 256; i++) actual += buffer[i];",BLUE,f_m),
 ("return (expected == actual);",BLUE,f_m),
 ("",FG,f_s),
 ("The trick is that the fold's last operation on word 127 is an exclusive-or, so reading it back gives",GOLD,f_s),
 ("last ^ (last ^ checksum) = checksum. The header validates itself with no separate checksum field, and",GOLD,f_s),
 ("the value that does it is indistinguishable from the 127 random words around it.",GOLD,f_s),
 ("",FG,f_s),
 ("Chaos Strikes Back moved the key to word 29 and added Platform, DungeonID and 132 bytes of pass-through",DIM,f_s),
 ("data in the space Dungeon Master left unused - which is why CSB cannot read a DM save.",DIM,f_s)])
y2+=20

d.text((CB,y2),"The five parts",fill=ACC,font=f_sh); y2+=34
PT=[]
off=512
for i,(nm,sz) in enumerate(PARTS):
    PT.append(("   %d  %-14s %6d bytes @ %6d"%(i,nm,sz,off),GOLD,f_m2)); off+=sz
y2=box(CB,y2,CW,None,FG,[
 ("   #  part            size      offset",DIM,f_m2)]+PT+[
 ("",FG,f_s),
 ("SAVE_PART is just an address and a byte count, and the header has sixteen key and checksum slots. Only",FG,f_s),
 ("five are ever filled; the other eleven keys are still written as random numbers while their checksums are",FG,f_s),
 ("never touched. The sizes are not constants: the ACTIVE_GROUP block is MaximumActiveGroupCount x 16 and the two",FG,f_s),
 ("timeline blocks are EventMaximumCount x 12 and x 2, and both of those counts are themselves stored in",FG,f_s),
 ("GLOBAL_DATA - so the loader has to read part 0 before it knows how long parts 1, 3 and 4 are.",GOLD,f_s),
 ("",FG,f_s),
 ("For the shipped dungeon EventMaximumCount is 467 (100 + 257 groups + 60 projectiles + 50 explosions) and",FG,f_s),
 ("MaximumActiveGroupCount is a hard-coded 60.",FG,f_s),
 ("",FG,f_s),
 ("GLOBAL_DATA is 128 bytes of which 80 are a Useless[80] filler the engine explicitly clears and never",DIM,f_s),
 ("reads. PARTY is 3328 bytes because a CHAMPION on the Atari ST is 800 - the 32 x 29 portrait bitmap is",DIM,f_s),
 ("embedded in the structure. On platforms that keep a pointer instead it is 320.",DIM,f_s),
 ("",FG,f_s),
 ("The header buffer is allocated and never cleared, and F433 fills only part of it: aUnreferenced,",RED,f_s),
 ("Checksums[5..15] and bUnreferenced[138] are written to disk with whatever was in the heap. Around 180",RED,f_s),
 ("bytes of uninitialised memory go into every saved game.",RED,f_s)])

# ================================================================ column C
y3=TOP
d.text((CC,y3),"The obfuscation is a walking XOR",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("/* Obfuscation and deobfuscation are the same reversible operation */",DIM,f_m),
 ("unsigned int F417_xxxx_SAVEUTIL_GetChecksumAndObfuscate(buffer, key, wordCount)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        checksum = key;",BLUE,f_m),
 ("        do {",BLUE,f_m),
 ("                checksum += *buffer;          /* the plain word  */",BLUE,f_m),
 ("                *buffer  ^= key;              /* mask it         */",BLUE,f_m),
 ("                checksum += *buffer++;        /* and the masked word */",BLUE,f_m),
 ("                key      += wordCount;        /* the key walks   */",BLUE,f_m),
 ("        } while (--wordCount);",BLUE,f_m),
 ("        return checksum;",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",FG,f_s),
 ("The key advances by the part's own word count on every word, so the mask never repeats within a part and",FG,f_s),
 ("two parts of different lengths never share a key schedule even if they were given the same key. The",FG,f_s),
 ("checksum folds in both the plain and the masked value, which makes it sensitive to the key as well as to",FG,f_s),
 ("the data.",FG,f_s),
 ("",FG,f_s),
 ("It is a tamper check with a rolling mask, not encryption - but you cannot edit one byte of a save without",GOLD,f_s),
 ("recomputing that part's checksum, and the checksums live in the half of the header that is itself masked",GOLD,f_s),
 ("with a key buried in the other half.",GOLD,f_s),
 ("",FG,f_s),
 ("F418_xxxx_SAVEUTIL_GetChecksum computes the identical number without touching the buffer - it is used to",DIM,f_s),
 ("fill in the header before the parts are written. F420 obfuscates, writes, and then obfuscates again to",DIM,f_s),
 ("put live memory back the way it was: the running game is never left scrambled.",DIM,f_s)])
y3+=20

d.text((CC,y3),"Loading, in order",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("Fopen(\"A:\\\\DMGAME.DAT\")   or   Fopen(\"A:\\\\DMGAME.BAK\")   or   Fopen(\"A:\\\\DUNGEON.FTL\")",BLUE,f_m),
 ("F429_xxxx_STARTEND_IsReadSaveHeaderSuccessful(&header)",BLUE,f_m),
 ("if (restarting && header.GameID != G525_l_GameID) -> \"THAT'S NOT THE SAME GAME\"",BLUE,f_m),
 ("F419(&globalData, 128, header.Keys[0], header.Checksums[0])",BLUE,f_m),
 ("   ...copy 20 globals out of GLOBAL_DATA, including EventMaximumCount...",BLUE,f_m),
 ("if (!restarting) { F233_wzzz_TIMELINE_Initialize(); F196_aozz_GROUP_InitializeActiveGroups(); }",BLUE,f_m),
 ("F419(G375_ps_ActiveGroups, ...)  F419(&G407_s_Party, ...)",BLUE,f_m),
 ("F419(G370_ps_Events, ...)        F419(G371_pi_Timeline, ...)",BLUE,f_m),
 ("F434_xxxx_STARTEND_IsLoadDungeonSuccessful_COPYPROTECTIONC()",BLUE,f_m),
 ("",FG,f_s),
 ("The third fallback is the point: if there is no save at all, the loader tries A:\\DUNGEON.FTL, switches",GOLD,f_s),
 ("itself to new-game mode and starts a fresh dungeon from the save disk. That is how a custom dungeon was",GOLD,f_s),
 ("meant to be shipped.",GOLD,f_s),
 ("",FG,f_s),
 ("Note the order: the timeline is initialised BEFORE the events are read, and then overwritten wholesale.",FG,f_s),
 ("Both the event pool and the index heap are saved and restored verbatim, so a reloaded game resumes with",FG,f_s),
 ("every pending door movement, poison tick and spell timer exactly where it was.",FG,f_s),
 ("",FG,f_s),
 ("BUG0_63: the ACTIVE_GROUP block is faithfully saved and loaded - and then F196 runs anyway on a normal",RED,f_s),
 ("load and overwrites it. Creature behaviours and individual directions are silently lost on every reload.",RED,f_s)])
y3+=20

d.text((CC,y3),"And then the dungeon, verbatim",fill=ACC,font=f_sh); y3+=34
y3=box(CC,y3,CW,None,FG,[
 ("DUNGEON_HEADER                                    %5d bytes"%SZ['DUNGEON_HEADER'],GOLD,f_m2),
 ("MAP[MapCount]                                     %5d"%(MAPCOUNT*16),GOLD,f_m2),
 ("ColumnsCumulativeSquareThingCount[ColumnCount]    %5d"%(COLCOUNT*2),GOLD,f_m2),
 ("SquareFirstThings[SquareFirstThingCount]          %5d      (%d + 300 spare)"%((SQFIRSTCOUNT+300)*2,SQFIRSTCOUNT),GOLD,f_m2),
 ("TextData[TextDataWordCount]                       %5d"%(TEXTWORDS*2),GOLD,f_m2),
 ("ThingData for types 0..15                         %5d"%sum(RT[t]*BYTECOUNT[t] for t in range(16)),GOLD,f_m2),
 ("RawMapData                                        %5d"%RAWMAPBYTES,GOLD,f_m2),
 ("a two-byte checksum over all of the above             2      (1.2 only)",GOLD,f_m2),
 ("",FG,f_s),
 ("The same seven sections in the same order as the shipped DUNGEON.DAT. A save file is a dungeon file with",FG,f_s),
 ("live state bolted on the front - which is why the whole world persists: opened doors, moved objects, dead",FG,f_s),
 ("creatures, revealed texts, everything.",FG,f_s),
 ("",FG,f_s),
 ("It is not byte-identical to DUNGEON.DAT, though. On a NEW game F434 pads every thing pool from",GOLD,f_s),
 ("G236_auc_Graphic559_AdditionalThingCounts and appends 300 spare square-first-thing slots, and the header",GOLD,f_s),
 ("it writes back carries the padded counts. The saved dungeon is %s bytes where the original file is"%("{:,}".format(DUNGEON_BYTES),),GOLD,f_s),
 ("%s - %s bytes of room for things the player will create."%("{:,}".format(DUNGEON_SIZE),"{:,}".format(DUNGEON_BYTES-DUNGEON_SIZE)),GOLD,f_s),
 ("",FG,f_s),
 ("CHANGE3_15_IMPROVEMENT: 1.0 and 1.1 write the dungeon with F416_xxxx_SAVEUTIL_IsWriteBytesSuccessful and",FG,f_s),
 ("no checksum at all. 1.2 introduced F421 / F422, a plain running sum of every byte, and the two-byte total",FG,f_s),
 ("at the end - so only 1.2 can tell that a save's dungeon half has been corrupted. The same checksum was",FG,f_s),
 ("added to DUNGEON.DAT itself at the same time.",FG,f_s),
 ("",FG,f_s),
 ("CHANGE3_17_IMPROVEMENT: when a load fails 1.0 and 1.1 stop dead with SYSTEM ERROR 52. 1.2 draws",FG,f_s),
 ("'SAVED GAME DAMAGED!' and lets you try another disk - unless it is the very first load, which still hangs.",FG,f_s)])

BOT=max(y1,y2,y3)+26
d.text((40,BOT),"Sources: STARTND2.C F433 / F434 / F435, STARTND1.C F429 / F430, SAVEUTIL.C F415-F422, DEFS.H SAVE_HEADER / GLOBAL_DATA / SAVE_PART / PARTY / CHAMPION / DUNGEON_HEADER.  "
                "Data: DUNGEON.DAT section sizes and graphic 559 (G235_ThingDataByteCount at 3054, G236_AdditionalThingCounts at 3038).  "
                "The obfuscation, the checksums and the self-checking header were reimplemented and verified to round-trip.",fill=DIM,font=f_l)
im=im.crop((0,0,IMW,BOT+40))
im.save("save_load.png")
print("save_load.png", im.size)
