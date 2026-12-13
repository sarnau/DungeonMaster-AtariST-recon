# Dungeon Master — the weapons

![weapons](weapons.png)

Data extracted from `DM v1.2 English/files/GRAPHICS.DAT` and `DUNGEON.DAT`; code references are to the
ReDMCSB reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_weapons.py](render_weapons.py) · extractor: [weapon_data.py](weapon_data.py) ·
tables: [weapons.csv](weapons.csv), [weapons_placed.csv](weapons_placed.csv),
[weapon_actions.csv](weapon_actions.csv).

## Two structures, and neither of them is the interesting one

```c
typedef struct {                        typedef struct {
        THING Next;                             unsigned char Weight;
        unsigned int Type         :7;           unsigned char Class;
        unsigned int DoNotDiscard :1;           unsigned char Strength;
        unsigned int Cursed       :1;           unsigned char KineticEnergy;
        unsigned int Poisoned     :1;           unsigned int  Attributes;
        unsigned int ChargeCount  :4;   } WEAPON_INFO;      /* 46 x 6 bytes at 1682 */
        unsigned int Broken       :1;
        unsigned int Lit          :1;   #define M65_SHOOT_ATTACK(a)              ((a) & 0x00FF)
} WEAPON;          /* 4 bytes */        #define M66_PROJECTILE_ASPECT_ORDINAL(a) (((a) >> 8) & 0x1F)
```

The third table is the one that gives a weapon its character: `OBJECT_INFO`, six bytes at
`1958 + 6 * (23 + weaponType)`. Its `Type` field is both the icon index and the object-name index,
`ObjectAspectIndex` picks the dungeon-view bitmap, `AllowedSlots` says which specialised slots will
take it, and **`ActionSetIndex` picks the three-button menu** — which is where nearly all the felt
difference between a rapier and a mace actually lives.

Not one weapon in the dungeon starts `Cursed`, `Poisoned`, `Broken` or `Lit` — all four bits are zero
on all 106 placed weapons — and every single one has `DoNotDiscard` set.

## All forty-six

