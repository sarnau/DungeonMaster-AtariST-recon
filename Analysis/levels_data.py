# Data behind "the fourteen levels as a designed whole".
import sys, os, struct, collections
sys.path.insert(0, "../decomp/tools")
import dmgfx, dmtext, dmthings as T
from dmgfx import read_dat

SRC = "DM v1.2 English"
GFX = os.path.join(SRC, "files", "GRAPHICS.DAT")
DUN = os.path.join(SRC, "files", "DUNGEON.DAT")
items, st, un = read_dat(GFX)
def raw(i):
    return bytes(dmgfx.lzw_decompress(items[i], un[i])) if st[i] != un[i] else bytes(items[i])
G559 = raw(559)

W = T.Walk(DUN, GFX)
MAPS = W.maps_info()
NL = len(MAPS)
CNAME = {k: T.CREATURE.get(k, "?%d" % k).split(" / ")[0] for k in range(27)}
TTNAME = {0:"door",1:"teleporter",2:"text",3:"sensor",4:"group",5:"weapon",6:"armour",
          7:"scroll",8:"potion",9:"container",10:"junk",14:"projectile",15:"explosion"}
SQNAME = ["wall","corridor","pit","stairs","door","teleporter","fake wall","?7"]

def mapgrid(mi):
    return [[W.d[mi['start'] + x*mi['h'] + y] for y in range(mi['h'])] for x in range(mi['w'])]

# --------------------------------------------------------------- per-level census
LEV = []
for mi in MAPS:
    g = mapgrid(mi)
    sq = collections.Counter(g[x][y] >> 5 for x in range(mi['w']) for y in range(mi['h']))
    LEV.append(dict(index=mi['index'], level=mi['level'], w=mi['w'], h=mi['h'],
                    area=mi['w']*mi['h'], difficulty=mi['difficulty'],
                    allowed=list(W.allowed_creatures(mi)),
                    squares=sq, floor=sum(v for k, v in sq.items() if k != 0),
                    things=collections.Counter(), sensors=collections.Counter(),
                    creatures=0, groups=0, creature_types=collections.Counter(),
                    objects=collections.Counter(), inscriptions=0))

THINGS = []          # (level, x, y, cell, thingtype, index)
for mi, x, y, s, cell, tt, ti in W.things():
    L = LEV[mi['index']]
    L['things'][tt] += 1
    THINGS.append((mi['index'], x, y, cell, tt, ti))
    if tt == 4:
        gr = W.group(ti)
        L['groups'] += 1; L['creatures'] += gr['count']
        L['creature_types'][gr['type']] += gr['count']
    elif tt == 3:
        se = W.sensor(ti)
        onwall = (s >> 5) in (0, 6)
        L['sensors'][("wall" if onwall else "floor", se['type'])] += 1
    elif tt in (5, 6, 7, 8, 9, 10):
        L['objects'][tt] += 1

# ------------------------------------------------------------------ connectivity
# stairs squares, teleporters that change level, pits
STAIRS = collections.Counter()
TELE = []            # (fromLevel, x, y, toLevel, tx, ty, scope)
PITS = collections.Counter()
for mi in MAPS:
    g = mapgrid(mi)
    for x in range(mi['w']):
        for y in range(mi['h']):
            t = g[x][y] >> 5
            if t == 3: STAIRS[mi['index']] += 1
            if t == 2: PITS[mi['index']] += 1
for li, x, y, cell, tt, ti in THINGS:
    if tt == 1:
        tp = T.teleporter(W, ti)
        TELE.append((li, x, y, tp['targetMapIndex'], tp['targetX'], tp['targetY'], tp['scope']))

CROSS = [t for t in TELE if t[3] != t[0]]          # teleporters that change level

# ------------------------------------------------------- first appearance curves
def first_appearance_creatures():
    seen = {}
    for L in LEV:
        for k in sorted(L['creature_types']):
            seen.setdefault(k, L['level'])
    return seen

def creature_placement():
    """level -> {creature type: count of creatures}"""
    return {L['level']: dict(L['creature_types']) for L in LEV}

FIRST_CREATURE = first_appearance_creatures()

# object names, for first appearance of items
import re
OBJNAMES = None
def objtype(tt, ti):
    off = W.thingOff[tt] + dmtext.BYTECOUNT[tt]*ti
    v = struct.unpack_from('>H', W.d, off + 2)[0]
    return v & 0x7F

def object_census():
    """(thingtype, subtype) -> [levels]"""
    out = collections.defaultdict(list)
    for li, x, y, cell, tt, ti in THINGS:
        if tt in (5, 6, 7, 8, 10):
            out[(tt, objtype(tt, ti))].append(LEV[li]['level'])
    return out

