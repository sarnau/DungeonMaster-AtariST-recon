# Teleporters

A teleporter is a square type (`C05_ELEMENT_TELEPORTER`) with two flag bits and a
six-byte `TELEPORTER` thing. There are 179 of them in the dungeon and exactly 179
teleporter things - never a square without one, never a spare.

## The thing

```c
typedef struct {
        THING Next;
        struct {
                unsigned int TargetMapX       :5;
                unsigned int TargetMapY       :5;
                unsigned int Rotation         :2;
                unsigned int AbsoluteRotation :1;
                unsigned int Scope            :2;
                unsigned int Audible          :1;
        } A;
        struct {
                unsigned int Unreferenced     :8;
                unsigned int TargetMapIndex   :8;
        } B;
} TELEPORTER;
```

The whole destination - map, x, y and facing - fits in four bytes. Scope is
0 objects, 1 groups, 2 objects and party, 3 all three, tested through two masks:

```c
#define MASK0x0001_SCOPE_CREATURES        0x0001
#define MASK0x0002_SCOPE_OBJECTS_OR_PARTY 0x0002
```

Two bits live in the square byte itself:

```c
#define MASK0x0004_TELEPORTER_VISIBLE 0x0004
#define MASK0x0008_TELEPORTER_OPEN    0x0008
```

## Drawing the field

The shimmer is not an animation in any conventional sense. It is one 32x32 bitmap
(graphic 73), a mask, and two random numbers redrawn every frame.

`F113_xxxx_DUNGEONVIEW_DrawField` picks a `FIELD_ASPECT` out of a twelve-entry table
and hands it to `F133_xxxx_VIDEO_BlitBoxFilledWithMaskedBitmap`:

```c
F133_xxxx_VIDEO_BlitBoxFilledWithMaskedBitmap(bitmap, viewport, mask, temporary, box,
        M05_RANDOM(2) + FieldAspect->BaseStartUnitIndex,   /* LastUnitIndex  */
        M03_RANDOM(32),                                    /* FirstUnitIndex */
        C112_BYTE_WIDTH_VIEWPORT, FieldAspect->TransparentColor, FieldAspect->X, 0);
```

`F133` walks the destination box one **unit** at a time - a unit is 16 pixels wide,
one row deep, 8 bytes in the ST's four-plane format - and takes each unit from the
32x32 field bitmap in sequence. When the source unit index reaches `LastUnitIndex`
it resets to 0 and starts again from the top of the bitmap. The field bitmap is
64 units, so:

- `FirstUnitIndex` is a fresh random 0..31 on every draw - the texture is re-phased
- `LastUnitIndex` is `base` or `base+1` - the wrap point moves too

That is the entire animation. No frame counter, no timer, no second bitmap.

Where the mask bit is set the field pixel survives; where it is clear the pixel is
forced to the transparent colour, which the final `F132_xzzz_VIDEO_Blit` then skips.
The four masks are the perspective trapezoids of the side walls:

| graphic | size | used by |
|---|---|---|
| 69 | 96 x 51 | D3L, D3R |
| 70 | 80 x 71 | D2L, D2R |
| 71 | 64 x 111 | D1L, D1R |
| 72 | 32 x 136 | D0L, D0R |

Each left-hand view reuses the right-hand mask with bit 7 of `Mask` set, which makes
`F130_xxxx_VIDEO_FlipHorizontal` mirror it into the temporary buffer first.

### G188_as_Graphic558_FieldAspects[12]

Graphic 558, offset 3236. Twelve entries of eight bytes.

| view | base | transp | mask | byteW | height | X | wall box |
|---|---|---|---|---|---|---|---|
| D3C | 63 | 10 (no mask) | none | 0 | 0 | 0 | x 74-149 y 25-75 |
| D3L | 63 | 10 | 69 flipped | 48 | 51 | 11 | x 0-83 y 25-75 |
| D3R | 63 | 10 | 69 | 48 | 51 | 0 | x 139-223 y 25-75 |
| D2C | 60 | 10 (no mask) | none | 0 | 0 | 0 | x 60-163 y 20-90 |
| D2L | 63 | 10 | 70 flipped | 40 | 71 | 5 | x 0-74 y 20-90 |
| D2R | 63 | 10 | 70 | 40 | 71 | 0 | x 149-223 y 20-90 |
| D1C | 61 | 10 (no mask) | none | 0 | 0 | 0 | x 32-191 y 9-119 |
| D1L | 63 | 10 | 71 flipped | 32 | 111 | 0 | x 0-63 y 9-119 |
| D1R | 63 | 10 | 71 | 32 | 111 | 0 | x 160-223 y 9-119 |
| D0C | 59 | 10 (no mask) | none | 0 | 0 | 0 | x 0-223 y 0-135 |
| D0L | 63 | 10 | 72 flipped | 16 | 136 | 0 | x 0-31 y 0-135 |
| D0R | 63 | 10 | 72 | 16 | 136 | 0 | x 192-223 y 0-135 |

The four centre views carry no mask at all. Their box is the whole square and the
field simply fills it, with colour 10 (FLESH) inside the bitmap doing the cutting out.
Bit 7 of `TransparentColor` is the "do not use a mask" flag; `F133` strips it before
passing the colour on to the blit. D0C's box is the entire 224x136 viewport - stand
on an open, visible teleporter and the whole world shimmers.

The **Fluxcage** spell reuses this table verbatim: it copies an aspect, increments
`NativeBitmapRelativeIndex` by one so graphic 74 is drawn instead of 73, and calls the
same `F113`. Graphic 73 is cyan/blue on transparent, graphic 74 light green/yellow.

### Three small defects

