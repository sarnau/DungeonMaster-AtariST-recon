# Sounds (DM v1.2 English)

Dungeon Master's sound effects live in `GRAPHICS.DAT` alongside the artwork, as
"graphics" **533-555**, and are LZW-compressed like everything else.

## The sound table

`G060_as_Graphic562_Sounds[22]` is at **offset 58 of graphic 562** — the unique position
where all 22 entries carry a graphic index in the sound range and a valid timer period.

```c
typedef struct {
    int  GraphicIndex;
    unsigned char aUnreferenced, Period, Priority, bUnreferenced;
    unsigned char LoudDistance, SoftDistance;
} SOUND;                                            /* 8 bytes */
```

## Format: 4-bit PCM at 5486 Hz on the PSG

Playback is `F060_AA29_SOUND_Play` driving **MFP Timer A** at prescale ÷4 with the
sound's `Period` in the data register. The MFP input clock is 2457600 Hz, so the sample
rate is `2457600 / (4 × Period)`. **Every one of the 22 sounds uses Period 112**, giving
2457600 / 448 = **5486 Hz** exactly, as the source comment states.

The interrupt handler shows the sample format directly:

- **two 4-bit samples per byte**, high nibble first — the handler shifts the sample
  *address* right by one bit and branches on the carry to pick the nibble
- each nibble indexes an amplitude table and is written to the **YM2149 PSG channel A, B
  and C amplitude registers** (`move.l -64(A0,D7.w),(A1)` and ±0, +64)
- **nibble 0 is an escape introducing a run length**, not a one-sample hold. `T061_006`
  reads further nibbles three bits at a time while bit 3 is set, assembling a value `v`,
  then sets `SoundSampleRepeatCount = v + 2`; the previous amplitude is held for
  **v + 3 ticks** in total. The source comment says so outright: *"the sound sample is
  played RepeatCount + 3 times total"*.

### Correction: the stream is compressed, and the first pass missed it

An earlier version of this report treated nibble 0 as a single-sample hold and derived
each sound's length from `2 × bytes`. That is the **stored nibble count**, not the
playback length. The real length is the 16-bit word at the start of the sound data, which
counts *interrupt ticks*, and it is larger than the nibble count in every one of the 21
sounds — from **1.07×** (COMBAT) to **2.19×** (SPELL).

Expanding the runs reproduces the header count **exactly in 18 of the 21 sounds** and
lands one tick short in the other three (534, 544, 546), where the data ends on a half
byte. `sounds.csv` and the exported WAVs have been regenerated with the runs expanded;
the durations below are the corrected ones.

The Atari ST has no DMA sound hardware; this is 4-bit digitised audio pushed through the
3-channel square-wave chip 5486 times a second by a timer interrupt.

## The 22 sounds

| # | name | graphic | stored bytes | nibbles | playback ticks | seconds | priority |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | METALLIC THUD | 533 | 174 | 348 | 425 | 0.077 | 11 |
| 1 | SWITCH | 534 | 37 | 74 | 100 | 0.018 | 15 |
| 2 | DOOR RATTLE | 535 | 852 | 1704 | 2155 | 0.393 | 72 |
| 3 | creature attack: Pain Rat / Hellhound, Red Dragon | 550 | 1329 | 2658 | 3894 | 0.71 | 60 |
| 4 | WOODEN THUD | 536 | 248 | 496 | 930 | 0.17 | 10 |
| 5 | STRONG EXPLOSION | 537 | 1537 | 3074 | 3967 | 0.723 | 99 |
| 6 | SCREAM | 539 | 2715 | 5430 | 7699 | 1.403 | 110 |
| 7 | creature attack: Ghost / Rive, Mummy | 551 | 1345 | 2690 | 3215 | 0.586 | 55 |
| 8 | SWALLOW | 540 | 376 | 752 | 1607 | 0.293 | 2 |
| 9 | CHAMPION 0 DAMAGED | 541 | 399 | 798 | 1303 | 0.238 | 80 |
| 10 | CHAMPION 1 DAMAGED | 542 | 498 | 996 | 1375 | 0.251 | 82 |
| 11 | CHAMPION 2 DAMAGED | 543 | 480 | 960 | 1263 | 0.23 | 84 |
| 12 | CHAMPION 3 DAMAGED | 544 | 406 | 812 | 1019 | 0.186 | 86 |
| 13 | SPELL | 545 | 710 | 1420 | 3103 | 0.566 | 95 |
| 14 | creature attack: Screamer, Oitu | 552 | 789 | 1578 | 1891 | 0.345 | 57 |
| 15 | creature attack: Giant Scorpion / Scorpion | 553 | 1797 | 3594 | 4687 | 0.854 | 52 |
| 16 | COMBAT | 546 | 450 | 900 | 962 | 0.175 | 40 |
| 17 | BUZZ | 547 | 632 | 1264 | 1503 | 0.274 | 70 |
| 18 | PARTY DAMAGED | 549 | 1230 | 2460 | 4008 | 0.731 | 75 |
| 19 | creature attack: Magenta Worm / Worm | 554 | 987 | 1974 | 4079 | 0.744 | 50 |
| 20 | WEAK EXPLOSION | 537 | 1537 | 3074 | 3967 | 0.723 | 98 |
| 21 | creature attack: Giggler | 555 | 752 | 1504 | 2175 | 0.396 | 96 |

