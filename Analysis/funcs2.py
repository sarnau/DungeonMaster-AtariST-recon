import os,struct,difflib
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English",
   "DM v1.2 English","DM v1.2 German","DM v1.3 French"]
S=["v1.0a","v1.0b","v1.1","v1.2E","v1.2G","v1.3F"]
def funcs(t):
    st=[i for i in range(0,len(t)-3,2) if t[i]==0x4E and t[i+1]==0x56]
    out=[]
    for k,i in enumerate(st):
        end = st[k+1] if k+1<len(st) else len(t)
        imm = struct.unpack_from('>h',t,i+2)[0]
        out.append((i,end-i,imm))
    return out
F={}; T={}
for s,v in zip(S,V):
    T[s]=open(os.path.join(v,"files","DM.text"),'rb').read()
    F[s]=funcs(T[s])
def align(a,b):
    ka=[x[2] for x in a]; kb=[x[2] for x in b]
    sm=difflib.SequenceMatcher(None,ka,kb,autojunk=False)
    return sm.get_opcodes()
for i in range(1,6):
    A,B=S[i-1],S[i]
    ops=align(F[A],F[B])
    print("=== %s -> %s ==="%(A,B))
    nsame=nch=0
    for tag,i1,i2,j1,j2 in ops:
        if tag=='equal':
            for k in range(i2-i1):
                fa,fb=F[A][i1+k],F[B][j1+k]
                if fa[1]!=fb[1]:
                    print("   fn#%3d @%06X  len %5d -> %5d   (%+d)  frame=%d"%(i1+k,fa[0],fa[1],fb[1],fb[1]-fa[1],-fa[2]))
                    nch+=1
                else:
                    a=T[A][fa[0]:fa[0]+fa[1]]; b=T[B][fb[0]:fb[0]+fb[1]]
                    if a!=b:
                        nd=sum(1 for x,y in zip(a,b) if x!=y)
                        print("   fn#%3d @%06X  len %5d  same size, %d bytes differ  frame=%d"%(i1+k,fa[0],fa[1],nd,-fa[2]))
                        nch+=1
                    else: nsame+=1
        else:
            print("   [%s] %s#%d..%d  ->  %s#%d..%d"%(tag,A,i1,i2,B,j1,j2))
            nch+=1
    print("   ... %d functions identical, %d changed/inserted"%(nsame,nch))
