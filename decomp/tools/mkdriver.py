#!/usr/bin/env python3
"""Assemble driver.S + a command table into a TOS .PRG (no relocations)."""
import struct, subprocess, sys, os, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))

def build(cmds, out):
    with tempfile.TemporaryDirectory() as td:
        o=os.path.join(td,'d.o'); e=os.path.join(td,'d.elf'); b=os.path.join(td,'d.bin')
        subprocess.run(['m68k-elf-as','-m68000',os.path.join(HERE,'driver.S'),'-o',o],check=True)
        subprocess.run(['m68k-elf-ld','-Ttext=0','-e','start',o,'-o',e],check=True)
        subprocess.run(['m68k-elf-objcopy','-O','binary',e,b],check=True)
        code=open(b,'rb').read()
    tab=bytearray()
    for prog,args in cmds:
        tab+=b'\x01'+prog.encode('latin1')+b'\x00'
        a=args.encode('latin1')
        assert len(a)<=125, 'command tail too long'
        tab+=bytes([len(a)])+a
    tab+=b'\x00'
    text=code+bytes(tab)
    if len(text)&1: text+=b'\x00'
    prg=struct.pack('>HIIIIIIH',0x601a,len(text),0,0,0,0,0,0)+text+struct.pack('>I',0)
    open(out,'wb').write(prg)
    return len(prg)

if __name__=='__main__':
    n=build([('C:\\MMCC.TTP','HELLO.C')],sys.argv[1] if len(sys.argv)>1 else 'DRIVER.PRG')
    print('wrote',n,'bytes')
