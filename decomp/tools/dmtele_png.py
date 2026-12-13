#!/usr/bin/env python3
"""Per-level maps of teleporters and pits, with teleporter destination links."""
import os, math
from PIL import Image, ImageDraw, ImageFont
import dmthings as T

CELL=26; PAD=12
SQCOL={0:(40,40,46),1:(196,190,176),2:(30,26,60),3:(120,150,220),
       4:(150,96,40),5:(150,60,190),6:(96,92,90),7:(220,60,60)}
def font(sz):
    p='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
    return ImageFont.truetype(p,sz) if os.path.exists(p) else ImageFont.load_default()
def arrow(d,p0,p1,col,w=1):
    d.line([p0,p1],fill=col,width=w)
    a=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
    for s in (2.6,-2.6):
        d.line([p1,(p1[0]+7*math.cos(a+s),p1[1]+7*math.sin(a+s))],fill=col,width=w)

def main():
    B='/Users/sarnau/Downloads/Dungeon Master/Analysis/DM v1.2 English/'
    w=T.Walk(B+'files/DUNGEON.DAT', B+'files/GRAPHICS.DAT')
    MI=w.maps_info(); lvl={m['index']:m['level'] for m in MI}
    out=B+'dungeon_teleporters'; os.makedirs(out,exist_ok=True)
    sqb=lambda mi,x,y: w.d[mi['start']+x*mi['h']+y]
    per={}
    for mi,x,y,s,cell,tt,ti in w.things():
        if tt!=1: continue
        d=T.teleporter(w,ti)
        per.setdefault(mi['level'],dict(mi=mi,tel=[]))['tel'].append((x,y,d))
    f11,f12,f16=font(11),font(12),font(17)
    for m in MI:
        L=m['level']; p=per.get(L,dict(mi=m,tel=[]))
        W,H=m['w'],m['h']
        iw=max(W*CELL+2*PAD,620); ih=H*CELL+2*PAD+34+56
        img=Image.new('RGB',(iw,ih),(18,18,22)); d=ImageDraw.Draw(img)
        d.text((PAD,8),'Dungeon Master  -  level %d  -  teleporters and pits'%L,
               font=f16,fill=(235,235,235))
        oy=34
        for x in range(W):
            for y in range(H):
                s=sqb(m,x,y); sqt=s>>5
                x0,y0=PAD+x*CELL, oy+PAD+y*CELL
                d.rectangle([x0,y0,x0+CELL-1,y0+CELL-1],
                            fill=SQCOL.get(sqt,(255,0,255)),outline=(24,24,28))
                if sqt==2:   # pit
                    col=(90,150,255) if (s>>3)&1 else (60,70,120)
                    d.ellipse([x0+5,y0+5,x0+CELL-6,y0+CELL-6],
                              fill=col if (s>>3)&1 else None,
                              outline=(120,170,255),width=2)
                    if (s>>2)&1:   # invisible pit
                        d.line([(x0+6,y0+6),(x0+CELL-7,y0+CELL-7)],fill=(255,90,90))
                        d.line([(x0+CELL-7,y0+6),(x0+6,y0+CELL-7)],fill=(255,90,90))
                elif sqt==5: # teleporter
                    if not (s>>3)&1:   # closed
                        d.rectangle([x0+4,y0+4,x0+CELL-5,y0+CELL-5],outline=(90,50,120),width=2)
                    if (s>>2)&1:       # visible
                        d.ellipse([x0+10,y0+10,x0+CELL-11,y0+CELL-11],fill=(255,235,120))
        c=lambda x,y:(PAD+x*CELL+CELL//2, oy+PAD+y*CELL+CELL//2)
        for x,y,dd in p['tel']:
            tl=lvl.get(dd['targetMapIndex'])
            if tl==L:
                arrow(d,c(x,y),c(dd['targetX'],dd['targetY']),(255,150,255))
            else:
                x0,y0=PAD+x*CELL, oy+PAD+y*CELL
                d.text((x0+2,y0+CELL-12),'L%s'%tl,font=f11,fill=(120,255,180))
        ly=oy+PAD+H*CELL+8
        d.text((PAD,ly),'pit: ring = closed, filled = open, red X = invisible',
               font=f12,fill=(200,200,200)); ly+=17
        d.text((PAD,ly),'teleporter: dark outline = closed, yellow dot = visible, '
               'pink arrow = same-level target, "Ln" = target level',
               font=f12,fill=(200,200,200))
        img.save('%s/level%02d_teleporters.png'%(out,L))
    print('wrote',len(MI),'PNGs to',out)
main()
