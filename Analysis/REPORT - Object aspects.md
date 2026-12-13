# Object aspects (DM v1.2 English)

`OBJECT_ASPECT` is how an object looks lying on the dungeon floor, as opposed to the
16×16 inventory icon covered in the icon report. The table is
`G209_as_Graphic558_ObjectAspects[85]`, and it sits at **offset 1642 of graphic 558** —
directly after `PROJECTIL_ASPECT` at 1558, which is directly after `EXPLOSION_ASPECT`
at 1550.

```c
typedef struct {
    unsigned char FirstNativeBitmapRelativeIndex;   /* + C360_GRAPHIC_FIRST_OBJECT */
    unsigned char FirstDerivedBitmapRelativeIndex;
    unsigned char ByteWidth;                        /* width / 2 */
    unsigned char Height;
    unsigned char GraphicInfo;   /* bit 0 FLIP_ON_RIGHT, bit 4 ALCOVE; 7-5 and 3-1 unused */
    unsigned char CoordinateSet;
} OBJECT_ASPECT;
```

Two independent checks confirm the offset:

- for **all 85** entries the recorded `Height` equals the graphic's height and
  `ByteWidth × 2` equals its width — 85/85
- the aspects span graphics **360 to 445**, and creature graphics begin at 446, so the
  table exactly fills the object graphic range with nothing left over

## Linking objects to aspects

`OBJECT_INFO.ObjectAspectIndex` is the join. All **180 `OBJECT_INFO` entries** — 1 scroll,
1 container, 21 potions, 46 weapons, 58 armour, 53 junk — map into these 85 aspects, so
the floor appearance is shared far more aggressively than the icons are.

The most heavily shared aspects:

| aspect | graphic | objects | what they are |
|---:|---:|---:|---|
| 2 | 363 | 10 | every potion flask (ROS, KU, DANE, NETA, BRO, MA …) |
| 12 | 373 | 10 | the sword family (Bolt Blade, Fury, Falchion, Sword, Rapier, Sabre, Samurai Sword …) |
| 18 | 379 | 8 | the plain keys (Iron, Key of B, Solid, Square, Tourquoise, Cross, Onyx …) |
| 24 | 385 | 8 | cloth body armour (Robe ×2, Fine Robe ×2, Silk Shirt, Tabard, Ghi …) |
| 62 | 423 | 8 | the ornate keys (Gold, Winged, Topaz, Sapphire, Emerald, Ruby, Ra …) |
| 11 | 372 | 6 | the staff family (Staff of Claws, Sling, Staff, Yew Staff, Staff of Manar, Snake Staff) |

This is why every potion looks identical on the floor but each has its own lettered icon
in the inventory, and why the two key aspects split the sixteen keys into "plain" and
"ornate" rather than giving each its own artwork.

## Flags

Only **three** aspects set `FLIP_ON_RIGHT` (the sprite is mirrored when the object lies
on the right-hand side of a square): aspect 0 (the chest) and aspects 63 and 79, the two
Magical Boxes.

Only **one** aspect sets `ALCOVE` — aspect 0, the chest again, which is also the only
aspect with two native graphics (360 and 361, closed and open). Every other aspect has
exactly one.

`CoordinateSet` selects one of `G218_aaaauc_Graphic558_ObjectCoordinateSets[3][10][5][2]`,
the placement tables: set 0 for 30 aspects, set 1 for 50, set 2 for 5 (the bulky armour
pieces — torso plate, leg plate, mail aketon, crossbow/speedbow).

## One unused aspect

**Aspect 36, graphic 397** (48×14) is referenced by no `OBJECT_INFO` entry at all. The
artwork is finished — a brown strapped pouch or flask with a small metal fitting, close
in style to the waterskin at aspect 6 — but nothing in Dungeon Master ever displays it.
It joins the other pieces of finished-but-unplaced content found so far: wall ornaments
9, 13 and 18, door ornament 9, and the six weapon and armour types with icons but no
instances.

## Outputs

- `DM v1.2 English/object_aspects.png` — all 85 aspects with their graphics, dimensions,
  flags, coordinate set and the objects that use each
- `DM v1.2 English/object_aspects.csv` — the same as data, with the full object list per
  aspect
