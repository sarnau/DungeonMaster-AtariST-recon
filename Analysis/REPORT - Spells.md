# Dungeon Master — the spells

![spells](spells.png)

Data extracted from `DM v1.2 English/files/GRAPHICS.DAT`; code references are to the ReDMCSB
reconstruction under `decomp/reference/ReDMCSB/SOURCE/ENGINE/`.
Renderer: [render_spells.py](render_spells.py) · extractor: [spell_data.py](spell_data.py) ·
tabular dump: [spells.csv](spells.csv).

## The whole magic system is 230 bytes

Three arrays in graphic 560 are all there is:

| global | size | contents |
|---|---|---|
| `G485_aauc_Graphic560_SymbolBaseManaCost[4][6]` | 24 bytes | what each rune costs at its own step |
| `G486_auc_Graphic560_SymbolManaCostMultiplier[6]` | 6 bytes | how much the power rune scales the rest |
| `G487_as_Graphic560_Spells[25]` | 200 bytes | the twenty-five recognised rune sequences |

```c
typedef struct {
        long Symbols;                        /* MS byte: 0 = definition does not include a power rune */
        unsigned char BaseRequiredSkillLevel;
        unsigned char SkillIndex;
        unsigned int Attributes;             /* bits 15-10 Duration, 9-4 Type, 3-0 Kind */
} SPELL;
```

There is no spell *name* anywhere in the game. Nothing in the data is called "Fireball"; the engine
only knows a rune sequence, a skill, a required level, and an index into one of three tables.

## The runes are font characters

`F399_xxxx_MENUS_AddChampionSymbol` builds the character straight from the step and the button index:

```c
Champion->Symbols[SymbolStep] = 96 + (SymbolStep * 6) + SymbolIndex;
```

So the twenty-four runes are simply characters 96 to 119, sitting in graphic 557 immediately after the
alphabet as ordinary 5 × 6 pixel glyphs. Steps 0 to 3 are the four rows of six:

| step | chars | runes | what they are |
|---|---|---|---|
| 0 | 96–101 | LO UM ON EE PAL MON | power |
| 1 | 102–107 | YA VI OH FUL DES ZO | elemental influence |
| 2 | 108–113 | VEN EW KATH IR BRO GOR | form |
| 3 | 114–119 | KU ROS DAIN NETA RA SAR | class / alignment |

The rune *names* are not in the game — they are pictures. But eight of the twenty-four can be recovered
from the data itself, because DM names its potions after the rune that distinguishes them and the
spell table says which spell brews which potion: `VI` alone makes the VI POTION, `YA BRO` makes the YA
POTION, `VI BRO` makes the BRO POTION, `FUL BRO KU` the KU POTION, `OH BRO ROS` the ROS POTION,
`YA BRO DAIN` the DANE POTION, `YA BRO NETA` the NETA POTION, and `ZO VEN` the VEN POTION. The rest
of the names come from the manual.

The same six power-rune glyphs are reused as the prefixes of the six MASTER skill titles in
`G428_apc_SkillLevelNames`, which is why those levels read LO MASTER through MON MASTER.

## What a spell costs

Mana is charged the moment a rune is clicked, in `F399`, and never at cast time:

```c
cost = G485_SymbolBaseManaCost[step][index];
if (step) cost = (cost * G486_SymbolManaCostMultiplier[Symbols[0] - 96]) >> 3;
if (cost <= champion->CurrentMana) { champion->CurrentMana -= cost; ...append the rune... }
```

| step | index 0 | index 1 | index 2 | index 3 | index 4 | index 5 |
|---|---|---|---|---|---|---|
| power | LO = 1 | UM = 2 | ON = 3 | EE = 4 | PAL = 5 | MON = 6 |
| elemental influence | YA = 2 | VI = 3 | OH = 4 | FUL = 5 | DES = 6 | ZO = 7 |
| form | VEN = 4 | EW = 5 | KATH = 6 | IR = 7 | BRO = 7 | GOR = 9 |
| class / alignment | KU = 2 | ROS = 2 | DAIN = 3 | NETA = 4 | RA = 6 | SAR = 7 |

| power rune | LO | UM | ON | EE | PAL | MON |
|---|---|---|---|---|---|---|
| multiplier (`>> 3`) | ×1.0 | ×1.5 | ×2.0 | ×2.5 | ×3.0 | ×3.5 |
| added to required skill level | +1 | +2 | +3 | +4 | +5 | +6 |

