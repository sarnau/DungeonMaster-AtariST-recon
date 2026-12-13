import sys, os, csv, struct
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from PIL import Image, ImageDraw, ImageFont
V=[("v1.0a","DM v1.0 English 1987-12-08","1987-12-08"),("v1.0b","DM v1.0 English 1987-12-11","1987-12-11"),
   ("v1.1","DM v1.1 English","1988-01-08"),("v1.2","DM v1.2 English","1988-03-01")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"), os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(226,226,232); DIM=(132,134,144); ACC=(255,205,110); CHG=(255,215,80)
COL={'wall':(46,44,42),'corridor':(176,170,158),'pit':(40,36,70),'stairs':(110,140,215),
     'door':(198,140,60),'teleporter':(140,90,200),'fake wall':(96,90,86),'?7':(220,60,60)}
w=W["v1.2"]; mi=[m for m in w.maps_info() if m['level']==0][0]
Wd,Hd=mi['w'],mi['h']
grid={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(Wd) for y in range(Hd)}
mirrors={}; texts=set()
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=0: continue
    if tt==3:
        s=w.sensor(ti)
        if s['type']==127: mirrors[(x,y)]=(s['data'],cell)
    if tt==2: texts.add((x,y))
party=struct.unpack_from('>H', w.d, 8)[0]
px0,py0,pdir=party&0x1F,(party>>5)&0x1F,(party>>10)&3   # DUNGEON_HEADER.InitialPartyLocation: X 4-0, Y 9-5, Direction 11-10
rows=list(csv.DictReader(open("hall_of_champions_kits.csv")))
CHANGED={11,20}
CELL=40; GW,GH=Wd*CELL,Hd*CELL
f_t=F(30,True); f_sec=F(20,True); f_s=F(14); f_leg=F(13); f_c=F(13,True); f_m=F(13,mono=True)
d0=ImageDraw.Draw(Image.new('RGB',(4,4)))
tabw=int(max(d0.textlength("%-3s %-8s %-9s %-19s %s"%(r['portrait'],"(%s,%s)"%(r['mirrorX'],r['mirrorY']),r['name'],r['title'],r['items_v1.2'] or "(nothing)"),font=f_m) for r in rows))+40
IMW=max(GW+120+tabw+60, 1500); IMH=150+max(GH+60, 40+len(rows)*20+460)
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 0 - the Hall of Champions",fill=FG,font=f_t)
d.text((40,64),"19 x 19 squares. Not one square byte on this level changes in any of the four English releases, and only two of the 24 mirrors ever change what they hold.",fill=DIM,font=f_s)
ox,oy=44,120
for x in range(Wd):
    for y in range(Hd):
        sq=grid[(x,y)]; t=T.SQ[(sq>>5)&7]
        pxx,pyy=ox+x*CELL,oy+y*CELL
        d.rectangle([pxx,pyy,pxx+CELL-1,pyy+CELL-1],fill=COL[t])
        if (x,y) in mirrors:
            pid,cell=mirrors[(x,y)]
            col=CHG if pid in CHANGED else (170,150,230)
            d.rectangle([pxx+2,pyy+2,pxx+CELL-3,pyy+CELL-3],fill=(88,80,120),outline=col,width=3)
            t2=str(pid); tw=d.textlength(t2,font=f_c)
            d.text((pxx+CELL/2-tw/2,pyy+CELL/2-8),t2,fill=(240,235,250),font=f_c)
        elif (x,y) in texts:
            d.ellipse([pxx+CELL//2-4,pyy+CELL//2-4,pxx+CELL//2+4,pyy+CELL//2+4],fill=(120,170,120))
        if (x,y)==(px0,py0):
            d.rectangle([pxx+6,pyy+6,pxx+CELL-7,pyy+CELL-7],outline=(90,200,255),width=3)
for x in range(Wd): d.text((ox+x*CELL+13,oy+GH+5),str(x),fill=(115,117,127),font=f_leg)
for y in range(Hd): d.text((ox-22,oy+y*CELL+12),str(y),fill=(115,117,127),font=f_leg)
tx=ox+GW+60; ty=120
d.text((tx,ty),"The 24 mirrors and what each champion starts with",fill=FG,font=f_sec); ty+=30
d.text((tx,ty),"  #  mirror   name      title               starting equipment",fill=ACC,font=f_m); ty+=20
d.line([(tx,ty),(tx+tabw,ty)],fill=(64,64,74)); ty+=6
for r in rows:
    pid=int(r['portrait'])
    txt="%-3s %-8s %-9s %-19s %s"%(pid,"(%s,%s)"%(r['mirrorX'],r['mirrorY']),r['name'],r['title'],r['items_v1.2'] or "(nothing)")
    d.text((tx,ty),txt,fill=CHG if pid in CHANGED else FG,font=f_m); ty+=20
ty+=24
d.text((tx,ty),"The only two that ever changed",fill=FG,font=f_sec); ty+=30
for pid in (20,11):
    r=[q for q in rows if int(q['portrait'])==pid][0]
    d.text((tx,ty),"  %s  %s %s   mirror (%s,%s)"%(pid,r['name'],r['title'],r['mirrorX'],r['mirrorY']),fill=ACC,font=f_m); ty+=20
    for lab,key in (("1987-12-08","items_v1.0a"),("1987-12-11","items_v1.0b"),("1988-01-08","items_v1.1"),("1988-03-01","items_v1.2")):
        prev=None
        val=r[key] or "(nothing)"
        d.text((tx+20,ty),"%-12s %s"%(lab,val),fill=FG,font=f_m); ty+=20
    ty+=10
ty+=6
d.rectangle([tx,ty,tx+20,ty+20],fill=(88,80,120),outline=(170,150,230),width=3); d.text((tx+30,ty+3),"mirror; the number is the portrait index the sensor carries",fill=DIM,font=f_leg)
d.ellipse([tx+6,ty+34,tx+14,ty+42],fill=(120,170,120)); d.text((tx+30,ty+31),"the invisible TEXT thing holding that champion's name and statistics",fill=DIM,font=f_leg)
d.rectangle([tx+4,ty+60,tx+16,ty+72],outline=(90,200,255),width=3); d.text((tx+30,ty+59),"where the party starts - (%d,%d) facing %s"%(px0,py0,["north","east","south","west"][pdir]),fill=DIM,font=f_leg)
d.rectangle([tx,ty+86,tx+20,ty+106],fill=(88,80,120),outline=CHG,width=3); d.text((tx+30,ty+89),"changed at some point between 1987-12-08 and 1988-03-01",fill=DIM,font=f_leg)
im.save("level0_hall_of_champions.png"); print("ok",im.size)
