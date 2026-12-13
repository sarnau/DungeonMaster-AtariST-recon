import sys, os, struct, csv
sys.path.insert(0,"../decomp/tools")
import dmthings as T
V=[("EN","DM v1.2 English"),("DE","DM v1.2 German"),("FR","DM v1.3 French")]
W={s:T.Walk(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT")) for s,v in V}
w=W["EN"]

# What escape-30 slot i means, and which font byte each release renders it with.
# slot 2/3 are literal words in all three releases.
SLOT={0:'?',1:'!',2:'THE ',3:'YOU ',7:"'"}

def decode(s, ti):
    d=W[s]; off=d.texts()[ti][3]
    p=d.textOff+2*off; cc=0; codes=0; esc=0; out=[]; esc30=[]
    while p+1 < d.textOff+2*d.textWords:
        if cc==0: codes=struct.unpack_from('>H',d.d,p)[0]; p+=2; code=(codes>>10)&0x1F
        elif cc==1: code=(codes>>5)&0x1F
        else: code=codes&0x1F
        cc=(cc+1)%3
        if esc:
            if esc==30: out.append(SLOT.get(code,'<%d>'%code)); esc30.append(code)
            else:       out.append(d.G256[code])
            esc=0; continue
        if code<26: out.append(chr(code+65))
        elif code==26: out.append(' ')
        elif code==27: out.append('.')
        elif code==28: out.append('\n')
        elif code<=30: esc=code
        else: break
    return ''.join(out), esc30

# --- classify the 125 TEXT things (geometry is identical in all three) ---
info={}
for mi,x,y,sq,cell,tt,ti in w.things():
    if tt!=2: continue
    info.setdefault(ti,dict(level=mi['level'],x=x,y=y,cell=cell,sq=T.SQ[(sq>>5)&7],kind=None))
for mi,x,y,sq,cell,tt,ti in w.things():
    if tt!=7: continue
    nxt,bits=struct.unpack_from('>HH', w.d, w.thingOff[7]+4*ti)
    d=info.setdefault(bits&0x3FF,dict(kind=None))
    d.update(level=mi['level'],x=x,y=y,cell=cell,sq=T.SQ[(sq>>5)&7],kind='scroll')
for i in range(w.thingCount[7]):
    nxt,bits=struct.unpack_from('>HH', w.d, w.thingOff[7]+4*i)
    d=info.setdefault(bits&0x3FF,dict(level=None,x=None,y=None,cell=None,sq=None,kind=None))
    if d['kind'] is None: d['kind']='scroll'
for ti,d in info.items():
    if d['kind']: continue
    d['kind']='wall inscription' if d.get('sq') in ('wall','fake wall') else 'floor message'
for ti,d in info.items():
    t,_=decode("EN",ti); parts=t.split('\n')
    if len(parts)>=7 and parts[3] in ('M','F'): d['kind']='champion'

rows=[]
for ti in sorted(info):
    d=info[ti]
    loc = "" if d.get('level') is None else "L%d (%d,%d) %s"%(d['level'],d['x'],d['y'],d['sq'])
    cells=[]
    for s,_ in V:
        t,e=decode(s,ti)
        if d['kind']=='champion': t='\n'.join(t.split('\n')[:2])
        cells.append(t)
    rows.append([ti,d['kind'],loc]+cells)
cw=csv.writer(open("dungeon_texts_3lang.csv","w",newline=''))
cw.writerow(["text","kind","where","EN","DE","FR"])
for r in rows: cw.writerow(r[:3]+[c.replace('\n',' | ') for c in r[3:]])
from collections import Counter
print(Counter(r[1] for r in rows), len(rows))
import json; json.dump(rows, open("/private/tmp/claude-501/-Users-sarnau-Downloads-Dungeon-Master/0ca90728-4cf5-4d1a-80d6-281849650854/scratchpad/texts3.json","w"))
for r in rows:
    print("%3d %-17s %s"%(r[0],r[1],r[2]))
    for lab,c in zip(("EN","DE","FR"),r[3:]): print("    %s %s"%(lab,c.replace('\n',' | ')))
