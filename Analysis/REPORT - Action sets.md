# ACTION_SET (DM v1.2 English)

`G489_as_Graphic560_ActionSets[44]` is at **offset 672 of graphic 560**, 8 bytes per
entry, ending at 1024 — two bytes before the spell table at 1026.

```c
typedef struct {
    unsigned char ActionIndicesAndProperties[6];
    /* [0..2] action indices, 255 = none
       [3..5] properties: bit 7 = requires a charge, bits 6-0 = minimum skill level */
    unsigned char Useless;      /* + 1 byte compiler padding */
} ACTION_SET;
```

An object's `OBJECT_INFO.ActionSetIndex` selects the set; index 0 means the object has no
actions at all.

## Two independent confirmations of the offset

There were two candidate offsets, 664 and 672, and the data decides between them.

1. `MENUS.C:347` sets `ActionSetIndex = 2` for an **empty hand**, with the comment
   *"Actions Punck, Kick and War Cry"*. At offset 672, set 2 decodes as exactly
   **PUNCH, KICK, WAR CRY**. At 664 it decodes as PUNCH/KICK/WAR CRY shifted into set 3
   while set 0 becomes three copies of action 0 — which would give scrolls and potions an
   action.
2. At 672, set 0 is `255, 255, 255` (no actions) and is used by the scroll, the chest and
   every potion — matching `ActionSetIndex == 0` meaning "none". At 664 those objects
   would get action 0.

## The Firestaff's two action sets

The single most telling row. The weapon table has two Firestaff entries, and they get
different action sets:

| weapon type | | action set | actions |
|---:|---|---:|---|
| 7 | The Firestaff (incomplete) | 11 | PARRY, BRANDISH (skill 3), FIRESHIELD (skill 5) |
| 45 | The Firestaff (complete) | 1 | **INVOKE, FUSE, FLUXCAGE** |

Only the completed staff can FUSE and cast FLUXCAGE — the two actions the endgame needs
to trap and transmute Lord Chaos. The incomplete staff is just a defensive weapon.

## Other clean matches

| set | actions | objects |
|---:|---|---|
| 27 | SHOOT | Bow, Crossbow, Sling, Speedbow |
| 36 | BLOW HORN | Horn of Fear |
| 37 | FLIP | copper, silver and gold coins |
| 38 | FREEZE LIFE | both Magical Boxes |
| 39 | CLIMB DOWN | Rope |
| 41 | BLOCK, HIT (skill 2) | all eight shields |
| 42 | THROW | Ven Potion, Ful Bomb, Rock, Throwing Star |
| 43 | PUNCH, FREEZE LIFE (needs charge) | Eye of Time |

The sword sets show the design clearly: each blade gets three escalating actions with a
minimum skill level, so the Diamond Edge (set 17) offers STAB, CHOP at skill 2 and
CLEAVE at skill 5, while The Inquisitor (set 19) offers SWING, THRUST at 5 and BERZERK
at 7.

"Requires a charge" marks the spell-casting actions on magic weapons — FIREBALL on the
Flamitt (skill 7), LIGHTNING on the Stormring (skill 3), CONFUSE on the Staff of Claws,
DISPELL and FIRESHIELD on the Staff of Manar, WINDOW on The Conduit.

## Unused sets

39 of the 44 sets are attached to at least one object. Set 2 is the bare-hand set, which
has no object by design. That leaves four genuinely unused:

- **3, 4 and 25** — three copies of action 0 (`C000_ACTION_N`), placeholders
- **34 — SWING, PARRY, SPIT (skill 3, needs charge)** — a complete, meaningful set with
  no object to use it. SPIT is otherwise unused in the game; the Dragon Spit weapon has
  only SWING (set 5).

That is another entry in the growing list of finished-but-unreachable content, alongside
object aspect 36, wall ornaments 9/13/18, door ornament 9, and the six object types with
icons but no instances.


## The whole of graphic 560

With `ACTION_SET[44]` anchored at 672, every region of graphic 560 is accounted for:

| region | offset | size | contents |
|---|---:|---:|---|
| header / boxes | 0 | 64 | palette changes, six `BOX_WORD`s |
| seven per-action arrays | 64 | 7 x 44 = 308 | `G491`..`G497`, see below |
| action names | 372 | 289 | 44 NUL-terminated strings (`G490`) |
| padding | 661 | 11 | |
| `ACTION_SET[44]` | **672** | 352 | |
| `SPELL[25]` | 1026 | 200 | |
| `SymbolManaCostMultiplier[6]` | 1226 | 6 | |
| `SymbolBaseManaCost[4][6]` | 1232 | 24 | |
| **end** | **1256** | | |

The seven 44-byte arrays are **not in declaration order** - the same trap the wall set, the stairs set
and the door sets each set in their own way. Identifying them by content:

| offset | array | evidence |
|---:|---|---|
| 64 | `ActionDisabledTicks` | BERZERK 40, FIREBALL 35 - cooldowns scale with power |
| 108 | `ActionSkillIndex` | the only run entirely <= 19 |
| 152 | `ActionDefense` | the only array with negative values (declared `char`) |
| 196 | `ActionStamina` | CLIMB DOWN and BERZERK both 40 |
| 240 | `ActionHitProbability` | zero for every spell action, non-zero for melee |
| 284 | `ActionDamageFactor` | zero for spells; BERZERK highest at 96 |
| 328 | `ActionExperienceGain` | FIREBALL 42, LIGHTNING 38 |

The `ActionSkillIndex` identification is self-proving once decoded: SWING->Swing, STAB->Thrust,
JAB->Thrust, PARRY->Parry, BLOCK->Parry, PUNCH and KICK->Fight, SHOOT->Shoot, THROW->Throw, HEAL->Heal,
FIREBALL->Fire, LIGHTNING and DISPELL->Air, WINDOW->Earth, INVOKE, FLUXCAGE and FUSE->Wizard, CLIMB
DOWN->Steal. Nothing is out of place. Actions 0, 3 and 26 are literally named **"N"** and **"X"** in the
data - the placeholder names in the reconstructed source came straight from here.

*(Merged from the former `REPORT - Skills and actions.md`.)*

## Outputs

- `DM v1.2 English/action_sets.png` — all 44 sets with skill levels, charge flags and users
- `DM v1.2 English/action_sets.csv` — the same as data