| name | class | weight | strength | kinetic | shoot | fits in | actions | in dungeon |
|---|---|---|---|---|---|---|---|---|
| DIAMOND EDGE | swing 0 | 37 | 62 | 14 | — | quiver big | STAB / CHOP (2) / CLEAVE (5) | 1 |
| MORNINGSTAR | swing 0 | 50 | 60 | 15 | — | quiver big, chest | SWING / STUN (3) / MELEE (6) | 2 |
| THE INQUISITOR | swing 0 | 39 | 58 | 15 | — | quiver big | SWING / THRUST (5) / BERZERK (7) | 1 |
| FURY | swing 0 | 47 | 55 | 20 | — | quiver big | CHOP / MELEE (2) / FIREBALL (6) + | 1 |
| DELTA | swing 0 | 33 | 50 | 14 | — | quiver big | CHOP / MELEE (5) / THRUST (6) | 1 |
| VORPAL BLADE | swing 0 | 30 | 48 | 13 | — | quiver big | JAB / CLEAVE (2) / DISRUPT (4) | 2 |
| SAMURAI SWORD | swing 0 | 36 | 46 | 12 | — | quiver big | SLASH / PARRY (1) / MELEE (5) | 1 |
| STONE CLUB | swing 0 | 110 | 44 | 22 | — | quiver big | THROW / BASH (0) | **never placed** |
| SABRE | swing 0 | 35 | 42 | 11 | — | quiver big | SLASH / PARRY (1) / MELEE (5) | 2 |
| MACE OF ORDER | swing 0 | 41 | 42 | 13 | — | quiver big | SWING / BASH (2) / STUN (4) | 1 |
| RAPIER | swing 0 | 26 | 38 | 10 | — | quiver big | JAB / PARRY (1) / THRUST (5) | 1 |
| SWORD | swing 0 | 32 | 34 | 10 | — | quiver big | SWING / PARRY (2) / CHOP (3) | 2 |
| MACE | swing 0 | 31 | 32 | 10 | — | quiver big | SWING / BASH (2) / STUN (4) | 1 |
| FALCHION | swing 0 | 33 | 30 | 8 | — | quiver big | SWING / PARRY (2) / CHOP (3) | 3 |
| CLUB | swing 0 | 36 | 19 | 10 | — | quiver big | THROW / BASH (0) | 2 |
| TORCH | swing 0 | 11 | 8 | 2 | — | chest | SWING | 23 |
| STICK | swing 0 | 8 | 4 | 4 | — | quiver big | SWING | **never placed** |
| HARDCLEAVE | throw 2 | 65 | 70 | 44 | — | quiver big | CHOP / CLEAVE (3) / BERZERK (8) | 1 |
| AXE | throw 2 | 43 | 49 | 33 | — | quiver big | SWING / CHOP (0) / MELEE (5) | 2 |
| DAGGER | throw 2 | 5 | 10 | 19 | — | quiver big, quiver small, pouch, chest | THROW / STAB (0) / SLASH (2) | 5 |
| POISON DART | throw 12 | 3 | 7 | 23 | — | quiver big, quiver small, pouch, chest | THROW / STAB (0) | 5 |
| ROCK | throw 11 | 10 | 6 | 18 | — | quiver big, quiver small, pouch, chest | THROW | 3 |
| THROWING STAR | throw 1 | 1 | 3 | 19 | — | quiver big, quiver small, pouch, chest | THROW | 9 |
| ARROW | throw 10 | 2 | 2 | 10 | — | quiver big, quiver small, pouch, chest | THROW / STAB (0) | 8 |
| SLAYER | throw 10 | 2 | 2 | 28 | — | quiver big, quiver small, pouch, chest | THROW / STAB (0) | 4 |
| SLING | sling 39 | 19 | 5 | 20 | 50 | quiver big, chest | SHOOT | 2 |
| BOW | bow 20 | 10 | 1 | 50 | 50 | quiver big | SHOOT | 2 |
| CROSSBOW | bow 30 | 28 | 1 | 180 | 120 | quiver big | SHOOT | 1 |
| SPEEDBOW | bow 26 | 30 | 1 | 220 | 125 | quiver big | SHOOT | 1 |
| THE FIRESTAFF | magic/special 255 | 36 | 100 | 50 | 255 | quiver big | INVOKE / FUSE (0) / FLUXCAGE (0) | 1 |
| BOLT BLADE | magic/special 113 | 30 | 49 | 110 | 66 | quiver big | JAB / CHOP (0) / LIGHTNING (4) + | 1 |
| THE FIRESTAFF | magic/special 255 | 24 | 25 | 10 | 255 | quiver big | PARRY / BRANDISH (3) / FIRESHIELD (5) | 1 |
| YEW STAFF | magic/special 128 | 35 | 18 | 6 | — | quiver big | PARRY / LIGHT (0) + / DISPELL (3) + | 2 |
| STAFF OF CLAWS | magic/special 129 | 9 | 16 | 7 | — | quiver big | SLASH / BRANDISH (2) / CONFUSE (3) + | 1 |
| STAFF | magic/special 129 | 26 | 12 | 4 | — | quiver big | SWING | 2 |
| FLAMITT | magic/special 112 | 12 | 10 | 80 | 40 | chest | SWING / FIREBALL (7) + | 1 |
| SCEPTRE OF LYF | magic/special 131 | 18 | 9 | 4 | — | quiver big | PARRY / HEAL (3) / LIGHT (4) + | 1 |
| DRAGON SPIT | magic/special 132 | 8 | 3 | 1 | — | quiver big, chest | SWING | 1 |
| EYE OF TIME | magic/special 130 | 1 | 2 | 0 | — | pouch, chest | PUNCH / FREEZE LIFE (0) + | 1 |
| STORMRING | magic/special 131 | 1 | 2 | 0 | — | pouch, chest | SWING / LIGHTNING (3) + | 1 |
| TEOWAND | magic/special 140 | 2 | 1 | 20 | — | quiver big, pouch, chest | CALM / SPELLSHIELD (3) + / FIRESHIELD (4) + | 1 |
| HORN OF FEAR | magic/special 192 | 8 | 1 | 1 | — | quiver big, chest | BLOW HORN | 1 |
| WAND | magic/special 130 | 1 | 0 | 0 | — | quiver big, pouch, chest | CALM / SPELLSHIELD (2) + / HEAL (3) | 2 |
| STAFF OF MANAR | magic/special 159 | 29 | 0 | 4 | — | quiver big | SWING / DISPELL (3) + / FIRESHIELD (4) + | 1 |
| SNAKE STAFF | magic/special 131 | 21 | 0 | 3 | — | quiver big | HEAL / CALM (2) / BRANDISH (3) | 1 |
| THE CONDUIT | magic/special 136 | 33 | 0 | 7 | — | quiver big | SWING / LIGHTNING (2) + / WINDOW (4) + | **never placed** |

