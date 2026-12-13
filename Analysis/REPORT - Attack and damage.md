# Attack and damage

Two pipelines that are not each other's mirror image. A champion's blow is a hit roll, a strength roll and
then a defence subtraction; a creature's attack is an attack roll first, and armour only enters at the very
end - and only for some attack types. Both of them run their result through the same five-line smoothing
chain, inlined twice.

![attack and damage](attack_damage.png)

---

## 1. Reach

```c
switch (M21_NORMALIZE(Champion->Cell + 4 - Champion->Direction)) {
        case C02_VIEW_CELL_BACK_RIGHT: A1237_i_CellDelta = 3; goto T402_005;
        case C03_VIEW_CELL_BACK_LEFT:  A1237_i_CellDelta = 1;
        T402_005:
                if (F285_szzz_CHAMPION_GetIndexInCell(M21_NORMALIZE(cell + cellDelta)) != CM1_CHAMPION_NONE) {
                        G513_i_ActionDamage = CM1_DAMAGE_CANT_REACH;
                        goto T402_010;
                }
}
```

Only the two back-row **view** cells can ever be blocked, and only by a *living* champion in the cell
directly in front (`F285` skips the dead). 1.0 and 1.1 wrote the same test as a chain of normalized
comparisons and got it wrong - `BUG0_55`, a champion with a cell-to-direction delta of 2 could strike
straight through an ally. 1.2 replaced it with this switch (`CHANGE3_14_FIX`).

## 2. The hit roll, and why the weapon action decides it

```c
if ((!M07_GET(CreatureInfo->Attributes, MASK0x0040_NON_MATERIAL) || hitsNonMaterialCreatures) &&
    ((F311_wzzz_CHAMPION_GetDexterity(champion) > (M03_RANDOM(32) + CreatureInfo->Dexterity
                                                   + (difficulty << 1) - 16))
     || (!M04_RANDOM(4))
     || (F308_vzzz_CHAMPION_IsLucky(champion, 75 - actionHitProbability))))
```

Three chances, any one of which lands the blow. The first is nearly dead weight:
`F311_wzzz_CHAMPION_GetDexterity` ends with `bounded(1 + rnd(8), dexterity >> 1, 100 - rnd(8))`, so a
champion with Dexterity 55 rolls about **25**, while the creature's Dexterity goes into the comparison
**raw**. Against anything above Dexterity 40 that clause essentially never fires.

What actually lands the blow is the flat one-in-four and the luck roll, whose percentage is
`75 - ActionHitProbability`. Monte Carlo, Dexterity 55, Luck 45, load 200 of 580, difficulty 3, target a
Skeleton (Dexterity 80):

| action | hit | chance to land |
|---|---|---|
| PARRY | 18 | 41% |
| STAB | 30 | 45% |
| SWING | 32 | 47% |
| BERZERK | 46 | 66% |
| CHOP | 48 | 69% |
| THRUST | 57 | 77% |
| MELEE | 64 | 79% |
| JAB | 70 | 81% |

The floor at 34% is the one-in-four plus `IsLucky(75)`. This is why `JAB` exists at all - damage factor 8,
hit 70 - and why `SWING` is the action you stop using.

`DISRUPT` and the `VORPAL BLADE` are the only two things in the game that set
`MASK0x8000_HIT_NON_MATERIAL_CREATURES`, which is the only way to touch a Ghost, a Black Flame, a
Materializer or a Wizard Eye in melee.

## 3. Weapons have a weight sweet spot

```c
L0935_i_Strength = M03_RANDOM(16) + Statistics[C1_STATISTIC_STRENGTH][C1_CURRENT];
if ((weight = F140_yzzz_DUNGEON_GetObjectWeight(thing)) <= (one16 = GetMaximumLoad(champion) >> 4))
        strength += weight - 12;
else if (weight <= (threshold = one16 + ((one16 - 12) >> 1)))
        strength += (weight - one16) >> 1;
else
        strength -= (weight - threshold) << 1;
if (type == C05_THING_TYPE_WEAPON) {
        strength += WeaponInfo->Strength;
        strength += skillLevel << 1;                 /* Swing, Throw or Shoot, by weapon Class */
}
strength = F306_xxxx_CHAMPION_GetStaminaAdjustedValue(champion, strength);
if (Wounds & (slot == C00_SLOT_READY_HAND ? MASK0x0001_READY_HAND : MASK0x0002_ACTION_HAND))
        strength >>= 1;
return F026_a003_MAIN_GetBoundedValue(0, strength >> 1, 100);
```

