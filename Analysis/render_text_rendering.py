import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx, dmtext
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont
import numpy as np

EN="DM v1.2 English"; FR="DM v1.3 French"
def load(v):
    it,st,un=read_dat(os.path.join(v,"files","GRAPHICS.DAT"))
    def raw(i): return bytes(dmgfx.lzw_decompress(it[i],un[i])) if st[i]!=un[i] else bytes(it[i])
    return raw, palettes_from_item562(it,st,un)
rawE,PALE=load(EN); rawF,_=load(FR)
G557E=rawE(557); G557F=rawF(557)
G120E=rawE(120); G120F=rawF(120)
def g557(g,c): return [[(g[r*128+c]>>(4-b))&1 for b in range(5)] for r in range(6)]
def g120(g,c):
    w,h,stride,px,_=expand(g)
    return [[px[r*stride+c*8+b] for b in range(8)] for r in range(8)]
GD=dmtext.Dungeon(EN+"/files/DUNGEON.DAT",EN+"/files/GRAPHICS.DAT")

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
im=Image.new('RGB',(2680,2000),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - text rendering",fill=FG,font=f_t)
d.text((40,68),"Two bitmap fonts, both hand-packed. The interface font is 1 bpp and is the only graphic loaded unexpanded; the inscription font is an ordinary 4 bpp bitmap blitted into the dungeon view.",fill=DIM,font=f_s)

def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t,c,f in lines: d.text((x+15,yy),t,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h

def draw557(x,y,text,S,col=(240,236,228),g=None,spacing=1):
    g=g if g is not None else G557E
    for ch in text:
        c=ord(ch)
        for r in range(6):
            for b in range(5):
                if (g[r*128+c]>>(4-b))&1: d.rectangle([x+b*S,y+r*S,x+b*S+S-1,y+r*S+S-1],fill=col)
        x+=(5+spacing)*S
    return x

# ================= LEFT: the interface font =================
X=40; Y=118
d.text((X,Y),"The interface font - graphic 557",fill=ACC,font=f_sh); Y+=32
Y=box(X,Y,1160,None,FG,[
 ("DEFS.H declares C012_GRAPHIC_FONT with the comment \"This graphic is never used\" - and it is not. Graphic 12 (192 x 6) is a decoy.",FG,f_s),
 ("F054_aAA1_TEXT_Initialize loads graphic 557 with MASK0x8000_NOT_EXPANDED, i.e. raw, because \"the color depth of the font bitmap is 1 bit",FG,f_s),
 ("per pixel instead of 4 for all other bitmaps\". It is the only graphic in the file that skips the paint-command expander.",FG,f_s)])
Y+=16
# glyph sheet
SH=7; CW=5*SH+9; RH=6*SH+22
def region(c):
    if 1<=c<=26: return GREEN
    if 32<=c<=90: return BLUE
    if 97<=c<=119: return VIOLET
    if 120<=c<=127: return GOLD
    return None
d.text((X,Y),"All 128 code points, at 7x. Colour marks the four regions.",fill=DIM,font=f_s); Y+=24
sy=Y
for row in range(8):
    ry=sy+row*RH
    d.text((X,ry+10),"%02X"%(row*16),fill=DIM,font=f_l)
    for k in range(16):
        c=row*16+k
        gx=X+40+k*CW; col=region(c)
        if col: d.rectangle([gx-3,ry-3,gx+5*SH+2,ry+6*SH+2],fill=tuple(v//5 for v in col))
        for r in range(6):
            for b in range(5):
                if (G557E[r*128+c]>>(4-b))&1:
                    d.rectangle([gx+b*SH,ry+r*SH,gx+b*SH+SH-1,ry+r*SH+SH-1],fill=col or (240,236,228))
Y=sy+8*RH+6
for li,(lab,col) in enumerate((("1-26   the scroll face - INVNTORY.C subtracts 64 from every A-Z",GREEN),
                ("32-90   ASCII: punctuation, digits, A-Z",BLUE),
                ("97-119   symbol glyphs - escape 29 reaches these",VIOLET),
                ("120-127   empty in EN and DE, the French escape block",GOLD))):
    lx=X+40+(li%2)*560; ly=Y+(li//2)*22
    d.rectangle([lx,ly+3,lx+12,ly+15],fill=col)
    d.text((lx+18,ly),lab,fill=FG,font=f_s)
Y+=52

# byte layout diagram
Y=box(X,Y,1160,"How a glyph is addressed",VIOLET,[
 ("  M75_BITMAP_BYTE_COUNT(1024, 6) / 4  =  768 bytes   which is exactly what graphic 557 decompresses to",BLUE,f_m),
 ("  1024 px wide, 1 bpp  ->  128 bytes per row, 6 rows  ->  128 characters, one byte-column each",BLUE,f_m),
 ("",DIM,f_s),
 ("F040_aacZ_TEXT_Print addresses a glyph with  lea 0(A2,D2.w),A2  - the glyph for code c is byte c of each of the six rows,",FG,f_s),
 ("row stride 128. Each glyph is 5 pixels wide with 1 pixel of spacing, stated twice in the code: the mask 0x07FF07FF (eleven",FG,f_s),
 ("set bits, five clear) and the advance addq.w #6,D3, commented \"5 bits per character + 1 bit for spacing\".",FG,f_s),
 ("",DIM,f_s),
 ("Which 5 bits the source never says. Rendering ABCDEFGH at all four offsets under both storage models gives letters only for",FG,f_s),
 ("row-stride 128 with the low 5 bits; the three high bits are padding, which is why the mask's clear bits sit at the low end.",FG,f_s)])
Y+=16

# the strip picture
sy=Y
d.text((X,sy),"The 768 bytes, drawn as the engine stores them",fill=ACC,font=f_h); sy+=28
BS=9
d.text((X,sy),"row 0",fill=DIM,font=f_l)
sx=X+52
for r in range(6):
    yy=sy+r*(BS+4)
    d.text((X,yy-2),"row %d"%r,fill=DIM,font=f_l)
    for c in range(128):
        v=G557E[r*128+c]&0x1F
        col=region(c)
        base=tuple(v2//4 for v2 in (col or (110,110,120)))
        d.rectangle([sx+c*BS,yy,sx+c*BS+BS-1,yy+BS-1],fill=base)
        if v: d.rectangle([sx+c*BS,yy,sx+c*BS+BS-1,yy+BS-1],fill=col or (200,200,210))
d.rectangle([sx+65*BS-1,sy-2,sx+66*BS,sy+6*(BS+4)],outline=RED,width=2)
d.text((sx+65*BS-24,sy+6*(BS+4)+4),"byte 65 = 'A'",fill=RED,font=f_l)
d.text((sx,sy+6*(BS+4)+24),"128 bytes per row  x  6 rows  =  768 bytes.  A glyph is a column, not a run.",fill=DIM,font=f_s)
sy+=6*(BS+2)+52

# bit diagram
d.text((X,sy),"One byte = one glyph row",fill=ACC,font=f_h); sy+=28
bb=X+10; BW=34
bits=[(G557E[r*128+65]) for r in range(6)]
d.text((bb,sy),"byte 65 of row 2  =  0x1F",fill=FG,font=f_m); sy+=24
for i in range(8):
    on=(0x1F>>(7-i))&1
    pad = i<3
    d.rectangle([bb+i*BW,sy,bb+i*BW+BW-3,sy+BW-3],fill=(48,44,52) if pad else ((240,236,228) if on else (60,58,68)),outline=BOXED)
    d.text((bb+i*BW+11,sy+8),"%d"%on,fill=DIM if pad else ((20,20,24) if on else DIM),font=f_m)
    d.text((bb+i*BW+8,sy+BW+2),"b%d"%(7-i),fill=DIM,font=f_l)
d.text((bb,sy+BW+22),"bit 7..5  padding",fill=DIM,font=f_l)
d.text((bb+3*BW,sy+BW+22),"bit 4..0  the five pixels, bit 4 leftmost",fill=ACC,font=f_l)
# the A, and the advance
ax=bb+8*BW+70
d.text((ax,sy-24),"the glyph, and the 6-pixel advance",fill=FG,font=f_m)
S=9
for k,ch in enumerate("AB"):
    gx=ax+k*6*S
    d.rectangle([gx,sy,gx+6*S-1,sy+6*S-1],outline=(70,70,84))
    for r in range(6):
        for b in range(5):
            if (G557E[r*128+ord(ch)]>>(4-b))&1: d.rectangle([gx+b*S,sy+r*S,gx+b*S+S-1,sy+r*S+S-1],fill=(240,236,228))
    d.rectangle([gx+5*S,sy,gx+6*S-1,sy+6*S-1],fill=(70,50,50))
d.text((ax,sy+6*S+8),"5 px glyph + 1 px spacing = 6",fill=DIM,font=f_l)
Y=sy+6*S+34
Y+=24
d.text((X,Y),"Real game strings, drawn with the extracted font",fill=ACC,font=f_sh); Y+=34
samples=[("CAN'T MODIFY DUNGEON MASTER DISK!",4,(255,120,110)),
         ("GAME LOADED, READY TO PLAY.",4,(150,225,160)),
         ("THE PARTY IS NOT LOOKING WELL.",4,(230,226,214)),
         ("ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789 .,:;'\"!?()[]<>+-*/=",3,(150,200,255))]
for t,S,col in samples:
    draw557(X+10,Y,t,S,col=col); Y+=6*S+14
Y+=6
d.text((X,Y),"5 x 6 pixels per glyph, six pixels of advance - a 320-pixel screen line holds 53 characters.",fill=DIM,font=f_s)
Y+=24
LEFTBOTTOM=Y

# ================= MIDDLE =================
X2=1240; Y=118
d.text((X2,Y),"From 5-bit codes to glyphs",fill=ACC,font=f_sh); Y+=32
Y=box(X2,Y,640,None,FG,[
 ("The codec packs three 5-bit codes per 16-bit word. Codes 0-25 are",FG,f_s),
 ("A-Z, 26 space, 27 full stop, 28 a line separator, 31 the terminator.",FG,f_s),
 ("Codes 29 and 30 are escapes; both take the next code as an index",FG,f_s),
 ("into a table stored inside graphic 559.",FG,f_s)])
Y+=14
Y=box(X2,Y,640,"The three escape tables (graphic 559)",BLUE,[
 ("  offset  4   G257  32 x 8 bytes   escape 30, inscriptions",VIOLET,f_m),
 ("  offset 260  G256  32 x 2 bytes   escape 29, all text types",VIOLET,f_m),
 ("  offset 324  G255  32 x 8 bytes   escape 30, messages and scrolls",VIOLET,f_m),
 ("",DIM,f_s),
 ("G255 has four entries in EN and DE:   ? ! \"THE \" \"YOU \"",FG,f_s),
 ("G256 maps 0-23 to codes 97-120 and 24-31 to '0'-'7' - the potion",FG,f_s),
 ("power symbols INVNTORY.C draws beside a flask.  Dungeon Master",FG,f_s),
 ("has no lowercase letters at all; those slots hold runes.",FG,f_s),
 ("G257 holds glyph indices, not ASCII: entries 2 and 3 are",FG,f_s),
 ("19 07 04 26 and 24 14 20 26, i.e. \"THE \" and \"YOU \" again, spelt",FG,f_s),
 ("in inscription glyphs.",FG,f_s)])
Y+=14
# escape 29 symbol strip
d.text((X2,Y),"Escape 29, arguments 0-31, rendered from the font",fill=FG,font=f_m); Y+=22
S=6; cw=5*S+9
for k in range(32):
    c=ord(GD.G256[k]); gx=X2+4+(k%16)*cw; gy=Y+(k//16)*(6*S+24)
    d.text((gx-1,gy),"%d"%k,fill=(96,98,108),font=F(9))
    for r in range(6):
        for b in range(5):
            if (G557E[r*128+c]>>(4-b))&1: d.rectangle([gx+b*S,gy+14+r*S,gx+b*S+S-1,gy+14+r*S+S-1],fill=VIOLET)
    if k==23: d.rectangle([gx-3,gy+11,gx+5*S+2,gy+14+6*S+2],outline=RED,width=2)
Y+=2*(6*S+24)+6
d.text((X2,Y),"Argument 23 selects code 120, blank in the English and German fonts.",fill=DIM,font=f_l)
Y+=26

d.text((X2,Y),"The message area",fill=ACC,font=f_sh); Y+=32
# screen diagram to scale
S=2; TOP=172
d.text((X2,Y),"The bottom 28 scanlines of the 320 x 200 screen, at 2x",fill=DIM,font=f_s); Y+=22
sw=320*S; sh=28*S
d.rectangle([X2,Y,X2+sw,Y+sh],fill=(24,24,30),outline=(100,100,116),width=1)
msgs=["THE DOOR IS LOCKED.","YOU CANNOT REACH.","LEVEL 4","THE FIRESTAFF"]
for r,t in enumerate(msgs):
    yy=Y+(r*7+177-TOP)*S
    d.rectangle([X2+1,yy,X2+sw-1,yy+6*S-1],fill=(44,42,56))
    draw557(X2+3,yy,t,S,col=GOLD if r==0 else (230,226,214))
Y+=sh+10
d.text((X2,Y),"rows at y = 177, 184, 191, 198",fill=ACC,font=f_l); Y+=20
d.text((X2,Y),"Four rows at y = row * 7 + 177, six pixels per column, drawn here at",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"true relative size. TEXT_Print does subq.w #4,D0 before multiplying by",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"the byte width, so the glyph actually occupies rows Y-4 to Y+1: the",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"last row lands on 173..178 of a 200-line screen, not 177..182. Each",fill=FG,font=f_s); Y+=18
d.text((X2,Y),"row expires GameTime + 70 ticks after it is written.",fill=FG,font=f_s); Y+=26
Y=box(X2,Y,640,"Colour",GOLD,[
 ("Two 16-entry jump tables, one for the text colour and one for the",FG,f_s),
 ("background, are selected with  jmp 2(PC,D5.w)  after multiplying",FG,f_s),
 ("the colour by 6 - each jump-table entry is six bytes. The chosen",FG,f_s),
 ("entry writes the glyph's five bits into all four bitplanes at once.",FG,f_s)])
Y+=14
Y=box(X2,Y,640,"Every escape the three dungeons actually use",GREEN,[
 ("             escape 29        escape 30",DIM,f_m),
 ("  EN v1.2    -                1 x1   2 x43   3 x5",BLUE,f_m),
 ("  DE v1.2    -                -",BLUE,f_m),
 ("  FR v1.3    26 x2            1 x2   2 x1    7 x36",GOLD,f_m),
 ("",DIM,f_s),
 ("Escape 30 arg 2 is \"THE \" - 43 uses in English, one in French,",FG,f_s),
 ("none in German: the German translator expanded every one of them",FG,f_s),
 ("by hand. Arg 7 is the French apostrophe, 36 uses.",FG,f_s)])
MIDBOTTOM=Y

# ================= RIGHT =================
X3=1930; Y=118
d.text((X3,Y),"The inscription font - graphic 120",fill=ACC,font=f_sh); Y+=32
Y=box(X3,Y,690,None,FG,[
 ("Wall inscriptions use a separate font: graphic 120, 288 x 8, an",FG,f_s),
 ("ordinary 4 bpp bitmap holding 36 glyphs of 8 x 8. DUNVIEW.C:780",FG,f_s),
 ("blits each character from x = character << 3 with transparency",FG,f_s),
 ("colour C10_COLOR_FLESH, and centres each line with",FG,f_s),
 ("X1 = 112 - (characterCount << 2) on the 224-wide viewport.",FG,f_s),
 ("",DIM,f_s),
 ("This is why the decoder leaves codes raw for an inscription: the",FG,f_s),
 ("5-bit codes are the glyph indices. 26 is the space, 27 the full",FG,f_s),
 ("stop, and the two control values match exactly - 0x80 ends a line,",FG,f_s),
 ("0x81 ends the text.",FG,f_s)])
Y+=16
PIX=expand(G120E); w120,h120,st120,px120,_=PIX
S=5; cw=8*S+8
d.text((X3,Y),"All 36 glyphs, at 5x",fill=DIM,font=f_s); Y+=22
for row in range(3):
    for k in range(12):
        c=row*12+k; gx=X3+k*cw; gy=Y+row*(8*S+26)
        if c>=28: d.rectangle([gx-3,gy-3,gx+8*S+2,gy+8*S+2],fill=(52,42,26))
        for r in range(8):
            for b in range(8):
                v=px120[r*st120+c*8+b]
                if v!=10: d.rectangle([gx+b*S,gy+r*S,gx+b*S+S-1,gy+r*S+S-1],fill=st_to_rgb(PALE[0][v]))
        d.text((gx+4,gy+8*S+3),"%d"%c,fill=(110,112,124),font=F(10))
Y+=3*(8*S+26)+10
d.text((X3,Y),"Glyphs 28-35 (tinted) are unreachable in English: codes 28-31 are",fill=DIM,font=f_s); Y+=18
d.text((X3,Y),"eaten by the codec, and the English G257 only ever emits codes <= 26.",fill=DIM,font=f_s); Y+=28

d.text((X3,Y),"Round trip",fill=ACC,font=f_sh); Y+=32
d.text((X3,Y),"Level 1 (28,28), decoded as C0_TEXT_TYPE_INSCRIPTION, split on 0x80,",fill=FG,font=f_s); Y+=18
d.text((X3,Y),"blitted at code << 3 and centred by the engine's own formula:",fill=FG,font=f_s); Y+=24
# render NONE SHALL PASS
S=2
vw=224*S
d.rectangle([X3,Y,X3+vw,Y+3*(8*S+6)+10],fill=(30,26,34),outline=(96,90,110),width=1)
for li,line in enumerate(["NONE","SHALL","PASS"]):
    codes=[ord(ch)-65 if ch!=' ' else 26 for ch in line]
    x1=112-(len(codes)<<2)
    for i,c in enumerate(codes):
        gx=X3+(x1+i*8)*S; gy=Y+6+li*(8*S+6)
        for r in range(8):
            for b in range(8):
                v=px120[r*st120+c*8+b]
                if v!=10: d.rectangle([gx+b*S,gy+r*S,gx+b*S+S-1,gy+r*S+S-1],fill=st_to_rgb(PALE[0][v]))
    d.text((X3+vw+10,Y+6+li*(8*S+6)+10),"X1 = 112 - (%d << 2) = %d"%(len(codes),x1),fill=DIM,font=f_l)
Y+=3*(8*S+6)+22
d.text((X3,Y),"The same text read as a scroll gives NONE SHALL PASS from the 5-bit",fill=DIM,font=f_s); Y+=18
d.text((X3,Y),"decoder. Codec and font agree end to end.",fill=DIM,font=f_s); Y+=30

# French localisation
d.text((X3,Y),"What the French build changed",fill=ACC,font=f_sh); Y+=32
Y=box(X3,Y,690,None,FG,[
 ("The English and German graphic 557 are byte-identical. The French",FG,f_s),
 ("v1.3 font differs in exactly seven code points: 4, 12, 15, 20, 29,",FG,f_s),
 ("120 and 125. Four of them - 4, 12, 15, 20 - are D, L, O and T of the",FG,f_s),
 ("scroll face, redrawn. The other three are new characters:",FG,f_s)])
Y+=14
S=7; cw=5*S+34
d.text((X3,Y),"code",fill=DIM,font=f_l)
for k,c in enumerate((120,121,125,29)):
    gx=X3+70+k*cw
    d.text((gx,Y),"%d"%c,fill=DIM,font=f_l)
for row,(lab,g) in enumerate((("EN/DE",G557E),("FR",G557F))):
    gy=Y+22+row*(6*S+10)
    d.text((X3,gy+8),lab,fill=ACC,font=f_l)
    for k,c in enumerate((120,121,125,29)):
        gx=X3+70+k*cw
        d.rectangle([gx-2,gy-2,gx+5*S+1,gy+6*S+1],outline=(60,60,72))
        for r in range(6):
            for b in range(5):
                if (g[r*128+c]>>(4-b))&1: d.rectangle([gx+b*S,gy+r*S,gx+b*S+S-1,gy+r*S+S-1],fill=GOLD)
Y+=22+2*(6*S+10)+8
Y=box(X3,Y,690,None,FG,[
 ("French rewrote G255 to point every escape at the empty 120-127",FG,f_s),
 ("block, then drew only two glyphs there: 120 = '?' and 125 = the",FG,f_s),
 ("apostrophe, used 36 times in the French dungeon text for L' and N'.",FG,f_s),
 ("Escape 1, the exclamation mark, now points at code 121 - which was",FG,f_s),
 ("left blank. The endgame taunt is the only text that uses it, twice:",FG,f_s),
 ("",DIM,f_s),
 ("  DOMMAGE<30:1> VOUS N<30:7>AVEZ PAS ...  DE VOUS<30:1>",RED,f_m),
 ("",DIM,f_s),
 ("so both exclamation marks render as blank space. Code 29 is the",FG,f_s),
 ("same apostrophe in the scroll face: French added a second rule to",FG,f_s),
 ("the scroll printer, c >= '{' -> c - 96, which maps 125 to 29. And",FG,f_s),
 ("escape 7 was mirrored into G257, where it selects inscription glyph",FG,f_s),
 ("33 - the only one of glyphs 28-35 the French build filled in.",FG,f_s)])
RIGHTBOTTOM=Y

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10)
ys,xs=np.where(mask)
im=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im.save("text_rendering.png"); print("ok",im.size)
