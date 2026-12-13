# The action area (DM v1.2 English)

`G001_s_Graphic562_Box_ActionArea` is 224-319, 77-121 — 96 x 45, between the spell area
and the movement arrows. It is the only part of the interface that shows four completely
different things in the same rectangle, and every one of them starts with the same
`FillBox` to black.

| mode | drawn by | contents |
|---|---|---|
| idle | `F387_hzzz_MENUS_DrawActionArea` | one tile per champion, showing the action-hand object |
| menu | `F387` | the acting champion's name and up to three action names |
| damage | `F385_xxxx_MENUS_DrawActionDamage` | an explosion graphic and a number |
| refusal | `F385` | `CAN'T REACH` or `NEED AMMO` |

## The menu is one bitmap in three sizes

`C010_GRAPHIC_MENU_ACTION_AREA` is 96 x 45. The two shorter menus blit **fewer rows of the
same bitmap**:

| box | coordinates | size | used when |
|---|---|---|---|
| `G499_s_Graphic560_Box_ActionArea3ActionsMenu` | 224-319, 77-121 | 96 x 45 | three actions |
| `G500_s_Graphic560_Box_ActionArea2ActionsMenu` | 224-319, 77-109 | 96 x 33 | two actions |
| `G501_s_Graphic560_Box_ActionArea1ActionMenu` | 224-319, 77-97 | 96 x 21 | one action |

so one piece of artwork gives a three-, two- and one-row menu with no second graphic.

The champion name goes at (235, 83), black on cyan, padded to
`C007_CHAMPION_NAME_MAXIMUM_LENGTH` = 7. The action names go at (241, 93 + 12n), cyan on
black, padded to `C012_ACTION_NAME_MAXIMUM_LENGTH` = 12. **All three are always printed** —
for a one-action menu the other two are twelve spaces landing on the black area below the
box. No branch, no cost.

## The idle tiles are a palette trick

Each champion gets a 20 x 35 tile at `x = index * 22 + 233`, y 86-120, filled
`C04_COLOR_CYAN`, with the action-hand object's 16 x 16 icon blitted into the middle at
y 95-110 with no transparency. Before the blit the icon is run through

```
G498_auc_Graphic560_PaletteChanges_ActionAreaObjectIcon
= { 0,0,0,0,0,0,0,0,0,0,0,0, 40, 0,0,0 }
```

Palette-change tables store `colour * 10` (`G017_..._PaletteChanges_NoChanges` is
`{0,10,20,...,150}`), so this maps **every colour to 0 and only colour 12 to 4**. The icon
becomes a flat black silhouette, and its `DARKEST_GRAY` pixels turn cyan and disappear
into the tile. One 16-byte table, no per-object artwork.

An object whose `ActionSetIndex` is 0 never gets that far — the icon buffer is filled with
cyan instead, so the tile reads as empty. A champion who cannot act gets the tile shaded
black by `VIDEO_ShadeScreenBox`.

## The damage display

```
damage > 40    graphic 14 at full size, 96 x 45, straight into G499
damage > 15    shrunk to 64 x 37, into G502 at 242-305, 81-117
otherwise      shrunk to 42 x 37, into G503 at 251-292, 81-117
```

The two shrunk versions are produced once by
`F129_szzz_VIDEO_BlitShrinkWithPaletteChanges` and kept in the derived-bitmap cache
(`C002_DERIVED_BITMAP_DAMAGE_TO_CREATURE_MEDIUM` / `..._SMALL`), so the second hit of the
same size costs nothing.

The number is converted digit by digit into a 5-byte buffer and right-aligned by walking x
back **three** pixels per digit from 274 — three, not six, so the digits deliberately
overlap into a tighter group than normal text.

`CAN'T REACH` prints at (242, 100) and `NEED AMMO` at (248, 100); the German and French
builds move both x values to fit their longer strings.

## Which actions you are offered

`F389_xxxx_MENUS_ProcessCommands116To119_SetActingChampion` picks the action set from
`G237_as_Graphic559_ObjectInfo[...].ActionSetIndex`, or **set 2 for an empty hand** — that
one is hard-coded and is not reachable through any object. An object whose index is 0
cannot be used to act at all and the click is dropped.

`F383_xxxx_MENUS_SetActionList` then filters. Slot 0 is always offered at minimum skill 1.
Slots 1 and 2 carry a property byte: **bit 7** means the object must still have a charge,
and **bits 6-0** are the minimum level in that action's own skill
(`G496_auc_Graphic560_ActionSkillIndex`). Anything that fails is dropped and the list
closes up — which is what decides between the three menu sizes.

## The 44 actions

Seven parallel arrays in graphic 560, one entry each: `G491` disabled ticks, `G492` damage
factor, `G493` hit probability, `G494` stamina cost, `G495` defence modifier (signed),
`G496` skill index, `G497` experience gain. Names come from `G490`, a run of
NUL-terminated strings walked by index.

