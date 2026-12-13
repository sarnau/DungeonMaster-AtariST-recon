# Data behind "creature groups and line of sight".
# Sources: GROUP1.C, GROUP2.C, DUNGEON.C (ReDMCSB), graphic 559, DUNGEON.DAT.
import sys, os, struct
sys.path.insert(0, "../decomp/tools")
import dmgfx, dmthings
from dmgfx import read_dat

SRC = "DM v1.2 English"
GFX = os.path.join(SRC, "files", "GRAPHICS.DAT")
DUN = os.path.join(SRC, "files", "DUNGEON.DAT")
items, st, un = read_dat(GFX)
def raw(i):
    return bytes(dmgfx.lzw_decompress(items[i], un[i])) if st[i] != un[i] else bytes(items[i])
G559 = raw(559)

# ---------------------------------------------------------------- creature info
CI = [dmthings.creature_info(G559, k) for k in range(27)]
NAME = [dmthings.CREATURE.get(k, "?%d" % k) for k in range(27)]
SHORT = [n.split(" / ")[0] for n in NAME]

# G258_auc_Graphic559_GroupDirections[4] lives at offset 0 of graphic 559
G258_GroupDirections = list(G559[0:4])

# step tables (graphic 559)
StepEast  = [struct.unpack_from('>h', G559, 3078 + 2*i)[0] for i in range(4)]
StepNorth = [struct.unpack_from('>h', G559, 3070 + 2*i)[0] for i in range(4)]
DIRNAME = ["north", "east", "south", "west"]

# ------------------------------------------------- F227 / F228: the sight cone
def visible(direction, sx, sy, dx, dy):
    """F227_qzzz_GROUP_IsDestinationVisibleFromSource."""
    if direction == 2:      # south: exg sx,dy  exg dx,sy
        sx, dy = dy, sx
        dx, sy = sy, dx
    elif direction == 1:    # east:  exg sx,dx  exg sy,dy
        sx, dx = dx, sx
        sy, dy = dy, sy
    elif direction == 0:    # north: exg sx,sy  exg dx,dy
        sx, sy = sy, sx
        dx, dy = dy, dx
    sx -= (dx - 1)
    return sx > 0 and abs(sy - dy) <= sx

def cone(direction, radius=7):
    """every (dx,dy) offset from the source that is visible looking `direction`"""
    return {(ox, oy) for ox in range(-radius, radius+1) for oy in range(-radius, radius+1)
            if visible(direction, 0, 0, ox, oy)}

def cone_widths(direction=3, radius=8):
    """(distance, count) along the facing axis"""
    c = cone(direction, radius)
    out = []
    for d in range(0, radius+1):
        if direction == 3:   n = sum(1 for (ox, oy) in c if ox == -d)
        elif direction == 1: n = sum(1 for (ox, oy) in c if ox ==  d)
        elif direction == 0: n = sum(1 for (ox, oy) in c if oy == -d)
        else:                n = sum(1 for (ox, oy) in c if oy ==  d)
        out.append((d, n))
    return out

def cone_cover(radius=7):
    """how many of the four cones each offset belongs to"""
    cs = [cone(d, radius) for d in range(4)]
    return {(ox, oy): sum((ox, oy) in c for c in cs)
            for ox in range(-radius, radius+1) for oy in range(-radius, radius+1)}

def primary_directions(sx, sy, dx, dy):
    """the set of directions F228 could return (its random choices enumerated)"""
    if sx == dx:
        return {0} if sy > dy else {2}
    if sy == dy:
        return {3} if sx > dx else {1}
    out = set()
    for d in range(4):
        if visible(d, sx, sy, dx, dy):
            nxt = (d + 1) & 3
            if visible(nxt, sx, sy, dx, dy):
                out |= {d, nxt}          # M05_RANDOM(2) swap
            else:
                out.add(d)
            break
    return out

