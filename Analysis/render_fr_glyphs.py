import sys,os
sys.path.insert(0,"../decomp/tools")
import dmgfx
from PIL import Image, ImageDraw, ImageFont
V=[("EN v1.2","DM v1.2 English"),("DE v1.2","DM v1.2 German"),("FR v1.3","DM v1.3 French")]
G={}
for s,v in V:
    it,st,un=dmgfx.read_dat(os.path.join(v,"files","GRAPHICS.DAT"))
    def get(i): return bytes(dmgfx.lzw_decompress(it[i],un[i])) if st[i]!=un[i] else bytes(it[i])
    G[s]={557:get(557),120:get(120)}
def glyph557(g,c):
    return [[(g[r*128+c]>>(4-b))&1 for b in range(5)] for r in range(6)]   # 5x6
def glyph120(g,c):
    # 288x8, 4 planes interleaved? item 120 is a normal graphic 288x8 -> expand
    from dmgfx import expand
    w,h,stride,px,_=expand(g)
    return [[1 if px[r*stride+c*8+b]!=10 else 0 for b in range(8)] for r in range(8)], w//8
S=7
try: F=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",13); FB=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf",17)
except: F=FB=ImageFont.load_default()
codes=list(range(0x60,0x80))
W=110+len(codes)*(5*S+8)
H=40+3*(6*S+34)+50+3*(8*S+34)+40
im=Image.new('RGB',(W,H),(24,24,28)); d=ImageDraw.Draw(im)
d.text((12,10),"Interface font (graphic 557), character codes 0x60-0x7F",fill=(255,255,255),font=FB)
y=44
for s,_ in V:
    d.text((10,y+10),s,fill=(255,220,120),font=F)
    for k,c in enumerate(codes):
        x=100+k*(5*S+8)
        g=glyph557(G[s][557],c)
        for r in range(6):
            for b in range(5):
                if g[r][b]: im.paste((240,235,225),(x+b*S,y+r*S,x+b*S+S,y+r*S+S))
        if s==V[0][0]: d.text((x,y-16),"%02X"%c,fill=(130,132,142),font=F)
    y+=6*S+34
y+=20
d.text((12,y-8),"Inscription font (graphic 120), glyph indices 24-35",fill=(255,255,255),font=FB)
y+=28
ic=list(range(24,36))
for s,_ in V:
    d.text((10,y+18),s,fill=(255,220,120),font=F)
    gl,n=glyph120(G[s][120],0)
    for k,c in enumerate(ic):
        x=100+k*(8*S+10)
        g,_n=glyph120(G[s][120],c)
        for r in range(8):
            for b in range(8):
                if g[r][b]: im.paste((235,190,150),(x+b*S,y+r*S,x+b*S+S,y+r*S+S))
        if s==V[0][0]: d.text((x,y-16),"%d"%c,fill=(130,132,142),font=F)
    y+=8*S+34
im.save("version_font_glyphs.png"); print("ok",im.size)
