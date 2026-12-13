# Champion metabolism

`F331_auzz_CHAMPION_ApplyTimeEffects_COPYPROTECTIONF` is the survival layer of *Dungeon Master*. It is one
function, called from the main loop on a fixed cadence, and it is the only place in the engine where health,
stamina, mana, food, water and the seven statistics move on their own. Everything the player experiences as
"resting", "getting hungry", "sleeping it off" or "starving" is this function and nothing else.

![champion metabolism](champion_metabolism.png)

---

## 1. The clock

```c
G313_ul_GameTime++;                                        /* once round the main loop */
if (!((int)G313_ul_GameTime & (G300_B_PartyIsSleeping ? 15 : 63)))
        F331_auzz_CHAMPION_ApplyTimeEffects_COPYPROTECTIONF();
```

The main loop will not go round again until the vertical blank exception handler has counted past
`G318_i_WaitForInputMaximumVerticalBlankCount`:

```asm
addq.w  #1,G317_i_WaitForInputVerticalBlankCount(A4)
cmp.w   G318_i_WaitForInputMaximumVerticalBlankCount(A4),D0
bls.s   T017_022
move.w  #TRUE,G321_B_StopWaitingForPlayerInput(A4)   /* every 11 vertical blank cycles */
```

`F314_gzzz_CHAMPION_WakeUp` sets that maximum to 10, so a tick is 11 vertical blanks - 0.22 s on a PAL
machine. `C145_COMMAND_SLEEP` sets it to **0**, and a tick becomes a single vertical blank.

| | awake | asleep |
|---|---|---|
| one tick | 11 vbl = 0.22 s | 1 vbl = 0.02 s |
| `F331` fires every | 64 ticks = 14.1 s | 16 ticks = 0.32 s |
| ratio | | **44x faster** |

The `? 15 : 63` is a 1.2 change (`CHANGE3_00_IMPROVEMENT`); 1.0 and 1.1 used a flat `& 63`. Combined with
the vertical-blank change that has always been there, **everything in this report runs forty-four times
faster in real time while the party is asleep** - the healing, the hunger, and the poison.

## 2. The eight-slot rotor

```c
L1012_ui_TimeCriteria = (((A1006_ui_GameTime & 0x0080) + ((A1006_ui_GameTime & 0x0100) >> 2))
                                                       + ((A1006_ui_GameTime & 0x0040) << 2)) >> 2;
```

Three bits of the clock, permuted and rescaled. Bit 6 becomes 64, bit 7 becomes 32 and bit 8 becomes 16, so
over 512 ticks - eight calls - `timeCriteria` walks a **bit-reversed** sequence through the eight multiples
of sixteen:

| call | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| `timeCriteria` | 0 | 64 | 32 | 96 | 16 | 80 | 48 | 112 |

Regeneration only happens on a call whose value is below a threshold. A statistic therefore does not set a
*rate* - it sets a **duty cycle**, how many of those eight slots you get. Health uses `Vitality + 12`:

| Vitality | 21-36 | 37-52 | 53-68 | 69-84 | 85-100 | 101+ |
|---|---|---|---|---|---|---|
| slots | 3/8 | 4/8 | 5/8 | 6/8 | 7/8 | 8/8 |

The healing rate is a staircase with sixteen-point steps. Fifteen points of Vitality can be worth exactly
nothing, and the sixteenth can be worth a quarter more healing - which is what a `NETA` potion is really
buying. Of the twenty-four champions in the mirrors, seven start on 3/8, sixteen on 4/8, and only HAWK
(Vitality 55) on 5/8.

## 3. Health

```c
if ((Champion->CurrentHealth < Champion->MaximumHealth)
 && (Champion->CurrentStamina >= (Champion->MaximumStamina >> 2))
 && (L1012_ui_TimeCriteria < (Champion->Statistics[C4_STATISTIC_VITALITY][C1_CURRENT] + 12))) {
        A1013_i_HealthGain = (Champion->MaximumHealth >> 7) + 1;
        if (G300_B_PartyIsSleeping)                     A1013_i_HealthGain <<= 1;
        if (neckIcon == C121_ICON_JUNK_EKKHARD_CROSS)   A1013_i_HealthGain += (A1013_i_HealthGain >> 1) + 1;
        Champion->CurrentHealth += min(A1013_i_HealthGain, Maximum - Current);
}
```

