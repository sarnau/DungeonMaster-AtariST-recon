import sys, os, csv, struct
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext, dmgfx
from PIL import Image, ImageDraw, ImageFont
LEVEL=int(sys.argv[1]) if len(sys.argv)>1 else 8
SRC="DM v1.2 English"
w=T.Walk(os.path.join(SRC,"files","DUNGEON.DAT"), os.path.join(SRC,"files","GRAPHICS.DAT"))
mi=[m for m in w.maps_info() if m['level']==LEVEL][0]
Wd,Hd=mi['w'],mi['h']
it,st,un=dmgfx.read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
g556=bytes(dmgfx.lzw_decompress(it[556],un[556])) if st[556]!=un[556] else bytes(it[556])
OBJ=[];cur=''
for x in g556:
    cur+=chr(x&0x7F)
    if x&0x80: OBJ.append(cur); cur=''
NAMEIDX={}
for r in csv.DictReader(open(os.path.join(SRC,"object_info.csv"))):
    try: NAMEIDX[(r['thingType'],int(r['type']))]=OBJ.index(r['name'])
    except ValueError: pass
g558=bytes(dmgfx.lzw_decompress(it[558],un[558])) if st[558]!=un[558] else bytes(it[558])
ALCOVE=set(g558[3208:3211])
ORN={}
for r in csv.DictReader(open(os.path.join(SRC,"dungeon_ornaments.csv"))):
    if int(r['level'])==LEVEL and r['kind']=='wall': ORN[int(r['ordinal'])]=int(r['ornamentIndex'])
KIND={5:'weapon',6:'armour',7:'scroll',8:'potion',9:'container',10:'junk'}
grid={(x,y):w.d[mi['start']+x*mi['h']+y] for x in range(Wd) for y in range(Hd)}
things={}
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']==LEVEL: things.setdefault((x,y),[]).append((cell,tt,ti))
def objname(tt,ti):
    o=w.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
    v=struct.unpack_from('>H',w.d,o+2)[0]
    if tt==7: return "SCROLL"          # SCROLL payload is TextThingIndex:10 | Closed:6
    typ=(v>>8)&0x7F if tt==8 else (0 if tt==9 else v&0x7F)
    i=NAMEIDX.get((KIND[tt],typ))
    return OBJ[i] if i is not None else '?%d'%typ
def F(sz,bold=False,mono=False):
    if mono and os.path.exists("/System/Library/Fonts/Menlo.ttc"):
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(226,226,232); DIM=(132,134,144); ACC=(255,205,110)
COL={'wall':(46,44,42),'corridor':(178,172,160),'pit':(46,40,86),'stairs':(105,140,220),
     'door':(198,140,60),'teleporter':(140,90,200),'fake wall':(96,90,86),'?7':(220,60,60)}
CELL=30; GW,GH=Wd*CELL,Hd*CELL
f_t=F(32,True); f_sec=F(20,True); f_s=F(14); f_leg=F(13); f_c=F(12,True); f_m=F(13,mono=True)
# width the right-hand column to the longest line we will print
_probe=ImageDraw.Draw(Image.new('RGB',(4,4)))
_lines=[]
for m2,x,y,sq,tt_,tt,ti in w.things():
    if m2['level']!=LEVEL: continue
    if tt==2:
        _lines.append("  (%2d,%2d)   %s"%(x,y,w.decode(w.texts()[ti][3],'scroll').replace('\n',' / ')))
    if tt==7:
        _v=struct.unpack_from('>H',w.d,w.thingOff[7]+4*ti+2)[0]
        _lines.append("  (%2d,%2d)   %s"%(x,y,w.decode(w.texts()[_v&0x3FF][3],'scroll').replace('\n',' / ')))
_lines.append("  creatures allowed here: %s"%", ".join(T.CREATURE.get(k,'?%d'%k).split(' /')[0] for k in w.allowed_creatures(mi)))
_KIND={5:'weapon',6:'armour',7:'scroll',8:'potion',9:'container',10:'junk'}
_seen={}
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=LEVEL or tt not in _KIND: continue
    _o=w.thingOff[tt]+dmtext.BYTECOUNT[tt]*ti
    _v=struct.unpack_from('>H',w.d,_o+2)[0]
    if tt==7: _nm="SCROLL"
    else:
        _typ=(_v>>8)&0x7F if tt==8 else (0 if tt==9 else _v&0x7F)
        _i=NAMEIDX.get((_KIND[tt],_typ)); _nm=OBJ[_i] if _i is not None else '?%d'%_typ
    _seen.setdefault((x,y),[]).append(_nm)
