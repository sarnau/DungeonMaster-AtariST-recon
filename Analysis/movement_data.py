import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PALS=palettes_from_item562(items,st,un)
PAL=[st_to_rgb(c) for c in PALS[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
G559=raw(559); G561=raw(561); G562=raw(562)

def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}

L561=[("G445",48),("G446",24),("G447",192),("G448_Move",108),("G449",456),("G450",36),
 ("G451",36),("G452",60),("G453",60),("G454_SpellArea",108),("G455",156),("G456",108),
 ("G457",48),("G458",28),("G459_KbMove",28),("G460",12),("G461",8),("G462",16),
 ("G463_BoxArrows",32),("G464_SpellBoxes",56),("G465",8),("G466",8),("G467",8),("G468",8),
 ("G469",8),("G470",8),("G471",24),("G472",36),("G473",48),("G474",60),("G475",24),
 ("G476",36),("G477",48),("G478",60)]
O561=revlayout(G561,L561)

# --- direction step tables (graphic 559)
G233_StepEast  = [struct.unpack_from('>h',G559,3078+2*i)[0] for i in range(4)]
G234_StepNorth = [struct.unpack_from('>h',G559,3070+2*i)[0] for i in range(4)]
# --- movement arrow step tables (graphic 561)
G465_Forward = [struct.unpack_from('>h',G561,O561["G465"]+2*i)[0] for i in range(4)]
G466_Right   = [struct.unpack_from('>h',G561,O561["G466"]+2*i)[0] for i in range(4)]
G463_Arrows  = [struct.unpack_from('>4h',G561,O561["G463_BoxArrows"]+8*i) for i in range(4)]
DIRNAME=["north","east","south","west"]
ARROWNAME=["forward","right","backward","left"]

# --- the dungeon
W=dmthings.Walk(os.path.join(SRC,"files","DUNGEON.DAT"), os.path.join(SRC,"files","GRAPHICS.DAT"))
d=W.d
MAPS=W.maps_info()
for i,m in enumerate(MAPS):
    m['offx']=W.maps[i][6]; m['offy']=W.maps[i][7]
def square(mi,x,y): return d[mi['start']+x*mi['h']+y]
ELEM=["wall","corridor","pit","stairs","door","teleporter","fakewall"]

def loc_after_level_change(mapIndex, delta, x, y):
    """F154_afzz_DUNGEON_GetLocationAfterLevelChange"""
    m=MAPS[mapIndex]
    nx=m['offx']+x; ny=m['offy']+y; nl=m['level']+delta
    for j,t in enumerate(MAPS):
        if t['level']==nl and t['offx']<=nx<=t['offx']+t['w']-1 and t['offy']<=ny<=t['offy']+t['h']-1:
            return j, nx-t['offx'], ny-t['offy']
    return -1, x, y

# --- census
PITS=[]; TELE=[]; STAIRS=[]
for mi in MAPS:
    for x in range(mi['w']):
        for y in range(mi['h']):
            s=square(mi,x,y); t=s>>5
            if t==2:
                PITS.append(dict(map=mi['index'],lvl=mi['level'],x=x,y=y,
                    open=bool(s&8),invisible=bool(s&4),imaginary=bool(s&1),things=bool(s&0x10)))
            elif t==5:
                TELE.append(dict(map=mi['index'],lvl=mi['level'],x=x,y=y,
                    open=bool(s&8),visible=bool(s&4)))
            elif t==3:
                STAIRS.append(dict(map=mi['index'],lvl=mi['level'],x=x,y=y,
                    up=bool(s&4),ns=bool(s&8)))

def pit_chain(p):
    """how many levels a thing falls when it enters this pit"""
    mi,x,y=p['map'],p['x'],p['y']; n=0
    while n<20:
        m=MAPS[mi]; s=square(m,x,y); t=s>>5
        if not (t==2 and (s&8) and not (s&1)): break
        n+=1
        mi,x,y=loc_after_level_change(mi,1,x,y)
        if mi<0: break
    return n, (mi,x,y)
for p in PITS: p['chain'],p['land']=pit_chain(p)

# --- teleporter targets
TELEPORTER_TT=[]
def teleporters():
    for mi,x,y,sq,cell,tt,ti in W.things():
        if tt==1:
            o=W.thingOff[1]+dmtext.BYTECOUNT[1]*ti
            a=struct.unpack_from('>H',d,o+2)[0]
            b=struct.unpack_from('>H',d,o+4)[0]
            yield dict(map=mi['index'],lvl=mi['level'],x=x,y=y,cell=cell,
                       tx=a&0x1F, ty=(a>>5)&0x1F, rot=(a>>10)&3, absrot=(a>>12)&1,
                       scope=(a>>13)&3, audible=(a>>15)&1, tmap=(b>>8)&0xFF)
TELEPORTER_TT=list(teleporters())

# --- movement ticks model
def maximum_load(strength, curstam, maxstam, wounds=0, elven=False):
    ml=(strength<<3)+100
    half=maxstam>>1
    if curstam<half: ml=(ml>>1)+(ml*curstam)//half
    if wounds: ml-= ml>>(2 if (wounds&0x10) else 3)
    if elven: ml+= ml>>4
    ml+=9; ml-=ml%10
    return ml
def movement_ticks(load, maxload, feetwound=False, speedboots=False):
    if maxload>load:
        t=2
        if (load<<3)>(maxload*5): t+=1
        wt=1
    else:
        t=4+(((load-maxload)<<2)//maxload); wt=2
    if feetwound: t+=wt
    if speedboots: t-=1
    return t

# --- potential chains: what if every pit were open?
def pit_chain_potential(p):
    mi,x,y=p['map'],p['x'],p['y']; n=0
    while n<20:
        m=MAPS[mi]; s=square(m,x,y); t=s>>5
        if not (t==2 and not (s&1)): break
        n+=1
        mi,x,y=loc_after_level_change(mi,1,x,y)
        if mi<0: break
    return n
for p in PITS: p['pchain']=pit_chain_potential(p)
for p in PITS:
    mi,x,y=p['land']
    p['landelem']= ELEM[square(MAPS[mi],x,y)>>5] if mi>=0 else "off-map"

# --- teleporter graph
TSQ={(t['map'],t['x'],t['y']) for t in TELE}
for t in TELEPORTER_TT:
    t['self'] = (t['tmap'],t['tx'],t['ty'])==(t['map'],t['x'],t['y'])
    t['chained'] = (t['tmap'],t['tx'],t['ty']) in TSQ and not t['self']
    tm=t['tmap']
    t['tlvl']=MAPS[tm]['level'] if tm<len(MAPS) else -1
    t['crosslevel']= t['tlvl']!=t['lvl']
SCOPENAME={0:"nothing",1:"creatures",2:"objects/party",3:"everything"}
