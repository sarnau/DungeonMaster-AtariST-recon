import sys, os, struct, csv, json
sys.path.insert(0,"../decomp/tools")
import dmtext, dmthings as T

SRC="DM v1.2 English"
B=os.path.join(SRC,"files")+"/"
W=T.Walk(B+"DUNGEON.DAT", B+"GRAPHICS.DAT")
d=W.d
KIND={5:'weapon',6:'armour',7:'scroll',8:'potion',9:'container',10:'junk'}
NAMES={}; ICON={}
for r in csv.DictReader(open("DM v1.2 English/object_info.csv")):
    NAMES[(r['thingType'],int(r['type']))]=r['name']; ICON[(r['thingType'],int(r['type']))]=int(r['icon'])
G559=None
STATS=['Luck','Strength','Dexterity','Wisdom','Vitality','AntiMagic','AntiFire']
HIDDEN=['Swing','Thrust','Club','Parry','Steal','Fight','Throw','Shoot',
        'Identify','Heal','Influence','Defend','Fire','Air','Earth','Water']
CLASSES=['Fighter','Ninja','Priest','Wizard']
TYPES=['door','teleporter','text','sensor','group','weapon','armour','scroll',
       'potion','container','missile','explosion','junk']

def dec(s,n):
    v=0
    for c in s[:n]: v=(v<<4)+(ord(c)-ord('A'))
    return v

def parse(txt):
    name,rest=txt.split('\n',1)
    title,rest=rest.split('\n',1)
    rest=rest[1:] if rest.startswith('\n') else rest.split('\n',1)[1]
    p=rest
    male = p[0]=='M'
    p=p[2:]
    health,stamina,mana=dec(p,4),dec(p[4:],4),dec(p[8:],4)
    p=p[13:]
    stats=[dec(p[2*i:],2) for i in range(7)]
    p=p[15:]
    skills=[ord(p[i])-ord('A') for i in range(16)]
    return dict(Name=name.strip(),Title=title.strip(),Male=male,
                Health=health,Stamina=stamina,Mana=mana,
                Stats=stats,Skills=skills)

def objname(ttype, ti):
    o=W.thingOff[ttype]+dmtext.BYTECOUNT[ttype]*ti
    v=struct.unpack_from('>H',d,o+2)[0]
    k=(v>>8)&0x7F if ttype==8 else (0 if ttype==9 else v&0x7F)
    return NAMES.get((KIND[ttype],k),'?%d'%k), ICON.get((KIND[ttype],k),0)

mi=W.maps_info()[0]
sq={}
for m,x,y,s,cell,tt,ti in W.things():
    if m['index']!=0: continue
    sq.setdefault((x,y),[]).append((cell,tt,ti,s))

champs={}
for (x,y),lst in sq.items():
    for cell,tt,ti,s in lst:
        if tt!=3: continue
        sn=W.sensor(ti)
        if sn['type']!=127: continue
        kit=[]
        for c,t2,i2,_ in lst:
            if t2 in KIND:
                nm,ic=objname(t2,i2); kit.append((c,KIND[t2],nm,ic))
        champs[sn['data']]=dict(portrait=sn['data'],mx=x,my=y,cell=cell,
            square=(s>>5)&7, ornament=sn['ornamentOrdinal'], effect=sn['effect'],
            audible=sn['audible'], value=sn['value'], once=sn['onceOnly'],
            tx=sn['targetX'],ty=sn['targetY'],tcell=sn['targetCell'],
            local=sn['localEffect'], kit=kit)

# find the TEXT thing on the adjacent floor square for each mirror
for p,c in champs.items():
    for (x,y),lst in sq.items():
        if abs(x-c['mx'])+abs(y-c['my'])!=1: continue
        for cell,tt,ti,s in lst:
            if tt!=2: continue
            _,bits=struct.unpack_from('>HH',d,W.thingOff[2]+4*ti)
            txt=W.decode(bits>>3,'scroll')
            if '\n' not in txt or len(txt)<40: continue
            try: r=parse(txt)
            except Exception: continue
            c.update(r); c['tx_sq']=x; c['ty_sq']=y; c['raw']=txt
            c['facing']= 'north' if y>c['my'] else 'south' if y<c['my'] else 'west' if x>c['mx'] else 'east'
print(len(champs), sorted(champs))
json.dump(champs,open('champ_data.json','w'),indent=1)
for p in sorted(champs):
    c=champs[p]
    print('%2d %-8s %-22s %s mirror(%2d,%2d)c%d orn%2d face%-6s HP%4d ST%4d MA%3d  %s | %s'%(
        p,c.get('Name','?'),c.get('Title',''),'M' if c.get('Male') else 'F',c['mx'],c['my'],c['cell'],
        c['ornament'],c.get('facing','?'),c.get('Health',0),c.get('Stamina',0),c.get('Mana',0),
        ' '.join('%2d'%v for v in c.get('Stats',[])),
        ', '.join(n for _,_,n,_ in c['kit'])))
