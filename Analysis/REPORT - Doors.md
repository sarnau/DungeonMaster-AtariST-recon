# Doors

170 door squares, 170 `DOOR` things, four door sets, three bitmaps per set - and an opening
animation with no animation frames in it at all.

## The thing

```c
typedef struct {
        THING Next;
        unsigned int Type              :1;   /* picks the map's DoorSet0 or DoorSet1 */
        unsigned int OrnamentOrdinal   :4;
        unsigned int Vertical          :1;
        unsigned int Button            :1;
        unsigned int MagicDestructible :1;
        unsigned int MeleeDestructible :1;
        unsigned int Unreferenced      :7;
} DOOR;
```

The square byte carries the state and the orientation:

```c
#define M36_DOOR_STATE(square) ((square) & 0x0007)
#define C0_DOOR_STATE_OPEN                0
#define C1_DOOR_STATE_CLOSED_ONE_FOURTH   1
#define C2_DOOR_STATE_CLOSED_HALF         2
#define C3_DOOR_STATE_CLOSED_THREE_FOURTH 3
#define C4_DOOR_STATE_CLOSED              4
#define C5_DOOR_STATE_DESTROYED           5
#define MASK0x0008_DOOR_NORTH_SOUTH_ORIENTATION 0x0008
```

## DOOR_INFO - graphic 559, offset 580

```c
typedef struct {
        unsigned char Attributes;
        unsigned char Defense;
} DOOR_INFO;

#define MASK0x0001_CREATURES_CAN_SEE_THROUGH    0x0001
#define MASK0x0002_PROJECTILES_CAN_PASS_THROUGH 0x0002
#define MASK0x0004_ANIMATED                     0x0004
```

| set | attributes | | defense | graphics | used by |
|---|---|---|---|---|---|
| 0 | 0x03 | creatures see through, projectiles pass through | 110 | 108-110 | levels 0-5, 7-11 as DoorSet0 |
| 1 | 0x00 | none | 42 | 111-113 | **every** level as DoorSet1 |
| 2 | 0x00 | none | 230 | 114-116 | level 13 as DoorSet0 |
| 3 | 0x05 | creatures see through, ANIMATED | 255 | 117-119 | levels 6 and 12 as DoorSet0 |

Every map names two door sets and `DOOR.Type` picks between them with one bit. Every map
uses set 1 as its DoorSet1, so the weak wooden door is available everywhere; DoorSet0 varies.

Set 2 appears on level 13 alone. Set 3 is the only ANIMATED set, and `F111` mirrors it at
random:

```c
if (M07_GET(G275_as_CurrentMapDoorInfo[DoorType].Attributes, MASK0x0004_ANIMATED)) {
        if (M05_RANDOM(2)) F130_xxxx_VIDEO_FlipHorizontal(G074_puc_Bitmap_Temporary, ...);
        if (M05_RANDOM(2)) F131_xxxx_VIDEO_FlipVertical(G074_puc_Bitmap_Temporary, ...);
}
```

Two coin flips, four possible images, redrawn every frame - the same trick as the teleporter
field: one bitmap and a random number.

## DOOR_FRAMES - G179..G187, graphic 558, offsets 3972 down to 3332

```c
typedef struct {
        FRAME ClosedOrDestroyed;
        FRAME Vertical[3];
        FRAME LeftHorizontal[3];
        FRAME RightHorizontal[3];
} DOOR_FRAMES;
```

Nine of them, 80 bytes each, one per view square at D1, D2 and D3. Laid out in reverse
declaration order, so `G187_s_Graphic558_Frames_Door_D1R` sits lowest at 3332 and
`G179_..._Door_D3L` highest at 3972.

`G186_s_Graphic558_Frames_Door_D1C`, at offset 3412:

| frame | viewport box | source offset |
|---|---|---|
| ClosedOrDestroyed | x 64-159 y 17-102 | 0, 0 |
| Vertical[0] | x 64-159 y 17-38 | 0, 66 |
| Vertical[1] | x 64-159 y 17-60 | 0, 44 |
| Vertical[2] | x 64-159 y 17-82 | 0, 22 |
| LeftHorizontal[0] | x 64-75 y 17-102 | 36, 0 |
| LeftHorizontal[1] | x 64-87 y 17-102 | 24, 0 |
| LeftHorizontal[2] | x 64-99 y 17-102 | 12, 0 |
| RightHorizontal[0] | x 148-159 y 17-102 | 48, 0 |
| RightHorizontal[1] | x 136-159 y 17-102 | 48, 0 |
| RightHorizontal[2] | x 124-159 y 17-102 | 48, 0 |

