import csv, os
from PIL import Image, ImageDraw, ImageFont
def F(sz,bold=False):
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(21,21,25); FG=(228,228,234); DIM=(130,132,142)
EN=(255,205,110); DEc=(150,200,255); FRc=(160,230,175); HDR=(255,255,255)
f_t=F(27,True); f_sec=F(17,True); f_h=F(13,True); f_s=F(11.5) if False else F(12); f_b=F(13)
rows=list(csv.reader(open("dungeon_texts_3lang.csv")))[1:]
d0=ImageDraw.Draw(Image.new('RGB',(4,4)))
def tw(t,f): return d0.textlength(t,font=f)
def wrap(t,f,w):
    out=[];cur=""
    for word in t.split(' '):
        c=(cur+" "+word) if cur else word
        if tw(c,f)<=w: cur=c
        else:
            if cur: out.append(cur)
            cur=word
    if cur: out.append(cur)
    return out or [""]
CW=[330,360,360]
KINDS=[("scroll","Scrolls",  "35 scroll texts. Placement is identical in all three releases; only the words differ."),
       ("floor message","Floor messages","6 texts printed in the message area when the party steps on the square."),
       ("wall inscription","Wall inscriptions","60 texts carved into walls, drawn with the runic inscription font (graphic 120)."),
       ("champion","Champion records","24 records behind the Hall of Champions portraits. Only the name and title lines are shown; the rest of each record is packed statistics, byte-identical in all three.")]
# measure
def measure(sub):
    h=0
    for r in sub:
        cells=[wrap(r[3+i].replace(' | ',' / '),f_b,CW[i]-14) for i in range(3)]
        h+=max(len(c) for c in cells)*17+9
    return h
W=36+sum(CW)+60
blocks=[(k,t,n,[r for r in rows if r[1]==k]) for k,t,n in KINDS]
# two-column page: put scrolls+floor left, inscriptions right, champions under floor
left=blocks[0:2]; right=[blocks[2]]; bottom=[blocks[3]]
def bh(bs): return sum(30+34+measure(b[3])+26 for b in bs)
Hl=bh(left)+bh(bottom); Hr=bh(right)
H=110+max(Hl,Hr)+30
IW=36+sum(CW)+60+sum(CW)+60
img=Image.new('RGB',(IW,H),BG); d=ImageDraw.Draw(img)
d.text((36,26),"Dungeon Master - the 125 dungeon texts in English, German and French",fill=FG,font=f_t)
d.text((36,62),"Decoded from DUNGEON.DAT with the 5-bit codec. The German and French dungeons are byte-identical to the English v1.2 "
               "everywhere except this text blob and the 125 TEXT things that index into it.",fill=DIM,font=f_s)
def draw_block(x,y,b):
    k,title,note,sub=b
    d.text((x,y),"%s  (%d)"%(title,len(sub)),fill=HDR,font=f_sec); y+=24
    for ln in wrap(note,f_s,sum(CW)-20): d.text((x,y),ln,fill=DIM,font=f_s); y+=15
    y+=6
    hx=x
    for lab,col,w in zip(("English v1.2","Deutsch v1.2","Francais v1.3"),(EN,DEc,FRc),CW):
        d.text((hx,y),lab,fill=col,font=f_h); hx+=w
    y+=17
    d.line([(x,y),(x+sum(CW)-16,y)],fill=(62,62,72)); y+=6
    for r in sub:
        cells=[wrap(r[3+i].replace(' | ',' / '),f_b,CW[i]-14) for i in range(3)]
        n=max(len(c) for c in cells)
        hx=x
        for i,c in enumerate(cells):
            for j,ln in enumerate(c): d.text((hx,y+j*17),ln,fill=FG,font=f_b)
            hx+=CW[i]
        y+=n*17+9
        d.line([(x,y-5),(x+sum(CW)-16,y-5)],fill=(38,38,46))
    return y+26
x1=36; x2=36+sum(CW)+60
y=110
for b in left: y=draw_block(x1,y,b)
for b in bottom: y=draw_block(x1,y,b)
y=110
for b in right: y=draw_block(x2,y,b)
img.save("dungeon_texts_3lang.png"); print("ok",img.size)