The power rune pays face value; everything after it is scaled. Two consequences fall out:

- `F400_xxxx_MENUS_DeleteChampionSymbol` removes a rune but **does not refund its mana**. Neither does
  a sequence that turns out to be meaningless — you pay for the mumbling.
- `SymbolStep` is advanced with `M17_NEXT`, which wraps 3 back to 0. Click a fifth rune on a complete
  four-rune spell and it **overwrites the power rune in place**, at power-rune prices, leaving the
  other three runes alone.

Cheapest spell in the game: `LO YA`, three mana, a stamina potion. Dearest: `LO DES IR SAR` and
`LO ZO BRO RA` at twenty-one — seventy-five apiece if you lead with MON, which is more mana than any
champion in the Hall of Champions starts with.

## Whether it works — `F412_xxxx_MENUS_GetChampionSpellCastResult`

```c
powerOrdinal = Symbols[0] - '_';                                     /* 1..6 */
required     = spell->BaseRequiredSkillLevel + powerOrdinal;
experience   = random(8) + (required << 4)
             + (((powerOrdinal - 1) * spell->BaseRequiredSkillLevel) << 3)
             + required * required;
if (skillLevel < required)
        for each missing level
                if (random(128) > min(wisdom + 15, 115))
                        { AddSkillExperience(experience >> (required - skillLevel)); FAIL; }
```

Casting above your level is a per-level coin flip weighted by wisdom, capped at 115/128 per level once
wisdom reaches 100. Failure still pays experience — halved once per missing level — so grinding a spell
you cannot yet cast is exactly how you learn it. Success pays the full amount and freezes the action
icon for the spell's `Duration`.

The three failure messages are all in `F410`: `" MUMBLES A MEANINGLESS SPELL."`,
`" NEEDS MORE PRACTICE WITH THIS <class> SPELL."`, and `" NEEDS AN EMPTY FLASK IN HAND FOR POTION."`.
Only the last one is special: it returns `C3_SPELL_CAST_FAILURE_NEEDS_FLASK`, and `F408` leaves the
runes on screen for it, so you can put a flask in hand and press CAST again.

`F409_xxxx_MENUS_GetSpellFromSymbols` returns NULL immediately if `Symbols[1]` is empty, so a lone
power rune can never be a spell. It also carries a branch for spells that pin a specific power rune —
all 25 records have zero in that byte, and the comment in the reconstruction calls it *never used with
actual spells*.

## All twenty-five spells

| runes | name | skill | kind | target | level LO/MON | mana LO/MON | freeze |
|---|---|---|---|---|---|---|---|
| `YA` | Stamina potion | Heal | potion | MA POTION | 3/8 | 3/13 | 15 |
| `YA IR` | Shield | Defend | other | PARTY SHIELD | 3/8 | 10/37 | 30 |
| `YA BRO` | Shield potion | Defend | potion | YA POTION | 3/8 | 10/37 | 25 |
| `YA BRO ROS` | Footprints | Earth | other | FOOTPRINTS | 2/7 | 12/44 | 18 |
| `YA BRO DAIN` | Wisdom potion | Heal | potion | DANE POTION | 5/10 | 13/47 | 15 |
| `YA BRO NETA` | Vitality potion | Heal | potion | NETA POTION | 5/10 | 14/51 | 15 |
| `VI` | Health potion | Heal | potion | VI POTION | 2/7 | 4/16 | 32 |
| `VI BRO` | Antidote potion | Heal | potion | BRO POTION | 2/7 | 11/40 | 26 |
| `OH VEN` | Poison Cloud | Water | projectile | POISON CLOUD | 4/9 | 9/34 | 27 |
| `OH BRO ROS` | Dexterity potion | Heal | potion | ROS POTION | 5/10 | 14/51 | 15 |
| `OH EW RA` | Thieves' Eye | Earth | other | THIEVES EYE | 4/9 | 16/58 | 33 |
| `OH KATH RA` | Lightning Bolt | Air | projectile | LIGHTNING BOLT | 5/10 | 17/62 | 30 |
| `OH IR RA` | Light | Air | other | LIGHT | 5/10 | 18/65 | 22 |
| `OH EW SAR` | Invisibility | Air | other | INVISIBILITY | 4/9 | 17/61 | 45 |
| `FUL` | Torch | Fire | other | MAGIC TORCH | 2/7 | 6/23 | 15 |
| `FUL IR` | Fireball | Fire | projectile | FIREBALL | 4/9 | 13/47 | 42 |
| `FUL BRO KU` | Strength potion | Heal | potion | KU POTION | 5/10 | 15/54 | 15 |
| `FUL BRO NETA` | Fire Shield | Defend | other | FIRE SHIELD | 5/10 | 17/61 | 28 |
| `DES VEN` | Poison Bolt | Water | projectile | POISON BOLT | 2/7 | 11/41 | 16 |
| `DES EW` | Harm Non-Material | Earth | projectile | HARM NON-MATERIAL | 2/7 | 12/44 | 20 |
| `DES IR SAR` | Darkness | Defend | other | DARKNESS | 2/7 | 21/75 | 12 |
| `ZO` | Open Door | Air | projectile | OPEN DOOR | 2/7 | 8/30 | 15 |
| `ZO VEN` | Poison potion | Water | potion | VEN POTION | 3/8 | 12/44 | 30 |
| `ZO BRO RA` | Mana potion | Priest | potion | EE POTION | 4/9 | 21/75 | 63 |
| `ZO KATH RA` | Zokathra | Wizard | other | ZOKATHRA | 1/6 | 20/72 | 15 |

