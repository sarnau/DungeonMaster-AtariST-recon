#!/usr/bin/env python3
"""Walk every square of every map in DUNGEON.DAT and dump the thing lists.
Focus: SENSOR (type 3) and GROUP / creature placements (type 4)."""
import struct, csv
import dmtext

SQ = ['wall','corridor','pit','stairs','door','teleporter','fake wall','?7']

FLOOR_SENSOR = {0:'disabled', 1:'theron/party/creature/object', 2:'theron/party/creature',
    3:'party', 4:'object', 5:'party on stairs', 6:'group generator', 7:'creature',
    8:'party possession', 9:'version checker'}
WALL_SENSOR = {0:'disabled', 1:'ornament click', 2:'click with any object',
    3:'click with specific object', 4:'click w/ specific object removed',
    5:'and/or gate', 6:'countdown', 7:'single launcher (new object)',
    8:'single launcher (explosion)', 9:'double launcher (new object)',
    10:'double launcher (explosion)', 11:'click w/ obj removed, rotate sensors',
    12:'object generator, rotate sensors', 13:'single object storage, rotate sensors',
    14:'single launcher (square object)', 15:'double launcher (square object)',
    16:'object exchanger', 17:'click w/ obj removed, remove sensor',
    18:'end game', 127:'champion portrait'}
EFFECT = {0:'set', 1:'clear', 2:'toggle', 3:'hold'}
BEHAVIOR = {0:'wander', 5:'flee', 6:'attack', 7:'approach'}
# Creature names. 19 come from #defines in DEFS.H; the other 8 names appear only in
# source comments (attack-type lists in DEFS.H, BUG0_04 in DUNVIEW.C) and are matched
# to their type index by artwork + the per-map allowed-creature lists.
CREATURE_DEFINED = {1:'Swamp Slime / Slime Devil', 2:'Giggler',
    3:'Wizard Eye / Flying Eye', 4:'Pain Rat / Hellhound', 6:'Screamer',
    7:'Rock / Rockpile', 9:'Stone Golem', 11:'Black Flame', 12:'Skeleton',
    14:'Vexirk', 15:'Magenta Worm / Worm', 16:'Trolin / Ant Man',
    18:'Animated Armour / Deth Knight', 19:'Materializer / Zytaz', 22:'Demon',
    23:'Lord Chaos', 24:'Red Dragon', 25:'Lord Order', 26:'Grey Lord'}
CREATURE_INFERRED = {0:'Giant Scorpion / Scorpion', 5:'Ruster', 8:'Ghost / Rive',
    10:'Mummy', 13:'Couatl', 17:'Giant Wasp / Muncher', 20:'Water Elemental',
    21:'Oitu'}
CREATURE = {**CREATURE_DEFINED, **CREATURE_INFERRED}

DIR = ['north','east','south','west']

class Walk(dmtext.Dungeon):
    def maps_info(self):
        out = []; col = 0
        for i, m in enumerate(self.maps):
            A = struct.unpack_from('>H', m, 8)[0]
            B = struct.unpack_from('>H', m, 10)[0]
            C = struct.unpack_from('>H', m, 12)[0]
            w = ((A >> 6) & 0x1F) + 1; h = ((A >> 11) & 0x1F) + 1
            out.append(dict(index=i, level=A & 0x3F, w=w, h=h, firstcol=col,
                            start=self.rawMapOff + struct.unpack_from('>H', m, 0)[0],
                            creatureTypes=(C >> 4) & 0xF,
                            wallOrn=B & 0xF, floorOrn=(B >> 8) & 0xF,
                            doorOrn=C & 0xF, difficulty=(C >> 12) & 0xF))
            col += w
        return out

    def allowed_creatures(self, mi):
        p = mi['start'] + mi['w']*mi['h']
        return list(self.d[p:p + mi['creatureTypes']])

    def things(self):
        """yield (mapinfo, x, y, squarebyte, cell, thingtype, thingindex)"""
        for mi in self.maps_info():
            for x in range(mi['w']):
                idx = struct.unpack_from('>H', self.d,
                                         self.colCumOff + 2*(mi['firstcol']+x))[0]
                for y in range(mi['h']):
                    sq = self.d[mi['start'] + x*mi['h'] + y]
                    if not (sq & 0x10):
                        continue
                    t = struct.unpack_from('>H', self.d, self.sqFirstOff + 2*idx)[0]
                    idx += 1
                    seen = 0
                    while t != 0xFFFE and seen < 64:
                        ttype = (t >> 10) & 0x0F; ti = t & 0x03FF
                        yield mi, x, y, sq, t >> 14, ttype, ti
                        t = struct.unpack_from('>H', self.d, self.thingOff[ttype] +
                                               dmtext.BYTECOUNT[ttype]*ti)[0]
                        seen += 1

    def sensor(self, i):
        o = self.thingOff[3] + 8*i
        td, A, B = struct.unpack_from('>HHH', self.d, o+2)
        return dict(type=td & 0x7F, data=td >> 7,
                    onceOnly=(A >> 2) & 1, effect=(A >> 3) & 3,
                    revertEffect=(A >> 5) & 1, audible=(A >> 6) & 1,
                    value=(A >> 7) & 0xF, localEffect=(A >> 11) & 1,
                    ornamentOrdinal=(A >> 12) & 0xF,
                    targetCell=(B >> 4) & 3, targetX=(B >> 6) & 0x1F,
                    targetY=(B >> 11) & 0x1F, multiple=B >> 4)

    def group(self, i):
        o = self.thingOff[4] + 16*i
        ctype, cells = self.d[o+4], self.d[o+5]
        hp = struct.unpack_from('>4H', self.d, o+6)
        f = struct.unpack_from('>H', self.d, o+14)[0]
        return dict(type=ctype, cells=cells, health=list(hp),
                    behavior=f & 0xF, count=((f >> 5) & 3) + 1,
                    direction=(f >> 8) & 3, doNotDiscard=(f >> 10) & 1)