`(n)` is the minimum skill level for that action, `+` means it needs a charge. Weight is in tenths of
a kilogram. Hands and backpack accept anything; the `quiver big` bit (0x0040) is the one large quiver
slot, `quiver small` (0x0080) the other three, and `chest` (0x0400) is what decides whether an object
will go inside a chest at all — which is why a SWORD will not and a MORNINGSTAR will.

## Class decides which skill carries the weapon

| range | meaning |
|---|---|
| 0 | swing weapons |
| 1–15 | throw weapons (2 = daggers and axes, 10 = bow ammunition, 11 = sling ammunition, 12 = poison dart) |
| 16–31 | bows |
| 32–47 | slings |
| 112–255 | magic and special |

`F312_xzzz_CHAMPION_GetStrength` adds two skill levels of bonus for the matching skill: SWING for
classes 0 and 2, THROW for every other class below 16, SHOOT for 16 to 111. **Classes 112 and up get
no skill bonus at all** — a magic staff swings on raw strength alone. That is the whole of what `Class`
contributes to damage.

The classes are also matched at shoot time: a bow (16–31) will only fire class 10 and a sling (32–47)
only class 11, and the projectile's step energy is the weapon's class minus its class base — so a
higher class number inside the bow range means a *slower* arrow. BOW is 20, SPEEDBOW 26, CROSSBOW 30,
SLING 39.

## What a blow is worth

```c
/* F231_izzz_GROUP_GetMeleeActionDamage */
damage  = F312_xzzz_CHAMPION_GetStrength(champion, C01_SLOT_ACTION_HAND);   /* 0 is a total miss */
damage += M02_RANDOM((damage >> 1) + 1);
damage  = ((long)damage * (long)ActionDamageFactor) >> 5;
defense = M03_RANDOM(32) + CreatureInfo->Defense + (mapDifficulty << 1);
if (icon == C039_ICON_WEAPON_DIAMOND_EDGE)             defense -= defense >> 2;
else if (icon == C043_ICON_WEAPON_HARDCLEAVE)          defense -= defense >> 3;
damage  = M03_RANDOM(32) + damage - defense;
```

and `F312` itself is `random(16) + Strength statistic ± a load penalty for the weapon's weight +
WeaponInfo->Strength + (skillLevel << 1)`, the whole thing then scaled by stamina.

So a weapon contributes three separate numbers to a swing: its `Strength` added to the blow, its
`Weight` working against it, and its action set — which is where the damage factor of 16, 48, 60, 66
or 96 comes from.

**DIAMOND EDGE and HARDCLEAVE are the only two weapons named anywhere in the damage code**, and
VORPAL BLADE is the only one named in the hit code: its icon grants
`MASK0x8000_HIT_NON_MATERIAL_CREATURES` on every one of its actions, not just DISRUPT.

## The thirty-two actions

