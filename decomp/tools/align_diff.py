#!/usr/bin/env python3
"""Align a built engine's code against the FTL original and classify the differences."""
import struct,difflib,collections,sys
def text(p):
    d=open(p,'rb').read(); m,ts=struct.unpack_from('>HI',d,0); t=d[28:28+ts]
    jt=0
    while jt*6+6<=len(t) and struct.unpack_from('>H',t,jt*6)[0]==0x4ef9: jt+=1
    return t, jt*6, jt
A,ja,na=text(sys.argv[1])
B,jb,nb=text(sys.argv[2])
a=A[ja:]; b=B[jb:]
wa=[struct.unpack_from('>H',a,i)[0] for i in range(0,len(a)-1,2)]
wb=[struct.unpack_from('>H',b,i)[0] for i in range(0,len(b)-1,2)]
print(f"jump table: mine {na} entries, orig {nb}   ({2*(len(wa)-len(wb)):+d} bytes of code difference)")
print(f"code: mine {len(a)}  orig {len(b)}")
ops=difflib.SequenceMatcher(None,wa,wb,autojunk=False).get_opcodes()
sized=[o for o in ops if o[0]!='equal' and (o[2]-o[1])!=(o[4]-o[3])]
same =[o for o in ops if o[0]=='replace' and (o[2]-o[1])==(o[4]-o[3])]
print(f"size-changing blocks {len(sized)} (net {2*sum((o[2]-o[1])-(o[4]-o[3]) for o in sized):+d} B); "
      f"equal-size replaces {len(same)} (displacement noise)")
h=lambda ws:' '.join(f'{x:04x}' for x in ws)
sig=collections.Counter()
for tag,i1,i2,j1,j2 in sized:
    sig[(h(wa[i1:i2][:3]),h(wb[j1:j2][:3]),(i2-i1)-(j2-j1))]+=1
print("\ntop size-changing signatures:")
for (sa,sb,d),n in sig.most_common(20):
    print(f"  x{n:3d}  net {2*d:+3d}B   mine[{sa or '-'}]   orig[{sb or '-'}]")