- **BUG0_22** (`F249_xxxx_TIMELINE_MoveTeleporterOrPitSquareThings`) - opening a
  teleporter that targets its own square while two or more things stand on it puts the
  engine into an infinite loop. The same happens on a pit with two levitating things.
  The dungeon contains exactly one closed self-targeting teleporter: level 0, (9,1).
- **BUG0_01** - `F113` is called with three arguments instead of two at four of its
  twelve call sites (D2C, D1L, D1R, D1C). Harmless; the extra argument is ignored.
- **BUG0_00** - `FIELD_ASPECT.Useless` is read from graphic 558 and never used. All
  twelve entries hold 0x40.

### Visible does not mean open

```c
/* DUNGEON.C:1161 */
P317_pi_SquareAspect[C2_TELEPORTER_VISIBLE] =
        M07_GET(Square, MASK0x0008_TELEPORTER_OPEN) &&
        M07_GET(Square, MASK0x0004_TELEPORTER_VISIBLE);
```

A closed teleporter never shimmers whatever its visible bit says, and it never
teleports either - `F267` breaks out of the move chain the moment it finds the OPEN
bit clear.

## Going through one

`F267_dzzz_MOVE_GetMoveResult_COPYPROTECTIONCE` resolves a whole chain of
destinations inside a single move:

```c
L0728_i_ChainedMoveCount = 1000; /* No more than 1000 chained moves at once
                                    (in a chain of teleporters and pits for example) */
while (--L0728_i_ChainedMoveCount) {
        ...
}
```

Each turn of the loop looks at the destination square. If it is a teleporter, the OPEN
bit is set, and the scope admits whatever is moving, the destination becomes the
teleporter's target and the loop goes round again. That is how a teleporter feeding a
pit feeding a teleporter resolves in one step, and why the cap exists. The loop also
stops immediately when the teleporter's target is its own square.

Rotation is applied on the way through, and what it turns depends on what is
travelling:

| moving | rotated by |
|---|---|
| the party | `F284_czzz_CHAMPION_SetPartyDirection` - absolute sets the facing, relative adds to it |
| an object | its cell within the square (relative only) |
| a projectile | `F263` rotates both the flight direction and the cell |
| a group | `F262` rotates every creature's direction and cell, one at a time |

If `Audible` is set the party hears `C17_SOUND_BUZZ`, played immediately for the party
and only if prioritised for a creature.

One creature behaviour reads a teleporter before using it (`GROUP1.C:1067`): a creature
with `M59_WARINESS >= 10` will not step onto an open teleporter whose target map does
not accept its own type.

## The census

| level | squares | open | open + visible |
|---|---|---|---|
| 0 | 2 | 0 | 0 |
| 1 | 7 | 7 | 4 |
| 2 | 20 | 11 | 4 |
| 3 | 12 | 4 | 3 |
| 4 | 35 | 35 | 24 |
| 5 | 20 | 7 | 3 |
| 6 | 3 | 3 | 1 |
| 7 | 14 | 14 | 13 |
| 8 | 6 | 5 | 1 |
| 9 | 33 | 19 | 2 |
| 10 | 17 | 1 | 0 |
| 11 | 3 | 3 | 0 |
| 12 | 6 | 6 | 2 |
| 13 | 1 | 0 | 0 |
| **total** | **179** | **115** | **57** |

Only 57 teleporters shimmer. **58 of the open ones are completely invisible.**

| scope | count |
|---|---|
| objects + groups + party | 140 |
| groups only | 30 |
| objects only | 7 |
| objects + party | 2 |

| rotation | count |
|---|---|
| none | 148 |
| quarter turn right | 9 |
| half turn | 3 |
| quarter turn left | 19 |

13 use absolute rather than relative rotation; 79 are audible.

### 30 creature fences

Thirty teleporters have scope "groups only", and 29 of the 30 are invisible. Twenty-eight
of them target a square exactly one step away. These are not transport at all - they are
a wall that only monsters can see, shoving a creature straight back the instant it steps
across a line the party walks over freely.

### 22 spinners

Twenty-two teleporters name their own square as their target. `F267` applies the rotation
and then breaks out of the chain, so nothing moves and everything turns. Level 7 has 13 of
them, all visible, 11 of those turning a quarter to the left.

### 16 cross-level teleporters - and every one goes up

| from | to | scope |
|---|---|---|
| level 2 (2,11) | level 1 (7,7) | all, audible |
| level 2 (8,19) | level 1 (12,16) | objects |
| level 2 (8,20) | level 1 (13,16) | all, audible |
| level 2 (19,8) | level 1 (24,4) | all, audible |
| level 3 (11,26) | level 2 (7,15) | objects |
| level 3 (12,26) | level 2 (7,16) | all, audible |
| level 3 (21,16) | level 2 (16,6) | all, audible |
| level 3 (25,24) | level 2 (20,14) | all, audible |
| level 4 (2,3) | level 3 (7,3) | all, audible |
| level 5 (15,5) | level 4 (15,10) | all, audible |
| level 6 (15,26) | level 5 (15,25) | all, audible |
| level 8 (23,21) | level 7 (15,18) | all, audible |
| level 9 (20,14) | level 7 (8,3) | all, audible |
| level 12 (1,11) | level 11 (12,27) | all, audible |
| level 12 (9,2) | level 11 (18,12) | all, audible |
| level 13 (23,1) **closed** | level 12 (5,9) | all |

Nine of the fourteen levels have a teleporter out of them, and all nine point at a lower
level number - one step nearer the surface in every case but level 9, which skips back two
to level 7. **Not a single teleporter in Dungeon Master carries you deeper.** Every metre of
descent is walked: down the stairs, or down a pit. The teleporters are the way back.
