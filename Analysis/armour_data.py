import sys, os, struct, collections
exec(open("weapon_data.py").read())      # PAL, grid, raw, G559, OINFO, ONAMES, ANAMES, actions, W, d ...

AI=[]
for i in range(58):
    o=1450+4*i
    wt,dfn,att=G559[o],G559[o+1],G559[o+2]
    AI.append(dict(type=i,weight=wt,defense=dfn,attr=att,
                   sharp=att&7,isShield=(att>>7)&1))
def aname(t): return ONAMES[OINFO[69+t]['type']]
SLOT_OF={0x0002:'head',0x0008:'torso',0x0010:'legs',0x0020:'feet',0x0004:'neck',0x0200:'shield hand'}
def wornslot(v):
    s=[n for m,n in ((0x0002,'head'),(0x0004,'neck'),(0x0008,'torso'),(0x0010,'legs'),(0x0020,'feet'),(0x0200,'hands')) if v&m]
    return "/".join(s) if s else "-"
def armour(i):
    v=struct.unpack_from('>H',d,W.thingOff[6]+4*i+2)[0]
    return dict(type=v&0x7F,doNotDiscard=(v>>7)&1,cursed=(v>>8)&1,charge=(v>>9)&0xF,broken=(v>>13)&1)
ARM=[]; seen2=set()
def follow2(tt,ti,ctx):
    while True:
        if (tt,ti) in seen2: return
        seen2.add((tt,ti))
        o=W.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
        if tt==6:
            a=armour(ti); a.update(ctx); a['idx']=ti; ARM.append(a)
        if tt in (9,4):
            s2=struct.unpack_from('>H',d,o+2)[0]
            if s2 not in (0xFFFE,0xFFFF):
                follow2((s2>>10)&0xF,s2&0x3FF,dict(ctx,inchest=(tt==9) or ctx['inchest'],
                                                   oncreature=(tt==4) or ctx['oncreature']))
        nxt=struct.unpack_from('>H',d,o)[0]
        if nxt in (0xFFFE,0xFFFF): return
        tt,ti=(nxt>>10)&0xF,nxt&0x3FF
for mi,x,y,sq,cell,tt,ti in W.things():
    follow2(tt,ti,dict(level=mi['level'],x=x,y=y,cell=cell,inchest=False,oncreature=False))
ACNT=collections.Counter(a['type'] for a in ARM)
ATOTAL=collections.Counter(armour(i)['type'] for i in range(W.thingCount[6]))
def sharpdef(t):  # F143 with UseSharpDefense
    return (AI[t]['defense']*(AI[t]['sharp']+4))>>3
