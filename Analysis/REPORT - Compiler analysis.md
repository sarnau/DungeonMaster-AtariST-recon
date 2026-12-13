# Dungeon Master (Atari ST) — which compiler built it?

Analysis of the code recovered from `Dungeon Master for Atari ST v1.2 (English).stx`, cross-checked
against the other five releases in the collection.

**Answer: Megamax C** — the Atari ST port of Megamax Inc.'s Macintosh C compiler. Identified from the
code model, which is unmistakable; see the calibration note in §7 before quoting the product name.

---

## 1. What actually had to be unpacked first

The game binary is not on the disk in runnable form. The chain is:

```
boot sector ("Loader", checksum 0x1234)
  -> SWOOSH.IMG   3,016 B   hand-written 68000 assembly (FTL logo + Dosound)
  -> START.PRG      770 B   compiled C loader; contains a depacker
       -> START.PAK  95,148 B  packed main program
            -> DM.PRG  141,958 B  the game  (text 140,298 / data 1,340 / bss 22,606)
```

`START.PAK` is compressed. The depacker sits in `START.PRG` at text offset `0x260`; I reimplemented it
(`unpack_start_pak.py`) and it reproduces a structurally valid GEMDOS executable:

* 0x00 — u32 output length in 16-bit words (70,965 → 141,930 bytes)
* 0x04 — the 28-byte GEMDOS PRG header of the packed program
* 0x20 — 3,840-byte dictionary (1,920 big-endian words)
* 0xF20 — nibble-coded stream: 2 nibbles → dictionary index 0–127, 3 nibbles → index 128–1919
  (value − 1920), `0xF` + 4 nibbles → 16-bit literal.

Verification that the depack is exact: `text + data = 141,638`, leaving 292 bytes, and those 292 bytes
parse as a well-formed GEMDOS relocation table that terminates cleanly at byte 263 with the remaining
28 bytes zero padding. The decoder over-runs the stream by 14 bytes at the very end, and those reads land
entirely in that zero padding — so nothing real is missing.

## 2. The decisive evidence: a jump table

The whole 140,298-byte text segment contains **exactly 260 relocations**, and every one of them is
6 bytes after the last:

```
    0: 4ef9 0000 0618    jmp 0x618
    6: 4ef9 0000 09bc    jmp 0x9bc
    c: 4ef9 0000 1ee8    jmp 0x1ee8
   ...                            (260 entries, 1,560 bytes)
```

That is a **jump table**, and it is the *only* relocated thing in the entire program. 140 KB of code with
zero absolute references otherwise. Confirmed by opcode census of the text segment:

| Instruction | Count | Meaning |
|---|---:|---|
| `jsr d16(a5)` | 1,818 | call **through the jump table** |
| `jsr pc@(d16)` | 1,142 | PC-relative call (same module) |
| `jsr abs.l` | **0** | — |
| `link a6` / `unlk a6` | 465 / 469 | stack frames — ~465 functions |
| `trap #1/#13/#14` | 4 / 1 / 4 | GEMDOS/BIOS/XBIOS — the game drives hardware directly |

244 of the 260 slots are actually called, and the targets are spread across the whole text
(`0x618`–`0x2225a` of `0x2240a`). So the table is not an overlay loader: it is how the program calls
between separately compiled modules, because a PC-relative `jsr` only reaches ±32 KB.

## 3. Two base registers, set up by the runtime

From the startup code at text `0x618` (GEMDOS basepage in `a5`):

```
64a: moveal %a5@(24),%a0     ; p_bbase
650: addal  %d6,%a1          ; + p_blen         -> move the DATA segment up, above the BSS
660: moveal %a5@(16),%a0     ; p_dbase
666: moveal %a0,%a4
668: addal  %d6,%a4          ; a4 = dbase + blen  -> the BSS/DATA boundary
672: movel  %a5,%a4@(-4)     ; basepage saved at -4(a4)
676: moveal %a5@(8),%a5      ; a5 = p_tbase = start of the jump table
67a: jsr    %a5@(432)        ; runtime init, itself via the jump table
67e: jmp    %pc@(0x8d2)      ; main
```

So the runtime deliberately rearranges memory to `text | BSS | DATA` and parks **A4 exactly on the
BSS/DATA boundary**, with **A5 pointing at the jump table**. The measured displacements confirm it
precisely:

* 3,719 negative A4 references, minimum **−22,606** — exactly `−bss_size`.
* 3,941 non-negative A4 references, and only **one** exceeds `data_size` = 1,340 (a linear-sweep
  artefact). So the A4 window is `[−22606, +1340)`, matching the two segment sizes to the byte.

Both base registers are established by the startup code *before* `main`, and the runtime's own
initialiser is reached through the table. This is toolchain behaviour, not something the application
built for itself.

This is the **Macintosh A5-world model**: globals below the base register, dispatch table above.
Megamax C was a port of Megamax's Mac compiler and carried that architecture to the ST, splitting the
roles across A4 (globals) and A5 (jump table).

## 4. `int` is 16 bits

```
698: movew %a4@(-11232),%sp@-   ; push one int argument
69c: jsr   %pc@(0x83c)
6a0: addql #2,%sp               ; ...and pop 2 bytes
```

and in the loader, an `Fopen` handle is stored and reloaded as a word (`movew %d0,%fp@(-36)`). So
`sizeof(int) == 2`. That rules out Mark Williams C.

## 5. Codegen quality

Unoptimised, one-pass output: `cmpiw #0,%d0` where `tst.w` would do, `cmpil #0,%d0` likewise, `.w`
branches everywhere instead of short ones, and a redundant `andw #255` before `ext.l` when widening an
unsigned char. Consistent with Megamax C's reputation as a very fast compiler rather than a good one.

## 6. Why the other candidates are excluded

| Compiler | Globals | Calls | `int` | Jump table | Verdict |
|---|---|---|---|---|---|
| Alcyon C (Atari dev kit) | absolute | `jsr abs.l` | 16 | no | out — would need thousands of relocations |
| Mark Williams C | absolute | `jsr abs.l` | 32 | no | out — relocations *and* 32-bit int |
| Lattice C | A4 small-data | `jsr abs.l` | — | no | out — no jump table, many relocations |
| Aztec C | A4 | absolute | — | no | out — no jump table |
| GST / Sozobon C | absolute | absolute | — | no | out |
| **Megamax C** | **A4-relative** | **PC-rel + jump table** | **16** | **yes** | matches on every point |

The jump table is what separates them. No other mainstream ST C compiler of the period generated one.

## 7. How confident, and on what basis

Two different things are being claimed, and they do not have the same strength:

* **The code model is proven** from the binary: jump table as the sole relocated data, A4 on the
  BSS/DATA boundary with a displacement window matching the segment sizes exactly, A5 = text base,
  PC-relative intra-module calls, zero absolute calls, 16-bit `int`, `link a6` frames.
* **The product name is a signature match, not a string match.** All six binaries are stripped
  (`symbol table size = 0`) and contain no compiler identification string, so no direct confirmation is
  available from these disks. The attribution rests on that code model being Megamax C's distinctive
  architecture among ST compilers.

One qualification worth stating: Megamax C's successor **Laser C** (Megamax/Laser, 1988) is the same
lineage and emits the same model, so on code-model evidence alone the two are not separable. The
December 1987 build date of v1.0 predates Laser C, which points to Megamax C for the original; the later
localisations are byte-for-byte the same model and give no reason to think the toolchain changed.

## 8. Not everything on the disk is C

`SWOOSH.IMG` is hand-written assembly — `bra.s` entry, `pea %pc@(...)` / `trap #14` (XBIOS `Dosound`),
and it uses A6 as a plain data pointer with no frame discipline. The boot sector is likewise
hand-written. Only `START.PRG` and the main program are compiler output; both use the same A4 runtime
convention, so they came from the same toolchain.

## 9. The model is identical in all six releases