Weight is not simply bad. Below one sixteenth of the champion's maximum load **heavier is better**, with 12
as the neutral point; past that gains halve; past the second threshold the penalty is *doubled* and it
falls off a cliff. A strength of zero short-circuits straight to the consolation path.

The `STONE CLUB`, weight 110, is the clearest case:

| maximum load | 400 | 580 | 700 | 900 | 1100 | 1400 | 1800 |
|---|---|---|---|---|---|---|---|
| mean BASH vs a Skeleton | 4.2 | 4.1 | 4.0 | 11.4 | 22.1 | 33.5 | 53.8 |

Below about 800 it is literally unusable; above 1400 it is one of the best weapons in the game.

## 4. Champion damage

```c
damage  = F312_xzzz_CHAMPION_GetStrength(i, C01_SLOT_ACTION_HAND);
if (!damage) goto consolation;
damage += M02_RANDOM((damage >> 1) + 1);
damage  = ((long)damage * (long)ActionDamageFactor) >> 5;
defense = M03_RANDOM(32) + CreatureInfo->Defense + (difficulty << 1);
if (actionHandIcon == C039_ICON_WEAPON_DIAMOND_EDGE)             defense -= defense >> 2;
else if (actionHandIcon == C043_ICON_WEAPON_HARDCLEAVE_EXECUTIONER) defense -= defense >> 3;
damage = M03_RANDOM(32) + damage - defense;
if (damage <= 1) { consolation: ... }
<the shared spread>
if ((actionHandIcon == C040_ICON_WEAPON_VORPAL_BLADE) && !NON_MATERIAL && !(damage >>= 1)) return 0;
if (M03_RANDOM(64) < skillLevel) damage += damage + 10;
```

`ActionDamageFactor` is a multiplier in 32nds, so `BERZERK` at 96 is three times `SWING` at 16. Exactly two
weapons pierce creature defence and both are matched by **icon index** - the same special-casing the engine
uses for `ELVEN BOOTS` and `BOOTS OF SPEED`.

Two lines that the surface description usually misses:

- the **VORPAL BLADE halves its own damage** against material creatures. It is a weapon for ghosts, not
  for skeletons.
- the last line is a **critical hit**: a `skillLevel`-in-64 chance to *triple* the damage and add ten. At
  Swing level 12 that is nearly one blow in five, and it is the single largest source of variance in melee.

## 5. The shared spread

```c
x >>= 1;
x += M02_RANDOM(x) + M04_RANDOM(4);
x += M02_RANDOM(x);
x >>= 2;
x += M04_RANDOM(4) + 1;
```

Five lines, inlined identically in `F231_izzz_GROUP_GetMeleeActionDamage` and
`F230_ezzz_GROUP_GetChampionDamage`. The engine has one idea of what a damage roll should look like and
uses it in both directions. It works out at roughly `0.44x + 3` with a long tail: it compresses large
numbers and puts a floor under small ones, so nothing ever does literally nothing and nothing ever does
exactly what the formula said.

The consolation path that feeds it when `damage <= 1` is a small cascade of `M04_RANDOM(4)` rolls with a
one-in-four chance of a bonus proportional to how close you came - so a blow that fails to beat the
creature's defence still does something, usually three or four points.

## 6. What a blow is actually worth

Strength 60, maximum load 580, skill level 5, difficulty 3, best action of each weapon, mean damage per
**landed** blow over 6000 rolls:

| weapon | action | weight | Skeleton (22) | Pain Rat (45) | Demon (68) | Stone Golem (240) |
|---|---|---|---|---|---|---|
| DAGGER | STAB | 5 | 17.3 | 10.5 | 5.6 | 3.3 |
| FALCHION | CHOP | 33 | 31.1 | 24.0 | 17.1 | 3.3 |
| SWORD | CHOP | 32 | 31.6 | 24.6 | 17.9 | 3.3 |
| MACE | BASH | 31 | 32.3 | 25.7 | 18.3 | 3.2 |
| AXE | MELEE | 43 | 40.5 | 33.3 | 26.4 | 3.2 |
| RAPIER | THRUST | 26 | 44.9 | 38.2 | 31.2 | 3.2 |
| SABRE | MELEE | 35 | 44.7 | 38.2 | 30.7 | 3.3 |
| SAMURAI SWORD | MELEE | 36 | 47.1 | 39.4 | 33.1 | 3.3 |
| DELTA | THRUST | 33 | 53.2 | 45.3 | 38.5 | 3.3 |
| DIAMOND EDGE | STAB | 37 | 37.2 | 32.0 | 26.5 | 3.3 |
| VORPAL BLADE | DISRUPT | 30 | 20.5 | 17.3 | 13.7 | 1.7 |
| HARDCLEAVE | BERZERK | 65 | 60.4 | 54.0 | 48.6 | 6.7 |
| THE INQUISITOR | BERZERK | 39 | 71.5 | 65.1 | 57.9 | 9.2 |
| STONE CLUB | BASH | 110 | 3.9 | 4.1 | 4.1 | 3.9 |

