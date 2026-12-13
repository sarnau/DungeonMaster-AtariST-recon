#!/usr/bin/env python3
"""Megamax 1.2 optimization 4:  cmpi #0,<ea>  ->  tst <ea>

Rewrites code chunks inside .O object files.  Safe because every positional value in
the format is symbolic: shortening an instruction needs no branch, relocation or
symbol fixup - only the chunk's length byte changes.

Patterns (immediate must be zero):
    0C6E 0000 dddd -> 4A6E dddd     cmpi.w #0,d16(a6)   -2 bytes
    0C4n 0000      -> 4A4n          cmpi.w #0,Dn        -2
    0C6C 0000 [d]  -> 4A6C [d]      cmpi.w #0,d16(a4)   -2   (d may be a reference)
    0CAE 00000000 d-> 4AAE d        cmpi.l #0,d16(a6)   -4
    0C8n 00000000  -> 4A8n          cmpi.l #0,Dn        -4
"""
import sys, os, glob, collections
sys.setrecursionlimit(400000)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmobj import parse, emit

def rewrite_chunk(a, stats, enable):
    out = bytearray(); i = 0; n = len(a)
    while i < n:
        if i + 4 <= n:
            w  = (a[i] << 8) | a[i+1]
            iw = (a[i+2] << 8) | a[i+3]
            il = ((a[i+2] << 24) | (a[i+3] << 16) | (a[i+4] << 8) | a[i+5]) if i + 6 <= n else None
            # word-sized forms: 2-byte zero immediate
            if iw == 0:
                if w == 0x0C6E and 'a6w' in enable:
                    out += b'\x4a\x6e'; stats['cmpi.w #0,d16(a6)'] += 1; i += 4; continue
                if 0x0C40 <= w <= 0x0C47 and 'dnw' in enable:
                    out += bytes([0x4a, 0x40 | (w & 7)]); stats['cmpi.w #0,Dn'] += 1; i += 4; continue
                if w == 0x0C6C and 'a4w' in enable:
                    out += b'\x4a\x6c'; stats['cmpi.w #0,d16(a4)'] += 1; i += 4; continue
            # long-sized forms: 4-byte zero immediate
            if il == 0:
                if w == 0x0CAE and 'a6l' in enable:
                    out += b'\x4a\xae'; stats['cmpi.l #0,d16(a6)'] += 1; i += 6; continue
                if 0x0C80 <= w <= 0x0C87 and 'dnl' in enable:
                    out += bytes([0x4a, 0x80 | (w & 7)]); stats['cmpi.l #0,Dn'] += 1; i += 6; continue
        out.append(a[i]); i += 1
    return bytes(out)

def process(path, enable, stats):
    d = open(path, 'rb').read()
    recs = parse(d)
    assert emit(recs) == d, 'parser round-trip failed'
    new = []
    for k, a, b in recs:
        if k == 'CODE':
            r = rewrite_chunk(a, stats, enable)
            if len(r) > 0xF6: raise RuntimeError('chunk too long')  # cannot grow, but be safe
            new.append((k, r, b))
        else:
            new.append((k, a, b))
    return emit(new), sum(len(a) for k,a,b in recs if k=='CODE'), sum(len(a) for k,a,b in new if k=='CODE')

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    enable = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else {'a6w','dnw','a4w','a6l','dnl'}
    os.makedirs(dst, exist_ok=True)
    stats = collections.Counter(); before = after = 0
    for p in sorted(glob.glob(os.path.join(src, '*.O'))):
        out, b, a = process(p, enable, stats)
        open(os.path.join(dst, os.path.basename(p)), 'wb').write(out)
        before += b; after += a
    print("rewrites applied:")
    for k, v in stats.most_common(): print(f"   {k:22} {v}")
    print(f"total sites {sum(stats.values())};  code bytes {before} -> {after}  ({after-before:+d})")
