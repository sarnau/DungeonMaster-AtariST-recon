import os, csv
from PIL import Image, ImageDraw, ImageFont
def F(sz,bold=False,mono=False):
    if mono:
        for p in ("/System/Library/Fonts/Menlo.ttc","/System/Library/Fonts/Supplemental/Courier New Bold.ttf"):
            if os.path.exists(p):
                try: return ImageFont.truetype(p,sz)
                except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(20,20,24); FG=(224,224,230); DIM=(128,130,140)
ADD=(140,225,155); DEL=(255,130,120); KEEP=(150,152,162); HDR=(255,255,255); ACC=(255,205,110)
f_t=F(28,True); f_sec=F(19,True); f_m=F(13,mono=True); f_s=F(12); f_h=F(13,True)
lines=[l.rstrip('\n') for l in open("dungeon_diff_1.0_to_1.2.txt")]
# split into three blocks
blocks=[]; cur=None
for l in lines:
    if l.startswith("="): continue
    if "->" in l and "squares differ" in l:
        cur=(l.strip(),[]); blocks.append(cur); continue
    if cur is not None: cur[1].append(l)
counts=list(csv.reader(open("placed_items_1.0_to_1.2.csv")))
hdr=counts[0]; crows=[r for r in counts[1:] if len(set(r[1:]))>1]
LH=17
def blockheight(b): return 34+sum(LH for l in b[1] if l.strip() or True)
W=2500
colw=815
# lay out: block1 col1, block2 col2, block3 + counts col3
H=150+max(blockheight(blocks[0]), blockheight(blocks[1]), blockheight(blocks[2])+40+len(crows)*LH+80)+40
img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
d.text((36,28),"Dungeon Master - what changed in the dungeon between the first 1.0 build and 1.2",fill=FG,font=f_t)
d.text((36,66),"Every square of all 14 maps compared. A line with no marker was already there; - was removed, + was added. "
               "Object names are ignored when comparing, so a renamed item is not counted as a change.",fill=DIM,font=f_s)
def draw_block(x,y,b):
    d.text((x,y),b[0],fill=ACC,font=f_sec); y+=28
    for l in b[1]:
        if not l.strip(): y+=8; continue
        s=l.strip()
        col=FG
        if s.startswith("level"): col=HDR
        elif s.startswith("square"): col=(190,175,255)
        elif s.startswith("-"): col=DEL
        elif s.startswith("+"): col=ADD
        else: col=KEEP
        d.text((x+ (10 if not s.startswith("level") else 0), y), l.strip('\n')[2:] if l.startswith("  ") else l, fill=col, font=f_m)
        y+=LH
    return y
draw_block(36,120,blocks[0])
draw_block(36+colw,120,blocks[1])
y=draw_block(36+2*colw,120,blocks[2])
y+=24
d.text((36+2*colw,y),"Placed things, counted by walking every square",fill=HDR,font=f_sec); y+=28
hx=36+2*colw
for lab,w in zip(hdr,(240,80,80,80,80)):
    d.text((hx,y),lab if lab!="kind" else "",fill=ACC,font=f_h); hx+=w
y+=18
d.line([(36+2*colw,y),(36+2*colw+560,y)],fill=(64,64,74)); y+=6
for r in crows:
    hx=36+2*colw
    for i,(v,w) in enumerate(zip(r,(240,80,80,80,80))):
        d.text((hx,y),v,fill=FG if i==0 else (ADD if i>1 and v!=r[i-1] else DIM),font=f_m); hx+=w
    y+=LH
img.save("dungeon_diff_1.0_to_1.2.png"); print("ok",img.size)