Three gates: you must be hurt, you must have at least a **quarter** of your stamina, and the rotor must be in
one of your Vitality slots. The stamina gate is the interesting one - an exhausted champion does not heal at
all, which is why food matters to a fighter who never casts a spell.

The gain is proportional to maximum health, so healing takes roughly the same wall-clock time whatever the
health pool is. Every one of the twenty-four starting champions has `MaximumHealth` under 128, so
`(MaximumHealth >> 7) + 1` is **exactly 1** for all of them.

| champion | health | Vitality | slots | near-death to full, awake | asleep |
|---|---|---|---|---|---|
| HALK | 90 | 46 | 4/8 | 41m46s | 28s |
| SYRA | 53 | 45 | 4/8 | 24m24s | 17s |
| ELIJA | 60 | 36 | 3/8 | 36m55s | 25s |
| HAWK | 70 | 55 | 5/8 | 25m54s | 18s |
| TIGGY | 25 | 35 | 3/8 | 15m01s | 10s |
| a late-game 999 hp champion, Vitality 80 | 999 | 80 | 6/8 | 39m01s | 26s |

`EKKHARD CROSS` on the neck turns a gain of 1 into 2, and a sleeping gain of 2 into 4 - it literally doubles
regeneration for a starting champion. In 1.0 and 1.1 it was a flat `+= 1`.

## 4. Mana, and what it costs

```c
A1008_ui_WizardSkillLevel = F303_..._GetSkillLevel(i, C03_SKILL_WIZARD)
                          + F303_..._GetSkillLevel(i, C02_SKILL_PRIEST);        /* the SUM */
if ((CurrentMana < MaximumMana) && (timeCriteria < (WISDOM + A1008_ui_WizardSkillLevel))) {
        A1007_ui_ManaGain = MaximumMana / 40;
        if (G300_B_PartyIsSleeping) A1007_ui_ManaGain <<= 1;
        A1007_ui_ManaGain++;
        F325_bzzz_CHAMPION_DecrementStamina(i, A1007_ui_ManaGain * max(7, 16 - A1008_ui_WizardSkillLevel));
        CurrentMana += min(A1007_ui_ManaGain, MaximumMana - CurrentMana);
} else if (CurrentMana > MaximumMana) CurrentMana--;      /* an EE potion overflow bleeds off */
```

Mana is the only thing in the whole function that is **bought** rather than given. Every point costs between
7 and 14 stamina, and stamina is paid for in food, so a wizard eats for his spells. A starting caster at
Wizard 1 + Priest 1 pays 14 stamina per mana point; at a combined level of 9 or more the price bottoms out
at 7. The mana duty cycle uses `Wisdom` plus that same sum, so Wisdom widens the window and skill lowers the
price. Twelve champions start on 3/8 mana slots, eleven on 4/8, and HALK - Wisdom 30, no magic at all - on
2/8, regenerating a maximum mana of zero.

The `else` branch is how an `EE` potion overflow is repaid: `F349` can push `CurrentMana` above
`MaximumMana` (up to 900), and it then bleeds off at one point per call.

## 5. One loop does stamina, food and water