# ------------------------------------------- F199: the ray between two squares
def ray_path(sx, sy, dx, dy, blocked):
    """F199_GROUP_GetDistanceBetweenUnblockedSquares, returning the squares it tests.
    Returns (distance_or_0, [squares tested], [squares stepped through])."""
    tested, walk = [], []
    if abs(sx-dx) + abs(sy-dy) <= 1:
        return 1, tested, walk
    DX = abs(dx - sx); DY = abs(dy - sy)
    xsmaller = DX < DY
    equal = (DX == DY)
    px, py = dx, dy
    xstep = -1 if (dx - sx) > 0 else 1
    ystep = -1 if (dy - sy) > 0 else 1
    def slope(ax, ay):
        if xsmaller:
            den = ay - sy
            return ((ax - sx) << 6) // den if den else 128
        den = ax - sx
        return ((ay - sy) << 6) // den if den else 128
    C = slope(px, py)
    while True:
        walk.append((px, py))
        if equal:
            a = (px + xstep, py); b = (px, py + ystep)
            tested += [a, b]
            if blocked(*a) and blocked(*b):
                return 0, tested, walk
            px, py = px + xstep, py + ystep
            tested.append((px, py))
            if blocked(px, py):
                return 0, tested, walk
        else:
            A = abs(slope(px + xstep, py) - C)
            B = abs(slope(px, py + ystep) - C)
            if A < B: px += xstep
            else:     py += ystep
            tested.append((px, py))
            if blocked(px, py):
                if A != B:
                    return 0, tested, walk
                px, py = px + xstep, py - ystep
                tested.append((px, py))
                if blocked(px, py):
                    return 0, tested, walk
        if abs(px - sx) + abs(py - sy) <= 1:
            break
    walk.append((px, py))
    return abs(sx-dx) + abs(sy-dy), tested, walk

def sight_range(k, palette_index=0):
    """F200: sight range reduced by darkness unless the creature has night vision"""
    r = CI[k]['sightRange']
    if not CI[k]['nightVision']:
        r -= palette_index >> 1
    return max(1, r)

# --------------------------------------------------------- the dungeon's groups
W = dmthings.Walk(DUN, GFX)
MAPS = W.maps_info()
GROUPS = []          # one entry per GROUP thing placed in the dungeon
for mi, x, y, sq, cell, tt, ti in W.things():
    if tt != 4:
        continue
    g = dict(W.group(ti))
    g.update(map=mi['index'], level=mi['level'], x=x, y=y, cell=cell,
             difficulty=mi['difficulty'], name=NAME[g['type']], short=SHORT[g['type']])
    GROUPS.append(g)

def per_map():
    out = {}
    for g in GROUPS:
        d = out.setdefault(g['map'], dict(groups=0, creatures=0, types=set()))
        d['groups'] += 1
        d['creatures'] += g['count']
        d['types'].add(g['type'])
    return out

PERMAP = per_map()
MAXGROUPS = max(d['groups'] for d in PERMAP.values())
TOTAL_GROUPS = len(GROUPS)
TOTAL_CREATURES = sum(g['count'] for g in GROUPS)

def size_census():
    c = {}
    for g in GROUPS:
        c[g['count']] = c.get(g['count'], 0) + 1
    return c

def cells_census():
    """how the Cells byte is used across the dungeon"""
    single = sum(1 for g in GROUPS if g['cells'] == 255)
    return single, len(GROUPS) - single

# creature classes relevant to sight
ALLSEEING = [k for k in range(27) if CI[k]['sideAttack']]
NIGHTEYES = [k for k in range(27) if CI[k]['nightVision']]
SEEINVIS  = [k for k in range(27) if CI[k]['seeInvisible']]
ARCHENEMY = [k for k in range(27) if CI[k]['archenemy']]
HALFSQ    = [k for k in range(27) if CI[k]['size'] == 'half square']
QUARTERSQ = [k for k in range(27) if CI[k]['size'] == 'quarter square']
IMMOBILE  = [k for k in range(27) if CI[k]['movementTicks'] == 255]

if __name__ == "__main__":
    print("G258 GroupDirections:", [hex(v) for v in G258_GroupDirections])
    print("cone widths looking west:", cone_widths(3, 8))
    print("groups:", TOTAL_GROUPS, "creatures:", TOTAL_CREATURES,
          "max groups on one map:", MAXGROUPS)
    print("single centred:", cells_census())
    print("sizes:", size_census())
    print("all-seeing:", [SHORT[k] for k in ALLSEEING])
    print("night vision:", [SHORT[k] for k in NIGHTEYES])
    print("see invisible:", [SHORT[k] for k in SEEINVIS])
    print("archenemy:", [SHORT[k] for k in ARCHENEMY])
    print("half square:", [SHORT[k] for k in HALFSQ])
    print("quarter square:", [SHORT[k] for k in QUARTERSQ])
    print("immobile:", [SHORT[k] for k in IMMOBILE])

