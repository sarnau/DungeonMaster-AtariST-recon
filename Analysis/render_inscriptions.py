import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmthings as T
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
VSQ=["D3C","D3L","D3R","D2C","D2L","D2R","D1C","D1L","D1R","D0C","D0L","D0R","D3R2","D3L2"]
WF={VSQ[k]:list(G558[4172+8*k:4172+8*k+8]) for k in range(14)}
GW={"D3C":88,"D3L":88,"D3R":88,"D2C":87,"D2L":87,"D2R":87,"D1C":86,"D1L":86,"D1R":86,
    "D0L":85,"D0R":84,"D3L2":89,"D3R2":89}
G202=list(G558[3054:3058])        # Box_WallPatchBehindInscription
G203=list(G558[3050:3054])        # InscriptionLineY[4]
G204=list(G558[3034:3049])        # UnreadableInscriptionBoxY2[15]
G190=list(G558[3222:3234])        # WallOrnamentDerivedBitmapIndexIncrement[12]
def wset(s,v):
    o=2410+(s*13+v)*6; return list(G558[o:o+6])
CACHE={}
def g(i):
    if i not in CACHE: CACHE[i]=grid(i)
    return CACHE[i]
FONT=grid(120)                    # 288 x 8, 36 glyphs of 8x8
FLOOR=grid(75); CEIL=grid(76)
def background():
    vp=[[0]*224 for _ in range(136)]
    for r in range(29): vp[r]=list(CEIL[r])
    for r in range(70): vp[66+r]=list(FLOOR[r])
    return vp
def blit(vp,src,fr,transp=10):
    x1,x2,y1,y2,bw,h,sx,sy=fr
    if bw==0: return
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            v=src[sy+r][sx+c]
            if v!=transp: vp[y1+r][x1+c]=v
def wall(vp,name,fliph=False):
    gg=g(GW[name]); src=[row[::-1] for row in gg] if fliph else gg
    blit(vp,src,WF[name])
def patch(vp):
    x1,x2,y1,y2=G202; src=g(86); sx,sy=94,28
    for r in range(y2-y1+1):
        for c in range(x2-x1+1):
            vp[y1+r][x1+c]=src[sy+r][sx+c]     # CM1_COLOR_NO_TRANSPARENCY
def inscription_d1c(vp,codes,dopatch=True):
    if dopatch: patch(vp)
    line=0; i=0
    while i<len(codes) and codes[i]!=0x81:
        j=i
        while codes[j]<128: j+=1
        n=j-i
        x=112-(n<<2); y2=G203[line]; y1=y2-7
        for k in range(n):
            c=codes[i+k]
            for r in range(8):
                for cc in range(8):
                    v=FONT[y2-7-y1+r][ (c<<3)+cc ]
                    if v!=10: vp[y1+r][x+k*8+cc]=v
        line+=1
        i=j+1
        if codes[j]==0x81: break
def unreadable(vp,view,nlines,side="D1L"):
    b=wset(1,view)
    y2=b[3]
    if nlines<4: y2=G204[G190[view]*3+nlines-1]
    gg=g(121)
    src=[row[::-1] for row in gg] if view==11 else gg
    for r in range(y2-b[2]+1):
        for c in range(b[1]-b[0]+1):
            v=src[r][c]
            if v!=10: vp[b[2]+r][b[0]+c]=v
def corridor(front_wall=True):
    vp=background()
    wall(vp,"D3L2"); wall(vp,"D3R2",True)
    wall(vp,"D3L"); wall(vp,"D3R"); wall(vp,"D3C")
    wall(vp,"D2L"); wall(vp,"D2R")
    wall(vp,"D1L"); wall(vp,"D1R")
    if front_wall: wall(vp,"D1C")
    wall(vp,"D0L"); wall(vp,"D0R")
    return vp
def toimg(gr,scale=1):
    h=len(gr); w=len(gr[0]); im=Image.new('RGB',(w,h))
    im.putdata([PAL[gr[y][x]] for y in range(h) for x in range(w)])
    return im.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im

