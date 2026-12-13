import sys, os, csv, struct, math
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
V=[("v1.0","DM v1.0 English 1987-12-11","1987-12-11"),("v1.1","DM v1.1 English","1988-01-08")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"),os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
LEVEL=11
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
def snap(s):
    w=W[s]; mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
    g={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(mi['w']) for y in range(mi['h'])}
    th={}
    for m2,x,y,sq,cell,tt,ti in w.things():
        if m2['level']==LEVEL: th.setdefault((x,y),[]).append((cell,tt,ti))
    return mi,g,th
S={s:snap(s) for s,_,_ in V}
mi=S["v1.1"][0]; Wd,Hd=mi['w'],mi['h']
ZX0,ZX1,ZY0,ZY1=20,28,9,13
CHANGED={(23,11)}
items,st,un=read_dat("DM v1.1 English/files/GRAPHICS.DAT")
pal=palettes_from_item562(items,st,un)[0]
def gfx(i,transp=None,scale=1):
    gg=items[i] if st[i]==un[i] else lzw_decompress(items[i],un[i])
    ww,hh,stride,px,_=expand(gg)
    im=Image.new('RGBA',(ww,hh),(0,0,0,0)); p=im.load()
    for y in range(hh):
        for x in range(ww):
            c=px[y*stride+x]
            p[x,y]=(0,0,0,0) if (transp is not None and c==transp) else st_to_rgb(pal[c])+(255,)
    return im.resize((ww*scale,hh*scale),Image.NEAREST) if scale>1 else im
C1=22; C2=72
GW,GH=Wd*C1,Hd*C1
ZW,ZH=(ZX1-ZX0+1)*C2,(ZY1-ZY0+1)*C2
f_t=F(30,True); f_sec=F(20,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_z=F(13,True); f_m=F(13,mono=True)
IMW=max(GW+ZW+180, 1500); IMH=150+max(GH+60, 2*(ZH+76)+560)
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 11 - a fake wall became a door",fill=FG,font=f_t)
d.text((40,64),"32 x 31 squares. One square changed in v1.1, and it is the only change to the level in any release.",fill=DIM,font=f_s)
ox,oy=44,120
g=S["v1.1"][1]; th=S["v1.1"][2]
for x in range(Wd):
    for y in range(Hd):
        v=g[(x,y)]; t=T.SQ[(v>>5)&7]
        px,py=ox+x*C1,oy+y*C1
        d.rectangle([px,py,px+C1-1,py+C1-1],fill=COL[t])
        if t=='fake wall':
            d.line([px+4,py+4,px+C1-5,py+C1-5],fill=(205,125,125),width=2)
            d.line([px+C1-5,py+4,px+4,py+C1-5],fill=(205,125,125),width=2)
        if any(tt==4 for c,tt,ti in th.get((x,y),[])):
            d.rectangle([px+2,py+2,px+C1-3,py+C1-3],fill=(190,60,55))
        if (x,y) in CHANGED: d.rectangle([px,py,px+C1-1,py+C1-1],outline=CHG,width=3)
for x in range(0,Wd,2): d.text((ox+x*C1+3,oy+GH+4),str(x),fill=(115,117,127),font=f_c)
for y in range(0,Hd,2): d.text((ox-20,oy+y*C1+5),str(y),fill=(115,117,127),font=f_c)
d.rectangle([ox+ZX0*C1-2,oy+ZY0*C1-2,ox+(ZX1+1)*C1+1,oy+(ZY1+1)*C1+1],outline=(255,120,110),width=2)
zx=ox+GW+80; zy=120
TARGETS=[(27,11),(21,11),(23,11),(24,12),(25,11)]
for k,(s,_,dt) in enumerate(V):
    gg=S[s][1]; tt2=S[s][2]
    oyy=zy+k*(ZH+76)
    d.text((zx,oyy-26),"%s   %s      x %d-%d / y %d-%d"%(s,dt,ZX0,ZX1,ZY0,ZY1),fill=ACC,font=f_sec)
    for x in range(ZX0,ZX1+1):
        for y in range(ZY0,ZY1+1):
            v=gg[(x,y)]; t=T.SQ[(v>>5)&7]
            px,py=zx+(x-ZX0)*C2,oyy+(y-ZY0)*C2
            d.rectangle([px,py,px+C2-1,py+C2-1],fill=COL[t])
            if t=='fake wall':
                d.line([px+8,py+8,px+C2-9,py+C2-9],fill=(210,130,130),width=3)
                d.line([px+C2-9,py+8,px+8,py+C2-9],fill=(210,130,130),width=3)
                d.text((px+6,py+4),"fake wall",fill=(230,170,170),font=f_c)
            if t=='door':
                dd=[T.door(W[s],ti) for c,ttt,ti in tt2.get((x,y),[]) if ttt==0]
                if dd:
                    d.text((px+5,py+4),"door",fill=(60,40,15),font=f_z)
                    d.text((px+5,py+20),"set%d orn%d"%(dd[0]['doorSet'],dd[0]['ornamentOrdinal']),fill=(60,40,15),font=f_c)
                    if dd[0]['button']: d.text((px+5,py+34),"button",fill=(60,40,15),font=f_c)
            if (x,y)==(24,11):
                d.rectangle([px+5,py+5,px+C2-6,py+C2-6],outline=(90,200,255),width=3)
                d.text((px+8,py+10),"plate",fill=(120,205,255),font=f_z)
                d.text((px+8,py+26),"5 x set",fill=(120,205,255),font=f_c)
            if any(t3==4 for c,t3,ti in tt2.get((x,y),[])):
                d.rectangle([px+3,py+3,px+C2-4,py+C2-4],fill=(190,60,55))
            if (x,y) in CHANGED: d.rectangle([px,py,px+C2-1,py+C2-1],outline=CHG,width=4)
    # arrows from the plate
    ax,ay=zx+(24-ZX0)*C2+C2//2, oyy+(11-ZY0)*C2+C2//2
    for (tx2,ty2) in TARGETS:
        bx,by=zx+(tx2-ZX0)*C2+C2//2, oyy+(ty2-ZY0)*C2+C2//2
        dxx,dyy=bx-ax,by-ay; L=math.hypot(dxx,dyy)
        if L==0: continue
        ux,uy=dxx/L,dyy/L
        sxp,syp=ax+ux*26,ay+uy*26; exp_,eyp=bx-ux*26,by-uy*26
        d.line([sxp,syp,exp_,eyp],fill=(120,205,255),width=3)
        d.polygon([(exp_,eyp),(exp_-ux*10-uy*6,eyp-uy*10+ux*6),(exp_-ux*10+uy*6,eyp-uy*10-ux*6)],fill=(120,205,255))
    for x in range(ZX0,ZX1+1): d.text((zx+(x-ZX0)*C2+28,oyy+ZH+4),str(x),fill=(115,117,127),font=f_c)
    for y in range(ZY0,ZY1+1): d.text((zx-22,oyy+(y-ZY0)*C2+28),str(y),fill=(115,117,127),font=f_c)
ly=zy+2*(ZH+76)+20
d.text((zx,ly),"The pressure plate at (24,11)",fill=FG,font=f_sec); ly+=30
for l,c in [("Five type 3 (party) sensors on one square, every one effect SET:",DIM),
            ("",DIM),
            ("   -> (21,11)  group generator, spawns at (24,16)",FG),
            ("   -> (27,11)  group generator, spawns at (24,16)",FG),
            ("   -> (24,12)  door, set1 orn4, button",FG),
            ("   -> (25,11)  door, set0 orn4, button",FG),
            ("   -> (23,11)  fake wall  ->  door, set0 orn4, button",CHG),
            ("",DIM),
            ("SET opens a fake wall (MASK0x0004_FAKEWALL_OPEN) and it also opens a door",DIM),
            ("(TIMELINE.C F244: SET returns early only if the door is already open), so",DIM),
            ("the plate does the same job either way. What changed is what the player",DIM),
            ("sees: an invisible passage west became a visible door matching the one",DIM),
            ("east at (25,11) exactly - same set, same ornament, same button.",DIM),
            ("",DIM),
            ("The wall at (25,10) carries TEXT 123: COWARDS WILL BE HUNTED DOWN AND KILLED.",DIM)]:
    d.text((zx,ly),l,fill=c,font=f_m if l.startswith("   ") else f_leg); ly+=20
ly+=14
lx=zx
d.rectangle([lx,ly,lx+20,ly+20],fill=COL['door']); d.text((lx+30,ly+3),"door",fill=DIM,font=f_leg)
d.rectangle([lx+120,ly,lx+140,ly+20],fill=COL['fake wall'])
d.line([lx+124,ly+4,lx+136,ly+16],fill=(210,130,130),width=2); d.line([lx+136,ly+4,lx+124,ly+16],fill=(210,130,130),width=2)
d.text((lx+150,ly+3),"fake wall",fill=DIM,font=f_leg)
d.rectangle([lx+280,ly,lx+300,ly+20],fill=(190,60,55)); d.text((lx+310,ly+3),"creature group",fill=DIM,font=f_leg)
d.rectangle([lx+440,ly+2,lx+458,ly+18],outline=(90,200,255),width=3); d.text((lx+468,ly+3),"pressure plate",fill=DIM,font=f_leg)
d.rectangle([lx,ly+30,lx+20,ly+50],outline=CHG,width=3); d.text((lx+30,ly+33),"changed in v1.1",fill=DIM,font=f_leg)
im.save("level11_fakewall_to_door.png"); print("ok",im.size)