```c
A1007_ui_StaminaGainCycleCount = 4;
A1009_i_StaminaMagnitude = Champion->MaximumStamina;
while (Champion->CurrentStamina < (A1009_i_StaminaMagnitude >>= 1))
        A1007_ui_StaminaGainCycleCount += 2;             /* +2 for every halving you are under */

A1013_i_StaminaAmount = bounded(1, (Champion->MaximumStamina >> 8) - 1, 6);
if (G300_B_PartyIsSleeping) A1013_i_StaminaAmount <<= 1;
if ((A1008_ui_Delay = (G313_ul_GameTime - G362_l_LastPartyMovementTime)) > 80) {
        A1013_i_StaminaAmount++;
        if (A1008_ui_Delay > 250) A1013_i_StaminaAmount++;
}

do {
        A1008_ui_StaminaAboveHalf = (A1007_ui_StaminaGainCycleCount <= 4);
        if (Champion->Food < -512) {
                if (A1008_ui_StaminaAboveHalf) { A1009_i_StaminaLoss += A1013_i_StaminaAmount;
                                                 Champion->Food -= 2; }
        } else {
                if (Champion->Food >= 0) A1009_i_StaminaLoss -= A1013_i_StaminaAmount;
                Champion->Food  -= A1008_ui_StaminaAboveHalf ? 2 : A1007_ui_StaminaGainCycleCount >> 1;
        }
        /* ... the same again for Water, with 1 instead of 2 and >> 2 instead of >> 1 ... */
        A1007_ui_StaminaGainCycleCount--;
} while (A1007_ui_StaminaGainCycleCount
      && ((Champion->CurrentStamina - A1009_i_StaminaLoss) < Champion->MaximumStamina));
F325_bzzz_CHAMPION_DecrementStamina(A1006_ui_ChampionIndex, A1009_i_StaminaLoss);
```

A negative decrement is a gain. Food and water are a **battery**: while both are above zero, each iteration
of the loop hands back `2 x amount` stamina and burns a little of each. The number of iterations is set by
how far below maximum the stamina is, so recovery is fast *and* expensive - exertion is paid for in food,
immediately, in the same call.

HALK, `MaximumStamina` 750 so `amount` = 1, food and water both healthy:

| stamina | cycles | loops | food | water | stamina |
|---|---|---|---|---|---|
| 100% | 4 | 1 | -2 | -1 | +0 |
| 90% | 4 | 4 | -8 | -4 | +8 |
| 60% | 4 | 4 | -8 | -4 | +8 |
| 49% | 6 | 6 | -13 | -6 | +12 |
| 24% | 8 | 8 | -20 | -9 | +16 |
| 12% | 10 | 10 | -29 | -13 | +20 |
| 6% | 12 | 12 | -40 | -18 | +24 |
| 2% | 14 | 14 | -53 | -24 | +28 |
| 0% | 22 | 22 | -125 | -58 | +44 |

At full stamina the loop runs **once** and the whole call costs 2 food and 1 water. Flat on your face it
runs eighteen times, costs 85 food and 39 water, and hands back 36 stamina.

`amount = bounded(1, (MaximumStamina >> 8) - 1, 6)` needs 768 stamina for 2 and 1792 for the cap of 6.
Twenty-one of the twenty-four champions start on 1; HAWK, STAMM and AZIZI start on 2. Sleeping doubles it,
and standing still for 250 ticks adds 2 - so a stationary sleeping champion recovers four times as fast per
call and forty-four times as fast per second.

## 6. The two bars

```c
VOID F344_xxxx_INVENTORY_DrawPanel_FoodOrWaterBar(P712_i_Amount, P713_i_Y, P714_i_Color)
{
        L1070_i_Color = (P712_i_Amount < -512) ? C08_COLOR_RED
                      : (P712_i_Amount <    0) ? C11_COLOR_YELLOW : P714_i_Color;
        L1071_i_PixelWidth = P712_i_Amount + 1024;
        if (L1071_i_PixelWidth == 3072) L1071_i_PixelWidth = 3071;
        L1071_i_PixelWidth >>= 5;                                    /* 0..95 pixels */
        F343(115, P713_i_Y + 2, L1071_i_PixelWidth, C00_COLOR_BLACK);   /* the shadow */
        F343(113, P713_i_Y,     L1071_i_PixelWidth, L1070_i_Color);
}
```

`Food` and `Water` are plain signed `int`s running from +2048 down to a hard floor of -1024, and the bar
shows the *whole* range - the visible bar is already a third full when you are at zero. Three zones:

