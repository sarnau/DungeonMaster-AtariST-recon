import sys,os,csv
sys.path.insert(0,"../decomp/tools")
import dmgfx
V=[("EN","DM v1.2 English"),("DE","DM v1.2 German"),("FR","DM v1.3 French")]
G={}
for s,v in V:
    it,st,un=dmgfx.read_dat(os.path.join(v,"files","GRAPHICS.DAT"))
    G[s]={i:(bytes(dmgfx.lzw_decompress(it[i],un[i])) if st[i]!=un[i] else bytes(it[i])) for i in (556,560)}
def names556(b):
    out=[];cur=''
    for x in b:
        cur+=chr(x&0x7F)
        if x&0x80: out.append(cur); cur=''
    return out
def act(b):
    p=372; out=[]
    for k in range(44):
        e=b.find(b'\0',p); out.append(b[p:e].decode('latin-1')); p=e+1
    return out
OBJ={s:names556(G[s][556]) for s,_ in V}
ACT={s:act(G[s][560]) for s,_ in V}
w=csv.writer(open("object_names_3lang.csv","w",newline=''))
w.writerow(["index","EN","DE","FR"])
for i in range(199): w.writerow([i,OBJ["EN"][i],OBJ["DE"][i],OBJ["FR"][i]])
w=csv.writer(open("action_names_3lang.csv","w",newline=''))
w.writerow(["index","EN","DE","FR"])
for i in range(44): w.writerow([i,ACT["EN"][i],ACT["DE"][i],ACT["FR"][i]])
same=sum(1 for i in range(199) if OBJ["EN"][i]==OBJ["DE"][i])
samef=sum(1 for i in range(199) if OBJ["EN"][i]==OBJ["FR"][i])
print("199 object names: %d identical EN/DE, %d identical EN/FR"%(same,samef))
for i in range(199):
    print("%3d  %-24s %-26s %s"%(i,OBJ["EN"][i],OBJ["DE"][i],OBJ["FR"][i]))
