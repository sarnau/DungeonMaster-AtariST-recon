#!/usr/bin/env python3
"""Unpack Dungeon Master's START.PAK into a runnable GEMDOS .PRG.

Format (reverse-engineered from the depacker in START.PRG, text offset 0x260):
    0x00  u32  number of 16-bit words in the decompressed output
    0x04  28   the GEMDOS PRG header of the packed program
    0x20  3840 dictionary: 1920 big-endian 16-bit words
    0xF20 ...  nibble-coded stream

Stream (nibbles are taken MSB-first from big-endian 16-bit words):
    n = 1 nibble
      n < 8            -> read 1 more nibble; emit dict[(n<<4)|n2]        (index 0..127)
      8 <= n <= 14     -> read 2 more nibbles; emit dict[value - 1920]    (index 128..1919)
      n == 15          -> read 4 nibbles; emit them as a literal word
Output is text + data + relocation table; prepend the header from 0x04.
"""
import struct, sys

def unpack(d):
    nwords, = struct.unpack_from('>I', d, 0)
    hdr = d[4:32]
    dic, src = d[32:32+3840], d[32+3840:] + b'\0' * 64
    sp = acc = buf = nib = 0
    out = bytearray()
    def rd(k, clear):
        nonlocal acc, buf, nib, sp
        if clear: acc = 0
        for _ in range(k):
            if nib == 0:
                buf = struct.unpack_from('>H', src, sp)[0]; sp += 2; nib = 4
            acc = ((acc << 4) | ((buf >> 12) & 0xF)) & 0xFFFF
            buf = (buf << 4) & 0xFFFF; nib -= 1
        return acc
    for _ in range(nwords):
        v = rd(1, True)
        if v < 8:      out += dic[rd(1, False) * 2:][:2]
        elif v != 15:  i = rd(2, False) - 1920; out += dic[i*2:i*2+2]
        else:          out += struct.pack('>H', rd(4, True))
    return hdr + bytes(out)

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    prg = unpack(open(src, 'rb').read())
    open(dst, 'wb').write(prg)
    m, ts, ds, bs, ss = struct.unpack_from('>HIIIII', prg, 0)[:5]
    print(f"{dst}: {len(prg)} bytes  magic={m:#06x} text={ts} data={ds} bss={bs} sym={ss}")