| # | action | ticks | damage factor | hit | stamina | defense | skill | exp | offered by |
|---|---|---|---|---|---|---|---|---|---|
| 2 | CHOP | 8 | 48 | 48 | 10 | 0 | Club | 10 | BOLT BLADE, FURY, FALCHION, SWORD, DELTA, DIAMOND EDGE, AXE, HARDCLEAVE |
| 4 | BLOW HORN | 6 | 0 | 0 | 1 | -4 | Influence | 0 | HORN OF FEAR |
| 6 | PUNCH | 1 | 32 | 38 | 1 | -10 | Fight | 8 | EYE OF TIME |
| 9 | STAB | 5 | 48 | 30 | 3 | -20 | Fight | 15 | DAGGER, DIAMOND EDGE, ARROW, SLAYER, POISON DART |
| 11 | FREEZE LIFE | 20 | 0 | 0 | 3 | -10 | Influence | 22 | EYE OF TIME |
| 13 | SWING | 6 | 16 | 32 | 2 | 5 | Swing | 6 | STORMRING, TORCH, FLAMITT, FALCHION, SWORD, THE INQUISITOR, AXE, MACE, MACE OF ORDER, MORNINGSTAR, STICK, STAFF, STAFF OF MANAR, THE CONDUIT, DRAGON SPIT |
| 15 | THRUST | 16 | 66 | 57 | 17 | -17 | Thrust | 19 | RAPIER, DELTA, THE INQUISITOR |
| 16 | JAB | 2 | 8 | 70 | 3 | -5 | Thrust | 11 | BOLT BLADE, RAPIER, VORPAL BLADE |
| 17 | PARRY | 18 | 8 | 18 | 1 | 29 | Parry | 17 | THE FIRESTAFF, FALCHION, SWORD, RAPIER, SABRE, SAMURAI SWORD, YEW STAFF, SCEPTRE OF LYF |
| 19 | BERZERK | 30 | 96 | 46 | 40 | -10 | Swing | 40 | THE INQUISITOR, HARDCLEAVE |
| 20 | FIREBALL | 42 | 0 | 0 | 5 | -7 | Fire | 35 | FLAMITT, FURY |
| 21 | DISPELL | 31 | 0 | 0 | 2 | -7 | Air | 25 | YEW STAFF, STAFF OF MANAR |
| 22 | CONFUSE | 10 | 0 | 0 | 2 | -7 | Influence | 0 | STAFF OF CLAWS |
| 23 | LIGHTNING | 38 | 0 | 0 | 4 | -7 | Air | 30 | STORMRING, BOLT BLADE, THE CONDUIT |
| 24 | DISRUPT | 9 | 55 | 46 | 5 | -7 | Air | 10 | VORPAL BLADE |
| 25 | MELEE | 20 | 60 | 64 | 25 | -5 | Club | 24 | FURY, SABRE, SAMURAI SWORD, DELTA, AXE, MORNINGSTAR |
| 27 | INVOKE | 16 | 0 | 0 | 2 | -9 | Wizard | 25 | THE FIRESTAFF |
| 28 | SLASH | 4 | 16 | 26 | 2 | 4 | Swing | 9 | STAFF OF CLAWS, DAGGER, SABRE, SAMURAI SWORD |
| 29 | CLEAVE | 12 | 48 | 40 | 10 | 0 | Swing | 12 | DIAMOND EDGE, VORPAL BLADE, HARDCLEAVE |
| 30 | BASH | 20 | 50 | 32 | 9 | 0 | Club | 11 | MACE, MACE OF ORDER, CLUB, STONE CLUB |
| 31 | STUN | 7 | 16 | 50 | 2 | 5 | Club | 10 | MACE, MACE OF ORDER, MORNINGSTAR |
| 32 | SHOOT | 14 | 0 | 0 | 3 | -15 | Shoot | 20 | BOW, CROSSBOW, SLING, SPEEDBOW |
| 33 | SPELLSHIELD | 30 | 0 | 0 | 1 | -7 | Defend | 20 | WAND, TEOWAND |
| 34 | FIRESHIELD | 35 | 0 | 0 | 2 | -7 | Defend | 20 | THE FIRESTAFF, TEOWAND, STAFF OF MANAR |
| 35 | FLUXCAGE | 2 | 0 | 0 | 6 | 8 | Wizard | 12 | THE FIRESTAFF |
| 36 | HEAL | 19 | 0 | 0 | 1 | -20 | Heal | 0 | WAND, SNAKE STAFF, SCEPTRE OF LYF |
| 37 | CALM | 9 | 0 | 0 | 1 | -5 | Influence | 0 | WAND, TEOWAND, SNAKE STAFF |
| 38 | LIGHT | 10 | 0 | 0 | 3 | 0 | Air | 20 | YEW STAFF, SCEPTRE OF LYF |
| 39 | WINDOW | 15 | 0 | 0 | 2 | -15 | Earth | 30 | THE CONDUIT |
| 41 | BRANDISH | 10 | 0 | 0 | 2 | -4 | Influence | 0 | STAFF OF CLAWS, THE FIRESTAFF, SNAKE STAFF |
| 42 | THROW | 0 | 0 | 0 | 0 | 0 | Throw | 5 | DAGGER, CLUB, STONE CLUB, ARROW, SLAYER, ROCK, POISON DART, THROWING STAR |
| 43 | FUSE | 2 | 0 | 0 | 2 | 8 | Wizard | 1 | THE FIRESTAFF |

