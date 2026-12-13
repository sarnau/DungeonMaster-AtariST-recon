import sys, os, struct, collections, math
exec(open("text_pipeline_data.py").read())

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
VIOLET=(182,162,240); CYAN=(120,230,225)
f_t=F(34,True); f_h=F(19,True); f_sh=F(21,True); f_s=F(14); f_m=F(13,mono=True)
f_l=F(12); f_b=F(14,True); f_xs=F(11); f_m2=F(12,mono=True); f_m3=F(15,mono=True); f_n=F(16,True)

IMW,IMH=3400,1960
im=Image.new('RGB',(IMW,IMH),BG); d=ImageDraw.Draw(im)
d.text((40,26),"Dungeon Master - the text and encoding pipeline",fill=FG,font=f_t)
d.text((40,72),"Every word in the game - wall inscriptions, floor messages, scrolls and the champions themselves - comes out of one 3498-byte blob and one decoder.",fill=DIM,font=f_s)

def box(x,y,wd,title,tcol,lines,pad=15):
    h=(46 if title else 14)+sum(19 if (f is f_m or f is f_m2) else 18 for _,_,f in lines)+14
    d.rounded_rectangle([x,y,x+wd,y+h],10,fill=BOXBG,outline=BOXED,width=2)
    if title: d.text((x+pad,y+11),title,fill=tcol,font=f_h)
    yy=y+(42 if title else 12)
    for t2,c,f in lines: d.text((x+pad,yy),t2,fill=c,font=f); yy+= 19 if (f is f_m or f is f_m2) else 18
    return y+h
def node(x,y,w,h,title,sub,col):
    d.rounded_rectangle([x,y,x+w,y+h],8,fill=CARD,outline=col,width=2)
    d.text((x+12,y+8),title,fill=col,font=f_n)
    yy=y+30
    for s in sub: d.text((x+12,yy),s,fill=(172,174,184),font=f_xs); yy+=14
def arrow(x1,y1,x2,y2,col=(140,142,152)):
    d.line([x1,y1,x2,y2],fill=col,width=2)
    a=math.atan2(y2-y1,x2-x1)
    for s in (-2.6,2.6):
        d.line([x2,y2,x2+11*math.cos(a+s),y2+11*math.sin(a+s)],fill=col,width=2)

# ---------------------------------------------------------------- A: pipeline
X=40; Y=118
d.text((X,Y),"One blob, one decoder, three string forms, five consumers",fill=ACC,font=f_sh); Y+=36
C1,C2,C3,C4,C5=40,400,780,1210,1700
node(C1,Y+150,330,96,"DUNGEON.DAT",["text data at offset %d"%DG.textOff,
    "%d words = %d bytes"%(DG.textWords,2*DG.textWords),"three 5-bit codes per word",
    "written by the dungeon editor"],GOLD)
node(C2,Y+150,340,96,"TEXT thing",["THING Next;","unsigned int Visible            :1;",
    "unsigned int Unreferenced       :2;","unsigned int TextDataWordOffset :13;"],GOLD)
node(C3,Y+150,390,96,"F168_DecodeText",["codes 0-27 characters, 28 separator,",
    "29 and 30 escapes, 31 end of text","one caller-supplied buffer",
    "MASK0x8000 decodes invisible texts"],CYAN)
arrow(C1+330,Y+198,C2-8,Y+198); arrow(C2+340,Y+198,C3-8,Y+198)
FORMS=[("INSCRIPTION","type 0 - codes kept raw","separator 0x80, terminator 0x81",VIOLET),
       ("MESSAGE","type 1 - codes to ASCII","leads with \\n, separator is a space",GREEN),
       ("SCROLL","type 2 - codes to ASCII","separator \\n, terminator \\0",BLUE)]
for k,(a,b1,b2,col) in enumerate(FORMS):
    yy=Y+40+k*120
    node(C4,yy,440,78,a,[b1,b2],col)
    arrow(C3+390,Y+198,C4-8,yy+39,col)
