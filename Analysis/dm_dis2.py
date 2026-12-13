import pickle,difflib,sys
I,FN,S=pickle.load(open("dis.pkl","rb"))
pairs=[(S[i-1],S[i]) for i in range(1,6)]
def report(A,B,verbose=False):
    a=FN[A]; b=FN[B]
    ka=[(f[1],len(f[2])) for f in a]; kb=[(f[1],len(f[2])) for f in b]
    sm=difflib.SequenceMatcher(None,ka,kb,autojunk=False)
    same=0; ch=[]
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for k in range(i2-i1):
                fa,fb=a[i1+k],b[j1+k]
                if fa[2]==fb[2]: same+=1
                else: ch.append(('mod',i1+k,fa,fb))
        else:
            ch.append((tag,i1,(i1,i2),(j1,j2)))
    print("=== %s -> %s : %d/%d identical bodies, %d changed ==="%(A,B,same,len(a),len(ch)))
    return ch,a,b
for A,B in pairs:
    ch,a,b=report(A,B)
    for c in ch[:60]:
        if c[0]=='mod':
            fa,fb=c[2],c[3]
            n=sum(1 for x,y in zip(fa[2],fb[2]) if x!=y)
            print("   fn#%3d @%05X  %d instr, %d differ"%(c[1],fa[0],len(fa[2]),n))
        else:
            print("   [%s] #%d..%d -> #%d..%d"%(c[0],c[2][0],c[2][1],c[3][0],c[3][1]))
    if len(ch)>60: print("   ... %d more"%(len(ch)-60))
    print()
