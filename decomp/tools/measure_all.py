#!/usr/bin/env python3
"""Shift-invariant comparison of built engines vs the FTL original, all four optimizations."""
import struct,sys
def parts(p):
    d=open(p,'rb').read(); m,ts,ds,bs,ss,r,f,a=struct.unpack_from('>HIIIIIIH',d,0)
    t=d[28:28+ts]; jt=0
    while jt*6+6<=len(t) and struct.unpack_from('>H',t,jt*6)[0]==0x4ef9: jt+=1
    return dict(text=t,data=d[28+ts:28+ts+ds],ts=ts,ds=ds,bs=bs,jt=jt)
w=lambda t,i: struct.unpack_from('>H',t,i)[0]
L=lambda t,i: struct.unpack_from('>I',t,i)[0]
def pairs3f(t):
    n=0;i=0
    while i<len(t)-7:
        if w(t,i)==0x3f3c and w(t,i+4)==0x3f3c: n+=1;i+=8
        else: i+=2
    return n
PATS=[
 ('4','cmpi.w #0,d16(a6)', lambda t,i: w(t,i)==0x0c6e and w(t,i+2)==0),
 ('4','tst.w  d16(a6)',    lambda t,i: w(t,i)==0x4a6e),
 ('4','cmpi.w #0,Dn',      lambda t,i: 0x0c40<=w(t,i)<=0x0c47 and w(t,i+2)==0),
 ('4','cmpi.w #0,d16(a4)', lambda t,i: w(t,i)==0x0c6c and w(t,i+2)==0),
 ('4','cmpi.l #0,Dn',      lambda t,i: 0x0c80<=w(t,i)<=0x0c87 and L(t,i+2)==0),
 ('4','tst.l  Dn',         lambda t,i: 0x4a80<=w(t,i)<=0x4a87),
 ('1','and.w #255,Dn',     lambda t,i: (w(t,i)&0xF1FF)==0xC07C and w(t,i+2)==0x00ff),
 ('1','clr.w Dn',          lambda t,i: 0x4240<=w(t,i)<=0x4247),
 ('1','clr.w Dn + move.b', lambda t,i: 0x4240<=w(t,i)<=0x4247 and (w(t,i+2)>>12)==1),
 ('3','move.w #imm,-(sp)', lambda t,i: w(t,i)==0x3f3c),
 ('3','move.l #imm,-(sp)', lambda t,i: w(t,i)==0x2f3c),
]
names=sys.argv[1::2]; paths=sys.argv[2::2]
rows={n:parts(p) for n,p in zip(names,paths)}
B=rows[names[-1]]
print(f"{'metric':26}"+''.join(f"{n:>12}" for n in names))
for k,lab in (('ts','text size'),('ds','data size'),('jt','jump table entries')):
    print(f"  {lab:24}"+''.join(f"{rows[n][k]:>12}" for n in names))
print(f"  {'text delta vs orig':24}"+''.join(f"{rows[n]['ts']-B['ts']:>+12}" for n in names))
print(f"  {'data == orig':24}"+''.join(f"{str(rows[n]['data']==B['data']):>12}" for n in names))
print()
for opt,lab,f in PATS:
    c=[sum(1 for i in range(0,len(rows[n]['text'])-7,2) if f(rows[n]['text'],i)) for n in names]
    print(f"  [{opt}] {lab:20}"+''.join(f"{v:>12}" for v in c))
c=[pairs3f(rows[n]['text']) for n in names]
print(f"  [3] {'3F3C adjacent pairs':20}"+''.join(f"{v:>12}" for v in c))