| range | state | effect | colour |
|---|---|---|---|
| +2048 .. 0 | fed | the battery pays out stamina | light brown / blue |
| 0 .. -512 | hungry | still draining, but no stamina bonus | yellow |
| -512 .. -1024 | starving | now *draining* stamina every call | red |

At rest - full stamina, one loop per call - the timings come out in round numbers:

| | full to yellow | yellow to red | asleep |
|---|---|---|---|
| food | 4h 00m | 1h 00m | 5m27s / 1m21s |
| water | 8h 00m | 2h 00m | 10m55s / 2m43s |

Champions come out of the mirrors at `Food = Water = 1500 + M03_RANDOM(256)`, so between 1500 and 1755.

`G242_ai_Graphic559_FoodAmounts[8]` - eight 16-bit values at offset 1378 of graphic 559 - is what the mouth
gives back, capped at 2048:

| icon | APPLE | CORN | BREAD | CHEESE | SCREAMER SLICE | WORM ROUND | DRUMSTICK | DRAGON STEAK |
|---|---|---|---|---|---|---|---|---|
| amount | 500 | 600 | 650 | 820 | 550 | 350 | 990 | 1400 |

A `DRAGON STEAK` is 1400 of the 3072-point range - a little under half of everything a champion can hold.
A `WATERSKIN` holds three charges of 800 water each and is refilled to three at a fountain; a `WATER FLASK`
potion is worth 1600. Anything that can reach the mouth needs `MASK0x0001_MOUTH` in its
`ObjectInfo.AllowedSlots`. Eating a piece of food destroys the object; drinking only empties the flask
(`Type` becomes `C20_POTION_EMPTY_FLASK`, which is `BUG0_49`: the power is never reset, so an empty flask
still shows the power symbol of the last potion it held).

The mouth indicator in the inventory (`G048_s_Graphic562_Box_Mouth`) switches to
`C034_GRAPHIC_SLOT_BOX_WOUNDED` as soon as `Food` or `Water` goes below zero, or `PoisonEventCount` is
non-zero - it is the same frame the eye uses for a damaged statistic.

## 7. Starving to death

```c
VOID F325_bzzz_CHAMPION_DecrementStamina(P672_i_ChampionIndex, P673_i_Decrement)
{
        if ((L0988_i_Stamina = (Champion->CurrentStamina -= P673_i_Decrement)) <= 0) {
                Champion->CurrentStamina = 0;
                F321_AA29_CHAMPION_AddPendingDamageAndWounds_GetDamage(
                        P672_i_ChampionIndex, (-L0988_i_Stamina) >> 1,
                        MASK0x0000_NO_WOUND, C0_ATTACK_NORMAL);
        } else if (L0988_i_Stamina > Champion->MaximumStamina)
                Champion->CurrentStamina = Champion->MaximumStamina;
}
```

Below -512 the sign flips: each `aboveHalf` iteration **adds** `amount` to the loss instead of subtracting
it, and food and water can both do it at once. Stamina falls, hits zero, and half of the overshoot becomes
damage.

That damage is `C0_ATTACK_NORMAL`, and in `F321` the whole defence path - wound defence, sharp defence,
Anti-magic, Anti-fire, Wisdom, the party shields - sits inside `if (P665_i_AttackType != C0_ATTACK_NORMAL)`.
**Starvation cannot be armoured against.**

So does the wake-up call:

```c
if (P665_i_AttackType != C0_ATTACK_NORMAL) {
        /* ... defence, wounds ... */
        if (G300_B_PartyIsSleeping) F314_gzzz_CHAMPION_WakeUp();
}
G409_ai_ChampionPendingDamage[P662_i_ChampionIndex] += P663_i_Attack;
```

Starvation damage does not wake the party. Neither does poison. `F320_akzz_CHAMPION_ApplyAndDrawPendingDamageAndWounds`
does not wake it either - it draws the damage number over the status box and, if the health reaches zero,
calls `F319_xxxx_CHAMPION_Kill`. A party can be slept to death in under ten minutes of real time and never
see it happen.

## 8. Poison

