import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
SRC="DM v1.2 English"; B=os.path.join(SRC,"files")+"/"
items,st,un=read_dat(B+"GRAPHICS.DAT")
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
_g={}
def grid(i):
    if i not in _g:
        w,h,s,px,_=expand(raw(i)); _g[i]=[[px[r*s+c] for c in range(w)] for r in range(h)]
    return _g[i]
G558=raw(558); G559=raw(559)
PASP=[]
for i in range(14):
    o=1558+6*i
    nb,db,bw,h=G558[o:o+4]; gi=struct.unpack_from('>H',G558,o+4)[0]
    PASP.append(dict(i=i,nb=nb,db=db,bw=bw,h=h,gi=gi,type=gi&3,side=(gi>>4)&1,scaleKE=(gi>>8)&1))
EASP=[(G558[1550+2*i],G558[1550+2*i+1]) for i in range(4)]
PSCALE=list(G558[1495:1502]); ESCALE=list(G558[1489:1494])
ADD=list(G559[3038:3054])
W=T.Walk(B+"DUNGEON.DAT",B+"GRAPHICS.DAT")
RT=[min(768 if t==15 else 1024, W.thingCount[t]+ADD[t]) for t in range(16)]
EVENTMAX=100+RT[4]+RT[14]+RT[15]
# which weapons use which projectile aspect ordinal
import csv as _csv
WEAP=[]
for r in _csv.DictReader(open("DM v1.2 English/object_info.csv")):
    if r['thingType']=='weapon': WEAP.append((int(r['type']),r['name'],int(r['projectileAspectOrdinal'] or 0)))
BYASP=collections.defaultdict(list)
for t,n,o in WEAP:
    if o: BYASP[o-1].append(n)
