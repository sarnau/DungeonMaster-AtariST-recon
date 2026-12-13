import sys, os, struct
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
items,st,un=read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
PAL=[st_to_rgb(c) for c in palettes_from_item562(items,st,un)[0]]
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def grid(i):
    w,h,stride,px,_=expand(raw(i)); return [[px[r*stride+c] for c in range(w)] for r in range(h)]
def revlayout(blob,lay):
    t=0;o={}
    for n,s in lay:
        if s>1 and t&1: t+=1
        o[n]=t; t+=s
    assert t==len(blob),(t,len(blob))
    return {n:len(blob)-(o[n]+s) for n,s in lay}
FONT=raw(557)
G560=raw(560)
L560=[("G485",24),("G486",6),("G487",200),("G488",2),("G489",352),("G490",300),("G491",44),
      ("G492",44),("G493",44),("G494",44),("G495",44),("G496",44),("G497",44),("G498",16),
      ("G499",8),("G500",8),("G501",8),("G502",8),("G503",8),("G504",8)]
O560=revlayout(G560,L560)
BASECOST=[list(G560[O560["G485"]+6*r:O560["G485"]+6*r+6]) for r in range(4)]
MULT=list(G560[O560["G486"]:O560["G486"]+6])
G561=raw(561)
L561=[("G445",48),("G446",24),("G447",192),("G448",108),("G449",456),("G450",36),
 ("G451",36),("G452",60),("G453",60),("G454_SpellArea",108),("G455",156),("G456",108),("G457",48),
 ("G458",28),("G459",28),("G460",12),("G461",8),("G462",16),("G463",32),
 ("G464_SpellBoxes",56),("G465",8),("G466",8),("G467",8),("G468",8),("G469",8),
 ("G470",8),("G471",24),("G472",36),("G473",48),("G474",60),("G475",24),("G476",36),
 ("G477",48),("G478",60)]
O561=revlayout(G561,L561)
SPELLBOX=[struct.unpack_from('>4h',G561,O561["G464_SpellBoxes"]+8*i) for i in range(7)]
G562=raw(562)
L562=[("G%03d"%i,8) for i in range(17)]+[("G017",16),("G018",140),("G019",32),("G020",32),
 ("G021",192),("G022",2),("G023",32),("G024",4),("G025",8),("G026",14),("G027",4),("G028",8),
 ("G029",16),("G030",276),("G031",2)]+[("G%03d"%i,8) for i in range(32,38)]+[("G038",76),
 ("G039",32),("G040",12),("G041",8),("G042",128),("G043",128),("G044",16),("G045",16),
 ("G046",4),("G047",4),("G048",8),("G049",8),("G050",6),("G051",2),("G052",2),("G053",6),
 ("G054",32),("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),
 ("G061",8),("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
O562=revlayout(G562,L562)
SPELLAREA=struct.unpack_from('>4h',G562,O562["G000"])   # 224 319 42 74

ROWS=[["LO","UM","ON","EE","PAL","MON"],
      ["YA","VI","OH","FUL","DES","ZO"],
      ["VEN","EW","KATH","IR","BRO","GOR"],
      ["KU","ROS","DAIN","NETA","RA","SAR"]]
ROWNAME=["power","elemental influence","form","class / alignment"]
SKN=['Fighter','Ninja','Priest','Wizard','Swing','Thrust','Club','Parry','Steal','Fight',
     'Throw','Shoot','Identify','Heal','Influence','Defend','Fire','Air','Earth','Water']
KIND={1:'potion',2:'projectile',3:'other'}
OTHER={0:'LIGHT',1:'DARKNESS',2:'THIEVES EYE',3:'INVISIBILITY',4:'PARTY SHIELD',
       5:'MAGIC TORCH',6:'FOOTPRINTS',7:'ZOKATHRA',8:'FIRE SHIELD'}
EXPL={0:'FIREBALL',1:'SLIME',2:'LIGHTNING BOLT',3:'HARM NON-MATERIAL',4:'OPEN DOOR',
      6:'POISON BOLT',7:'POISON CLOUD'}
POTION={0:'MON POTION',1:'UM POTION',2:'DES POTION',3:'VEN POTION',4:'SAR POTION',5:'ZO POTION',
        6:'ROS POTION',7:'KU POTION',8:'DANE POTION',9:'NETA POTION',10:'BRO POTION',
        11:'MA POTION',12:'YA POTION',13:'EE POTION',14:'VI POTION'}
NAME=["Shield","Footprints","Invisibility","Poison Cloud","Thieves' Eye","Lightning Bolt",
      "Light","Torch","Fireball","Strength potion","Fire Shield","Harm Non-Material",
      "Poison Bolt","Darkness","Open Door","Shield potion","Stamina potion","Wisdom potion",
      "Vitality potion","Health potion","Antidote potion","Dexterity potion","Mana potion",
      "Poison potion","Zokathra"]
EFFECT=["party defense +4(n+1), for (4(n+1))^2 ticks","reveals the party's own scent trail",
        "creatures cannot see the party","poison cloud explosion","see through walls onto the map",
        "lightning bolt explosion","party light +4(n+1), 10000+((p-8)<<9) ticks",
        "party light, 2000+((p-3)<<7) ticks","fireball explosion","strength +power/35+5",
        "fire resistance, (p*p)+100","the only spell that hurts non-material creatures",
        "poison bolt explosion","party light -p/4, 98 ticks","opens or toggles a door",
        "champion shield defense","restores stamina","wisdom +power/25+8","vitality +power/25+8",
        "heals and removes wounds","cures poison","dexterity +power/25+8","restores mana",
        "throwable: bursts into a poison cloud","conjures a ZOKATHRA gem into a free hand"]

SPELLS=[]
for i in range(25):
    sym,lvl,ski,att=struct.unpack_from('>IBBH',G560,O560["G487"]+8*i)
    ch=[(sym>>16)&0xFF,(sym>>8)&0xFF,sym&0xFF]
    runes=[(k+1,c-96-(k+1)*6) for k,c in enumerate(ch) if c]
    kind=att&15; typ=(att>>4)&0x3F; dur=(att>>10)&0x3F
    eff = POTION[typ] if kind==1 else (EXPL.get(typ,'?%d'%typ) if kind==2 else OTHER.get(typ,'?%d'%typ))
    mana=[BASECOST[0][p]+sum((BASECOST[s][x]*MULT[p])>>3 for s,x in runes) for p in range(6)]
    SPELLS.append(dict(i=i,runes=runes,text=" ".join(ROWS[s][x] for s,x in runes),
                       chars=[96+s*6+x for s,x in runes],
                       base=lvl,skill=ski,skillname=SKN[ski],kind=KIND[kind],type=typ,
                       dur=dur,target=eff,mana=mana,name=NAME[i],effect=EFFECT[i],attr=att))