```c
F321_AA29_CHAMPION_AddPendingDamageAndWounds_GetDamage(
        P666_i_ChampionIndex, F025_aatz_MAIN_GetMaximumValue(1, P667_ui_Attack >> 6),
        MASK0x0000_NO_WOUND, C0_ATTACK_NORMAL);
if (--P667_ui_Attack) {
        Champion->PoisonEventCount++;
        L0980_s_Event.A.A.Type = C75_EVENT_POISON_CHAMPION;
        L0980_s_Event.A.A.Priority = P666_i_ChampionIndex;
        M33_SET_MAP_AND_TIME(L0980_s_Event.Map_Time, G309_i_PartyMapIndex, G313_ul_GameTime + 36);
        L0980_s_Event.B.Attack = P667_ui_Attack;
        F238_pzzz_TIMELINE_AddEvent_GetEventIndex_COPYPROTECTIONE(&L0980_s_Event);
}
```

Poison is a **self-rescheduling chain**, not a duration. Each link does `max(1, attack / 64)` damage,
decrements the attack by one and books itself 36 ticks later, so an attack of N means N events spread over
`(N-1) * 36` ticks with only one event slot occupied at a time. The timeline handler
(`C75_EVENT_POISON_CHAMPION`) decrements `PoisonEventCount` and calls `F322` again, so the count is really
"how many poison chains are running on this champion".

A creature's stored `PoisonAttack` first goes through `F307_fzzz_CHAMPION_GetStatisticAdjustedAttack`, which
because of **`BUG0_41`** always uses a factor of 170 - a Megamax C code-generation bug makes the current
statistic read as zero. The stored value is therefore multiplied by 170/128, and Vitality, the one statistic
that should have mattered, is ignored entirely. The compiler bug made poison *worse*, not better.

| creature | stored | adjusted | events | total damage | duration awake | asleep |
|---|---|---|---|---|---|---|
| Giant Scorpion | 240 | 318 | 318 | 699 | 41m50s | 3m48s |
| Swamp Slime | 15 | 19 | 19 | 19 | 2m22s | 0m12s |
| Rock pile | 5 | 6 | 6 | 6 | 0m39s | 0m03s |
| Couatl | 100 | 132 | 132 | 137 | 17m17s | 1m34s |
| Magenta Worm | 35 | 46 | 46 | 46 | 5m56s | 0m32s |
| Giant Wasp | 20 | 26 | 26 | 26 | 3m18s | 0m18s |

A Giant Scorpion sting is a forty-minute, 699-point death sentence that no armour touches and that will not
wake a sleeping party - and it is only rolled at all on a `M05_RANDOM(2)` coin flip *after* damage lands
(`GROUP2.C:357`). Projectiles carry poison the same way through `G366_i_ProjectilePoisonAttack`.

`C10_POTION_ANTIVENIN` calls `F323_xxxx_CHAMPION_Unpoison`, which sweeps all 467 event slots and deletes
every `C75_EVENT_POISON_CHAMPION` whose `Priority` is that champion, then zeroes `PoisonEventCount`.
`F319_xxxx_CHAMPION_Kill` does the same on death.

## 9. Statistics drift home

```c
if (!((int)G313_ul_GameTime & (G300_B_PartyIsSleeping ? 63 : 255))) {
        for (s = C0_STATISTIC_LUCK; s <= C6_STATISTIC_ANTIFIRE; s++) {
                A1008_ui_StatisticMaximum = Statistic[C0_MAXIMUM];
                if (Statistic[C1_CURRENT] < A1008_ui_StatisticMaximum) Statistic[C1_CURRENT]++;
                else if (Statistic[C1_CURRENT] > A1008_ui_StatisticMaximum)
                        Statistic[C1_CURRENT] -= Statistic[C1_CURRENT] / A1008_ui_StatisticMaximum;
        }
}
```

Every 256 ticks awake (56 s) and every 64 asleep, all seven statistics take one step back towards their
maximum - so damage to a statistic heals at exactly one point per 56 seconds, for all seven at once.

