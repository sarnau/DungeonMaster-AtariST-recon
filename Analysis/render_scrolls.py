import sys, os, struct, collections
exec(open("inventory_base.py").read())
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext

BASE=[row[:] for row in vp]
def restore():
    for y in range(VH): vp[y][:]=BASE[y]
def scroll_panel(lines):
    restore()
    b=BOX("G032_Box_Panel"); blit(23,b[0],b[2],8)          # C023_GRAPHIC_PANEL_OPEN_SCROLL, transparent RED
    y=92-((7*len(lines))//2)
    for L in lines:
        text(162-((6*len(L))>>1),y,0,L,scroll=True); y+=7
    return [row[:] for row in vp]
def icon_panel(idx):
    restore()
    b=BOX("G032_Box_Panel"); blit(20,b[0],b[2],8)
    icon(idx,b[0]+64,b[2]+28)
    return [row[:] for row in vp]
def toimg(g,scale=1):
    h=len(g); w=len(g[0]); im2=Image.new('RGB',(w,h))
    im2.putdata([PAL[g[y][x]] for y in range(h) for x in range(w)])
    return im2.resize((w*scale,h*scale),Image.NEAREST) if scale>1 else im2

# ---- the 35 scrolls ----
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
BC=dmtext.BYTECOUNT
def nextof(t):
    tt=(t>>10)&0xF; return struct.unpack_from('>H',w0.d,w0.thingOff[tt]+BC[tt]*(t&0x3FF))[0]
SC=[]
for i in range(w0.thingCount[7]):
    nxt,v=struct.unpack_from('>HH',w0.d,w0.thingOff[7]+4*i)
    ti=v&0x3FF; closed=(v>>10)&0x3F
    o=w0.thingOff[2]+4*ti
    _n,bits=struct.unpack_from('>HH',w0.d,o)
    SC.append(dict(i=i,text=ti,closed=closed,vis=bits&1,body=w0.decode(bits>>3,'scroll')))
sloc={}
for mi,x,y,sq,cell,tt,idx in w0.things():
    if tt==7: sloc[idx]=(mi['level'],x,y,cell,T.SQ[(sq>>5)&7])
cloc={}
for mi,x,y,sq,cell,tt,idx in w0.things():
    if tt==9: cloc[idx]=(mi['level'],x,y,cell)
chest={}
for ci in range(w0.thingCount[9]):
    t=struct.unpack_from('>H',w0.d,w0.thingOff[9]+8*ci+2)[0]; n=0
    while t!=0xFFFE and n<30:
        if ((t>>10)&0xF)==7: chest[t&0x3FF]=cloc.get(ci)
        t=nextof(t); n+=1
for s in SC:
    if s['i'] in sloc: s['where']="L%-2d (%2d,%2d) c%d %s"%sloc[s['i']]; s['kind']='square'
    elif s['i'] in chest: s['where']="in a chest at L%d (%d,%d) c%d"%chest[s['i']]; s['kind']='chest'
    else: s['where']="NOT REFERENCED ANYWHERE"; s['kind']='orphan'
NLINE=collections.Counter(len(s['body'].split("\n")) for s in SC)
onwall=sum(1 for s in SC if s['kind']=='square' and sloc[s['i']][4]=='wall')
onfloor=sum(1 for s in SC if s['kind']=='square' and sloc[s['i']][4]!='wall')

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
im=Image.new('RGB',(3300,2600),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the scrolls",fill=FG,font=f_t)
d.text((40,68),"Thirty-five of them, written in an alphabet that only exists because the engine subtracts 64 from every capital letter.",fill=DIM,font=f_s)
def box(x,y,w,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+15,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+15,yy),t2,fill=c,font=f); yy+= 19 if f is f_m else 18
    return y+h
VS=2; STEP=224*VS+22
def shot(g,label,gx,gy,lc=None):
    im.paste(toimg(g,VS),(gx,gy))
    d.rectangle([gx,gy,gx+224*VS-1,gy+136*VS-1],outline=(100,100,116),width=1)
    d.text((gx,gy+136*VS+6),label,fill=lc or FG,font=f_l)
X=40; Y=118
d.text((X,Y),"Read by putting it in the action hand",fill=ACC,font=f_sh); Y+=32
pick=[0,8,25,10]
for k,si in enumerate(pick):
    s=SC[si]
    shot(scroll_panel(s['body'].split("\n")),
         "scroll %d   %d lines   %s"%(s['i'],len(s['body'].split("\n")),s['where']),X+k*STEP,Y)
Y+=136*VS+34
PANELB=Y
d.text((X,Y),"The scroll alphabet  -  graphic 557, code points 1 to 26",fill=ACC,font=f_sh); Y+=30
SA=6
def glyphs(codes,gx,gy,col):
    for k,c in enumerate(codes):
        for r in range(6):
            b=FONT[r*128+c]
            for bb in range(5):
                if (b>>(4-bb))&1:
                    d.rectangle([gx+k*6*SA+bb*SA,gy+r*SA,gx+k*6*SA+bb*SA+SA-1,gy+r*SA+SA-1],fill=col)
d.text((X,Y),"normal, codes 65-90",fill=DIM,font=f_l)
glyphs(range(65,91),X+170,Y-2,(210,210,220)); Y+=44
d.text((X,Y),"scroll, codes 1-26",fill=DIM,font=f_l)
glyphs(range(1,27),X+170,Y-2,(255,215,90)); Y+=54
Y=box(X,Y,1120,None,FG,[
 ("VOID F340_xxxx_INVENTORY_DrawPanel_ScrollTextLine(P703_i_Y, P704_pc_String)",BLUE,f_m),
 ("{",BLUE,f_m),
 ("        Character = P704_pc_String;",BLUE,f_m),
 ("        while (*Character) {",BLUE,f_m),
 ("                if ((*Character >= 'A') && (*Character <= 'Z')) {",BLUE,f_m),
 ("                        *Character++ -= 64;   /* Do not use default characters in font",BLUE,f_m),
 ("                                                 but rather special characters for scrolls */",BLUE,f_m),
 ("                        continue;",BLUE,f_m),
 ("                }",BLUE,f_m),
 ("                Character++;",BLUE,f_m),
 ("        }",BLUE,f_m),
 ("        F040_aacZ_TEXT_Print(G296_puc_Bitmap_Viewport, C112_BYTE_WIDTH_VIEWPORT,",BLUE,f_m),
 ("                             162 - ((6 * strlen(P704_pc_String)) >> 1), P703_i_Y,",BLUE,f_m),
 ("                             C00_COLOR_BLACK, C15_COLOR_WHITE, P704_pc_String);",BLUE,f_m),
 ("}",BLUE,f_m),
 ("",DIM,f_s),
 ("It rewrites the string in place. Every capital letter is moved down 64 code points, into the low end of the",FG,f_s),
 ("font where a second, ornate, slanted alphabet lives - the one that made me correct an earlier claim that codes",FG,f_s),
 ("1 to 26 were unreachable. Digits, spaces and punctuation are left alone, which is why a scroll's numbers and",FG,f_s),
 ("full stops are drawn in the ordinary interface face while the letters are calligraphic.",FG,f_s),
 ("",DIM,f_s),
 ("From DM 1.3aFR onward a second rule was added: characters from '{' (123) upward are moved down 96, adding a",FG,f_s),
 ("scroll apostrophe at code 27 - which is why the French graphic 557 has content where the English one is blank.",FG,f_s),
 ("",DIM,f_s),
 ("Centring is the same arithmetic as the wall inscriptions, one line at a time: x = 162 - (6 * length) / 2,",FG,f_s),
 ("because the interface font advances 6 pixels per character and 162 is the middle of the panel.",FG,f_s)])
Y+=18
Y=box(X,Y,1120,"Opening one",GREEN,[
 ("typedef struct {                          #define C030_ICON_SCROLL_SCROLL_OPEN   30",BLUE,f_m),
 ("        THING Next;                       #define C031_ICON_SCROLL_SCROLL_CLOSED 31",BLUE,f_m),
 ("        unsigned int TextThingIndex :10;",BLUE,f_m),
 ("        unsigned int Closed         :6;",BLUE,f_m),
 ("} SCROLL;",BLUE,f_m),
 ("",DIM,f_s),
 ("Four bytes, and a one-bit idea given a six-bit field. There is no read command and no scroll cursor: putting",FG,f_s),
 ("the scroll into a champion's ACTION HAND clears Closed and sets MASK0x0800_PANEL, taking it out sets Closed",FG,f_s),
 ("again. Both happen in CHAMPION.C, in the add-object and remove-object paths, guarded by nothing more than the",FG,f_s),
 ("icon index falling between 30 and 31.",FG,f_s),
 ("",DIM,f_s),
 ("   F033_aaaz_OBJECT_GetIconIndex:  case C030_ICON_SCROLL_SCROLL_OPEN:",BLUE,f_m),
 ("                                           if (((SCROLL*)Junk)->Closed) IconIndex++;",BLUE,f_m),
 ("",DIM,f_s),
 ("So the icon in the hand is the state of the flag, and the panel is drawn only while the scroll is in the action",FG,f_s),
 ("hand of the champion whose inventory is open. Every one of the 35 scrolls is stored Closed in the dungeon file.",FG,f_s)])
Y+=18
Y=box(X,Y,1120,"BUG0_47",RED,[
 ("F341 splits the first line off before counting the rest:",FG,f_s),
 ("",DIM,f_s),
 ("   while (*Character && (*Character != '\\n')) Character++;",BLUE,f_m),
 ("   *Character = '\\0';        /* Mark the end of the first line */",BLUE,f_m),
 ("   ...",BLUE,f_m),
 ("   Character++;              /* First character of second line - even if there is no second line */",BLUE,f_m),
 ("",DIM,f_s),
 ("If a scroll has a single line and no carriage return, that increment walks past the terminator and the line",FG,f_s),
 ("counter then reads whatever follows in the 260-byte stack buffer. The comment in the reconstruction says it",FG,f_s),
 ("plainly: a graphical glitch, and it can corrupt other memory too.",FG,f_s),
 ("",DIM,f_s),
 ("It never fires in Dungeon Master. It needs a scroll with no carriage return at all, and the shortest in the",FG,f_s),
 ("dungeon has two lines. Line counts across all 35:  %s."%(", ".join("%d with %d"%(v,k) for k,v in sorted(NLINE.items()))),GOLD,f_s)])
Y+=18
Y=box(X,Y,1120,"Where they are",GOLD,[
 ("   35 SCROLL things",GOLD,f_m),
 ("   %2d lying on a floor square"%onfloor,GOLD,f_m),
 ("   %2d in an alcove (on a wall square)"%onwall,GOLD,f_m),
 ("    6 inside a chest",GOLD,f_m),
 ("    1 referenced by nothing at all",RED,f_m),
 ("",DIM,f_s),
 ("Scroll 33 - COWARDS WILL / BE HUNTED DOWN / AND / KILLED - is in the SCROLL array, is not on any square, is in",FG,f_s),
 ("no chest, and no thing anywhere in DUNGEON.DAT points at it. It cannot be reached in play.",RED,f_s),
 ("",DIM,f_s),
 ("Its text is not wasted, though. TEXT thing 123 is used twice: once by that orphan scroll and once as the wall",FG,f_s),
 ("inscription on level 11 at (25,10), which says exactly the same thing. It is the only TEXT thing in the game",FG,f_s),
 ("shared between two owners - and it is what makes the arithmetic work out: 125 TEXT things covering 91",FG,f_s),
 ("placements plus 35 scroll texts, with one shared. Not a single TEXT thing is unused.",GREEN,f_s)])
LEFTB=Y

X2=1240; Y=PANELB
d.text((X2,Y),"All 35 scrolls",fill=ACC,font=f_sh)
Y0=Y+32
half=18
for coli in range(2):
    yy=Y0
    for s in SC[coli*half:(coli+1)*half]:
        body=s['body'].split("\n")
        col = RED if s['kind']=='orphan' else (VIOLET if s['kind']=='chest' else FG)
        d.text((X2+coli*1000,yy),"scroll %2d   text thing %-3d   %s"%(s['i'],s['text'],s['where']),fill=col,font=f_m); yy+=18
        for L in body:
            d.text((X2+coli*1000+40,yy),"| %s"%L,fill=GOLD if s['kind']!='orphan' else RED,font=f_m); yy+=17
        yy+=8
RIGHTB=yy

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("scrolls.png"); print("ok",im2.size)
