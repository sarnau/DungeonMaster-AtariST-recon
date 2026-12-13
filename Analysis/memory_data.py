import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
B=os.path.join(SRC,"files")+"/"
items,st,un=read_dat(B+"GRAPHICS.DAT")
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}

GFXSIZE=os.path.getsize(B+"GRAPHICS.DAT")
NGFX=len(items)                                   # C563_GRAPHIC_COUNT
COMP=list(st); DECOMP=list(un)                    # per-graphic byte counts from the header
TOTAL_COMP=sum(COMP); TOTAL_DECOMP=sum(DECOMP)
STORED=[i for i in range(NGFX) if COMP[i]==DECOMP[i]]     # not LZW compressed
LZWED=[i for i in range(NGFX) if COMP[i]!=DECOMP[i]]

def BB(w,h): return (w//2)*h                      # M75_BITMAP_BYTE_COUNT

# ---------------------------------------------------------------- graphic 562: mandatory list
G562=raw(562)
L562=[("G000",8),("G001",8),("G002",8)]+[("G%03d"%i,8) for i in range(3,17)]+ \
 [("G017",16),("G018_Mandatory",140),("G019",32),("G020",32),("G021",192),("G022",2),
  ("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),("G029",16),
  ("G030",276),("G031",2),("G032",8),("G033",8),("G034",8),("G035",8),("G036",8),
  ("G037",8),("G038",76),("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),
  ("G044",16),("G045",16),("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),
  ("G051",2),("G052",2),("G053",6),("G054",32),("G055",48),("G056",24),("G057",60),
  ("G058",2),("G059",7),("G060",176),("G061",8),("G062",8),("G063",8),("G064",16),
  ("G065",16),("G066",2)]
O562=revlayout(G562,L562)
MANDATORY=[struct.unpack_from('>h',G562,O562["G018_Mandatory"]+2*i)[0] for i in range(70)]
MANDATORY_BYTES=sum(2+DECOMP[g]+((DECOMP[g])&1) for g in MANDATORY)

# ---------------------------------------------------------------- constants
NDERIVED_ACTUAL=712; NDERIVED_MAX=730
LZWBUF=5004
CACHE_MIN = (BB(224,136)+16) + (BB(64,111)+16) + (BB(48,31)+16)   # the engine's own check

# ---------------------------------------------------------------- the dungeon
W=dmthings.Walk(B+"DUNGEON.DAT", B+"GRAPHICS.DAT")
MAPS=W.maps_info(); MAPCOUNT=len(MAPS); COLCOUNT=sum(m['w'] for m in MAPS)
G559=raw(559)
ADD=list(G559[3038:3038+16]); BYTECOUNT=[4,6,4,8,16,4,4,4,4,8,4,0,0,0,8,4]
RT=[min(768 if t==15 else 1024, W.thingCount[t]+ADD[t]) for t in range(16)]
EVENTMAX=100+RT[4]+RT[14]+RT[15]

# ---------------------------------------------------------------- permanent allocations
def even(n): return n+1 if n&1 else n
PERM=[]
def P(nm,sz,where): PERM.append((nm,even(sz),where))
P("FloppyDiskReadBuffer",1024,"F475 MEMORY_Initialize")
P("Blocks[563+712]",(NGFX+NDERIVED_ACTUAL)*4,"F475 MEMORY_Initialize")
P("DerivedBitmapBlockIndices[730]",NDERIVED_MAX*2,"F475 MEMORY_Initialize")
P("DerivedBitmapByteCount[730]",NDERIVED_MAX*2,"F475 MEMORY_Initialize")
P("GraphicCompressedByteCount[563]",NGFX*2,"F479 ReadGraphicsDatHeader")
P("GraphicDecompressedByteCount[563]",NGFX*2,"F479 ReadGraphicsDatHeader")
P("Graphics[563]",NGFX*4,"F479 ReadGraphicsDatHeader")
P("NativeBitmapBlockIndices[563]",NGFX*2,"F479 ReadGraphicsDatHeader")
P("Graphic_DialogBox",DECOMP[0],"F479 ReadGraphicsDatHeader")
WALLSET=[BB(16,49),BB(16,49),BB(128,51),BB(144,71),BB(256,111),BB(32,136),BB(32,136),
         BB(96,3),BB(128,4),BB(32,43),BB(32,44),BB(48,65),BB(32,94),BB(32,94),BB(32,123)]
P("Bitmap_Ceiling 224x29",BB(224,29),"F460 InitializeGraphicData")
P("Bitmap_Floor 224x70",BB(224,70),"F460 InitializeGraphicData")
P("Bitmap_WallSet[15]",sum(WALLSET),"F460 InitializeGraphicData")
P("Bitmap_Viewport 224x136",BB(224,136),"F460 InitializeGraphicData")
P("mouse pointer bitmaps x6",2*BB(32,18)+2*BB(32,16)+2*BB(48,18),"F066 MOUSE_Initialize")
P("object icon bitmap 16x16",BB(16,16),"F031 OBJECT_LoadNames")
P("object names buffer",DECOMP[556]+199,"F031 OBJECT_LoadNames")
P("message row bitmap 320x7",BB(320,7),"F054 TEXT_Initialize")
P("font bitmap 1024x6 @1bpp",BB(1024,6)//4,"F054 TEXT_Initialize")
P("Events[%d]"%EVENTMAX,EVENTMAX*12,"F233 TIMELINE_Initialize")
P("Timeline[%d]"%EVENTMAX,EVENTMAX*2,"F233 TIMELINE_Initialize")
P("ActiveGroups[60]",60*16,"F196 InitializeActiveGroups")
P("DungeonHeader",44,"F434 LoadDungeon")
P("DungeonMaps[%d]"%MAPCOUNT,MAPCOUNT*16,"F434 LoadDungeon")
P("MapsFirstColumnIndex[%d]"%MAPCOUNT,MAPCOUNT*2,"F434 LoadDungeon")
P("ColumnsCumulative[%d]"%COLCOUNT,COLCOUNT*2,"F434 LoadDungeon")
P("SquareFirstThings[%d]"%(W.sqFirstCount+300),(W.sqFirstCount+300)*2,"F434 LoadDungeon")
P("TextData[%d]"%W.textWords,W.textWords*2,"F434 LoadDungeon")
P("ThingData, 13 pools",sum(RT[t]*BYTECOUNT[t] for t in range(16)),"F434 LoadDungeon")
P("RawMapData",W.rawMapBytes,"F434 LoadDungeon")
P("DungeonMapData pointers",(COLCOUNT+MAPCOUNT)*4,"F434 LoadDungeon")
FLIPPED=[BB(128,51),BB(144,71),BB(256,111),BB(32,136),BB(32,136)]
P("flipped wall bitmaps x5",sum(FLIPPED),"F461 (only if LargeHeapMemory)")
PERM_TOTAL=sum(s for _,s,_ in PERM)
PERM_NOFLIP=PERM_TOTAL-sum(FLIPPED)
GRAPHIC_MEMORY=10000
LARGE_HEAP_THRESHOLD=370000
