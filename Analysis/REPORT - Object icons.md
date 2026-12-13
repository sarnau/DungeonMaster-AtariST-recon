# Weapon and armour object icons (DM v1.2 English)

## How an object reaches its icon

`F033_aaaz_OBJECT_GetIconIndex` returns `ObjectInfo[index].Type` — the `Type` field of
`OBJECT_INFO` **is** the icon index. `F141_anzz_DUNGEON_GetObjectInfoIndex` maps a
thing to that table by thing type plus the object's own `Type` bitfield:

| thing type | first `OBJECT_INFO` index | entries |
|---|---:|---:|
| Scroll | 0 | 1 |
| Container | 1 | 1 |
| Potion | 2 | 21 |
| **Weapon** | **23** | **46** |
| **Armour** | **69** | **58** |
| Junk | 127 | 53 |

`OBJECT_INFO` is `{int Type; uchar ObjectAspectIndex; uchar ActionSetIndex; int
AllowedSlots;}` — 6 bytes — and the 180-entry array sits at **offset 1958 of graphic
559** (found by matching the known icon constants: entry 25 → icon 4 `TORCH_UNLIT`,
entry 31 → icon 32 `DAGGER`, entry 50 → icon 51 `ARROW`, and so on).

Icons live in seven 256×32 graphics, **42–48**, 32 icons each (16 across, 2 down),
16×16 pixels: icon `i` is at graphic `42 + i/32`, column `i % 16`, row `(i % 32) / 16`.

Names come from **graphic 556**, 199 strings packed back to back with **bit 7 set on
the last character** of each string; the name index is the icon index.

A handful of icons are states rather than distinct objects — the torch burns down
through icons 4–7, scrolls have open/closed at 30/31, and the charge-carrying magic
weapons each have an empty/full pair — which is why some icon indices are skipped in
the per-type lists.

## Weapons — 46 types

`EYE OF TIME`, `STORMRING`, `TORCH`, `FLAMITT`, `STAFF OF CLAWS`, `BOLT BLADE`,
`FURY`, `THE FIRESTAFF`, `DAGGER`, `FALCHION`, `SWORD`, `RAPIER`, `SABRE`,
`SAMURAI SWORD`, `DELTA`, `DIAMOND EDGE`, `VORPAL BLADE`, `THE INQUISITOR`, `AXE`,
`HARDCLEAVE`, `MACE`, `MACE OF ORDER`, `MORNINGSTAR`, `CLUB`, `STONE CLUB`, `BOW`,
`CROSSBOW`, `ARROW`, `SLAYER`, `SLING`, `ROCK`, `POISON DART`, `THROWING STAR`,
`STICK`, `STAFF`, `WAND`, `TEOWAND`, `YEW STAFF`, `STAFF OF MANAR`, `SNAKE STAFF`,
`THE CONDUIT`, `DRAGON SPIT`, `SCEPTRE OF LYF`, `HORN OF FEAR`, `SPEEDBOW`,
`THE FIRESTAFF` (complete).

See `icons_weapons.png`.

## Armour — 58 types

`CAPE`, `CLOAK OF NIGHT`, `BARBARIAN HIDE`, `SANDALS`, `LEATHER BOOTS`, `ROBE` ×2,
`FINE ROBE` ×2, `KIRTLE`, `SILK SHIRT`, `TABARD`, `GUNNA`, `ELVEN DOUBLET`,
`ELVEN HUKE`, `ELVEN BOOTS`, `LEATHER JERKIN`, `LEATHER PANTS`, `SUEDE BOOTS`,
`BLUE PANTS`, `TUNIC`, `GHI`, `GHI TROUSERS`, `CALISTA`, `CROWN OF NERRA`,
`BEZERKER HELM`, `HELMET`, `BASINET`, `BUCKLER`, `HIDE SHIELD`, `WOODEN SHIELD`,
`SMALL SHIELD`, `MAIL AKETON`, `LEG MAIL`, `MITHRAL AKETON`, `MITHRAL MAIL`,
`CASQUE 'N COIF`, `HOSEN`, `ARMET`, `TORSO PLATE`, `LEG PLATE`, `FOOT PLATE`,
`LARGE SHIELD`, `HELM/PLATE/POLEYN/GREAVE/SHIELD OF LYTE`,
`HELM/PLATE/POLEYN/GREAVE/SHIELD OF DARC`, `DEXHELM`, `FLAMEBAIN`, `POWERTOWERS`,
`BOOTS OF SPEED`, `HALTER`.

The doubled `ROBE` and `FINE ROBE` entries are the body and legs pieces — same name,
different `AllowedSlots`.

See `icons_armour.png`.

## What is actually in the dungeon

A thing slot with `Next == 0xFFFF` is unused. Excluding those, and following container
and creature possession chains as well as square lists, the traversal reaches every
in-use object: **106/106 weapons** (1 free slot) and **121/121 armour**.

| | array | in use | types present | never placed |
|---|---:|---:|---|---|
| Weapon | 107 | 106 | 43 / 46 | 24 `STONE CLUB`, 33 `STICK`, 40 `THE CONDUIT` |
| Armour | 121 | 121 | 55 / 58 | 0 `CAPE`, 53 `DEXHELM`, 55 `POWERTOWERS` |

Most common weapons: `TORCH` ×23, `THROWING STAR` ×9, `ARROW` ×8, `DAGGER` ×5,
`POISON DART` ×5, `SLAYER` ×4.
Most common armour: `LEATHER PANTS` ×10, `SANDALS` ×8, `LEATHER JERKIN` ×8,
`LEATHER BOOTS` ×6, `MAIL AKETON` ×4, `SUEDE BOOTS` ×4, `BOOTS OF SPEED` ×4.

