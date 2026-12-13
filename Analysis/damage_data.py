import sys, os, struct, collections, random
exec(open("armour_data.py").read())      # -> weapon_data too: WI, OINFO, ONAMES, AI, A_*, ANAMES, ...

G562=raw(562)
L562=[("G000",8),("G001",8),("G002",8)]+[("G%03d"%i,8) for i in range(3,17)]+ \
 [("G017",16),("G018",140),("G019",32),("G020",32),("G021",192),("G022",2),
  ("G023_OrderedCells",32),("G024_WoundMask",4),("G025",8),("G026",14),("G027",4),
  ("G028",8),("G029",16),("G030",276),("G031",2),("G032",8),("G033",8),("G034",8),
  ("G035",8),("G036",8),("G037",8),("G038",76),("G039",32),("G040",12),("G041",8),
  ("G042",128),("G043",128),("G044",16),("G045",16),("G046",4),("G047",4),("G048",8),
  ("G049",8),("G050_WoundDefFactor",6),("G051",2),("G052",2),("G053",6),("G054",32),
  ("G055",48),("G056",24),("G057",60),("G058",2),("G059",7),("G060",176),("G061",8),
  ("G062",8),("G063",8),("G064",16),("G065",16),("G066",2)]
O562=revlayout(G562,L562)
ORDEREDCELLS=[list(G562[O562["G023_OrderedCells"]+4*i:O562["G023_OrderedCells"]+4*i+4]) for i in range(8)]
WOUNDMASK=list(G562[O562["G024_WoundMask"]:O562["G024_WoundMask"]+4])
WOUNDDEFFACTOR=list(G562[O562["G050_WoundDefFactor"]:O562["G050_WoundDefFactor"]+6])

# ---------------------------------------------------------------- creatures
CNAMES=['Giant Scorpion','Swamp Slime','Giggler','Wizard Eye','Pain Rat','Ruster','Screamer',
 'Rock pile','Ghost','Stone Golem','Mummy','Black Flame','Skeleton','Couatl','Vexirk',
 'Magenta Worm','Trolin','Giant Wasp','Animated Armour','Materializer','Water Elemental',
 'Oitu','Demon','Lord Chaos','Red Dragon','Lord Order','Grey Lord']
ATTACKTYPE=["NORMAL","FIRE","SELF","BLUNT","SHARP","MAGIC","PSYCHIC","LIGHTNING"]
CI=[]
for i in range(27):
    o=676+26*i
    at=struct.unpack_from('>H',G559,o+2)[0]
    pr=struct.unpack_from('>H',G559,o+16)[0]
    rs=struct.unpack_from('>H',G559,o+18)[0]
    CI.append(dict(i=i,name=CNAMES[i],
        movTicks=G559[o+6],atkTicks=G559[o+7],defense=G559[o+8],hp=G559[o+9],
        attack=G559[o+10],poison=G559[o+11],dex=G559[o+12],
        attrib=at, size=at&3, nonMaterial=(at>>6)&1, archenemy=(at>>13)&1,
        levitate=(at>>5)&1, sideAttack=(at>>2)&1,
        props=pr, exp=(pr>>8)&0xF, fear=(pr>>4)&0xF,
        resist=rs, atkType=struct.unpack_from('>H',G559,o+24)[0]>>8,
        woundProb=struct.unpack_from('>H',G559,o+22)[0]))
for c in CI: c['atkTypeName']=ATTACKTYPE[c['atkType']]

# ---------------------------------------------------------------- rng helpers
R=random.Random(12345)
def rnd(n): return R.randrange(n) if n>0 else 0
def rnd2(): return R.randrange(2)
def rnd4(): return R.randrange(4)
def bounded(lo,v,hi): return max(lo,min(v,hi))

def spread(x):
    """the five lines both damage pipelines share"""
    x >>= 1
    x += rnd(x if x>0 else 1) + rnd4()
    x += rnd(x if x>0 else 1)
    x >>= 2
    x += rnd4() + 1
    return x

