import sys, os, struct, csv
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext, dmgfx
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
def oname(s,kind,typ):
    i=NAMEIDX.get((kind,typ)); return OBJ[s][i] if i is not None else '?%d'%typ

def thing(w,s,tt,ti):
    """returns (key, label): key ignores object *names* so a renamed item is not a diff."""
    o=w.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
    if tt==0:
        d=T.door(w,ti)
        k=('DOOR',d['doorSet'],d['ornamentOrdinal'],d['vertical'],d['button'],
           d['magicDestructible'],d['meleeDestructible'])
        return k,"DOOR    set%d orn%-2d %s%s%s%s"%(d['doorSet'],d['ornamentOrdinal'],
            'vertical ' if d['vertical'] else '','button ' if d['button'] else '',
            'magicDestr ' if d['magicDestructible'] else '','meleeDestr' if d['meleeDestructible'] else '')
    if tt==1:
        d=T.teleporter(w,ti)
        k=('TELE',d['targetMapIndex'],d['targetX'],d['targetY'],d['rotation'],d['scope'],d['audible'])
        return k,"TELEPORTER -> map%d (%d,%d) rot%d %s%s"%(d['targetMapIndex'],d['targetX'],
            d['targetY'],d['rotation'],T.TELE_SCOPE[d['scope']],' audible' if d['audible'] else '')
    if tt==2:
        nxt,bits=struct.unpack_from('>HH',w.d,o)
        return ('TEXT',ti,bits&1), "TEXT    #%d %s"%(ti,'visible' if bits&1 else 'hidden')
    if tt==3:
        d=w.sensor(ti)
        k=('SENS',d['type'],d['data'],d['effect'],d['value'],d['onceOnly'],d['revertEffect'],
           d['audible'],d['localEffect'],d['ornamentOrdinal'],d['targetX'],d['targetY'],d['targetCell'])
        nm=T.WALL_SENSOR.get(d['type'],'') if d['type']>9 or d['type']==0 else T.FLOOR_SENSOR.get(d['type'],'')
        nm={'theron/party/creature/object':'any trigger','theron/party/creature':'party/creature',
            'ornament click':'click','party possession':'possession'}.get(nm,nm)
        x=[]
        if d['revertEffect']: x.append('revert')
        if d['audible']: x.append('audible')
        if d['localEffect']: x.append('local')
        if d['ornamentOrdinal']: x.append('orn%d'%d['ornamentOrdinal'])
        return k,"SENSOR  t%-3d %-16s d%-3d %-6s v%d %s-> (%2d,%2d)c%d %s"%(d['type'],nm,d['data'],
            T.EFFECT[d['effect']],d['value'],'once ' if d['onceOnly'] else '     ',
            d['targetX'],d['targetY'],d['targetCell'],' '.join(x))
    if tt==4:
        d=w.group(ti)
        k=('GRP',d['type'],d['count'],tuple(d['health'][:d['count']]),d['behavior'],d['direction'])
        return k,"GROUP   %-17s x%d hp%s %s"%(T.CREATURE.get(d['type'],'creature %d'%d['type']).split(' / ')[0],
            d['count'],d['health'][:d['count']],T.BEHAVIOR.get(d['behavior'],d['behavior']))
    if tt in (5,6,8,10):
        nxt,v=struct.unpack_from('>HH',w.d,o)
        lbl={5:'weapon',6:'armour',8:'potion',10:'junk'}[tt]
        if tt==8:
            typ=(v>>8)&0x7F; flags=('power %d'%(v&0xFF),)+(('doNotDiscard',) if v>>15 else ())
        else:
            typ=v&0x7F; fl=v>>7; flags=tuple(n for b,n in ((1,'doNotDiscard'),(2,'cursed')) if fl&b)
        return (lbl.upper(),typ,flags), "%-7s %-16s (t%d)%s"%(lbl.upper(),oname(s,lbl,typ),typ,
            ('  '+', '.join(flags)) if flags else '')
    if tt==7:
        nxt,v=struct.unpack_from('>HH',w.d,o)
        return ('SCROLL',v&0x3FF,v>>10), "SCROLL  text%d %s"%(v&0x3FF,'closed' if v>>10 else 'open')
    if tt==9: return ('CONT',ti),"CONTAINER"
    return (tt,ti),"type%d #%d"%(tt,ti)

def snapshot(s):
    w=W[s]; out={}
    for mi in w.maps_info():
        for x in range(mi['w']):
            for y in range(mi['h']):
                out[(mi['index'],x,y)]={'sq':w.d[mi['start']+x*mi['h']+y],'things':[]}
    for mi,x,y,sq,cell,tt,ti in w.things():
        k,l=thing(w,s,tt,ti)
        out[(mi['index'],x,y)]['things'].append((cell,(cell,)+k,l))
    return out
S={s:snapshot(s) for s,_ in V}
LEV={mi['index']:mi['level'] for mi in W['v1.2E'].maps_info()}
def sqdesc(v):
    return "%s%s%s%s [%02X]"%(T.SQ[(v>>5)&7],' +things' if v&0x10 else '',
        ' +ornA' if v&0x08 else '',' +ornB' if v&0x04 else '',v)
import difflib
def report(a,b):
    A,B=S[a],S[b]; rows=[]
    for k in sorted(A):
        ea,eb=A[k],B[k]
        ka=[t[1] for t in ea['things']]; kb=[t[1] for t in eb['things']]
        if ea['sq']==eb['sq'] and ka==kb: continue
        rows.append((k,ea,eb,ka,kb))
    print("="*100)
    print("%s  ->  %s   :  %d squares differ"%(a,b,len(rows)))
    for (mi,x,y),ea,eb,ka,kb in rows:
        print("\n  level %-2d   x=%-2d y=%-2d" % (LEV[mi],x,y))
        if ea['sq']!=eb['sq']: print("      square   %s   ->   %s"%(sqdesc(ea['sq']),sqdesc(eb['sq'])))
        if ka!=kb:
            la=[t[2] for t in ea['things']]; lb=[t[2] for t in eb['things']]
            sm=difflib.SequenceMatcher(None,[repr(z) for z in ka],[repr(z) for z in kb],autojunk=False)
            for tag,i1,i2,j1,j2 in sm.get_opcodes():
                if tag=='equal':
                    for i in range(i1,i2): print("         cell%d  %s"%(ea['things'][i][0],la[i]))
                else:
                    for i in range(i1,i2): print("      -  cell%d  %s"%(ea['things'][i][0],la[i]))
                    for j in range(j1,j2): print("      +  cell%d  %s"%(eb['things'][j][0],lb[j]))
    return rows
R={}
for a,b in (("v1.0a","v1.0b"),("v1.0b","v1.1"),("v1.1","v1.2E")):
    R[(a,b)]=report(a,b)