CONS=[("wall inscription","DUNVIEW.C:770 in F107","graphic 120 - 36 glyphs of 8x8",VIOLET,0),
      ("floor message","SENSOR.C:428, TIMELINE.C:504","message area, graphic 557 as ASCII",GREEN,1),
      ("end-game text","STARTND2.C:1820","message type, forced visible",GREEN,1),
      ("scroll panel","INVNTORY.C:409 in F341","graphic 557, every capital minus 64",BLUE,2),
      ("champion record","CHAMPION.C:166 in F280","parsed into fields, never shown",BLUE,2)]
for k,(a,b1,b2,col,fi) in enumerate(CONS):
    yy=Y+k*82
    node(C5,yy,430,70,a,[b1,b2],col)
    arrow(C4+440,Y+40+fi*120+39,C5-8,yy+35,col)
Y+=430

# ---------------------------------------------------------------- B: the word
CA,CB,CC=40,1180,2320; CW=1060
y1=Y
d.text((CA,y1),"Three codes to a word, one bit thrown away",fill=ACC,font=f_sh); y1+=34
EX=[('784C',[30,2,12]),('0271',[0,19,17]),('22FF',[8,23,31])]
def lblof(k,cs):
    c=cs[k]
    if k==1 and cs[0]==30: return "'THE '"
    if c==30: return "escape"
    if c==31: return "end"
    if c<26: return chr(65+c)
    return {26:"space",27:"'.'",28:"newline"}.get(c,"?")
bx=CA
for w,cs in EX:
    d.rounded_rectangle([bx,y1,bx+336,y1+132],8,fill=CARD,outline=BOXED,width=1)
    v=int(w,16); bits=format(v,'016b')
    d.text((bx+14,y1+12),"word 0x%s"%w,fill=FG,font=f_b)
    xx=bx+14
    for k,ch in enumerate(bits):
        grp = 0 if k==0 else (1 if k<6 else (2 if k<11 else 3))
        col=(90,92,102) if grp==0 else (GOLD,CYAN,GREEN)[grp-1]
        d.rectangle([xx,y1+36,xx+18,y1+58],fill=(38,38,46),outline=col)
        d.text((xx+5,y1+40),ch,fill=col,font=f_m2); xx+=20
    xx=bx+34
    for k,c in enumerate(cs):
        col=(GOLD,CYAN,GREEN)[k]
        d.text((xx,y1+68),"%2d"%c,fill=col,font=f_m3)
        d.text((xx-8,y1+92),lblof(k,cs),fill=col,font=f_xs)
        xx+=100
    d.text((bx+14,y1+110),"bit 15 unused",fill=(100,102,112),font=f_xs)
    bx+=352
