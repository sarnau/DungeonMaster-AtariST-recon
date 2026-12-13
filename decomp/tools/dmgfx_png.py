#!/usr/bin/env python3
"""Render GRAPHICS.DAT items to PNG using the palettes the game actually uses.

GRAPHICS.DAT item 562 holds eight 16-colour Atari ST palettes at byte 1278 + 32*n:
  0..5  dungeon-view brightness levels (0 = brightest, 5 = darkest)
  6     entrance screen
  7     title / credits / the end

Palettes 0-5 are identified unambiguously by their strict monotonic dimming.
Palette 7 is confirmed by rendering (deep blue ground, gold logo, parchment scroll);
palette 6 follows by elimination and is consistent with the entrance scenery.
"""
import sys, os, struct, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dmgfx import read_dat, lzw_decompress, expand
from PIL import Image

PALETTE_BASE = 1278

# Graphic indices from DEFS.H: 1 TITLE, 2/3 ENTRANCE DOORS, 4 ENTRANCE,
# 5 CREDITS, 6 THE_END.  Everything else is dungeon / UI artwork.
PALETTE_BY_ITEM = {1: 7, 2: 6, 3: 6, 4: 6, 5: 7, 6: 7}
DEFAULT_PALETTE = 0

# Items 0..532 are artwork; 533..562 are sounds and data.  Five of the data items
# begin with bytes that happen to parse as a plausible width/height, so the expander
# "succeeds" on them and produces noise.  538 and 548 are the copy-protection routines
# stored as 68000 code in the graphics file (ReDMCSB has GRAPH538.C / GRAPH548.C);
# 558, 560 and 561 are global-variable blocks.
LAST_ARTWORK_ITEM = 532
NOT_ARTWORK = {538, 548, 558, 560, 561}

def st_to_rgb(w):
    return ((w >> 8 & 7) * 36, (w >> 4 & 7) * 36, (w & 7) * 36)

def palettes_from_item562(items, st, un):
    g = items[562] if st[562] == un[562] else lzw_decompress(items[562], un[562])
    return [list(struct.unpack_from('>16H', g, PALETTE_BASE + 32*n)) for n in range(8)]

CREATURE_FIRST = 446
ASPECT_OFFSET  = 832      # CREATURE_ASPECT[27] inside graphic 558
ASPECT_COUNT   = 27

def creature_transparency(items, st, un):
    """Map creature graphic index -> transparent colour, from the aspect table in item 558."""
    g = items[558] if st[558] == un[558] else lzw_decompress(items[558], un[558])
    spans = []
    for k in range(ASPECT_COUNT):
        b = g[ASPECT_OFFSET + 12*k: ASPECT_OFFSET + 12*k + 12]
        spans.append((struct.unpack('>H', b[0:2])[0], b[10] & 0x0F))
    out = {}
    for k, (first, colour) in enumerate(spans):
        end = spans[k+1][0] if k+1 < len(spans) else first + 1
        for rel in range(first, max(end, first+1)):
            out[CREATURE_FIRST + rel] = colour
    return out

FLESH = 10   # C10_COLOR_FLESH - the transparency colour the dungeon-view blits use

def border_fraction(px, stride, w, h, colour):
    b = [px[x] for x in range(w)] + [px[(h-1)*stride + x] for x in range(w)] + \
        [px[y*stride] for y in range(h)] + [px[y*stride + w - 1] for y in range(h)]
    return b.count(colour) / len(b)

def border_key(px, stride, w, h):
    """Dominant border colour, and the fraction of the border it covers."""
    b = [px[x] for x in range(w)] + [px[(h-1)*stride + x] for x in range(w)] + \
        [px[y*stride] for y in range(h)] + [px[y*stride + w - 1] for y in range(h)]
    c = {}
    for v in b: c[v] = c.get(v, 0) + 1
    k, n = max(c.items(), key=lambda kv: kv[1])
    return k, n / len(b)

def render(dat, outdir, index_csv=None):
    items, st, un = read_dat(dat)
    os.makedirs(outdir, exist_ok=True)
    pals = palettes_from_item562(items, st, un)
    flats = []
    for p in pals:
        f = []
        for c in p: f += list(st_to_rgb(c))
        flats.append(f + [0] * (768 - len(f)))
    with open(os.path.join(outdir, 'palettes.txt'), 'w') as f:
        for n, p in enumerate(pals):
            f.write(f"palette {n}: " + ' '.join(f"{w:03x}" for w in p) + "\n")

    creat = creature_transparency(items, st, un)
    rows = []; made = skipped = 0
    for i in range(len(items)):
        if i > LAST_ARTWORK_ITEM or i in NOT_ARTWORK:
            rows.append([i, st[i], un[i], '', '', '', 'data', '', '', '']); skipped += 1; continue
        g = items[i] if st[i] == un[i] else lzw_decompress(items[i], un[i])
        r = expand(g)
        if not r:
            rows.append([i, st[i], un[i], '', '', '', 'not-an-image', '', '', '']); skipped += 1; continue
        w, h, stride, px, complete = r
        pn = PALETTE_BY_ITEM.get(i, DEFAULT_PALETTE)
        img = Image.frombytes('P', (stride, h), bytes(px)).crop((0, 0, w, h))
        img.putpalette(flats[pn])
        # transparency: authoritative for creatures, dominant-border key for other sprites.
        if i in creat:
            key, src = creat[i], 'aspect'
        elif (w, h) == (320, 200) or i in PALETTE_BY_ITEM:
            key, src = None, 'opaque'
        elif border_fraction(px, stride, w, h, FLESH) > 0.5:
            # Sprite drawn over the dungeon view: the engine keys on colour 10.
            key, src = FLESH, 'flesh'
        else:
            k, frac = border_key(px, stride, w, h)
            key, src = (k, 'border') if frac >= 0.90 else (None, 'opaque')
        if key is None:
            out = img.convert('RGB')
        else:
            out = img.convert('RGBA')
            idx = img.load(); a = out.load()
            for yy in range(h):
                for xx in range(w):
                    if idx[xx, yy] == key:
                        r0, g0, b0, _ = a[xx, yy]; a[xx, yy] = (r0, g0, b0, 0)
        name = f"gfx_{i:03d}_{w}x{h}.png"
        out.save(os.path.join(outdir, name))
        rows.append([i, st[i], un[i], w, h, pn, 'ok' if complete else 'partial',
                     '' if key is None else key, src, name])
        made += 1
    if index_csv:
        with open(index_csv, 'w', newline='') as f:
            cw = csv.writer(f)
            cw.writerow(['item','stored','unpacked','width','height','palette','status','transparent','transparency_source','png'])
            cw.writerows(rows)
    return made, skipped

if __name__ == '__main__':
    dat, outdir = sys.argv[1], sys.argv[2]
    idx = sys.argv[3] if len(sys.argv) > 3 else None
    made, skipped = render(dat, outdir, idx)
    print(f"rendered {made} PNGs, skipped {skipped} non-image items")
