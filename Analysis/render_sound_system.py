import sys, os, struct, csv, math
sys.path.insert(0,"../decomp/tools")
import dmgfx
from PIL import Image, ImageDraw, ImageFont
exec(open("decode_sounds.py").read().split("# ---- rebuild")[0].replace('print("%-5s','#print("%-5s').replace('    print("%-5d','    #print("%-5d').replace('print("exact','#print("exact'))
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
f_t=F(32,True); f_h=F(18,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12); f_w=F(12)
rows=list(csv.DictReader(open("sounds_v2.csv")))
im=Image.new('RGB',(2340,1800),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the sound system",fill=FG,font=f_t)
d.text((40,68),"4-bit PCM with run-length compression, pushed through the YM2149 square-wave chip by an MFP Timer A interrupt 5486 times a second. "
               "The Atari ST has no sound DMA; every sample is written by hand.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=46+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+42
    for t,c,f in lines: d.text((x+15,yy),t,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
def arrow(x1,y1,x2,y2,col=BLUE):
    d.line([x1,y1,x2,y2],fill=col,width=3)
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    d.polygon([(x2,y2),(x2-ux*13-uy*7,y2-uy*13+ux*7),(x2-ux*13+uy*7,y2-uy*13-ux*7)],fill=col)
W=700; X1=40; X2=790
y=118
y=box(X1,y,W,"1.  a game event asks for a sound",VIOLET,[
 ("  F064_SOUND_RequestPlay_COPYPROTECTIOND(index, x, y, mode)",BLUE,f_m),
 ("",DIM,f_s),
 ("Three modes:",FG,f_s),
 ("  0  PLAY IMMEDIATELY      stops whatever is playing",GOLD,f_m),
 ("  1  PLAY IF PRIORITIZED   competes for the single slot",GOLD,f_m),
 ("  2  PLAY ONE TICK LATER   queued as timeline event 20",GOLD,f_m),
 ("",DIM,f_s),
 ("Mode 0 is used for a blocked move, a swallow, a teleporter",FG,f_s),
 ("buzz and the death scream. Mode 2 exists so an attack sound",FG,f_s),
 ("can be heard before the damage sound that follows it.",FG,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"2.  distance decides loud, soft or silent",VIOLET,[
 ("  dist = |x - partyX| + |y - partyY|        (Manhattan)",BLUE,f_m),
 ("  dist < LoudDistance  ->  loud amplitude table",GOLD,f_m),
 ("  dist < SoftDistance  ->  soft amplitude table",GOLD,f_m),
 ("  otherwise            ->  return, nothing is played",RED,f_m),
 ("",DIM,f_s),
 ("A sound on another map is dropped outright unless mode 0.",FG,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"3.  one slot, and priority breaks the tie",VIOLET,[
 ("  if (PendingSoundIndex == -1)",BLUE,f_m),
 ("  || (loud > PendingSoundLoud)",BLUE,f_m),
 ("  || (loud == PendingSoundLoud && Priority > pending Priority)",BLUE,f_m),
 ("        PendingSoundIndex = index",BLUE,f_m),
 ("",DIM,f_s),
 ("Exactly one sound per game tick. Loud always beats soft;",FG,f_s),
 ("only on a tie does Priority decide. SCREAM is 110, the",FG,f_s),
 ("highest; SWALLOW is 2, the lowest.",FG,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"4.  F060_SOUND_Play arms the hardware",VIOLET,[
 ("  Giaccess  PSG reg 11, 12 = 0      envelope frequency",BLUE,f_m),
 ("  Giaccess  PSG reg 7  |= 0x3F      tone + noise off, A B C",BLUE,f_m),
 ("  if (Period > 10):",BLUE,f_m),
 ("      Super(); move.b Period, 0xFFFFFA1F   MFP Timer A data",GOLD,f_m),
 ("  set NextSoundSample, RemainingSampleCount, RepeatCount = 0",BLUE,f_m),
 ("  point at the loud or the soft amplitude table",BLUE,f_m),
 ("  Jenabint(13)                       enable Timer A",GOLD,f_m),
 ("",DIM,f_s),
 ("MFP clock 2 457 600 Hz, prescale /4, so the rate is",FG,f_s),
 ("2457600 / (4 x Period). Every sound in the table uses",FG,f_s),
 ("Period 112 = 5486 Hz; the door sound on the main menu uses",FG,f_s),
 ("145 = 4237 Hz.",FG,f_s)])
arrow(X1+W/2,y+6,X1+W/2,y+40); y+=46
y=box(X1,y,W,"5.  E061 - the Timer A interrupt, once per sample",VIOLET,[
 ("  RemainingSampleCount--; if zero, disable Timer A and stop",BLUE,f_m),
 ("  if RepeatCount:  RepeatCount--, hold, rte",BLUE,f_m),
 ("  else: read the next nibble",BLUE,f_m),
 ("        NextSoundSample is a HALF-BYTE address: lsr.l #1",GOLD,f_m),
 ("        puts bit 0 in carry to choose high or low nibble",GOLD,f_m),
 ("        nibble != 0 -> three long writes to 0x8800, one",BLUE,f_m),
 ("                       each for PSG channel A, B and C",BLUE,f_m),
 ("        nibble == 0 -> decode a run length (below)",RED,f_m),
 ("  bclr #5, 0xFFFFFA0F      clear the in-service bit",BLUE,f_m),
 ("",DIM,f_s),
 ("Each table entry is a longword holding both the PSG register",FG,f_s),
 ("select and the data, so one move.l does a whole register",FG,f_s),
 ("write. All three channels get the same amplitude.",FG,f_s)])
# right column
y2=118
y2=box(X2,y2,W,"The format: 4-bit PCM with an RLE escape",GOLD,[
 ("  word 0     playback length, in interrupt ticks",BLUE,f_m),
 ("  then       nibbles, high half of each byte first",BLUE,f_m),
 ("",DIM,f_s),
 ("  nibble 1..15   one tick at that amplitude",FG,f_m),
 ("  nibble 0       escape: read further nibbles, three bits",RED,f_m),
 ("                 at a time, while bit 3 is set; the value v",RED,f_m),
 ("                 holds the PREVIOUS amplitude for v+3 ticks",RED,f_m),
 ("",DIM,f_s),
 ("So the stream is shorter than the sound. Expanding it for all",GREEN,f_s),
 ("21 sounds reproduces the header count exactly in 18 of them",GREEN,f_s),
 ("and lands one tick short in the other three, where the data",GREEN,f_s),
 ("ends on a half byte.",GREEN,f_s),
 ("",DIM,f_s),
 ("Expansion runs from 1.07x (COMBAT) to 2.19x (SPELL).",FG,f_s)])
y2+=22
y2=box(X2,y2,W,"Where the data lives",GOLD,[
 ("  GRAPHICS.DAT 533-555, LZW-compressed like the artwork",BLUE,f_m),
 ("     minus 538 and 548, which are 68000 code, not sound",RED,f_m),
 ("  the table  G060_Graphic562_Sounds[22] at 562 + 58",BLUE,f_m),
 ("",DIM,f_s),
 ("  typedef struct {                        8 bytes",FG,f_m),
 ("     int  GraphicIndex;",FG,f_m),
 ("     unsigned char  _, Period, Priority, _;",FG,f_m),
 ("     unsigned char  LoudDistance, SoftDistance;",FG,f_m),
 ("  } SOUND;",FG,f_m)])
y2+=22
y2=box(X2,y2,W,"The copy protection rides along",RED,[
 ("F064 counts every immediate sound request. On the 88th, if",FG,f_s),
 ("no floppy read is in flight, it reads sector 247 straight",FG,f_s),
 ("from the disk and adds 3 to G240_Graphic559_State - turning",FG,f_s),
 ("it odd. F065 then sees the odd value on the next sound",FG,f_s),
 ("played, clears the sector-247 failure flags and adds 1 to",FG,f_s),
 ("make it even again.",FG,f_s),
 ("",DIM,f_s),
 ("The sound player is a disk-check timer.",RED,f_s)])
# waveforms
y2+=26
d.text((X2,y2),"The 21 samples, decoded",fill=FG,font=F(20,True)); y2+=30
WW=W; hgt=26
for i,r in enumerate(rows):
    if r['index']=='20': continue
    g=raw(int(r['graphic'])); want,out,_=decode(g)
    x0=X2; yy=y2
    n=len(out)
    step=max(1,n//(WW-260))
    prev=None
    for px in range(WW-260):
        k=px*step
        if k>=n: break
        v=out[k]
        h=int(hgt*(v/15.0))
        d.line([x0+250+px, yy+hgt-h, x0+250+px, yy+hgt],fill=(120,190,255))
    d.text((x0,yy+4),"%-2s %-26s %5.3fs"%(r['index'],r['name'][:26],float(r['seconds'])),fill=DIM,font=f_w)
    y2+=hgt+6
import numpy as np
a=np.array(im); bg=np.array(BG)
rr=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=1))[0]
cc=np.where((np.abs(a-bg).sum(axis=2)>12).any(axis=0))[0]
im.crop((0,0,int(cc.max())+40,int(rr.max())+30)).save("sound_system.png")
print("ok",Image.open("sound_system.png").size)
