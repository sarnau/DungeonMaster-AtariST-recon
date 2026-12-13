import pickle,difflib,re
S,FN,NORM=pickle.load(open("dis3.pkl","rb"))
# second normalization pass: FN ordinals shift when functions are inserted.
# Align function lists first (on instruction-count + link frame), then remap.
def key(nf): return (nf[0], len(nf))
def align(A,B):
    ka=[(NORM[A][i][0],len(NORM[A][i])) for i in range(len(NORM[A]))]
    kb=[(NORM[B][i][0],len(NORM[B][i])) for i in range(len(NORM[B]))]
    sm=difflib.SequenceMatcher(None,ka,kb,autojunk=False)
    m={}
    ops=sm.get_opcodes()
    for tag,i1,i2,j1,j2 in ops:
        if tag=='equal':
            for k in range(i2-i1): m[i1+k]=j1+k
    return m,ops
FNRE=re.compile(r'FN(\d+)')
def remap(txt,m):
    return FNRE.sub(lambda x: "FN%s"%m.get(int(x.group(1)),'?'), txt)
pairs=[(S[i-1],S[i]) for i in range(1,6)]
OUT={}
for A,B in pairs:
    m,ops=align(A,B)
    same=0; ch=[]
    for tag,i1,i2,j1,j2 in ops:
        if tag=='equal':
            for k in range(i2-i1):
                x=[remap(t,m) for t in NORM[A][i1+k]]
                y=NORM[B][j1+k]
                if x==y: same+=1
                else: ch.append((i1+k,j1+k,x,y))
        else: ch.append(('STRUCT',tag,(i1,i2),(j1,j2)))
    print("=== %s -> %s : %d/%d function bodies identical, %d changed ==="%(A,B,same,len(NORM[A]),len(ch)))
    OUT[(A,B)]=(ch,m)
    for c in ch:
        if c[0]=='STRUCT': print("   [%s] %s#%d..%d -> %s#%d..%d"%(c[1],A,c[2][0],c[2][1],B,c[3][0],c[3][1]))
        else:
            n=sum(1 for u,v in zip(c[2],c[3]) if u!=v)
            print("   fn#%3d @%05X  %d instr, %d differ%s"%(c[0],FN[A][c[0]][0],len(c[2]),n,
                  "" if len(c[2])==len(c[3]) else "  (len %d -> %d)"%(len(c[2]),len(c[3]))))
    print()
pickle.dump(OUT,open("dis4.pkl","wb"))
