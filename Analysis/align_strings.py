import os,re,difflib,struct,bisect,csv
V=[("EN","DM v1.2 English"),("DE","DM v1.2 German"),("FR","DM v1.3 French")]
LINE=re.compile(r'^\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)$')
A4P=re.compile(r'%a4@\((\d+)\)')
A4N=re.compile(r'%a4@\(-\d+\)')
A5=re.compile(r'%a5@\((\d+)\)')
HEX=re.compile(r'0x[0-9a-f]+')
class Ver:
    def __init__(s,v):
        s.t=open(os.path.join(v,"files","DM.text"),'rb').read()
        s.d=open(os.path.join(v,"files","DM.data"),'rb').read()
        s.ins=[(int(m.group(1),16),m.group(3).strip())
               for m in map(LINE.match,open(os.path.join(v,"files","DM.text.dis"),errors='replace')) if m]
        n=0
        while s.t[n*6]==0x4E and s.t[n*6+1]==0xF9: n+=1
        s.tbl=[struct.unpack_from('>I',s.t,i*6+2)[0] for i in range(n)]
        s.starts=[a for a,x in s.ins if x.startswith('linkw %fp,#')]
        idx={a:k for k,(a,x) in enumerate(s.ins)}
        s.fn=[]
        for j,a in enumerate(s.starts):
            k0=idx[a]; k1=idx[s.starts[j+1]] if j+1<len(s.starts) else len(s.ins)
            s.fn.append(list(range(k0,k1)))
    def fnof(s,a):
        i=bisect.bisect_right(s.starts,a)-1
        return i if i>=0 else None
    def strat(s,o):
        e=s.d.find(b'\0',o)
        return s.d[o:e if e>=0 else len(s.d)].decode('latin-1')
    def norm(s,txt):
        txt=A5.sub(lambda m: "FN%s"%(s.fnof(s.tbl[int(m.group(1))//6]) if int(m.group(1))%6==0 and int(m.group(1))//6<len(s.tbl) else '?'), txt)
        txt=HEX.sub(lambda m: "FN%s"%s.fnof(int(m.group(1) if m.lastindex else m.group(0),16)) if False else "L", txt)
        txt=A4P.sub("STR",txt); txt=A4N.sub("G",txt)
        return txt
Vs={s:Ver(v) for s,v in V}
def refs(o,i):        # ordered (funcidx, instridx) -> disp
    pass
def pair(A,B):
    a,b=Vs[A],Vs[B]
    na=[[a.norm(a.ins[k][1]) for k in f] for f in a.fn]
    nb=[[b.norm(b.ins[k][1]) for k in f] for f in b.fn]
    ka=[(x[0],len(x)) for x in na]; kb=[(x[0],len(x)) for x in nb]
    sm=difflib.SequenceMatcher(None,ka,kb,autojunk=False)
    out=[]
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag!='equal': continue
        for k in range(i2-i1):
            fa,fb=a.fn[i1+k],b.fn[j1+k]
            xa,xb=na[i1+k],nb[j1+k]
            s2=difflib.SequenceMatcher(None,xa,xb,autojunk=False)
            for t2,p1,p2,q1,q2 in s2.get_opcodes():
                if t2!='equal': continue
                for m in range(p2-p1):
                    ta=a.ins[fa[p1+m]][1]; tb=b.ins[fb[q1+m]][1]
                    ma=A4P.search(ta); mb=A4P.search(tb)
                    if ma and mb:
                        out.append((int(ma.group(1)),int(mb.group(1))))
    return out
res={}
for B in ("DE","FR"):
    seen=set(); rows=[]
    for oa,ob in pair("EN",B):
        if oa in seen: continue
        seen.add(oa); rows.append((oa,ob))
    res[B]=dict(rows); print(B,"paired",len(rows),"string references")
EN=Vs["EN"]
order=[]
seen=set()
for a,t in EN.ins:
    for m in A4P.finditer(t):
        o=int(m.group(1))
        if o<len(EN.d) and o not in seen: seen.add(o); order.append(o)
w=csv.writer(open("ui_strings.csv","w",newline=''))
w.writerow(["en_offset","EN","DE","FR"])
rows=[]
for o in order:
    e=EN.strat(o)
    de=Vs["DE"].strat(res["DE"][o]) if o in res["DE"] else None
    fr=Vs["FR"].strat(res["FR"][o]) if o in res["FR"] else None
    rows.append((o,e,de,fr))
    w.writerow([o,e,de if de is not None else "?",fr if fr is not None else "?"])
for o,e,de,fr in rows:
    print("%5d | %-44r %-46r %r"%(o,e,de,fr))

# ---- second pass: fill FR gaps by monotone interpolation between verified anchors ----
def codeorder(v):
    seen=set(); out=[]
    for a,t in v.ins:
        for m in A4P.finditer(t):
            o=int(m.group(1))
            if o<len(v.d) and o not in seen: seen.add(o); out.append(o)
    return out
EO=codeorder(Vs["EN"]); FO=codeorder(Vs["FR"]); DO=codeorder(Vs["DE"])
ei={o:i for i,o in enumerate(EO)}; fi={o:i for i,o in enumerate(FO)}
anchors=sorted((ei[a],fi[b]) for a,b in res["FR"].items() if a in ei and b in fi)
# keep strictly increasing anchors
mono=[]
for x,y in anchors:
    if not mono or (x>mono[-1][0] and y>mono[-1][1]): mono.append((x,y))
pairs=dict(mono)
mono=[(-1,-1)]+mono+[(len(EO),len(FO))]
for (x0,y0),(x1,y1) in zip(mono,mono[1:]):
    if x1-x0 == y1-y0:
        for k in range(1,x1-x0): pairs[x0+k]=y0+k
    else:
        # piecewise: extend the left anchor's delta forward, the right anchor's backward
        dl=y0-x0; dr=y1-x1
        for k in range(1,x1-x0):
            x=x0+k
            if x+dl < y1 and x+dl > y0: pairs.setdefault(x, x+dl)
        for k in range(1,x1-x0):
            x=x1-k
            if x not in pairs and y0 < x+dr < y1: pairs[x]=x+dr
print("FR pairs after interpolation:",len(pairs),"of",len(EO))
w=csv.writer(open("ui_strings.csv","w",newline=''))
w.writerow(["en_offset","EN","DE","FR"])
for i,o in enumerate(EO):
    e=Vs["EN"].strat(o)
    de=Vs["DE"].strat(res["DE"][o]) if o in res["DE"] else (Vs["DE"].strat(DO[i]) if i<len(DO) else "?")
    fr=Vs["FR"].strat(FO[pairs[i]]) if i in pairs else "?"
    w.writerow([o,e,de,fr])
print(open("ui_strings.csv").read()[:200])