DOOR_STATE = {0:'open', 1:'closed 1/4', 2:'closed 1/2', 3:'closed 3/4',
              4:'closed', 5:'destroyed'}
LOCAL_EFFECT = {0:'rotate sensors: set', 1:'rotate sensors: clear',
                2:'rotate sensors: toggle', 3:'rotate sensors: hold',
                10:'add 300 Steal experience'}

def door(w, i):
    """DOOR is 4 bytes; bitfields LSB-first."""
    v = struct.unpack_from('>H', w.d, w.thingOff[0] + 4*i + 2)[0]
    return dict(doorSet=v & 1, ornamentOrdinal=(v >> 1) & 0xF,
                vertical=(v >> 5) & 1, button=(v >> 6) & 1,
                magicDestructible=(v >> 7) & 1, meleeDestructible=(v >> 8) & 1)

TELE_SCOPE = {0:'objects', 1:'groups', 2:'objects + party',
              3:'objects + groups + party'}

def teleporter(w, i):
    """TELEPORTER is 6 bytes; bitfields LSB-first."""
    A, Bw = struct.unpack_from('>HH', w.d, w.thingOff[1] + 6*i + 2)
    return dict(targetX=A & 0x1F, targetY=(A >> 5) & 0x1F,
                rotation=(A >> 10) & 3, absoluteRotation=(A >> 12) & 1,
                scope=(A >> 13) & 3, audible=(A >> 15) & 1,
                targetMapIndex=Bw >> 8)

ATTACK_TYPE = {0:'normal', 1:'fire', 2:'self', 3:'blunt', 4:'sharp', 5:'magic',
               6:'psychic', 7:'lightning'}
SIZE = {0:'quarter square', 1:'half square', 2:'full square', 3:'?3'}
CI_BASE, CI_SIZE = 676, 26

def creature_info(g559, k):
    import struct
    o = CI_BASE + CI_SIZE*k
    asp, snd = g559[o], g559[o+1]
    att, gi = struct.unpack_from('>HH', g559, o+2)
    mv, atk_t, dfn, hp, atk, poi, dex = struct.unpack_from('>BBBBBBB', g559, o+6)
    rng, prop, res, anim, wound = struct.unpack_from('>HHHHH', g559, o+14)
    atype = g559[o+24]
    return dict(
        aspect=asp, attackSoundOrdinal=snd,
        size=SIZE[att & 3], sideAttack=(att>>2)&1, preferBackRow=(att>>3)&1,
        attackAnyChampion=(att>>4)&1, levitation=(att>>5)&1, nonMaterial=(att>>6)&1,
        height=(att>>7)&3, dropFixedPossessions=(att>>9)&1,
        keepThrownSharp=(att>>10)&1, seeInvisible=(att>>11)&1,
        nightVision=(att>>12)&1, archenemy=(att>>13)&1,
        movementTicks=mv, attackTicks=atk_t, defense=dfn, baseHealth=hp,
        attack=atk, poisonAttack=poi, dexterity=dex,
        sightRange=rng & 0xF, smellRange=(rng>>8)&0xF, attackRange=rng>>12,
        fearResistance=(prop>>4)&0xF, experience=(prop>>8)&0xF, wariness=prop>>12,
        fireResistance=(res>>4)&0xF, poisonResistance=(res>>8)&0xF,
        behaviorTicks=anim & 0xF, nonAttackAspectTicks=(anim>>4)&0xF,
        attackAspectTicks=(anim>>8)&0xF,
        woundHead=(wound>>12)&0xF, woundLegs=(wound>>8)&0xF,
        woundTorso=(wound>>4)&0xF, woundFeet=wound & 0xF,
        attackType=ATTACK_TYPE.get(atype, str(atype)))