| Release | text | data | bss | JT entries | relocs | `jsr(a5)` | `jsr pc` | `jsr abs` | `link a6` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.0 EN 1987-12-08 | 140,480 | 1,326 | 22,602 | 258 | 258 | 1,784 | 1,121 | 0 | 460 |
| v1.0 EN 1987-12-11 | 140,552 | 1,332 | 22,602 | 258 | 258 | 1,784 | 1,121 | 0 | 460 |
| v1.1 EN | 140,116 | 1,332 | 22,602 | 260 | 260 | 1,812 | 1,134 | 0 | 463 |
| v1.2 EN | 140,298 | 1,340 | 22,606 | 260 | 260 | 1,818 | 1,142 | 0 | 465 |
| v1.2 DE | 140,298 | 1,446 | 22,706 | 260 | 260 | 1,818 | 1,142 | 0 | 465 |
| v1.3 FR | 140,354 | 1,424 | 22,710 | 260 | 260 | 1,816 | 1,142 | 0 | 465 |

Same toolchain, same runtime, same packer, from the first December 1987 build through the 1989 French
release. The German build differs from v1.2 English only in the data segment (+106 bytes of translated
strings) — the text segment is exactly the same size.

## 10. Files added

| File | What it is |
|---|---|
| `unpack_start_pak.py` | Standalone unpacker: `START.PAK` → runnable `.PRG` |
| `DM v1.2 English/files/DM.PRG` | The unpacked game binary, 141,958 bytes |
| `DM v1.2 English/DM.PRG.disasm.txt` | Full 68000 disassembly of the text segment (45,741 lines) |
| `stx_parser.py` | Updated — now also handles the implicit-sector track variant used by the 1987-12-08 dump |

---

# ADDENDUM — verified against the real toolchains

Verified against `/Users/sarnau/Hatari_C/Compiler/`. The hypothesis under test was **Laser C**.

**Result: Laser C is excluded. The compiler is Megamax C 1.0/1.1** — Laser C's direct predecessor, and the
identification is now narrowed to a specific version range rather than a product family.

*(Note: no Hatari MCP tool was exposed to this session, so nothing was executed in an emulator. Everything
below is static analysis of the shipped toolchain disks, which turned out to settle it.)*

## A. Laser C's own documentation rules itself out

`laser_c_system/CONVERT.TXT`, extracted from the Laser C system disk:

> "The C compiler used by **Megamax C versions 1.0 and 1.1 (pre-Laser C)** produced code that used **PC
> relative addressing**. Globals, data and static variables were referenced using the address register
> **A4**. The **Laser C compiler now produces code using Absolute addressing** for all function calls and
> global, data and static references."
>
> "Because variables are accessed absolutely **there is no need for register A4 and A5**."
>
> "All **`overlay`** statements in the source code will have to be removed. This is because **overlays are
> not needed in Laser C**."

Dungeon Master is PC-relative, uses A4 for globals and A5 for a jump table. By this text that is precisely
**Megamax C 1.0/1.1**, and precisely *not* Laser C. `README.TXT` on the same disk says the same thing from
the user's side ("With the switch to generation of absolute code (rather than PC-relative code) you may
find that your code size is increased... 32 bit references are being made instead of 16 bit references").

The `overlay` keyword is the mechanism that generates the jump table — which is why Laser C, having dropped
the table, no longer needs it.

## B. The startup source matches, and it is the *legacy* branch

`Laser_C/LASER-C/INIT.C` still carries both code models, selected by `#ifdef PCREL`. The PCREL branch is
the Megamax C 1.x startup, and it matches Dungeon Master line for line:

```
move.l  A7,A5                     move.l  ldata(A5), A4   ;A4 points between bss and data
move.l  4(A5),A5                  adda.l  bsslen(A5), A4
move.l  codelen(A5),D0            move.l  A5, _base(A4)
add.l   datalen(A5),D0            move.l  lcode(A5), A5   ;A5 points to jump table
add.l   bsslen(A5),D0             jsr     _init
add.l   #256+STACKSIZE,D0         ...
```

`_base(A4)` is the `char *_base` global at A4−4 — exactly the `movel %a5,%a4@(-4)` seen in both DM
binaries. The comment `;A5 points to jump table` is the toolchain author's own description of the model.
The file is also marked `overlay "main"` / `overlay "init!"` — the jump-table directives.

## C. Byte-identical startup code

