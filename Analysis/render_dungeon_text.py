import sys,os,struct
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T
from PIL import Image, ImageDraw, ImageFont
V=[("EN","DM v1.2 English"),("DE","DM v1.2 German"),("FR","DM v1.3 French")]
FONT={}; W={}
for s,v in V:
    it,st,un=dmgfx.read_dat(os.path.join(v,"files","GRAPHICS.DAT"))
    FONT[s]=bytes(dmgfx.lzw_decompress(it[557],un[557])) if st[557]!=un[557] else bytes(it[557])
    W[s]=T.Walk(os.path.join(v,"files","DUNGEON.DAT"), os.path.join(v,"files","GRAPHICS.DAT"))
def raw_string(s, ti, ttype='message'):
    d=W[s]; off=d.texts()[ti][3]
    sep = ' ' if ttype=='message' else ('\x80' if ttype=='inscription' else '\n')
    p=d.textOff+2*off; cc=0; codes=0; esc=0; out=bytearray()
    while p+1 < d.textOff+2*d.textWords:
        if cc==0: codes=struct.unpack_from('>H',d.d,p)[0]; p+=2; code=(codes>>10)&0x1F
        elif cc==1: code=(codes>>5)&0x1F
        else: code=codes&0x1F
        cc=(cc+1)%3
        if esc:
            tbl=(d.G257 if (esc==30 and ttype=='inscription') else (d.G255 if esc==30 else d.G256))
            out+=tbl[code].encode('latin-1'); esc=0; continue
        if code<28:
            if ttype=='inscription': out.append(code)
            elif code==26: out.append(32)
            elif code==27: out.append(46)
            else: out.append(code+65)
        elif code==28: out+=sep.encode('latin-1')
        elif code<=30: esc=code
        else: break
    return bytes(out)
def draw(im,s,text,x,y,S,col=(232,232,222)):
    g=FONT[s]
    for ch in text:
        if ch in (32,10): x+=6*S; continue
        for r in range(6):
            b=g[r*128+ch]
            for k in range(5):
                if (b>>(4-k))&1: im.paste(col,(x+k*S,y+r*S,x+k*S+S,y+r*S+S))
        x+=6*S
    return x
def wrap(t,n):
    out=[];cur=b''
    for word in t.replace(b'\n',b' ').split(b' '):
        c=(cur+b' '+word).strip() if cur else word
        if len(c)<=n: cur=c
        else: out.append(cur); cur=word
    if cur: out.append(cur)
    return out
S=3; COLS=52
try:
    F=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",13)
    FB=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf",19)
except: F=FB=ImageFont.load_default()
BLOCKS=[
 (118,'message',"text 118 - the message printed when the party steps on the level-0 teleporter",
   "French: the '!' after DOMMAGE and after DE VOUS is escape-30 slot 1, whose glyph was never drawn - it prints as a gap. "
   "The '2' before JE N'AI is escape-29 slot 26, which is the digit 2."),
 (44,'scroll',"text 44 - the scroll on level 13",
   "French again prints a literal '2' where the line should break, and gets the apostrophe right in S'EN."),
 (5,'scroll',"text 5 - Leif's champion record, name and title",
   "French still carries escape-30 slot 2, the English word THE, so the title reads THE VAILLANT."),
]
lines={}
for ti,kind,_,_ in BLOCKS:
    def cut(b):
        return b'\n'.join(b.split(b'\n')[:2]) if ti==5 else b
    lines[ti]={s:wrap(cut(raw_string(s,ti,kind)),COLS) for s,_ in V}
H=70
for ti,kind,_,_ in BLOCKS:
    H+=24+34+sum(len(lines[ti][s])*(6*S+5)+14 for s,_ in V)+26
im=Image.new('RGB',(COLS*6*S+120, H),(18,18,22)); d=ImageDraw.Draw(im)
d.text((16,16),"Dungeon text as each release actually renders it  (interface font, graphic 557, 3x)",fill=(255,255,255),font=FB)
y=56
for ti,kind,title,note in BLOCKS:
    d.text((16,y),title,fill=(255,205,110),font=F); y+=18
    nx=note
    lim=COLS*6*S+90; cur=""
    for wd in nx.split():
        c=(cur+" "+wd).strip()
        if d.textlength(c,font=F)<=lim: cur=c
        else: d.text((16,y),cur,fill=(135,137,147),font=F); y+=15; cur=wd
    if cur: d.text((16,y),cur,fill=(135,137,147),font=F); y+=15
    y+=8
    for s,_ in V:
        d.text((16,y+2),s,fill=(150,190,255) if s!='EN' else (255,220,150),font=F)
        for ln in lines[ti][s]:
            draw(im,s,ln,58,y,S); y+=6*S+5
        y+=9
    y+=18
im=im.crop((0,0,im.width,y+10))
im.save("version_text_rendered.png"); print("ok",im.size)
