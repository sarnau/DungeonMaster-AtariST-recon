import os
from PIL import Image, ImageDraw, ImageFont
def F(sz,bold=False):
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
MONO=lambda sz: ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz) if os.path.exists("/System/Library/Fonts/Menlo.ttc") else F(sz)
BG=(22,22,26); FG=(228,228,232); DIM=(140,142,150)
ACC=(255,200,90); RED=(240,110,100); GRN=(120,210,140); BLU=(130,180,255)

COLS=[("1.0a","v1.0 EN","1987-12-08"),("1.0b","v1.0 EN","1987-12-11"),
      ("1.1","v1.1 EN","1988-01-08"),("1.2E","v1.2 EN","1988-03-01"),
      ("1.2G","v1.2 DE","1988-03-01"),("1.3F","v1.3 FR","1988-05-20")]
ROWS=[
 ("DM.PRG  text bytes",      ["140480","140552","140116","140298","140298","140354"], None),
 ("  functions",             ["459","459","462","464","464","464"], None),
 ("  jump-table entries",    ["258","258","260","260","260","260"], None),
 ("  version string",        ["(none)","V1.0","V1.1","V1.2","V1.2","V1.3"], ACC),
 ("GRAPHICS.DAT items",      ["563","563","563","563","563","563"], None),
 ("  artwork changed vs left", ["-","2","0","0","9","9"], None),
 ("  sound samples",         ["23 identical in all six releases",None,None,None,None,None], GRN),
 ("DUNGEON.DAT bytes",       ["33286","33314","33442","33442","33792","33774"], None),
 ("  text words",            ["1750","1750","1749","1749","1924","1915"], None),
 ("  sensors",               ["678","679","683","683","683","683"], None),
 ("  creature groups",       ["178","178","182","182","182","182"], None),
 ("  weapons",               ["104","104","107","107","107","107"], None),
 ("  raw map bytes",         ["12366 in all six; byte-identical from v1.1 onward",None,None,None,None,None], GRN),
 ("Protection: fuzzy sector",["track 0 / side 0 / sector 7, 489-byte payload, PACE/FB - same scheme in all six",None,None,None,None,None], BLU),
 ("  checksum constants",    ["all four differ in every release",None,None,None,None,None], RED),
]
CHANGES=[
 ("1.0a -> 1.0b", "3 days", [
  ("CHANGE1_02_FIX / BUG0_57", "The object in the leader's hand vanished after saving. Weight is now subtracted before the write and added back after; the object stays in the hand and is stored in the save header.", RED),
  ("CHANGE1_01", "\"V1.0\" printed in the top-right corner of every dialog box.", ACC),
  ("CHANGE1_00", "Blank-palette local buffer replaced by an existing global (32 bytes of stack saved).", DIM),
  ("copy protection", "All four expected-checksum constants changed.", DIM),
  ("artwork", "Torch-on-floor sprite (g396) redrawn; wall-ornament 55 cavity (g232) given a visible object inside.", DIM),
  ("dungeon", "+1 teleporter, +1 sensor, +2 armour; 10 map squares edited across levels 5 and 0.", DIM),
 ]),
 ("1.0b -> 1.1", "4 weeks", [
  ("engine", "Wide refactor: 3 new functions, 2 new jump-table slots, 436 bytes smaller; most functions touched.", DIM),
  ("dungeon", "+4 sensors, +4 creature groups, +3 weapons; 12 map squares edited (levels 1, 5, 20).", DIM),
  ("text", "Exactly one string edited: \"WHEN IS A ROCK NOT A ROCK\" -> \"WHEN IS ROCK NOT ROCK\".", ACC),
 ]),
 ("1.1 -> 1.2", "7 weeks", [
  ("CHANGE3_05 / BUG0_18", "A full timeline used to drop events silently (frozen projectiles, permanent explosions). It now stops with SYSTEM ERROR 45. Error code 45 appears in v1.2+ only.", RED),
  ("CHANGE3_12 / BUG0_44", "Fire-shield overflow fixed: an attack <= 0 now returns before the 130-defense scaling, which used to turn a negative value into a lethal positive one.", RED),
  ("CHANGE3_14 / BUG0_55", "Back-row melee reach fixed: the chained direction test was replaced by a switch that correctly detects a champion standing in front.", RED),
  ("CHANGE3_15", "Dungeon data in save files gained a running checksum - two new functions, F421 and F422 (the +2 in the function count).", ACC),
  ("CHANGE3_17", "A damaged save no longer halts with SYSTEM ERROR 52; a \"SAVED GAME DAMAGED!\" dialog is shown instead.", ACC),
  ("dungeon", "Only 4 bytes changed: one Sling and three Rocks marked DoNotDiscard.", DIM),
 ]),
 ("1.2 EN -> DE / FR", "translation", [
  ("dungeon geometry", "Byte-identical. Maps, sensors, doors, teleporters, groups, weapons, armour, junk and raw map data are the same file content as the English v1.2.", GRN),
  ("only the text differs", "TextData 1749 words -> 1924 (DE) / 1915 (FR), and the 125 TEXT things that index into it.", ACC),
  ("CHANGE5_03 (FR)", "French added an apostrophe glyph: the escape-30 table grew from 4 to 10 entries and both fonts were redrawn. Used 36 times. German uses no escapes at all.", ACC),
  ("localised artwork", "9 items: title, entrance, THE END, name-entry keyboard, FOOD/WATER/POISONED tags, resurrect panel, plus both fonts in French.", DIM),
  ("CHANGE6_00 / BUG0_56 (FR)", "This French disk also checks for a group levitating over a pit before letting the rope be used - which identifies it as the later of the two 1.3 FR builds.", RED),
 ]),
]
W=1680
# measure
f_h1=F(30,True); f_h2=F(16,True); f_b=F(14); f_m=MONO(13); f_s=F(12)
d0=ImageDraw.Draw(Image.new('RGB',(10,10)))
def wrap(t,f,w):
    out=[];cur=""
    for word in t.split():
        c=(cur+" "+word).strip()
        if d0.textlength(c,font=f)<=w: cur=c
        else: out.append(cur); cur=word
    if cur: out.append(cur)
    return out