**Against the Stone Golem every weapon collapses to the same three points.** Defence 240 plus a random 32
is larger than any damage a champion at this level can roll, so every blow falls into the consolation path
and the weapon stops mattering entirely. Only `BERZERK`, damage factor 96, escapes it often enough to be
worth swinging - which is exactly what `THE INQUISITOR` and `HARDCLEAVE` are for.

## 7. The action tables

Seven parallel 44-byte arrays in graphic 560. Nineteen actions do melee damage:

| action | dmg | hit | ticks | stamina | defence | skill | exp |
|---|---|---|---|---|---|---|---|
| BERZERK | 96 | 46 | 30 | 40 | -10 | Swing | 40 |
| THRUST | 66 | 57 | 16 | 17 | -17 | Thrust | 19 |
| STAB | 60 | 42 | 10 | 4 | -15 | Thrust | 12 |
| MELEE | 60 | 64 | 20 | 25 | -5 | Club | 24 |
| DISRUPT | 55 | 46 | 9 | 5 | -7 | Air | 10 |
| BASH | 50 | 32 | 20 | 9 | +0 | Club | 11 |
| CHOP | 48 | 48 | 8 | 10 | +0 | Club | 10 |
| KICK | 48 | 28 | 5 | 3 | -5 | Fight | 13 |
| STAB | 48 | 30 | 5 | 3 | -20 | Fight | 15 |
| CLEAVE | 48 | 40 | 12 | 10 | +0 | Swing | 12 |
| PUNCH | 32 | 38 | 1 | 1 | -10 | Fight | 8 |
| HACK | 25 | 27 | 8 | 6 | +10 | Swing | 9 |
| HIT | 20 | 20 | 4 | 3 | +16 | Fight | 10 |
| SWING | 16 | 32 | 6 | 2 | +5 | Swing | 6 |
| SLASH | 16 | 26 | 4 | 2 | +4 | Swing | 9 |
| STUN | 16 | 50 | 7 | 2 | +5 | Club | 10 |
| BLOCK | 15 | 22 | 6 | 4 | +36 | Parry | 8 |
| JAB | 8 | 70 | 2 | 3 | -5 | Thrust | 11 |
| PARRY | 8 | 18 | 18 | 1 | +29 | Parry | 17 |

`ticks` is how long the action icon stays grey; `stamina` is charged whether or not the blow lands;
`defence` is added to `Champion->ActionDefense` for exactly those ticks and removed again by
`C11_EVENT_ENABLE_CHAMPION_ACTION`. That is what `PARRY` (+29) and `BLOCK` (+36) are for, and why `STAB`
(-20) leaves you open. `BUG0_54`: an action with a non-zero defence and zero ticks would never have its
modifier removed - no shipped action has that combination, but a customised data file could.

`BERZERK` is the extreme in every column: three times `SWING`'s damage, 30 ticks of recharge, 40 stamina
and 40 experience, the most of any action in the game.

## 8. Creature damage

```c
if (G300_B_PartyIsSleeping) F314_gzzz_CHAMPION_WakeUp();
F304_apzz_CHAMPION_AddSkillExperience(i, C07_SKILL_PARRY, M58_EXPERIENCE(CreatureInfo.Properties));
if (G300_B_PartyIsSleeping ||
    (((F311_wzzz_CHAMPION_GetDexterity(champion) < (M03_RANDOM(32) + CreatureInfo.Dexterity
                                                    + (difficulty << 1) - 16))
      || !M04_RANDOM(4)) && !F308_vzzz_CHAMPION_IsLucky(champion, 60))) {
        ... choose the wound location ...
        attack = (M03_RANDOM(16) + CreatureInfo.Attack + (difficulty << 1)) - (parryLevel << 1);
        if (attack <= 1) { if (M05_RANDOM(2)) return 0;  attack = M04_RANDOM(4) + 2; }
        <the shared spread>
        if (M05_RANDOM(2)) attack -= M02_RANDOM((attack >> 1) + 1) - 1;
        damage = F321_AA29_CHAMPION_AddPendingDamageAndWounds_GetDamage(i, attack, wound, AttackType);
}
```

