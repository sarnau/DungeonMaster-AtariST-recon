#!/usr/bin/env python3
"""Extract the 24 Hall of Champions definitions from DUNGEON.DAT (map 0 Text things)."""
import struct, csv, sys
import dmtext

STATS = ['Luck','Strength','Dexterity','Wisdom','Vitality','AntiMagic','AntiFire']
HIDDEN = ['Swing','Thrust','Club','Parry',       # Fighter
          'Steal','Fight','Throw','Shoot',       # Ninja
          'Identify','Heal','Influence','Defend', # Priest
          'Fire','Air','Earth','Water']          # Wizard
CLASSES = ['Fighter','Ninja','Priest','Wizard']
# Experience -> skill level (F304_CHAMPION_GetSkillLevel): 125<<n, level n+1
def level(exp):
    """F303_AA09_CHAMPION_GetSkillLevel: start at 1, halve while >= 500."""
    lvl = 1
    while exp >= 500:
        exp >>= 1; lvl += 1
    return lvl

def dec(s, n):
    v = 0
    for c in s[:n]: v = (v << 4) + (ord(c) - ord('A'))
    return v

def parse(txt):
    name, rest = txt.split('\n', 1)
    title, rest = rest.split('\n', 1)
    rest = rest[1:] if rest.startswith('\n') else rest.split('\n',1)[1]  # skip blank line
    p = rest
    gender = 'Male' if p[0] == 'M' else 'Female'
    p = p[2:]                                     # gender char + separator
    health, stamina, mana = dec(p,4), dec(p[4:],4), dec(p[8:],4)
    p = p[13:]                                    # 12 chars + separator
    stats = [dec(p[2*i:], 2) for i in range(7)]
    p = p[15:]                                    # 14 chars + separator
    skills = [ord(p[i]) - ord('A') for i in range(16)]
    if gender not in ('Male','Female') or any(v < 0 or v > 15 for v in skills):
        raise ValueError('not a champion record')
    if not (0 < health < 2000 and 0 < stamina < 2000):
        raise ValueError('not a champion record')
    return dict(Name=name, Title=title, Gender=gender, Health=health,
                Stamina=stamina, Mana=mana,
                **{S: v for S, v in zip(STATS, stats)},
                **{H: v for H, v in zip(HIDDEN, skills)})

def main():
    b = '/Users/sarnau/Downloads/Dungeon Master/Analysis/DM v1.2 English/files/'
    dg = dmtext.Dungeon(b+'DUNGEON.DAT', b+'GRAPHICS.DAT')
    d = dg.d
    # --- map 0 square grid -------------------------------------------------
    m = dg.maps[0]
    A = struct.unpack_from('>H', m, 8)[0]
    W = ((A >> 6) & 0x1F) + 1; H = ((A >> 11) & 0x1F) + 1
    start = dg.rawMapOff + struct.unpack_from('>H', m, 0)[0]
    firstCol = 0   # map 0 -> column index 0
    rows = []
    for x in range(W):
        idx = struct.unpack_from('>H', d, dg.colCumOff + 2*(firstCol+x))[0]
        for y in range(H):
            sq = d[start + x*H + y]
            if not (sq & 0x10): continue
            thing = struct.unpack_from('>H', d, dg.sqFirstOff + 2*idx)[0]
            idx += 1
            # walk the thing list for this square
            t = thing
            while t != 0xFFFE:
                ttype = (t >> 10) & 0x0F
                tidx  = t & 0x03FF
                if ttype == 2:
                    _, bits = struct.unpack_from('>HH', d, dg.thingOff[2] + 4*tidx)
                    txt = dg.decode(bits >> 3, 'scroll')
                    if '\n' in txt and len(txt) > 40:
                        try:
                            c = parse(txt); c['x'] = x; c['y'] = y; rows.append(c)
                        except Exception: pass
                    break
                t = struct.unpack_from('>H', d, dg.thingOff[ttype] +
                                       dmtext.BYTECOUNT[ttype]*tidx)[0]
    return rows

if __name__ == '__main__':
    rows = main()
    print('champions found:', len(rows))
    for c in rows:
        cls = {k: sum(125 << c[h] if c[h] else 0 for h in HIDDEN[4*i:4*i+4])
               for i, k in enumerate(CLASSES)}
        print('%-6s %-22s %-6s @(%2d,%2d) HP%4d ST%4d MA%4d  %s' % (
            c['Name'], c['Title'], c['Gender'], c['x'], c['y'],
            c['Health'], c['Stamina'], c['Mana'],
            ' '.join('%s%d' % (k[:2], level(v)) for k, v in cls.items())))