`level` is `BaseRequiredSkillLevel` plus the power rune's ordinal, so it is the skill level needed
with LO and with MON. `freeze` is how many ticks the action icon is greyed out afterwards.

## The three kinds

### Potions — ten of the fifteen

A potion spell needs an EMPTY FLASK in a hand; `F411` looks at the action hand first, then the ready
hand. The flask object is not consumed — its `Type` is overwritten and its `Power` set to
`random(16) + powerOrdinal * 40`, so a MON potion is worth 240–255 power and a LO one 40–55. Drinking
it turns the flask back into an EMPTY FLASK, ready to be filled again.

| potion | spell | effect when drunk |
|---|---|---|
| MON POTION | **none** | *found in the dungeon only* |
| UM POTION | **none** | *found in the dungeon only* |
| DES POTION | **none** | *found in the dungeon only* |
| VEN POTION | `ZO VEN` | throwable: bursts into a poison cloud |
| SAR POTION | **none** | *found in the dungeon only* |
| ZO POTION | **none** | *found in the dungeon only* |
| ROS POTION | `OH BRO ROS` | dexterity +power/25+8 |
| KU POTION | `FUL BRO KU` | strength +power/35+5 |
| DANE POTION | `YA BRO DAIN` | wisdom +power/25+8 |
| NETA POTION | `YA BRO NETA` | vitality +power/25+8 |
| BRO POTION | `VI BRO` | cures poison |
| MA POTION | `YA` | restores stamina |
| YA POTION | `YA BRO` | champion shield defense |
| EE POTION | `ZO BRO RA` | restores mana |
| VI POTION | `VI` | heals and removes wounds |

MON, UM, DES, SAR and ZO potions can never be brewed. And the VEN POTION has no drink effect at all —
there is no case for it in `F349_dzzz_INVENTORY_ProcessCommand70_ClickOnMouth`. It exists to be thrown:
`PROJEXPL.C` turns a thrown VEN POTION into a POISON CLOUD, the very explosion that `OH VEN` fires.

### Projectiles — six spells that are six explosions

```c
F327_kzzz_CHAMPION_IsProjectileSpellCast(championIndex,
        M68_SPELL_TYPE(spell) + C0xFF80_THING_FIRST_EXPLOSION,
        GetBoundedValue(21, (powerOrdinal + 2) * (4 + (skillLevel << 1)), 255), 0);
```

The spell's `Type` **is** the explosion index, so the six projectile spells are explosions 0, 2, 3, 4,
6 and 7 fired down the corridor: FIREBALL, LIGHTNING BOLT, HARM NON-MATERIAL, OPEN DOOR, POISON BOLT,
POISON CLOUD. Explosion 1, SLIME, has no spell — it belongs to the Swamp Slime's attack. Neither do
SMOKE, FLUXCAGE or the two REBIRTH steps, which is why Fluxcage is a Chaos Strikes Back spell and not
a Dungeon Master one. `ZO` gets its skill level doubled before the energy is computed, so doors fly
open far harder than a fireball of the same rank. The required-mana argument is 0 — a projectile spell
was already paid for rune by rune.

### Other — nine spells with hand-written arithmetic

With `p = (powerOrdinal + 1) * 4`, so 8 at LO and 28 at MON:

