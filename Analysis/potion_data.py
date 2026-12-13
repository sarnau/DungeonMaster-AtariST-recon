import sys, os, struct, collections, csv
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext

SRC="DM v1.2 English"
B=os.path.join(SRC,"files")+"/"
W=T.Walk(B+"DUNGEON.DAT", B+"GRAPHICS.DAT")
d=W.d
PNAME=['MON POTION','UM POTION','DES POTION','VEN POTION','SAR POTION','ZO POTION','ROS POTION',
       'KU POTION','DANE POTION','NETA POTION','BRO POTION','MA POTION','YA POTION','EE POTION',
       'VI POTION','WATER FLASK','KATH BOMB','PEW BOMB','RA BOMB','FUL BOMB','EMPTY FLASK']
def potion(i):
    v=struct.unpack_from('>H',d,W.thingOff[8]+4*i+2)[0]
    return dict(power=v&0xFF, type=(v>>8)&0x7F, doNotDiscard=(v>>15)&1)
# walk squares, following container contents
POT=[]
def follow(tt,ti,ctx,seen):
    while True:
        if (tt,ti) in seen: return
        seen.add((tt,ti))
        o=W.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
        if tt==8:
            p=potion(ti); p.update(ctx); POT.append(p)
        if tt in (9,4):
            s2=struct.unpack_from('>H',d,o+2)[0]
            if s2 not in (0xFFFE,0xFFFF):
                follow((s2>>10)&0xF, s2&0x3FF,
                       dict(ctx,inchest=(tt==9) or ctx['inchest'],
                            oncreature=(tt==4) or ctx['oncreature']), seen)
        nxt=struct.unpack_from('>H',d,o)[0]
        if nxt in (0xFFFE,0xFFFF): return
        tt,ti=(nxt>>10)&0xF, nxt&0x3FF
seen=set()
for mi,x,y,sq,cell,tt,ti in W.things():
    follow(tt,ti,dict(level=mi['level'],x=x,y=y,cell=cell,sq=(sq>>5)&7,inchest=False,oncreature=False),seen)
CNT=collections.Counter(p['type'] for p in POT)