def stamina_adjusted(v, cur, mx):
    half = mx>>1
    if cur < half: v>>=1; return v + (v*cur)//half
    return v

def get_strength(strengthStat, weight, maxload, weaponStrength=0, skill=0,
                 curstam=None, maxstam=1000, handwound=False):
    s = rnd(16) + strengthStat
    one16 = maxload>>4
    if weight <= one16:
        s += weight - 12
    else:
        thr = one16 + ((one16-12)>>1)
        if weight <= thr: s += (weight-one16)>>1
        else:             s -= (weight-thr)<<1
    s += weaponStrength + (skill<<1)
    s = stamina_adjusted(s, maxstam if curstam is None else curstam, maxstam)
    if handwound: s >>= 1
    return bounded(0, s>>1, 100)

# ---------------------------------------------------------------- champion -> creature
def melee_damage(strengthStat, weaponType, maxload, creatureIdx, difficulty,
                 actionIndex, skillLevel, curstam=None, maxstam=1000,
                 diamondEdge=False, hardcleave=False, vorpal=False):
    """F231_izzz_GROUP_GetMeleeActionDamage, assuming the hit roll already succeeded"""
    ci=CI[creatureIdx]; dd=difficulty<<1
    w = WI[weaponType]
    dmgFactor=A_DMG[actionIndex]
    dmg = get_strength(strengthStat, w['weight'], maxload, w['strength'], skillLevel,
                       curstam, maxstam)
    if dmg==0: base=0
    else:
        dmg += rnd((dmg>>1)+1)
        dmg = (dmg*dmgFactor)>>5
        defense = rnd(32) + ci['defense'] + dd
        if diamondEdge:  defense -= defense>>2
        elif hardcleave: defense -= defense>>3
        base = rnd(32) + dmg - defense
    d2 = base
    if base<=1:
        d1 = rnd4()
        if d1==0: return 0
        d1 += 1
        d2 = base + rnd(16)
        if d2>0 or rnd2():
            d1 += rnd4()
            if rnd4()==0: d1 += max(0, d2 + rnd(16))
        base = d1
    base = spread(base)
    if vorpal and not ci['nonMaterial']:
        base >>= 1
        if base==0: return 0
    if rnd(64) < skillLevel: base += base + 10
    return base

# ---------------------------------------------------------------- creature -> champion
def creature_attack(creatureIdx, difficulty, parryLevel):
    """F230_ezzz_GROUP_GetChampionDamage up to the F321 call"""
    ci=CI[creatureIdx]; dd=difficulty<<1
    a = (rnd(16) + ci['attack'] + dd) - (parryLevel<<1)
    if a<=1:
        if rnd2(): return 0
        a = rnd4()+2
    a = spread(a)
    if rnd2(): a -= rnd((a>>1)+1) - 1
    return a

def wound_defense(vitality, armourDef, actionDef=0, shieldDef=0, partyShield=0,
                  wounded=False, sharp=False, sleeping=False):
    """F313_xxxx_CHAMPION_GetWoundDefense without the held-shield term"""
    wd = rnd((vitality>>3)+1)
    if sharp: wd >>= 1
    wd += actionDef + shieldDef + partyShield + armourDef
    if wounded: wd -= 8 + rnd4()
    if sleeping: wd >>= 1
    return bounded(0, wd>>1, 100)

def apply_damage(attack, attackType, defense, wisdom=45, antimagic=45, antifire=45,
                 spellShield=0, fireShield=0):
    """F321_AA29_CHAMPION_AddPendingDamageAndWounds_GetDamage, 1.2 path"""
    if attack<=0: return 0
    if attackType==0: return attack                     # C0_ATTACK_NORMAL: no defence at all
    if attackType==6:                                   # PSYCHIC
        f = 115 - wisdom
        return 0 if f<=0 else (attack*f)>>6
    if attackType==5:                                   # MAGIC  (BUG0_41: factor is always 170)
        attack = (attack*170)>>7; attack -= spellShield
    elif attackType==1:                                 # FIRE
        attack = (attack*170)>>7; attack -= fireShield
        if attack<=0: return 0
    elif attackType==2: defense >>= 1                   # SELF
    if attackType not in (5,6):
        attack = (attack*(130-defense))>>6
    return max(0, attack)

