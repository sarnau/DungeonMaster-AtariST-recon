import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T, dmtext
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
_g={}
def grid(i):
    if i not in _g:
        w,h,s,px,_=expand(raw(i)); _g[i]=[[px[r*s+c] for c in range(w)] for r in range(h)]
    return _g[i]
def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}
FONT=raw(557)
G558=raw(558); G559=raw(559)
OASPECT=[list(G558[1642+6*a:1642+6*a+6]) for a in range(85)]
# ---- object names, graphic 556, indexed by ObjectInfo.Type (= icon index)
_n=raw(556); ONAMES=[]; cur=''
for x in _n:
    cur+=chr(x&0x7F)
    if x&0x80: ONAMES.append(cur); cur=''
# ---- WEAPON_INFO[46] @1682 and OBJECT_INFO[180] @1958 in graphic 559
WI=[]
for i in range(46):
    o=1682+6*i
    wt,cl,strn,ke=G559[o:o+4]; att=struct.unpack_from('>H',G559,o+4)[0]
    WI.append(dict(type=i,weight=wt,cls=cl,strength=strn,ke=ke,attr=att,
                   shoot=att&0xFF, projAspect=(att>>8)&0x1F))
OINFO=[]
for i in range(180):
    o=1958+6*i
    t,asp,acts=struct.unpack_from('>hBB',G559,o); slots=struct.unpack_from('>H',G559,o+4)[0]
    OINFO.append(dict(type=t,aspect=asp,actionSet=acts,slots=slots))
SLOTBITS=[(0x0001,'mouth'),(0x0002,'head'),(0x0004,'torso'),(0x0010,'legs'),(0x0020,'feet'),
          (0x0040,'quiver1'),(0x0080,'quiver2'),(0x0100,'pouch'),(0x0200,'hands'),(0x0400,'chest')]
def slotstr(v): return " ".join(n for m,n in SLOTBITS if v&m)
# ---- action tables, graphic 560
G560=raw(560)
L560=[("G485",24),("G486",6),("G487",200),("G488",2),("G489_Sets",352),("G490_Names",300),
      ("G491_Ticks",44),("G492_Dmg",44),("G493_Hit",44),("G494_Stam",44),("G495_Def",44),
      ("G496_Skill",44),("G497_Exp",44),("G498",16),("G499",8),("G500",8),("G501",8),
      ("G502",8),("G503",8),("G504",8)]
O560=revlayout(G560,L560)
ANAMES=[x.decode('latin-1') for x in G560[O560["G490_Names"]:O560["G490_Names"]+300].split(b'\x00')]
A_TICKS=list(G560[O560["G491_Ticks"]:O560["G491_Ticks"]+44])
A_DMG  =list(G560[O560["G492_Dmg"]:O560["G492_Dmg"]+44])
A_HIT  =list(G560[O560["G493_Hit"]:O560["G493_Hit"]+44])
A_STAM =list(G560[O560["G494_Stam"]:O560["G494_Stam"]+44])
A_DEF  =list(struct.unpack_from('>44b',G560,O560["G495_Def"]))
A_SKILL=list(G560[O560["G496_Skill"]:O560["G496_Skill"]+44])
A_EXP  =list(G560[O560["G497_Exp"]:O560["G497_Exp"]+44])
SKN=['Fighter','Ninja','Priest','Wizard','Swing','Thrust','Club','Parry','Steal','Fight',
     'Throw','Shoot','Identify','Heal','Influence','Defend','Fire','Air','Earth','Water']
ASB=O560["G489_Sets"]
def actions(si):
    a=G560[ASB+8*si:ASB+8*si+8]
    return [(a[k],a[k+3]&0x7F,(a[k+3]>>7)&1) for k in range(3) if a[k]!=255]
def CLASSNAME(c):
    if c==0: return 'swing'
    if c<16: return 'throw'
    if c<32: return 'bow'
    if c<48: return 'sling'
    if c<112: return '?'
    return 'magic/special'
# ---- census
B=os.path.join(SRC,"files")+"/"
W=T.Walk(B+"DUNGEON.DAT", B+"GRAPHICS.DAT")
d=W.d
def weapon(i):
    v=struct.unpack_from('>H',d,W.thingOff[5]+4*i+2)[0]
    return dict(type=v&0x7F,doNotDiscard=(v>>7)&1,cursed=(v>>8)&1,poisoned=(v>>9)&1,
                charge=(v>>10)&0xF,broken=(v>>14)&1,lit=(v>>15)&1)
WEP=[]; seen=set()
def follow(tt,ti,ctx):
    while True:
        if (tt,ti) in seen: return
        seen.add((tt,ti))
        o=W.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
        if tt==5:
            w2=weapon(ti); w2.update(ctx); w2['idx']=ti; WEP.append(w2)
        if tt in (9,4):
            s2=struct.unpack_from('>H',d,o+2)[0]
            if s2 not in (0xFFFE,0xFFFF):
                follow((s2>>10)&0xF,s2&0x3FF,dict(ctx,inchest=(tt==9) or ctx['inchest'],
                                                  oncreature=(tt==4) or ctx['oncreature']))
        nxt=struct.unpack_from('>H',d,o)[0]
        if nxt in (0xFFFE,0xFFFF): return
        tt,ti=(nxt>>10)&0xF,nxt&0x3FF
for mi,x,y,sq,cell,tt,ti in W.things():
    follow(tt,ti,dict(level=mi['level'],x=x,y=y,cell=cell,inchest=False,oncreature=False))
CNT=collections.Counter(w['type'] for w in WEP)
TOTAL=collections.Counter(weapon(i)['type'] for i in range(W.thingCount[5]))
def wname(t): return ONAMES[OINFO[23+t]['type']]