for _k in _seen: _lines.append("  (%2d,%2d)   %s"%(_k[0],_k[1],", ".join(_seen[_k])))
_w=max([420]+[int(_probe.textlength(l,font=F(13,mono=True))) for l in _lines])
IMW=GW+_w+130; IMH=190+max(GH+60,2000)
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master, level %d"%LEVEL,fill=FG,font=f_t)
d.text((40,68),"%d x %d squares, difficulty %d.  Rendered from the v1.2 English DUNGEON.DAT."%(Wd,Hd,mi['difficulty']),fill=DIM,font=f_s)
NOTE={8:["Every square and every thing on this level is identical in all six releases. The only thing that ever changed here is the wording of the inscription at (7,30),",
         "which lives in the shared text blob: v1.1 shortened WHEN IS A ROCK NOT A ROCK to WHEN IS ROCK NOT ROCK."],
      9:["Every square and every thing on this level is identical in all six releases - the two 1.0 builds, v1.1, v1.2 English, v1.2 German and v1.3 French.",
         "Nothing here was ever edited."],
      10:["Every square and every thing on this level is identical in all six releases - the two 1.0 builds, v1.1, v1.2 English, v1.2 German and v1.3 French.",
          "Nothing here was ever edited."],
      12:["Every square and every thing on this level is identical in all six releases.",""],
      13:["Every square and every thing on this level is identical in all six releases.",""],
      4:["Every square and every thing on this level is identical in all six releases.",""],
      6:["The only change this level ever saw: the alcove at (5,0) held LOCK PICKS in both 1.0 builds, and v1.1 removed them.",
         "No square byte on the level differs in any release."],
      1:["Changed twice: nine doors retuned on 1987-12-11, then two ROCKs added at (4,16) and (29,11) in v1.1 and flagged DoNotDiscard in v1.2.",""],
      2:["Changed once, on 1987-12-11: two spinner teleporters switched on, three walls given random ornaments, one sensor added at (21,11).",""],
      3:["Changed twice: nine door edits on 1987-12-11, then ten more in v1.1 - eight wooden doors made indestructible, two others made destructible.",""],
      5:["Changed once, in v1.1: the ambush at x 4-8 / y 14-22 - two fake walls, two carved-out cells, eleven Skeletons, two plates and two wall sensors.",""],
      7:["Changed once, in v1.1: an EYE OF TIME removed at (6,17), two dud FUL BOMBs given Power 120 at (30,21), one lever ornament changed at (16,25).",""],
      11:["Changed once, in v1.1: the fake wall at (23,11) became a door.",""],
      0:["Not one square byte on this level changes in any release. Only two of the 24 mirrors ever changed what they hold: Nabi (17,10) was given a kit on 1987-12-11,",
         "and Alex Ander (16,7) traded LOCK PICKS for a SLING in v1.1, which v1.2 then flagged DoNotDiscard."]}
for i,l in enumerate(NOTE.get(LEVEL,[])):
    d.text((40,90+i*20),l,fill=DIM,font=f_s)
ox,oy=48,150
alcoves=set(); levers=set(); mirrors={}
for (x,y),lst in things.items():
    for cell,tt,ti in lst:
        if tt==3:
            s=w.sensor(ti)
            if T.SQ[(grid[(x,y)]>>5)&7] in ('wall','fake wall'):
                if s['type']==127: mirrors[(x,y)]=s['data']          # champion portrait
                elif ORN.get(s['ornamentOrdinal']) in ALCOVE: alcoves.add((x,y))
                else: levers.add((x,y))
