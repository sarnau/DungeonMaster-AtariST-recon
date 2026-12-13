#!/usr/bin/env python3
"""DUNGEON.DAT thing/text layout + the 5-bit text codec (from DUNGEON.C F168)."""
import struct, sys

THING_NAMES = ['Door','Teleporter','Text','Sensor','Group','Weapon','Armour','Scroll',
               'Potion','Container','Junk','?11','?12','?13','Projectile','Explosion']
# G235_auc_Graphic559_ThingDataByteCount, graphic 559 offset 3054
BYTECOUNT = [4,6,4,8,16,4,4,4,4,8,4,0,0,0,8,4]

def load_g559(gfx):
    import dmgfx
    items, stored, unp = dmgfx.read_dat(gfx)
    g = dmgfx.lzw_decompress(items[559], unp[559]) if stored[559] != unp[559] else items[559]
    return bytes(g)

def esc_tables(g):
    def strs(base, n, w):
        return [g[base+i*w:base+(i+1)*w].split(b'\0')[0].decode('latin-1') for i in range(n)]
    G257 = strs(4,   32, 8)   # inscription escape-30 replacements
    G256 = strs(260, 32, 2)   # escape-29 replacement characters
    G255 = strs(324, 32, 8)   # message/scroll escape-30 replacements
    return G255, G256, G257

class Dungeon:
    def __init__(self, path, gfx):
        d = self.d = open(path,'rb').read()
        (self.seed, self.rawMapBytes, mc, self.textWords, self.partyLoc,
         self.sqFirstCount) = struct.unpack_from('>HHBxHHH', d, 0)
        self.mapCount = mc
        self.thingCount = list(struct.unpack_from('>16H', d, 12))
        o = 44
        self.maps = [d[o+16*i:o+16*(i+1)] for i in range(mc)]; o += 16*mc
        cols = sum(((struct.unpack_from(">H", m, 8)[0] >> 6) & 0x1F) + 1 for m in self.maps)
        self.colCumOff = o; o += 2*cols
        self.sqFirstOff = o; o += 2*self.sqFirstCount
        self.textOff = o; o += 2*self.textWords
        self.thingOff = {}
        for t in range(16):
            self.thingOff[t] = o
            o += self.thingCount[t]*BYTECOUNT[t]
        self.rawMapOff = o
        assert o + self.rawMapBytes == len(d), (o, self.rawMapBytes, len(d))
        g = load_g559(gfx)
        self.G255, self.G256, self.G257 = esc_tables(g)

    def texts(self):
        base = self.thingOff[2]
        out = []
        for i in range(self.thingCount[2]):
            nxt, bits = struct.unpack_from('>HH', self.d, base+4*i)
            out.append((i, nxt, bits & 1, bits >> 3))
        return out

    def decode(self, wordOffset, ttype='scroll'):
        # ttype: 'inscription'(0) 'message'(1) 'scroll'(2)
        sep = {'message':' ', 'inscription':'\x80'}.get(ttype, '\n')
        p = self.textOff + 2*wordOffset
        s = []; cc = 0; esc = 0; codes = 0
        while p+1 < self.textOff + 2*self.textWords:
            if cc == 0:
                codes = struct.unpack_from('>H', self.d, p)[0]; p += 2
                code = (codes >> 10) & 0x1F
            elif cc == 1: code = (codes >> 5) & 0x1F
            else:         code = codes & 0x1F
            cc = (cc+1) % 3
            if esc:
                if esc == 30:
                    s.append(self.G257[code] if ttype=='inscription' else self.G255[code])
                else:
                    s.append(self.G256[code])
                esc = 0
            elif code < 28:
                if ttype == 'inscription': s.append(chr(code))
                elif code == 26: s.append(' ')
                elif code == 27: s.append('.')
                else: s.append(chr(code + ord('A')))
            elif code == 28: s.append(sep)
            elif code <= 30: esc = code
            else: break
        return ''.join(s)

if __name__ == '__main__':
    base = '/Users/sarnau/Downloads/Dungeon Master/Analysis/DM v1.2 English/files/'
    dg = Dungeon(base+'DUNGEON.DAT', base+'GRAPHICS.DAT')
    print('maps=%d texts=%d textWords=%d' % (dg.mapCount, dg.thingCount[2], dg.textWords))
    print('thing offsets:', {THING_NAMES[t]: (dg.thingOff[t], dg.thingCount[t])
                             for t in range(16) if dg.thingCount[t]})
    print('escape29 chars:', dg.G256)
    print('escape30 msg/scroll:', [x for x in dg.G255 if x])
