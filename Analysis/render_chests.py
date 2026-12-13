import sys, os, struct, collections, csv
exec(open("inventory_base.py").read())
sys.path.insert(0,"../decomp/tools")
import dmthings as T, dmtext

G559=raw(559)
OI=[struct.unpack_from('>hBBH',G559,1958+6*i) for i in range(180)]
NAMES={int(r['index']):r['EN'] for r in csv.DictReader(open('object_names_3lang.csv'))}
BASE_INFO={7:0,9:1,10:127,5:23,6:69,8:2}
w0=T.Walk(SRC+"/files/DUNGEON.DAT",SRC+"/files/GRAPHICS.DAT")
BC=dmtext.BYTECOUNT
def objinfo(tt,i):
    v=struct.unpack_from('>H',w0.d,w0.thingOff[tt]+BC[tt]*i+2)[0]
    if tt==7: return 0
    if tt==9: return 1
    if tt==8: return 2+((v>>8)&0x7F)
    return BASE_INFO[tt]+(v&0x7F)
def iconof(tt,i):
    k=objinfo(tt,i); return OI[k][0] if 0<=k<180 else -1
def nextof(t):
    tt=(t>>10)&0xF; return struct.unpack_from('>H',w0.d,w0.thingOff[tt]+BC[tt]*(t&0x3FF))[0]
cloc={}
for mi,x,y,sq,cell,tt,idx in w0.things():
    if tt==9: cloc[idx]=(mi['level'],x,y,cell,T.SQ[(sq>>5)&7])
TY={5:'WEAPON',6:'ARMOUR',7:'SCROLL',8:'POTION',10:'JUNK',9:'CONTAINER'}
CHESTS=[]
for ci in range(w0.thingCount[9]):
    t=struct.unpack_from('>H',w0.d,w0.thingOff[9]+8*ci+2)[0]
    it=[]; n=0
    while t!=0xFFFE and n<40:
        it.append(((t>>10)&0xF,t&0x3FF)); t=nextof(t); n+=1
    CHESTS.append(dict(i=ci,where=cloc.get(ci),items=it))
NOCONT=[(i,OI[i][0]) for i in range(180) if not (OI[i][3]&0x0400)]

BASE=[row[:] for row in vp]
def restore():
    for y in range(VH): vp[y][:]=BASE[y]
def chest_panel(ch):
    restore()
    b=BOX("G032_Box_Panel"); blit(25,b[0],b[2],8)      # C025_GRAPHIC_PANEL_OPEN_CHEST
    ab=BOX("G033_Box_ArrowOrEye"); blit(18,ab[0],ab[2],8)
    for k,(tt,ii) in enumerate(ch['items'][:8]):
        sb=SLOTBOX[38+k]; icon(iconof(tt,ii),sb[0],sb[1])
    # the open chest icon in the action hand slot box
    sb=SLOTBOX[9]; icon(145,sb[0],sb[1])
    return [row[:] for row in vp]