Being attacked is worth Parry experience whether or not the blow lands, and every Parry level subtracts
**two** from the raw attack before the spread. A sleeping party is woken *and* hit - the dexterity test is
skipped entirely.

Against a champion of Dexterity 55 almost every creature lands about **80%** of its attacks, and the
missing 20% is `IsLucky(60)`, not dexterity. Only the Screamer, Dexterity 5, is genuinely easy to dodge:

| creature | Dexterity | creature lands |
|---|---|---|
| Skeleton | 80 | 80% |
| Pain Rat | 65 | 81% |
| Demon | 75 | 81% |
| Stone Golem | 35 | 80% |
| Giggler | 110 | 80% |
| Screamer | 5 | 23% |
| Red Dragon | 70 | 81% |

## 9. Choosing where it lands

```c
if ((woundTest = M06_RANDOM(65536)) & 0x0070) {
        woundTest &= 0x000F;
        probabilities = CreatureInfo.WoundProbabilities;
        index = 0;
        while (woundTest > (probabilities & 0x000F)) { probabilities >>= 4; index++; }
        allowedWound = G024_ac_Graphic562_WoundProbabilityIndexToWoundMask[index];
} else {
        allowedWound = woundTest & 0x0001;      /* 0 (Ready hand) or 1 (action hand) */
}
```

`G024_ac_Graphic562_WoundProbabilityIndexToWoundMask` is `{ 32, 16, 8, 4 }` - `FEET`, `LEGS`, `TORSO`,
`HEAD`. The four nibbles of `WoundProbabilities` are **cumulative** thresholds against a 0..15 roll, low
nibble first, so bits 3-0 are the feet and bits 15-12 the head. (The comment in `DEFS.H` lists Legs at bits
11-8 and Torso at 7-4; the data disagrees, and the data is more convincing - the Ruster, which crawls,
puts 7/16 in each of the first two slots and nothing in the last.)

| creature | feet | legs | torso | head |
|---|---|---|---|---|
| Giant Scorpion | 1 | 4 | 9 | 2 |
| Swamp Slime | 2 | 3 | 8 | 3 |
| Giggler | 1 | 2 | 11 | 2 |
| Wizard Eye | 1 | 1 | 8 | 6 |
| Pain Rat | 4 | 6 | 5 | 1 |
| Ruster | 7 | 7 | 2 | 0 |
| Screamer | 5 | 4 | 4 | 3 |
| Rock pile | 4 | 6 | 4 | 2 |
| Ghost | 1 | 3 | 8 | 4 |
| Stone Golem | 1 | 2 | 7 | 6 |
| Mummy | 1 | 2 | 9 | 4 |
| Black Flame | 6 | 4 | 4 | 2 |
| Skeleton | 1 | 3 | 7 | 5 |
| Couatl | 1 | 3 | 7 | 5 |
| Vexirk | 1 | 6 | 7 | 2 |
| Magenta Worm | 6 | 7 | 3 | 0 |
| Trolin | 1 | 3 | 9 | 3 |
| Giant Wasp | 1 | 1 | 6 | 8 |
| Animated Armour | 1 | 3 | 7 | 5 |
| Materializer | 1 | 4 | 8 | 3 |
| Water Elemental | 4 | 6 | 4 | 2 |
| Oitu | 1 | 3 | 9 | 3 |
| Demon | 1 | 2 | 7 | 6 |
| Lord Chaos | 3 | 3 | 6 | 4 |
| Red Dragon | 1 | 3 | 9 | 3 |
| Lord Order | 3 | 3 | 6 | 4 |
| Grey Lord | 3 | 3 | 6 | 4 |

It is a physical model: the Ruster and the Magenta Worm never reach the head, the Giant Wasp reaches it
half the time, the Wizard Eye and the Stone Golem and the Demon are all tall enough to favour it, and the
Giggler - which steals things - puts eleven sixteenths in the torso.

**The `else` branch is the interesting one.** One attack in eight skips the table, and the allowed-wound
value is then 0 or 1. But `F321` uses it as a *bit mask*, not a slot index, so it means "nothing" or
"ready hand only" - **no creature melee attack can ever wound the action hand**. (Only two things in the game
pass `MASK0x0002_ACTION_HAND`: a fireball explosion, which allows all six slots, and a closing *horizontal*
door.) Worse:

