import sys,os,struct
sys.path.insert(0,"../decomp/tools")
import dmthings as T
from PIL import Image, ImageDraw, ImageFont
V=[("v1.0b  (1987-12-11)","v1.0 English 1987-12-11"),("v1.1  (1988-01-08)","v1.1 English")]
PATH={"v1.0b  (1987-12-11)":"DM v1.0 English 1987-12-11","v1.1  (1988-01-08)":"DM v1.1 English"}
W={s:T.Walk(os.path.join(PATH[s],"files","DUNGEON.DAT"), os.path.join(PATH[s],"files","GRAPHICS.DAT")) for s,_ in V}
MAP=5; X0,X1,Y0,Y1=2,11,12,25
COL={'wall':(52,49,46),'corridor':(158,153,145),'pit':(44,44,66),'stairs':(120,140,170),
     'door':(178,136,72),'teleporter':(126,94,178),'fake wall':(52,49,46),'?7':(90,0,90)}
def cellinfo(w):
    out={}
    for mi,x,y,sq,cell,tt,ti in w.things():
        if mi['index']!=MAP: continue
        out.setdefault((x,y),[]).append((cell,tt,ti))
    return out
S=46
try:
    F=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",13)
    FB=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf",20)
    FS=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf",12)
except: F=FB=FS=ImageFont.load_default()
GW=(X1-X0+1)*S; GH=(Y1-Y0+1)*S
# which squares differ
def key(w,x,y):
    mi=[m for m in w.maps_info() if m['index']==MAP][0]
    sq=w.d[mi['start']+x*mi['h']+y]
    ci=cellinfo(w).get((x,y),[])
    return sq, len(ci)
CI={s:cellinfo(W[s]) for s,_ in V}
MI={s:[m for m in W[s].maps_info() if m['index']==MAP][0] for s,_ in V}
diff=set()
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):
        a=W[V[0][0]]; b=W[V[1][0]]
        sa=a.d[MI[V[0][0]]['start']+x*MI[V[0][0]]['h']+y]
        sb=b.d[MI[V[1][0]]['start']+x*MI[V[1][0]]['h']+y]
        na=len(CI[V[0][0]].get((x,y),[])); nb=len(CI[V[1][0]].get((x,y),[]))
        if sa!=sb or na!=nb: diff.add((x,y))
im=Image.new('RGB',(2*GW+170, GH+150),(20,20,24)); d=ImageDraw.Draw(im)
d.text((22,16),"Level 5, x 2-11 / y 12-25 - the ambush v1.1 built",fill=(255,255,255),font=FB)
d.text((22,44),"Yellow outline = a square whose contents changed. Eleven Skeletons, two fake walls and two pressure plates were added in one edit.",
       fill=(150,152,162),font=F)
for k,(s,_) in enumerate(V):
    w=W[s]; mi=MI[s]; TH=CI[s]
    ox=52+k*(GW+80); oy=92
    d.text((ox,oy-24),s,fill=(255,205,110),font=FB)
    for x in range(X0,X1+1):
        for y in range(Y0,Y1+1):
            sq=w.d[mi['start']+x*mi['h']+y]; t=T.SQ[(sq>>5)&7]
            px,py=ox+(x-X0)*S, oy+(y-Y0)*S
            d.rectangle([px,py,px+S-3,py+S-3],fill=COL[t])
            if t=='fake wall':
                d.line([px+6,py+6,px+S-9,py+S-9],fill=(190,110,110),width=3)
                d.line([px+S-9,py+6,px+6,py+S-9],fill=(190,110,110),width=3)
            lbl=[]
            for cell,tt,ti in TH.get((x,y),[]):
                if tt==4:
                    g=w.group(ti)
                    lbl.append(("%d Skel"%g['count'] if g['type']==12 else "%dx%d"%(g['count'],g['type']),(255,110,100)))
                elif tt==3:
                    sn=w.sensor(ti)
                    lbl.append(("plate" if (t!='wall' and sn['type'] in (1,2,3)) else "sensor",(110,195,255)))
            yy=py+3
            for txt,c in lbl[:2]:
                d.text((px+4,yy),txt,fill=c,font=FS); yy+=13
            if (x,y) in diff:
                d.rectangle([px-1,py-1,px+S-2,py+S-2],outline=(255,215,90),width=2)
    for x in range(X0,X1+1): d.text((ox+(x-X0)*S+16,oy+GH+4),str(x),fill=(120,122,132),font=FS)
    for y in range(Y0,Y1+1): d.text((ox-22,oy+(y-Y0)*S+14),str(y),fill=(120,122,132),font=FS)
y=oy+GH+30
d.text((52,y),"light grey = corridor      dark = solid wall      dark with a red cross = fake wall      purple = teleporter      brown = door",fill=(150,152,162),font=F)
im.save("version_level5_ambush.png"); print("ok",im.size)
