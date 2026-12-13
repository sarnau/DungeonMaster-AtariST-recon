import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmthings as T
V=[("v1.0a","DM v1.0 English 1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11"),
   ("v1.1","DM v1.1 English"),("v1.2E","DM v1.2 English"),
   ("v1.2G","DM v1.2 German"),("v1.3F","DM v1.3 French")]
D={s:T.Walk(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT")) for s,v in V}
print("=== escape-30 argument histogram ===")
def esc_args(d):
    c30=collections.Counter(); c29=collections.Counter()
    for i,nxt,vis,off in d.texts():
        p=d.textOff+2*off; cc=0; codes=0; esc=0
        while p+1 < d.textOff+2*d.textWords:
            if cc==0: codes=struct.unpack_from('>H',d.d,p)[0]; p+=2; code=(codes>>10)&0x1F
            elif cc==1: code=(codes>>5)&0x1F
            else: code=codes&0x1F
            cc=(cc+1)%3
            if esc==30: c30[code]+=1; esc=0; continue
            if esc==29: c29[code]+=1; esc=0; continue
            if code==31: break
            if code in (29,30): esc=code
    return c30,c29
for s,_ in V:
    a,b=esc_args(D[s])
    print("%-6s esc30 args: %s"%(s, dict(sorted(a.items()))))
    if b: print("       esc29 args: %s"%dict(sorted(b.items())))
print()
print("=== text thing counts by kind ===")
# classify by how they're referenced: scroll / inscription (wall text sensor) / floor message
for s,_ in V:
    d=D[s]
    ts=d.texts()
    print("%-6s TEXT things=%d  visible=%d"%(s,len(ts),sum(1 for t in ts if t[2])))
