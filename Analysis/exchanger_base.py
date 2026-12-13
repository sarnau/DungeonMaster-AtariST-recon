import sys, os, struct, collections, csv
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T, dmtext
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=raw(558); G559=raw(559)
OI=[struct.unpack_from('>hBBH',G559,1958+6*i) for i in range(180)]
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}
VSQ=["D3C","D3L","D3R","D2C","D2L","D2R","D1C","D1L","D1R","D0C","D0L","D0R","D3R2","D3L2"]
WF={VSQ[k]:list(G558[4172+8*k:4172+8*k+8]) for k in range(14)}
GW={"D3C":88,"D3L":88,"D3R":88,"D2C":87,"D2L":87,"D2R":87,"D1C":86,"D1L":86,"D1R":86,
    "D0L":85,"D0R":84,"D3L2":89,"D3R2":89}
G194=list(G558[3146:3206])
def wset(s,v):
    o=2410+(s*13+v)*6; return list(G558[o:o+6])
CACHE={}
def g(i):
    if i not in CACHE: CACHE[i]=grid(i)
    return CACHE[i]
FLOOR=grid(75); CEIL=grid(76)
def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29): vp[r]=list(CEIL[r])
    for r in range(70): vp[66+r]=list(FLOOR[r])
    return vp
def blit(vp,src,fr,transp=10):
    x1,x2,y1,y2,bw,h,sx,sy=fr
    if bw==0: return
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            v=src[sy+r][sx+c]
            if v!=transp: vp[y1+r][x1+c]=v
def wall(vp,name,fliph=False):
    gg=g(GW[name]); src=[row[::-1] for row in gg] if fliph else gg
    blit(vp,src,WF[name])
def ornament(vp,n):
    b=wset(G194[n],12); gg=g(122+2*n)
    for r in range(len(gg)):
        for c in range(len(gg[0])):
            v=gg[r][c]
            if v!=10: vp[b[2]+r][b[0]+c]=v
def corridor(orn=None):
    vp=background()
    wall(vp,"D3L2"); wall(vp,"D3R2",True)
    wall(vp,"D3L"); wall(vp,"D3R"); wall(vp,"D3C")
    wall(vp,"D2L"); wall(vp,"D2R")
    wall(vp,"D1L"); wall(vp,"D1R"); wall(vp,"D1C")
    if orn is not None: ornament(vp,orn)
    wall(vp,"D0L"); wall(vp,"D0R")
    return vp
def toimg(gr,scale=1,transp=None):
    h=len(gr); wd=len(gr[0]); im2=Image.new('RGB',(wd,h))
    im2.putdata([(46,46,56) if (transp is not None and gr[y][x]==transp) else PAL[gr[y][x]] for y in range(h) for x in range(wd)])
    return im2.resize((wd*scale,h*scale),Image.NEAREST) if scale>1 else im2
IF=(0,32,64,96,128,160,192)
def icon(idx):
    k=0
    while k<7 and IF[k]<=idx: k+=1
    k-=1
    g2=g(42+k); li=idx-IF[k]
    sx,sy=((li&15)<<4, li&0x0FF0)
