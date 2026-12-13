#!/usr/bin/env python3
"""Shift-invariant comparison of built engines against the FTL original."""
import struct,sys
def parts(p):
    d=open(p,'rb').read(); m,ts,ds,bs,ss,r,f,a=struct.unpack_from('>HIIIIIIH',d,0)
    t=d[28:28+ts]
    jt=0
    while jt*6+6<=len(t) and struct.unpack_from('>H',t,jt*6)[0]==0x4ef9: jt+=1
    return dict(text=t,data=d[28+ts:28+ts+ds],ts=ts,ds=ds,bs=bs,jt=jt)
w=lambda t,i: struct.unpack_from('>H',t,i)[0]
L=lambda t,i: struct.unpack_from('>I',t,i)[0]
PATS={
 'cmpi.w #0,d16(a6)': lambda t,i: w(t,i)==0x0c6e and w(t,i+2)==0,
 'tst.w  d16(a6)'   : lambda t,i: w(t,i)==0x4a6e,
 'cmpi.w #0,Dn'     : lambda t,i: 0x0c40<=w(t,i)<=0x0c47 and w(t,i+2)==0,
 'tst.w  Dn'        : lambda t,i: 0x4a40<=w(t,i)<=0x4a47,
 'cmpi.w #0,d16(a4)': lambda t,i: w(t,i)==0x0c6c and w(t,i+2)==0,
 'tst.w  d16(a4)'   : lambda t,i: w(t,i)==0x4a6c,
 'cmpi.l #0,d16(a6)': lambda t,i: w(t,i)==0x0cae and L(t,i+2)==0,
 'tst.l  d16(a6)'   : lambda t,i: w(t,i)==0x4aae,
 'cmpi.l #0,Dn'     : lambda t,i: 0x0c80<=w(t,i)<=0x0c87 and L(t,i+2)==0,
 'tst.l  Dn'        : lambda t,i: 0x4a80<=w(t,i)<=0x4a87,
}
def count(t,f): return sum(1 for i in range(0,len(t)-5,2) if f(t,i))
names=sys.argv[1::2]; paths=sys.argv[2::2]
B=parts(paths[-1])
print(f"{'metric':22}"+''.join(f"{n:>13}" for n in names))
rows={}
for n,p in zip(names,paths): rows[n]=parts(p)
for key,lab in (('ts','text size'),('ds','data size'),('bs','bss size'),('jt','jump table')):
    print(f"  {lab:20}"+''.join(f"{rows[n][key]:>13}" for n in names))
print(f"  {'text delta vs orig':20}"+''.join(f"{rows[n]['ts']-B['ts']:>+13}" for n in names))
print(f"  {'data == orig':20}"+''.join(f"{str(rows[n]['data']==B['data']):>13}" for n in names))
print()
for k,f in PATS.items():
    print(f"  {k:20}"+''.join(f"{count(rows[n]['text'],f):>13}" for n in names))
