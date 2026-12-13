import sys, os, struct
sys.path.insert(0,"../decomp/tools")
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562, PALETTE_BY_ITEM
from PIL import Image, ImageDraw, ImageFont
V=[("v1.0a","DM v1.0 English 1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11"),
   ("v1.1","DM v1.1 English"),("v1.2E","DM v1.2 English"),
   ("v1.2G","DM v1.2 German"),("v1.3F","DM v1.3 French")]
DAT={}
for s,v in V:
    DAT[s]=read_dat(os.path.join(v,"files","GRAPHICS.DAT"))
def img(s,i):
    items,st,un=DAT[s]
    g = items[i] if st[i]==un[i] else lzw_decompress(items[i],un[i])
    w,h,stride,px,_ok = expand(g)
    pal=palettes_from_item562(items,st,un)[PALETTE_BY_ITEM.get(i,0)]
    im=Image.new('RGB',(w,h))
    p=im.load()
    for y in range(h):
        for x in range(w):
            p[x,y]=st_to_rgb(pal[px[y*stride+x]])
    return im
ITEMS=[1,4,6,10,27,30,31,32,40,120,232,396]
try: F=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",13)
except: F=ImageFont.load_default()
SCALE=1
rows=[]
for i in ITEMS:
    ims=[]
    for s,_ in V:
        try: ims.append((s,img(s,i)))
        except Exception as e: ims.append((s,None))
    rows.append((i,ims))
W=max(sum((im.width*SCALE if im else 40)+16 for _,im in ims)+110 for _,ims in rows)
H=sum(max((im.height*SCALE if im else 20) for _,im in ims)+40 for _,ims in rows)+20
out=Image.new('RGB',(W,H),(24,24,28)); d=ImageDraw.Draw(out)
y=10
for i,ims in rows:
    d.text((6,y+6),"g%d"%i,fill=(255,220,120),font=F)
    x=100
    base=ims[3][1]
    for s,im in ims:
        if im is None: continue
        chg = (base is None or im.tobytes()!=base.tobytes())
        d.text((x,y-2),s,fill=(255,120,120) if chg else (140,140,150),font=F)
        out.paste(im.resize((im.width*SCALE,im.height*SCALE),Image.NEAREST),(x,y+16))
        x+=im.width*SCALE+16
    y+=max(im.height*SCALE for _,im in ims if im)+40
out.save("version_graphics_diff.png")
print("wrote version_graphics_diff.png",out.size)
