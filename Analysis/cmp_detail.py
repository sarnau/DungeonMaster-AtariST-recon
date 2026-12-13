import sys, os, struct
sys.path.insert(0,"../decomp/tools")
from dmtext import Dungeon, THING_NAMES, BYTECOUNT
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English","DM v1.2 English"]
sh=["v1.0a","v1.0b","v1.1","v1.2E"]
D=[Dungeon(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT")) for v in V]

print("=== WEAPON things: v1.1 vs v1.2E ===")
a,b=D[2],D[3]
for i in range(a.thingCount[5]):
    x=a.d[a.thingOff[5]+4*i:a.thingOff[5]+4*i+4]
    y=b.d[b.thingOff[5]+4*i:b.thingOff[5]+4*i+4]
    if x!=y:
        nx,tx=struct.unpack(">HH",x); ny,ty=struct.unpack(">HH",y)
        print("  weapon #%d: next=%04X type=%04X (item %d chg %d) -> next=%04X type=%04X (item %d chg %d)"
              %(i,nx,tx,tx&0x7F,(tx>>8)&0xFF,ny,ty,ty&0x7F,(ty>>8)&0xFF))

print()
print("=== RawMapData byte diffs ===")
def mapof(d,off):
    # find which map a raw offset belongs to
    for i,m in enumerate(d.maps):
        base=struct.unpack_from(">H",m,0)[0]
        A=struct.unpack_from(">H",m,8)[0]
        w=((A>>6)&0x1F)+1; h=((A>>11)&0x1F)+1
        n=w*h
        if base<=off<base+n:
            k=off-base
            return i,m[6],k//h,k%h
    return None
for i in range(1,4):
    a,b=D[i-1],D[i]
    ra=a.d[a.rawMapOff:]; rb=b.d[b.rawMapOff:]
    ds=[k for k in range(len(ra)) if ra[k]!=rb[k]]
    print(" %s -> %s : %d bytes"%(sh[i-1],sh[i],len(ds)))
    for k in ds:
        loc=mapof(b,k)
        print("    off %5d  %02X -> %02X   %s"%(k,ra[k],rb[k],
              ("map %d (level %d) col %d row %d"%loc) if loc else "?"))

print()
print("=== DOOR things diffs ===")
for i in (1,2):
    a,b=D[i-1],D[i]
    print(" %s -> %s"%(sh[i-1],sh[i]))
    for j in range(min(a.thingCount[0],b.thingCount[0])):
        x=a.d[a.thingOff[0]+4*j:a.thingOff[0]+4*j+4]
        y=b.d[b.thingOff[0]+4*j:b.thingOff[0]+4*j+4]
        if x!=y: print("    door #%d %s -> %s"%(j,x.hex(),y.hex()))
