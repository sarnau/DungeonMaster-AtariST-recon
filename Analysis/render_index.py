import glob, os, re, urllib.parse, collections
from PIL import Image, ImageDraw, ImageFont

exec(open("build_index.py").read().split("have = {")[0])   # -> GROUPS

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102); CARD=(46,46,56)
f_t=F(38,True); f_h=F(21,True); f_n=F(16,True); f_s=F(13); f_xs=F(11); f_m=F(12,mono=True)

GCOL=[(120,200,255),(182,162,240),(140,225,155),(120,230,225),
      (255,130,120),(255,205,110),(255,168,96),(245,150,200)]

def poster_of(n):
    s=open("REPORT - %s.md"%n,errors='ignore').read()
    m=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',s)
    return m[0] if m else None

SZ={n:os.path.getsize("REPORT - %s.md"%n) for _,it in GROUPS for n,_ in it}
MAXSZ=max(SZ.values()); TOTAL=sum(SZ.values()); N=len(SZ)
POSTERS=[(n,poster_of(n)) for _,it in GROUPS for n,_ in it if poster_of(n)]

WD=3400
im=Image.new('RGB',(WD,6200),BG); d=ImageDraw.Draw(im)
d.text((44,30),"Dungeon Master (Atari ST) - the analysis, %d reports"%N,fill=FG,font=f_t)
d.text((44,84),"%s bytes of prose, %d posters, %d data modules. Every number extracted from GRAPHICS.DAT, DUNGEON.DAT or the STX images and checked against the ReDMCSB source."
       %("{:,}".format(TOTAL),len(POSTERS),len(glob.glob("*_data.py"))),fill=DIM,font=f_s)

# ------------------------------------------------------------ contact sheet
y=126
d.rounded_rectangle([30,y,WD-30,y+4*(268+52)+68],14,fill=(26,26,32),outline=(70,70,84),width=2)
d.text((56,y+16),"The posters",fill=ACC,font=f_h)
TH=268; PAD=20; COLS=6
gx,gy=56,y+56
for i,(n,p) in enumerate(POSTERS):
    cx=gx+(i%COLS)*((WD-112)//COLS); cy=gy+(i//COLS)*(TH+52)
    bw=(WD-112)//COLS-PAD
    src=Image.open(p).convert('RGB')
    sc=min(bw/src.width, TH/src.height)
    th=src.resize((max(1,int(src.width*sc)),max(1,int(src.height*sc))),Image.LANCZOS)
    d.rectangle([cx,cy,cx+bw,cy+TH],fill=(12,12,15))
    im.paste(th,(cx+(bw-th.width)//2, cy+(TH-th.height)//2))
    d.rectangle([cx,cy,cx+bw,cy+TH],outline=(70,70,84),width=1)
    lab=n if len(n)<=44 else n[:42]+".."
    d.text((cx,cy+TH+6),lab,fill=FG,font=f_s)
    d.text((cx,cy+TH+24),p,fill=DIM,font=f_xs)
y=gy+((len(POSTERS)+COLS-1)//COLS)*(TH+52)+18

# ------------------------------------------------------------ the 84 entries
y+=26
COLW=1090; CX=[44,44+COLW+40,44+2*(COLW+40)]
colY=[y,y,y]
order=[0,1,2,3,4,5,6,7]
# pack groups into 3 columns by estimated height
def gh(items): return 46+sum(40 for _ in items)+18
cols=[[],[],[]]; h=[0,0,0]
for gi in sorted(range(len(GROUPS)), key=lambda i:-gh(GROUPS[i][1])):
    k=h.index(min(h)); cols[k].append(gi); h[k]+=gh(GROUPS[gi][1])
for c in cols: c.sort()
for ci,gis in enumerate(cols):
    yy=colY[ci]
    for gi in gis:
        title,items=GROUPS[gi]; col=GCOL[gi]
        d.rounded_rectangle([CX[ci],yy,CX[ci]+COLW,yy+gh(items)-8],10,fill=BOXBG,outline=BOXED,width=2)
        d.text((CX[ci]+16,yy+12),"%s   %d"%(title,len(items)),fill=col,font=f_h)
        ry=yy+50
        for n,desc in items:
            p=poster_of(n)
            d.rectangle([CX[ci]+16,ry+4,CX[ci]+16+int(70*SZ[n]/MAXSZ),ry+12],fill=tuple(int(v*0.55) for v in col))
            d.text((CX[ci]+96,ry),n,fill=FG if p else (200,200,208),font=f_n)
            w=d.textlength(n,font=f_n)
            if p: d.text((CX[ci]+96+w+8,ry+1),"*",fill=ACC,font=f_n)
            dd=desc if len(desc)<=118 else desc[:116]+".."
            d.text((CX[ci]+96,ry+19),dd,fill=DIM,font=f_s)
            ry+=40
        yy+=gh(items)+18
    colY[ci]=yy
y=max(colY)+6
d.text((44,y),"bar = report size, largest is Six Release Comparison at 35,847 bytes    *  = has a poster",fill=DIM,font=f_s)
y+=34
im.crop((0,0,WD,y)).save("analysis_index.png")
print("analysis_index.png",(WD,y))
