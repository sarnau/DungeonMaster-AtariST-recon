#!/usr/bin/env python3
"""Megamax 1.2 optimizations applied as a post-pass over Megamax 1.1 .O object files.

  4  cmpi #0,<ea>            -> tst <ea>
  1  move.b <ea>,Dn ; and.w #255,Dn -> clr.w Dn ; move.b <ea>,Dn
  3  move.w #a,-(sp) ; move.w #b,-(sp) -> move.l #(b<<16|a),-(sp)
  2  <bra> ; <redundant short bra>     -> drop the second

Safe because every positional value in the format is symbolic: shortening code needs no
branch, relocation or symbol fixups, only the chunk length bytes.
"""
import sys, os, glob, collections
sys.setrecursionlimit(400000)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmobj import parse, emit

U16 = lambda b, i: (b[i] << 8) | b[i+1]

# ---------------------------------------------------------------- opt 4
# CMPI.W #0,<ea>  = 0C40|ea + 0000      -> TST.W <ea> = 4A40|ea
# CMPI.L #0,<ea>  = 0C80|ea + 00000000  -> TST.L <ea> = 4A80|ea
# CMP.W  #0,Dn    = B07C|Dn<<9 + 0000   -> TST.W Dn   = 4A40|Dn
# CMP.L  #0,Dn    = B0BC|Dn<<9 + 0000.. -> TST.L Dn   = 4A80|Dn
def _ea_ok(ea):
    mode, reg = (ea >> 3) & 7, ea & 7
    if mode == 1: return False                 # An direct: invalid for CMPI/TST
    if mode == 7 and reg > 1: return False      # immediate / PC-relative: not a destination
    return True

def op4(a, st):
    out = bytearray(); i = 0; n = len(a)
    while i < n:
        if i + 4 <= n:
            w  = U16(a, i)
            iw = U16(a, i+2)
            il = ((iw << 16) | U16(a, i+4)) if i + 6 <= n else None
            ea = w & 0x3F
            # CMPI.W #0,<ea>
            if (w & 0xFFC0) == 0x0C40 and iw == 0 and _ea_ok(ea):
                out += bytes([0x4A, 0x40 | ea]); st['4 cmpi.w #0,<ea>'] += 1; i += 4; continue
            # CMPI.L #0,<ea>
            if (w & 0xFFC0) == 0x0C80 and il == 0 and _ea_ok(ea):
                out += bytes([0x4A, 0x80 | ea]); st['4 cmpi.l #0,<ea>'] += 1; i += 6; continue
            # CMP.W #0,Dn  (immediate addressing form)
            if (w & 0xF1FF) == 0xB07C and iw == 0:
                out += bytes([0x4A, 0x40 | ((w >> 9) & 7)]); st['4 cmp.w #0,Dn'] += 1; i += 4; continue
            # CMP.L #0,Dn
            if (w & 0xF1FF) == 0xB0BC and il == 0:
                out += bytes([0x4A, 0x80 | ((w >> 9) & 7)]); st['4 cmp.l #0,Dn'] += 1; i += 6; continue
        out.append(a[i]); i += 1
    return bytes(out)

# ---------------------------------------------------------------- opt 3
def op3(a, st):
    out = bytearray(); i = 0; n = len(a)
    while i < n:
        if i + 8 <= n and U16(a, i) == 0x3F3C and U16(a, i+4) == 0x3F3C:
            lo, hi = U16(a, i+2), U16(a, i+6)      # pushed first = low word
            out += b'\x2f\x3c' + bytes([hi >> 8, hi & 255, lo >> 8, lo & 255])
            st['3 paired word immediates'] += 1; i += 8; continue
        out.append(a[i]); i += 1
    return bytes(out)

