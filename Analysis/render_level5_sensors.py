import sys, os, math
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from PIL import Image, ImageDraw, ImageFont
V=[("v1.0","DM v1.0 English 1987-12-11","1987-12-11"),("v1.1","DM v1.1 English","1988-01-08")]
W={s:T.Walk(os.path.join(p,"files","DUNGEON.DAT"),os.path.join(p,"files","GRAPHICS.DAT")) for s,p,_ in V}
LEVEL=5; X0,X1,Y0,Y1=2,10,13,24
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(226,226,232); DIM=(132,134,144); ACC=(255,205,110); CHG=(255,215,80)
NEW=(120,205,255); OLD=(150,150,160)
COL={'wall':(46,44,42),'corridor':(176,170,158),'pit':(44,40,78),'stairs':(110,140,215),
     'door':(198,140,60),'teleporter':(140,90,200),'fake wall':(96,90,86),'?7':(220,60,60)}
def snap(s):
    w=W[s]; mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
    g={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(mi['w']) for y in range(mi['h'])}
    sen={}; grp={}
    for m2,x,y,sq,cell,tt,ti in w.things():
        if m2['level']!=LEVEL: continue
        if tt==3: sen.setdefault((x,y),[]).append((cell,w.sensor(ti),T.SQ[(sq>>5)&7]))
        if tt==4: grp[(x,y)]=w.group(ti)
    return mi,g,sen,grp