# ---- text ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
def decode(off):
    p=w0.textOff+2*off; s=[]; cc=0; esc=0; codes=0
    while p+1 < w0.textOff+2*w0.textWords:
        if cc==0: codes=struct.unpack_from('>H',w0.d,p)[0]; p+=2; code=(codes>>10)&0x1F
        elif cc==1: code=(codes>>5)&0x1F
        else: code=codes&0x1F
        cc=(cc+1)%3
        if esc:
            rep=w0.G257[code] if esc==30 else w0.G256[code]
            s.extend(ord(c) for c in rep); esc=0
        elif code<28: s.append(code)
        elif code==28: s.append(0x80)
        elif code<=30: esc=code
        else: break
    s.append(0x81); return s
def show(codes):
    out=[]
    for c in codes:
        if c==0x80: out.append(" | ")
        elif c==0x81: break
        elif c<26: out.append(chr(65+c))
        elif c==26: out.append(" ")
        elif c==27: out.append(".")
        else: out.append("<%d>"%c)
    return "".join(out)
rows=[]
for mi,x,y,sq,cell,tt,ti in w0.things():
    if tt!=2: continue
    o=w0.thingOff[2]+4*ti
    nxt,bits=struct.unpack_from('>HH',w0.d,o)
    rows.append((mi['level'],x,y,cell,(sq>>5)&7,bits&1,bits>>3,decode(bits>>3)))
walls=sorted([r for r in rows if r[4]==0])
floors=sorted([r for r in rows if r[4]!=0])
def nlines(c): return sum(1 for v in c if v==0x80)+1
lc=collections.Counter(nlines(r[7]) for r in walls)

