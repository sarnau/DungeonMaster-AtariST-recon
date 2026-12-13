import os,re,difflib,struct,sys
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English",
   "DM v1.2 English","DM v1.2 German","DM v1.3 French"]
S=["v1.0a","v1.0b","v1.1","v1.2E","v1.2G","v1.3F"]
LINE=re.compile(r'^\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)$')
HEX=re.compile(r'0x[0-9a-f]+')
def load(v):
    ins=[]
    for l in open(os.path.join(v,"files","DM.text.dis"),errors='replace'):
        m=LINE.match(l)
        if not m: continue
        a=int(m.group(1),16); txt=m.group(3).strip()
        ins.append((a,txt))
    return ins
def norm(t): return HEX.sub('L',t)
I={s:load(v) for s,v in zip(S,V)}
def split_funcs(ins):
    starts=[k for k,(a,t) in enumerate(ins) if t.startswith('linkw %fp,#') or t.startswith('linkw %a6,#')]
    out=[]
    for j,k in enumerate(starts):
        e=starts[j+1] if j+1<len(starts) else len(ins)
        out.append((ins[k][0], ins[k][1], [norm(t) for a,t in ins[k:e]], k, e))
    return out
FN={s:split_funcs(I[s]) for s in S}
for s in S: print(s, len(FN[s]), "functions")
import pickle
pickle.dump((I,FN,S),open("dis.pkl","wb"))