S={s:snap(s) for s,_,_ in V}
NEWSQ={(4,15),(6,15),(8,15)}
C=76; GW,GH=(X1-X0+1)*C,(Y1-Y0+1)*C
f_t=F(30,True); f_sec=F(20,True); f_s=F(14); f_leg=F(13); f_c=F(11,True); f_z=F(13,True); f_m=F(13,mono=True)
IMW=2*GW+180; IMH=150+GH+430
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level 5 - the four sensors v1.1 added",fill=FG,font=f_t)
d.text((40,64),"Level 5 carries 84 sensors in both 1.0 builds and 88 from v1.1 on. The four new ones sit on three squares; no sensor on the level was ever edited or removed.",fill=DIM,font=f_s)
oy=126
for k,(s,_,dt) in enumerate(V):
    mi,g,sen,grp=S[s]; ox=44+k*(GW+90)
    d.text((ox,oy-26),"%s   %s"%(s,dt),fill=ACC,font=f_sec)
    for x in range(X0,X1+1):
        for y in range(Y0,Y1+1):
            v=g[(x,y)]; t=T.SQ[(v>>5)&7]
            px,py=ox+(x-X0)*C,oy+(y-Y0)*C
            d.rectangle([px,py,px+C-1,py+C-1],fill=COL[t])
            if t=='fake wall':
                d.line([px+9,py+9,px+C-10,py+C-10],fill=(210,130,130),width=3)
                d.line([px+C-10,py+9,px+9,py+C-10],fill=(210,130,130),width=3)
                d.text((px+5,py+4),"fake wall",fill=(235,175,175),font=f_c)
            if t=='door': d.text((px+5,py+4),"door",fill=(60,40,15),font=f_z)
            if t=='stairs': d.text((px+5,py+4),"stairs",fill=(20,30,60),font=f_c)
            if t=='teleporter': d.text((px+3,py+4),"telepor",fill=(240,225,255),font=f_c)
            if (x,y) in grp:
                gg=grp[(x,y)]
                d.rectangle([px+3,py+3,px+C-4,py+C-4],fill=(190,60,55))
                d.text((px+6,py+C//2-14),"%d"%gg['count'],fill=(255,240,235),font=F(20,True))
                d.text((px+24,py+C//2-8),"Skeleton",fill=(255,225,220),font=f_c)
            for cell,sn,sqt in sen.get((x,y),[]):
                isnew=(x,y) in NEWSQ
                col=NEW if isnew else OLD
                if sqt in ('wall','fake wall'):
                    d.ellipse([px+C-22,py+C-22,px+C-6,py+C-6],outline=col,width=3)
                else:
                    d.rectangle([px+5,py+5,px+C-6,py+C-6],outline=col,width=3)
            if (x,y) in NEWSQ and s=="v1.1":
                d.rectangle([px,py,px+C-1,py+C-1],outline=CHG,width=4)
            if (x,y)==(4,14):
                d.text((px+4,py+C-18),"lever",fill=OLD,font=f_c)
            if (x,y)==(8,15) and s=="v1.1":
                d.text((px+4,py+C-18),"lever",fill=NEW,font=f_c)
            if (x,y) in ((4,15),(6,15)) and s=="v1.1":
                d.text((px+4,py+C-18),"plate",fill=NEW,font=f_c)
    if s=="v1.1":
        for (sx,sy),(tx2,ty2) in (((4,15),(5,22)),((6,15),(5,18)),((8,15),(5,15))):
            ax,ay=ox+(sx-X0)*C+C//2, oy+(sy-Y0)*C+C//2
            bx,by=ox+(tx2-X0)*C+C//2, oy+(ty2-Y0)*C+C//2
            dxx,dyy=bx-ax,by-ay; L=math.hypot(dxx,dyy) or 1
            ux,uy=dxx/L,dyy/L
            s1,s2=ax+ux*30,ay+uy*30; e1,e2=bx-ux*30,by-uy*30
            d.line([s1,s2,e1,e2],fill=NEW,width=3)
            d.polygon([(e1,e2),(e1-ux*12-uy*7,e2-uy*12+ux*7),(e1-ux*12+uy*7,e2-uy*12-ux*7)],fill=NEW)
    for x in range(X0,X1+1): d.text((ox+(x-X0)*C+32,oy+GH+4),str(x),fill=(115,117,127),font=f_c)
    for y in range(Y0,Y1+1): d.text((ox-22,oy+(y-Y0)*C+32),str(y),fill=(115,117,127),font=f_c)
ly=oy+GH+44
d.text((44,ly),"The four new sensors",fill=FG,font=f_sec); ly+=30
for l,c in [("  (4,15) cell0  corridor   type 3  party        SET    val 1  -> (5,22)              opens the southern fake wall",NEW),
            ("  (6,15) cell0  corridor   type 3  party        SET    val 1  -> (5,18)              opens the northern fake wall",NEW),
            ("  (8,15) cell3  wall       type 1  ornament click SET  val 1  local, ornament 5      rotates this square's own sensor list",NEW),
            ("  (8,15) cell3  wall       type 1  ornament click TOGGLE val 1 -> (5,15) audible orn11  works the door at (5,15)",NEW),
            ("",DIM),
            ("A.Value is a delay in game ticks - Time = GameTime + Value - so val 1 means the effect lands on the next tick.",DIM),
            ("SET on a fake wall opens it. TOGGLE on a door opens a closed one and closes an open one (TIMELINE.C F244).",DIM),
            ("",DIM),
            ("The door at (5,15) is set0 orn0, vertical, no button, and neither magic- nor melee-destructible: it can only be worked by a lever.",DIM),
            ("In both 1.0 builds one lever existed, at (4,14), on the corridor side. v1.1 added the second at (8,15), at the dead end inside the room -",DIM),
            ("so once the ambush is running you can still open the door from within.",DIM),
            ("",DIM),
            ("The local-effect sensor is inert, as on level 2: F271_SENSOR_ProcessRotationEffect rotates a chain only for CLEAR and TOGGLE, and this one is SET.",DIM)]:
    d.text((44,ly),l,fill=c,font=f_m if l.startswith("  ") else f_leg); ly+=20
ly+=14
lx=44
d.rectangle([lx+3,ly+3,lx+21,ly+21],outline=NEW,width=3); d.text((lx+32,ly+5),"floor pressure plate",fill=DIM,font=f_leg)
d.ellipse([lx+206,ly+5,lx+222,ly+21],outline=NEW,width=3); d.text((lx+234,ly+5),"wall sensor",fill=DIM,font=f_leg)
d.ellipse([lx+350,ly+5,lx+366,ly+21],outline=OLD,width=3); d.text((lx+378,ly+5),"sensor that was already there",fill=DIM,font=f_leg)
d.rectangle([lx+590,ly+2,lx+612,ly+24],outline=CHG,width=4); d.text((lx+624,ly+5),"square that gained a sensor in v1.1",fill=DIM,font=f_leg)
im.save("level5_sensor_changes.png"); print("ok",im.size)