The Laser C distribution disks still ship tools built with the *old* compiler. Comparing the entry point
of `MEGAMAX/LD.TTP` (Laser C's linker) with Dungeon Master's `START.PRG`:

```
LD.TTP     _main[0:36]: 2a4f 2a6d 0004 202d 000c d0ad 0014 d0ad 001c d0bc 0000 2100 2200 d28d c2bc fffffffe 2e41
START.PRG  _main[0:36]: 2a4f 2a6d 0004 202d 000c d0ad 0014 d0ad 001c d0bc 0000 2100 2200 d28d c2bc fffffffe 2e41
                        ^ identical, including the constant 0x2100 = 8448 = 256 + STACKSIZE(8192)
```

FTL then deleted the 18-byte `Mshrink` block (the loader wants to keep all memory to load `START.PAK`
high), and the code resumes byte-identically:

```
LD.TTP     after Mshrink: 206d 0018 226d 0018 d3ed 001c 202d 0014 5380
START.PRG  (no Mshrink)  : 206d 0018 226d 0018 d3ed 001c 202d 0014 5380
```

`DM.PRG` is the same routine hand-tweaked: the two-instruction basepage fetch folded into
`move.l 4(sp),a5`, `bsslen` cached in D6, and `STACKSIZE` changed from the stock 8192 to 2000
(`0x08d0` = 2256 = 256 + 2000). Same basepage offsets, same `Mshrink`, same swap and clear loops.

## D. Census of every binary on the Laser C disks

Relocations were checked against jump-table positions, which distinguishes a real `jsr abs.l` (its operand
must be relocated) from a `0x4eb9` byte pair that is merely data:

| Binary | text | JT entries | relocs | all relocs are JT entries? | absolute refs elsewhere |
|---|---:|---:|---:|:--:|---:|
| `CCOM.TTP` (the Laser C compiler) | 95,710 | 189 | 189 | yes | **0** |
| `LD.TTP` (linker) | 24,402 | 9 | 9 | yes | **0** |
| `LASER.PRG` (shell) | 154,048 | 441 | 441 | yes | **0** |
| **`DM.PRG` (Dungeon Master)** | 140,298 | 260 | 260 | yes | **0** |
| **`START.PRG` (DM loader)** | 726 | 2 | 2 | yes | **0** |

Every binary shipped on both Laser C disks — including the Laser C compiler executable itself — is still
Megamax C 1.x output; Laser C had not yet been used to rebuild its own tools. So these disks provide a
large corpus of known-good Megamax C 1.x binaries, and Dungeon Master matches them exactly.

The earlier scan that appeared to show 9–11 `jsr abs.l` in `CCOM.TTP` was wrong: those offsets carry no
relocations, so they are data, not instructions. Correcting that removes the one apparent counter-example.

## E. Revised conclusion

**Dungeon Master for the Atari ST was compiled with Megamax C, version 1.0 or 1.1**, using its PC-relative
code model, and linked with the Megamax linker that builds the `overlay` jump table.

What each line of evidence contributes:

* Rules out Alcyon, Mark Williams, Lattice, Aztec, Sozobon, Pure C — code model (§2–§6 above).
* Rules out **Laser C** specifically — `CONVERT.TXT`, which states Laser C abandoned exactly the model
  Dungeon Master uses.
* Pins it to **Megamax C 1.0/1.1** — the same `CONVERT.TXT` sentence naming those versions as the
  PC-relative/A4 generation, plus `INIT.C`'s PCREL branch, plus the byte-identical startup shared with
  Megamax-built tools on the Laser C disks.

Distinguishing 1.0 from 1.1 is not possible from this evidence; nothing in the binaries carries a compiler
version stamp. The December 1987 date of the first Dungeon Master release is consistent with either, and
predates Laser C.

## F. Files added

| Path | Contents |
|---|---|
| `LaserC/laser_c_system/` | 10 files from the Laser C system disk (incl. `CONVERT.TXT`, `README.TXT`) |
| `LaserC/laser_c_upgrade_v2.0/` | 50 files from the v2.0 upgrade disk (incl. `MEGAMAX/INIT.O`, `LIBC.A`, headers) |

`stx_parser.py` now also handles double-sided disks and 9-sector formats, which is what these
distribution disks use.

---

# ADDENDUM 2 — Megamax C obtained and compared directly

With `Compiler/Megamax C/` available (v1.0 and v1.1, both system disks and extracted files), the
identification is now settled against the actual product rather than by elimination.

## G. Megamax C's `INIT.C` is the startup Dungeon Master uses

`MEGAMAX/INIT.C` is **byte-identical between Megamax C v1.0 and v1.1**, and it is exactly the `#ifdef
PCREL` branch that Laser C later demoted to a legacy option:

```
move.l  A7,A5            ; save A7 so we can get the base page address
move.l  4(A5),A5         ; A5=basepage address
...
add.l   #256+STACKSIZE,D0
...
move.l  ldata(A5), A4    ;A4 points between bss and data
adda.l  bsslen(A5), A4
move.l  A5, _base(A4);
move.l  lcode(A5), A5    ;A5 points to jump table
jsr     _init            ;initialize globals and statics now
```

Laser C's copy of this file adds `environ` / `_begin_profile` handling that Megamax's lacks. Dungeon
Master's startup has neither, matching **Megamax's** version.

## H. Byte-identical `_main` across the Megamax corpus

DM's `START.PRG` entry code, compared against the first 36 bytes of `_main` in every available binary:

```
2a4f 2a6d 0004 202d 000c d0ad 0014 d0ad 001c d0bc 00002100 2200 d28d c2bc fffffffe 2e41
```

| Binary | match |
|---|---|
| Megamax C 1.0 `MMLINK.TTP`, `SHELL.PRG`, `EXAMPLES/DIALOG.PRG` | identical |
| Megamax C 1.1 `MMCC.TTP`, `EDITOR.PRG` | identical |
| Laser C `MEGAMAX/LD.TTP` (a Megamax-built tool shipped on the Laser disks) | identical |
| **DM `START.PRG`** | — reference — |

Every Megamax C binary examined (24 executables across v1.0 and v1.1) shows the same model: jump table,
zero absolute references, A4 globals.

## I. The decisive test — which library was linked

Searching each C library for DM's exact 36-byte `_main`:

| Library | Result |
|---|---|
| **Megamax C 1.0 `SYSLIB`** | **found at 0x4761** |
| **Megamax C 1.1 `SYSLIB`** | **found at 0x4797** |
| Laser C 2.0 `LIBC.A` | **not present** |
| Laser C 2.0 `INIT.O` | **not present** |

In both Megamax libraries the match is immediately preceded by the inline symbol names `main` / `_main`
(the Megamax library format stores symbol names as text), so this is the library's real `_main` entry, not
a coincidental byte run.

Laser C's `INIT.O` instead begins:

```
4bf9 00000000   lea     <abs>,A5
...
4ff9 00000116   lea     <abs>,A7
2f39 00000000   move.l  <abs>,-(A7)
```

— `lea abs.l` / `jsr abs.l`, i.e. the absolute model `CONVERT.TXT` describes. Dungeon Master contains
nothing of the kind.

Note that DM links almost none of the C library (only ~68 bytes of DM.PRG and the 36-byte init match any
library at 20-byte granularity). FTL wrote essentially everything themselves and talk to the hardware
directly — 9 OS traps in the entire 140 KB program. So the startup *is* the library evidence, and it
points at Megamax.

## J. Final answer

**Dungeon Master for the Atari ST was compiled with Megamax C and linked with the Megamax linker
(`MMLINK`) against Megamax's `SYSLIB`.**

Laser C is excluded three independent ways: its own `CONVERT.TXT` says it abandoned the PC-relative/A4/A5
model and the `overlay` jump table that DM depends on; its `INIT.O` uses absolute addressing; and DM's
`_main` is absent from `LIBC.A` while present in both Megamax `SYSLIB`s.

**v1.0 versus v1.1 remains undecidable**, and I do not think it can be decided from these binaries:
`INIT.C` is identical between the two, the compiled `_main` is identical, and DM links too little library
code for the small `SYSLIB` differences (71,078 vs 71,594 bytes) to leave a fingerprint. Nothing in any DM
binary carries a compiler version stamp. Given the first release is dated December 1987 and Megamax C 1.1
was the current version by then, 1.1 is the likelier of the two, but that is circumstantial and I would not
state it as established.

## K. What was not done

No Hatari MCP tool was exposed to this session, so nothing was executed in an emulator and no test program
was compiled with the real toolchain. That would be the one remaining check — compile a small C file with
Megamax C 1.0 and 1.1 and diff the code generation against DM — and it is the only route I can see to
separating 1.0 from 1.1.
