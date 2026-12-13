#!/usr/bin/env python3
"""Parse DUNGEON.DAT and render each dungeon level as a PNG map.

Layout (big-endian):
  DUNGEON_HEADER, 44 bytes:
    +0  u16 OrnamentRandomSeed      +2  u16 RawMapDataByteCount
    +4  u8  MapCount (+1 pad)       +6  u16 TextDataWordCount
    +8  u16 InitialPartyLocation    +10 u16 SquareFirstThingCount
    +12 u16 ThingCount[16]
  MAP[MapCount], 16 bytes each, starting at 0x2C:
    +0 u16 RawMapDataByteOffset   +6/+7 u8 OffsetMapX / OffsetMapY
    +8 u16 A : Level:6, Width:5, Height:5     (bitfields are LSB-first)
    +10 u16 B, +12 u16 C, +14 u16 D           (ornament/creature counts, sets, difficulty)
  Raw map data follows; each square is one byte, square type = byte >> 5.
"""
import struct, sys, os
from PIL import Image, ImageDraw

WALL, CORRIDOR, PIT, STAIRS, DOOR, TELEPORTER, FAKEWALL = range(7)
NAMES = {WALL:'wall', CORRIDOR:'corridor', PIT:'pit', STAIRS:'stairs',
         DOOR:'door', TELEPORTER:'teleporter', FAKEWALL:'fake wall'}
COLOR = {WALL:(40,40,46), CORRIDOR:(196,190,176), PIT:(30,26,60),
         STAIRS:(120,150,220), DOOR:(190,120,50), TELEPORTER:(150,60,190),
         FAKEWALL:(96,92,90), 7:(220,60,60)}

def parse(path):
    d = open(path, 'rb').read()
    u = lambda o: struct.unpack_from('>H', d, o)[0]
    hdr = dict(seed=u(0), rawlen=u(2), mapcount=d[4], textwords=u(6),
               party=u(8), sqfirst=u(0x0A),
               things=[u(0x0C+2*i) for i in range(16)])
    base = 0x2C
    maps = []
    for i in range(hdr['mapcount']):
        o = base + 16*i
        A = u(o+8); C = u(o+12); D = u(o+14)
        maps.append(dict(index=i, raw=u(o), offx=d[o+6], offy=d[o+7],
                         level=A & 0x3F, w=((A>>6)&0x1F)+1, h=((A>>11)&0x1F)+1,
                         difficulty=(C>>12)&0xF, floorset=D&0xF, wallset=(D>>4)&0xF))
    # The raw map data is the final section of the file.
    data_base = len(d) - hdr['rawlen']
    for i, m in enumerate(maps):
        nxt = maps[i+1]['raw'] if i+1 < len(maps) else hdr['rawlen']
        m['bytes'] = nxt - m['raw']
        m['extra'] = m['bytes'] - m['w']*m['h']     # per-map ornament / creature lists, stored after the squares
    return d, hdr, maps, data_base

def squares(d, data_base, m):
    """Square bytes, laid out column-major: w columns of h squares."""
    start = data_base + m['raw']                   # columns start here; metadata follows the squares
    grid = [[0]*m['w'] for _ in range(m['h'])]
    for x in range(m['w']):
        for y in range(m['h']):
            grid[y][x] = d[start + x*m['h'] + y]
    return grid

LEGEND_ORDER = [WALL, CORRIDOR, DOOR, STAIRS, PIT, TELEPORTER, FAKEWALL]

def render(d, hdr, maps, data_base, outdir, cell=14):
    """Draw each level with a title bar and a legend of the square types it contains."""
    from PIL import ImageFont
    try:    font = ImageFont.load_default()
    except Exception: font = None
    os.makedirs(outdir, exist_ok=True)
    made = []
    for m in maps:
        g = squares(d, data_base, m)
        present = {g[y][x] >> 5 for y in range(m['h']) for x in range(m['w'])}
        legend = [t for t in LEGEND_ORDER if t in present]
        is_start = (m['level'] == 0)

        GW, GH = m['w']*cell, m['h']*cell
        pad, top, sw = 12, 26, 13
        cols = max(1, (GW + pad) // 150)
        rows = (len(legend) + int(is_start) + cols - 1) // cols
        legh = 10 + rows*18
        W, H = GW + pad*2, top + GH + 8 + legh
        img = Image.new('RGB', (W, H), (24, 24, 28))
        dr = ImageDraw.Draw(img)

        dr.text((pad, 7), f"Dungeon Master  -  Level {m['level']}   "
                          f"{m['w']}x{m['h']}   difficulty {m['difficulty']}",
                fill=(235,235,235), font=font)

        for y in range(m['h']):
            for x in range(m['w']):
                t = g[y][x] >> 5
                dr.rectangle([pad + x*cell, top + y*cell,
                              pad + x*cell + cell - 1, top + y*cell + cell - 1],
                             fill=COLOR.get(t, (220,60,60)))
        if is_start:
            px, py = hdr['party'] & 0x1F, (hdr['party'] >> 5) & 0x1F
            if px < m['w'] and py < m['h']:
                dr.ellipse([pad + px*cell + 2, top + py*cell + 2,
                            pad + px*cell + cell - 3, top + py*cell + cell - 3],
                           outline=(255,255,255), width=2)

        ly = top + GH + 10
        entries = [(COLOR[t], NAMES[t], None) for t in legend]
        if is_start: entries.append(((24,24,28), 'party start', (255,255,255)))
        colw = (W - pad*2) // cols
        for i, (col, label, ring) in enumerate(entries):
            cx = pad + (i % cols)*colw
            cy = ly + (i // cols)*18
            dr.rectangle([cx, cy, cx+sw, cy+sw], fill=col, outline=(90,90,96))
            if ring: dr.ellipse([cx+2, cy+2, cx+sw-2, cy+sw-2], outline=ring, width=2)
            dr.text((cx+sw+6, cy+1), label, fill=(215,215,215), font=font)

        name = f"level_{m['level']:02d}_{m['w']}x{m['h']}.png"
        img.save(os.path.join(outdir, name)); made.append((m, name))
    return made

if __name__ == '__main__':
    d, hdr, maps, base = parse(sys.argv[1])
    made = render(d, hdr, maps, base, sys.argv[2])
    import collections
    print(f"{'lvl':>4}{'size':>9}{'difficulty':>11}   square-type histogram")
    for m, name in made:
        g = squares(d, base, m)
        c = collections.Counter(v>>5 for row in g for v in row)
        s = ' '.join(f"{NAMES.get(k,'?'+str(k))}={v}" for k,v in sorted(c.items()))
        print(f"{m['level']:>4}{m['w']:>5}x{m['h']:<3}{m['difficulty']:>8}     {s}")