| spell | runes | effect |
|---|---|---|
| LIGHT | `OH IR RA` | party light += `LightPowerToLightAmount[p/2 - 1]`, `10000 + ((p-8) << 9)` ticks |
| MAGIC TORCH | `FUL` | party light += `LightPowerToLightAmount[p/4 + 1]`, `2000 + ((p-3) << 7)` ticks |
| DARKNESS | `DES IR SAR` | party light −= `LightPowerToLightAmount[p/4]`, a fixed 98 ticks |
| THIEVES' EYE | `OH EW RA` | `p >>= 1` first, then `p*p` ticks |
| PARTY SHIELD | `YA IR` | `Party.ShieldDefense += p`, quartered if already over 50, `p*p` ticks |
| FOOTPRINTS | `YA BRO ROS` | shows the party's own scent trail, `p*p` ticks; below PAL only the newest scent |
| INVISIBILITY | `OH EW SAR` | **`p` ticks** — see below |
| FIRE SHIELD | `FUL BRO NETA` | `F403` with `(p*p) + 100` |
| ZOKATHRA | `ZO KATH RA` | makes a `JUNK` thing of type 51 in the ready hand, else the action hand, else drops it |

Invisibility is the odd one out. Party shield, thieves' eye and footprints all reach a shared
`Ticks = SpellPower * SpellPower` line; the invisibility case jumps straight past it to the
event-scheduling label below, so its duration is the raw spell power — **8 ticks at LO and 28 at MON,
against 64 and 784 for the others**. The reconstruction does not flag it as a bug, but nothing else in
that switch behaves this way.

## How the spell area is drawn

The spell area is 96 × 33 pixels at screen (224, 42), `G000_s_Graphic562_Box_SpellArea`.
`F394_ozzz_MENUS_SetMagicCasterAndDrawSpellArea` blits `C009_GRAPHIC_MENU_SPELL_AREA_BACKGROUND`,
paints the control strip black and highlights the caster's name. The two rune rows are not part of
that background: `F396` loads `C011_GRAPHIC_MENU_SPELL_AREA_LINES` — three 96 × 12 strips — and `F392`
copies strip 1 or strip 2 into a scratch bitmap, prints the runes into it with `F040_aacZ_TEXT_Print`,
and `F394` copies rows 1 to 11 of the result to the screen one line at a time. Strip 0 of graphic 11 is
never drawn at all, and neither is the first or last row of the other two.

The available runes sit 14 pixels apart from x 239; the champion's own runes 9 apart from x 241. The
buttons are `G464_as_Graphic561_Box_SpellSymbolsAndDelete[7]` — six rune boxes on the upper line and
the recant arrow at the right of the lower one; the rest of the lower box, x 234–303, is command 108,
CAST.

The background's top line is a pair of scroll arrows from an earlier design of the game — visible on
the photographs on the back of the early Atari ST box — and it is overwritten by the control strip
every single time the area is drawn. Press Escape fast enough while unfreezing the game and you can
see them flash.

## Which skills the spells train

| class | spells | breakdown |
|---|---|---|
| PRIEST | 12 | Heal 7, Defend 4, and the base Priest skill once (`ZO BRO RA`) |
| WIZARD | 13 | Air 4, Earth 3, Water 3, Fire 2, and the base Wizard skill once (`ZO KATH RA`) |

IDENTIFY and INFLUENCE — the other two hidden Priest skills — are trained by no spell whatsoever. They
come only from looking at objects and from the fighter and ninja actions. FIGHTER and NINJA never
appear in the spell table at all.

The two spells that name a *base* skill rather than a hidden one are also the cheapest to qualify for.
`ZO KATH RA` has `BaseRequiredSkillLevel` 0, so `LO ZO KATH RA` needs only Wizard 1 — anybody at all
can conjure a Zokathra gem, if they can find twenty mana.

## Odd corners

- **GOR appears in no spell.** Every other rune is used at least once; BRO is in nine spells, more than
  any other. GOR is form rune 6, character 113, and the game never looks at it.
- Four spells are a single rune plus the power rune: `FUL`, `ZO`, `YA` and `VI`. Eight use two runes and
  thirteen use the full three.
- The longest action freeze in the game is `ZO BRO RA` at 63 ticks — brewing mana costs more time than
  anything else. The shortest is `DES IR SAR` at 12.
- Both of the twenty-one-mana spells, darkness and the mana potion, cost exactly the same and are the
  only two that expensive.
- `YA IR` (the party shield spell) and `YA BRO` (the shield potion) cost identical mana and require an
  identical skill level, and both are Defend — one protects the party, one protects a single champion.

