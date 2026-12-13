# The message area (DM v1.2 English)

Four rows of fifty-three characters across the bottom of the screen, wrapped a word at a
time, expiring on a timer, and scrolled one pixel line per frame by the vertical-blank
interrupt.

## Geometry

| | |
|---|---|
| whole area | 0-319, 169-199 (`F043_aahz_TEXT_MESSAGEAREA_ClearAllRows`) |
| one row's clear box | 0-319, `172 + row*7` … +6 |
| text position | `x = column * 6`, `y = row * 7 + 177` |
| columns | 0 to 52 — 53 × 6 = 318 of the 320 pixels |

Remember `TEXT_Print`'s `subq.w #4,D0`: a row printed at `y = row*7 + 177` actually
occupies scanlines `173 + row*7` to `178 + row*7`, which is why the clear box starts one
line higher at 172.

## Rows expire individually

`G360_al_MessageAreaRowExpirationTime[4]` holds a game time per row, or **-1** for a row
that has never been used. Every call to `F046_xxxx_TEXT_MESSAGEAREA_PrintString` stamps

```c
G360_al_MessageAreaRowExpirationTime[cursorRow] = G313_ul_GameTime + 70;
```

so a row lives 70 ticks from the last thing written **to it**, not from when it was
created — a long message that wraps keeps refreshing its own earlier rows as it goes.
`F044_xxxx_TEXT_MESSAGEAREA_ClearExpiredRows` walks all four, black-fills the ones whose
time has passed, and resets them to -1.

## Word wrap, with a hanging indent

`F047_xzzz_TEXT_MESSAGEAREA_PrintMessage` is a small tokeniser:

```
'\n'   column = 0, new row — unless the cursor is already at 0,0
' '    print one space, unless the cursor is already at column 53
else   gather characters up to the next space or newline, then
         if column + length > 53:  column = 2;  new row
         print the word
```

Wrapping is per word, and the continuation row starts at **column 2**, not 0. Every
wrapped message in the game is hanging-indented by twelve pixels, and that `2` is the only
place the constant appears.

The space is the nicest detail in the function:

```c
int L0032_i_SpaceString = 0x2000;
...
F046_xxxx_TEXT_MESSAGEAREA_PrintString(colour, &L0032_i_SpaceString);
```

It is not a string constant. On a big-endian 68000 the int `0x2000` is stored high byte
first, so its address reads as `0x20, 0x00` — a space and a terminator. Two bytes of stack
instead of an entry in the data segment.

## Scrolling is seven frames of vertical blank

When `F045_xxxx_TEXT_MESSAGEAREA_CreateNewRow` is called with the cursor already on row 3,
it clears `G356_puc_Bitmap_MessageAreaNewRow` (a full-width 320 × 7 buffer, 160 × 7 bytes),
shifts the four expiration times down, and sets `G354_i_MessageAreaScrollingLineCount = 0`.
From then on the vertical-blank handler does the work, once per frame:

```
copy (27 - count) lines from screen line 173 to line 172     the area moves up one pixel
count++                                                      at 7, set it back to -1
copy count lines of the new row to screen line 200 - count   it slides in from the bottom
```

Both copies shrink and grow together, so the total work per frame stays constant at 27
lines — split between the old area moving up and the incoming row appearing. Seven frames
is about a seventh of a second at 50 Hz. The literal `27520` in the source is `172 * 160`,
the first byte of screen line 172, written out longhand.

While a scroll is running, `F046_..._PrintString` writes into the **new-row buffer** at
y = 5 instead of the screen, so text that arrives mid-scroll lands in the row that is still
sliding in and is already there when it arrives.

Everything else simply waits:

```c
while ((G354_i_MessageAreaScrollingLineCount >= 0) || G355_B_ScrollMessageArea);
```

`ClearAllRows`, `ClearExpiredRows` and `CreateNewRow` all open with that spin — the main
loop blocks for up to seven frames rather than draw into an area the interrupt is moving.
The mouse pointer gets the same treatment from the other side: while a scroll is in
progress the vertical-blank handler removes the pointer whenever its y is 151 or more, so
the block copy cannot smear it.

## Three colours

| colour | used for | where |
|---|---|---|
| `C15_COLOR_WHITE` | dungeon text | `SENSOR.C`, `TIMELINE.C`, `STARTND2.C` |
| `C04_COLOR_CYAN` | actions, spells, spell failures, the coin toss | `MENUS.C` |
| `G046_auc_Graphic562_ChampionColor[i]` | anything that happened to a champion | `CHAMPION.C` |

The third one is the same `{7, 11, 8, 14}` — green, yellow, red, blue — that colours the
status-box bar graphs, so "HALK JUST GAINED A FIGHTER LEVEL!" and
"ELIJA RESURRECTED." arrive in the champion's own colour without any extra table.

`F381_xxxx_MENUS_PrintMessageAfterReplacements` prepends a newline and expands `@p` into
the acting champion's name plus a space. It is the only replacement that exists — the
branch for any other letter after `@` is empty and would reuse whatever the previous
replacement string was, but no message in the game contains one.

Two annotated curiosities in this corner of the source:
`F048/F049/F050` (`PrintCharacter`, `PrintInteger`, `PrintSpace`) are all marked
`BUG0_00 Useless code` — three unreferenced helpers — and `BUG0_01` notes that the French
and English builds inline a string literal where they meant to use the variable, with no
consequence because the two strings are identical.

## Outputs

- `message_area.png` — the four rows, the wrap run for real, and the seven-frame scroll
  (`render_message_area.py`)
