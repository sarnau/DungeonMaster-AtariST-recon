import os,struct,sys,hashlib
V=["DM v1.0 English 1987-12-08","DM v1.0 English 1987-12-11","DM v1.1 English",
   "DM v1.2 English","DM v1.2 German","DM v1.3 French"]
S=["v1.0a","v1.0b","v1.1","v1.2E","v1.2G","v1.3F"]
def funcs(t):
    """function starts = LINK A6,#imm (4E56) preceded by RTS/JMP or start."""
    out=[]
    for i in range(0,len(t)-3,2):
        if t[i]==0x4E and t[i+1]==0x56:
            out.append(i)
    return out
for s,v in zip(S,V):
    t=open(os.path.join(v,"files","DM.text"),'rb').read()
    f=funcs(t)
    print("%-6s text=%6d  LINK A6 sites=%d"%(s,len(t),len(f)))