for x in range(Wd):
    for y in range(Hd):
        v=grid[(x,y)]; t=T.SQ[(v>>5)&7]
        px,py=ox+x*CELL,oy+y*CELL
        d.rectangle([px,py,px+CELL-1,py+CELL-1],fill=COL[t])
        if t=='fake wall':
            d.line([px+5,py+5,px+CELL-6,py+CELL-6],fill=(208,128,128),width=2)
            d.line([px+CELL-6,py+5,px+5,py+CELL-6],fill=(208,128,128),width=2)
        if t=='pit':
            d.rectangle([px+4,py+4,px+CELL-5,py+CELL-5],fill=(24,20,48),outline=(120,110,220),width=2)
        if t=='teleporter' and not (v & 8):        # MASK0x0008_TELEPORTER_OPEN clear = inert
            d.rectangle([px+3,py+3,px+CELL-4,py+CELL-4],fill=(74,58,100))
            d.line([px+7,py+CELL//2,px+CELL-8,py+CELL//2],fill=(214,186,242),width=2)
        if t=='stairs':
            up = bool(v & 4)
            d.polygon([(px+CELL//2,py+5 if up else py+CELL-6),(px+7,py+CELL-6 if up else py+5),(px+CELL-8,py+CELL-6 if up else py+5)],fill=(230,240,255))
        lst=things.get((x,y),[])
        grp=[ti for c,tt,ti in lst if tt==4]
        objs=[(c,tt,ti) for c,tt,ti in lst if tt in KIND]
        txt=[ti for c,tt,ti in lst if tt==2]
        if (x,y) in mirrors:
            d.rectangle([px+2,py+2,px+CELL-3,py+CELL-3],fill=(88,80,120),outline=(178,158,236),width=2)
            _t=str(mirrors[(x,y)]); _tw=d.textlength(_t,font=f_c)
            d.text((px+CELL/2-_tw/2,py+CELL/2-8),_t,fill=(240,235,250),font=f_c)
        elif (x,y) in alcoves:
            d.rectangle([px+3,py+3,px+CELL-4,py+CELL-4],fill=(96,78,52),outline=(212,176,112),width=2)
        elif (x,y) in levers:
            d.ellipse([px+CELL//2-6,py+CELL//2-6,px+CELL//2+6,py+CELL//2+6],outline=(120,200,255),width=3)
        elif t not in ('wall','fake wall') and any(tt==3 for c,tt,ti in lst):
            d.rectangle([px+5,py+5,px+CELL-6,py+CELL-6],outline=(120,200,255),width=2)
        if grp:
            gg=w.group(grp[0])
            d.rectangle([px+2,py+2,px+CELL-3,py+CELL-3],fill=(190,60,55))
            d.text((px+CELL//2-4,py+CELL//2-8),str(gg['count']),fill=(255,240,235),font=f_c)
        if objs and not grp:
            if (x,y) in mirrors:      # keep the portrait number readable
                d.ellipse([px+CELL-11,py+CELL-11,px+CELL-4,py+CELL-4],fill=(90,200,255),outline=(20,60,90))
            else:
                d.ellipse([px+CELL//2-5,py+CELL//2-5,px+CELL//2+5,py+CELL//2+5],fill=(90,200,255),outline=(20,60,90))
        if txt:
            d.rectangle([px+CELL-9,py+2,px+CELL-3,py+8],fill=(140,220,150))
for x in range(0,Wd,2): d.text((ox+x*CELL+8,oy+GH+5),str(x),fill=(115,117,127),font=f_c)
for y in range(0,Hd,2): d.text((ox-22,oy+y*CELL+8),str(y),fill=(115,117,127),font=f_c)
tx=ox+GW+56; ty=150
from collections import Counter
c=Counter(T.SQ[(grid[(x,y)]>>5)&7] for x in range(Wd) for y in range(Hd))
tc=Counter(dmtext.THING_NAMES[tt] for lst in things.values() for cell,tt,ti in lst)
d.text((tx,ty),"What is on this level",fill=FG,font=f_sec); ty+=30
for l in ["  %d corridor, %d wall, %d door, %d stairs,"%(c['corridor'],c['wall'],c['door'],c['stairs']),
          "  %d teleporter (%d open, %d closed), %d pit, %d fake wall"%(c['teleporter'],
             sum(1 for x in range(Wd) for y in range(Hd) if T.SQ[(grid[(x,y)]>>5)&7]=='teleporter' and grid[(x,y)]&8),
             sum(1 for x in range(Wd) for y in range(Hd) if T.SQ[(grid[(x,y)]>>5)&7]=='teleporter' and not grid[(x,y)]&8),
             c['pit'],c['fake wall']),
          "",
          "  %d sensors  (%d alcoves, %d wall levers%s)"%(tc['Sensor'],len(alcoves),len(levers),
             ", %d champion mirrors"%len(mirrors) if mirrors else ""),
          "  %d creature groups, %d objects, %d scrolls"%(tc['Group'],sum(tc[k] for k in ('Junk','Weapon','Armour','Potion','Container')),tc['Scroll']),
          "  creatures allowed here: %s"%", ".join(T.CREATURE.get(k,'?%d'%k).split(' /')[0] for k in w.allowed_creatures(mi))]:
    d.text((tx,ty),l,fill=FG if l.strip() else DIM,font=f_m); ty+=20
ty+=20
d.text((tx,ty),"Creature groups",fill=FG,font=f_sec); ty+=30
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=LEVEL or tt!=4: continue
    gg=w.group(ti)
    d.text((tx,ty),"  (%2d,%2d)   %d x %-12s  hp %s"%(x,y,gg['count'],T.CREATURE.get(gg['type'],'?').split(' /')[0],gg['health'][:gg['count']]),fill=FG,font=f_m); ty+=20
ty+=20
d.text((tx,ty),"Wall inscriptions",fill=FG,font=f_sec); ty+=30
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=LEVEL or tt!=2: continue
    off=w.texts()[ti][3]
    d.text((tx,ty),"  (%2d,%2d)   %s"%(x,y,w.decode(off,'scroll').replace('\n',' / ')),fill=FG,font=f_m); ty+=20
ty+=20
d.text((tx,ty),"Scrolls",fill=FG,font=f_sec); ty+=30
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=LEVEL or tt!=7: continue
    v=struct.unpack_from('>H',w.d,w.thingOff[7]+4*ti+2)[0]
    off=w.texts()[v&0x3FF][3]
    d.text((tx,ty),"  (%2d,%2d)   %s"%(x,y,w.decode(off,'scroll').replace('\n',' / ')),fill=FG,font=f_m); ty+=20
ty+=20
d.text((tx,ty),"Objects lying about",fill=FG,font=f_sec); ty+=30
seen={}
for m2,x,y,sq,cell,tt,ti in w.things():
    if m2['level']!=LEVEL or tt not in KIND: continue
    seen.setdefault((x,y),[]).append(objname(tt,ti))
for k in sorted(seen):
    d.text((tx,ty),"  (%2d,%2d)   %s"%(k[0],k[1],", ".join(seen[k])),fill=FG,font=f_m); ty+=20
ty+=24
lx=tx
for i,(lab,col) in enumerate([("corridor",COL['corridor']),("wall",COL['wall']),("door",COL['door'])]):
    d.rectangle([lx,ty,lx+18,ty+18],fill=col); d.text((lx+26,ty+2),lab,fill=DIM,font=f_leg); lx+=26+int(d.textlength(lab,font=f_leg))+22
d.rectangle([lx,ty,lx+18,ty+18],fill=COL['teleporter']); d.text((lx+26,ty+2),"teleporter, open",fill=DIM,font=f_leg); lx+=26+int(d.textlength("teleporter, open",font=f_leg))+22
d.rectangle([lx,ty,lx+18,ty+18],fill=(74,58,100)); d.line([lx+3,ty+9,lx+15,ty+9],fill=(214,186,242),width=2)
d.text((lx+26,ty+2),"teleporter, closed",fill=DIM,font=f_leg)
lx=tx; ty+=28
if c['pit']:
    d.rectangle([lx+4,ty+4,lx+18,ty+18],fill=(24,20,48),outline=(120,110,220),width=2); d.text((lx+30,ty+3),"pit",fill=DIM,font=f_leg); lx+=90
d.rectangle([lx,ty,lx+18,ty+18],fill=COL['fake wall']); d.line([lx+3,ty+3,lx+15,ty+15],fill=(208,128,128),width=2); d.line([lx+15,ty+3,lx+3,ty+15],fill=(208,128,128),width=2)
d.text((lx+26,ty+3),"fake wall",fill=DIM,font=f_leg); lx+=130
d.polygon([(lx+9,ty+2),(lx+2,ty+16),(lx+16,ty+16)],fill=(230,240,255)); d.text((lx+26,ty+3),"stairs (arrow = up)",fill=DIM,font=f_leg)
lx=tx; ty+=28
d.rectangle([lx,ty,lx+18,ty+18],fill=(96,78,52),outline=(212,176,112),width=2); d.text((lx+26,ty+3),"alcove",fill=DIM,font=f_leg); lx+=110
if mirrors:
    d.rectangle([lx,ty,lx+18,ty+18],fill=(88,80,120),outline=(178,158,236),width=2); d.text((lx+26,ty+3),"champion mirror (number = portrait)",fill=DIM,font=f_leg); lx+=290
d.ellipse([lx+3,ty+3,lx+15,ty+15],outline=(120,200,255),width=3); d.text((lx+26,ty+3),"wall lever",fill=DIM,font=f_leg); lx+=140
d.rectangle([lx+3,ty+3,lx+15,ty+15],outline=(120,200,255),width=2); d.text((lx+26,ty+3),"floor plate",fill=DIM,font=f_leg); lx+=140
d.ellipse([lx+4,ty+4,lx+14,ty+14],fill=(90,200,255)); d.text((lx+26,ty+3),"object(s)",fill=DIM,font=f_leg)
lx=tx; ty+=28
d.rectangle([lx,ty,lx+18,ty+18],fill=(190,60,55)); d.text((lx+7,ty+2),"2",fill=(255,240,235),font=f_c); d.text((lx+26,ty+3),"creature group (number = creatures)",fill=DIM,font=f_leg); lx+=290
d.rectangle([lx+6,ty+3,lx+14,ty+11],fill=(140,220,150)); d.text((lx+26,ty+3),"wall inscription",fill=DIM,font=f_leg)
import numpy as _np
_a=_np.array(im); _bg=_np.array(BG)
_r=_np.where((_np.abs(_a-_bg).sum(axis=2)>12).any(axis=1))[0]
im=im.crop((0,0,im.width,int(_r.max())+30))
im.save("level%d_map.png"%LEVEL); print("ok","level%d_map.png"%LEVEL,im.size)