Above the maximum - which is where a `KU`, `ROS`, `DANE` or `NETA` potion puts you - the decay is
proportional: `current / maximum` per step. A Strength of 170 over a maximum of 45 loses 3 a step, then 2,
then 1, so the top of a potion evaporates quickly and the last few points linger. In 1.0 and 1.1 it was a
flat `-1`.

`F348_xxxx_INVENTORY_AdjustStatisticCurrentValue` caps a potion at 170 in 1.2 (255 in 1.0, 250 in 1.1),
halves the delta above 120 and halves it again above 150 - so the same potion that gives +18 at Strength 40
gives +5 at Strength 155.

## 10. Experience becomes levels

```c
L0908_i_SkillLevel = 1;
while (L0907_l_Experience >= 500) { L0907_l_Experience >>= 1; L0908_i_SkillLevel++; }
```

A pure doubling ladder. The mirrors hand out `125 << value` per hidden skill, and a base skill's experience
is the sum of its four hidden skills; a hidden skill's own level is the average of its experience and its
base skill's.

Level L needs `500 << (L - 2)` experience, and `G428_apc_SkillLevelNames[level - 2]` names it:

| level | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|
| name | NEOPHYTE | NOVICE | APPRENTICE | JOURNEYMAN | CRAFTSMAN | ARTISAN | ADEPT | EXPERT | LO MASTER | ARCHMASTER |
| experience | 500 | 1000 | 2000 | 4000 | 8000 | 16000 | 32000 | 64000 | 128000 | 8192000 |

The panel clamps the displayed level to 16, and level 1 is simply not printed at all.

The six `MASTER` ranks (levels 10 to 15) are printed with the characters `` ` `` `a` `b` `c` `d` `e` - font codes 96 to 101,
which are the six power runes, so they read LO, UM, ON, EE, PAL and MON MASTER.

`F304_apzz_CHAMPION_AddSkillExperience` gates the award three ways before anything is counted:

```c
if ((skill >= SWING) && (skill <= SHOOT) && (G361_l_LastCreatureAttackTime < (GameTime - 150)))
        experience >>= 1;                                  /* nothing has attacked you in 150 ticks */
if (A0915_ui_MapDifficulty = G269_ps_CurrentMap->C.Difficulty)
        experience *= A0915_ui_MapDifficulty;              /* 0 on level 0, 1..6 below */
if ((skill >= SWING) && (G361_l_LastCreatureAttackTime > (GameTime - 25)))
        experience <<= 1;                                  /* something attacked you 25 ticks ago */
```

so the same blow is worth **four times** as much in a live melee as it is against an already-dead creature,
and six times as much on level 12 as on level 1. Map difficulties run 0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5, 5, 6, 6
for levels 0 to 13.

`TemporaryExperience` takes `bounded(1, experience >> 3, 100)` on top, capped at 32000, and is decremented
by one per champion per `F331` call. It counts towards the *displayed* skill level but is deliberately
excluded whenever the level is read for a level-up test
(`MASK0x4000_IGNORE_OBJECT_MODIFIERS | MASK0x8000_IGNORE_TEMPORARY_EXPERIENCE`), so a temporary boost can
never trigger a permanent one.

## 11. What a level costs the body

| class | health / level | stamina / level | major +1..2 | minor +0..1 | mana |
|---|---|---|---|---|---|
| FIGHTER | 3 x L | MaxStamina / 16 | Strength | Dexterity | - |
| NINJA | 2 x L | MaxStamina / 21 | Dexterity | Strength | - |
| PRIEST | 1.5 x L (rounded up) | MaxStamina / 25 | - | Wisdom | L + rnd(0..3) |
| WIZARD | 1 x L | MaxStamina / 32 | Wisdom | - | 1.5 x L + rnd(0..3) |

Health then takes `L' + M02_RANDOM((L' >> 1) + 1)` and stamina `S + M02_RANDOM((S >> 1) + 1)`, so the table
gives floors, not means. Both Priest and Wizard also gain `M02_RANDOM(3)` Anti-magic.

```c
A0915_ui_VitalityAmount = M05_RANDOM(2);
if (L0916_i_BaseSkillIndex != C02_SKILL_PRIEST)
        A0915_ui_VitalityAmount &= AP638_ui_SkillLevelAfter;