# ---------------------------------------------------------------- opt 1
MOVEB_SHORT = {0b000, 0b010, 0b011, 0b100}   # Dn, (An), (An)+, -(An)  -> 2-byte insn
MOVEB_LONG  = {0b101, 0b110}                 # d16(An), d8(An,Xn)      -> 4-byte insn
def moveb_reg(w):
    """if w encodes MOVE.B <ea>,Dn return (dstreg, total_len) else None"""
    if (w & 0xF000) != 0x1000: return None
    if ((w >> 6) & 7) != 0: return None      # destination must be Dn (mode 000)
    dst  = (w >> 9) & 7
    mode = (w >> 3) & 7
    if mode in MOVEB_SHORT: return dst, 2
    if mode in MOVEB_LONG:  return dst, 4
    return None

def op1(a, st):
    out = bytearray(); i = 0; n = len(a)
    while i < n:
        w = U16(a, i) if i + 2 <= n else None
        # and.w #255,Dn  ==  C07C|reg<<9 followed by 00FF
        if w is not None and i + 4 <= n and (w & 0xF1FF) == 0xC07C and U16(a, i+2) == 0x00FF:
            dn = (w >> 9) & 7
            for ln in (4, 2):                     # try 4-byte then 2-byte move.b
                if len(out) >= ln:
                    m = moveb_reg(U16(out, len(out)-ln))
                    if m and m[0] == dn and m[1] == ln:
                        mv = bytes(out[len(out)-ln:])
                        del out[len(out)-ln:]
                        out += bytes([0x42, 0x40 | dn]) + mv   # clr.w Dn ; move.b
                        st['1 uchar cast'] += 1
                        i += 4
                        break
            else:
                out.append(a[i]); i += 1
                continue
            continue
        out.append(a[i]); i += 1
    return bytes(out)

# ---------------------------------------------------------------- driver
def process(path, enable, st):
    d = open(path, 'rb').read()
    recs = parse(d)
    assert emit(recs) == d, 'round-trip failed'
    new = []
    for k, a, b in recs:
        if k == 'CODE':
            r = a
            if '4' in enable: r = op4(r, st)
            if '1' in enable: r = op1(r, st)
            if '3' in enable: r = op3(r, st)
            new.append((k, r, b))
        else:
            new.append((k, a, b))
    # opt 2: drop the redundant second bra the 1.1 compiler emits in a switch.
    # A branch emission is an FC record whose literal byte is a Bcc opcode (short form),
    # or 0x00 directly after a code chunk ending in a long-branch opcode word.
    if '2' in enable:
        res = []; prev_uncond = False; tail = b''
        for k, a, b in new:
            if k == 'CODE':
                if len(a):
                    prev_uncond = False; tail = a
                res.append((k, a, b)); continue
            if k == 'FC':
                short_bra = (b == b'\x60')
                long_bra  = (b == b'\x00' and len(tail) >= 2
                             and tail[-2] == 0x60 and tail[-1] == 0x00)
                if prev_uncond and short_bra:
                    st['2 redundant bra'] += 1
                    prev_uncond = True
                    continue                      # drop the whole record
                prev_uncond = short_bra or long_bra
                res.append((k, a, b)); continue
            prev_uncond = False
            res.append((k, a, b))
        new = res
    return emit(new), sum(len(a) for k,a,b in recs if k=='CODE'), sum(len(a) for k,a,b in new if k=='CODE')

if __name__ == '__main__':
    src, dst, enable = sys.argv[1], sys.argv[2], set(sys.argv[3]) if len(sys.argv) > 3 else set('4132')
    os.makedirs(dst, exist_ok=True)
    st = collections.Counter(); before = after = 0
    for p in sorted(glob.glob(os.path.join(src, '*.O'))):
        out, b, a = process(p, enable, st)
        open(os.path.join(dst, os.path.basename(p)), 'wb').write(out)
        before += b; after += a
    print(f"optimizations enabled: {sorted(enable)}")
    for k, v in sorted(st.items()): print(f"   {k:26} {v}")
    print(f"code bytes {before} -> {after} ({after-before:+d})")
