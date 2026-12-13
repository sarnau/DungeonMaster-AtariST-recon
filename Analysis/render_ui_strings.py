import csv, os
from PIL import Image, ImageDraw, ImageFont
def F(sz,bold=False):
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(22,22,26); FG=(226,226,232); DIM=(132,134,144)
EN=(255,205,110); DE=(150,200,255); FR=(160,230,175); HDR=(255,255,255)
f_t=F(26,True); f_h=F(13,True); f_s=F(12); f_b=F(12.5) if False else F(13)
f_sec=F(17,True)
def load(fn):
    r=list(csv.reader(open(fn))); return r[0], r[1:]
_,eng = load("ui_strings.csv")
_,act = load("action_names_3lang.csv")
_,obj = load("object_names_3lang.csv")
d0=ImageDraw.Draw(Image.new('RGB',(4,4)))
def tw(t,f): return d0.textlength(t,font=f)

W=2400
img=Image.new('RGB',(W,10),BG)  # measure later
def block(d, x, y, title, rows, cols, colw, note=None):
    d.text((x,y),title,fill=HDR,font=f_sec); y+=26
    if note:
        lim=sum(colw)-20; cur=""
        for word in note.split():
            c=(cur+" "+word).strip()
            if tw(c,f_s)<=lim: cur=c
            else: d.text((x,y),cur,fill=DIM,font=f_s); y+=15; cur=word
        if cur: d.text((x,y),cur,fill=DIM,font=f_s); y+=15
        y+=5
    hx=x
    for lab,col,w in zip(("English v1.2","Deutsch v1.2","Francais v1.3"),(EN,DE,FR),colw):
        d.text((hx,y),lab,fill=col,font=f_h); hx+=w
    y+=18
    d.line([(x,y),(x+sum(colw)-14,y)],fill=(64,64,74)); y+=6
    for r in rows:
        hx=x
        for k,w in zip(r,colw):
            t=k if k.strip() else '·'
            while tw(t,f_b)>w-12 and len(t)>4: t=t[:-2]
            d.text((hx,y),t,fill=FG,font=f_b); hx+=w
        y+=17
    return y

# layout: left column = engine strings + action names ; right = object names in 2 sub-columns
colw_e=[340,425,420]
colw_a=[150,170,180]
colw_o=[172,182,186]
H = 120 + max( 26+70+24 + len(eng)*17 + 40 + 26+40+24 + len(act)*17 ,
               26+40+24 + ((len(obj)+1)//2)*17 ) + 60
img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
d.text((36,28),"Dungeon Master - every localised string, three languages side by side",fill=FG,font=f_t)
d.text((36,62),"Engine strings read from the DM.PRG data segment; object and action names from GRAPHICS.DAT items 556 and 560. "
               "Every entry was checked against the binary of its own release.",fill=DIM,font=f_s)
y0=100
y=block(d,36,y0,"Engine strings  (DM.PRG data segment)",[(r[2],r[3],r[4]) for r in eng],None,colw_e,
        "91 strings, every one verified present in the data segment of its own release. No accented characters anywhere: "
        "the interface font has none, so German writes AE/OE/UE and French drops its accents. French MAITRE ' is the one "
        "exception - it uses the apostrophe glyph the 1.3 build added.")
y+=34
block(d,36,y,"Action names  (GRAPHICS.DAT item 560, offset 372)",[(r[1],r[2],r[3]) for r in act],None,colw_a,
      "44 entries, one per ACTION_SET slot.")
x2=36+sum(colw_e)+50
half=(len(obj)+1)//2
yy=block(d,x2,y0,"Object names  (GRAPHICS.DAT item 556, high-bit terminated)",
         [("%s %s"%(r[0].rjust(3),r[1]),r[2],r[3]) for r in obj[:half]],None,colw_o,
         "199 entries, indexed 0-198. Only 6 are identical in English and German, 10 in English and French.")
x3=x2+sum(colw_o)+30
block(d,x3,y0,"  (continued)",[("%s %s"%(r[0].rjust(3),r[1]),r[2],r[3]) for r in obj[half:]],None,colw_o,"indices %d-198"%half)
img.save("ui_strings.png"); print("wrote ui_strings.png",img.size)
