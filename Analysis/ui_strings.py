import json,os,csv,re
J=json.load(open('/tmp/claude-501/-Users-sarnau-Downloads-Dungeon-Master/0ca90728-4cf5-4d1a-80d6-281849650854/scratchpad/loc3.json'))
DATA={k:open(os.path.join(v,"files","DM.data"),'rb').read()
      for k,v in [("EN","DM v1.2 English"),("DE","DM v1.2 German"),("FR","DM v1.3 French")]}
def unesc(s): return s.replace('\\n','\n').replace('\\t','\t').replace('\\"','"').replace('\\\\','\\')
def inbin(k,s):
    b=unesc(s).encode('latin-1')+b'\0'
    o=DATA[k].find(b)
    while o>=0:
        if o==0 or DATA[k][o-1]==0: return True
        o=DATA[k].find(b,o+1)
    return False
rows=[]
for name,langs in J["named"].items():
    if not ({'DE','FR'} & set(langs)): continue
    rows.append(("DIALOG.C", name.split('_pc_')[1], langs.get("EN",""), langs.get("DE",""), langs.get("FR","")))
for path,c in J["groups"]:
    L={k:[s for s in c.get(k,[]) if inbin(k,s)] for k in ("EN","DE","FR")}
    if not (L["DE"] or L["FR"]): continue
    n=max(len(L[k]) for k in L)
    for i in range(n):
        rows.append((os.path.basename(path),"",
                     L["EN"][i] if i<len(L["EN"]) else "",
                     L["DE"][i] if i<len(L["DE"]) else "",
                     L["FR"][i] if i<len(L["FR"]) else ""))
# --- known structural fixes -------------------------------------------------
def fixup(rows):
    out=[]
    for r in rows:
        if not (r[2].strip() or r[3].strip() or r[4].strip()): continue
        out.append(list(r))
    # MENUS.C: the French build splits " SPELL." into ENVOUTEMENT./EXORCISME.
    idx=[i for i,r in enumerate(out) if r[2].strip()=="NEEDS MORE PRACTICE WITH THIS"]
    if idx:
        i=idx[0]
        blk=out[i:i+6]
        fr=[r[4] for r in blk]
        blk[0][4]=fr[0]
        blk[1][4]="ENVOUTEMENT.  /  EXORCISME."   # wizard / priest
        blk[2][4]=fr[4]
        blk[3][4]=fr[5]
        out=out[:i]+blk[:4]+out[i+6:]
    for r in out:
        for k in (2,3,4): r[k]=r[k].replace("\\\\","\\")
    return [tuple(r) for r in out]
rows=fixup(rows)
# verification
bad=[r for r in rows for k,v in (("EN",r[2]),("DE",r[3]),("FR",r[4])) if v.strip() and "/" not in v[-14:] and not inbin(k,v)]
w=csv.writer(open("ui_strings.csv","w",newline=''))
w.writerow(["source","global","EN_v1.2","DE_v1.2","FR_v1.3"]); w.writerows(rows)
print("%-11s %-26s %-43s %-52s %s"%("file","global","EN v1.2","DE v1.2","FR v1.3"))
for r in rows: print("%-11s %-26s %-43s %-52s %s"%r)
print("\n%d rows; %d string(s) not found in the matching binary"%(len(rows),len(bad)))
for b in bad: print("   MISSING:",b)