# ---- poster ----
def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90); VIOLET=(182,162,240); CYAN=(120,230,225)
f_t=F(32,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True); f_l=F(12)
im=Image.new('RGB',(3200,3400),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the wall inscriptions",fill=FG,font=f_t)
d.text((40,68),"61 of them, carved with a 36-glyph font that never becomes ASCII - and legible only from one square away, head on.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
VS=2; STEP=224*VS+22
def shot(vp,label,gx,gy,lc2=None):
    im.paste(toimg(vp,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=lc2 or FG,font=f_l)
def pick(n):
    for r in walls:
        if nlines(r[7])==n: return r
X=40; Y=118
d.text((X,Y),"Readable, and only at D1C",fill=ACC,font=f_sh); Y+=32
for k,n in enumerate((1,2,3,4)):
    r=pick(n); vp=corridor(); inscription_d1c(vp,r[7])
    shot(vp,"level %d (%d,%d)   %s"%(r[0],r[1],r[2],show(r[7])),X+k*STEP,Y)
Y+=136*VS+34
d.text((X,Y),"From anywhere else it is wall ornament 0 - a scribble, clipped to the number of lines",fill=ACC,font=f_sh); Y+=32
for k,n in enumerate((1,2,3,4)):
    vp=corridor(); unreadable(vp,10,n)
    y2 = wset(1,10)[3] if n>=4 else G204[G190[10]*3+n-1]
    shot(vp,"D1L_RIGHT, %d line%s   box y 36-%d"%(n,"" if n==1 else "s",y2),X+k*STEP,Y,VIOLET)
Y+=136*VS+34+8
r=pick(3)
A=corridor(); inscription_d1c(A,r[7])
B=corridor(); inscription_d1c(B,r[7],dopatch=False)
diff=sum(1 for rr in range(136) for cc in range(224) if A[rr][cc]!=B[rr][cc])
d.text((X,Y),"G202_ac_Graphic558_Box_WallPatchBehindInscription = { %d, %d, %d, %d }   -   x %d-%d, y %d-%d, %d pixels"%(
    G202[0],G202[1],G202[2],G202[3],G202[0],G202[1],G202[2],G202[3],diff),fill=ACC,font=f_sh); Y+=30
ZS=6; CX1,CX2,CY1,CY2=88,136,34,66
def zoomshot(vp,gx,gy,lab,mark=None,lc2=FG):
    sub=[[vp[rr][cc] for cc in range(CX1,CX2)] for rr in range(CY1,CY2)]
    img=toimg(sub,ZS).convert("RGB"); px=img.load()
    if mark is not None:
        for rr in range(CY2-CY1):
            for cc in range(CX2-CX1):
                if vp[CY1+rr][CX1+cc]!=mark[CY1+rr][CX1+cc]:
                    for a in range(ZS):
                        for b in range(ZS): px[cc*ZS+b,rr*ZS+a]=(255,70,70)
    im.paste(img,(gx,gy))
    d.rectangle([gx,gy,gx+(CX2-CX1)*ZS-1,gy+(CY2-CY1)*ZS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+(CY2-CY1)*ZS+6),lab,fill=lc2,font=f_l)
ZW=(CX2-CX1)*ZS+26
zoomshot(corridor(),X,Y,"the bare D1C wall - a vertical joint runs down the middle",None,DIM)
zoomshot(B,X+ZW,Y,"the inscription drawn straight onto it",None,RED)
zoomshot(A,X+2*ZW,Y,"with the patch first - the way the engine does it",None,GREEN)
zoomshot(A,X+3*ZW,Y,"the %d pixels the patch replaces"%diff,B,GOLD)
Y+=(CY2-CY1)*ZS+34+8
d.text((X,Y),"The inscription font  -  graphic 120, 288 x 8, thirty-six 8 x 8 glyphs",fill=ACC,font=f_sh); Y+=30
FS=4
sub=Image.new('RGB',(288,8))
sub.putdata([(46,46,56) if FONT[y][x]==10 else PAL[FONT[y][x]] for y in range(8) for x in range(288)])
im.paste(sub.resize((288*FS,8*FS),Image.NEAREST),(X,Y))
d.rectangle([X,Y,X+288*FS-1,Y+8*FS-1],outline=(100,100,116),width=1)
for k in range(36):
    lab = chr(65+k) if k<26 else ("sp" if k==26 else ("." if k==27 else str(k)))
    d.text((X+k*8*FS+6,Y+8*FS+6),lab,fill=GOLD if k<28 else DIM,font=f_l)
Y+=8*FS+30
TOPB=Y+14

Y=TOPB
d.text((X,Y),"All 61 wall inscriptions",fill=ACC,font=f_sh); Y+=32
Y0=Y
half=(len(walls)+1)//2
Ymax=Y0
for col in range(2):
    yy=Y0
    d.text((X+col*760,yy),"  level  pos      cell         text",fill=DIM,font=f_m); yy+=20
    for r in walls[col*half:(col+1)*half]:
        t=show(r[7])
        if len(t)>44: t=t[:43]+"~"
        d.text((X+col*760,yy),"   %2d   (%2d,%2d)   %d  %-7s  %s"%(r[0],r[1],r[2],r[3],"" if r[5] else "HIDDEN",t),
               fill=RED if not r[5] else FG,font=f_m); yy+=18
    Ymax=max(Ymax,yy)
Y=Ymax+12
Y=box(X,Y,1500,None,FG,[
 ("Three of the 61 start hidden and are switched on by a sensor: level 3 (6,4) YOU WILL REGRET THAT, level 3",FG,f_s),
 ("(15,17) SHORTCUT BACK, and level 6 (27,6) READING ROOM / / KEEP OUT. Two inscriptions carry a completely empty",FG,f_s),
 ("line - two code-28 separators in a row - which is how DANGER and READING ROOM get their gap.",FG,f_s),
 ("",DIM,f_s),
 ("Line counts: %s."%(", ".join("%d with %d line%s"%(v,k,"" if k==1 else "s") for k,v in sorted(lc.items()))),GOLD,f_s),
 ("Four is the maximum the geometry allows - G203_ac_Graphic558_InscriptionLineY has exactly four entries, and a",FG,f_s),
 ("fifth line would be written past the end of the array.",FG,f_s)])

X2=1620; Y=TOPB
d.text((X2,Y),"The thing",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,1500,None,FG,[
 ("typedef struct {",BLUE,f_m),
 ("        THING Next;",BLUE,f_m),
 ("        unsigned int Visible            :1;",BLUE,f_m),
 ("        unsigned int Unreferenced       :2;",BLUE,f_m),
 ("        unsigned int TextDataWordOffset :13;",BLUE,f_m),
 ("} TEXT;",BLUE,f_m),
 ("",DIM,f_s),
 ("Four bytes. The same TEXT thing is a wall inscription on a wall square and a floor message anywhere else -",FG,f_s),
 ("nothing in the structure says which. F172_awzz_DUNGEON_SetSquareAspect decides by what it is standing on:",FG,f_s),
 ("",DIM,f_s),
 ("   if (ThingType == C02_THING_TYPE_TEXT) {",BLUE,f_m),
 ("           if (Text->Visible) {",BLUE,f_m),
 ("                   SquareAspect[SideIndex + 1] = G265_i_CurrentMapInscriptionWallOrnamentIndex + 1;",BLUE,f_m),
 ("                   G290_T_DungeonView_InscriptionThing = Thing;   /* BUG0_76 */",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("An inscription is therefore a wall ornament whose ordinal is one past the end of the map's own list. At map load:",FG,f_s),
 ("",DIM,f_s),
 ("   G265_i_CurrentMapInscriptionWallOrnamentIndex = CurrentMap->B.WallOrnamentCount;",BLUE,f_m),
 ("   G261_auc_CurrentMapWallOrnamentIndices[G265] = C0_WALL_ORNAMENT_INSCRIPTION;   /* 0 */",BLUE,f_m),
 ("",DIM,f_s),
 ("Wall ornament 0 is reserved: it is the scribble drawn wherever an inscription is present but unreadable, and it",FG,f_s),
 ("never appears in any map's own ornament list.",FG,f_s),
 ("",DIM,f_s),
 ("BUG0_76: the engine keeps one global for the text to draw. Put different inscriptions on different sides of the",RED,f_s),
 ("same wall square and every affected side shows whichever one was scanned last.",RED,f_s)])
Y+=18
Y=box(X2,Y,1500,"Drawing it",GREEN,[
 ("F107, when the wall ornament index is the inscription index and the view is C12_VIEW_WALL_D1C_FRONT:",FG,f_s),
 ("",DIM,f_s),
 ("   F132_xzzz_VIDEO_Blit(G088[C10_WALL_BITMAP_WALL_D1LCR], G296_puc_Bitmap_Viewport,",BLUE,f_m),
 ("                        &G202_ac_Graphic558_Box_WallPatchBehindInscription, 94, 28,",BLUE,f_m),
 ("                        G163_as_Graphic558_Frame_Walls[C06_VIEW_SQUARE_D1C].ByteWidth,",BLUE,f_m),
 ("                        C112_BYTE_WIDTH_VIEWPORT, CM1_COLOR_NO_TRANSPARENCY);",BLUE,f_m),
 ("   do {",BLUE,f_m),
 ("           CharacterCount = 0;",BLUE,f_m),
 ("           while (*Character++ < 128) CharacterCount++;      /* 0x80 ends a line */",BLUE,f_m),
 ("           Frame.Box[C1_X2] = (Frame.Box[C0_X1] = 112 - (CharacterCount << 2)) + 7;",BLUE,f_m),
 ("           Frame.Box[C2_Y1] = (Frame.Box[C3_Y2] = G203_ac_Graphic558_InscriptionLineY[TextLineIndex++]) - 7;",BLUE,f_m),
 ("           while (CharacterCount--) {",BLUE,f_m),
 ("                   F132_xzzz_VIDEO_Blit(Bitmap, Viewport, &Frame, *String++ << 3, 0,",BLUE,f_m),
 ("                                        C144_BYTE_WIDTH, C112_BYTE_WIDTH_VIEWPORT, C10_COLOR_FLESH);",BLUE,f_m),
 ("                   Frame.Box[C0_X1] += 8;  Frame.Box[C1_X2] += 8;",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("   } while (*String++ != 129);                               /* 0x81 ends the text */",BLUE,f_m),
 ("",DIM,f_s),
 ("Each line is centred by arithmetic alone: X1 = 112 - (count * 4), because every glyph is exactly 8 pixels wide",FG,f_s),
 ("and 112 is the middle of the 224-pixel viewport. Odd character counts land half a glyph off centre and nobody",FG,f_s),
 ("minded. The glyph is selected by *String << 3 - a source X offset into a font that is one row of 36 glyphs.",FG,f_s),
 ("",DIM,f_s),
 ("   G203_ac_Graphic558_InscriptionLineY = { %d, %d, %d, %d }"%tuple(G203),GOLD,f_m),
 ("",DIM,f_s),
 ("The gaps are 11, 16, 11 - not a mistake. Lines 1 and 2 sit on the upper course of blocks and lines 3 and 4 on",FG,f_s),
 ("the lower one, so the extra 5 pixels step the text over the horizontal mortar line in the wall bitmap. And the",FG,f_s),
 ("patch above deals with the vertical joint that would otherwise run down through the first two lines.",FG,f_s)])
Y+=18
Y=box(X2,Y,1500,"Unreadable from anywhere else",VIOLET,[
 ("Every view except D1C_FRONT falls through to the ordinary wall-ornament path and draws graphic 121 or 122 -",FG,f_s),
 ("wall ornament 0, a block of meaningless scratches. The only thing that survives the distance is how many lines",FG,f_s),
 ("the inscription has:",FG,f_s),
 ("",DIM,f_s),
 ("   if (UnreadableTextLineCount < 4) {",BLUE,f_m),
 ("           CoordinateSet[C3_Y2] = G204_ac_Graphic558_UnreadableInscriptionBoxY2[",BLUE,f_m),
 ("                   G190_auc_Graphic558_WallOrnamentDerivedBitmapIndexIncrement[ViewWallIndex] * 3",BLUE,f_m),
 ("                   + UnreadableTextLineCount - 1];",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("   G190 = { %s }"%(", ".join(str(v) for v in G190)),VIOLET,f_m),
 ("          D3 side, D3 side | D3 front x3 | D2 side, D2 side | D2 front x3 | D1 side, D1 side",DIM,f_m),
 ("   G204 = { %s }"%(", ".join(str(v) for v in G204)),VIOLET,f_m),
 ("          five groups of three - one per G190 value, one entry per line count 1, 2, 3",DIM,f_m),
 ("",DIM,f_s),
 ("Five groups, and only four of them are ever needed for a derived bitmap: G190 values 0 to 3 index the four",FG,f_s),
 ("cached shrunk copies of each wall ornament. Value 4 exists purely so the D1 side views have a row in G204.",FG,f_s),
 ("",DIM,f_s),
 ("So the scribble grows a line at a time as the text does, and a player who has learned to read the block heights",FG,f_s),
 ("knows how long an inscription is before walking up to it.",FG,f_s)])
Y+=18
Y=box(X2,Y,1500,"The text is never ASCII",CYAN,[
 ("F168_ajzz_DUNGEON_DecodeText unpacks three 5-bit codes per 16-bit word. For messages and scrolls it converts",FG,f_s),
 ("each code to ASCII (26 to a space, 27 to a full stop, everything else + 'A'). For C0_TEXT_TYPE_INSCRIPTION it",FG,f_s),
 ("does not convert at all - the code itself is written into the buffer and used directly as a glyph index.",FG,f_s),
 ("",DIM,f_s),
 ("   code < 28    stored raw, 0 to 27 = A-Z, space, full stop",BLUE,f_m),
 ("   code == 28   0x80, end of line",BLUE,f_m),
 ("   code 29/30   escape - a replacement string from G256 or G257_InscriptionEscapeReplacementStrings",BLUE,f_m),
 ("   code == 31   end of text; the buffer is terminated with 0x81",BLUE,f_m),
 ("",DIM,f_s),
 ("The buffer is 70 bytes and there is no bound check anywhere in the loop. Escape 30 pulls an eight-character",FG,f_s),
 ("replacement string from a table that, for inscriptions, is itself a run of glyph indices rather than letters -",FG,f_s),
 ("a second alphabet inside the first.",FG,f_s)])
Y+=18
Y=box(X2,Y,1500,"Where they are",GOLD,[
 ("   %d TEXT things in the dungeon"%len(rows),GOLD,f_m),
 ("   %d on wall squares      wall inscriptions, %d visible from the start"%(len(walls),sum(1 for r in walls if r[5])),GOLD,f_m),
 ("   %d on floor squares     printed into the message area when the party arrives, %d visible"%(len(floors),sum(1 for r in floors if r[5])),GOLD,f_m),
 ("",DIM,f_s),
 ("A TEXT on a corridor square is not drawn at all. F276_qzzz_SENSOR_ProcessThingAdditionOrRemoval spots it while",FG,f_s),
 ("walking the square, decodes it as C1_TEXT_TYPE_MESSAGE and prints it to the message area - and only when the",FG,f_s),
 ("party is arriving, not leaving. Twenty-nine of the thirty are invisible until something turns them on.",FG,f_s),
 ("",DIM,f_s),
 ("Levels with no wall inscription at all: 7, 12 and 13. Level 5 has the most, with 14; level 2 has 12 and",FG,f_s),
 ("level 6 has 10, almost all of them shop signs in the Store Rooms.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("inscriptions.png"); print("ok",im2.size)
