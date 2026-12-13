#!/usr/bin/env python3
"""Per-level maps showing sensor -> target links and door mechanics."""
import os, math, struct
from PIL import Image, ImageDraw, ImageFont
import dmthings as T

CELL=26; PAD=12
SQCOL={0:(40,40,46),1:(196,190,176),2:(30,26,60),3:(120,150,220),
       4:(150,96,40),5:(150,60,190),6:(96,92,90),7:(220,60,60)}
ARROW={0:(255,225,90),1:(120,235,130),2:(120,170,255),3:(200,200,200),
       4:(255,150,60),5:(225,120,255),6:(190,190,190)}
LAUNCHER=(255,80,80); GENERATOR=(255,60,60); LOCAL=(0,255,200)

def font(sz):
    p='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
    return ImageFont.truetype(p,sz) if os.path.exists(p) else ImageFont.load_default()

def arrow(d,p0,p1,col):
    d.line([p0,p1],fill=col,width=1)
    a=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
    for s in (2.6,-2.6):
        d.line([p1,(p1[0]+7*math.cos(a+s),p1[1]+7*math.sin(a+s))],fill=col,width=1)

def main():
    B='/Users/sarnau/Downloads/Dungeon Master/Analysis/DM v1.2 English/'
    w=T.Walk(B+'files/DUNGEON.DAT', B+'files/GRAPHICS.DAT')
    out=B+'dungeon_targets'; os.makedirs(out,exist_ok=True)
    LAUNCH={7,8,9,10,14,15}; NOTW={0,18,127}
    per={}
    for mi,x,y,s,cell,tt,ti in w.things():
        p=per.setdefault(mi['level'],dict(mi=mi,links=[],marks=[],doors={}))
        sqt=s>>5
        if tt==3:
            d=w.sensor(ti); wall=sqt in (0,6)
            if wall and d['type'] in LAUNCH: p['marks'].append((x,y,LAUNCHER))
            elif (not wall) and d['type']==6: p['marks'].append((x,y,GENERATOR))
            elif (wall and d['type'] in NOTW) or ((not wall) and d['type']==0): pass
            elif d['localEffect']: p['marks'].append((x,y,LOCAL))
            else:
                tx,ty=d['targetX'],d['targetY']
                if tx<mi['w'] and ty<mi['h']:
                    tsq=w.d[mi['start']+tx*mi['h']+ty]>>5
                    p['links'].append((x,y,tx,ty,tsq))
        elif tt==0:
            p['doors'][(x,y)]=T.door(w,ti)
    f12,f16=font(12),font(17)
    for lv in sorted(per):
        p=per[lv]; mi=p['mi']; W,H=mi['w'],mi['h']
        iw=max(W*CELL+2*PAD,620); ih=H*CELL+2*PAD+34+70
        img=Image.new('RGB',(iw,ih),(18,18,22)); d=ImageDraw.Draw(img)
        d.text((PAD,8),'Dungeon Master  -  level %d  -  sensor targets and doors'%lv,
               font=f16,fill=(235,235,235))
        oy=34
        for x in range(W):
            for y in range(H):
                sqt=w.d[mi['start']+x*mi['h']+y]>>5
                x0,y0=PAD+x*CELL, oy+PAD+y*CELL
                d.rectangle([x0,y0,x0+CELL-1,y0+CELL-1],
                            fill=SQCOL.get(sqt,(255,0,255)),outline=(24,24,28))
        c=lambda x,y:(PAD+x*CELL+CELL//2, oy+PAD+y*CELL+CELL//2)
        for x,y,tx,ty,tsq in p['links']:
            arrow(d,c(x,y),c(tx,ty),ARROW.get(tsq,(255,255,255)))
        for x,y,col in p['marks']:
            x0,y0=PAD+x*CELL, oy+PAD+y*CELL
            d.ellipse([x0+9,y0+9,x0+CELL-10,y0+CELL-10],fill=col,outline=(15,15,15))
        for (x,y),D in p['doors'].items():
            x0,y0=PAD+x*CELL, oy+PAD+y*CELL
            st=w.d[mi['start']+x*mi['h']+y]&7
            box=[x0+3,y0+CELL//2-2,x0+CELL-4,y0+CELL//2+2] if not D['vertical'] \
                else [x0+CELL//2-2,y0+3,x0+CELL//2+2,y0+CELL-4]
            d.rectangle(box,fill=(60,255,120) if st==0 else (255,255,255))
            if D['button']: d.ellipse([x0+1,y0+1,x0+5,y0+5],fill=(255,220,0))
            if D['magicDestructible'] or D['meleeDestructible']:
                d.ellipse([x0+CELL-6,y0+1,x0+CELL-2,y0+5],fill=(255,80,80))
        ly=oy+PAD+H*CELL+8
        d.text((PAD,ly),'arrow = sensor -> its remote target square, coloured by target type',
               font=f12,fill=(200,200,200)); ly+=17
        items=[('door',ARROW[4]),('teleporter',ARROW[5]),('pit',ARROW[2]),
               ('fake wall',ARROW[6]),('wall',ARROW[0]),('corridor',ARROW[1])]
        for i,(nm,col) in enumerate(items):
            cx=PAD+(i%6)*100; d.line([(cx,ly+7),(cx+16,ly+7)],fill=col,width=2)
            d.text((cx+20,ly),nm,font=f12,fill=(200,200,200))
        ly+=17
        for i,(nm,col) in enumerate([('launcher',LAUNCHER),('generator',GENERATOR),
                                     ('local effect',LOCAL)]):
            cx=PAD+i*130; d.ellipse([cx,ly+3,cx+9,ly+12],fill=col)
            d.text((cx+14,ly),nm,font=f12,fill=(200,200,200))
        cx=PAD+400; d.rectangle([cx,ly+5,cx+14,ly+9],fill=(255,255,255))
        d.text((cx+18,ly),'door (green = open)',font=f12,fill=(200,200,200))
        img.save('%s/level%02d_targets.png'%(out,lv))
    print('wrote',len(per),'PNGs to',out)
main()
