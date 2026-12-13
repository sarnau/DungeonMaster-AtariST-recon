#!/usr/bin/env python3
"""Cross-check the .O parse against MMDIS .S disassembly (segments, local labels, globals)."""
import sys,os,glob,re
sys.setrecursionlimit(400000); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mmobj import parse
OBJ,SDIR=sys.argv[1],sys.argv[2]
tot=good=0
for p in sorted(glob.glob(OBJ+"/*.O")):
    base=os.path.basename(p)[:-2]; sp=os.path.join(SDIR,base+'.S')
    if not os.path.exists(sp): continue
    r=parse(open(p,'rb').read())
    segs=sum(1 for k,a,b in r if k in ('F9','FA','F8'))
    ldef=sum(1 for k,a,b in r if k=='FF'); gdef=sum(1 for k,a,b in r if k=='FE')
    s=open(sp,encoding='latin1').read()
    s_seg=len(re.findall(r'^(?:CODE|DATA|BSS) SEG ',s,re.M))
    s_gd =len(re.findall(r'^\S+:\s*/\* global \*/',s,re.M))
    s_ld =len(re.findall(r'^[^\s:]+:',s,re.M))-s_gd
    tot+=1; good+=(segs==s_seg and ldef==s_ld and gdef==s_gd)
print(f"semantic cross-check: {good}/{tot} objects agree")
sys.exit(0 if good==tot else 1)