Statistics[C4_STATISTIC_VITALITY][C0_MAXIMUM] += A0915_ui_VitalityAmount;
Statistics[C6_STATISTIC_ANTIFIRE][C0_MAXIMUM] += M05_RANDOM(2) & ~AP638_ui_SkillLevelAfter;
```

Vitality gains `rnd(2)` ANDed with the new level for everything except Priest, so a Fighter, Ninja or Wizard
can only gain Vitality on **odd** levels while a Priest can gain it on every one. Anti-fire is the exact
mirror image (`& ~level`) - only on **even** levels, for everybody.

Stamina is a percentage of what you already have, so it compounds: about +7.7% a level for a Fighter and
+4.7% for a Wizard. Health is linear in the level, so it does not. The clamps are 999 health, 9999 stamina
and 900 mana.

## 12. What 1.2 changed

| | 1.0 / 1.1 | 1.2 |
|---|---|---|
| `F331` while sleeping | every 64 ticks | every 16 ticks |
| mana gain | `MaxMana / 64 + 1` | `MaxMana / 40 + 1`, doubled asleep |
| mana stamina cost | `max(7, 16 - level)` | x the gain |
| sleeping stamina | `+= max(1, amount >> 1)` | `amount <<= 1` |
| standing-still bonus | at 100 and 500 ticks | at 80 and 250 ticks |
| sleeping health | `+= max(1, gain >> 1)` | `gain <<= 1` |
| `EKKHARD CROSS` | `+= 1` | `+= (gain >> 1) + 1` |
| statistics recover | every 256 ticks | every 64 while sleeping |
| over-maximum decay | `-1` | `-= current / maximum` |
| potion cap | 255 (1.0) / 250 (1.1) | 170, halved above 120 and again above 150 |

Every one of these is marked `CHANGE3_00_IMPROVEMENT` "Faster regeneration" or `CHANGE3_13_IMPROVEMENT` in
the source. Version 1.2 did not rebalance the dungeon - it rebalanced the *body*, and made sleeping the
intended way to recover.

## 13. Bugs in this path

| bug | effect |
|---|---|
| `BUG0_00` | `G407_s_Party.Scents[i] == L1014_s_Scent;` at the top of `F331` - a comparison whose result is thrown away. The scent trail is only ever decayed, never written here. |
| `BUG0_41` | the Megamax compiler miscompiles `F307`, so Anti-fire and Anti-magic are ignored completely, and Vitality is ignored against poison and against the chance of being wounded. |
| `BUG0_45` | the wound-probability test would run backwards if `BUG0_41` were fixed - higher Vitality would mean *more* wounds. |
| `BUG0_49` | drinking a potion sets `Type` to `EMPTY FLASK` but never resets `Power`, so an examined empty flask still shows the power symbol of what it held. |
| `BUG0_53` | the party can sleep while a candidate champion's inventory is open, which allows the champion - and every object on them - to be cloned on waking. |

---

Data: [champion_metabolism.csv](champion_metabolism.csv) - per-champion metabolic profile for all twenty-four
mirrors (health and mana gain per call, duty cycles, stamina `amount`, mana price, starting base skill
levels, and full-heal times awake and asleep).

Sources: `CHAMPION.C` `F331` / `F304` / `F303` / `F322` / `F323` / `F325` / `F319` / `F321` / `F320`,
`MAIN.C` main loop and the vertical blank handler, `INVNTORY.C` `F344` / `F345` / `F348` / `F349`,
`TIMELINE.C` `C75_EVENT_POISON_CHAMPION`, `COMMAND.C` `C145_COMMAND_SLEEP`, `START.C` `F456` / `F457`.
Data: graphic 559 (`FoodAmounts` at 1378, `CreatureInfo` at 676), graphic 562 (panel boxes),
`DUNGEON.DAT` champion texts.
