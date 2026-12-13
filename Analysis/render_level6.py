import sys, os, csv, struct
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext, dmgfx
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
V=[("v1.0","DM v1.0 English 1987-12-11","1987-12-11"),("v1.1","DM v1.1 English","1988-01-08")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"), os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
LEVEL=6
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(226,226,232); DIM=(132,134,144); ACC=(255,205,110); CHG=(255,215,80)
COL={'wall':(46,44,42),'corridor':(176,170,158),'pit':(44,40,78),'stairs':(110,140,215),
     'door':(198,140,60),'teleporter':(140,90,200),'fake wall':(96,90,86),'?7':(220,60,60)}
items,st,un=read_dat("DM v1.1 English/files/GRAPHICS.DAT")
pal=palettes_from_item562(items,st,un)[0]
g558=bytes(lzw_decompress(items[558],un[558])) if st[558]!=un[558] else bytes(items[558])
ALCOVE=set(g558[3208:3211])
ORN={}   # level 6 wall ornament ordinal -> ornamentIndex
for r in csv.DictReader(open("DM v1.2 English/dungeon_ornaments.csv")):
    if int(r['level'])==LEVEL and r['kind']=='wall': ORN[int(r['ordinal'])]=int(r['ornamentIndex'])
def gfx(i,transp=None,scale=1):
    gg=items[i] if st[i]==un[i] else lzw_decompress(items[i],un[i])
    ww,hh,stride,px,_=expand(gg)
    im=Image.new('RGBA',(ww,hh),(0,0,0,0)); p=im.load()
    for y in range(hh):
        for x in range(ww):
            c=px[y*stride+x]
            p[x,y]=(0,0,0,0) if (transp is not None and c==transp) else st_to_rgb(pal[c])+(255,)
    if scale>1: im=im.resize((ww*scale,hh*scale),Image.NEAREST)
    return im
def icon(idx,scale=2):
    """object icon strips are 256x32 = 16 columns x 2 rows of 16x16 icons"""
    strip=42+idx//32; off=idx%32; row,col=off//16, off%16
    gg=items[strip] if st[strip]==un[strip] else lzw_decompress(items[strip],un[strip])
    ww,hh,stride,px,_=expand(gg)
    im=Image.new('RGBA',(16,16),(0,0,0,0)); p=im.load()
    for y in range(16):
        for x in range(16):
            c=px[(row*16+y)*stride+col*16+x]
            p[x,y]=(0,0,0,0) if c==0 else st_to_rgb(pal[c])+(255,)
    return im.resize((16*scale,16*scale),Image.NEAREST)
def snap(s):
    w=W[s]; mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
    g={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(mi['w']) for y in range(mi['h'])}
    th={}
    for m2,x,y,sq,cell,tt,ti in w.things():
        if m2['level']==LEVEL: th.setdefault((x,y),[]).append((cell,tt,ti))
    return mi,g,th
S={s:snap(s) for s,_,_ in V}
mi=S["v1.1"][0]; Wd,Hd=mi['w'],mi['h']
alcoves=set(); scrolls=set(); insc=set()
w=W["v1.1"]
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=LEVEL: continue
    if tt==3:
        s2=w.sensor(ti)
        if ORN.get(s2['ornamentOrdinal']) in ALCOVE: alcoves.add((x,y))
    if tt==7: scrolls.add((x,y))
    if tt==2: insc.add((x,y))
CELL=24; GW,GH=Wd*CELL,Hd*CELL
f_t=F(30,True); f_sec=F(20,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_m=F(13,mono=True)
IMW=GW+740; IMH=150+max(GH+60,760)
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 6 - one change in the whole history of the level",fill=FG,font=f_t)
d.text((40,64),"30 x 31 squares. Not one square byte differs across the four English releases; a single alcove lost a single object in v1.1.",fill=DIM,font=f_s)
ox,oy=44,120
g=S["v1.1"][1]
for x in range(Wd):
    for y in range(Hd):
        v=g[(x,y)]; t=T.SQ[(v>>5)&7]
        px,py=ox+x*CELL,oy+y*CELL
        d.rectangle([px,py,px+CELL-1,py+CELL-1],fill=COL[t])
        if t=='fake wall':
            d.line([px+4,py+4,px+CELL-5,py+CELL-5],fill=(205,125,125),width=2)
            d.line([px+CELL-5,py+4,px+4,py+CELL-5],fill=(205,125,125),width=2)
        if (x,y) in alcoves:
            d.rectangle([px+3,py+3,px+CELL-4,py+CELL-4],fill=(96,78,52),outline=(210,175,110),width=2)
        if (x,y) in scrolls:
            d.ellipse([px+CELL//2-4,py+CELL//2-4,px+CELL//2+4,py+CELL//2+4],fill=(240,230,190))
        elif (x,y) in insc:
            d.ellipse([px+CELL//2-3,py+CELL//2-3,px+CELL//2+3,py+CELL//2+3],fill=(130,180,130))
        if (x,y)==(5,0):
            d.rectangle([px,py,px+CELL-1,py+CELL-1],outline=CHG,width=3)
for x in range(0,Wd,2): d.text((ox+x*CELL+4,oy+GH+4),str(x),fill=(115,117,127),font=f_c)
for y in range(0,Hd,2): d.text((ox-20,oy+y*CELL+5),str(y),fill=(115,117,127),font=f_c)
tx=ox+GW+60; ty=120
d.text((tx,ty),"The alcove at (5,0), north-east face",fill=FG,font=f_sec); ty+=30
d.text((tx,ty),"A wall square whose cell-2 sensor is type 0 - disabled - carrying wall ornament",fill=DIM,font=f_leg); ty+=18
d.text((tx,ty),"ordinal 8, which is ornament index 3, one of the three AlcoveOrnamentIndices.",fill=DIM,font=f_leg); ty+=18
d.text((tx,ty),"The sensor does nothing; it exists so the recess can hold objects.",fill=DIM,font=f_leg); ty+=28
alc=gfx(128,transp=10,scale=3)
plate=Image.new('RGB',(alc.width,alc.height),(70,66,62)); plate.paste(alc,(0,0),alc)
im.paste(plate,(tx,ty)); d.text((tx,ty+alc.height+6),"the alcove, graphic 128",fill=DIM,font=f_leg)
NAMES={"MAGNIFIER":193,"LOCK PICKS":192,"CORBAMITE":190,"ORANGE GEM":142}
ix=tx+alc.width+50; iy=ty
d.text((ix,iy),"what the alcove holds",fill=ACC,font=f_m); iy+=24
for nm,ic in (("MAGNIFIER",193),("LOCK PICKS",192),("CORBAMITE",138),("ORANGE GEM",130)):
    try: ico=icon(ic,2); im.paste(ico.convert('RGB'),(ix,iy),ico)
    except Exception: pass
    gone = nm=="LOCK PICKS"
    d.text((ix+42,iy+8),nm,fill=CHG if gone else FG,font=f_m)
    if gone: d.text((ix+42,iy+24),"removed in v1.1",fill=CHG,font=f_leg)
    iy+=44
ty=max(ty+alc.height+40, iy+20)
d.text((tx,ty),"The change",fill=FG,font=f_sec); ty+=30
for lab,lines in (("1987-12-08 and 1987-12-11",["MAGNIFIER, LOCK PICKS, CORBAMITE, ORANGE GEM"]),
                  ("1988-01-08 and 1988-03-01",["MAGNIFIER, CORBAMITE, ORANGE GEM"])):
    d.text((tx,ty),"  "+lab,fill=ACC,font=f_m); ty+=20
    for l in lines: d.text((tx+20,ty),l,fill=FG,font=f_m); ty+=20
    ty+=6
ty+=6
for l in ["Lock picks existed in exactly two places in the dungeon: here, and in",
          "Alex Ander's starting kit on level 0. v1.1 removed both on the same pass,",
          "taking the placed count from 2 to 0. The item keeps its entry in the object",
          "tables - icon 192, aspect 77 - but from v1.1 on it cannot be obtained."]:
    d.text((tx,ty),l,fill=DIM,font=f_leg); ty+=19
ty+=18
lx=tx
d.rectangle([lx+2,ty+2,lx+20,ty+20],fill=(96,78,52),outline=(210,175,110),width=2); d.text((lx+32,ty+4),"alcove (%d on this level)"%len(alcoves),fill=DIM,font=f_leg)
d.ellipse([lx+7,ty+33,lx+15,ty+41],fill=(240,230,190)); d.text((lx+32,ty+31),"scroll lying on the floor (%d)"%len(scrolls),fill=DIM,font=f_leg)
d.ellipse([lx+8,ty+61,lx+14,ty+67],fill=(130,180,130)); d.text((lx+32,ty+58),"TEXT thing - wall inscription or scroll text (%d)"%len(insc),fill=DIM,font=f_leg)
d.rectangle([lx,ty+84,lx+20,ty+104],outline=CHG,width=3); d.text((lx+32,ty+87),"the one square that ever changed",fill=DIM,font=f_leg)
im.save("level6_alcove.png"); print("ok",im.size,"alcoves",len(alcoves),"scrolls",len(scrolls),"texts",len(insc))
