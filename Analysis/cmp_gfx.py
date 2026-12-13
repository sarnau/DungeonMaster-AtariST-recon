import sys, os, hashlib
sys.path.insert(0,"../decomp/tools")
import dmgfx
V=[("v1.0a","DM v1.0 English 1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11"),
   ("v1.1","DM v1.1 English"),("v1.2E","DM v1.2 English"),
   ("v1.2G","DM v1.2 German"),("v1.3F","DM v1.3 French")]
G={}
for s,v in V:
    items,st,un=dmgfx.read_dat(os.path.join(v,"files","GRAPHICS.DAT"))
    blobs=[]
    for i in range(len(items)):
        b = dmgfx.lzw_decompress(items[i],un[i]) if st[i]!=un[i] else items[i]
        blobs.append(bytes(b))
    G[s]=blobs
    print("%-6s graphics=%d  total unpacked=%d"%(s,len(blobs),sum(len(b) for b in blobs)))
print()
sh=[s for s,_ in V]
for i in range(1,6):
    a,b=G[sh[i-1]],G[sh[i]]
    diff=[k for k in range(min(len(a),len(b))) if a[k]!=b[k]]
    print("%s -> %s : %d/%d graphics differ%s"%(sh[i-1],sh[i],len(diff),len(a),
          "" if len(a)==len(b) else "  (count %d -> %d)"%(len(a),len(b))))
    print("   ", diff)
print()
print("=== v1.2E as baseline ===")
for s in ("v1.2G","v1.3F"):
    a,b=G["v1.2E"],G[s]
    diff=[k for k in range(min(len(a),len(b))) if a[k]!=b[k]]
    print("v1.2E -> %s : %d differ: %s"%(s,len(diff),diff))
