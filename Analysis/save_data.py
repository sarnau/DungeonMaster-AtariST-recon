import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
B=os.path.join(SRC,"files")+"/"
items,st,un=read_dat(B+"GRAPHICS.DAT")
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
G559=raw(559)
ADD=list(G559[3038:3038+16])                     # G236_AdditionalThingCounts
BYTECOUNT=[4,6,4,8,16,4,4,4,4,8,4,0,0,0,8,4]     # G235_ThingDataByteCount
THINGNAME=["DOOR","TELEPORTER","TEXT","SENSOR","GROUP","WEAPON","ARMOUR","SCROLL",
           "POTION","CONTAINER","JUNK","-","-","-","PROJECTILE","EXPLOSION"]

W=dmthings.Walk(B+"DUNGEON.DAT", B+"GRAPHICS.DAT")
d=W.d
DUNGEON_SIZE=os.path.getsize(B+"DUNGEON.DAT")
MAPS=W.maps_info()
MAPCOUNT=len(MAPS)
COLCOUNT=sum(m['w'] for m in MAPS)
ORNSEED=struct.unpack_from('>H',d,0)[0]
SQFIRSTCOUNT=W.sqFirstCount
TEXTWORDS=W.textWords
RAWMAPBYTES=W.rawMapBytes
FILE_THINGCOUNT=list(W.thingCount)

# --- runtime counts after the new-game padding
RT=[min(768 if t==15 else 1024, FILE_THINGCOUNT[t]+ADD[t]) for t in range(16)]
EVENTMAX=100+RT[4]+RT[14]+RT[15]
MAXACTIVEGROUPS=60

# --- struct sizes (Megamax C, 16-bit int, even alignment)
SZ=dict(SAVE_HEADER=512, GLOBAL_DATA=128, ACTIVE_GROUP=16, CHAMPION=800, PARTY=3328,
        EVENT=12, TIMELINE_ENTRY=2, DUNGEON_HEADER=44, MAP=16)

PARTS=[("GLOBAL_DATA", SZ['GLOBAL_DATA']),
       ("ACTIVE_GROUP", MAXACTIVEGROUPS*SZ['ACTIVE_GROUP']),
       ("PARTY",        SZ['PARTY']),
       ("EVENTS",       EVENTMAX*SZ['EVENT']),
       ("TIMELINE",     EVENTMAX*SZ['TIMELINE_ENTRY'])]

# --- the dungeon section, as written by the save
DUNGEON_SECTIONS=[("DUNGEON_HEADER", SZ['DUNGEON_HEADER']),
                  ("MAP[%d]"%MAPCOUNT, MAPCOUNT*SZ['MAP']),
                  ("ColumnsCumulativeSquareThingCount[%d]"%COLCOUNT, COLCOUNT*2),
                  ("SquareFirstThings[%d]"%(SQFIRSTCOUNT+300), (SQFIRSTCOUNT+300)*2),
                  ("TextData[%d]"%TEXTWORDS, TEXTWORDS*2)]
for t in range(16):
    if BYTECOUNT[t]:
        DUNGEON_SECTIONS.append(("ThingData %s x%d"%(THINGNAME[t],RT[t]), RT[t]*BYTECOUNT[t]))
DUNGEON_SECTIONS.append(("RawMapData", RAWMAPBYTES))
DUNGEON_SECTIONS.append(("dungeon checksum", 2))
DUNGEON_BYTES=sum(s for _,s in DUNGEON_SECTIONS)
SAVE_BYTES=512+sum(s for _,s in PARTS)+DUNGEON_BYTES

# ---------------------------------------------------------------- the obfuscation
M16=0xFFFF
def obfuscate(words, key, n=None):
    """F417_xxxx_SAVEUTIL_GetChecksumAndObfuscate - its own inverse"""
    n = len(words) if n is None else n
    out=list(words); checksum=key
    for i in range(n):
        checksum=(checksum+out[i])&M16
        out[i]^=key
        checksum=(checksum+out[i])&M16
        key=(key+n)&M16
    return out, checksum

def checksum_only(words, key, n=None):
    """F418_xxxx_SAVEUTIL_GetChecksum - same number without touching the buffer"""
    n = len(words) if n is None else n
    checksum=key
    for i in range(n):
        checksum=(checksum+words[i])&M16
        checksum=(checksum+(words[i]^key))&M16
        key=(key+n)&M16
    return checksum

def header_fold(words128):
    """the + ^ - ^ fold F429 runs over the first 128 words"""
    v=0
    for i in range(0,128,4):
        v=(v+words128[i])&M16
        v^= words128[i+1]
        v=(v-words128[i+2])&M16
        v^= words128[i+3]
    return v

def build_header(dataWords128, rng):
    """F430: fill 127 noise words, plant word 127, then obfuscate the data half"""
    chk=sum(dataWords128)&M16
    noise=[rng() for _ in range(127)]
    v=0
    for i in range(0,124,4):
        v=(v+noise[i])&M16; v^=noise[i+1]; v=(v-noise[i+2])&M16; v^=noise[i+3]
    v=(v+noise[124])&M16; v^=noise[125]; v=(v-noise[126])&M16
    noise.append(v^chk)
    obf,_=obfuscate(dataWords128, noise[10], 128)
    return noise+obf
