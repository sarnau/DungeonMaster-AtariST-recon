import sys, os, struct, json, collections
exec(open("junk_data.py").read())   # -> ONAMES, OINFO, FOOD, G559, PAL, grid, ...

CH = json.load(open("champ_data.json"))
CHAMPS = [CH[k] for k in sorted(CH, key=lambda k: int(k))]

# ---------------------------------------------------------------- food table
FOODNAME = [ONAMES[OINFO[127+29+i]['type']] for i in range(8)]
FOODTBL  = list(zip(FOODNAME, FOOD))

# ---------------------------------------------------------------- time criteria
def timecrit(t):
    return (((t & 0x0080) + ((t & 0x0100) >> 2)) + ((t & 0x0040) << 2)) >> 2
TCSEQ = [timecrit(64*i) for i in range(8)]          # order of the 8 slots
TCVALS = sorted(set(TCSEQ))

def duty(threshold):
    """how many of the 8 slots in a 512-tick cycle satisfy timeCriteria < threshold"""
    return sum(1 for v in TCSEQ if v < threshold)

# ---------------------------------------------------------------- F331 model
def bounded(lo, v, hi): return max(lo, min(v, hi))

class C:
    def __init__(s, maxH, maxS, maxM, vit, wis, curH=None, curS=None, curM=0):
        s.maxH, s.maxS, s.maxM = maxH, maxS, maxM
        s.vit, s.wis = vit, wis
        s.curH = maxH if curH is None else curH
        s.curS = maxS if curS is None else curS
        s.curM = curM
        s.food = 1500; s.water = 1500
        s.dmg = 0

    def dec_stamina(s, dec):
        st = s.curS - dec
        if st <= 0:
            s.curS = 0
            d = (-st) >> 1
            s.dmg += d
            s.curH = max(0, s.curH - d)
        else:
            s.curS = min(st, s.maxS)

def f331(ch, gametime, sleeping=False, delay=0, wizlvl=1, priestlvl=1):
    """one call of F331 for one champion (v1.2 code path). returns a trace dict"""
    tc = timecrit(gametime)
    tr = dict(tc=tc, mana=0, manacost=0, cycles=0, iters=0,
              food=0, water=0, stam=0, health=0)
    # --- mana
    if ch.curM < ch.maxM and tc < ch.wis + wizlvl + priestlvl:
        g = ch.maxM // 40
        if sleeping: g <<= 1
        g += 1
        cost = g * max(7, 16 - (wizlvl + priestlvl))
        ch.dec_stamina(cost)
        gain = min(g, ch.maxM - ch.curM)
        ch.curM += gain
        tr['mana'] = gain; tr['manacost'] = cost
    elif ch.curM > ch.maxM:
        ch.curM -= 1
    # --- stamina / food / water
    cycles = 4
    mag = ch.maxS
    while True:
        mag >>= 1
        if ch.curS < mag: cycles += 2
        else: break
    tr['cycles'] = cycles
    loss = 0
    amount = bounded(1, (ch.maxS >> 8) - 1, 6)
    if sleeping: amount <<= 1
    if delay > 80:
        amount += 1
        if delay > 250: amount += 1
    f0, w0 = ch.food, ch.water
    n = 0
    while True:
        n += 1
        above = (cycles <= 4)
        if ch.food < -512:
            if above:
                loss += amount; ch.food -= 2
        else:
            if ch.food >= 0: loss -= amount
            ch.food -= 2 if above else (cycles >> 1)
        if ch.water < -512:
            if above:
                loss += amount; ch.water -= 1
        else:
            if ch.water >= 0: loss -= amount
            ch.water -= 1 if above else (cycles >> 2)
        cycles -= 1
        if not (cycles and ((ch.curS - loss) < ch.maxS)): break
    s0 = ch.curS
    ch.dec_stamina(loss)
    ch.food = max(ch.food, -1024); ch.water = max(ch.water, -1024)
    tr.update(iters=n, food=ch.food - f0, water=ch.water - w0,
              stam=ch.curS - s0, loss=loss, amount=amount)
    # --- health
    if ch.curH < ch.maxH and ch.curS >= (ch.maxS >> 2) and tc < ch.vit + 12:
        g = (ch.maxH >> 7) + 1
        if sleeping: g <<= 1
        gain = min(g, ch.maxH - ch.curH)
        ch.curH += gain
        tr['health'] = gain
    return tr

