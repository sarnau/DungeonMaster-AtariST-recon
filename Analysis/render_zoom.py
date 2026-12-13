import sys, os
sys.path.insert(0,"../decomp/tools")
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562, PALETTE_BY_ITEM
from PIL import Image, ImageDraw, ImageFont
V=[("v1.0a","DM v1.0 English 1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11"),
   ("v1.2E","DM v1.2 English"),("v1.2G","DM v1.2 German"),("v1.3F","DM v1.3 French")]
DAT={s:read_dat(os.path.join(v,"files","GRAPHICS.DAT")) for s,v in V}
def img(s,i):
    items,st,un=DAT[s]
    g = items[i] if st[i]==un[i] else lzw_decompress(items[i],un[i])
    w,h,stride,px,_=expand(g)
    pal=palettes_from_item562(items,st,un)[PALETTE_BY_ITEM.get(i,0)]
    im=Image.new('RGB',(w,h)); p=im.load()
    for y in range(h):
        for x in range(w): p[x,y]=st_to_rgb(pal[px[y*stride+x]])
    return im
try: F=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",14)
except: F=ImageFont.load_default()
def sheet(items,scale,fn,vers=V):
    rows=[(i,[(s,img(s,i)) for s,_ in vers]) for i in items]
    W=max(max(im.width for _,im in r[1])*scale for r in rows)+90
    H=sum(sum(im.height*scale+22 for _,im in r[1])+16 for r in rows)+10
    out=Image.new('RGB',(W,H),(24,24,28)); d=ImageDraw.Draw(out); y=8
    for i,ims in rows:
        d.text((4,y),"g%d"%i,fill=(255,220,120),font=F); y+=18
        for s,im in ims:
            d.text((6,y+2),s,fill=(160,190,255),font=F)
            out.paste(im.resize((im.width*scale,im.height*scale),Image.NEAREST),(70,y))
            y+=im.height*scale+8
        y+=10
    out.save(fn); print(fn,out.size)
sheet([120],4,"version_font_inscription.png")
sheet([232,396,30,31,6],5,"version_small_gfx.png")
