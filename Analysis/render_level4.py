import sys, os, math
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from PIL import Image, ImageDraw, ImageFont
w=T.Walk("DM v1.2 English/files/DUNGEON.DAT","DM v1.2 English/files/GRAPHICS.DAT")
LEVEL=4
mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
Wd,Hd=mi['w'],mi['h']
grid={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(Wd) for y in range(Hd)}
sens={}
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=LEVEL: continue
    if tt==3: sens.setdefault((x,y),[]).append(w.sensor(ti))
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(226,226,232); DIM=(132,134,144); ACC=(255,205,110)
COL={'wall':(46,44,42),'corridor':(176,170,158),'pit':(46,42,86),'stairs':(110,140,215),
     'door':(198,140,60),'teleporter':(140,90,200),'fake wall':(96,90,86),'?7':(220,60,60)}
ZX0,ZX1,ZY0,ZY1=11,18,4,11
C1=22; C2=76
GW,GH=Wd*C1,Hd*C1
ZW,ZH=(ZX1-ZX0+1)*C2,(ZY1-ZY0+1)*C2
f_t=F(30,True); f_sec=F(20,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_m=F(13,mono=True); f_z=F(13,True)
IMW=GW+ZW+260; IMH=150+max(GH+70, ZH+430)
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 4 - the pit level",fill=FG,font=f_t)
d.text((40,64),"Level 4 is byte-for-byte identical in all six releases: 1987-12-08, 1987-12-11, v1.1, v1.2 English, v1.2 German and v1.3 French. Nothing here was ever changed.",
       fill=DIM,font=f_s)
def cellcol(x,y):
    v=grid[(x,y)]; return COL[T.SQ[(v>>5)&7]]
ox,oy=44,120
for x in range(Wd):
    for y in range(Hd):
        v=grid[(x,y)]; t=T.SQ[(v>>5)&7]
        px,py=ox+x*C1,oy+y*C1
        d.rectangle([px,py,px+C1-1,py+C1-1],fill=COL[t])
        if t=='fake wall':
            d.line([px+4,py+4,px+C1-5,py+C1-5],fill=(205,125,125),width=2)
            d.line([px+C1-5,py+4,px+4,py+C1-5],fill=(205,125,125),width=2)
        if t=='pit':
            d.rectangle([px+3,py+3,px+C1-4,py+C1-4],fill=(24,20,48),outline=(120,110,220),width=2)
        if (x,y) in sens and t not in ('wall','fake wall'):
            d.ellipse([px+C1//2-3,py+C1//2-3,px+C1//2+3,py+C1//2+3],outline=(90,200,255),width=2)
for x in range(0,Wd,2): d.text((ox+x*C1+4,oy+GH+4),str(x),fill=(115,117,127),font=f_c)
for y in range(0,Hd,2): d.text((ox-20,oy+y*C1+5),str(y),fill=(115,117,127),font=f_c)
d.rectangle([ox+ZX0*C1-2,oy+ZY0*C1-2,ox+(ZX1+1)*C1+1,oy+(ZY1+1)*C1+1],outline=(255,120,110),width=2)
zx,zy=ox+GW+90,120
d.text((zx,zy-26),"the 5 x 5 block of pits   x 11-18 / y 4-11",fill=(255,140,130),font=f_sec)
EFF={0:'set',1:'clr',2:'tog',3:'hold'}
for x in range(ZX0,ZX1+1):
    for y in range(ZY0,ZY1+1):
        v=grid[(x,y)]; t=T.SQ[(v>>5)&7]
        px,py=zx+(x-ZX0)*C2,zy+(y-ZY0)*C2
        d.rectangle([px,py,px+C2-1,py+C2-1],fill=COL[t])
        if t=='pit':
            d.rectangle([px+4,py+4,px+C2-5,py+C2-5],fill=(24,20,48),outline=(120,110,220),width=2)
        ss=[s for s in sens.get((x,y),[]) if t not in ('wall','fake wall')]
        if ss:
            d.text((px+5,py+4),"%d plate%s"%(len(ss),"" if len(ss)==1 else "s"),fill=(120,205,255),font=f_c)
            yy=py+18
            for s in ss[:5]:
                d.text((px+5,yy),"%s %d,%d"%(EFF[s['effect']],s['targetX'],s['targetY']),fill=(200,215,235),font=f_c)
                yy+=13
            if len(ss)>5: d.text((px+5,yy),"+%d more"%(len(ss)-5),fill=DIM,font=f_c)
for x in range(ZX0,ZX1+1): d.text((zx+(x-ZX0)*C2+32,zy+ZH+5),str(x),fill=(115,117,127),font=f_c)
for y in range(ZY0,ZY1+1): d.text((zx-22,zy+(y-ZY0)*C2+32),str(y),fill=(115,117,127),font=f_c)
ly=zy+ZH+44
d.text((zx,ly),"Level 4 in numbers",fill=FG,font=f_sec); ly+=28
from collections import Counter
cnt=Counter(T.SQ[(grid[(x,y)]>>5)&7] for x in range(Wd) for y in range(Hd))
nplate=sum(len(v) for k,v in sens.items() if T.SQ[(grid[k]>>5)&7] not in ('wall','fake wall'))
nwall=sum(len(v) for k,v in sens.items() if T.SQ[(grid[k]>>5)&7] in ('wall','fake wall'))
inblock=sum(len(v) for k,v in sens.items() if 13<=k[0]<=17 and 5<=k[1]<=9)
for line in ["  30 x 31 squares: %d wall, %d corridor, %d teleporter,"%(cnt['wall'],cnt['corridor'],cnt['teleporter']),
             "                   %d door, %d pit, %d fake wall, %d stairs"%(cnt['door'],cnt['pit'],cnt['fake wall'],cnt['stairs']),
             "  26 pits: 25 in the block at x 13-17 / y 5-9, plus one open pit at (8,25)",
             "  %d floor pressure plates on the level, %d of them inside the 5 x 5 block"%(nplate,inblock),
             "  %d wall sensors"%nwall,
             "",
             "  Every plate in the block targets a pit in the block, except one:",
             "  (15,7) SET (12,5) - the corridor square you walked in by."]:
    d.text((zx,ly),line,fill=FG if line.strip() else DIM,font=f_m); ly+=20
ly+=14
lx=zx
d.rectangle([lx+4,ly+4,lx+20,ly+20],fill=(24,20,48),outline=(120,110,220),width=2); d.text((lx+32,ly+6),"pit (all 25 in the block start closed)",fill=DIM,font=f_leg)
d.ellipse([lx+8,ly+34,lx+16,ly+42],outline=(90,200,255),width=2); d.text((lx+32,ly+32),"square carrying one or more floor pressure plates",fill=DIM,font=f_leg)
d.rectangle([lx+4,ly+58,lx+20,ly+74],fill=COL['teleporter']); d.text((lx+32,ly+60),"teleporter    ",fill=DIM,font=f_leg)
d.rectangle([lx+180,ly+58,lx+196,ly+74],fill=COL['door']); d.text((lx+208,ly+60),"door",fill=DIM,font=f_leg)
d.rectangle([lx+280,ly+58,lx+296,ly+74],fill=COL['stairs']); d.text((lx+308,ly+60),"stairs",fill=DIM,font=f_leg)
im.save("level4_pit_level.png"); print("ok",im.size,"plates",nplate,"inblock",inblock)
