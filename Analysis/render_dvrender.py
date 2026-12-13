import sys, os, struct, collections
exec(open("exchanger_base.py").read())     # PAL, raw, grid, g, WF, GW, wall(), background(), toimg()

def F(sz,bold=False,mono=False):
    if mono:
        try: return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc",sz)
        except: pass
    p="/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
BG=(18,18,22); FG=(228,228,234); DIM=(134,136,146); ACC=(255,205,110)
BOXBG=(32,32,40); BOXED=(88,88,102); CARD=(46,46,56)
GREEN=(140,225,155); RED=(255,130,120); BLUE=(120,200,255); GOLD=(255,215,90)
VIOLET=(182,162,240); CYAN=(120,230,225); PINK=(245,150,200)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_n=F(16,True)

G558b=raw(558); G562b=raw(562)
def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}
L562=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[("G038",76),
 ("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),("G045",16),
 ("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),("G052",2),("G053",6),
 ("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),
 ("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
O562=revlayout(G562b,L562)

# progressive paint
def stages():
    vp=background(); out=[("floor and ceiling",[r[:] for r in vp])]
    wall(vp,"D3L2"); wall(vp,"D3R2",True)
    wall(vp,"D3L"); wall(vp,"D3R"); wall(vp,"D3C")
    out.append(("+ D3L2, D3R2, D3L, D3R, D3C",[r[:] for r in vp]))
    wall(vp,"D2L"); wall(vp,"D2R")
    out.append(("+ D2L, D2R",[r[:] for r in vp]))
    wall(vp,"D1L"); wall(vp,"D1R"); wall(vp,"D1C")
    out.append(("+ D1L, D1R, D1C",[r[:] for r in vp]))
    wall(vp,"D0L"); wall(vp,"D0R")
    out.append(("+ D0L, D0R",[r[:] for r in vp]))
    return out

IMW,IMH=3400,1900
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - how the dungeon view is drawn",fill=FG,font=f_t)
d.text((40,72),"Back to front into a 224 x 136 buffer, with four blit primitives, one scratch bitmap, a block cache and no depth test anywhere.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h

X=40; Y=118
d.text((X,Y),"Back to front - the wall set painted in five passes",fill=ACC,font=f_sh); Y+=34
S=2
for k,(lab,vp) in enumerate(stages()):
    gx=X+k*(224*S+22)
    im.paste(toimg(vp,S),(gx,Y))
    d.rectangle([gx,Y,gx+224*S-1,Y+136*S-1],outline=BOXED)
    d.text((gx,Y+136*S+6),lab,fill=DIM if k else FG,font=f_l)
Y+=136*S+34

CA,CB,CC=40,1180,2320; CW=1060
y1=Y
y1=box(CA,y1,CW,"Four primitives, and that is all",ACC,[
 ("F132_xzzz_VIDEO_Blit(source, destination, Box, X, Y, srcByteWidth, dstByteWidth, transparentColor)",BLUE,f_m2),
 ("        the workhorse. Box is the DESTINATION rectangle; X and Y are the SOURCE offset - the comment in",FG,f_s),
 ("        DEFS.H on the FRAME structure labels them the other way round. A destination of NULL means blit",GOLD,f_s),
 ("        straight to Physbase(), the physical screen.",GOLD,f_s),
 ("F129_szzz_VIDEO_BlitShrinkWithPaletteChanges(src, dst, srcW, srcH, dstW, dstH, paletteChanges)",BLUE,f_m2),
 ("        nearest-neighbour downscale with a 16.16 fixed-point step, remapping colours as it goes.",FG,f_s),
 ("F133_xxxx_VIDEO_BlitBoxFilledWithMaskedBitmap(src, dst, mask, temp, Box, last, first, ...)",BLUE,f_m2),
 ("        tiles a box with a masked bitmap - floor ornaments, and the explosion pattern over the viewport.",FG,f_s),
 ("F130 / F131  flip a bitmap horizontally or vertically, in place.",BLUE,f_m2),
 ("F134 / F135  fill a bitmap or a box with one colour.",BLUE,f_m2),
 ("",FG,f_s),
 ("All of them are hand-written 68000 assembly operating on Atari ST bitplanes: sixteen pixels to a 'unit'",FG,f_s),
 ("of eight bytes, four bitplanes interleaved. M75_BITMAP_BYTE_COUNT(w,h) is (w/2)*h and the comment warns",FG,f_s),
 ("that the division must come first or the arithmetic overflows on a 320 x 200 bitmap.",FG,f_s)])
y1+=20
y1=box(CA,y1,CW,"The coordinate system",ACC,[
 ("typedef struct {                     typedef struct { unsigned char X1, X2, Y1, Y2; } BOX_BYTE;",BLUE,f_m2),
 ("        unsigned char Box[4];        typedef struct { int X1, X2, Y1, Y2; }           BOX_WORD;",BLUE,f_m2),
 ("        unsigned char ByteWidth;",BLUE,f_m2),
 ("        unsigned char Height;        G578_B_UseByteBoxCoordinates decides which of the two the blit",BLUE,f_m2),
 ("        unsigned char X, Y;          reads - a global mode flag rather than two functions.",BLUE,f_m2),
 ("} FRAME;",BLUE,f_m2),
 ("",FG,f_s),
 ("A FRAME is a complete blit instruction in eight bytes: where it lands, how wide the source is, and where",FG,f_s),
 ("in the source to start. G163_as_Graphic558_Frame_Walls[14] holds one per view square, and a ByteWidth of",FG,f_s),
 ("zero means 'do not draw this one at all' - which is how the D4 squares exist in the tables without ever",GOLD,f_s),
 ("being painted.",GOLD,f_s),
 ("Everything else in the view - wall ornaments, floor ornaments, door ornaments, door buttons, objects and",FG,f_s),
 ("creatures - has its own table of coordinate sets, indexed first by distance and then by view square:",FG,f_s),
 ("   G205_WallOrnamentCoordinateSets[8][13][6]     G206_FloorOrnamentCoordinateSets[3][9][6]",VIOLET,f_m2),
 ("   G207_DoorOrnamentCoordinateSets[4][3][6]      G208_DoorButtonCoordinateSets[1][4][6]",VIOLET,f_m2),
 ("   G218_ObjectCoordinateSets[3][10][5][2]        G224_CreatureCoordinateSets[3][11][5][2]",VIOLET,f_m2),
 ("Objects and creatures get x,y pairs only; the size comes from their aspect and the scale from the",FG,f_s),
 ("distance. G217_ObjectPileShiftSetIndices and G223_ShiftSets then jitter a pile of objects so that four",FG,f_s),
 ("things on one square do not stack in exactly the same place.",FG,f_s)])

y2=Y
y2=box(CB,y2,CW,"Scaling, and the block cache",ACC,[
 ("#define M78_SCALED_DIMENSION(dimension, scale) (((dimension * scale) + (scale >> 1)) >> 5)",BLUE,f_m2),
 ("",FG,f_s),
 ("Scale 32 is full size, so the shift is a divide by 32 with rounding. G215_auc_Graphic558_ProjectileScales",FG,f_s),
 ("is { 16, 19, 22, 25, 28, 32, 0 } and G216_auc_Graphic558_ExplosionBaseScales { 16, 23, 32, 32, 0 }.",GOLD,f_s),
 ("",FG,f_s),
 ("Nothing is stored per distance except the wall, floor, stairs and door sets. Everything else is shrunk on",FG,f_s),
 ("demand into a DERIVED BITMAP and cached:",FG,f_s),
 ("if (!F491_xzzz_CACHE_IsDerivedBitmapInCache(index)) {",BLUE,f_m2),
 ("        F129_BlitShrinkWithPaletteChanges(native, F492_mzzz_CACHE_GetDerivedBitmap(index), ...);",BLUE,f_m2),
 ("        F493_hzzz_CACHE_AddDerivedBitmap(index);",BLUE,f_m2),
 ("}",BLUE,f_m2),
 ("",FG,f_s),
 ("F491 returns TRUE if the bitmap is already built - and bumps its usage count - or allocates an empty block",FG,f_s),
 ("and returns FALSE so the caller fills it. Usage counts are reset once per game tick, so the cache evicts",FG,f_s),
 ("whatever has not been looked at this frame. C282_DERIVED_BITMAP_FIRST_PROJECTILE reserves 156 slots, six",FG,f_s),
 ("scales for each projectile bitmap; C104_DERIVED_BITMAP_FIRST_OBJECT reserves 178, two per object bitmap",FG,f_s),
 ("for D3 and D2; C438_DERIVED_BITMAP_FIRST_EXPLOSION 3 x 14 plus 15 for smoke.",FG,f_s),
 ("The magic projectiles are the exception: they scale with their own power, so they are never cached.",GOLD,f_s),
 ("",FG,f_s),
 ("One scratch bitmap serves the whole frame, allocated at the top of the heap each time F128 runs:",FG,f_s),
 ("G074_puc_Bitmap_Temporary = MEMORY_Allocate(M75_BITMAP_BYTE_COUNT(160, 111), TEMPORARY_ON_TOP_OF_HEAP);",BLUE,f_m2),
 ("160 x 111 is the size of an explosion bitmap - the renderer's scratch space is sized by its biggest",GOLD,f_s),
 ("explosion.",GOLD,f_s)])

y3=Y
d.text((CC,y3),"Distance is a palette remap",fill=ACC,font=f_sh); y3+=32
TBL=[("no change  G017",list(G562b[O562["G017"]:O562["G017"]+16]),FG),
     ("wall ornament D2  G199",list(G558b[3090:3106]),CYAN),
     ("wall ornament D3  G198",list(G558b[3106:3122]),CYAN),
     ("floor ornament D2  G214",list(G558b[1502:1518]),GREEN),
     ("floor ornament D3  G213",list(G558b[1518:1534]),GREEN),
     ("creature D2  G222",list(G558b[618:634]),VIOLET),
     ("creature D3  G221",list(G558b[634:650]),VIOLET),
     ("smoke  G212",list(G558b[1534:1550]),GOLD)]
d.rounded_rectangle([CC,y3,CC+CW,y3+40+len(TBL)*30],8,fill=CARD,outline=BOXED,width=1)
for c in range(16):
    d.rectangle([CC+300+c*44,y3+10,CC+300+c*44+40,y3+26],fill=PAL[c],outline=(70,70,80))
    d.text((CC+300+c*44+14,y3+12),"%d"%c,fill=(0,0,0) if c in (9,13,14,15) else (240,240,240),font=f_xs)
yy=y3+34
for nm,t,col in TBL:
    d.text((CC+14,yy+6),nm,fill=col,font=f_xs)
    for c in range(16):
        v=t[c]//10
        d.rectangle([CC+300+c*44,yy+2,CC+300+c*44+40,yy+24],fill=PAL[v],outline=(70,70,80))
        if v!=c: d.text((CC+300+c*44+14,yy+5),"%d"%v,fill=(255,120,120),font=f_xs)
    yy+=30
y3=y3+40+len(TBL)*30+16
y3=box(CC,y3,CW,None,FG,[
 ("Each table is sixteen bytes holding newColour x 10, so the identity table is { 0, 10, 20, ... 150 }.",FG,f_s),
 ("F129 applies one while it shrinks, so a wall ornament seen at D3 is not the same picture drawn smaller -",FG,f_s),
 ("it is drawn smaller AND remapped, losing its brightest colours to black. There is no per-pixel lighting",GOLD,f_s),
 ("anywhere in the engine; every depth cue is a table lookup.",GOLD,f_s),
 ("Colours 9 and 10 go to black in both creature tables, because those two are the creature replacement",FG,f_s),
 ("colours - CREATURE_REPLACEMENT_COLOR_SET carries two more entries of its own for exactly the D2 and D3",FG,f_s),
 ("cases, so each creature supplies its own distance shading.",GOLD,f_s)])


BY=max(y1,y2,y3)+40
d.text((CA,BY),"The seventeen squares the renderer visits",fill=ACC,font=f_sh)
gy=BY+40
d.rounded_rectangle([CA,BY+34,CA+CW,BY+34+430],8,fill=CARD,outline=BOXED,width=1)
GRID=[(1,0,'D4L','-2',False),(2,0,'D4C','-3',False),(3,0,'D4R','-1',False),
      (0,1,'D3L2','13',True),(1,1,'D3L','1',True),(2,1,'D3C','0',True),(3,1,'D3R','2',True),(4,1,'D3R2','12',True),
      (1,2,'D2L','4',True),(2,2,'D2C','3',True),(3,2,'D2R','5',True),
      (1,3,'D1L','7',True),(2,3,'D1C','6',True),(3,3,'D1R','8',True),
      (1,4,'D0L','10',True),(2,4,'D0C','9',True),(3,4,'D0R','11',True)]
CWID,CHGT=150,64
ox=CA+150; oy=gy+8
for cx,cy,nm,ix,drawn in GRID:
    x=ox+cx*CWID; y=oy+cy*CHGT
    col = GOLD if nm=='D0C' else (BLUE if drawn else RED)
    d.rounded_rectangle([x,y,x+CWID-8,y+CHGT-8],6,fill=(40,40,50) if drawn else (44,30,30),outline=col,width=2)
    d.text((x+14,y+8),nm,fill=col,font=f_b)
    d.text((x+14,y+28),"index %s"%ix,fill=(140,142,152),font=f_xs)
d.text((CA+20,gy+8),"drawn",fill=BLUE,font=f_xs)
d.text((CA+20,gy+26),"contents",fill=RED,font=f_xs)
d.text((CA+20,gy+40),"only",fill=RED,font=f_xs)
d.text((CA+20,gy+264),"the party",fill=GOLD,font=f_xs)
d.text((CA+20,gy+278),"stands at D0C",fill=GOLD,font=f_xs)
d.text((CA+16,gy+330),"F128 visits them in exactly this order: D4L, D4R, D4C - objects only, no walls, so a creature one square",fill=FG,font=f_s)
d.text((CA+16,gy+350),"further out can lean into frame - then D3L2 and D3R2 if they are walls, then left, right, centre at every",fill=FG,font=f_s)
d.text((CA+16,gy+370),"depth from D3 down to D0. Centre last at each depth, so it overlaps its neighbours correctly.",fill=FG,font=f_s)
e1=BY+34+430

d.text((CB,BY),"Cell order is a packed constant",fill=ACC,font=f_sh)
e2=box(CB,BY+34,CW,None,FG,[
 ("F115_DrawObjectsCreaturesProjectilesExplosions is given a CELL_ORDER: one hex digit per pass, read from",FG,f_s),
 ("the bottom up.",FG,f_s),
 ("   C3421_CELL_ORDER_BACKLEFT_BACKRIGHT_FRONTLEFT_FRONTRIGHT   0x3421",VIOLET,f_m2),
 ("   C0001_CELL_ORDER_BACKLEFT                                  0x0001",VIOLET,f_m2),
 ("   C0439_CELL_ORDER_DOORPASS2_FRONTRIGHT_FRONTLEFT            0x0439",VIOLET,f_m2),
 ("",FG,f_s),
 ("Digits 0 to 3 are the four cells of the square. Digits 8 and 9 are not cells at all - DOORPASS1 and",GOLD,f_s),
 ("DOORPASS2 - and say where the door bitmap goes between the passes. That is how one square can show an",GOLD,f_s),
 ("object behind a door and another in front of it.",GOLD,f_s),
 ("Nineteen of these constants exist, one for every combination the fourteen view squares need.",FG,f_s),
 ("",FG,f_s),
 ("There are six view cells, not four: 0 to 3 are the corners, 4 is C04_VIEW_CELL_ALCOVE and 5 is",FG,f_s),
 ("C05_VIEW_CELL_DOOR_BUTTON_OR_WALL_ORNAMENT. Half-square creatures use the same four values to mean left",FG,f_s),
 ("column, right column, back row and centre column instead.",FG,f_s)])
e2+=20
e2=box(CB,e2,CW,"Clicking is a by-product of drawing",ACC,[
 ("F008_MAIN_ClearBytes(G291_aauc_DungeonViewClickableBoxes, sizeof(...));",BLUE,f_m2),
 ("F009_MAIN_WriteSpacedBytes(G291_aauc_DungeonViewClickableBoxes, 6, 255, 4);",BLUE,f_m2),
 ("",FG,f_s),
 ("Cleared at the top of every frame and refilled as the renderer paints: four object cells, one alcove, and",FG,f_s),
 ("one door button or wall ornament. The hit test is not geometric - it is simply whatever was written last,",GOLD,f_s),
 ("which is why an object hidden behind a door cannot be clicked, and why the clickable region of a creature",GOLD,f_s),
 ("is the box of whatever object happened to be drawn over it.",GOLD,f_s),
 ("The 255 written into every fifth byte is the sentinel that marks a box as empty.",FG,f_s)])

d.text((CC,BY),"Odd corners",fill=ACC,font=f_sh)
e3=box(CC,BY+34,CW,None,FG,[
 ("The whole wall set is mirrored on half the squares:",FG,f_s),
 ("G076_B_UseFlippedWallAndFootprintsBitmaps = (MapX + MapY + Direction) & 1;",BLUE,f_m2),
 ("Odd parity swaps in pre-flipped copies of WALL_D3LCR, D2LCR, D1LCR, D0L and D0R and flips the floor; even",FG,f_s),
 ("parity flips the ceiling instead. One wall set reads as two for the cost of five mirrored bitmaps - and",GOLD,f_s),
 ("because it is a parity of position AND facing it is stable: the same corner always looks the same way",GOLD,f_s),
 ("round when you come back to it.",GOLD,f_s),
 ("The five flipped copies only exist if G661_B_LargeHeapMemory - on a small machine the walls are not",FG,f_s),
 ("mirrored at all, only the floor and ceiling.",FG,f_s),
 ("",FG,f_s),
 ("The 'LCR' in the bitmap names is literal. WALL_D3LCR is one 128-pixel-wide bitmap covering D3L, D3C and",FG,f_s),
 ("D3R; the frame table just says which slice to take. Five wall bitmaps cover all fourteen view squares:",FG,f_s),
 ("   WALL_D0L / D0R   graphic 85   32 x 136        WALL_D2LCR  graphic 87  144 x 71",FG,f_m2),
 ("   WALL_D1LCR       graphic 86  256 x 111        WALL_D3LCR  graphic 88  128 x 51",FG,f_m2),
 ("   WALL_D3L2 / D3R2 graphic 89   16 x 49  - the far edge sliver",FG,f_m2),
 ("",FG,f_s),
 ("F172_awzz_DUNGEON_SetSquareAspect fills a five-entry array - element type, then ornament ordinals or door",FG,f_s),
 ("state and a thing index - and the draw function switches on the element. Every square in the view is a",FG,f_s),
 ("little render script assembled just before it is executed.",FG,f_s),
 ("",FG,f_s),
 ("There is no depth test and no z-buffer. Correctness comes entirely from the order of the blits, which is",GOLD,f_s),
 ("why the D4 squares have to be visited at all: a creature standing one square beyond the far wall can",GOLD,f_s),
 ("still lean into the frame, and it has to be painted before anything nearer.",GOLD,f_s)])

im.save("dungeon_view_render.png"); print("ok",im.size,"end",max(e1,e2,e3))
