#!/usr/bin/env python3
"""Parser for the Megamax C .O object format.

Tagged byte stream.  Record kinds:
  1A BC              magic
  F7                 end of file
  01..F6 <n bytes>   code chunk (leading byte is the length)
  F8/F9/FA name\n    segment switch (bss / code / data)
  FE name\n          define a global symbol
  FF name\n          define a local label
  FB name\n <op>     PC-relative reference to a global   (2-byte operand)
  FD name\n <op>     A4-relative reference to a global   (2-byte operand)
  FC name\n <op>     reference to a local label          (1- or 2-byte operand)

FC is the only ambiguous case: a short branch patches one byte, a word-sized
displacement two.  The width is resolved by a constrained parse - the stream must
terminate exactly at EOF - with memoised backtracking.
"""
import sys, os, collections

MAGIC = b'\x1a\xbc'
SEGT  = {0xF8, 0xF9, 0xFA}
DEF   = {0xFE, 0xFF}
REF2  = {0xFB, 0xFD, 0xF6}
REFV  = {0xFC}
NAMED = SEGT | DEF | REF2 | REFV

class ParseError(Exception): pass

def parse(d):
    if d[:2] != MAGIC: raise ParseError('bad magic')
    n = len(d)
    dead = set()
    out = []

    def walk(i):
        if i in dead: return False
        if i >= n: return False
        t = d[i]
        if t == 0xF7:
            out.append(('EOF', b'', b'')); 
            if i + 1 == n: return True
            out.pop(); dead.add(i); return False
        if t in NAMED:
            e = d.find(b'\x0a', i + 1)
            if e < 0 or e - i - 1 > 40:
                dead.add(i); return False
            name = d[i+1:e]
            if not all(32 <= c < 127 for c in name):
                dead.add(i); return False
            nm = name.decode('latin1')
            widths = (0,) if t in (SEGT | DEF) else ((2,) if t in REF2 else (1, 2))
            for w in widths:
                if e + 1 + w > n: continue
                op = d[e+1:e+1+w]
                out.append((f'{t:02X}', nm, op))
                if walk(e + 1 + w): return True
                out.pop()
            dead.add(i); return False
        if t <= 0xF6:
            if i + 1 + t > n:
                dead.add(i); return False
            out.append(('CODE', d[i+1:i+1+t], b''))
            if walk(i + 1 + t): return True
            out.pop(); dead.add(i); return False
        dead.add(i); return False

    out.append(('MAGIC', d[:2], b''))
    if not walk(2): raise ParseError('no consistent parse')
    return out

def emit(recs):
    o = bytearray()
    for k, a, b in recs:
        if   k == 'MAGIC': o += a
        elif k == 'EOF':   o += b'\xf7'
        elif k == 'CODE':  o += bytes([len(a)]) + a
        else:              o += bytes([int(k, 16)]) + a.encode('latin1') + b'\x0a' + b
    return bytes(o)

if __name__ == '__main__':
    sys.setrecursionlimit(200000)
    ok = 0; fails = []; tags = collections.Counter(); fcw = collections.Counter()
    files = sys.argv[1:]
    for p in files:
        d = open(p, 'rb').read()
        try:
            r = parse(d)
            assert emit(r) == d, 'round-trip mismatch'
        except (ParseError, AssertionError, RecursionError) as ex:
            fails.append((os.path.basename(p), str(ex)[:60])); continue
        ok += 1
        for k, a, b in r:
            tags[k] += 1
            if k == 'FC': fcw[len(b)] += 1
    print(f"round-trip: {ok}/{len(files)} object files reproduced byte-exactly")
    for nm, why in fails[:8]: print(f"   FAIL {nm:14} {why}")
    if ok:
        print("record counts:", dict(tags.most_common()))
        print("FC operand widths:", dict(fcw))
