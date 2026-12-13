import sys, os
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

V=[("v1.0a","DM v1.0 English 1987-12-08","1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11","1987-12-11")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"), os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
LEVEL=1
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
SET={0:(206,196,182),1:(198,120,50)}       # door set 0 = stone, set 1 = wood
def info(s):
    w=W[s]; mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
    grid={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(mi['w']) for y in range(mi['h'])}
    doors={}
    for m2,x,y,sq,cell,tt,ti in w.things():
        if m2['level']==LEVEL and tt==0: doors[(x,y)]=T.door(w,ti)
    return mi,grid,doors
INF={s:info(s) for s,_,_ in V}
def sig(d): return "set%d orn%d %s%s%s%s"%(d['doorSet'],d['ornamentOrdinal'],
    'V' if d['vertical'] else '.','B' if d['button'] else '.',
    'M' if d['magicDestructible'] else '.','E' if d['meleeDestructible'] else '.')
A,B=INF["v1.0a"][2],INF["v1.0b"][2]
changed={k for k in set(A)|set(B) if sig(A[k])!=sig(B[k])}
Wd,Hd=INF["v1.0b"][0]['w'],INF["v1.0b"][0]['h']
items,st,un=read_dat("DM v1.0 English 1987-12-11/files/GRAPHICS.DAT")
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
CELL=24; GW,GH=Wd*CELL,Hd*CELL
f_t=F(30,True); f_sec=F(21,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_m=F(13,mono=True)
IMW=2*GW+170; IMH=126+GH+60+470
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 1 - the door changes three days before release",fill=FG,font=f_t)
d.text((40,64),"25 doors on the level; 9 of them changed between the 1987-12-08 and 1987-12-11 builds, and never again. Yellow = changed.",fill=DIM,font=f_s)
oy=126
for (s,_,dt),ox in zip(V,(44,44+GW+80)):
    mi,grid,doors=INF[s]
    d.text((ox,oy-26),"%s   %s"%(s.replace('v1.0a','v1.0').replace('v1.0b','v1.0'),dt),fill=ACC,font=f_sec)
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
                d.rectangle([px+1,py+1,px+CELL-2,py+CELL-2],fill=SET[dd['doorSet']])
                d.text((px+3,py+CELL//2-8),str(dd['ornamentOrdinal']),fill=(35,25,15),font=f_c)
                # rising vs sideways
                cx,cy=px+CELL-8,py+CELL//2
                if dd['vertical']: d.line([cx,cy-6,cx,cy+6],fill=(30,20,10),width=2)
                else:              d.line([cx-6,cy,cx+6,cy],fill=(30,20,10),width=2)
                if dd['button']: d.rectangle([px+2,py+2,px+6,py+6],fill=(60,150,230))
                if dd['magicDestructible'] or dd['meleeDestructible']:
                    d.rectangle([px+1,py+CELL-6,px+CELL-2,py+CELL-2],fill=(220,80,60))
            if (x,y) in changed:
                d.rectangle([px,py,px+CELL-1,py+CELL-1],outline=(255,215,80),width=3)
    for x in range(0,Wd,2): d.text((ox+x*CELL+5,oy+GH+4),str(x),fill=(115,117,127),font=f_c)
    for y in range(0,Hd,2): d.text((ox-20,oy+y*CELL+6),str(y),fill=(115,117,127),font=f_c)
ly=oy+GH+48
d.text((44,ly),"The nine doors that changed",fill=FG,font=f_sec); ly+=30
d.text((44,ly),"  square    1987-12-08            1987-12-11            what changed",fill=ACC,font=f_m); ly+=20
WHAT={(1,0):"ornament 3 -> none",(3,13):"ornament 3 -> 1",(6,1):"now magic- and melee-destructible",
      (6,5):"ornament 1 -> none",(7,22):"ornament 1 -> none; no longer destructible",
      (11,0):"now a rising door, and destructible",(17,26):"now a rising door",
      (18,20):"now a sideways door",(25,11):"now a sideways door"}
for k in sorted(changed):
    d.text((44,ly),"  (%2d,%2d)   %-21s %-21s %s"%(k[0],k[1],sig(A[k]),sig(B[k]),WHAT.get(k,"")),fill=FG,font=f_m); ly+=20
ly+=16
d.text((44,ly),"Level 1 uses door set 0 (stone) and set 1 (wood), and defines three door ornaments (drawn here on a grey plate; the engine blits them with gold as the transparent colour)",fill=DIM,font=f_leg); ly+=22
x=44
for lab,gi in (("door set 0",110),("door set 1",113)):
    base=gfx(gi).convert('RGB')
    im.paste(base,(x,ly)); d.text((x,ly+base.height+4),lab,fill=DIM,font=f_leg)
    x+=base.width+20
x+=20
for lab,gi in (("ornament 1  (g307)",307),("ornament 2  (g311)",311),("ornament 3  (g306)",306)):
    o=gfx(gi,transp=9)
    sc=2 if o.width<=32 else 1
    o=o.resize((o.width*sc,o.height*sc),Image.NEAREST)
    plate=Image.new('RGB',(o.width,o.height),(70,66,62)); plate.paste(o,(0,0),o)
    im.paste(plate,(x,ly+(88-o.height)//2 if o.height<88 else ly))
    d.text((x,ly+92),lab,fill=DIM,font=f_leg)
    x+=max(o.width,int(d.textlength(lab,font=f_leg)))+24
lx=44+2*96+40+3*180+80; lyy=ly
d.rectangle([lx,lyy,lx+20,lyy+20],fill=SET[0]); d.text((lx+28,lyy+3),"door set 0 (stone)",fill=DIM,font=f_leg)
d.rectangle([lx,lyy+28,lx+20,lyy+48],fill=SET[1]); d.text((lx+28,lyy+31),"door set 1 (wood); the digit is the ornament ordinal, 0 = none",fill=DIM,font=f_leg)
d.line([lx+10,lyy+60,lx+10,lyy+72],fill=(220,220,230),width=2); d.text((lx+28,lyy+59),"rising door (Vertical): closes on the head, small creatures can pass under",fill=DIM,font=f_leg)
d.line([lx+4,lyy+88,lx+16,lyy+88],fill=(220,220,230),width=2); d.text((lx+28,lyy+87),"sideways door: closes on the hands",fill=DIM,font=f_leg)
d.rectangle([lx+2,lyy+114,lx+8,lyy+120],fill=(60,150,230)); d.text((lx+28,lyy+115),"has a button",fill=DIM,font=f_leg)
d.rectangle([lx,lyy+142,lx+20,lyy+148],fill=(220,80,60)); d.text((lx+28,lyy+143),"destructible by magic and/or melee",fill=DIM,font=f_leg)
d.rectangle([lx,lyy+164,lx+20,lyy+184],outline=(255,215,80),width=3); d.text((lx+28,lyy+167),"changed on 1987-12-11",fill=DIM,font=f_leg)
im.save("level1_doors_before_after.png"); print("ok",im.size,"changed",sorted(changed))