There is no animation frame anywhere in GRAPHICS.DAT. A door is one 96 x 88 bitmap and every
state is a different rectangle cut out of it:

```c
P125_i_DoorState--;
if (Door->Vertical) {
        F102_xxxx_DUNGEONVIEW_DrawDoorBitmap(&DoorFrames->Vertical[P125_i_DoorState]);
} else {
        F102_xxxx_DUNGEONVIEW_DrawDoorBitmap(&DoorFrames->LeftHorizontal[P125_i_DoorState]);
        F102_xxxx_DUNGEONVIEW_DrawDoorBitmap(&DoorFrames->RightHorizontal[P125_i_DoorState]);
}
```

A vertical door takes the bottom 22, 44 or 66 rows of the bitmap and hangs them from the top
of the frame - a portcullis retracting into the ceiling. A horizontal door takes a strip from
each end and draws two, so a closing door meets in the middle. In the side lanes only one
leaf can be seen and the other three frames are left with `ByteWidth` 0, which `F102` uses as
its "draw nothing" flag.

Destruction is drawn by punching holes: `F109_xxxx_DUNGEONVIEW_DrawDoorOrnament` blits
graphic 301 (the destroyed mask, colours 9 and 10 only) into the door's scratch bitmap with
GOLD as the transparent colour, so its colour-10 pixels overwrite the door - and colour 10 is
in turn the transparent colour of the door blit itself.

## The census

| level | doors | set 0 | set 1 | set 2 | set 3 |
|---|---|---|---|---|---|
| 0 | 3 | 2 | 1 | | |
| 1 | 25 | 17 | 8 | | |
| 2 | 25 | 18 | 7 | | |
| 3 | 16 | 4 | 12 | | |
| 4 | 10 | 2 | 8 | | |
| 5 | 20 | 6 | 14 | | |
| 6 | 16 | | 5 | | 11 |
| 7 | 3 | 1 | 2 | | |
| 8 | 8 | 4 | 4 | | |
| 9 | 11 | 8 | 3 | | |
| 10 | 14 | 3 | 11 | | |
| 11 | 15 | 5 | 10 | | |
| 12 | 2 | | | | 2 |
| 13 | 2 | | | 2 | |
| **total** | **170** | **70** | **85** | **2** | **13** |

| | | | |
|---|---|---|---|
| 150 | vertical (portcullis) | 20 | horizontal (two leaves) |
| 72 | with a button | 98 | without |
| 10 | open at the start | 160 | closed |
| 84 | oriented north-south | 86 | east-west |

No door in the shipped dungeon is saved in a partial state, and none is saved destroyed.
Ornament ordinals run 0 to 4: 81 doors carry none, the other 89 carry one of four.

## Only twelve doors can be broken

```c
BOOLEAN F232_dzzz_GROUP_IsDoorDestroyedByAttack(MapX, MapY, Attack, MagicAttack, Ticks)
{
        Door = GetSquareFirstThingData(MapX, MapY);
        if ((MagicAttack && !Door->MagicDestructible) || (!MagicAttack && !Door->MeleeDestructible)) {
                return FALSE;
        }
        if (Attack >= G275_as_CurrentMapDoorInfo[Door->Type].Defense) {
                if (M36_DOOR_STATE(*Square) == C4_DOOR_STATE_CLOSED) {
                        ... C02_EVENT_DOOR_DESTRUCTION ...
                        return TRUE;
                }
        }
        return FALSE;
}
```

A half-open door cannot be destroyed at all - the state must be exactly `CLOSED`. And of the
170 doors only twelve carry either destructible flag. **Every one of the twelve carries
both**, and all twelve are vertical:

| level | position | set | defense | |
|---|---|---|---|---|
| 1 | (6,1) | 0 | 110 | with button |
| 1 | (11,0) | 1 | 42 | |
| 1 | (29,27) | 1 | 42 | |
| 3 | (0,4) | 1 | 42 | |
| 3 | (18,14) | 1 | 42 | |
| 3 | (21,25) | 1 | 42 | with button |
| 3 | (22,30) | 1 | 42 | |
| 3 | (23,3) | 0 | 110 | with button |
| 4 | (4,28) | 1 | 42 | |
| 4 | (7,28) | 1 | 42 | |
| 7 | (16,5) | 1 | 42 | |
| 10 | (8,12) | 1 | 42 | with button |