The longest is the SCREAM at just under a second; the shortest is the SWITCH click at
14 ms — 39 bytes of data. Sounds 5 and 20 are the **same sample** (graphic 537) played
at different priority and distance, which is the whole difference between a "strong" and
a "weak" explosion.

Priority resolves collisions: when two sounds want to play, the louder wins, and on a tie
the higher `Priority` wins. `LoudDistance` and `SoftDistance` are the square distances
within which a sound plays loud, or soft, or not at all.

## Naming the six unlabelled sounds

`DEFS.H` names only 16 of the 22. The other six are identified by two pieces of source
evidence that agree:

1. `DUNVIEW.C` skips loading the last six sounds when memory is short, with the comment
   *"Do not load the last 6 sounds (creature attack sounds)"* — and
   `C549_GRAPHIC_FIRST_CREATURE_ATTACK_SOUND` puts them at graphics **550-555**.
2. `CREATURE_INFO.AttackSoundOrdinal - 1` indexes
   `G244_auc_Graphic559_CreatureAttackSounds`, which I found at **offset 668 of graphic
   559**, immediately before `CREATURE_INFO` at 676:

```
[3, 7, 14, 15, 19, 21, 4, 16]
 └── ordinals 1-6: the six creature sounds ──┘  └ 7: WOODEN THUD, 8: COMBAT
```

That explains the `<= 6` test in the preload: ordinals 7 and 8 point at sounds that are
always resident, so only ordinals 1-6 need the extra graphics.

Reading `AttackSoundOrdinal` for all 27 creatures then gives:

| sound | creatures |
|---|---|
| 3 (g550) | Pain Rat / Hellhound, Red Dragon |
| 7 (g551) | Ghost / Rive, Mummy |
| 14 (g552) | Screamer, Oitu |
| 15 (g553) | Giant Scorpion |
| 19 (g554) | Magenta Worm |
| 21 (g555) | Giggler |
| 4 WOODEN THUD | Stone Golem, Trolin / Ant Man |
| 16 COMBAT | Skeleton, Animated Armour / Deth Knight |

**Thirteen of the 27 creature types are silent when attacking** — including Lord Chaos,
the Demon, Vexirk, Zytaz, Couatl, the Giant Wasp and the Water Elemental.

`CREATURE_INFO[27]` itself is at **offset 676 of graphic 559**, 26 bytes per entry,
located by requiring `CreatureAspectIndex == creature index` for all 27 — a unique match.

## Outputs

- `DM v1.2 English/sounds.png` — waveform of every sound with its parameters
- `DM v1.2 English/sounds.csv` — the decoded table plus creature attribution
- `DM v1.2 English/sounds/*.wav` — all 22 as 8-bit mono WAV at 5486 Hz

The WAV export maps each 4-bit sample through the YM2149's normalised volume curve,
which is what the PSG does with the value in hardware. It does not model the game's
loud/soft channel scaling or the three-channel summing, so the files are approximate in
level. Timing is now correct: the run-length escapes are expanded, so each file is the
full playback length rather than the stored nibble count.
