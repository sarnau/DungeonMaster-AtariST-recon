import os,struct,difflib
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English",
   "DM v1.2 English","DM v1.2 German","DM v1.3 French"]
S=["v1.0a","v1.0b","v1.1","v1.2E","v1.2G","v1.3F"]
def load(v):
    d=open(os.path.join(v,"files","DM.PRG"),'rb').read()
    m,ts,ds,bs,ss,r1,fl,ab=struct.unpack_from('>HIIIIIIH',d,0)
    seg=bytearray(d[28:28+ts+ds]); rel=d[28+ts+ds:]
    first=struct.unpack_from('>I',rel,0)[0]
    fixups=[]
    if first:
        o=first; fixups.append(o); p=4
        while p<len(rel) and rel[p]:
            if rel[p]==1: o+=254
            else: o+=rel[p]; fixups.append(o)
            p+=1
    for o in fixups:
        if o+4<=len(seg): seg[o:o+4]=b'\0\0\0\0'
    return bytes(seg[:ts]), bytes(seg[ts:]), fixups, ts, ds
T={};D={};FX={}
for s,v in zip(S,V):
    T[s],D[s],FX[s],ts,ds=load(v)
def funcs(t):
    st=[i for i in range(0,len(t)-3,2) if t[i]==0x4E and t[i+1]==0x56]
    return [(i, (st[k+1] if k+1<len(st) else len(t))-i, struct.unpack_from('>h',t,i+2)[0])
            for k,i in enumerate(st)]
F={s:funcs(T[s]) for s in S}
import sys
pairs=[(S[i-1],S[i]) for i in range(1,6)]+[("v1.2E","v1.3F")]
for A,B in pairs:
    ka=[x[2] for x in F[A]]; kb=[x[2] for x in F[B]]
    sm=difflib.SequenceMatcher(None,ka,kb,autojunk=False)
    same=0; ch=[]
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for k in range(i2-i1):
                fa,fb=F[A][i1+k],F[B][j1+k]
                a=T[A][fa[0]:fa[0]+fa[1]]; b=T[B][fb[0]:fb[0]+fb[1]]
                if a==b: same+=1
                else:
                    nd=sum(1 for x,y in zip(a,b) if x!=y) if fa[1]==fb[1] else None
                    ch.append((i1+k,fa[0],fa[1],fb[1],nd,-fa[2]))
        else:
            ch.append((i1,None,tag,(i1,i2),(j1,j2),None))
    print("=== %s -> %s : %d/%d functions identical, %d changed ==="%(A,B,same,len(F[A]),len(ch)))
    for c in ch:
        if c[1] is None: print("    [%s] %s#%d..%d -> %s#%d..%d"%(c[2],A,c[3][0],c[3][1],B,c[4][0],c[4][1]))
        else: print("    fn#%3d @%06X len %5d->%5d %s frame=%d"%(c[0],c[1],c[2],c[3],
              ("(%d bytes differ)"%c[4]) if c[4] is not None else "(size change)", c[5]))
    print()
