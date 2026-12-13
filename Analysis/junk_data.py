import sys, os, struct, collections
exec(open("armour_data.py").read())      # brings weapon_data too: PAL, grid, OINFO, ONAMES, W, d, ...

JW=list(G559[1394:1394+53])
FOOD=[struct.unpack_from('>h',G559,1378+2*i)[0] for i in range(8)]
def jname(t): return ONAMES[OINFO[127+t]['type']]
def junk(i):
    v=struct.unpack_from('>H',d,W.thingOff[10]+4*i+2)[0]
    return dict(type=v&0x7F,doNotDiscard=(v>>7)&1,cursed=(v>>8)&1,charge=(v>>14)&3)
JNK=[]; seen3=set()
def follow3(tt,ti,ctx):
    while True:
        if (tt,ti) in seen3: return
        seen3.add((tt,ti))
        o=W.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
        if tt==10:
            j=junk(ti); j.update(ctx); j['idx']=ti; JNK.append(j)
        if tt in (9,4):
            s2=struct.unpack_from('>H',d,o+2)[0]
            if s2 not in (0xFFFE,0xFFFF):
                follow3((s2>>10)&0xF,s2&0x3FF,dict(ctx,inchest=(tt==9) or ctx['inchest'],
                                                   oncreature=(tt==4) or ctx['oncreature']))
        nxt=struct.unpack_from('>H',d,o)[0]
        if nxt in (0xFFFE,0xFFFF): return
        tt,ti=(nxt>>10)&0xF,nxt&0x3FF
for mi,x,y,sq,cell,tt,ti in W.things():
    follow3(tt,ti,dict(level=mi['level'],x=x,y=y,cell=cell,inchest=False,oncreature=False))
JCNT=collections.Counter(j['type'] for j in JNK)
JTOTAL=collections.Counter(junk(i)['type'] for i in range(W.thingCount[10]))
EFFECT={
 0:('COMPASS','the icon rotates with the party direction, F033 adds G308_i_PartyDirection'),
 1:('WATERSKIN','ChargeCount 0-3, 800 water each; refilled to 3 at a fountain'),
 2:('JEWEL SYMAL','on the neck: anti-magic +15, and ChargeCount marks it equipped'),
 3:('ILLUMULET','on the neck: +12 magical light, and ChargeCount marks it equipped'),
 5:('BONES','a dead champion; ChargeCount holds the champion index'),
 25:('BOULDER','created by F167 when a Rock pile creature is killed'),
 37:('GEM OF AGES','on the neck: Heal skill +1, not cumulative with SCEPTRE OF LYF'),
 38:('EKKHARD CROSS','on the neck: Defend skill +1, and faster health regeneration'),
 39:('MOONSTONE','on the neck: Influence skill +1 and mana +3'),
 41:('PENDANT FERAL','on the neck: Wizard skill +1'),
 42:('MAGICAL BOX','action FREEZE LIFE, one charge'),
 43:('MAGICAL BOX','action FREEZE LIFE, one charge'),
 45:('ROPE','action CLIMB DOWN'),
 46:("RABBIT'S FOOT",'Luck +10 - and BUG0_37, applied even inside a chest'),
 51:('ZOKATHRA SPELL','conjured by ZO KATH RA; the only object with AllowedSlots 0'),
}
FOODT={29:0,30:1,31:2,32:3,33:4,34:5,35:6,36:7}