OBJ = object_census()

# --------------------------------------------------------------- text on the walls
def texts_per_level():
    out = collections.Counter()
    for li, x, y, cell, tt, ti in THINGS:
        if tt == 2:
            out[LEV[li]['level']] += 1
    return out
TEXTS = texts_per_level()

TOTALS = dict(
    area=sum(L['area'] for L in LEV),
    floor=sum(L['floor'] for L in LEV),
    things=sum(sum(L['things'].values()) for L in LEV),
    groups=sum(L['groups'] for L in LEV),
    creatures=sum(L['creatures'] for L in LEV),
    sensors=sum(sum(L['sensors'].values()) for L in LEV),
    objects=sum(sum(L['objects'].values()) for L in LEV),
)

if __name__ == "__main__":
    print("%-4s %5s %5s %5s %6s %6s %6s %6s %6s"%("lvl","area","floor","diff","groups","creat","sensor","object","text"))
    for L in LEV:
        print("%-4d %5d %5d %5d %6d %6d %6d %6d %6d"%(L['level'],L['area'],L['floor'],L['difficulty'],
              L['groups'],L['creatures'],sum(L['sensors'].values()),sum(L['objects'].values()),TEXTS[L['level']]))
    print(TOTALS)
    print("cross-level teleporters:", len(CROSS))
    for t in CROSS: print("   L%d (%d,%d) -> L%d (%d,%d) scope %d"%(LEV[t[0]]['level'],t[1],t[2],LEV[t[3]]['level'],t[4],t[5],t[6]))
    print("stairs squares:", {LEV[k]['level']: v for k, v in sorted(STAIRS.items())})
    print("pit squares:", {LEV[k]['level']: v for k, v in sorted(PITS.items())})
    print("first appearance:", {CNAME[k]: v for k, v in sorted(FIRST_CREATURE.items(), key=lambda kv: kv[1])})

# ------------------------------------------------------------------ the stack
OFFSET = {mi['index']: (W.maps[mi['index']][6], W.maps[mi['index']][7]) for mi in MAPS}
GX0 = min(OFFSET[m['index']][0] for m in MAPS)
GY0 = min(OFFSET[m['index']][1] for m in MAPS)
GX1 = max(OFFSET[m['index']][0] + m['w'] for m in MAPS)
GY1 = max(OFFSET[m['index']][1] + m['h'] for m in MAPS)

def stairs(mi):
    """[(x, y, isUp)] on one map"""
    g = mapgrid(mi); out = []
    for x in range(mi['w']):
        for y in range(mi['h']):
            if (g[x][y] >> 5) == 3:
                out.append((x, y, bool(g[x][y] & 0x04)))
    return out

def pits(mi):
    g = mapgrid(mi)
    return [(x, y, bool(g[x][y] & 0x08), bool(g[x][y] & 0x01))
            for x in range(mi['w']) for y in range(mi['h']) if (g[x][y] >> 5) == 2]

def stair_pairs():
    """down-stairs on level i matched to up-stairs on level i+1, in global coordinates"""
    D = collections.defaultdict(set); U = collections.defaultdict(set)
    for mi in MAPS:
        ox, oy = OFFSET[mi['index']]
        for x, y, up in stairs(mi):
            (U if up else D)[mi['index']].add((x+ox, y+oy))
    out = []
    for i in range(len(MAPS)-1):
        for p in sorted(D[i]):
            out.append((i, p, p in U[i+1]))
    return out

def pit_landings():
    """every real (non-imaginary) pit, and whether the square below is floor"""
    out = []
    for mi in MAPS:
        nxt = [m for m in MAPS if m['index'] == mi['index']+1]
        if not nxt: continue
        n = nxt[0]; ng = mapgrid(n)
        ox, oy = OFFSET[mi['index']]; nx, ny = OFFSET[n['index']]
        for x, y, isopen, imaginary in pits(mi):
            if imaginary: continue
            lx, ly = x+ox-nx, y+oy-ny
            ok = 0 <= lx < n['w'] and 0 <= ly < n['h'] and (ng[lx][ly] >> 5) != 0
            out.append((mi['index'], x, y, n['index'], lx, ly, ok))
    return out

# ------------------------------------------------------------------- new things
BASE = {5:23, 6:69, 7:0, 8:2, 10:127, 9:1}
def _names():
    import junk_data          # noqa - only for its globals when exec'd by a renderer
NEW_CREATURES = {}
for L in LEV:
    NEW_CREATURES[L['level']] = sorted(k for k in L['creature_types']
                                       if FIRST_CREATURE.get(k) == L['level'])