| # | name | ticks | dmg | hit | sta | def | skill | exp |
|---|---|---|---|---|---|---|---|---|
| 1 | BLOCK | 6 | 15 | 22 | 4 | +36 | Parry | 8 |
| 2 | CHOP | 8 | 48 | 48 | 10 | 0 | Club | 10 |
| 4 | BLOW HORN | 6 | 0 | 0 | 1 | -4 | Influence | 0 |
| 5 | FLIP | 3 | 0 | 0 | 0 | -10 | Identify | 0 |
| 6 | PUNCH | 1 | 32 | 38 | 1 | -10 | Fight | 8 |
| 7 | KICK | 5 | 48 | 28 | 3 | -5 | Fight | 13 |
| 8 | WAR CRY | 3 | 0 | 0 | 1 | +4 | Parry | 7 |
| 9 | STAB | 5 | 48 | 30 | 3 | -20 | Fight | 15 |
| 10 | CLIMB DOWN | 35 | 0 | 0 | 40 | -15 | Steal | 15 |
| 11 | FREEZE LIFE | 20 | 0 | 0 | 3 | -10 | Influence | 22 |
| 12 | HIT | 4 | 20 | 20 | 3 | +16 | Fight | 10 |
| 13 | SWING | 6 | 16 | 32 | 2 | +5 | Swing | 6 |
| 14 | STAB | 10 | 60 | 42 | 4 | -15 | Thrust | 12 |
| 15 | THRUST | 16 | 66 | 57 | 17 | -17 | Thrust | 19 |
| 16 | JAB | 2 | 8 | 70 | 3 | -5 | Thrust | 11 |
| 17 | PARRY | 18 | 8 | 18 | 1 | +29 | Parry | 17 |
| 18 | HACK | 8 | 25 | 27 | 6 | +10 | Swing | 9 |
| 19 | BERZERK | 30 | 96 | 46 | 40 | -10 | Swing | 40 |
| 20 | FIREBALL | 42 | 0 | 0 | 5 | -7 | Fire | 35 |
| 21 | DISPELL | 31 | 0 | 0 | 2 | -7 | Air | 25 |
| 22 | CONFUSE | 10 | 0 | 0 | 2 | -7 | Influence | 0 |
| 23 | LIGHTNING | 38 | 0 | 0 | 4 | -7 | Air | 30 |
| 24 | DISRUPT | 9 | 55 | 46 | 5 | -7 | Air | 10 |
| 25 | MELEE | 20 | 60 | 64 | 25 | -5 | Club | 24 |
| 27 | INVOKE | 16 | 0 | 0 | 2 | -9 | Wizard | 25 |
| 28 | SLASH | 4 | 16 | 26 | 2 | +4 | Swing | 9 |
| 29 | CLEAVE | 12 | 48 | 40 | 10 | 0 | Swing | 12 |
| 30 | BASH | 20 | 50 | 32 | 9 | 0 | Club | 11 |
| 31 | STUN | 7 | 16 | 50 | 2 | +5 | Club | 10 |
| 32 | SHOOT | 14 | 0 | 0 | 3 | -15 | Shoot | 20 |
| 33 | SPELLSHIELD | 30 | 0 | 0 | 1 | -7 | Defend | 20 |
| 34 | FIRESHIELD | 35 | 0 | 0 | 2 | -7 | Defend | 20 |
| 35 | FLUXCAGE | 2 | 0 | 0 | 6 | +8 | Wizard | 12 |
| 36 | HEAL | 19 | 0 | 0 | 1 | -20 | Heal | 0 |
| 37 | CALM | 9 | 0 | 0 | 1 | -5 | Influence | 0 |
| 38 | LIGHT | 10 | 0 | 0 | 3 | 0 | Air | 20 |
| 39 | WINDOW | 15 | 0 | 0 | 2 | -15 | Earth | 30 |
| 40 | SPIT | 22 | 0 | 0 | 3 | -7 | Fire | 25 |
| 41 | BRANDISH | 10 | 0 | 0 | 2 | -4 | Influence | 0 |
| 42 | THROW | 0 | 0 | 0 | 0 | 0 | Throw | 5 |
| 43 | FUSE | 2 | 0 | 0 | 2 | +8 | Wizard | 1 |

Actions 0, 3 and 26 are placeholders — the names are literally `"N"`, `"X"` and `"X"` and
every column is zero.

The defence modifier is signed and mostly **negative**: most actions leave you more
exposed while they run. `PARRY` at +29 and `BLOCK` at +36 are the only two that really
defend, and `HEAL` at -20 and `STAB` at -20 are the most exposed.

## The action sets, and what triggers them

`G489_as_Graphic560_ActionSets[44]`, six bytes plus two of padding. Indices 0-2 are action
indices, 3-5 the matching property bytes. `*` below means the object must have a charge.

