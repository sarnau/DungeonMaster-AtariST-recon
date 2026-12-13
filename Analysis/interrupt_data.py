import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
B=os.path.join(SRC,"files")+"/"
items,st,un=read_dat(B+"GRAPHICS.DAT")
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
PALS=palettes_from_item562(items,st,un)          # the six dungeon-view palettes
PAL=[st_to_rgb(c) for c in PALS[0]]
PALETTES=[[st_to_rgb(c) for c in p] for p in PALS]

def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}
G562=raw(562)
L562=[("G000",8),("G001",8),("G002",8)]+[("G%03d"%i,8) for i in range(3,17)]+ \
 [("G017",16),("G018",140),("G019",32),("G020",32),("G021_Palettes",192),("G022",2),
  ("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),("G029",16),
  ("G030",276),("G031",2),("G032",8),("G033",8),("G034",8),("G035",8),("G036",8),
  ("G037",8),("G038",76),("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),
  ("G044",16),("G045",16),("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),
  ("G051",2),("G052",2),("G053",6),("G054",32),("G055",48),("G056",24),("G057",60),
  ("G058",2),("G059",7),("G060",176),("G061",8),("G062",8),("G063",8),("G064",16),
  ("G065",16),("G066",2)]
O562=revlayout(G562,L562)
RAWPAL=[[struct.unpack_from('>H',G562,O562["G021_Palettes"]+32*p+2*c)[0] for c in range(16)]
        for p in range(6)]

# ---------------------------------------------------------------- timing
MFP_CLOCK   = 2457600           # Hz, the MFP input clock on an Atari ST
TIMERA_PRESCALE = 4             # C1_DELAY_MODE_4_PRESCALE
TIMERA_DATA = 112
TIMERA_HZ   = MFP_CLOCK/(TIMERA_PRESCALE*TIMERA_DATA)
VBL_PAL, VBL_NTSC = 50, 60
HBL_PAL = 15625                 # scan lines per second
LINES_PAL = HBL_PAL/VBL_PAL     # 312.5
TIMERB_FIRST = 31               # written by the vertical blank handler
TIMERB_SECOND = 139             # written by the Timer B handler
SPLIT_TOP, SPLIT_BOTTOM = TIMERB_FIRST, TIMERB_FIRST+TIMERB_SECOND
VIEWPORT_OFFSET = 5280          # bytes into the screen = line 33
MESSAGE_OFFSET  = 27520         # = line 172

# ---------------------------------------------------------------- the viewport blit
BLIT_LINES = 136
BLIT_BYTES_PER_LINE = 112
BLIT_BYTES = BLIT_LINES*BLIT_BYTES_PER_LINE
def movem_read(n):  return 12+8*n
def movem_write(n): return 8+8*n
CYC_LINE = (movem_read(11)+movem_write(11))*2 + (movem_read(8)+movem_write(8)) + 8 + 10
CYC_BLIT = CYC_LINE*BLIT_LINES
CPU_HZ = 8_000_000
BLIT_MS = CYC_BLIT/CPU_HZ*1000
FRAME_MS_PAL = 1000/VBL_PAL

VECTORS=[
 (0x0070,"autovector 4","vertical blank","E017_..._Exception28Handler_VerticalBlank","50 Hz PAL / 60 Hz NTSC","the whole screen update, and the game clock"),
 (0x0114,"vector 5","MFP Timer C, 200 Hz system clock","E013_..._Exception69Handler_TimerC_DoNothing","disabled","replaced by a bare rte"),
 (0x0118,"vector 6","IKBD / MIDI","E014_..._Exception70Handler_KeyboardMIDI","on every packet","lowers the mask to 5, then chains to TOS"),
 (0x0120,"vector 8","MFP Timer B, horizontal blank counter","E015_..._Exception72Handler_TimerB_PaletteSwitcher","twice per frame","the raster palette split"),
 (None,"MFP Timer A","sound","E061_..._Exception77Handler_TimerA_SoundPlayer","%.0f Hz"%TIMERA_HZ,"one 4-bit sample per interrupt to the PSG"),
 (0x0404,"etv_critic","GEMDOS critical error","S058_..._Exception257Handler_CriticalError","on a disk error","returns -1, so TOS never draws a dialog"),
 (None,"Kbdvecs->mousevec","IKBD mouse packet","S075_..._MOUSE_Exception70Handler_IKBD_MIDI_MouseStatus","on every packet","pointer position and button changes"),
]
