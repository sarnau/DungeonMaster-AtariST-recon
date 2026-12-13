import os,re,difflib,struct,pickle
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English",
   "DM v1.2 English","DM v1.2 German","DM v1.3 French"]
S=["v1.0a","v1.0b","v1.1","v1.2E","v1.2G","v1.3F"]
LINE=re.compile(r'^\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)$')
A5=re.compile(r'%a5@\((\d+)\)')
HEX=re.compile(r'0x([0-9a-f]+)')
class Ver:
    def __init__(s,v):
        s.t=open(os.path.join(v,"files","DM.text"),'rb').read()
        s.ins=[];
        for l in open(os.path.join(v,"files","DM.text.dis"),errors='replace'):
            m=LINE.match(l)
            if m: s.ins.append((int(m.group(1),16), m.group(3).strip()))
        n=0
        while s.t[n*6]==0x4E and s.t[n*6+1]==0xF9: n+=1
        s.tbl=[struct.unpack_from('>I',s.t,i*6+2)[0] for i in range(n)]
        s.starts=[a for a,x in s.ins if x.startswith('linkw %fp,#')]
        s.sset={a:i for i,a in enumerate(s.starts)}
        s.fn=[]
        idx={a:k for k,(a,x) in enumerate(s.ins)}
        for j,a in enumerate(s.starts):
            e=s.starts[j+1] if j+1<len(s.starts) else None
            k0=idx[a]; k1=idx[e] if e is not None else len(s.ins)
            s.fn.append((a,s.ins[k0:k1]))
    def fnof(s,addr):
        import bisect
        i=bisect.bisect_right(s.starts,addr)-1
        return i if i>=0 else None
    def norm(s,txt):
        def a5(m):
            d=int(m.group(1))
            if d%6==0 and d//6<len(s.tbl):
                f=s.fnof(s.tbl[d//6])
                return "FN%d"%f if f is not None else "TBL%d"%(d//6)
            return "A5+%d"%d
        txt=A5.sub(a5,txt)
        def hx(m):
            v=int(m.group(1),16)
            f=s.fnof(v)
            if f is not None and v<len(s.t):
                return "FN%d+%d"%(f,v-s.starts[f])
            return "L"
        return HEX.sub(hx,txt)
D={}
for s,v in zip(S,V):
    D[s]=Ver(v)
    print(s,"tbl=%d funcs=%d"%(len(D[s].tbl),len(D[s].fn)))
NORM={s:[[D[s].norm(x) for a,x in f[1]] for f in D[s].fn] for s in S}
pickle.dump((S,{s:[(f[0],f[1]) for f in D[s].fn] for s in S},NORM),open("dis3.pkl","wb"))
