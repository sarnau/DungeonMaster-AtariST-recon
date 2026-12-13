import sys, os, struct, csv
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmgfx
from PIL import Image, ImageDraw, ImageFont

V=[("v1.0","DM v1.0 English 1987-12-11","1987-12-11"),("v1.1","DM v1.1 English","1988-01-08")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"), os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
MAP=5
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
    w=W[s]; mi=[m for m in w.maps_info() if m['index']==MAP][0]
    grid={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(mi['w']) for y in range(mi['h'])}
    th={}
    for m2,x,y,sq,cell,tt,ti in w.things():
        if m2['index']==MAP: th.setdefault((x,y),[]).append((cell,tt,ti))
    return mi,grid,th
INF={s:info(s) for s,_,_ in V}
Wd,Hd=INF["v1.1"][0]['w'],INF["v1.1"][0]['h']
diff=set()
for x in range(Wd):
    for y in range(Hd):
        a,b=INF["v1.0"],INF["v1.1"]
        ka=(a[1][(x,y)],tuple(sorted((c,tt) for c,tt,_ in a[2].get((x,y),[]))))
        kb=(b[1][(x,y)],tuple(sorted((c,tt) for c,tt,_ in b[2].get((x,y),[]))))
        if ka!=kb: diff.add((x,y))
ZX0,ZX1,ZY0,ZY1=2,11,12,25
def draw_grid(d,s,ox,oy,cell,x0,x1,y0,y1,labels=True,fs=None):
    w=W[s]; mi,grid,things=INF[s]
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            sq=grid[(x,y)]; t=T.SQ[(sq>>5)&7]
            px,py=ox+(x-x0)*cell, oy+(y-y0)*cell
            d.rectangle([px,py,px+cell-1,py+cell-1],fill=COL[t])
            if t=='fake wall':
                k=max(3,cell//6)
                d.line([px+k,py+k,px+cell-1-k,py+cell-1-k],fill=(205,125,125),width=max(2,cell//12))
                d.line([px+cell-1-k,py+k,px+k,py+cell-1-k],fill=(205,125,125),width=max(2,cell//12))
            if sq & 0x08: d.rectangle([px+cell-6,py+1,px+cell-2,py+5],fill=(120,150,120))
            if sq & 0x04: d.rectangle([px+1,py+1,px+5,py+5],fill=(150,120,150))
            grp=None; plate=wsens=False; item=0
            for cell_,tt,ti in things.get((x,y),[]):
                if tt==4: grp=w.group(ti)
                elif tt==3:
                    (globals().__setitem__('_',0))
                    if t in ('wall','fake wall'): wsens=True
                    else: plate=True
                elif tt in (5,6,7,8,9,10): item+=1
            cx,cy=px+cell//2,py+cell//2
            if item: d.ellipse([cx-cell//7,cy-cell//7,cx+cell//7,cy+cell//7],fill=(80,190,255),outline=(20,60,90))
            if plate: d.rectangle([px+3,py+3,px+cell-4,py+cell-4],outline=(90,200,255),width=max(2,cell//14))
            if wsens: d.ellipse([cx-cell//5,cy-cell//5,cx+cell//5,cy+cell//5],outline=(125,205,255),width=max(2,cell//16))
            if grp:
                d.rectangle([px+1,py+1,px+cell-2,py+cell-2],fill=(190,60,55))
                txt=str(grp['count'])
                f=fs or F(max(9,cell//2),True)
                tw=d.textlength(txt,font=f)
                d.text((cx-tw/2,cy-cell//3),txt,fill=(255,240,235),font=f)
            if (x,y) in diff:
                d.rectangle([px,py,px+cell-1,py+cell-1],outline=(255,215,80),width=max(2,cell//11))
    if labels:
        fc=F(max(9,cell//2),True)
        step=2 if cell<30 else 1
        for x in range(x0,x1+1,step): d.text((ox+(x-x0)*cell+cell//4,oy+(y1-y0+1)*cell+4),str(x),fill=(115,117,127),font=fc)
        for y in range(y0,y1+1,step): d.text((ox-20,oy+(y-y0)*cell+cell//4),str(y),fill=(115,117,127),font=fc)

f_t=F(30,True); f_sec=F(21,True); f_s=F(14); f_leg=F(13); f_note=F(13)
C1=22; GW=Wd*C1; GH=Hd*C1
C2=46; ZW=(ZX1-ZX0+1)*C2; ZH=(ZY1-ZY0+1)*C2
IMW=max(2*GW+150, 2*ZW+200)
IMH=118+GH+40+40+ZH+40+130
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 5 - before and after the v1.1 edit",fill=FG,font=f_t)
d.text((40,64),"32 x 32 squares. Yellow marks the %d squares whose type or contents changed; everything else on the level is identical in the two builds."%len(diff),fill=DIM,font=f_s)
oy=126; ox1=44; ox2=44+GW+70
for (s,_,dt),ox in zip(V,(ox1,ox2)):
    d.text((ox,oy-26),"%s   %s"%(s,dt),fill=ACC,font=f_sec)
    draw_grid(d,s,ox,oy,C1,0,Wd-1,0,Hd-1)
    d.rectangle([ox+ZX0*C1-2,oy+ZY0*C1-2,ox+(ZX1+1)*C1+1,oy+(ZY1+1)*C1+1],outline=(255,120,110),width=2)
d.text((ox1,oy+GH+22),"red box: the area shown enlarged below",fill=(255,140,130),font=f_note)
zy=oy+GH+70
zox1=44; zox2=44+ZW+110
for (s,_,dt),ox in zip(V,(zox1,zox2)):
    d.text((ox,zy-26),"%s   x 2-11 / y 12-25"%s,fill=ACC,font=f_sec)
    draw_grid(d,s,ox,zy,C2,ZX0,ZX1,ZY0,ZY1)
ly=zy+ZH+46
items=[("wall",COL['wall']),("corridor",COL['corridor']),("door",COL['door']),("stairs",COL['stairs']),
       ("pit",COL['pit']),("teleporter",COL['teleporter']),("fake wall",COL['fake wall'])]
lx=44
for name,c in items:
    d.rectangle([lx,ly,lx+18,ly+18],fill=c)
    if name=="fake wall":
        d.line([lx+3,ly+3,lx+15,ly+15],fill=(205,125,125),width=2); d.line([lx+15,ly+3,lx+3,ly+15],fill=(205,125,125),width=2)
    d.text((lx+25,ly+2),name,fill=DIM,font=f_leg); lx+=25+int(d.textlength(name,font=f_leg))+26
lx=44; ly+=30
d.rectangle([lx,ly,lx+18,ly+18],fill=(190,60,55)); d.text((lx+6,ly+2),"4",fill=(255,240,235),font=F(12,True))
d.text((lx+25,ly+2),"creature group (number = creatures)",fill=DIM,font=f_leg); lx+=290
d.rectangle([lx+3,ly+3,lx+15,ly+15],outline=(90,200,255),width=2); d.text((lx+25,ly+2),"floor pressure plate",fill=DIM,font=f_leg); lx+=200
d.ellipse([lx+5,ly+5,lx+13,ly+13],outline=(125,205,255),width=2); d.text((lx+25,ly+2),"wall sensor",fill=DIM,font=f_leg); lx+=145
d.ellipse([lx+6,ly+6,lx+12,ly+12],fill=(80,190,255)); d.text((lx+25,ly+2),"object(s) on the floor",fill=DIM,font=f_leg); lx+=215
d.rectangle([lx,ly,lx+18,ly+18],outline=(255,215,80),width=2); d.text((lx+25,ly+2),"changed in v1.1",fill=DIM,font=f_leg)
im.save("level5_before_after.png"); print("ok",im.size,"changed",sorted(diff))
