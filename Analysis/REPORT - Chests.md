# Chests

Twelve chests, eight slots each, and a linked list that is unspooled into an array every time
you open one.

## The thing

```c
typedef struct {
        THING Next;
        THING Slot;
        unsigned int aUnreferenced :1;
        unsigned int Type          :2;
        unsigned int bUnreferenced :13;
        unsigned int cUnreferenced;   /* BUG0_00 Useless code */
} CONTAINER;

THING G425_aT_ChestSlots[8];
THING G426_T_OpenChest;

#define C144_ICON_CONTAINER_CHEST_CLOSED 144
#define C145_ICON_CONTAINER_CHEST_OPEN   145
```

Eight bytes, of which two are never read and only two bits of a third are. All twelve chests
in the dungeon have `Type` 0 - but the unreferenced bits are not all zero: four of them carry
`0x00F9` in that word, leftover data nothing looks at.

A chest holds a **linked list**, not an array. `Slot` points at the first object and each
object's `Next` points at the following one, exactly like the list on a dungeon square.

## Opening one

Like a scroll, a chest is opened by putting it in a champion's action hand. `F342` dispatches
on the thing type and `F333_xxxx_INVENTORY_OpenAndDrawChest` flattens the list into the
eight-entry array:

```c
G426_T_OpenChest = P692_T_Thing;
if (!P694_B_PressingEye) {
        F038_AA07_OBJECT_DrawIconInSlotBox(C09_SLOT_BOX_INVENTORY_ACTION_HAND, C145_ICON_CONTAINER_CHEST_OPEN);
}
F020_aAA5_MAIN_BlitToViewport(F489_ayzz_MEMORY_GetNativeBitmapOrGraphic(C025_GRAPHIC_PANEL_OPEN_CHEST),
                              &G032_s_Graphic562_Box_Panel, C072_BYTE_WIDTH, C08_COLOR_RED);
ChestSlotIndex = 0;
Thing = P693_ps_Container->Slot;
while (Thing != C0xFFFE_THING_ENDOFLIST) {
        F038_AA07_OBJECT_DrawIconInSlotBox(ChestSlotIndex + C38_SLOT_BOX_CHEST_FIRST_SLOT,
                                           F033_aaaz_OBJECT_GetIconIndex(Thing));
        G425_aT_ChestSlots[ChestSlotIndex++] = Thing;
        Thing = F159_rzzz_DUNGEON_GetNextThing(Thing);
}
while (ChestSlotIndex < 8) {
        F038_AA07_OBJECT_DrawIconInSlotBox(ChestSlotIndex + C38_SLOT_BOX_CHEST_FIRST_SLOT, CM1_ICON_NONE);
        G425_aT_ChestSlots[ChestSlotIndex++] = C0xFFFF_THING_NONE;
}
```

**There is no bound on the first loop.** A chest holding nine objects writes
`G425_aT_ChestSlots[8]` - past the end of an eight-entry array - and asks `F038` for slot box
46, past the end of the forty-six-entry `G030_as_Graphic562_SlotBoxes`. Chaos Strikes Back 2.1
added the guard as `CHANGE8_08_FIX`: *"Make sure that no more than the first 8 objects in a
chest are drawn"*.

The player cannot cause it - only eight slot boxes are clickable - but the dungeon data could.
It does not: the fullest chests in Dungeon Master hold exactly eight.

The panel geometry: graphic 25 into `G032_s_Graphic562_Box_Panel` (x 80-223, y 52-124) with RED
as the transparent colour, the "arrow for chest content" (graphic 18) into
`G033_s_Graphic562_Box_ArrowOrEye`, and the eight icons at slot boxes 38 to 45 - which are not
a grid but a cascade spilling out of the drawn chest:

```
38 (117,59)   39 (106,76)   40 (111,93)   41 (128,98)
42 (145,101)  43 (162,103)  44 (179,104)  45 (196,105)
```

`F038` returns immediately on `CM1_ICON_NONE` without clearing, so an empty slot simply shows
the recess already painted into graphic 25.

## Closing it

```c
Container->Slot = C0xFFFE_THING_ENDOFLIST;
for (ChestSlotIndex = 0; ChestSlotIndex < 8; ChestSlotIndex++) {
        if ((Thing = G425_aT_ChestSlots[ChestSlotIndex]) != C0xFFFF_THING_NONE) {
                if (ProcessFirstChestSlot) {
                        ProcessFirstChestSlot = FALSE;
                        Generic->Next = C0xFFFE_THING_ENDOFLIST;
                        Container->Slot = PreviousThing = Thing;
                } else {
                        F163_amzz_DUNGEON_LinkThingToList(Thing, PreviousThing, CM1_MAPX_NOT_ON_A_SQUARE, 0);
                        PreviousThing = Thing;
                }
        }
}
```

