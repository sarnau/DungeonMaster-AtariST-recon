import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmthings as T
V=[("v1.0a","DM v1.0 English 1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11"),
   ("v1.1","DM v1.1 English"),("v1.2E","DM v1.2 English"),
   ("v1.2G","DM v1.2 German"),("v1.3F","DM v1.3 French")]
out={}
for s,v in V:
    d=T.Walk(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT"))
    lines=[]
    for i,nxt,vis,off in d.texts():
        lines.append("%3d %s"%(i, d.decode(off,'scroll').replace('\n',' | ')))
    out[s]=lines
    open(os.path.join(v,"dungeon_texts_all.txt"),"w").write('\n'.join(lines)+'\n')
# diff English builds
import difflib
for a,b in (("v1.0a","v1.0b"),("v1.0b","v1.1"),("v1.1","v1.2E")):
    print("=== %s -> %s ==="%(a,b))
    n=0
    for l in difflib.unified_diff(out[a],out[b],a,b,lineterm='',n=0):
        if l.startswith(('---','+++','@@')): continue
        print("  "+l); n+=1
    if n==0: print("  (identical)")