| set | actions | objects |
|---|---|---|
| 1 | INVOKE / FUSE / FLUXCAGE | THE FIRESTAFF |
| 2 | PUNCH / KICK / WAR CRY | *the empty hand — hard-coded* |
| 5 | SWING | TORCH, STICK, STAFF, DRAGON SPIT |
| 6 | SWING / FIREBALL 7* | FLAMITT |
| 7 | SWING / LIGHTNING 3* | STORMRING |
| 8 | SLASH / BRANDISH 2 / CONFUSE 3* | STAFF OF CLAWS |
| 9 | JAB / CHOP / LIGHTNING 4* | BOLT BLADE |
| 10 | CHOP / MELEE 2 / FIREBALL 6* | FURY |
| 11 | PARRY / BRANDISH 3 / FIRESHIELD 5 | THE FIRESTAFF (incomplete) |
| 12 | THROW / STAB / SLASH 2 | DAGGER |
| 13 | SWING / PARRY 2 / CHOP 3 | FALCHION, SWORD |
| 14 | JAB / PARRY / THRUST 5 | RAPIER |
| 15 | SLASH / PARRY / MELEE 5 | SABRE, SAMURAI SWORD |
| 16 | CHOP / MELEE 5 / THRUST 6 | DELTA |
| 17 | STAB / CHOP 2 / CLEAVE 5 | DIAMOND EDGE |
| 18 | JAB / CLEAVE 2 / DISRUPT 4 | VORPAL BLADE |
| 19 | SWING / THRUST 5 / BERZERK 7 | THE INQUISITOR |
| 20 | SWING / CHOP / MELEE 5 | AXE |
| 21 | CHOP / CLEAVE 3 / BERZERK 8 | HARDCLEAVE |
| 22 | SWING / BASH 2 / STUN 4 | MACE, MACE OF ORDER |
| 23 | SWING / STUN 3 / MELEE 6 | MORNINGSTAR |
| 24 | THROW / BASH | CLUB, STONE CLUB |
| 26 | THROW / STAB | ARROW, SLAYER |
| 27 | SHOOT | BOW, CROSSBOW, SLING, SPEEDBOW |
| 28 | CALM / SPELLSHIELD 2* / HEAL 3 | WAND |
| 29 | CALM / SPELLSHIELD 3* / FIRESHIELD 4* | TEOWAND |
| 30 | PARRY / LIGHT* / DISPELL 3* | YEW STAFF |
| 31 | SWING / DISPELL 3* / FIRESHIELD 4* | STAFF OF MANAR |
| 32 | HEAL / CALM 2 / BRANDISH 3 | SNAKE STAFF |
| 33 | SWING / LIGHTNING 2* / WINDOW 4* | THE CONDUIT |
| 35 | PARRY / HEAL 3 / LIGHT 4* | SCEPTRE OF LYF |
| 36 | BLOW HORN | HORN OF FEAR |
| 37 | FLIP | COPPER, SILVER and GOLD COIN |
| 38 | FREEZE LIFE | MAGICAL BOX |
| 39 | CLIMB DOWN | ROPE |
| 40 | THROW / STAB | POISON DART |
| 41 | BLOCK / HIT 2 | the seven shields |
| 42 | THROW | VEN POTION, FUL BOMB, ROCK, THROWING STAR |
| 43 | PUNCH / FREEZE LIFE* | EYE OF TIME |

Sets 0, 3, 4 and 25 are placeholders — `N / N / N`.

**Set 34 is not.** It is a complete, working entry — `SWING / PARRY / SPIT` at level 3,
requiring a charge — and **no object in the game points at it**. The only thing that can
SPIT is the Dragon Spit, and that weapon is wired to set 5, plain `SWING`. An entire
weapon behaviour is sitting finished in the data with nothing to trigger it.

## A note on graphic 559's layout

`G237_as_Graphic559_ObjectInfo[180]` sits at offset **1958**, which the reverse-declaration
rule gives as `3086 - (8 + 8 + 16 + 16 + 1080)`. The check is that
`OBJECT_INFO[i].Type` is the object's **icon index**, not a separate type code
(`F032_aaaY_OBJECT_GetType` returns it directly to `F033_aaaz_OBJECT_GetIconIndex`), and at
that offset entry 0 reads 30 (`SCROLL_OPEN`), entry 1 reads 144 (`CHEST_CLOSED`), entries
2-22 read 148-167 and 195 (the twenty-one potions), and entry 127 reads 0
(`JUNK_COMPASS_NORTH`) — matching `C000/C001/C002/C127_OBJECT_INFO_INDEX_FIRST_*` exactly.
Third confirmation of the layout rule, after graphics 562 and 560.

## Outputs

- `action_area.png` — the four modes and their variants, the 44 actions, the action sets
  (`render_action_area.py`)
