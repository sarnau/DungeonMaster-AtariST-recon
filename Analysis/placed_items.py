import sys,os,struct,csv
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext, dmgfx
from collections import Counter
V=[("v1.0a","DM v1.0 English 1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11"),
   ("v1.1","DM v1.1 English"),("v1.2E","DM v1.2 English")]
W={}; OBJ={}
for s,v in V:
    W[s]=T.Walk(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT"))
    it,st,un=dmgfx.read_dat(os.path.join(v,"files","GRAPHICS.DAT"))
    g=bytes(dmgfx.lzw_decompress(it[556],un[556])) if st[556]!=un[556] else bytes(it[556])
    names=[];cur=''
    for x in g:
        cur+=chr(x&0x7F)
        if x&0x80: names.append(cur); cur=''
    OBJ[s]=names
NAMEIDX={}
ref=OBJ['v1.2E']
for r in csv.DictReader(open("DM v1.2 English/object_info.csv")):
    try: NAMEIDX[(r['thingType'],int(r['type']))]=ref.index(r['name'])
    except ValueError: pass
KIND={5:'weapon',6:'armour',7:'scroll',8:'potion',9:'container',10:'junk'}
def placed(w):
    c=Counter(); seen=set()
    def follow(tt,ti):
        while True:
            if (tt,ti) in seen: return
            seen.add((tt,ti))
            o=w.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
            if tt in KIND:
                v=struct.unpack_from('>H',w.d,o+2)[0]
                typ=(v>>8)&0x7F if tt==8 else (0 if tt==9 else v&0x7F)
                c[(tt,typ)]+=1
                if tt==9:
                    s2=struct.unpack_from('>H',w.d,o+2)[0]
                    if s2 not in (0xFFFE,0xFFFF): follow((s2>>10)&0xF, s2&0x3FF)
            else: c[(tt,None)]+=1
            nxt=struct.unpack_from('>H',w.d,o)[0]
            if nxt in (0xFFFE,0xFFFF): return
            tt,ti=(nxt>>10)&0xF, nxt&0x3FF
    for mi,x,y,sq,cell,tt,ti in w.things(): follow(tt,ti)
    return c
P={s:placed(W[s]) for s,_ in V}
def nm(k):
    tt,typ=k
    if tt not in KIND: return {0:'door',1:'teleporter',2:'text',3:'sensor',4:'creature group'}.get(tt,'type%d'%tt)
    i=NAMEIDX.get((KIND[tt],typ))
    return "%-9s %s"%(KIND[tt], ref[i] if i is not None else '?%d'%typ)
keys=sorted(set().union(*[set(p) for p in P.values()]), key=lambda k:(k[0],k[1] if k[1] is not None else -1))
w=csv.writer(open("placed_items_1.0_to_1.2.csv","w",newline=''))
w.writerow(["kind","v1.0a","v1.0b","v1.1","v1.2E"])
print("%-28s %6s %6s %6s %6s"%("","v1.0a","v1.0b","v1.1","v1.2E"))
chg=0
for k in keys:
    row=[P[s][k] for s,_ in V]
    w.writerow([nm(k)]+row)
    if len(set(row))>1:
        print("%-28s %6d %6d %6d %6d"%(nm(k),*row)); chg+=1
print("\n%-28s %6d %6d %6d %6d"%("TOTAL placed things",*[sum(P[s].values()) for s,_ in V]))
print("%d item kinds changed count"%chg)