# ---------------------------------------------------------- map / sight helpers
def mapgrid(mi):
    return [[W.d[mi['start'] + x*mi['h'] + y] for y in range(mi['h'])] for x in range(mi['w'])]

def sight_blocked(mi, g):
    """F197_GROUP_IsViewPartyBlocked: wall, unopened fake wall, door closed 3/4 or more"""
    def f(x, y):
        if not (0 <= x < mi['w'] and 0 <= y < mi['h']):
            return True
        sq = g[x][y]; t = sq >> 5
        if t == 0: return True                       # wall
        if t == 6 and not (sq & 0x04): return True   # fake wall, not open
        if t == 4: return (sq & 7) in (3, 4)         # door closed 3/4 or closed
        return False
    return f

def visible_squares(grp):
    """(seen, cone, disk) for one placed group, on its own map"""
    mi = MAPS[grp['map']]; g = mapgrid(mi); bl = sight_blocked(mi, g)
    d = grp['direction']; sr = max(1, CI[grp['type']]['sightRange'])
    allround = CI[grp['type']]['sideAttack']
    seen, cone_n, disk = [], 0, 0
    for x in range(mi['w']):
        for y in range(mi['h']):
            man = abs(x-grp['x']) + abs(y-grp['y'])
            if man == 0 or man > sr: continue
            disk += 1
            if not allround and not visible(d, grp['x'], grp['y'], x, y): continue
            cone_n += 1
            if bl(x, y): continue
            if ray_path(grp['x'], grp['y'], x, y, bl)[0]:
                seen.append((x, y))
    return seen, cone_n, disk

def funnel():
    """dungeon-wide: sight disk -> cone -> what walls leave, over directional groups"""
    D = C = S = 0; n = 0
    for grp in GROUPS:
        if CI[grp['type']]['sideAttack']: continue
        s, c, d = visible_squares(grp)
        D += d; C += c; S += len(s); n += 1
    return n, D, C, S

DEMO_LEVEL, DEMO_X, DEMO_Y = 7, 24, 9      # the Giggler with sight 6, facing north

def demo():
    mi = [m for m in MAPS if m['level'] == DEMO_LEVEL][0]
    grp = [q for q in GROUPS if q['level'] == DEMO_LEVEL and q['x'] == DEMO_X and q['y'] == DEMO_Y][0]
    g = mapgrid(mi); bl = sight_blocked(mi, g)
    seen, cone_n, disk = visible_squares(grp)
    return mi, g, bl, grp, set(seen), cone_n, disk

# G023_aac_Graphic562_OrderedCellsToAttack, 8 rows of 4 (graphic 562)
G562 = raw(562)
L562 = [("G000",8),("G001",8),("G002",8)] + [("G%03d"%i,8) for i in range(3,17)] + \
 [("G017",16),("G018",140),("G019",32),("G020",32),("G021",192),("G022",2),
  ("G023_OrderedCells",32),("G024_WoundMask",4),("G025",8),("G026",14),("G027",4),
  ("G028",8),("G029",16),("G030",276),("G031",2),("G032",8),("G033",8),("G034",8),
  ("G035",8),("G036",8),("G037",8),("G038",76),("G039",32),("G040",12),("G041",8),
  ("G042",128),("G043",128),("G044",16),("G045",16),("G046",4),("G047",4),("G048",8),
  ("G049",8),("G050_WoundDefFactor",6),("G051",2),("G052",2),("G053",6),("G054",32),
  ("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),("G061",8),
  ("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
def _revlayout(blob, lay):
    t = 0; o = {}
    for n, s in lay:
        if s > 1 and t & 1: t += 1
        o[n] = t; t += s
    assert t == len(blob), (t, len(blob))
    return {n: len(blob) - (o[n] + s) for n, s in lay}
O562 = _revlayout(G562, L562)
_oc = O562["G023_OrderedCells"]
ORDEREDCELLS = [list(G562[_oc + 4*i:_oc + 4*i + 4]) for i in range(8)]

def ordered_cells(target_x, target_y, attacker_x, attacker_y, champion_cell, direction=None):
    """F229_GROUP_SetOrderedCellsToAttack; `direction` overrides F228's random choice"""
    if direction is None:
        direction = sorted(primary_directions(target_x, target_y, attacker_x, attacker_y))[0]
    idx = direction << 1
    if not (idx & 0x0002):
        champion_cell += 1
    idx += (champion_cell >> 1) & 1
    return direction, ORDEREDCELLS[idx]
