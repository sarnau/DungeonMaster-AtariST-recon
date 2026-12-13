import sys, os, struct
sys.path.insert(0,"../decomp/tools")
from dmtext import Dungeon, THING_NAMES, BYTECOUNT
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English",
   "DM v1.2 English","DM v1.2 German","DM v1.3 French"]
sh=["v1.0a","v1.0b","v1.1","v1.2E","v1.2G","v1.3F"]
D=[Dungeon(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT")) for v in V]
def sections(d):
    s={}
    s['header']=d.d[0:44]
    s['MAP[]']=d.d[44:44+16*d.mapCount]
    s['ColumnCum']=d.d[d.colCumOff:d.sqFirstOff]
    s['SqFirstThing']=d.d[d.sqFirstOff:d.textOff]
    s['TextData']=d.d[d.textOff:d.thingOff[0]]
    for t in range(16):
        if d.thingCount[t]:
            end=d.thingOff[t]+d.thingCount[t]*BYTECOUNT[t]
            s['thing '+THING_NAMES[t]]=d.d[d.thingOff[t]:end]
    s['RawMapData']=d.d[d.rawMapOff:]
    return s
S=[sections(d) for d in D]
keys=list(S[0].keys())
print("%-20s %8s"%("section","bytes"), ''.join("%12s"%("→"+x) for x in sh[1:]))
for k in keys:
    line="%-20s %8d "%(k,len(S[0][k]))
    for i in range(1,6):
        a,b=S[i-1][k],S[i][k]
        if a==b: line+="%12s"%"same"
        elif len(a)!=len(b): line+="%12s"%("len %d"%len(b))
        else:
            n=sum(1 for x,y in zip(a,b) if x!=y)
            line+="%12s"%("%d B diff"%n)
    print(line)
print()
print("--- direct: v1.2E vs v1.2G / v1.3F (same-length sections) ---")
for k in keys:
    a=S[3][k]
    for j,lbl in ((4,'G'),(5,'F')):
        b=S[j][k]
        if len(a)==len(b):
            n=sum(1 for x,y in zip(a,b) if x!=y)
            print("  %-20s %s: %s"%(k,lbl,"identical" if n==0 else "%d/%d bytes differ"%(n,len(a))))
        else:
            print("  %-20s %s: length %d vs %d"%(k,lbl,len(a),len(b)))