# ---------------------------------------------------------------- derived per champion
def profile(c, wl=1, pl=1):
    mh, ms, mm = c['Health'], c['Stamina'], c['Mana']
    vit, wis = c['Stats'][4], c['Stats'][3]
    return dict(
        name=c['Name'], mh=mh, ms=ms, mm=mm, vit=vit, wis=wis,
        hgain=(mh >> 7) + 1,
        samount=bounded(1, (ms >> 8) - 1, 6),
        mgain=mm // 40 + 1,
        mcost=(mm // 40 + 1) * max(7, 16 - (wl + pl)),
        hduty=duty(vit + 12),
        mduty=duty(wis + wl + pl),
    )
PROF = [profile(c) for c in CHAMPS]

# ---------------------------------------------------------------- food burn vs stamina
def burn(maxS, frac, sleeping=False, delay=0):
    """returns (cycles, iterations, food, water, stamina) for a champion at
       CurrentStamina = frac*MaxStamina with full food and water"""
    ch = C(100, maxS, 0, 40, 40, curH=100, curS=int(maxS*frac))
    t = f331(ch, 0, sleeping, delay)
    return t

# ---------------------------------------------------------------- poison
CNAMES=['Giant Scorpion','Swamp Slime','Giggler','Wizard Eye','Pain Rat','Ruster','Screamer',
 'Rock pile','Ghost','Stone Golem','Mummy','Black Flame','Skeleton','Couatl','Vexirk',
 'Magenta Worm','Trolin','Giant Wasp','Animated Armour','Materializer','Water Elemental',
 'Oitu','Demon','Lord Chaos','Red Dragon','Lord Order','Grey Lord']
CINFO=[]
for i in range(27):
    o=676+26*i
    CINFO.append(dict(i=i,name=CNAMES[i],
        atk=G559[o+10], poison=G559[o+11],
        attackticks=G559[o+7], hp=G559[o+9]))
POISONERS=[c for c in CINFO if c['poison']]

def poison_chain(n):
    """F322 chain for an initial attack value n: (events, total damage, ticks)"""
    dmg=0; ev=0; a=n
    while True:
        dmg += max(1, a>>6); ev += 1
        a -= 1
        if not a: break
    return ev, dmg, (ev-1)*36

def adjusted_poison(p):
    """F307 with BUG0_41: the Megamax bug makes the current statistic read as 0,
       so the factor is always 170 -> (attack*170)>>7"""
    return (p*170)>>7

# ---------------------------------------------------------------- timing
VBL = 1/50.0                 # PAL vertical blank
TICK_AWAKE  = 11*VBL         # G318 = 10 -> stop waiting after 11 vertical blanks
TICK_ASLEEP = 1*VBL          # G318 = 0  -> stop waiting after 1
PERIOD_AWAKE, PERIOD_ASLEEP = 64, 16

def survival(unit_per_call, span=3072, asleep=False):
    calls = span/unit_per_call
    ticks = calls*(PERIOD_ASLEEP if asleep else PERIOD_AWAKE)
    return calls, ticks, ticks*(TICK_ASLEEP if asleep else TICK_AWAKE)

def hms(s):
    s=int(s); return "%dh%02dm" % (s//3600,(s%3600)//60) if s>=3600 else "%dm%02ds"%(s//60,s%60)

# ---------------------------------------------------------------- experience
for i,c in enumerate(CINFO):
    o=676+26*i
    p=struct.unpack_from('>H',G559,o+16)[0]
    c['exp']=(p>>8)&0xF
    c['fear']=(p>>4)&0xF
MAPDIFF=[m['difficulty'] for m in W.maps_info()]
SKILLLEVELNAMES=["NEOPHYTE","NOVICE","APPRENTICE","JOURNEYMAN","CRAFTSMAN","ARTISAN",
                 "ADEPT","EXPERT","LO MASTER","UM MASTER","ON MASTER","EE MASTER",
                 "PAL MASTER","MON MASTER","ARCHMASTER"]
def level_of(exp):
    l=1
    while exp>=500: exp>>=1; l+=1
    return l
THRESH=[(l, 500<<(l-2)) for l in range(2,17)]   # experience needed to reach level l

CLASSGAIN={
 # name: (stamina divisor, health multiplier expr, str, dex, wis, mana)
 'FIGHTER': dict(sdiv=16, hmul='3 x L', st='major', dx='minor', wi='-',    mana='-'),
 'NINJA'  : dict(sdiv=21, hmul='2 x L', st='minor', dx='major', wi='-',    mana='-'),
 'PRIEST' : dict(sdiv=25, hmul='1.5 x L (rounded up)', st='-', dx='-', wi='minor', mana='L + rnd(0..3)'),
 'WIZARD' : dict(sdiv=32, hmul='1 x L', st='-',     dx='-',     wi='major',mana='1.5 x L + rnd(0..3)'),
}
def levelup(cls, L, maxS):
    """mean gains for a level-up to base skill level L"""
    if cls=='FIGHTER': la=L*3; sa=maxS>>4
    elif cls=='NINJA': la=L*2; sa=maxS//21
    elif cls=='WIZARD': la=L;  sa=maxS>>5
    else:              la=L+((L+1)>>1); sa=maxS//25
    return dict(health=la+((la>>1))/2.0, stamina=sa+(sa>>1)/2.0, la=la, sa=sa)

# ---------------------------------------------------------------- real starting skill levels
def base_levels(c):
    """the four base skill levels a champion starts with (Experience = 125 << value)"""
    sk=c['Skills']                       # hidden skills 4..19
    out=[]
    for b in range(4):
        e=sum((125<<sk[b*4+k]) if sk[b*4+k] else 0 for k in range(4))
        out.append(level_of(e))
    return out
for p,c in zip(PROF,CHAMPS):
    fl,nl,pl,wl = base_levels(c)
    p['lv']=(fl,nl,pl,wl)
    p['mduty']=duty(p['wis']+wl+pl)
    p['mcost']=p['mgain']*max(7,16-(wl+pl))