def toimg(g,scale=1):
    h=len(g); wd=len(g[0]); im2=Image.new('RGB',(wd,h))
    im2.putdata([PAL[g[y][x]] for y in range(h) for x in range(wd)])
    return im2.resize((wd*scale,h*scale),Image.NEAREST) if scale>1 else im2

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
im=Image.new('RGB',(3200,2600),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the chests",fill=FG,font=f_t)
d.text((40,68),"Twelve of them, eight slots each, and a linked list that is unspooled into an array every time you open one.",fill=DIM,font=f_s)
def box(x,y,wd,title,tcol,lines):
    h=(46 if title else 14)+sum(19 if f is f_m else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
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
d.text((X,Y),"Open it by putting it in the action hand",fill=ACC,font=f_sh); Y+=32
for k,ci in enumerate((0,11,7,4)):
    ch=CHESTS[ci]
    shot(chest_panel(ch),"chest %d   %d object%s   L%d (%d,%d)"%(ci,len(ch['items']),"" if len(ch['items'])==1 else "s",ch['where'][0],ch['where'][1],ch['where'][2]),X+k*STEP,Y)
Y+=136*VS+34
PANELB=Y
Y=PANELB
d.text((X,Y),"The thing, and the eight slots",fill=ACC,font=f_sh); Y+=32
Y=box(X,Y,1240,None,FG,[
 ("typedef struct {                              THING G425_aT_ChestSlots[8];",BLUE,f_m),
 ("        THING Next;                           THING G426_T_OpenChest;",BLUE,f_m),
 ("        THING Slot;                           #define C144_ICON_CONTAINER_CHEST_CLOSED 144",BLUE,f_m),
 ("        unsigned int aUnreferenced :1;        #define C145_ICON_CONTAINER_CHEST_OPEN   145",BLUE,f_m),
 ("        unsigned int Type          :2;",BLUE,f_m),
 ("        unsigned int bUnreferenced :13;",BLUE,f_m),
 ("        unsigned int cUnreferenced;   /* BUG0_00 Useless code */",BLUE,f_m),
 ("} CONTAINER;",BLUE,f_m),
 ("",DIM,f_s),
 ("Eight bytes, of which two are never read and only two bits of a third are. All twelve chests have Type 0, but",FG,f_s),
 ("the unreferenced bits are not all zero - four of them carry 0x00F9 in that word, leftover data nothing reads.",FG,f_s),
 ("A chest holds a linked list, not an array: Slot points at the first",FG,f_s),
 ("object and each object's Next points at the following one, exactly like the list on a dungeon square.",FG,f_s),
 ("",DIM,f_s),
 ("Opening one flattens that list into an array of eight:",GOLD,f_s),
 ("",DIM,f_s),
 ("   G426_T_OpenChest = P692_T_Thing;",BLUE,f_m),
 ("   F038_AA07_OBJECT_DrawIconInSlotBox(C09_SLOT_BOX_INVENTORY_ACTION_HAND, C145_ICON_CONTAINER_CHEST_OPEN);",BLUE,f_m),
 ("   F020_aAA5_MAIN_BlitToViewport(GetNativeBitmapOrGraphic(C025_GRAPHIC_PANEL_OPEN_CHEST),",BLUE,f_m),
 ("                                 &G032_s_Graphic562_Box_Panel, C072_BYTE_WIDTH, C08_COLOR_RED);",BLUE,f_m),
 ("   ChestSlotIndex = 0;",BLUE,f_m),
 ("   Thing = P693_ps_Container->Slot;",BLUE,f_m),
 ("   while (Thing != C0xFFFE_THING_ENDOFLIST) {",BLUE,f_m),
 ("           F038_AA07_OBJECT_DrawIconInSlotBox(ChestSlotIndex + C38_SLOT_BOX_CHEST_FIRST_SLOT, GetIconIndex(Thing));",BLUE,f_m),
 ("           G425_aT_ChestSlots[ChestSlotIndex++] = Thing;",BLUE,f_m),
 ("           Thing = F159_rzzz_DUNGEON_GetNextThing(Thing);",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("   while (ChestSlotIndex < 8) {",BLUE,f_m),
 ("           F038_AA07_OBJECT_DrawIconInSlotBox(ChestSlotIndex + C38_SLOT_BOX_CHEST_FIRST_SLOT, CM1_ICON_NONE);",BLUE,f_m),
 ("           G425_aT_ChestSlots[ChestSlotIndex++] = C0xFFFF_THING_NONE;",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("There is no bound on the first loop. A chest holding nine objects writes G425_aT_ChestSlots[8] - past the end of",RED,f_s),
 ("an eight-entry array - and asks F038 for slot box 46, past the end of the forty-six-entry G030_as_Graphic562_",RED,f_s),
 ("SlotBoxes. Chaos Strikes Back 2.1 added the guard (CHANGE8_08_FIX: 'Make sure that no more than the first 8",FG,f_s),
 ("objects in a chest are drawn'). The player cannot cause it - only eight slot boxes are clickable - but the",FG,f_s),
 ("dungeon data could. It does not: the fullest chests in Dungeon Master hold exactly eight.",GREEN,f_s)])
Y+=18
Y=box(X,Y,1240,"Closing it",GREEN,[
 ("   Container->Slot = C0xFFFE_THING_ENDOFLIST;",BLUE,f_m),
 ("   for (ChestSlotIndex = 0; ChestSlotIndex < 8; ChestSlotIndex++) {",BLUE,f_m),
 ("           if ((Thing = G425_aT_ChestSlots[ChestSlotIndex]) != C0xFFFF_THING_NONE) {",BLUE,f_m),
 ("                   if (ProcessFirstChestSlot) {",BLUE,f_m),
 ("                           ProcessFirstChestSlot = FALSE;",BLUE,f_m),
 ("                           Generic->Next = C0xFFFE_THING_ENDOFLIST;",BLUE,f_m),
 ("                           Container->Slot = PreviousThing = Thing;",BLUE,f_m),
 ("                   } else {",BLUE,f_m),
 ("                           F163_amzz_DUNGEON_LinkThingToList(Thing, PreviousThing, CM1_MAPX_NOT_ON_A_SQUARE, 0);",BLUE,f_m),
 ("                           PreviousThing = Thing;",BLUE,f_m),
 ("                   }",BLUE,f_m),
 ("           }",BLUE,f_m),
 ("   }",BLUE,f_m),
 ("",DIM,f_s),
 ("The list is rebuilt from the array, skipping empty slots - so closing a chest silently compacts it. Take the",FG,f_s),
 ("third of five objects out and the two below it move up. Dungeon Master never clears G425_aT_ChestSlots on the",FG,f_s),
 ("way out either; the stale THING values simply sit there until the next chest overwrites them (CSB 2.1 added",FG,f_s),
 ("the clearing as CHANGE8_09_FIX).",FG,f_s)])
Y+=18
Y=box(X,Y,1240,"BUG0_48",RED,[
 ("F342_xxxx_INVENTORY_DrawPanel_Object opens with an unconditional close:",FG,f_s),
 ("",DIM,f_s),
 ("   F334_akzz_INVENTORY_CloseChest();  /* BUG0_48 The contents of a chest are reorganized when an object",BLUE,f_m),
 ("                                         with a statistic modifier is placed or removed on a champion */",BLUE,f_m),
 ("",DIM,f_s),
 ("Anything that redraws the panel closes and reopens the open chest, and closing compacts it. Put on the Crown of",FG,f_s),
 ("Nerra or a Moonstone while a chest is open and its contents shuffle up to fill the gaps. Chaos Strikes Back 2.0",FG,f_s),
 ("fixed it by only closing when the eye or mouth is being pressed; 2.1 reintroduced it while fixing something",FG,f_s),
 ("else. The reconstruction says so in the comment: 'This reintroduces BUG0_48 in CSB21EN'.",FG,f_s),
 ("",DIM,f_s),
 ("A related one, fixed in CSB 2.0 as CHANGE7_27_FIX, is that reopening an already-open chest was not detected at",FG,f_s),
 ("all - so the same refresh path could reorganise the contents on screen while the player watched.",FG,f_s)])
Y+=18
Y=box(X,Y,1240,"What may not go in a chest",VIOLET,[
 ("Each object type carries an AllowedSlots word in G237_as_Graphic559_ObjectInfo (graphic 559, offset 1958, 180",FG,f_s),
 ("entries of six bytes). MASK0x0400_CONTAINER is the bit that lets it into a chest.",FG,f_s),
 ("",DIM,f_s),
 ("   134 of the 180 object types may go in a chest",GREEN,f_m),
 ("    46 may not",RED,f_m),
 ("",DIM,f_s),
 ("The 46 are every full-size weapon and every large piece of armour - swords, axes, clubs, staves, bows, the",FG,f_s),
 ("torso and leg plates, all four shields, the Powertowers - plus the Boulder, the Zokathra Spell, and, first in",FG,f_s),
 ("the list, object info 1: the CHEST itself. No chest inside a chest.",GOLD,f_s),
 ("",DIM,f_s),
 ("Both forms of THE FIRESTAFF are barred (object info 30 and 68), which is the only reason the endgame item",FG,f_s),
 ("cannot be filed away in a box.",FG,f_s)])
LEFTB=Y

X2=1340; Y=PANELB
d.text((X2,Y),"All twelve chests",fill=ACC,font=f_sh); Y+=32
tot=collections.Counter()
for ch in CHESTS:
    wl=ch['where']
    d.text((X2,Y),"chest %2d   L%-2d (%2d,%2d) c%d %-10s  %d object%s"%(ch['i'],wl[0],wl[1],wl[2],wl[3],wl[4],
           len(ch['items']),"" if len(ch['items'])==1 else "s"),
           fill=GOLD if len(ch['items'])==8 else FG,font=f_m); Y+=18
    for tt,ii in ch['items']:
        ic=iconof(tt,ii); tot[TY.get(tt,tt)]+=1
        d.text((X2+40,Y),"| %-8s icon %3d  %s"%(TY.get(tt,tt),ic,NAMES.get(ic,'?')),fill=DIM,font=f_m); Y+=17
    Y+=8
Y+=6
Y=box(X2,Y,1200,None,FG,[
 ("Forty-three objects in twelve chests: %s."%(", ".join("%d %s"%(v,k.lower()) for k,v in sorted(tot.items(),key=lambda kv:-kv[1]))),GOLD,f_s),
 ("",DIM,f_s),
 ("Two chests are full to all eight slots - the food chest on level 1 at (2,31) and the larder on level 10 at",FG,f_s),
 ("(28,27), which holds nothing but four drumsticks, two cheeses and two loaves. Ten of the twelve sit on a",FG,f_s),
 ("corridor square, one is on a wall square (in an alcove) and two sit on open teleporter squares - level 2 at",FG,f_s),
 ("(0,26) with the Mirror of Dawn, and level 8 at (28,0) with the Green Gem.",FG,f_s),
 ("",DIM,f_s),
 ("Six of the game's 35 scrolls are inside chests, and the single WEAPON in any chest is the SLAYER on level 5.",FG,f_s)])

a=np.array(im); mask=(np.abs(a.astype(int)-np.array(BG)).sum(2)>10); ys,xs=np.where(mask)
im2=im.crop((0,0,min(im.width,xs.max()+41),min(im.height,ys.max()+41)))
im2.save("chests.png"); print("ok",im2.size)