No weapon or armour in the shipped dungeon is flagged cursed.

Those six types have an icon, a name and an `OBJECT_INFO` entry but no instance in
`DUNGEON.DAT`. The file records only the dungeon's initial state, so anything the
engine creates at run time would not appear here — `G236_auc_Graphic559_AdditionalThingCounts[16]`
(graphic 559, offset 3038) reserves spare thing slots for exactly that purpose. I have
not traced which code path, if any, creates these six.

## Outputs

- `DM v1.2 English/icons_weapons.png`, `icons_armour.png`
- `DM v1.2 English/object_types.csv` — 104 rows: type, icon, name, placement count, aspect, action set, allowed slots

---

# Junk and potion icons

Same machinery: `OBJECT_INFO` index `127 + JUNK.Type` for junk (53 types) and
`2 + POTION.Type` for potions (21 types); `Type` field of that entry is the icon index;
the name is `ObjectNames[icon]` from graphic 556. Note the bitfield order — `POTION` is
`{Power:8; Type:7; DoNotDiscard:1}` so with LSB-first packing the type is
`(word >> 8) & 0x7F`, while `JUNK`/`WEAPON`/`ARMOUR` all put `Type` in the low 7 bits.

## Junk — 53 types

`COMPASS`, `WATERSKIN`, `JEWEL SYMAL`, `ILLUMULET`, `ASHES`, `BONES`, `COPPER COIN`,
`SILVER COIN`, `GOLD COIN`, then the 16 keys (`IRON KEY`, `KEY OF B`, `SOLID KEY`,
`SQUARE KEY`, `TOURQUOISE KEY`, `CROSS KEY`, `ONYX KEY`, `SKELETON KEY`, `GOLD KEY`,
`WINGED KEY`, `TOPAZ KEY`, `SAPPHIRE KEY`, `EMERALD KEY`, `RUBY KEY`, `RA KEY`,
`MASTER KEY`), `BOULDER`, `BLUE/ORANGE/GREEN GEM`, the food items (`APPLE`, `CORN`,
`BREAD`, `CHEESE`, `SCREAMER SLICE`, `WORM ROUND`, `DRUMSTICK`, `DRAGON STEAK`),
`GEM OF AGES`, `EKKHARD CROSS`, `MOONSTONE`, `THE HELLION`, `PENDANT FERAL`,
`MAGICAL BOX` ×2, `MIRROR OF DAWN`, `ROPE`, `RABBIT'S FOOT`, `CORBAMITE`, `CHOKER`,
`LOCK PICKS`, `MAGNIFIER`, `ZOKATHRA SPELL`, `BONES`. See `icons_junk.png`.

278 junk things in use (2 free slots), 46 of 53 types placed. Never placed:
`BONES` (both entries — champion bones are created on death), `ONYX KEY`,
`SAPPHIRE KEY`, `WORM ROUND` (dropped by Magenta Worms), `LOCK PICKS`,
`ZOKATHRA SPELL`. Most common: `DRUMSTICK` ×30, `CHEESE` ×27, `APPLE` ×27,
`COPPER COIN` ×21, `BREAD` ×16, `CORN` ×16.

## Potions — 21 types

`MON`, `UM`, `DES`, `VEN`, `SAR`, `ZO`, `ROS`, `KU`, `DANE`, `NETA`, `BRO`, `MA`, `YA`,
`EE`, `VI` potions, `WATER FLASK`, `KATH/PEW/RA/FUL BOMB`, `EMPTY FLASK`.
See `icons_potions.png`.

55 potion things in use (1 free slot), 11 of 21 types placed. Most common:
`EMPTY FLASK` ×16, `FUL BOMB` ×12, `VEN POTION` ×8, `VI POTION` ×5, `WATER FLASK` ×4.

### Six icons are blank in the artwork

Scanning all 224 icon tiles for uniform fill finds exactly ten blanks:
**29, 148, 149, 150, 164, 165, 166, 199, 200, 204**. 204 is `C204_ICON_EMPTY_BOX`
(deliberately empty) and 29/199/200 are unused UI slots. The other six are potions:
`MON` (148), `UM` (149), `DES` (150) and `KATH` (164), `PEW` (165), `RA` (166) bombs.

Cross-checking against the spell table settles why. `MENUS.C:1481` sets a brewed
potion's type from `M68_SPELL_TYPE(spell)`, and the 25-entry `SPELL` table
(`{long Symbols; uchar BaseRequiredSkillLevel; uchar SkillIndex; uint Attributes;}`,
8 bytes each) lives at **offset 1026 of graphic 560** — located by requiring every
entry to have a valid Kind (1-3) and a real skill index, which yields exactly one
candidate offset. Its ten potion spells produce types 3, 6, 7, 8, 9, 10, 11, 12, 13
and 14 only.

So a potion type is obtainable only if it is placed in the dungeon or brewable by one
of those ten spells. Eight types are neither: `MON`, `UM`, `DES`, `SAR`, `ZO`,
`KATH BOMB`, `PEW BOMB`, `RA BOMB`. Six of those eight are exactly the blank icons —
FTL drew no artwork for potions the player can never hold. `SAR` and `ZO` do have
artwork but are still unobtainable in this dungeon.

## Scroll and container

The remaining two `OBJECT_INFO` entries complete the 180-entry table: index 0 is the
scroll (icon 30 `OPEN SCROLL`, 31 when closed) and index 1 the container
(icon 144 `CHEST`, 145 when open). 34 scrolls and 12 chests are in use.
