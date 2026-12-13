import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmgfx
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

V=[("v1.0","DM v1.0 English 1987-12-11","1987-12-11"),("v1.1","DM v1.1 English","1988-01-08")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"), os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
LEVEL=3
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(226,226,232); DIM=(132,134,144); ACC=(255,205,110)
COL={'wall':(46,44,42),'corridor':(176,170,158),'pit':(40,36,70),'stairs':(110,140,215),
     'door':(198,140,60),'teleporter':(140,90,200),'fake wall':(96,90,86),'?7':(220,60,60)}
def info(s):
    w=W[s]; mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
    grid={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(mi['w']) for y in range(mi['h'])}
    doors={}; other={}
    for m2,x,y,sq,cell,tt,ti in w.things():
        if m2['level']!=LEVEL: continue
        if tt==0: doors[(x,y)]=T.door(w,ti)
        else: other.setdefault((x,y),[]).append((cell,tt,ti))
    return mi,grid,doors,other
INF={s:info(s) for s,_,_ in V}
def sig(d): return "set%d orn%d %s%s%s%s"%(d['doorSet'],d['ornamentOrdinal'],
    'V' if d['vertical'] else '.','B' if d['button'] else '.',
    'M' if d['magicDestructible'] else '.','E' if d['meleeDestructible'] else '.')
A,B=INF["v1.0"][2],INF["v1.1"][2]
changed={k for k in set(A)|set(B) if (sig(A[k]) if k in A else None)!=(sig(B[k]) if k in B else None)}
Wd,Hd=INF["v1.1"][0]['w'],INF["v1.1"][0]['h']
# door graphics: set 1 near view = graphic 113, level-3 door ornament = graphic 307
items,st,un=read_dat("DM v1.1 English/files/GRAPHICS.DAT")
pal=palettes_from_item562(items,st,un)[0]
def gfx(i,transp=None):
    g=items[i] if st[i]==un[i] else lzw_decompress(items[i],un[i])
    w,h,stride,px,_=expand(g)
    im=Image.new('RGBA',(w,h),(0,0,0,0)); p=im.load()
    for y in range(h):
        for x in range(w):
            c=px[y*stride+x]
            p[x,y]=(0,0,0,0) if (transp is not None and c==transp) else st_to_rgb(pal[c])+(255,)
    return im
CELL=24
GW,GH=Wd*CELL,Hd*CELL
f_t=F(30,True); f_sec=F(21,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_m=F(13,mono=True)
IMW=2*GW+170; IMH=126+GH+60+430
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 3 - the door changes in v1.1",fill=FG,font=f_t)
d.text((40,64),"16 doors on the level; 10 of them changed. Yellow = changed. Everything else on level 3 is identical in the two builds.",fill=DIM,font=f_s)
oy=126
for (s,_,dt),ox in zip(V,(44,44+GW+80)):
    mi,grid,doors,other=INF[s]
    d.text((ox,oy-26),"%s   %s"%(s,dt),fill=ACC,font=f_sec)
    for x in range(Wd):
        for y in range(Hd):
            sq=grid[(x,y)]; t=T.SQ[(sq>>5)&7]
            px,py=ox+x*CELL,oy+y*CELL
            d.rectangle([px,py,px+CELL-1,py+CELL-1],fill=COL[t])
            if t=='fake wall':
                d.line([px+5,py+5,px+CELL-6,py+CELL-6],fill=(205,125,125),width=2)
                d.line([px+CELL-6,py+5,px+5,py+CELL-6],fill=(205,125,125),width=2)
            if (x,y) in doors:
                dd=doors[(x,y)]
                destr = dd['magicDestructible'] or dd['meleeDestructible']
                c=(215,90,70) if destr else (200,150,70)
                d.rectangle([px+1,py+1,px+CELL-2,py+CELL-2],fill=c)
                lbl=("%d"%dd['ornamentOrdinal'])
                d.text((px+CELL//2-4,py+CELL//2-7),lbl,fill=(30,20,10),font=f_c)
                if dd['button']:
                    d.rectangle([px+CELL-7,py+CELL-7,px+CELL-3,py+CELL-3],fill=(40,30,20))
            if (x,y) in changed:
                d.rectangle([px,py,px+CELL-1,py+CELL-1],outline=(255,215,80),width=3)
    for x in range(0,Wd,2): d.text((ox+x*CELL+5,oy+GH+4),str(x),fill=(115,117,127),font=f_c)
    for y in range(0,Hd,2): d.text((ox-20,oy+y*CELL+6),str(y),fill=(115,117,127),font=f_c)
ly=oy+GH+48
d.text((44,ly),"Every door on level 3",fill=FG,font=f_sec); ly+=30
hdr="  square     v1.0                   v1.1"
d.text((44,ly),hdr,fill=ACC,font=f_m); ly+=20
rows=sorted(set(A)|set(B))
y0=ly
for i,k in enumerate(rows):
    a=sig(A[k]) if k in A else "(absent)"
    b=sig(B[k]) if k in B else "(absent)"
    col=(255,215,80) if k in changed else DIM
    yy=y0+(i%8)*20; xx=44+(i//8)*470
    d.text((xx,yy),"  (%2d,%2d)    %-22s %-22s"%(k[0],k[1],a,b),fill=col,font=f_m)
ly=y0+8*20+24
d.text((44,ly),"set1 = the wooden door set (graphic 113 shown at the near distance);  orn1 = level 3's only door ornament (graphic 307)",fill=DIM,font=f_leg)
door=gfx(113); orn=gfx(307,transp=10)
sc=1
im.paste(door.convert('RGB'),(44,ly+24))
comp=door.copy(); comp.alpha_composite(orn,(0,0))
im.paste(comp.convert('RGB'),(44+door.width+24,ly+24))
d.text((44,ly+24+door.height+6),"door set 1",fill=DIM,font=f_leg)
d.text((44+door.width+24,ly+24+door.height+6),"with ornament 1",fill=DIM,font=f_leg)
lx=44+2*door.width+80; lyy=ly+24
d.rectangle([lx,lyy,lx+20,lyy+20],fill=(215,90,70)); d.text((lx+28,lyy+3),"door that can be destroyed (magic and/or melee)",fill=DIM,font=f_leg)
d.rectangle([lx,lyy+30,lx+20,lyy+50],fill=(200,150,70)); d.text((lx+28,lyy+33),"door that cannot be destroyed",fill=DIM,font=f_leg)
d.rectangle([lx,lyy+60,lx+20,lyy+80],fill=(200,150,70)); d.rectangle([lx+14,lyy+74,lx+18,lyy+78],fill=(40,30,20))
d.text((lx+28,lyy+63),"small dark square = the door has a button; the digit is its ornament ordinal",fill=DIM,font=f_leg)
d.rectangle([lx,lyy+90,lx+20,lyy+110],outline=(255,215,80),width=3); d.text((lx+28,lyy+93),"changed in v1.1",fill=DIM,font=f_leg)
im.save("level3_doors_before_after.png"); print("ok",im.size,"changed",sorted(changed))