```c
for (woundCount = 0, woundIndex = READY_HAND, defense = 0; woundIndex <= FEET; woundIndex++)
        if (allowedWounds & (1 << woundIndex)) { woundCount++; defense += GetWoundDefense(...); }
if (woundCount) defense /= woundCount;
```

with a mask of zero there are no slots, `woundCount` stays zero, and `defense` stays **zero**. The attack is
then scaled by `(130 - 0) / 64` - a little over double. **One creature attack in sixteen ignores your
armour completely and hits about twice as hard.**

## 10. F321 - the defence pipeline

```c
if (P665_i_AttackType != C0_ATTACK_NORMAL) {
        for each allowed wound slot: defense += F313_xxxx_CHAMPION_GetWoundDefense(i, slot);
        if (woundCount) defense /= woundCount;
        switch (P665_i_AttackType) {
                case C6_ATTACK_PSYCHIC:
                        attack = (115 - WISDOM <= 0) ? 0 : GetScaledProduct(attack, 6, 115 - WISDOM);
                        goto T321_024;
                case C5_ATTACK_MAGIC:
                        attack = GetStatisticAdjustedAttack(ANTIMAGIC, attack);
                        attack -= G407_s_Party.SpellShieldDefense;
                        goto T321_024;
                case C1_ATTACK_FIRE:
                        attack = GetStatisticAdjustedAttack(ANTIFIRE, attack);
                        attack -= G407_s_Party.FireShieldDefense;
                        break;
                case C2_ATTACK_SELF:  defense >>= 1;
                case C3_ATTACK_BLUNT: case C4_ATTACK_SHARP: case C7_ATTACK_LIGHTNING: ;
        }
        attack = F030_aaaW_MAIN_GetScaledProduct(attack, 6, 130 - defense);
        T321_024: ...wound roll...  if (G300_B_PartyIsSleeping) F314_gzzz_CHAMPION_WakeUp();
}
G409_ai_ChampionPendingDamage[i] += attack;
```

`PSYCHIC` and `MAGIC` jump **past** the `(130 - defence)` scaling, and `NORMAL` skips the whole block. So:

| attack type | reduced by armour? | reduced by a statistic? |
|---|---|---|
| NORMAL | no | no - nothing at all |
| BLUNT, SHARP, LIGHTNING | yes | no |
| SELF | yes, at half weight | no |
| FIRE | yes | Antifire - except `BUG0_41` |
| MAGIC | **no** | Antimagic - except `BUG0_41`; party SpellShield does subtract |
| PSYCHIC | **no** | Wisdom: `115 - WISDOM`, so Wisdom 115+ is total immunity |

`BUG0_41` is a Megamax C code-generation fault in `F307_fzzz_CHAMPION_GetStatisticAdjustedAttack`: the
current statistic always reads as zero, so the factor is always 170 and **Antifire and Antimagic do nothing
at all**. A fire or magic attack is multiplied by 170/128 regardless of the statistic. The same bug makes
Vitality irrelevant to poison and to the chance of being wounded.

Mean damage per landed attack, difficulty 3, Parry level 4, over 6000 rolls:

| creature | type | Attack | defence 0 | defence 30 | defence 60 |
|---|---|---|---|---|---|
| Giant Scorpion | SHARP | 150 | 82.4 | 63.5 | 43.8 |
| Pain Rat | SHARP | 90 | 52.1 | 40.0 | 28.1 |
| Stone Golem | BLUNT | 219 | 116.6 | 89.4 | 62.8 |
| Black Flame | FIRE | 105 | 78.6 | 60.4 | 42.0 |
| Skeleton | SHARP | 22 | 18.6 | 14.0 | 9.6 |
| Giant Wasp | SHARP | 28 | 21.5 | 16.2 | 11.4 |
| Animated Armour | SHARP | 105 | 59.6 | 45.9 | 32.2 |
| Oitu | SHARP | 130 | 72.1 | 55.6 | 38.8 |
| Demon | BLUNT | 100 | 57.5 | 44.0 | 30.7 |
| Red Dragon | SHARP | 255 | 135.2 | 102.9 | 72.4 |
| Wizard Eye | MAGIC | 58 | 23.4 | 23.4 | 23.5 |
| Vexirk | MAGIC | 75 | 29.2 | 29.3 | 29.0 |
| Materializer | MAGIC | 61 | 24.6 | 24.3 | 24.5 |
| Screamer | PSYCHIC | 5 | 5.1 | 5.1 | 5.1 |
| Giggler | NORMAL | 10 | 6.4 | 6.4 | 6.3 |

