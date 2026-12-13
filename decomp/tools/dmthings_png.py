#!/usr/bin/env python3
"""Render one PNG per level showing sensor and creature-group placements."""
import os, colorsys
from PIL import Image, ImageDraw, ImageFont
import dmthings as T

CELL = 26
PAD  = 12
SQCOL = {0:(40,40,46), 1:(196,190,176), 2:(30,26,60), 3:(120,150,220),
         4:(150,96,40), 5:(150,60,190), 6:(96,92,90), 7:(220,60,60)}
# floor sensor colours by sensor type
FCOL = {0:(110,110,110), 1:(255,205,60), 2:(255,150,40), 3:(80,220,90),
        4:(60,190,235), 5:(190,120,255), 6:(255,60,60), 7:(255,110,190),
        8:(255,255,255), 9:(140,90,40)}
WALLCOL = (255,230,90)      # generic wall sensor
PORTRAIT = (0,255,200)    # champion portrait sensor
LAUNCH  = (255,80,80)       # projectile launchers

def creature_colour(t):
    h = (t * 0.397) % 1.0
    r, g, b = colorsys.hsv_to_rgb(h, 0.72, 1.0)
    return (int(r*255), int(g*255), int(b*255))

def font(sz):
    for p in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf',
              '/System/Library/Fonts/Helvetica.ttc'):
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

def main():
    base = '/Users/sarnau/Downloads/Dungeon Master/Analysis/DM v1.2 English/'
    w = T.Walk(base+'files/DUNGEON.DAT', base+'files/GRAPHICS.DAT')
    outdir = base + 'dungeon_things'
    os.makedirs(outdir, exist_ok=True)

    per = {}
    for mi, x, y, sq, cell, tt, ti in w.things():
        lv = mi['level']
        per.setdefault(lv, dict(mi=mi, sens={}, grp={}, sq={}))
        per[lv]['sq'][(x, y)] = sq >> 5
        if tt == 3:
            s = w.sensor(ti); s['cell'] = cell
            s['wall'] = (sq >> 5) in (0, 6)
            per[lv]['sens'].setdefault((x, y), []).append(s)
        elif tt == 4:
            per[lv]['grp'][(x, y)] = w.group(ti)

    f10, f12, f14 = font(10), font(12), font(15)
    for lv in sorted(per):
        p = per[lv]; mi = p['mi']
        W, H = mi['w'], mi['h']
        types = sorted({g['type'] for g in p['grp'].values()})
        legend_rows = (len(types) + 2) // 3 + 3
        iw = W*CELL + 2*PAD
        ih = H*CELL + 2*PAD + 34 + legend_rows*17
        img = Image.new('RGB', (max(iw, 620), ih), (18,18,22))
        d = ImageDraw.Draw(img)
        d.text((PAD, 8), 'Dungeon Master  —  level %d  —  sensors and creatures'
               % lv, font=f14, fill=(235,235,235))
        oy = 34
        for x in range(W):
            for y in range(H):
                sqt = p['sq'].get((x, y))
                if sqt is None:
                    sqt = w.d[mi['start'] + x*mi['h'] + y] >> 5
                x0, y0 = PAD + x*CELL, oy + PAD + y*CELL
                d.rectangle([x0, y0, x0+CELL-1, y0+CELL-1],
                            fill=SQCOL.get(sqt, (255,0,255)), outline=(24,24,28))
                for s in p['sens'].get((x, y), []):
                    if s['wall']:
                        c = (PORTRAIT if s['type'] == 127 else
                             LAUNCH if s['type'] in (7,8,9,10,14,15) else WALLCOL)
                        dr = s['cell']
                        if dr == 0:   box = [x0+2, y0, x0+CELL-3, y0+3]
                        elif dr == 1: box = [x0+CELL-4, y0+2, x0+CELL-1, y0+CELL-3]
                        elif dr == 2: box = [x0+2, y0+CELL-4, x0+CELL-3, y0+CELL-1]
                        else:         box = [x0, y0+2, x0+3, y0+CELL-3]
                        d.rectangle(box, fill=c)
                    else:
                        c = FCOL.get(s['type'], (255,0,255))
                        d.ellipse([x0+3, y0+3, x0+10, y0+10], fill=c,
                                  outline=(20,20,20))
                g = p['grp'].get((x, y))
                if g:
                    c = creature_colour(g['type'])
                    d.ellipse([x0+7, y0+7, x0+CELL-3, y0+CELL-3], fill=c,
                              outline=(15,15,15))
                    t = str(g['type'])
                    bb = d.textbbox((0,0), t, font=f10)
                    d.text((x0+7+(CELL-10-bb[2])/2, y0+8+(CELL-11-bb[3])/2),
                           t, font=f10, fill=(15,15,15))
        ly = oy + PAD + H*CELL + 8
        d.text((PAD, ly), 'floor sensor ●   wall sensor ▬ (bar on the wall side)'
               '   creature group ● with type number', font=f12, fill=(200,200,200))
        ly += 18
        d.rectangle([PAD, ly+3, PAD+9, ly+12], fill=WALLCOL)
        d.text((PAD+14, ly), 'wall sensor', font=f12, fill=(200,200,200))
        d.rectangle([PAD+110, ly+3, PAD+119, ly+12], fill=PORTRAIT)
        d.text((PAD+124, ly), 'champion portrait', font=f12, fill=(200,200,200))
        d.rectangle([PAD+250, ly+3, PAD+259, ly+12], fill=LAUNCH)
        d.text((PAD+264, ly), 'projectile launcher', font=f12, fill=(200,200,200))
        ly += 18
        for i, t in enumerate(sorted(set(s['type'] for L in p['sens'].values()
                                         for s in L if not s['wall']))):
            cx = PAD + (i % 3)*195; cy = ly + (i//3)*17
            d.ellipse([cx, cy+3, cx+9, cy+12], fill=FCOL.get(t,(255,0,255)))
            d.text((cx+14, cy), 'floor: '+T.FLOOR_SENSOR.get(t,'?')[:26],
                   font=f12, fill=(200,200,200))
        ly += ((len(set(s['type'] for L in p['sens'].values()
                        for s in L if not s['wall']))+2)//3)*17
        for i, t in enumerate(types):
            cx = PAD + (i % 3)*195; cy = ly + (i//3)*17
            d.ellipse([cx, cy+3, cx+11, cy+14], fill=creature_colour(t))
            nm = T.CREATURE.get(t, 'creature %02d' % t)
            d.text((cx+16, cy), '%d %s' % (t, nm[:24]), font=f12, fill=(200,200,200))
        img.save('%s/level%02d_things.png' % (outdir, lv))
    print('wrote', len(per), 'PNGs to', outdir)

main()
