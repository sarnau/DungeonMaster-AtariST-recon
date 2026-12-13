import sys, os, csv, struct
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext
from dmgfx import read_dat, lzw_decompress, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
A,B=("v1.0","DM v1.0 English 1987-12-11"),("v1.1","DM v1.1 English")
W={A[0]:T.Walk(os.path.join(A[1],"files","DUNGEON.DAT"),os.path.join(A[1],"files","GRAPHICS.DAT")),
   B[0]:T.Walk(os.path.join(B[1],"files","DUNGEON.DAT"),os.path.join(B[1],"files","GRAPHICS.DAT"))}
LEVEL=7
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
items,st,un=read_dat(os.path.join(B[1],"files","GRAPHICS.DAT"))
pal=palettes_from_item562(items,st,un)[0]
def icon(idx,scale=2):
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
S={s:snap(s) for s in W}
mi=S["v1.1"][0]; Wd,Hd=mi['w'],mi['h']
CHANGED={(6,17),(16,25),(30,21)}
KIND={5:'weapon',6:'armour',7:'scroll',8:'potion',9:'container',10:'junk'}
CELL=24; GW,GH=Wd*CELL,Hd*CELL
f_t=F(30,True); f_sec=F(20,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_m=F(13,mono=True)
IMW=GW+760; IMH=150+max(GH+60,860)
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 7 - three squares changed in v1.1",fill=FG,font=f_t)
d.text((40,64),"32 x 32 squares. Not one square byte differs across the four English releases; three squares changed their contents, all in the same v1.1 pass.",fill=DIM,font=f_s)
ox,oy=44,120
g=S["v1.1"][1]; th=S["v1.1"][2]
for x in range(Wd):
    for y in range(Hd):
        v=g[(x,y)]; t=T.SQ[(v>>5)&7]
        px,py=ox+x*CELL,oy+y*CELL
        d.rectangle([px,py,px+CELL-1,py+CELL-1],fill=COL[t])
        if t=='fake wall':
            d.line([px+4,py+4,px+CELL-5,py+CELL-5],fill=(205,125,125),width=2)
            d.line([px+CELL-5,py+4,px+4,py+CELL-5],fill=(205,125,125),width=2)
        objs=sum(1 for c,tt,ti in th.get((x,y),[]) if tt in KIND)
        sen=sum(1 for c,tt,ti in th.get((x,y),[]) if tt==3)
        grp=any(tt==4 for c,tt,ti in th.get((x,y),[]))
        if grp: d.rectangle([px+2,py+2,px+CELL-3,py+CELL-3],fill=(190,60,55))
        elif objs: d.ellipse([px+CELL//2-4,py+CELL//2-4,px+CELL//2+4,py+CELL//2+4],fill=(90,195,255))
        elif sen: d.ellipse([px+CELL//2-3,py+CELL//2-3,px+CELL//2+3,py+CELL//2+3],outline=(110,190,240),width=2)
        if (x,y) in CHANGED:
            d.rectangle([px,py,px+CELL-1,py+CELL-1],outline=CHG,width=3)
for x in range(0,Wd,2): d.text((ox+x*CELL+4,oy+GH+4),str(x),fill=(115,117,127),font=f_c)
for y in range(0,Hd,2): d.text((ox-20,oy+y*CELL+5),str(y),fill=(115,117,127),font=f_c)
tx=ox+GW+60; ty=120
def blk(title,lines,ic=None):
    global ty
    d.text((tx,ty),title,fill=ACC,font=f_sec); ty+=28
    if ic:
        for nm,idx,note,col in ic:
            im.paste(icon(idx,2).convert('RGB'),(tx+4,ty),icon(idx,2))
            d.text((tx+46,ty+2),nm,fill=col,font=f_m)
            if note: d.text((tx+46,ty+18),note,fill=col,font=f_leg)
            ty+=40
        ty+=4
    for l,c in lines:
        d.text((tx,ty),l,fill=c,font=f_m if l.startswith("  ") else f_leg); ty+=19
    ty+=22
blk("(6,17)   a corridor in the north-west",
    [("Three objects lay on this square. v1.1 removed one of them.",DIM),
     ("",DIM),
     ("  1987-12-11   FUL BOMB (128), EYE OF TIME, RABBIT'S FOOT",FG),
     ("  1988-01-08   FUL BOMB (128), RABBIT'S FOOT",FG),
     ("",DIM),
     ("That leaves one Eye of Time in the whole dungeon.",DIM)],
    ic=[("FUL BOMB",167,"stays",FG),("EYE OF TIME",16,"removed in v1.1",CHG),("RABBIT'S FOOT",137,"stays",FG)])
blk("(30,21)  two dud bombs",
    [("A thrown Ful Bomb makes a Fireball explosion whose attack is exactly",DIM),
     ("the potion's Power (PROJEXPL.C:334 and :437). These two were 0.",DIM),
     ("",DIM),
     ("  1987-12-11   FUL BOMB power 0,   FUL BOMB power 0",CHG),
     ("  1988-01-08   FUL BOMB power 120, FUL BOMB power 120",FG),
     ("",DIM),
     ("They were the only two of the eleven placed Ful Bombs at 0; the rest",DIM),
     ("range from 128 to 255. After v1.1 the only Power-0 potions left in the",DIM),
     ("dungeon are 14 Empty Flasks and 3 Water Flasks, where Power is unused.",DIM)])
blk("(16,25)  a wall lever",
    [("Two ornament-click sensors on cell 1. The first, whose effect is local,",DIM),
     ("changed its wall ornament ordinal; the second, which toggles the",DIM),
     ("teleporter at (15,24), is untouched.",DIM),
     ("",DIM),
     ("  1987-12-11   set, local, ornament 5   /   toggle (15,24), ornament 8",FG),
     ("  1988-01-08   set, local, ornament 4   /   toggle (15,24), ornament 8",FG)])
lx=tx
d.rectangle([lx,ty,lx+20,ty+20],outline=CHG,width=3); d.text((lx+30,ty+3),"changed in v1.1",fill=DIM,font=f_leg)
d.ellipse([lx+6,ty+32,lx+14,ty+40],fill=(90,195,255)); d.text((lx+30,ty+30),"object(s) on the floor",fill=DIM,font=f_leg)
d.ellipse([lx+6,ty+58,lx+14,ty+66],outline=(110,190,240),width=2); d.text((lx+30,ty+56),"sensor",fill=DIM,font=f_leg)
d.rectangle([lx,ty+82,lx+20,ty+102],fill=(190,60,55)); d.text((lx+30,ty+85),"creature group",fill=DIM,font=f_leg)
im.save("level7_changes.png"); print("ok",im.size)