The Wizard Eye, the Vexirk, the Materializer and the three lords do the same damage through plate as
through nothing.

## 11. Wound defence

```c
for (armourShieldDefense = 0, slot = READY_HAND; slot <= ACTION_HAND; slot++)
        if (type == ARMOUR && (ArmourInfo->Attributes & MASK0x0080_IS_A_SHIELD))
                armourShieldDefense +=
                        ((F312_xzzz_CHAMPION_GetStrength(i, slot)
                          + F143_mzzz_DUNGEON_GetArmourDefense(ArmourInfo, useSharpDefense))
                         * G050_auc_Graphic562_WoundDefenseFactor[woundIndex])
                        >> ((slot == woundIndex) ? 4 : 5);
woundDefense  = M02_RANDOM((VITALITY >> 3) + 1);
if (useSharpDefense) woundDefense >>= 1;
woundDefense += ActionDefense + ShieldDefense + G407_s_Party.ShieldDefense + armourShieldDefense;
if (woundIndex > ACTION_HAND && slot holds ARMOUR) woundDefense += GetArmourDefense(...);
if (Wounds & (1 << woundIndex)) woundDefense -= 8 + M04_RANDOM(4);
if (G300_B_PartyIsSleeping) woundDefense >>= 1;
return F026_a003_MAIN_GetBoundedValue(0, woundDefense >> 1, 100);
```

`G050_auc_Graphic562_WoundDefenseFactor` is `{ 5, 5, 4, 6, 3, 1 }` over ready hand, action hand, head,
torso, legs and feet - which is how a **shield held in your hand protects your head**, and why it protects
the torso most (factor 6) and the feet barely at all (factor 1). A shield in the same slot as the wound
counts twice as much (`>> 4` instead of `>> 5`). An existing wound in that slot costs `8 + rnd(4)`, and
sleeping halves the whole thing.

Sharp attacks use `ARMOUR_INFO.SharpDefense` instead of `Defense`, and also halve the Vitality term.

## 12. Lord Chaos cannot be damaged

```c
if (M07_GET(CreatureInfo->Attributes, MASK0x2000_ARCHENEMY)) { /* Lord Chaos cannot be damaged */
} else {
        ...
}
```

`F190_zzzz_GROUP_GetDamageCreatureOutcome` opens with an empty branch. All three `ARCHENEMY` creatures -
Lord Chaos, Lord Order and the Grey Lord - are outright invulnerable to every weapon, every spell and every
amount of damage. The only answer is `FLUXCAGE` then `FUSE`, and those two actions exist on exactly one
action set: the complete Firestaff. The endgame is a locked door, not a difficulty wall.

## 13. Bugs on this path

| bug | effect |
|---|---|
| `BUG0_41` | `F307` miscompiles: Antifire and Antimagic are ignored completely, Vitality is ignored against poison and against the chance of being wounded |
| `BUG0_44` | if the party's fire shield exceeded a fire attack the intermediate value went negative and `GetScaledProduct` turned it into a very large positive - a Black Flame or fireball the shield should have absorbed could kill outright. 1.2 returns 0 first (`CHANGE3_12_FIX`) |
| `BUG0_45` | had `BUG0_41` been fixed, the wound-probability test would run backwards: higher Vitality would mean *more* wounds |
| `BUG0_54` | an action's defence modifier is applied on use and removed when the action re-enables; an action with defence but zero ticks would keep it forever |
| `BUG0_55` | 1.0/1.1 back-row reach test lets a champion strike through an ally (`CHANGE3_14_FIX`) |

---

Data: [creature_combat.csv](creature_combat.csv) - all 27 creatures with their combat statistics, wound
profiles and simulated damage; [weapon_damage.csv](weapon_damage.csv) - every damage-dealing weapon with
its best action and simulated means.

Sources: `GROUP2.C` `F229` / `F230` / `F231`, `GROUP1.C` `F190` / `F191`, `CHAMPION.C` `F306` / `F307` /
`F308` / `F311` / `F312` / `F313` / `F321`, `MENUS.C` `F391` / `F402`, `TIMELINE.C` `F253`.
Data: graphic 559 (`CreatureInfo` at 676, `WeaponInfo` at 1682, `ArmourInfo` at 1450), graphic 560 (the
seven action tables), graphic 562 (`G023` ordered cells, `G024` wound masks, `G050` wound defence
factors). All damage figures are Monte Carlo over a faithful reimplementation of both pipelines.
