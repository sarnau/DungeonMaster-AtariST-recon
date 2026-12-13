#!/usr/bin/env python3
"""Split a Megamax-model PRG into functions using jump table + PC-relative call targets."""
import struct,sys,os
def load(p):
    d=open(p,'rb').read(); m,ts,ds,bs,ss,r,f,a=struct.unpack_from('>HIIIIIIH',d,0)
    return d[28:28+ts], d[28+ts:28+ts+ds], bs
def functions(t):
    jt=0
    while jt*6+6<=len(t) and struct.unpack_from('>H',t,jt*6)[0]==0x4ef9: jt+=1
    starts=set()
    for e in range(jt): starts.add(struct.unpack_from('>I',t,e*6+2)[0])
    for i in range(0,len(t)-3,2):
        w=struct.unpack_from('>H',t,i)[0]
        if w in (0x4eba,0x4efa):                     # jsr/jmp pc@(d16)
            starts.add(i+2+struct.unpack_from('>h',t,i+2)[0])
        elif w==0x4e56:                              # link a6 -> function head
            starts.add(i)
    starts={s for s in starts if 0<=s<len(t)}
    ss=sorted(starts)
    out=[]
    for i,s in enumerate(ss):
        e=ss[i+1] if i+1<len(ss) else len(t)
        out.append((s,e))
    return jt,out
if __name__=='__main__':
    t,dseg,bss=load(sys.argv[1])
    jt,fns=functions(t)
    print(f"text={len(t)} data={len(dseg)} bss={bss} jump-table={jt} candidate functions={len(fns)}")
    # size histogram
    import collections
    sizes=[e-s for s,e in fns]
    print(f"sizes: min={min(sizes)} max={max(sizes)} median={sorted(sizes)[len(sizes)//2]}")
    small=[(s,e) for s,e in fns if 8<=e-s<=40]
    print(f"functions 8..40 bytes: {len(small)}")
    for s,e in small[:15]:
        print(f"   {s:#08x}..{e:#08x} ({e-s:3d}B) {t[s:e][:24].hex(' ')}")