Nothing else in the dungeon can be broken open, whatever you hit it with.

## Closing on the party

`F241_xxxx_TIMELINE_ProcessEvent1_DoorAnimation`, the CLEAR branch, when the party is on the
square:

```c
M37_SET_DOOR_STATE(*Square, C0_DOOR_STATE_OPEN);
if (F324_aezz_CHAMPION_DamageAll_GetDamagedChampionCount(5, MASK0x0008_TORSO | ..., C2_ATTACK_SELF)) {
        F064_aadz_SOUND_RequestPlay(C18_SOUND_PARTY_DAMAGED, MapX, MapY, C01_MODE_PLAY_IF_PRIORITIZED);
}
Event->Map_Time++;
F238_pzzz_TIMELINE_AddEvent_GetEventIndex(Event);
```

The door springs **fully open** again, hits every champion for 4 or 5 (`F324` turns the 5
into 4 + `RANDOM(2)`), and reschedules itself for the next tick. Stand in a closing doorway
and it will keep hitting you indefinitely.

### A version difference in the wound slots

DM 1.0:

```c
MASK0x0008_TORSO | ((Door->Vertical) ? MASK0x0004_HEAD : MASK0x0001_READY_HAND | MASK0x0002_ACTION_HAND)
```

DM 1.1 and later, after the same expression was rewritten around a local variable:

```c
MASK0x0008_TORSO | A0602_ui_VerticalDoor ? MASK0x0004_HEAD : MASK0x0001_READY_HAND | MASK0x0002_ACTION_HAND
```

`|` binds tighter than `?:`, so the condition became `(MASK0x0008_TORSO | VerticalDoor)`,
which is never zero. From 1.1 onward a closing door always wounds the **head** and never the
torso or the hands, whatever kind of door it is. ReDMCSB carries no BUG number on this line;
it is visible only in the difference between the two `#ifdef` variants.

### On a creature

The door bounces instead of springing open: the group takes 5 damage, a danger reaction event
fires, the state moves one step back toward open and `C04_SOUND_WOODEN_THUD` plays. A
vertical door only catches a creature whose `M51_HEIGHT` is at least the current state, so
short creatures are simply closed over. Non-material creatures are ignored entirely - the
door shuts straight through a ghost.

## Passing through

`PROJEXPL.C` lets a projectile through when the door is destroyed, or its state is open or
one-fourth closed, or the set has `MASK0x0002_PROJECTILES_CAN_PASS_THROUGH` **and**:

- an explosion passes if its type >= `C0xFF83_THING_EXPLOSION_HARM_NON_MATERIAL`
- an object passes if `Attack > M03_RANDOM(128)` **and** it carries
  `MASK0x0100_POUCH_PASS_AND_THROUGH_DOORS` in its `AllowedSlots`

Only set 0 has the pass-through bit, so a grating is the only door you can shoot through -
and even then a thrown object has to be pouch-sized and win a roll against its own attack
value.

**CHANGE2_04_IMPROVEMENT**, from DM 1.1: keys (icons 176 to 191) can no longer pass through a
closed door. The comment says why - in earlier versions throwing a required key through a
locked door could make the game unfinishable.

### The Open Door spell only works on doors with a button

```c
if ((DoorState != C5_DOOR_STATE_DESTROYED) && (ProjectileAssociatedThing == C0xFF84_THING_EXPLOSION_OPEN_DOOR)) {
        if (Door->Button) {
                F268_fzzz_SENSOR_AddEvent(C10_EVENT_DOOR, TargetMapX, TargetMapY, 0, C02_EFFECT_TOGGLE, GameTime + 1);
        }
        break;
}
```

72 of the 170 doors have a button; the other 98 are immune to the spell.

### Creature sight

A door blocks a creature's view only when it is three-fourths or fully closed **and** its set
lacks `MASK0x0001_CREATURES_CAN_SEE_THROUGH` - which sets 0 and 3 both have. So a grating and
a magical door are transparent to monsters at any state.