`F383_xxxx_MENUS_SetActionList` builds the menu: **action 0 of a set is always offered, at minimum
skill level 1, whatever its properties byte says** — only actions 1 and 2 are filtered by skill level
and by `MASK0x0080_ACTION_REQUIRES_CHARGE`.

## Shooting and throwing

```c
/* SHOOT, MENUS.C */
F326_ozzz_CHAMPION_ShootProjectile(champion, ammunition,
        actionHandInfo->KineticEnergy + readyHandInfo->KineticEnergy,
        (M65_SHOOT_ATTACK(actionHandInfo->Attributes) + shootSkillLevel) << 1, stepEnergy);

/* THROW, F328_nzzz_CHAMPION_IsObjectThrown */
kinetic  = F312_GetStrength(...) + (class <= 12 ? WeaponInfo->KineticEnergy : 1);
kinetic += M03_RANDOM(16) + (kinetic >> 1) + throwSkillLevel;
attack   = GetBoundedValue(40, (throwSkillLevel << 3) + M03_RANDOM(32), 200);
step     = GetMaximumValue(5, 11 - throwSkillLevel);
```

Bow and ammunition both contribute kinetic energy, so a SPEEDBOW (220) with a SLAYER (28) is worth 248
against a BOW (50) with an ARROW (10) at 60. Only the *bow's* `ShootAttack` counts toward accuracy, and
a thrown object's accuracy comes entirely from the throw skill — the object itself adds nothing.

**BUG0_46** — the party can walk into its own shot. Throwing sets
`G311_i_ProjectileDisabledMovementTicks`; shooting and spell-casting do not, so SHOOT, LIGHTNING,
DISPELL, FIREBALL, SPIT, INVOKE and every projectile spell can be run into by the party that fired
them. Chaos Strikes Back 2.1 fixed it.

## Charges

`ChargeCount` is four bits and means three different things.

- **On a torch it is the light power.** `F337_akzz_INVENTORY_SetDungeonViewPalette` reads it straight
  out, sorts the eight hands of the party, and lets the four brightest torches plus a fifth arbitrary
  one set the dungeon brightness. Twenty-two of the twenty-three torches in the game start at 15 and
  one at 13.
- **On a magic weapon it is the number of times its charged action will fire.**
  `F405_xxxx_MENUS_DecrementCharges` is called by exactly six kinds of action: the projectile spells,
  CONFUSE, SPELLSHIELD and FIRESHIELD, FREEZE LIFE, LIGHT and WINDOW.
- **And on some weapons it means nothing at all.** A VORPAL BLADE in the dungeon carries 14 charges,
  but its set is JAB / CLEAVE / DISRUPT — no charge bit, no decrement, and icon 40 has no charged
  variant. The count is invisible and unread.