# height calc
H=140+len(ROWS)*24+50
for title,gap,items in CHANGES:
    H+=44
    for a,b,c in items:
        H+=max(20, len(wrap(b,f_b,W-380))*19)+8
    H+=16
H+=40
img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
y=28
d.text((36,y),"Dungeon Master for the Atari ST - the six releases compared",fill=FG,font=f_h1); y+=42
d.text((36,y),"Extracted from the original Pasti/STX floppy images; DM.PRG unpacked from START.PAK and disassembled.",fill=DIM,font=f_b); y+=30
# table header
x0=380; cw=(W-x0-40)//6
for i,(s,v,dt) in enumerate(COLS):
    cx=x0+i*cw
    d.text((cx,y),v,fill=ACC,font=f_h2)
    d.text((cx,y+18),dt,fill=DIM,font=f_s)
y+=40
d.line([(36,y),(W-36,y)],fill=(70,70,80)); y+=8
for label,vals,col in ROWS:
    d.text((36,y),label,fill=FG if not label.startswith("  ") else DIM,font=f_b)
    if vals[1] is None:
        d.text((x0,y),vals[0],fill=col or FG,font=f_b)
    else:
        prev=None
        for i,v in enumerate(vals):
            c=col or (FG if v==prev or prev is None else ACC)
            d.text((x0+i*cw,y),v,fill=col or (DIM if v==prev else FG),font=f_m)
            prev=v
    y+=24
y+=26
d.line([(36,y),(W-36,y)],fill=(70,70,80)); y+=18
for title,gap,items in CHANGES:
    d.text((36,y),title,fill=BLU,font=f_h1.font_variant(size=20))
    d.text((36+d.textlength(title,font=f_h1.font_variant(size=20))+14,y+6),gap,fill=DIM,font=f_s)
    y+=34
    for a,b,c in items:
        d.text((56,y),a,fill=c,font=f_h2)
        lines=wrap(b,f_b,W-92-300)
        for j,ln in enumerate(lines):
            d.text((356,y+j*19),ln,fill=FG if c!=DIM else DIM,font=f_b)
        y+=max(20,len(lines)*19)+8
    y+=16
img.save("version_comparison.png")
print("wrote version_comparison.png",img.size)
