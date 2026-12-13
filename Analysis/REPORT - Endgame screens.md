# The endgame screens (DM v1.2 English)

`F444_AA29_STARTEND_Endgame` draws one of two completely different screens depending on
`G302_B_GameWon`, and **both of them end in an infinite loop**.

## If the party dies

```
SOUND_RequestPlay(C06_SOUND_SCREAM, partyX, partyY, C00_MODE_PLAY_IMMEDIATELY)
MAIN_Delay(240)
darken both palettes over 8 vertical blanks, or fade to blank
clear the screen; blit graphic 6 into G012; fade up with only colour 15 white
MAIN_Delay(300)
if (G524_B_RestartGameAllowed):
        draw the button; palette[1] = pink, palette[4] = white
        install G446_as_Graphic561_PrimaryMouseInput_RestartGame (command 215)
        wait 600 vertical blanks for a click
otherwise, or on timeout:  fade out, expand the credits, then for(;;);
```

`C006_GRAPHIC_THE_END` is 80 x 14 and goes into
`G012_s_Graphic562_Box_Endgame_TheEnd` at (120, 95) — dead centre horizontally.

The palette does the reveal here too: every entry is dark blue except 15, so THE END fades
up out of a flat blue field.

The RESTART button is not a bitmap. It is two nested `FillBox` calls —
`G013_..._Restart_Outer` at 103-217, 145-159 in `C01_COLOR_DARK_GRAY` with
`G014_..._Restart_Inner` at 105-215, 147-157 in black inside it — and the text at
(110, 154) in colour 4. Setting `palette[1]` to pink and `palette[4]` to white makes the
border and the caption appear together. The click region is a single box covering the whole
outer rectangle.

Twelve seconds at 50 Hz to decide, and then the credits come up and the program stops.
CSB 2.0 added a way back out of that (`CHANGE7_37_IMPROVEMENT`); Dungeon Master has none.

## If you win

```c
FillBitmap(screen, C12_COLOR_DARKEST_GRAY, 320 x 200);
for each champion, 48 pixels apart:
        blit graphic 208 into G015, transparency C10_COLOR_FLESH
        blit Champion->Portrait into G016, transparency C01_COLOR_DARK_GRAY
        name and title at y = index * 48 + 14, C09_COLOR_GOLD
        each base skill above level 1 at x 105, +8 each, C13_COLOR_LIGHTEST_GRAY
FadeToPalette(the saved top and bottom palette);
for(;;);                                      /*_Infinite loop_*/
```

`C208_GRAPHIC_WALL_ORNAMENT_43_CHAMPION_MIRROR` is 64 x 43 — the same champion mirror
ornament that hangs on the walls of the Hall of Champions, reused as a picture frame. Each
champion's own `Portrait` buffer is blitted inside it, and the boxes
`G015_..._Endgame_ChampionMirror` (11-74, 7-49) and `G016_..._Endgame_ChampionPortrait`
(27-58, 13-41) are stepped down by 48 after each one — the globals are modified in place,
so the routine can only ever be run once.

No credits, no restart button, no way out. **Winning Dungeon Master ends with the machine
sitting in a hard infinite loop** and the player reaching for the power switch.

The skill levels are read with `MASK0x4000_IGNORE_OBJECT_MODIFIERS |
MASK0x8000_IGNORE_TEMPORARY_EXPERIENCE`, so the Firestaff in someone's hand does not
inflate the final tally.

## Everything on both screens is in the scroll face

```c
for (c = out; *c = *s++; c++)
        if (*c >= 'A' && *c <= 'Z') *c -= 64;   /* Use the same font as the one used for scrolls */
```

`F443_xxxx_STARTEND_EndgamePrintString` is a two-line wrapper around
`TEXT_PrintToLogicalScreen` that does exactly what the scroll printer does — so the whole
victory roll is set in the ornate low-code alphabet of graphic 557 rather than the ASCII
one. (See `REPORT - Fonts and text rendering.md`.)

That has a side effect worth seeing. The fifteen skill-level names are:

```
NEOPHYTE  NOVICE  APPRENTICE  JOURNEYMAN  CRAFTSMAN  ARTISAN  ADEPT  EXPERT
"` MASTER"  "a MASTER"  "b MASTER"  "c MASTER"  "d MASTER"  "e MASTER"  ARCHMASTER
```

Levels 10 to 15 carry a leading character in the range **96 to 101**. `EndgamePrintString`
only touches `A`-`Z`, so those pass through untouched and land in the *symbol* region of
graphic 557 — where they are the six **power runes of the spell area**: LO, UM, ON, EE,
PAL and MON. The MASTER tiers are marked with spell runes. Level 16 is ARCHMASTER and
carries none.

The same names are printed in the inventory's eye panel by
`F351_xxxx_INVENTORY_DrawChampionSkillsAndStatistics`, which does not subtract 64 — so
there the words are in the ASCII face while the rune prefixes look identical, because they
were never letters to begin with.

## Outputs

- `endgame_screen.png` — both screens rebuilt from the real bitmaps, and the fifteen
  skill-level names in the scroll face (`render_endgame_screen.py`)
