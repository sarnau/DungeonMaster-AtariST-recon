# The champion mirrors (DM v1.2 English)

Twenty-four wall ornaments in the Hall of Champions, each of which recruits a champion
when clicked and shows their face when you stand in front of it.

## What a mirror actually is

Two things, on **two different squares**:

| square | thing |
|---|---|
| the wall square | `SENSOR`, type **127** `C127_SENSOR_WALL_CHAMPION_PORTRAIT`, `Data` = the portrait index, ornament ordinal 10 |
| the square beside it | `TEXT`, the champion record in the 5-bit codec |

Map 0's wall-ornament list is `4, 33, 34, 6, 2, 59, 38, 46, 36, 43` — ten entries — and
every portrait sensor uses ordinal 10, the last of them: **wall ornament 43**. Its bitmaps
are `C121_GRAPHIC_FIRST_WALL_ORNAMENT + 43 * 2` = 207 and 208, two graphics per ornament:
**208 is 64 x 43, the face-on mirror**, and 207 is 16 x 35, the same ornament seen edge-on
from D1L or D1R.

Because the sensor and the champion sit on different squares, reading the Hall out of the
data means pairing each type-127 sensor with the `TEXT` thing on the adjacent square. That
is how the portrait-index-to-champion table in
`REPORT - Champion status boxes.md` was built.

## The portrait is only drawn straight ahead

`F172_..._DUNGEON_SetSquareAspect` stores the portrait index in a global while it walks a
wall square's things:

```c
if (M39_TYPE(sensor) == C127_SENSOR_WALL_CHAMPION_PORTRAIT)
        G289_i_DungeonView_ChampionPortraitOrdinal = M00_INDEX_TO_ORDINAL(M40_DATA(sensor));
```

and `F107_..._DUNGEONVIEW_IsDrawnWallOrnamentAnAlcove` draws it:

```c
if (viewWallIndex == C12_VIEW_WALL_D1C_FRONT && G289_i_DungeonView_ChampionPortraitOrdinal--)
        Blit(C026_GRAPHIC_CHAMPION_PORTRAITS, viewport, &G109_s_Graphic558_Box_ChampionPortraitOnWall,
             (ordinal & 0x0007) << 5, (ordinal >> 3) * 29,
             C128_BYTE_WIDTH, C112_BYTE_WIDTH_VIEWPORT, C01_COLOR_DARK_GRAY);
```

`G109` is **96-127, 35-63** — 32 x 29, horizontally centred on the 224-wide viewport. The
addressing `(i & 7) << 5, (i >> 3) * 29` is the same one the status box and the endgame use;
three places in the engine, one formula, one 256 x 87 sheet.

The condition is `viewWallIndex == C12_VIEW_WALL_D1C_FRONT`, so the face only appears on
the wall directly ahead at distance one. From any other angle the mirror is just an
ornament.

Compositing graphic 208 centred on the viewport and the portrait into `G109` puts the face
exactly inside the frame's opening, which is a good check that the geometry is right — the
box is the engine's, the ornament is the engine's, and they line up without any fudging.

### Where G109 came from

Graphic 558 is another globals blob laid out in reverse declaration order, and
`G105_s_Graphic558_Box_ExplosionPattern_D0C` is the first thing declared in it — so it sits
at the very end, `len - 4`. Reading backwards from there:

| global | offset | value |
|---|---|---|
| `G105_..._Box_ExplosionPattern_D0C` | 4716 | 0-223, 0-135 — the whole viewport |
| `G106_..._Box_ThievesEye_ViewportVisibleArea` | 4712 | 64-159, 19-113 |
| `G107_..._Box_ThievesEye_VisibleArea` | 4708 | 0-95, 0-94 |
| `G108_..._Box_ThievesEye_HoleInDoorFrame` | 4704 | 0-31, 19-113 |
| `G109_..._Box_ChampionPortraitOnWall` | 4700 | **96-127, 35-63** |

The explosion box being exactly the viewport and the portrait box being exactly 32 x 29
confirm the reading. That is the fifth graphic — after 562, 560, 561 and 559 — where the
reverse-declaration rule holds.

## Clicking one

`F275_aszz_SENSOR_IsTriggeredByClickOnWall` dispatches on the sensor type:

```c
case C127_SENSOR_WALL_CHAMPION_PORTRAIT:
        F280_agzz_CHAMPION_AddCandidateChampionToParty(sensorData);
```

`F280` refuses if the leader's hand is not empty or the party already has four members,
then blits the 32 x 29 out of graphic 26 into that champion's own `Portrait` buffer,
decodes the neighbouring `TEXT` thing for name, title, statistics and sixteen hidden
skills, sets food and water to `1500 + random(256)`, and places them in the first free view
cell.

One special case sits at the top of the wall-sensor loop:

```c
if ((G411_i_LeaderIndex == CM1_CHAMPION_NONE) && (sensorType != C127_SENSOR_WALL_CHAMPION_PORTRAIT))
```

A wall sensor normally needs a leader to click it. The champion portrait is the **only**
exemption — it has to work when the party is empty, which is the state you are in when you
recruit the first champion.

## Two bugs the source annotates

**BUG0_05** — the portrait sensor is visible on *every* side of its wall square. If another
sensor puts a wall ornament on one of the other sides, the portrait is drawn over that
ornament.

**BUG0_75** — `G289_i_DungeonView_ChampionPortraitOrdinal` is only reset to 0 when at least
one square in the view is a wall. Stand in front of a mirror, then get into a view with no
wall square where the square ahead is a fake wall with a random ornament, and the portrait
is drawn again. The test that draws it *post-decrements* the ordinal, so each redraw shows
a different champion, counting down out of the sheet until the game crashes.

## Reuse

Graphic 208 turns up once more, far from the dungeon: `F444_AA29_STARTEND_Endgame` loads
`C208_GRAPHIC_WALL_ORNAMENT_43_CHAMPION_MIRROR` and uses it as the picture frame around
each champion on the victory screen. The mirror that recruited them frames them at the end.

## Outputs

- `champion_mirrors.png` — both ornament bitmaps, the portrait composited into `G109`, and
  the Hall of Champions with all 24 mirrors and their portrait indices
  (`render_mirrors.py`)
