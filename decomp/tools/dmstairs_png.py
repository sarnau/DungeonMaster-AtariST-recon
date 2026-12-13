#!/usr/bin/env python3
"""Per-level maps of stairs and fake walls."""
import os
from PIL import Image, ImageDraw, ImageFont
import dmthings as T

CELL=26; PAD=12
SQCOL={0:(40,40,46),1:(196,190,176),2:(30,26,60),3:(70,90,140),
       4:(150,96,40),5:(80,45,100),6:(96,92,90),7:(220,60,60)}
def font(sz):
    p='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
    return ImageFont.truetype(p,sz) if os.path.exists(p) else ImageFont.load_default()

def main():
    B='/Users/sarnau/Downloads/Dungeon Master/Analysis/DM v1.2 English/'
    w=T.Walk(B+'files/DUNGEON.DAT', B+'files/GRAPHICS.DAT')
    MI=w.maps_info()
    for m,raw in zip(MI,w.maps): m['offx'],m['offy']=raw[6],raw[7]
    sqb=lambda m,x,y: w.d[m['start']+x*m['h']+y]
    def dest(m,x,y,delta):
        gx,gy=m['offx']+x,m['offy']+y; nl=m['level']+delta
        for t in MI:
            if t['level']==nl and t['offx']<=gx<t['offx']+t['w'] and t['offy']<=gy<t['offy']+t['h']:
                return t['level']
        return None
    out=B+'dungeon_stairs'; os.makedirs(out,exist_ok=True)
    f11,f12,f16=font(11),font(12),font(17)
    for m in MI:
        W,H=m['w'],m['h']
        iw=max(W*CELL+2*PAD,620); ih=H*CELL+2*PAD+34+56
        img=Image.new('RGB',(iw,ih),(18,18,22)); d=ImageDraw.Draw(img)
        d.text((PAD,8),'Dungeon Master  -  level %d  -  stairs and fake walls'%m['level'],
               font=f16,fill=(235,235,235))
        oy=34
        for x in range(W):
            for y in range(H):
                s=sqb(m,x,y); sqt=s>>5
                x0,y0=PAD+x*CELL, oy+PAD+y*CELL
                d.rectangle([x0,y0,x0+CELL-1,y0+CELL-1],
                            fill=SQCOL.get(sqt,(255,0,255)),outline=(24,24,28))
                if sqt==3:
                    up=(s>>2)&1
                    cx,cy=x0+CELL//2, y0+CELL//2
                    col=(120,255,180) if up else (255,190,90)
                    pts=[(cx,cy-8),(cx-7,cy+5),(cx+7,cy+5)] if up else \
                        [(cx,cy+8),(cx-7,cy-5),(cx+7,cy-5)]
                    d.polygon(pts,fill=col,outline=(20,20,20))
                    if (s>>3)&1:  # north-south oriented
                        d.line([(x0+CELL//2,y0+1),(x0+CELL//2,y0+4)],fill=(255,255,255))
                        d.line([(x0+CELL//2,y0+CELL-5),(x0+CELL//2,y0+CELL-2)],fill=(255,255,255))
                    else:
                        d.line([(x0+1,y0+CELL//2),(x0+4,y0+CELL//2)],fill=(255,255,255))
                        d.line([(x0+CELL-5,y0+CELL//2),(x0+CELL-2,y0+CELL//2)],fill=(255,255,255))
                    dl=dest(m,x,y,-1 if up else 1)
                    if dl is not None: d.text((x0+1,y0+CELL-12),'L%d'%dl,font=f11,fill=(230,230,230))
                elif sqt==6:
                    col=(150,220,255) if (s>>2)&1 else (200,120,255) if s&1 else (170,165,160)
                    d.rectangle([x0+4,y0+4,x0+CELL-5,y0+CELL-5],outline=col,width=2)
                    if (s>>2)&1: d.rectangle([x0+8,y0+8,x0+CELL-9,y0+CELL-9],fill=col)
                    if s&1: d.text((x0+8,y0+7),'i',font=f12,fill=(255,255,255))
        ly=oy+PAD+H*CELL+8
        d.text((PAD,ly),'stairs: green up-triangle = up, orange down-triangle = down, '
               'ticks show orientation, "Ln" = level reached',font=f12,fill=(200,200,200))
        ly+=17
        d.text((PAD,ly),'fake wall: grey outline = closed, filled blue = open, '
               'purple "i" = imaginary (walk straight through)',font=f12,fill=(200,200,200))
        img.save('%s/level%02d_stairs.png'%(out,m['level']))
    print('wrote',len(MI),'PNGs to',out)
main()
