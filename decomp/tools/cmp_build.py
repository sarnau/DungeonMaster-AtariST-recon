#!/usr/bin/env python3
"""Compare a freshly built engine PRG against the original, classifying differences."""
import struct,sys,os
def parts(p):
    d=open(p,'rb').read(); m,ts,ds,bs,ss,r,f,a=struct.unpack_from('>HIIIIIIH',d,0)
    return dict(raw=d,text=d[28:28+ts],data=d[28+ts:28+ts+ds],ts=ts,ds=ds,bs=bs,
                reloc=d[28+ts+ds:])
def jt(t):
    n=0
    while n*6+6<=len(t) and struct.unpack_from('>H',t,n*6)[0]==0x4ef9: n+=1
    return n
A=parts(sys.argv[1]); B=parts(sys.argv[2])
print(f"{'':22}{'BUILT':>10}{'ORIGINAL':>12}")
for k in ('ts','ds','bs'):
    print(f"  {k:20}{A[k]:>10}{B[k]:>12}  {'same' if A[k]==B[k] else 'DIFF'}")
print(f"  {'jump table':20}{jt(A['text']):>10}{jt(B['text']):>12}")
print(f"  {'reloc bytes':20}{len(A['reloc']):>10}{len(B['reloc']):>12}")
print(f"  {'file bytes':20}{len(A['raw']):>10}{len(B['raw']):>12}")
n=min(A['ts'],B['ts'])
d=[i for i in range(n) if A['text'][i]!=B['text'][i]]
print(f"\ntext: {len(d)} differing bytes in first {n} ({100*len(d)/n:.2f}%)")
if d:
    runs=[];s=d[0];p=d[0]
    for x in d[1:]:
        if x<=p+4: p=x
        else: runs.append((s,p)); s=x; p=x
    runs.append((s,p))
    print(f"      grouped into {len(runs)} difference clusters")
    print("      first 8 clusters:")
    for s,e in runs[:8]:
        print(f"        {s:#08x}: built {A['text'][s:e+1][:12].hex(' ')}")
        print(f"        {'':10} orig  {B['text'][s:e+1][:12].hex(' ')}")
dd=[i for i in range(min(A['ds'],B['ds'])) if A['data'][i]!=B['data'][i]]
print(f"\ndata: {len(dd)} differing bytes of {min(A['ds'],B['ds'])}")
