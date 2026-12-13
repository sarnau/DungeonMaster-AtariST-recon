#!/usr/bin/env python3
"""Compile a C file with Megamax C in Hatari, extract its functions, diff against DM targets."""
import struct,sys,os,shutil,subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
HD=os.path.abspath(os.path.join(HERE,'..','hd'))
sys.path.insert(0,HERE)
import run_hatari
DM=os.path.abspath(os.path.join(HERE,'..','..','Analysis','DM v1.2 English','files','DM.PRG'))

def dm_text():
    d=open(DM,'rb').read(); m,ts=struct.unpack_from('>HI',d,0); return d[28:28+ts]

def build(csrc, name='T'):
    src=os.path.join(HD,name+'.C')
    open(src,'w').write(csrc)
    for f in (name+'.o',name+'.PRG'):
        p=os.path.join(HD,f)
        if os.path.exists(p): os.remove(p)
    rc,out=run_hatari.run([('C:\\MMCC.TTP',name+'.C'),
                           ('C:\\MMLINK.TTP',f'-o {name}.PRG {name}.o')],timeout=180)
    prg=os.path.join(HD,name+'.PRG')
    if not os.path.exists(prg): return None,out
    d=open(prg,'rb').read(); m,ts=struct.unpack_from('>HI',d,0)
    return d[28:28+ts],out

def funcs(t):
    """yield (start,end,bytes) for each link a6 ... unlk a6/rts block"""
    out=[];i=0
    while i<len(t)-3:
        if struct.unpack_from('>H',t,i)[0]==0x4e56:
            j=i+4
            while j<len(t)-3:
                if struct.unpack_from('>H',t,j)[0]==0x4e5e and struct.unpack_from('>H',t,j+2)[0]==0x4e75:
                    out.append((i,j+4,t[i:j+4])); i=j+4; break
                if struct.unpack_from('>H',t,j)[0]==0x4e56: break
                j+=2
            else: i+=2
            if j>=len(t)-3: i+=2
        else: i+=2
    return out

if __name__=='__main__':
    csrc=open(sys.argv[1]).read()
    targets=[(int(a,16),int(b,16)) for a,b in (x.split('-') for x in sys.argv[2:])]
    t=dm_text()
    tgt={ (s,e): t[s:e] for s,e in targets }
    got,out=build(csrc)
    if got is None:
        print("BUILD FAILED\n",out[-2000:]); sys.exit(1)
    mine=funcs(got)
    print(f"compiled {len(got)} bytes text, {len(mine)} candidate functions\n")
    for (s,e),tb in tgt.items():
        hit=[m for m in mine if m[2]==tb]
        print(f"target {s:#08x}..{e:#08x} ({len(tb)}B): {'*** MATCH ***' if hit else 'no match'}")
        if not hit:
            print("   target:",tb.hex(' '))
            for a,b,mb in mine:
                if abs(len(mb)-len(tb))<=8:
                    print(f"   mine@{a:#06x}:",mb.hex(' '))