y1+=146
y1=box(CA,y1,CW,None,FG,[
 ("TEXT thing 40, at word offset 655, is three words long and reads THE MATRIX - ten characters in six bytes.",FG,f_s),
 ("Bit 15 of all %d words in the region is zero: fifteen bits used, one wasted, %d bytes given away."%(DG.textWords,DG.textWords//16),GOLD,f_s)])
y1+=20
y1=box(CA,y1,CW,"The thirty-two codes",ACC,[
 ("code        inscription (type 0)           message and scroll (types 1 and 2)",DIM,f_m2),
 ("0 - 25      emitted raw, 0-25             'A' + code",FG,f_m2),
 ("26          emitted raw                    a space",FG,f_m2),
 ("27          emitted raw                    a full stop",FG,f_m2),
 ("28          0x80, the line separator       '\\n', or a space for a message",FG,f_m2),
 ("29          next code indexes G256         next code indexes G256",CYAN,f_m2),
 ("30          next code indexes G257         next code indexes G255",CYAN,f_m2),
 ("31          end - writes 0x81              end - writes '\\0'",FG,f_m2),
 ("",FG,f_s),
 ("An inscription keeps the raw code because the inscription font is indexed from 0; a message or a scroll is",FG,f_s),
 ("turned into ordinary ASCII. That single branch is the whole difference between the three string forms, and",FG,f_s),
 ("it is why the same TEXT thing can be a wall inscription and a scroll at the same time.",GOLD,f_s)])
y1+=20
y1=box(CA,y1,CW,"The escape tables, all three in graphic 559",ACC,[
 ("G257_InscriptionEscapeReplacementStrings[32][8]   at offset   4   escape 30, inscriptions",VIOLET,f_m2),
 ("G256_EscapeReplacementCharacters[32][2]           at offset 260   escape 29, both",CYAN,f_m2),
 ("G255_MessageAndScrollEscapeReplacementStrings[32][8] at offset 324  escape 30, messages and scrolls",GREEN,f_m2),
 ("",FG,f_s),
 ("G256   a b c d e f g h i j k l m n o p q r s t u v w x 0 1 2 3 4 5 6 7",CYAN,f_m),
 ("       lowercase a to x, then the digits 0 to 7 - and that is the whole of it.",FG,f_s),
 ("       y, z, 8 and 9 cannot be written in a Dungeon Master text at all.",GOLD,f_s),
 ("",FG,f_s),
 ("G255   0:'?'   1:'!'   2:'THE '   3:'YOU '   ...and twenty-eight empty slots",GREEN,f_m),
 ("G257   0:''    1:''    2:'THE '   3:'YOU '   ...the same two words, in inscription codes",VIOLET,f_m),
 ("",FG,f_s),
 ("Escape 30 is a four-entry dictionary. 'THE ' is used 43 times, 'YOU ' five times, '!' once and '?' never.",FG,f_s),
 ("For an inscription the '?' and '!' slots are empty strings, so an inscription physically cannot contain",GOLD,f_s),
 ("either mark - and escape 29 is never used anywhere in the game, so the lowercase table is dead weight.",GOLD,f_s),
 ("",FG,f_s),
 ("The question mark is doubly locked out. Glyph 28 of the inscription font IS a question mark, but 28 is the",RED,f_s),
 ("decoder's line separator, so it can never be emitted as a character - and G257 slot 0, the escape that",RED,f_s),
 ("would have supplied one, is an empty string. Somebody drew a question mark for a wall that can never show it.",RED,f_s)])

y1+=20
y1=box(CA,y1,CW,"And where a message finally lands - F047",ACC,[
 ("while (*string) {",BLUE,f_m2),
 ("        if (*string == '\\n') { string++; if (column || row) { column = 0; CreateNewRow(); } continue; }",BLUE,f_m2),
 ("        if (*string == ' ')  { string++; if (column != 53) PrintString(color, \" \"); continue; }",BLUE,f_m2),
 ("        do { word[i++] = *string++; } while (*string && *string != ' ' && *string != '\\n');",BLUE,f_m2),
 ("        if (column + i > 53) { column = 2; CreateNewRow(); }      /* wrapped lines indent by two */",BLUE,f_m2),
 ("        PrintString(color, word);",BLUE,f_m2),
 ("}",BLUE,f_m2),
 ("",FG,f_s),
 ("Word wrap at 53 columns, into a 54-byte buffer - a single word of 54 characters would overrun it, and the",GOLD,f_s),
 ("longest word in the whole dungeon is ADVENTURERS. A wrapped line is indented by two columns, which is why",GOLD,f_s),
 ("a long message in the message area has a hanging indent nobody ever asked for.",GOLD,f_s),
 ("The leading '\\n' that F168 puts in front of every MESSAGE is what forces a new row before the text starts -",FG,f_s),
 ("unless the cursor is already at the very beginning, in which case it is quietly skipped.",FG,f_s)])

# ---------------------------------------------------------------- C: fonts
y2=Y
d.text((CB,y2),"Three fonts, and a second encoding on top of the first",fill=ACC,font=f_sh); y2+=34
def fontstrip(x,y,gi,scale,n,idxs,label,col):
    if gi==120:
        g=grid(gi); h=len(g); cw=8
    else:
        g=None; h=6; cw=6
    wpx=n*cw
    im2=Image.new('RGB',(wpx,h),(28,28,34))
    for k,ci in enumerate(idxs):
        for r in range(h):
            for c in range(cw if gi==120 else 5):
                if gi==120:
                    v=g[r][ci*8+c]
                    if v!=10: im2.putpixel((k*cw+c,r),PAL[v])
                else:
                    if (FONT[r*128+ci]>>(4-c))&1: im2.putpixel((k*cw+c,r),col)
    im.paste(im2.resize((wpx*scale,h*scale),Image.NEAREST),(x,y))
    return h*scale
d.rounded_rectangle([CB,y2,CB+CW,y2+320],8,fill=CARD,outline=BOXED,width=1)
d.text((CB+14,y2+10),"graphic 120 - the inscription font, 288 x 8, thirty-six 8 x 8 glyphs",fill=VIOLET,font=f_b)
hh=fontstrip(CB+14,y2+32,120,3,36,list(range(36)),"",None)
d.text((CB+14,y2+40+hh),"codes 0-25 are the letters, 26 a space, 27 a full stop - then eight",fill=DIM,font=f_xs)
d.text((CB+14,y2+54+hh),"glyphs the decoder can never reach, because for an inscription",fill=DIM,font=f_xs)
d.text((CB+14,y2+68+hh),"it only ever emits a value below 28.  Glyph 28 is a question mark.",fill=RED,font=f_xs)
fontstrip(CB+520,y2+38+hh,120,4,10,list(range(26,36)),"",None)
d.text((CB+520,y2+74+hh),"  26      27      28      29      30      31      32      33      34      35",fill=(120,122,132),font=f_xs)
d.text((CB+14,y2+126),"graphic 557 codes 65-90 - the interface alphabet, 5 x 6",fill=GREEN,font=f_b)
fontstrip(CB+14,y2+146,557,5,26,list(range(65,91)),"",(228,228,234))
d.text((CB+14,y2+196),"graphic 557 codes 1-26 - the scroll alphabet, same font, different glyphs",fill=BLUE,font=f_b)
fontstrip(CB+14,y2+216,557,5,26,list(range(1,27)),"",(230,205,120))
d.text((CB+14,y2+266),"F340 rewrites the string in place: *Character -= 64 for every capital, which moves A-Z from 65-90 into",fill=FG,font=f_xs)
d.text((CB+14,y2+280),"1-26 where a second, slanted alphabet lives. Digits, spaces and full stops are untouched, which is why a",fill=FG,font=f_xs)
d.text((CB+14,y2+294),"scroll's numbers and punctuation are drawn plain while its letters are calligraphic.",fill=FG,font=f_xs)
y2+=336
y2=box(CB,y2,CW,"How an inscription is actually painted - F107",ACC,[
 ("bitmap = GetNativeBitmapOrGraphic(C120_GRAPHIC_INSCRIPTION_FONT);",BLUE,f_m2),
 ("do {   count = 0;  c = string;",BLUE,f_m2),
 ("        while (*c++ < 128) count++;              /* a line ends at 0x80 or 0x81 */",BLUE,f_m2),
 ("        Box.X2 = (Box.X1 = 112 - (count << 2)) + 7;",BLUE,f_m2),
 ("        Box.Y1 = (Box.Y2 = G203_InscriptionLineY[line++]) - 7;",BLUE,f_m2),
 ("        while (count--) { Blit(bitmap, viewport, &Box, *string++ << 3, 0, ...); Box.X1 += 8; Box.X2 += 8; }",BLUE,f_m2),
 ("} while (*string++ != 129);",BLUE,f_m2),
 ("",FG,f_s),
 ("The glyph is picked by multiplying the code by 8 to get an x offset into the strip - the raw code IS the",FG,f_s),
 ("coordinate. Centring is 112 - 4 * count, because the glyphs are 8 pixels wide and 112 is the middle of the",FG,f_s),
 ("224-pixel viewport. Four lines at most, at the y values in G203_ac_Graphic558_InscriptionLineY.",FG,f_s),
 ("An escape-29 code inside an inscription would put an ASCII letter into a string that is read as glyph",GOLD,f_s),
 ("indices, and blit from 8 * 97 pixels into a strip that is 288 wide. Nothing in the game does it.",GOLD,f_s)])
y2+=20
y2=box(CB,y2,CW,"A third encoding, on top of the other two",ACC,[
 ("The champion records on level 0 are TEXT things decoded as scrolls, and then read a second time as data:",FG,f_s),
 ("value = 0;  for (i = 0; i < characterCount; i++) value = (value << 4) + (*string++ - 'A');",BLUE,f_m2),
 ("",FG,f_s),
 ("F279_xxxx_CHAMPION_GetDecodedValue treats the letters A to P as base-16 digits, so ELIJA's health arrives",FG,f_s),
 ("as five-bit codes, becomes the ASCII 'AADM', and finally becomes 0x003C = 60. Three encodings deep, and the",FG,f_s),
 ("middle one exists only because the decoder had nowhere else to put the result.",GOLD,f_s)])

# ---------------------------------------------------------------- D: stats
y3=Y
d.text((CC,y3),"What is actually in there",fill=ACC,font=f_sh); y3+=34
ins=sum(1 for i in range(len(TEXTS)) if any(o[0]=='square' for o in OWNER.get(i,[])))
y3=box(CC,y3,CW,None,FG,[
 ("%-34s %6d"%("TEXT things",len(TEXTS)),FG,f_m),
 ("%-34s %6d"%("  visible",sum(1 for t in TEXTS if t[2])),FG,f_m),
 ("%-34s %6d"%("  invisible",sum(1 for t in TEXTS if not t[2])),FG,f_m),
 ("%-34s %6d"%("words of text data",DG.textWords),FG,f_m),
 ("%-34s %6d"%("bytes of text data",2*DG.textWords),FG,f_m),
 ("%-34s %6d"%("codes stored",TOTCODES),FG,f_m),
 ("%-34s %6d"%("characters decoded",TOTCHARS),FG,f_m),
 ("%-34s %6s"%("stored size against plain ASCII","%.0f%%"%(200.0*DG.textWords/TOTCHARS)),GOLD,f_m),
 ("%-34s %6s"%("  if bit 15 were used too","%.0f%%"%(100.0*TOTCODES*5/8/TOTCHARS)),GOLD,f_m),
 ("",FG,f_s),
 ("Every one of the 125 TEXT things has an owner and the text region is exactly full: the last word used is",FG,f_s),
 ("word %d of %d. Nothing is wasted except that one bit per word."%(DG.textWords,DG.textWords),FG,f_s),
 ("91 of them belong to a square and 34 to a scroll - which is 125 exactly, because the thirty-fifth scroll is",FG,f_s),
 ("the orphan and shares a wall's text.",FG,f_s)])
y3+=20
y3=box(CC,y3,CW,"The alphabet Dungeon Master actually uses",ACC,[
 ("Every character in every text in the game:",FG,f_s),
 ("   A B C D E F G H I J K L M N O P R S T U V W X Y Z   space   .   !   newline",GOLD,f_m2),
 ("",FG,f_s),
 ("Twenty-five letters. The letter Q appears in no Dungeon Master text at all - code 16 is never once",RED,f_s),
 ("stored in the whole 3498-byte region. Neither is code 29, the escape that would have given access to",RED,f_s),
 ("lowercase and digits.",RED,f_s),
 ("So of the thirty-two codes, two are never used, and of the sixty-four escape replacements, four.",FG,f_s),
 ("There is no comma, no apostrophe, no question mark and no digit anywhere in the dungeon's prose. The",FG,f_s),
 ("apostrophe in RABBIT'S FOOT comes from the object-name list in graphic 556, which is a different table",FG,f_s),
 ("entirely and plain 7-bit ASCII with the top bit marking the end of each name.",FG,f_s)])
y3+=20
y3=box(CC,y3,CW,"Visible is a switch, not a property",ACC,[
 ("Thirty-two of the 125 texts start with Visible = 0, and F168 refuses to decode them:",FG,f_s),
 ("if ((Text.Visible) || M07_GET(TextType, MASK0x8000_DECODE_EVEN_IF_INVISIBLE)) { ...decode... }",BLUE,f_m2),
 ("",FG,f_s),
 ("Twenty-eight of the thirty-two are only ever read WITH that mask: the 24 champion records on level 0 and the",FG,f_s),
 ("four end-game texts parked on level 12 at (0,0), which STARTND2 reads in order using the A, B, C, D",FG,f_s),
 ("characters that begin each of them.",FG,f_s),
 ("The other four are switched on during play. Two timeline events - the square event and the wall event - set,",GOLD,f_s),
 ("clear or toggle the bit on every TEXT thing they find, and if a text becomes visible while the party is",GOLD,f_s),
 ("standing on that very square, the message is decoded and printed on the spot:",GOLD,f_s),
 ("   WELCOME BACK BRAVE ADVENTURERS.      level 0  (1,4)     a corridor message",VIOLET,f_m2),
 ("   YOU WILL REGRET THAT.                level 3  (6,4)     a wall inscription",VIOLET,f_m2),
 ("   SHORTCUT BACK                        level 3  (15,17)   a wall inscription",VIOLET,f_m2),
 ("   READING ROOM / KEEP OUT              level 6  (27,6)    a wall inscription",VIOLET,f_m2),
 ("",FG,f_s),
 ("F172, building the square aspect, checks Visible before it will even consider drawing an inscription - and",FG,f_s),
 ("stores the thing in one global, which is BUG0_76: put different texts on different sides of the same wall",GOLD,f_s),
 ("and every side shows the last one. A text on the side you are facing away from is skipped entirely.",GOLD,f_s)])
y3+=20
y3=box(CC,y3,CW,"One text, two owners",ACC,[
 ("TEXT thing 123 decodes to COWARDS WILL / BE HUNTED DOWN / AND / KILLED. It is the wall inscription on",FG,f_s),
 ("level 11 at (25,10) cell 3 - and it is also what scroll 33 points at.",FG,f_s),
 ("Scroll 33 is on no square, in no chest and in nobody's hands: nothing in DUNGEON.DAT points at it, so the",GOLD,f_s),
 ("player can never read it. The TEXT thing survives only because the wall still uses it.",GOLD,f_s),
 ("It is the only TEXT thing in the game with two owners, and it is what makes the arithmetic come out:",FG,f_s),
 ("91 square placements plus 35 scrolls is 126, but there are only 125 TEXT things - because those two share",FG,f_s),
 ("one. Not a single TEXT thing in Dungeon Master is unused.",FG,f_s),
 ("",FG,f_s),
 ("The same TEXT thing serving a wall and a scroll is only possible because the type is chosen by the CALLER,",BLUE,f_s),
 ("not stored in the thing. F107 asks for C0_TEXT_TYPE_INSCRIPTION and gets glyph codes; F341 asks for",BLUE,f_s),
 ("C2_TEXT_TYPE_SCROLL and gets ASCII. Same 22 words of data, two completely different strings.",BLUE,f_s)])

im.save("text_pipeline.png"); print("ok",im.size,"cols",y1,y2,y3)
