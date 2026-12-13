import sys, os, struct, csv, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext, dmthings as T
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
G558=raw(558)
def wset(s,v):
    o=2410+(s*13+v)*6; return list(G558[o:o+6])          # G205 wall ornament coordinate sets
ALCBOX=wset(1,12)                                        # ornaments 1,2,3 are all set 1
def objcoord(cs,vsq):
    o=1156+((cs*10+vsq)*5+4)*2; return tuple(G558[o:o+2])
VSQ=["D3C","D3L","D3R","D2C","D2L","D2R","D1C","D1L","D1R","D0C"]

# per-level alcove census
d0=dmtext.Dungeon(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
LIST={}; RAND={}
for mi in range(d0.mapCount):
    m=d0.maps[mi]
    rawo,u1,u2,ox,oy,A,Bf,Cf,D=struct.unpack('>HHHBBHHHH',m)
    lvl=A&0x3F; W=((A>>6)&0x1F)+1; H=((A>>11)&0x1F)+1
    wo=Bf&0xF; rwo=(Bf>>4)&0xF; ct=(Cf>>4)&0xF
    meta=d0.rawMapOff+rawo+W*H+ct
    LIST[lvl]=list(d0.d[meta:meta+wo]); RAND[lvl]=rwo
per=collections.defaultdict(collections.Counter); sq=collections.defaultdict(set); VIALTAR=[]
for mi,x,y,s,cell,tt,ti in w0.things():
    if ((s>>5)&7) not in (0,6) or tt!=3: continue
    se=w0.sensor(ti); o=se['ornamentOrdinal']
    if not o: continue
    lvl=mi['level']; lst=LIST[lvl]
    if o-1>=len(lst): continue
    orn=lst[o-1]
    if orn in (1,2,3):
        per[lvl][orn]+=1; sq[lvl].add((x,y))
        if orn==2: VIALTAR.append((lvl,x,y,cell))

VW,VH=224,136
def viewport(orn,withchest=False):
    vp=[[12]*VW for _ in range(VH)]
    g2=grid(122+orn*2)
    for r in range(len(g2)):
        for c in range(len(g2[0])):
            v=g2[r][c]
            if v==10: continue
            vp[ALCBOX[2]+r][ALCBOX[0]+c]=v
    if withchest:
        ch=grid(361)
        X,Y2=objcoord(0,6)                               # coordinate set 0, D1C, alcove cell
        bw=len(ch[0])//2
        x1=X-bw+1; y1=Y2-len(ch)+1
        for r in range(len(ch)):
            for c in range(len(ch[0])):
                v=ch[r][c]
                if v==10: continue
                if 0<=y1+r<VH and 0<=x1+c<VW: vp[y1+r][x1+c]=v
    return vp
def toimg(g,scale=1,transp=None):
    h=len(g); w=len(g[0])
    im=Image.new('RGB',(w,h))
    im.putdata([(46,46,56) if (transp is not None and g[y][x]==transp) else PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(2900,1900),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the alcoves",fill=FG,font=f_t)
d.text((40,68),"Three wall ornaments out of sixty that you can put things into, one of which is also the Vi Altar - and exactly one object with a picture of itself sitting in one.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

X=40; Y=118
d.text((X,Y),"The three of them, at D1C",fill=ACC,font=f_sh); Y+=34
S=2
for k,orn in enumerate((1,2,3)):
    gx=X+k*(VW*S+26)
    im.paste(toimg(viewport(orn),S),(gx,Y))
    d.rectangle([gx,Y,gx+VW*S-1,Y+VH*S-1],outline=(100,100,116),width=1)
    d.rectangle([gx+ALCBOX[0]*S,Y+ALCBOX[2]*S,gx+(ALCBOX[1]+1)*S-1,Y+(ALCBOX[3]+1)*S-1],outline=GOLD,width=2)
    lab="ornament %d   graphic %d"%(orn,122+orn*2)
    d.text((gx,Y+VH*S+8),lab,fill=FG,font=f_h)
    d.text((gx,Y+VH*S+28),"the Vi Altar" if orn==2 else "plain alcove",fill=GOLD if orn==2 else DIM,font=f_l)
Y+=VH*S+56
d.text((X,Y),"All three are coordinate set 1 - x 64-159, y 36-91 at D1C, the largest wall-ornament box there is.",fill=FG,font=f_s); Y+=28
Y=box(X,Y,3*(VW*S+26)-26,"What makes an alcove an alcove",GREEN,[
 ("  G192_auc_Graphic558_AlcoveOrnamentIndices = {1, 2, 3}",BLUE,f_m),
 ("",DIM,f_s),
 ("Three of the sixty wall ornaments. When a map loads, DUNVIEW.C walks its ornament list and records where",FG,f_s),
 ("each of the three landed in G267_ai_CurrentMapAlcoveOrnamentIndices, initialised to -1 - so",FG,f_s),
 ("F149_aawz_DUNGEON_IsWallOrnamentAnAlcove is a three-entry lookup against the current map, not a global",FG,f_s),
 ("test. Ornament 2 is also recorded separately as G266_i_CurrentMapViAltarWallOrnamentIndex.",FG,f_s)])
LEFTB=Y

X2=1490; Y=118
d.text((X2,Y),"One object in the whole game has an alcove picture",fill=ACC,font=f_sh); Y+=34
S2=6
for k,(gi,lab) in enumerate(((360,"graphic 360 - on the floor"),(361,"graphic 361 - in an alcove"))):
    gx=X2+k*(48*S2+40)
    im.paste(toimg(grid(gi),S2,transp=10),(gx,Y))
    d.rectangle([gx,Y,gx+48*S2-1,Y+27*S2-1],outline=(100,100,116),width=1)
    d.text((gx,Y+27*S2+8),lab,fill=FG,font=f_l)
Y+=27*S2+34
Y=box(X2,Y,2*(48*S2+40)-40,None,FG,[
 ("  if (drawingAlcoveObjects && (aspect->GraphicInfo & MASK0x0010_ALCOVE) && !viewLane)",BLUE,f_m),
 ("          nativeBitmapIndex++;",BLUE,f_m),
 ("",DIM,f_s),
 ("Of the eighty-five object aspects, exactly one carries MASK0x0010_ALCOVE: aspect 0, the CHEST. Its",FG,f_s),
 ("alcove image is simply the next graphic - the same chest, drawn a few pixels narrower so it sits inside",FG,f_s),
 ("the recess. Every other object in the dungeon is drawn in an alcove with the same bitmap it uses on the",FG,f_s),
 ("floor.",FG,f_s),
 ("",DIM,f_s),
 ("The alcove image is also never flipped: the flip-on-right test explicitly excludes it.",FG,f_s)])
Y+=18
d.text((X2,Y),"A chest in an alcove, composited",fill=ACC,font=f_sh); Y+=34
S3=3
im.paste(toimg(viewport(1,withchest=True),S3),(X2,Y))
d.rectangle([X2,Y,X2+VW*S3-1,Y+VH*S3-1],outline=(100,100,116),width=1)
CX,CY=objcoord(0,6)
d.line([X2+CX*S3,Y+(CY-30)*S3,X2+CX*S3,Y+(CY+6)*S3],fill=RED,width=2)
d.line([X2+(CX-40)*S3,Y+CY*S3,X2+(CX+40)*S3,Y+CY*S3],fill=RED,width=2)
d.text((X2+(CX+8)*S3,Y+(CY+8)*S3),"(%d, %d)"%(CX,CY),fill=RED,font=f_l)
Y+=VH*S3+14
d.text((X2,Y),"The red cross is the anchor from G218: x is the object's centre and y its bottom edge. Drawn before the",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"pile shift, which nudges each object in a stack so they do not sit exactly on top of one another.",fill=DIM,font=f_s); Y+=28
Y=box(X2,Y,VW*S3,"Where an alcove's contents can be seen",BLUE,[
 ("  G218_aaaauc_Graphic558_ObjectCoordinateSets[cs][viewSquare][C04_VIEW_CELL_ALCOVE]",BLUE,f_m),
 ("",DIM,f_s)]+
 [("  %-4s  %s"%(VSQ[v],"  ".join("cs%d (%3d,%3d)"%(cs,)+() if False else "cs%d (%3d,%3d)"%(cs,objcoord(cs,v)[0],objcoord(cs,v)[1]) for cs in range(3))),
   DIM if objcoord(0,v)==(0,0) else BLUE,f_m) for v in range(10)]+
 [("",DIM,f_s),
 ("Seven of the ten view squares. D1L, D1R and D0C are all (0,0) - an object in an alcove beside you or on",FG,f_s),
 ("your own square is simply not drawn, and a zero y is the engine's not-visible marker.",FG,f_s)])
MIDB=Y

X3=X; Y=LEFTB+18
d.text((X3,Y),"Every alcove in the dungeon",fill=ACC,font=f_sh); Y+=34
d.text((X3,Y),"  level   ornament 1   ornament 2 (Vi Altar)   ornament 3   distinct squares",fill=DIM,font=f_m); Y+=20
tot=collections.Counter()
for lvl in sorted(per):
    c=per[lvl]; tot.update(c)
    d.text((X3,Y),"    %2d        %3d              %3d                 %3d              %3d"%(lvl,c[1],c[2],c[3],len(sq[lvl])),
           fill=GOLD if c[2] else FG,font=f_m); Y+=17
d.text((X3,Y),"   all        %3d              %3d                 %3d"%(tot[1],tot[2],tot[3]),fill=ACC,font=f_m); Y+=24
Y=box(X3,Y,1400,None,FG,[
 ("Levels 3, 4, 7 and 9 have none at all. Level 6 has seventeen alcoves on thirteen squares - some walls",FG,f_s),
 ("carry one on more than one side. All four Vi Altars are here, and they are exactly the four the game is",FG,f_s),
 ("known for: level 0 (4,18), level 2 (28,30), level 5 (24,27) and level 13 (12,1).",FG,f_s),
 ("",DIM,f_s),
 ("Every one of these sensors is type 0, C00_SENSOR_WALL_DISABLED - they do nothing at all. An alcove is",FG,f_s),
 ("purely an ornament with a flag; the behaviour is in the renderer and the click handler, not the sensor.",FG,f_s)])
Y+=16
Y=box(X3,Y,1400,"Random alcoves, and the guard against them",VIOLET,[
 ("A map's first RandomWallOrnamentCount ornaments are also scattered at random on plain wall squares.",FG,f_s),
 ("Two levels put an alcove in that set:",FG,f_s),
 ("",DIM,f_s),
 ("  level 3   6 random of  1 4 6 12 33 37     -> ornament 1 is an alcove",BLUE,f_m),
 ("  level 4   5 random of  1 33 35 12 36      -> ornament 1 is an alcove",BLUE,f_m),
 ("",DIM,f_s),
 ("which is why F171 ends with a loop that deletes any random ornament that turns out to be an alcove when",FG,f_s),
 ("the square is a fake wall or off the edge of the map. A fake wall opens; an alcove in one would take an",FG,f_s),
 ("object and then swallow it.",FG,f_s)])
Y+=16
Y=box(X3,Y,1400,"Facing one, and dropping into it",GOLD,[
 ("F107 sets two globals while it draws the wall ornament straight ahead:",FG,f_s),
 ("",DIM,f_s),
 ("  G286_B_FacingAlcove   = isAlcove;",BLUE,f_m),
 ("  G287_B_FacingViAltar  = (ornamentIndex == G266_i_CurrentMapViAltarWallOrnamentIndex);",BLUE,f_m),
 ("",DIM,f_s),
 ("and it copies the ornament's box into G291_aauc_DungeonViewClickableBoxes[5] - the same slot the door",FG,f_s),
 ("button uses. Both globals are cleared at the top of every frame, so they describe only what is on screen",FG,f_s),
 ("right now. A click in the viewport with something in hand then calls",FG,f_s),
 ("F374_..._ProcessType80_ClickInDungeonView_DropLeaderHandObject(C04_VIEW_CELL_ALCOVE) when G286 is set.",FG,f_s),
 ("",DIM,f_s),
 ("And the one special case: dropping into an alcove while G287_B_FacingViAltar is set, with",FG,f_s),
 ("C147_ICON_JUNK_CHAMPION_BONES in hand, is what brings a dead champion back.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("alcoves.png"); print("ok",im.size)
