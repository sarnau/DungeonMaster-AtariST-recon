import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T, dmtext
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
W=T.Walk(B+"DUNGEON.DAT",B+"GRAPHICS.DAT"); d=W.d
SQ=['wall','corridor','pit','stairs','door','teleporter','fake wall','?7']
EVT={0:'none',5:'corridor',6:'wall',7:'fake wall',8:'teleporter',9:'pit',10:'door'}
SQ2EVT=[6,5,9,0,10,8,7,0]
SENS=[]
for mi,x,y,sq,cell,tt,ti in W.things():
    if tt!=3: continue
    s=W.sensor(ti); e=(sq>>5)&7
    s.update(level=mi['level'],x=x,y=y,cell=cell,el=e,wall=e in (0,6),idx=ti)
    SENS.append(s)
GRID={}
for mi in W.maps_info():
    for x in range(mi['w']):
        for y in range(mi['h']):
            GRID[(mi['level'],x,y)]=(d[mi['start']+x*mi['h']+y]>>5)&7
for s in SENS:
    s['targetEl']=GRID.get((s['level'],s['targetX'],s['targetY']))
    s['targetEvt']=SQ2EVT[s['targetEl']] if s['targetEl'] is not None else None
    s['self']= (not s['localEffect']) and s['targetX']==s['x'] and s['targetY']==s['y']
FLOOR=[s for s in SENS if not s['wall']]
WALL=[s for s in SENS if s['wall']]
