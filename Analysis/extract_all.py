import os, struct, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stx_parser import parse

def build_st(path):
    hdr, tracks, d, end = parse(path)
    # collect sectors keyed by (track, side, sec)
    sec = {}
    info = []
    for t in tracks:
        n_ok = 0
        for s in t.sectors:
            if s.data is None: continue
            tr, hd, sc, sz = s.id
            if sz != 2 or not (1 <= sc <= 11): continue
            key = (t.track, t.side, sc)
            if key not in sec:
                sec[key] = s.data
                n_ok += 1
        info.append((t.track, t.side, len(t.sectors), n_ok, t.flags, t.fuzzysize))
    # geometry from boot sector
    boot = sec.get((0,0,1))
    spt  = struct.unpack_from('<H', boot, 0x18)[0]
    nsid = struct.unpack_from('<H', boot, 0x1a)[0]
    tot  = struct.unpack_from('<H', boot, 0x13)[0]
    ntr  = tot // (spt*nsid)
    img = bytearray()
    missing = []
    for tr in range(ntr):
        for hd in range(nsid):
            for sc in range(1, spt+1):
                dd = sec.get((tr,hd,sc))
                if dd is None:
                    missing.append((tr,hd,sc)); dd = b'\0'*512
                img += dd
    return bytes(img), hdr, info, missing, (spt,nsid,ntr,tot)

# ---- FAT12 ----
def fat12(img):
    bps  = struct.unpack_from('<H', img, 0x0b)[0]
    spc  = img[0x0d]
    res  = struct.unpack_from('<H', img, 0x0e)[0]
    nfat = img[0x10]
    ndir = struct.unpack_from('<H', img, 0x11)[0]
    spf  = struct.unpack_from('<H', img, 0x16)[0]
    fat_off = res*bps
    dir_off = (res + nfat*spf)*bps
    dat_off = dir_off + ndir*32
    fat = img[fat_off:fat_off+spf*bps]
    def nxt(c):
        b = c + c//2
        v = fat[b] | (fat[b+1]<<8)
        return (v>>4) if (c & 1) else (v & 0xFFF)
    out = []
    for i in range(ndir):
        e = img[dir_off+i*32: dir_off+i*32+32]
        if e[0] in (0x00,): break
        if e[0] == 0xE5: continue
        attr = e[0x0b]
        if attr & 0x08: continue
        name = e[0:8].decode('latin-1').rstrip()
        ext  = e[8:11].decode('latin-1').rstrip()
        fn = name + ('.'+ext if ext else '')
        start = struct.unpack_from('<H', e, 0x1a)[0]
        size  = struct.unpack_from('<I', e, 0x1c)[0]
        tim   = struct.unpack_from('<H', e, 0x16)[0]
        dat   = struct.unpack_from('<H', e, 0x18)[0]
        stamp = "%04d-%02d-%02d %02d:%02d:%02d" % (1980+(dat>>9), (dat>>5)&15, dat&31,
                                                   tim>>11, (tim>>5)&63, (tim&31)*2)
        blob = b''
        c = start
        while 2 <= c < 0xFF0 and len(blob) < size + bps*spc:
            o = dat_off + (c-2)*spc*bps
            blob += img[o:o+spc*bps]
            c = nxt(c)
        out.append((fn, size, stamp, blob[:size], start, attr))
    return out

SRC = "../Floppy Disks STX"
JOBS = [
 ("DM v1.0 English 1987-12-08", "Dungeon Master for Atari ST v1.0 (English) 1987-12-08.stx"),
 ("DM v1.0 English 1987-12-11", "Dungeon Master for Atari ST v1.0 (English) 1987-12-11.stx"),
 ("DM v1.1 English",            "Dungeon Master for Atari ST v1.1 (English).stx"),
 ("DM v1.2 English",            "Dungeon Master for Atari ST v1.2 (English).stx"),
 ("DM v1.2 German",             "Dungeon Master for Atari ST v1.2 (German).stx"),
 ("DM v1.3 French",             "Dungeon Master for Atari ST v1.3 (French).stx"),
]
for folder, fn in JOBS:
    p = os.path.join(SRC, fn)
    img, hdr, info, missing, geo = build_st(p)
    os.makedirs(os.path.join(folder, "files"), exist_ok=True)
    open(os.path.join(folder, "disk.st"), 'wb').write(img)
    files = fat12(img)
    print("=== %s" % folder)
    print("   stx ver=%d tool=0x%04x rev=%d tracks=%d  geom spt=%d sides=%d trk=%d tot=%d  missing=%d" %
          (hdr['version'], hdr['tool'], hdr['revision'], hdr['ntracks'], geo[0],geo[1],geo[2],geo[3], len(missing)))
    for f in files:
        open(os.path.join(folder, "files", f[0]), 'wb').write(f[3])
        print("   %-14s %7d  %s  md5=%s" % (f[0], f[1], f[2], hashlib.md5(f[3]).hexdigest()))
