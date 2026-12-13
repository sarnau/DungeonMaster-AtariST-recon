# Wall, floor and door sets (DM v1.2 English)

`MAP.D` selects a map's tile sets, LSB-first as always:
`FloorSet` bits 0-3, `WallSet` 4-7, `DoorSet0` 8-11, `DoorSet1` 12-15.

Reading all fourteen maps:

| level | D | FloorSet | WallSet | DoorSet0 | DoorSet1 | Difficulty |
|---|---|---:|---:|---:|---:|---:|
| 0-5, 7-11 | 0x1000 | 0 | 0 | 0 | 1 | 0-5 |
| 6, 12 | 0x1300 | 0 | 0 | **3** | 1 | 3, 6 |
| 13 | 0x1200 | 0 | 0 | **2** | 1 | 6 |

So Dungeon Master uses **one floor set and one wall set for the entire dungeon**, and
four door sets. The `MAP` fields are four bits wide — the engine can address 16 of each
— but the game ships exactly one wall set (13 graphics) and one floor set (2).

## Floor set — graphics 75-76

`F094_mzzz_DUNGEONVIEW_LoadFloorSet` loads the first graphic into `Bitmap_Floor` and the
second into `Bitmap_Ceiling`. So the two are not near/far views: g75 (224×70) is the
floor plane and g76 (224×29) the ceiling.

## Wall set — graphics 77-89

There is a one-slot offset that is easy to get wrong. `F095_izzz_DUNGEONVIEW_LoadWallSet`
starts filling `G088_apuc_Bitmap_WallSet` at
**`[C01_WALL_BITMAP_DOOR_FRAME_FRONT]` — slot 1, not slot 0** — so graphic `77 + i`
becomes wall bitmap slot `i + 1`:

| slot | graphic | size | name |
|---:|---:|---|---|
| 1 | 77 | 32×123 | DOOR_FRAME_FRONT |
| 2 | 78 | 32×94 | DOOR_FRAME_LEFT_D1C |
| 3 | 79 | 48×65 | DOOR_FRAME_LEFT_D2C |
| 4 | 80 | 32×44 | DOOR_FRAME_LEFT_D3C |
| 5 | 81 | 32×43 | DOOR_FRAME_LEFT_D3L |
| 6 | 82 | 128×4 | DOOR_FRAME_TOP_D1LCR |
| 7 | 83 | 96×3 | DOOR_FRAME_TOP_D2LCR |
| 8 | 84 | 32×136 | WALL_D0R |
| 9 | 85 | 32×136 | WALL_D0L |
| 10 | 86 | 256×111 | WALL_D1LCR |
| 11 | 87 | 144×71 | WALL_D2LCR |
| 12 | 88 | 128×51 | WALL_D3LCR |
| 13 | 89 | 16×49 | WALL_D3L2 |

The two remaining slots are **derived at load time by mirroring**, not stored:
slot 0 `DOOR_FRAME_RIGHT_D1C` is a horizontal flip of slot 2, and slot 14 `WALL_D3R2` is
a flip of slot 13. `G088_apuc_Bitmap_WallSet` is declared `[13 + 2]` for exactly this.

The offset is self-checking: with it, slots 6 and 7 are the two thin horizontal top
frames (128×4 and 96×3), slots 8 and 9 are a matching 32×136 pair as a left/right pair
must be, and slots 10-12 shrink monotonically with distance (256×111 → 144×71 → 128×51).
Without it, none of those line up.

## Door sets — graphics 108-119

Four sets of three. `F096` walks the three graphics of a set while stepping *backwards*
through `G080_aai_DoorNativeBitmapIndices`, starting at `C2_DOOR_BITMAP_FRONT_D3LCR`, so
within a set the order is **far to near**: D3 (48×41), D2 (64×61), D1 (96×88). The
`DrawDoor` calls confirm it — the D3 call passes `M75_BITMAP_BYTE_COUNT(48, 41)`.

| set | graphics | appearance | used as | doors |
|---:|---|---|---|---:|
| 0 | 108-110 | pale stone blocks | DoorSet0 on levels 0-5 and 7-11 | 70 |
| 1 | 111-113 | vertical wooden planks | DoorSet1 on **every** map | 85 |
| 2 | 114-116 | grey metal lattice | DoorSet0 on level 13 | 2 |
| 3 | 117-119 | black with yellow lightning | DoorSet0 on levels 6 and 12 | 13 |

A door's `Type` bit chooses between its map's `DoorSet0` and `DoorSet1`, which is why the
170 doors split 85/85 by `Type` but 70/85/2/13 by actual graphic set. The lightning-bolt
doors are exclusive to the laboratory level and the Lord Chaos arena; the metal lattice
appears only on the dragon level.

## Outputs

- `DM v1.2 English/wall_set.png`, `floor_set.png`, `door_sets.png`