The list is rebuilt from the array, skipping empty slots - so **closing a chest silently
compacts it**. Take the third of five objects out and the two below it move up.

Dungeon Master never clears `G425_aT_ChestSlots` on the way out either; the stale `THING`
values sit there until the next chest overwrites them. CSB 2.1 added the clearing as
`CHANGE8_09_FIX`.

## BUG0_48

`F342_xxxx_INVENTORY_DrawPanel_Object` opens with an unconditional close:

```c
F334_akzz_INVENTORY_CloseChest(); /* BUG0_48 The contents of a chest are reorganized when an object
                                     with a statistic modifier is placed or removed on a champion */
```

Anything that redraws the panel closes and reopens the open chest - and closing compacts it.
Put on the Crown of Nerra or a Moonstone while a chest is open and its contents shuffle up to
fill the gaps.

Chaos Strikes Back 2.0 fixed it by only closing when the eye or mouth is being pressed; 2.1
reintroduced it while fixing something else. The reconstruction says so in the comment itself:
*"This reintroduces BUG0_48 in CSB21EN"*.

A related one, fixed in CSB 2.0 as `CHANGE7_27_FIX`, is that reopening an already-open chest was
not detected at all, so the same refresh path could reorganise the contents on screen while the
player watched.

## What may not go in a chest

Each object type carries an `AllowedSlots` word in `G237_as_Graphic559_ObjectInfo` - graphic
559, offset **1958**, 180 entries of six bytes. `MASK0x0400_CONTAINER` is the bit that lets it
into a chest.

| | |
|---|---|
| 134 | of the 180 object types may go in a chest |
| 46 | may not |

(The offset falls out of the reverse-declaration layout of graphic 559 and closes exactly on
the known anchors: `G243` at 676, `G242` at 1378, `G241` at 1394, `G240` at 1448, `G239` at
1450, `G238` at 1682, `G237` at 1958, `G236` at 3038, `G235` at 3054, `G234` at 3070.)

The 46 are every full-size weapon and every large piece of armour - swords, axes, clubs,
staves, bows, the torso and leg plates, all four shields, the Powertowers - plus the Boulder,
the Zokathra Spell, and, first in the list, **object info 1: the CHEST itself**. No chest
inside a chest.

Both forms of THE FIRESTAFF are barred (object info 30 and 68), which is the only reason the
endgame item cannot be filed away in a box.

## All twelve chests

| chest | where | | contents |
|---|---|---|---|
| 0 | L1 (2,31) c0 corridor | **8** | DRUMSTICK, CORN, CHEESE, BREAD, BREAD, MAGICAL BOX, scroll, EMPTY FLASK |
| 1 | L2 (16,13) c1 corridor | 6 | APPLE, CHEESE, scroll, scroll, GOLD COIN, GOLD COIN |
| 2 | L4 (7,10) c0 corridor | 3 | BRO POTION, MAGICAL BOX, FUL BOMB |
| 3 | L7 (5,21) c2 corridor | 2 | YA POTION, scroll |
| 4 | L10 (11,6) c1 corridor | 1 | SOLID KEY |
| 5 | L8 (28,0) c3 **teleporter** | 2 | GREEN GEM, scroll |
| 6 | L7 (3,2) c2 corridor | 1 | SKELETON KEY |
| 7 | L2 (0,13) c1 corridor | 5 | SILVER COIN, COPPER COIN x3, MAGICAL BOX |
| 8 | L2 (0,26) c3 **teleporter** | 1 | MIRROR OF DAWN |
| 9 | L5 (9,28) c1 corridor | 3 | SLAYER, WATER FLASK, DRUMSTICK |
| 10 | L1 (27,29) c0 corridor | 3 | scroll, YA POTION, YA POTION |
| 11 | L10 (28,27) c3 **wall** | **8** | DRUMSTICK x4, CHEESE x2, BREAD x2 |

Forty-three objects in twelve chests: 29 junk, 7 potions, 6 scrolls, 1 weapon.

Two chests are full to all eight slots - the food chest on level 1 at (2,31) and the larder on
level 10 at (28,27), which holds nothing but four drumsticks, two cheeses and two loaves.

Ten of the twelve sit on a corridor square, one is on a wall square (in an alcove) and **two
sit on open teleporter squares** - level 2 at (0,26) with the Mirror of Dawn, and level 8 at
(28,0) with the Green Gem. A chest left on an open teleporter is carried away the moment
anything disturbs the square.

Six of the game's 35 scrolls are inside chests, and the single WEAPON in any chest is the
SLAYER on level 5.
