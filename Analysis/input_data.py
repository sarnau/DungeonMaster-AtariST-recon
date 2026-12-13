import sys, os, struct, re, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
B=os.path.join(SRC,"files")+"/"
items,st,un=read_dat(B+"GRAPHICS.DAT")
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,s,px,_=expand(raw(i)); return [[px[r*s+c] for c in range(w)] for r in range(h)]
def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}
G561=raw(561); G562=raw(562)

L561=[("G445_Entrance",48),("G446_RestartGame",24),("G447_Interface",192),("G448_Movement",108),
 ("G449_ChampionInventory",456),("G450_PartySleeping",36),("G451_FrozenGame",36),
 ("G452_ActionAreaNames",60),("G453_ActionAreaIcons",60),("G454_SpellArea",108),
 ("G455_ChampionNamesHands",156),("G456_PanelChest",108),("G457_PanelResurrect",48),
 ("G458_KbInterface",28),("G459_KbMovement",28),("G460_KbPartySleeping",12),("G461_KbFrozenGame",8),
 ("G462_BoxObjectPiles",16),("G463_BoxArrows",32),("G464_BoxSpellSymbols",56),
 ("G465_Forward",8),("G466_Right",8),("G467",8),("G468",8),("G469",8),("G470",8),
 ("G471_VpDialog1",24),("G472_VpDialog2",36),("G473_VpDialog3",48),("G474_VpDialog4",60),
 ("G475_ScDialog1",24),("G476_ScDialog2",36),("G477_ScDialog3",48),("G478_ScDialog4",60)]
O561=revlayout(G561,L561)

# ---------------------------------------------------------------- command names
CMD={}
src=open("../decomp/reference/ReDMCSB/SOURCE/ENGINE/DEFS.H").read()
for m in re.finditer(r"#define C(\d{3})_COMMAND_(\S+)\s+(\d+)", src):
    CMD[int(m.group(3))]=m.group(2)
def cname(v): return CMD.get(v,"?%d"%v)

BUTTON={1:"right",2:"left",3:"either"}

def mouse_table(name,count):
    o=O561[name]; out=[]
    for i in range(count):
        c,x1,x2,y1,y2,b=struct.unpack_from('>6h',G561,o+12*i)
        out.append(dict(cmd=c,name=cname(c),x1=x1,x2=x2,y1=y1,y2=y2,btn=b,
                        button=BUTTON.get(b,str(b))))
    return out
def kb_table(name,count):
    o=O561[name]; out=[]
    for i in range(count):
        c,k=struct.unpack_from('>2h',G561,o+4*i)
        out.append(dict(cmd=c,name=cname(c),code=k))
    return out

MOUSE_TABLES=[("G445 Entrance",mouse_table("G445_Entrance",4)),
 ("G446 RestartGame",mouse_table("G446_RestartGame",2)),
 ("G447 Interface (primary)",mouse_table("G447_Interface",16)),
 ("G448 Movement (secondary)",mouse_table("G448_Movement",9)),
 ("G449 ChampionInventory (secondary)",mouse_table("G449_ChampionInventory",38)),
 ("G450 PartySleeping",mouse_table("G450_PartySleeping",3)),
 ("G451 FrozenGame",mouse_table("G451_FrozenGame",3)),
 ("G452 ActionAreaNames",mouse_table("G452_ActionAreaNames",5)),
 ("G453 ActionAreaIcons",mouse_table("G453_ActionAreaIcons",5)),
 ("G454 SpellArea",mouse_table("G454_SpellArea",9)),
 ("G455 ChampionNamesHands",mouse_table("G455_ChampionNamesHands",13)),
 ("G456 PanelChest",mouse_table("G456_PanelChest",9)),
 ("G457 PanelResurrect",mouse_table("G457_PanelResurrect",4)),
 ("G471 Viewport dialog, 1 choice",mouse_table("G471_VpDialog1",2)),
 ("G472 Viewport dialog, 2 choices",mouse_table("G472_VpDialog2",3)),
 ("G473 Viewport dialog, 3 choices",mouse_table("G473_VpDialog3",4)),
 ("G474 Viewport dialog, 4 choices",mouse_table("G474_VpDialog4",5)),
 ("G475 Screen dialog, 1 choice",mouse_table("G475_ScDialog1",2)),
 ("G476 Screen dialog, 2 choices",mouse_table("G476_ScDialog2",3)),
 ("G477 Screen dialog, 3 choices",mouse_table("G477_ScDialog3",4)),
 ("G478 Screen dialog, 4 choices",mouse_table("G478_ScDialog4",5))]
KB_TABLES=[("G458 Interface (primary)",kb_table("G458_KbInterface",7)),
 ("G459 Movement (secondary)",kb_table("G459_KbMovement",7)),
 ("G460 PartySleeping",kb_table("G460_KbPartySleeping",3)),
 ("G461 FrozenGame",kb_table("G461_KbFrozenGame",2))]

# ---------------------------------------------------------------- Atari ST keys
SCAN={0x47:"Clr/Home",0x48:"Up arrow",0x4B:"Left arrow",0x4D:"Right arrow",0x50:"Down arrow",
      0x52:"Insert",0x61:"Undo",0x62:"Help",0x3B:"F1",0x3C:"F2",0x3D:"F3",0x3E:"F4",0x3F:"F5",
      0x40:"F6",0x41:"F7",0x42:"F8",0x43:"F9",0x44:"F10"}
def keyname(code):
    if code and (code & 0xFF)==0 and (code>>8) in SCAN:
        return SCAN[code>>8]+" (scan 0x%02X)"%(code>>8)
    if code==0: return "-"
    if code==13: return "Return (0x0D)"
    if code in SCAN: return SCAN[code]+" (scan 0x%02X)"%code
    if 1<=code<=26: return "Ctrl-%s (0x%02X)"%(chr(64+code),code)
    if 32<=code<127: return "'%s' (0x%02X)"%(chr(code),code)
    if code==27: return "Esc (0x1B)"
    if code==13: return "Return (0x0D)"
    return "0x%04X"%code

# ---------------------------------------------------------------- extra boxes
def boxes_byte(name,count):
    o=O561[name]
    return [tuple(G561[o+4*i:o+4*i+4]) for i in range(count)]   # X1 X2 Y1 Y2
def boxes_word(name,count):
    o=O561[name]
    return [struct.unpack_from('>4h',G561,o+8*i) for i in range(count)]
OBJECTPILES=boxes_byte("G462_BoxObjectPiles",4)
SPELLBOXES=boxes_word("G464_BoxSpellSymbols",7)
ARROWBOXES=boxes_word("G463_BoxArrows",4)

# ---------------------------------------------------------------- screen regions
REGIONS=[("champion status boxes",0,0,273,28),
         ("champion icons",274,0,319,28),
         ("viewport",0,33,223,168),
         ("spell area",233,42,319,73),
         ("action area",233,77,319,121),
         ("movement arrows",234,125,318,167),
         ("message area",0,169,223,199)]

def family(nm):
    if nm.startswith("CLICK_ON_SLOT_BOX"): return "slot"
    if nm.startswith("MOVE_") or nm.startswith("TURN_"): return "move"
    if "INVENTORY" in nm: return "inventory"
    if "SPELL_AREA" in nm: return "spell"
    if "ACTION_AREA" in nm: return "action"
    if "DIALOG" in nm: return "dialog"
    if nm.startswith("CLICK_ON_CHAMPION_ICON"): return "icon"
    if nm.startswith("SET_LEADER"): return "leader"
    return "other"