# ---------------------------------------------------------------- wound profiles
PARTNAME=["feet","legs","torso","head"]
def wound_profile(wp):
    """returns the 16ths for feet, legs, torso, head, from the four cumulative nibbles"""
    out=[]; prev=-1
    for k in range(4):
        n=(wp>>(4*k))&0xF
        out.append(max(0,n-prev)); prev=max(prev,n)
    return out
for c in CI: c['wprofile']=wound_profile(c['woundProb'])

# ---------------------------------------------------------------- hit rolls
def champion_dexterity(dexStat, load, maxload, sleeping=False):
    d = rnd(8) + dexStat
    d -= ((d>>1)*load)//maxload
    if sleeping: d>>=1
    return bounded(1+rnd(8), d>>1, 100-rnd(8))

def p_champion_hits(dexStat, load, maxload, creatureIdx, difficulty, hitProb, n=40000):
    ci=CI[creatureIdx]; dd=difficulty<<1; h=0
    for _ in range(n):
        if (champion_dexterity(dexStat,load,maxload) > rnd(32)+ci['dex']+dd-16) or rnd4()==0:
            h+=1
    return h/n            # ignores the IsLucky third chance, so this is a lower bound

def p_creature_hits(dexStat, load, maxload, creatureIdx, difficulty, n=40000):
    ci=CI[creatureIdx]; dd=difficulty<<1; h=0
    for _ in range(n):
        if (champion_dexterity(dexStat,load,maxload) < rnd(32)+ci['dex']+dd-16) or rnd4()==0:
            h+=1
    return h/n            # ignores IsLucky(60), so this is an upper bound

# ---------------------------------------------------------------- monte carlo
def mean_melee(strengthStat, weaponType, maxload, creatureIdx, difficulty,
               actionIndex, skillLevel, n=20000, **kw):
    s=0
    for _ in range(n): s+=melee_damage(strengthStat,weaponType,maxload,creatureIdx,
                                       difficulty,actionIndex,skillLevel,**kw)
    return s/n

def mean_creature(creatureIdx, difficulty, parryLevel, defense, n=20000):
    ci=CI[creatureIdx]; s=0
    for _ in range(n):
        a=creature_attack(creatureIdx,difficulty,parryLevel)
        s+=apply_damage(a,ci['atkType'],defense)
    return s/n

def wname_of(t): return ONAMES[OINFO[23+t]['type']]
def actionset_of(weaponType): return OINFO[23+weaponType]['actionSet']

# ---------------------------------------------------------------- F308_vzzz_CHAMPION_IsLucky
class Luck:
    def __init__(s, cur=45, mn=10, mx=45): s.cur, s.mn, s.mx = cur, mn, mx
    def roll(s, pct):
        if rnd2() and rnd(100) > pct: return True
        lucky = rnd(s.cur) > pct
        s.cur = bounded(s.mn, s.cur + (-2 if lucky else 2), s.mx)
        return lucky

def p_champion_hits2(dexStat, load, maxload, creatureIdx, difficulty, actionHitProb,
                     luckStat=45, n=40000):
    ci=CI[creatureIdx]; dd=difficulty<<1; L=Luck(luckStat,10,luckStat); h=0
    for _ in range(n):
        if (champion_dexterity(dexStat,load,maxload) > rnd(32)+ci['dex']+dd-16) \
           or rnd4()==0 or L.roll(75-actionHitProb): h+=1
    return h/n

def p_creature_hits2(dexStat, load, maxload, creatureIdx, difficulty,
                     luckStat=45, n=40000):
    ci=CI[creatureIdx]; dd=difficulty<<1; L=Luck(luckStat,10,luckStat); h=0
    for _ in range(n):
        if ((champion_dexterity(dexStat,load,maxload) < rnd(32)+ci['dex']+dd-16)
            or rnd4()==0) and not L.roll(60): h+=1
    return h/n
