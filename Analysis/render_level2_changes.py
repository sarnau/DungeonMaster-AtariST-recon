import sys, os
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

V=[("v1.0a","DM v1.0 English 1987-12-08","1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11","1987-12-11")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"), os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
LEVEL=2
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
def snap(s):
    w=W[s]; mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
    g={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(mi['w']) for y in range(mi['h'])}
    th={}
    for m2,x,y,sq,cell,tt,ti in w.things():
        if m2['level']==LEVEL: th.setdefault((x,y),[]).append((cell,tt,ti))
    return mi,g,th
S={s:snap(s) for s,_,_ in V}
Wd,Hd=S["v1.0b"][0]['w'],S["v1.0b"][0]['h']
def tkey(w,lst):
    out=[]
    for c,tt,ti in lst:
        if tt==3:
            d=w.sensor(ti); out.append((c,3,d['type'],d['data'],d['effect'],d['value'],d['onceOnly'],
                                        d['localEffect'],d['audible'],d['ornamentOrdinal'],d['targetX'],d['targetY'],d['targetCell']))
        else: out.append((c,tt))
    return tuple(out)
diff=set()
for x in range(Wd):
    for y in range(Hd):
        a,b=S["v1.0a"],S["v1.0b"]
        if a[1][(x,y)]!=b[1][(x,y)] or tkey(W["v1.0a"],a[2].get((x,y),[]))!=tkey(W["v1.0b"],b[2].get((x,y),[])):
            diff.add((x,y))
items,st,un=read_dat("DM v1.0 English 1987-12-11/files/GRAPHICS.DAT")
pal=palettes_from_item562(items,st,un)[0]
def gfx(i,transp=None,scale=1):
    g=items[i] if st[i]==un[i] else lzw_decompress(items[i],un[i])
    w,h,stride,px,_=expand(g)
    im=Image.new('RGBA',(w,h),(0,0,0,0)); p=im.load()
    for y in range(h):
        for x in range(w):
            c=px[y*stride+x]
            p[x,y]=(0,0,0,0) if (transp is not None and c==transp) else st_to_rgb(pal[c])+(255,)
    if scale>1: im=im.resize((w*scale,h*scale),Image.NEAREST)
    return im
CELL=24; GW,GH=Wd*CELL,Hd*CELL
ZX0,ZX1,ZY0,ZY1=17,25,9,16
C2=54; ZW=(ZX1-ZX0+1)*C2; ZH=(ZY1-ZY0+1)*C2
f_t=F(30,True); f_sec=F(21,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_m=F(13,mono=True)
IMW=2*GW+170; IMH=126+GH+70+ZH+120+380
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 2 - the changes three days before release",fill=FG,font=f_t)
d.text((40,64),"Six squares changed between 1987-12-08 and 1987-12-11, and level 2 is never touched again. Yellow = changed.",fill=DIM,font=f_s)
def grid(s,ox,oy,cell,x0,x1,y0,y1):
    w=W[s]; mi,g,th=S[s]
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            sq=g[(x,y)]; t=T.SQ[(sq>>5)&7]
            px,py=ox+(x-x0)*cell,oy+(y-y0)*cell
            d.rectangle([px,py,px+cell-1,py+cell-1],fill=COL[t])
            if t=='fake wall':
                d.line([px+5,py+5,px+cell-6,py+cell-6],fill=(205,125,125),width=2)
                d.line([px+cell-6,py+5,px+5,py+cell-6],fill=(205,125,125),width=2)
            if t=='teleporter':
                open_=bool(sq&0x08)
                d.rectangle([px+2,py+2,px+cell-3,py+cell-3],
                            fill=(150,95,210) if open_ else (70,55,95),
                            outline=(230,200,255) if open_ else (110,95,130),width=2)
                if not open_:
                    d.line([px+5,py+cell//2,px+cell-6,py+cell//2],fill=(210,180,240),width=2)
            if t=='wall':
                for m,(dx,dy) in ((8,(0,-1)),(2,(0,1)),(4,(1,0)),(1,(-1,0))):
                    if sq&m:
                        cx,cy=px+cell//2+dx*(cell//2-3),py+cell//2+dy*(cell//2-3)
                        d.ellipse([cx-2,cy-2,cx+2,cy+2],fill=(140,200,140))
            ns=sum(1 for c,tt,ti in th.get((x,y),[]) if tt==3)
            if ns:
                cx,cy=px+cell//2,py+cell//2
                d.ellipse([cx-cell//6,cy-cell//6,cx+cell//6,cy+cell//6],outline=(120,200,255),width=2)
                if cell>40: d.text((cx-4,cy-7),str(ns),fill=(150,215,255),font=f_c)
            if (x,y) in diff:
                d.rectangle([px,py,px+cell-1,py+cell-1],outline=(255,215,80),width=3)
    for x in range(x0,x1+1,2 if cell<40 else 1): d.text((ox+(x-x0)*cell+5,oy+(y1-y0+1)*cell+4),str(x),fill=(115,117,127),font=f_c)
    for y in range(y0,y1+1,2 if cell<40 else 1): d.text((ox-20,oy+(y-y0)*cell+6),str(y),fill=(115,117,127),font=f_c)
oy=126
for (s,_,dt),ox in zip(V,(44,44+GW+80)):
    d.text((ox,oy-26),"v1.0   %s"%dt,fill=ACC,font=f_sec)
    grid(s,ox,oy,CELL,0,Wd-1,0,Hd-1)
    d.rectangle([ox+ZX0*CELL-2,oy+ZY0*CELL-2,ox+(ZX1+1)*CELL+1,oy+(ZY1+1)*CELL+1],outline=(255,120,110),width=2)
zy=oy+GH+80
d.text((44,zy-28),"the lever at (21,11) and what it works    x 17-25 / y 9-16",fill=(255,140,130),font=f_sec)
for (s,_,dt),ox in zip(V,(44,44+ZW+120)):
    grid(s,ox,zy,C2,ZX0,ZX1,ZY0,ZY1)
ly=zy+ZH+56
d.text((44,ly),"What changed",fill=FG,font=f_sec); ly+=30
LINES=[("( 3, 8)","B0 -> B8","teleporter: the OPEN bit set. It targets its own square with rotation 1, so it is a spinner that"),
       ("","","turns whatever walks in by 90 degrees. Nothing in the dungeon targets it, so before this it never ran."),
       ("( 5, 0)","B0 -> B8","the same, rotation 3 - a spinner that turns you the other way."),
       ("(19,12)","00 -> 04","wall: random ornaments now allowed on the east face."),
       ("(20,11)","00 -> 06","wall: random ornaments now allowed on the south and east faces."),
       ("(21,13)","00 -> 0A","wall: random ornaments now allowed on the south and north faces."),
       ("(21,11)","3 -> 4 sensors","a fourth ornament-click sensor inserted at the head of the chain: once only, audible,"),
       ("","","local effect, ornament 3. The two sensors that work the teleporter at (20,14) also change"),
       ("","","ornament from 11 to 3; the one that works the door at (22,12) keeps 11.")]
for a,b,c in LINES:
    d.text((44,ly),"  %-9s %-16s %s"%(a,b,c),fill=FG if a else DIM,font=f_m); ly+=20
ly+=14
d.text((44,ly),"Level 2 wall ornaments 3 and 11 (drawn on a grey plate; the engine blits wall ornaments with flesh as the transparent colour)",fill=DIM,font=f_leg)
ly+=22
x=44
for lab,gi in (("ornament 3  (g226, front view)",226),("ornament 11  (g154, front view)",154)):
    o=gfx(gi,transp=10,scale=3)
    plate=Image.new('RGB',(o.width,o.height),(70,66,62)); plate.paste(o,(0,0),o)
    im.paste(plate,(x,ly)); d.text((x,ly+o.height+5),lab,fill=DIM,font=f_leg)
    x+=max(o.width,int(d.textlength(lab,font=f_leg)))+30
lx=x+40; lyy=ly
d.rectangle([lx+2,lyy+2,lx+20,lyy+20],fill=(150,95,210),outline=(230,200,255),width=2); d.text((lx+30,lyy+4),"teleporter, open (working)",fill=DIM,font=f_leg)
d.rectangle([lx+2,lyy+30,lx+20,lyy+48],fill=(70,55,95),outline=(110,95,130),width=2); d.line([lx+5,lyy+39,lx+17,lyy+39],fill=(210,180,240),width=2)
d.text((lx+30,lyy+32),"teleporter, closed (inert)",fill=DIM,font=f_leg)
d.ellipse([lx+6,lyy+62,lx+16,lyy+72],outline=(120,200,255),width=2); d.text((lx+30,lyy+60),"square carries one or more sensors",fill=DIM,font=f_leg)
d.ellipse([lx+9,lyy+90,lx+13,lyy+94],fill=(140,200,140)); d.text((lx+30,lyy+86),"wall face where a random ornament is allowed",fill=DIM,font=f_leg)
d.rectangle([lx,lyy+112,lx+20,lyy+132],outline=(255,215,80),width=3); d.text((lx+30,lyy+115),"changed on 1987-12-11",fill=DIM,font=f_leg)
im.save("level2_before_after.png"); print("ok",im.size,"changed",sorted(diff))