Six weapons do show it — EYE OF TIME, STORMRING, FLAMITT, STAFF OF CLAWS, BOLT BLADE and FURY each own
two consecutive icons, and `F033_aaaz_OBJECT_GetIconIndex` adds one while the count is non-zero.

**BUG0_65** — a TORCH made by an object generator or a projectile launcher has no charges at all:
`F167` only sets them if the torch is already `Lit`, which a freshly created one never is.

## Where they are

| level | count | weapons |
|---|---|---|
| 0 | 19 | ARROW ×2, AXE, BOW, CLUB, DAGGER ×2, POISON DART ×2, SAMURAI SWORD, SLING, STAFF, SWORD, THROWING STAR ×3, TORCH ×2, WAND |
| 1 | 18 | ARROW, CLUB, DAGGER ×2, FALCHION ×3, ROCK ×2, THROWING STAR ×3, TORCH ×6 |
| 2 | 11 | ARROW ×5, SABRE, SLING, SWORD, TORCH ×2, WAND |
| 3 | 6 | AXE, BOW, HORN OF FEAR, RAPIER, TEOWAND, TORCH |
| 4 | 8 | DAGGER, MACE, POISON DART ×3, STAFF OF CLAWS, TORCH ×2 |
| 5 | 12 | CROSSBOW, SLAYER ×3, THROWING STAR ×2, TORCH ×3, VORPAL BLADE ×2, YEW STAFF |
| 6 | 7 | BOLT BLADE, DRAGON SPIT, ROCK, SCEPTRE OF LYF, THE FIRESTAFF, THE INQUISITOR, TORCH |
| 7 | 5 | DELTA, MACE OF ORDER, STAFF OF MANAR, THROWING STAR, TORCH |
| 8 | 4 | STORMRING, TORCH ×3 |
| 9 | 4 | HARDCLEAVE, SPEEDBOW, TORCH, YEW STAFF |
| 10 | 5 | DIAMOND EDGE, FURY, MORNINGSTAR, SABRE, STAFF |
| 11 | 4 | MORNINGSTAR, SLAYER, SNAKE STAFF, TORCH |
| 12 | 1 | FLAMITT |
| 13 | 2 | EYE OF TIME, THE FIRESTAFF |

## What never was

- `DUNGEON.DAT` holds **107** WEAPON records and 106 are placed. The spare is record 105, a ROCK whose
  `Next` is `C0xFFFF_THING_NONE` — a free slot waiting for the first weapon a sensor or a spell needs
  to create.
- **Three weapons are fully defined and never placed anywhere: STONE CLUB, STICK and THE CONDUIT.**
  STONE CLUB is the heaviest weapon in the game at 11.0 kg (only PLATE OF DARC, at 14.1 kg, is a
  heavier object) and shares CLUB's THROW / BASH menu. THE CONDUIT is the only weapon in the game that
  would offer the WINDOW action.
- **Action set 34 — SWING / PARRY / SPIT — is complete**, with a minimum skill level and a charge
  requirement, and no object in the game points at it. DRAGON SPIT, the obvious candidate, was given
  set 5 instead: a single SWING. The weapon called DRAGON SPIT cannot spit.
- SPIT is one of eight actions that appear in no set any object uses. The others are `N`, two entries
  called `X`, KICK, WAR CRY, a second STAB and HACK. KICK and WAR CRY are not really lost: set 2,
  PUNCH / KICK / WAR CRY, is hard-coded in `F389` for a champion whose action hand is empty. Sets 0, 3,
  4 and 25 are all zeroes.
- **THE FIRESTAFF appears twice**, as weapon type 7 and type 45, with different icons, aspects and
  action sets: type 7 is PARRY / BRANDISH / FIRESHIELD and type 45 is INVOKE / FUSE / FLUXCAGE. Type 45
  also carries the highest `Strength` in the game at 100, against 65 for HARDCLEAVE, the best ordinary
  weapon.

