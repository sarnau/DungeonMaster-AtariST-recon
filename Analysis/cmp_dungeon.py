import sys, os, struct
sys.path.insert(0,"../decomp/tools")
from dmtext import Dungeon, THING_NAMES
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English",
   "DM v1.2 English","DM v1.2 German","DM v1.3 French"]
D={}
for v in V:
    D[v]=Dungeon(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT"))
sh=["v1.0a","v1.0b","v1.1","v1.2E","v1.2G","v1.3F"]
def row(lbl, fn):
    print("%-22s"%lbl + ''.join("%9s"%fn(D[v]) for v in V))
print("%-22s"%"" + ''.join("%9s"%s for s in sh))
row("file size", lambda d: len(d.d))
row("seed", lambda d: d.seed)
row("mapCount", lambda d: d.mapCount)
row("textWords", lambda d: d.textWords)
row("sqFirstCount", lambda d: d.sqFirstCount)
row("rawMapBytes", lambda d: d.rawMapBytes)
row("partyLoc", lambda d: "%04X"%d.partyLoc)
for t in range(16):
    if any(D[v].thingCount[t] for v in V):
        row("  #"+THING_NAMES[t], lambda d,t=t: d.thingCount[t])
print()
# per-map geometry
for v,s in zip(V,sh):
    d=D[v]
    g=[]
    for m in d.maps:
        A=struct.unpack_from(">H",m,8)[0]
        w=((A>>6)&0x1F)+1; h=((A>>11)&0x1F)+1
        lvl=m[6]
        g.append("%dx%d"%(w,h))
    print("%-6s maps=%d  %s"%(s,len(d.maps),' '.join(g)))
