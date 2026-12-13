# Champion portraits and icons (DM v1.2 English)

## Portraits — graphic 26

Graphic 26 is a 256×87 sheet of **24 portraits, each 32×29**, addressed by
`M27_PORTRAIT_X(i) = (i & 7) << 5` and `M28_PORTRAIT_Y(i) = (i >> 3) * 29` — eight
across, three down. 8 × 3 = exactly the 24 Hall of Champions entries.

The same sheet serves both uses: `CHAMPION.C:149` blits a portrait into a champion's
record when recruited, and `DUNVIEW.C:877` blits it onto the mirror in the dungeon view.

### Matching portraits to champions

Nothing stores the pairing directly. The portrait index is the **`Data` field of the
`C127_SENSOR_WALL_CHAMPION_PORTRAIT` sensor** (`Type_Data >> 7`), and that sensor sits on
the *wall* square of the mirror, while the champion's Text thing sits on the *corridor*
square the party stands on to read it. So the join is geometric: step one square from
the wall in the direction of the sensor's `cell`, and read the Text thing there.

That resolves **24 of 24**, with portrait indices 0-23 each used exactly once — and it
also settles the coordinate convention: north is `y − 1`. The opposite convention
matches only 7 of 24.

| # | champion | mirror wall | face | # | champion | mirror wall | face |
|---:|---|---|---|---:|---|---|---|
| 0 | ELIJA | (8,7) | east | 12 | LINFLAS | (12,8) | south |
| 1 | HALK | (7,8) | south | 13 | AZIZI | (7,17) | north |
| 2 | SYRA | (9,10) | north | 14 | IAIDO | (10,3) | south |
| 3 | HISSSSA | (16,15) | north | 15 | GANDO | (11,11) | north |
| 4 | ZED | (10,6) | north | 16 | STAMM | (11,16) | north |
| 5 | CHANI | (14,2) | south | 17 | LEYLA | (13,11) | south |
| 6 | HAWK | (16,4) | west | 18 | TIGGY | (10,13) | west |
| 7 | BORIS | (14,7) | north | 19 | SONJA | (15,12) | west |
| 8 | MOPHUS | (14,14) | west | 20 | NABI | (17,10) | north |
| 9 | LEIF | (8,14) | south | 21 | GOTHMOG | (16,16) | south |
| 10 | WU TSE | (7,14) | north | 22 | WUUF | (11,13) | east |
| 11 | ALEX | (16,7) | south | 23 | DAROOU | (5,13) | east |

The artwork confirms the join independently — portrait 3 is a green lizard for
`HISSSSA, LIZAR OF MAKAN`, portrait 22 is a furry dog-like face for `WUUF, THE BIKA`,
and portrait 21 is a black hooded figure with red eyes for `GOTHMOG`, who has no title.

## Icons — graphic 28

Graphic 28 is an 80×14 strip holding **four 19-pixel-wide facing icons**, blitted from
`x = index * 19`. The index is not the champion's direction but the *relative* one:

```c
#define M26_CHAMPION_ICON_INDEX(value, direction) ((value + 4 - direction) & 0x0003)
```

`value` is the champion's own `Direction`, `direction` the party's — so index 0 means the
champion faces the same way as the party, and 1, 2, 3 are successive 90° clockwise
offsets. The four sprites are one arm-and-sword motif rotated through those four
positions, which is how the status area shows a champion who has been turned around.

## Outputs

- `DM v1.2 English/champion_portraits.png` — all 24, each labelled with its champion
- `DM v1.2 English/champion_icons.png` — the four facing icons
- `DM v1.2 English/champion_portraits.csv` — portrait index, mirror square and face,
  standing square, champion name/title/gender
- `champions.csv` now carries a `portrait` column
