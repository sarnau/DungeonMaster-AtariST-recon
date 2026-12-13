import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
from dmtext import Dungeon
import dmthings as T
V=[("v1.0a","DM v1.0 English 1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11"),
   ("v1.1","DM v1.1 English"),("v1.2E","DM v1.2 English"),
   ("v1.2G","DM v1.2 German"),("v1.3F","DM v1.3 French")]
D={}
for s,v in V:
    D[s]=T.Walk(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT"))

print("=== escape tables (graphic 559) ===")
for s,_ in V:
    d=D[s]
    n255=sum(1 for x in d.G255 if x); n256=sum(1 for x in d.G256 if x); n257=sum(1 for x in d.G257 if x)
    print("%-6s G255 message/scroll:%2d  G256 char:%2d  G257 inscription:%2d"%(s,n255,n256,n257))
print()
for s,_ in V:
    d=D[s]
    print("%s:"%s)
    print("   G255 =", [x for x in d.G255 if x])
    print("   G256 =", [x for x in d.G256 if x])
    print("   G257 =", [x for x in d.G257 if x])
print()
print("=== escape-code usage across all TEXT things ===")
def usage(d):
    # scan raw 5-bit stream of every text thing
    cnt=collections.Counter()
    for i,nxt,vis,off in d.texts():
        p=d.textOff+2*off; cc=0; codes=0
        while p+1 < d.textOff+2*d.textWords:
            if cc==0: codes=struct.unpack_from('>H',d.d,p)[0]; p+=2; code=(codes>>10)&0x1F
            elif cc==1: code=(codes>>5)&0x1F
            else: code=codes&0x1F
            cc=(cc+1)%3
            if code==31: break
            cnt[code]+=1
    return cnt
for s,_ in V:
    c=usage(D[s])
    print("%-6s codes: sep28=%-4d esc29=%-4d esc30=%-4d total=%d"%(s,c[28],c[29],c[30],sum(c.values())))
