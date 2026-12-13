#!/usr/bin/env python3
"""Decode GRAPHICS.DAT: LZW layer + the RLE 'graphic' command stream -> indexed bitmaps.

Reimplemented from the algorithms in ReDMCSB's LZW.C and EXPAND.C.
Atari ST format: 4 interleaved bitplanes, 16-pixel units of 8 bytes (4 words).
"""
import struct

# ---------------------------------------------------------------- container
def read_dat(path):
    d = open(path, 'rb').read()
    n, = struct.unpack_from('>H', d, 0)
    stored   = list(struct.unpack_from(f'>{n}H', d, 2))
    unpacked = list(struct.unpack_from(f'>{n}H', d, 2 + 2*n))
    base = 2 + 4*n
    items = []; off = base
    for i in range(n):
        items.append(d[off:off+stored[i]]); off += stored[i]
    return items, stored, unpacked

# ---------------------------------------------------------------- LZW
def lzw_decompress(src, out_len):
    """Variable-width LZW, 9..12 bits, LSB-first, code 256 flushes. The reader
    refills by reading `codeBitCount` BYTES at a time (8 codes per buffer)."""
    pos = 0; remaining = len(src)
    buf = b''; bit_index = 0; bit_count = 0
    code_bits = 9; max_code = 511; flushed = False
    next_code = 257
    ABS_MAX = 4096
    prefix = [0]*ABS_MAX
    append = bytearray(ABS_MAX)
    for c in range(256): append[c] = c

    def get_code():
        nonlocal pos, remaining, buf, bit_index, bit_count, code_bits, max_code, flushed
        if flushed or bit_index >= bit_count or next_code > max_code:
            if next_code > max_code:
                code_bits += 1
                max_code = ABS_MAX if code_bits == 12 else (1 << code_bits) - 1
            if flushed:
                code_bits = 9; max_code = 511; flushed = False
            take = code_bits if remaining > code_bits else remaining
            if take <= 0: return -1
            buf = src[pos:pos+take]; pos += take; remaining -= take
            bit_index = 0
            bit_count = (take << 3) - (code_bits - 1)
        i = bit_index; need = code_bits
        p = i >> 3; i &= 7
        val = buf[p] >> i; p += 1
        need -= 8 - i; sh = 8 - i
        if need >= 8:
            val |= buf[p] << sh; p += 1; sh += 8; need -= 8
        if need > 0:
            val |= (buf[p] & ((1 << need) - 1)) << sh
        bit_index += code_bits
        return val & 0xFFFF

    # LZW output passes through an RLE stage: 0x90 is an escape; the next byte N
    # repeats the previous character N-1 more times, or emits a literal 0x90 when N==0.
    out = bytearray()
    rep = False; last = 0
    def emit(c):
        nonlocal rep, last
        if not rep:
            if c == 0x90:
                rep = True
            else:
                last = c; out.append(c)
        else:
            if c:
                out.extend(bytes([last]) * (c - 1))
            else:
                out.append(0x90)
            rep = False

    old = get_code()
    if old < 0: return bytes(out)
    ch = old
    emit(ch & 0xFF)
    stack = bytearray()
    while len(out) < out_len:
        code = get_code()
        if code < 0: break
        if code == 256:
            prefix[:256] = [0]*256
            flushed = True; next_code = 256
            code = get_code()
            if code < 0: break
        new_code = code
        del stack[:]
        if code >= next_code:
            stack.append(ch); code = old
        while code >= 256:
            stack.append(append[code]); code = prefix[code]
        ch = append[code]; stack.append(ch)
        for b in reversed(stack): emit(b)
        if next_code < ABS_MAX:
            prefix[next_code] = old; append[next_code] = ch; next_code += 1
        old = new_code
    return bytes(out[:out_len])

# ---------------------------------------------------------------- expander
UNIT = [tuple(0xFFFF if (c >> p) & 1 else 0 for p in range(4)) for c in range(16)]

def expand(graphic):
    """graphic: word width, word height, then the command stream. Returns (w,h,pixels)."""
    if len(graphic) < 4: return None
    w, h = struct.unpack_from('>HH', graphic, 0)
    if not (0 < w <= 1024 and 0 < h <= 1024): return None
    bw = ((w + 15) >> 1) & 0xFFF8            # bytes per row
    nunits = (bw // 8) * h
    planes = [[0]*4 for _ in range(nunits)]
    u = 0; d0 = 15                            # current unit, next pixel bit index
    p = 4

    def draw_unit(src, count):
        nonlocal u, d0
        while count > 0 and u < nunits:
            n = min(d0 + 1, count)
            mask = ((1 << (d0 + 1)) - 1) & ~((1 << (d0 + 1 - n)) - 1)
            cur = planes[u]
            for pl in range(4):
                cur[pl] |= src[pl] & mask
            count -= n; d0 -= n
            if d0 < 0:
                u += 1; d0 = 15

    def draw_pixel(color):
        nonlocal u, d0
        if u >= nunits: return
        bit = 1 << d0
        cur = planes[u]
        for pl in range(4):
            if (color >> pl) & 1: cur[pl] |= bit
        d0 -= 1
        if d0 < 0:
            u += 1; d0 = 15

    while u < nunits and p < len(graphic):
        b = graphic[p]; p += 1
        if b & 0x80:
            param = b & 0x0F
            if p >= len(graphic): break
            cnt = graphic[p]; p += 1
            if b & 0x40:
                if p >= len(graphic): break
                cnt = (cnt << 8) | graphic[p]; p += 1
            cnt += 1
            if not (b & 0x10):
                draw_unit(UNIT[param], cnt)
            elif b & 0x20:                      # copy from the row above, unit by unit
                su = u - (bw // 8)
                while cnt > 0 and u < nunits:
                    src = planes[su] if 0 <= su < nunits else (0,0,0,0)
                    n = min(d0 + 1, cnt)
                    draw_unit(src, n); cnt -= n; su += 1
                # the copy loop falls through into the single-pixel routine
                draw_pixel(param)
            else:                               # literal pixels, two per byte
                if cnt & 1: draw_pixel(param)
                for _ in range(cnt >> 1):
                    if p >= len(graphic): break
                    v = graphic[p]; p += 1
                    draw_pixel(v >> 4); draw_pixel(v & 0x0F)
        else:
            hi = b >> 4
            if hi == 0: draw_pixel(b & 0x0F)
            else:       draw_unit(UNIT[b & 0x0F], hi + 1)

    # planes -> pixel indices
    px = bytearray(bw * 2 * h)
    upr = bw // 8
    for uu in range(nunits):
        row, col = divmod(uu, upr)
        pl = planes[uu]
        base = row * (upr * 16) + col * 16
        for k in range(16):
            bit = 1 << (15 - k)
            px[base + k] = sum(1 << j for j in range(4) if pl[j] & bit)
    return w, h, bw * 2, px, (u >= nunits)
