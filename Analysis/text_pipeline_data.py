import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings as T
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
FONT=raw(557)
DG=dmtext.Dungeon(B+"DUNGEON.DAT",B+"GRAPHICS.DAT")
W=T.Walk(B+"DUNGEON.DAT",B+"GRAPHICS.DAT"); d=W.d
def codes(off):
    p=DG.textOff+2*off; out=[]
    while True:
        w=struct.unpack_from('>H',DG.d,p)[0]; p+=2
        for sh in (10,5,0):
            c=(w>>sh)&0x1F; out.append(c)
            if c==31: return out
TEXTS=DG.texts()
ALLCODES=collections.Counter(); TOTCODES=0
for i,nxt,vis,off in TEXTS:
    cs=codes(off); TOTCODES+=len(cs)
    for c in cs: ALLCODES[c]+=1
DECODED=[DG.decode(t[3],'scroll') for t in TEXTS]
TOTCHARS=sum(len(s) for s in DECODED)
ALLTEXT="".join(DECODED)
ESC30=collections.Counter()
for i,nxt,vis,off in TEXTS:
    cs=codes(off); j=0
    while j<len(cs):
        if cs[j]==30 and j+1<len(cs): ESC30[cs[j+1]]+=1; j+=2
        elif cs[j]==29 and j+1<len(cs): j+=2
        else: j+=1
# who owns each TEXT thing
OWNER={}
seen=set()
def follow(tt,ti,ctx):
    while True:
        if (tt,ti) in seen: return
        seen.add((tt,ti))
        o=W.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
        if tt==2: OWNER.setdefault(ti,[]).append(('square',)+ctx)
        if tt==7:
            v=struct.unpack_from('>H',d,o+2)[0]
            OWNER.setdefault(v&0x3FF,[]).append(('scroll',)+ctx)
        if tt in (9,4):
            s2=struct.unpack_from('>H',d,o+2)[0]
            if s2 not in (0xFFFE,0xFFFF): follow((s2>>10)&0xF,s2&0x3FF,ctx)
        nxt=struct.unpack_from('>H',d,o)[0]
        if nxt in (0xFFFE,0xFFFF): return
        tt,ti=(nxt>>10)&0xF,nxt&0x3FF
for mi,x,y,sq,cell,tt,ti in W.things():
    follow(tt,ti,(mi['level'],x,y,cell,(sq>>5)&7))
