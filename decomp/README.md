# Dungeon Master (Atari ST) — matching decompilation

Goal: C source that recompiles to a **byte-identical** `DM.PRG`.

**Status: infrastructure complete and verified; 3 of ~465 functions matched.**
This is a person-months project, not a finished one. See "Reality check" below.

## Verified build pipeline

```
src/*.c --> Hatari (TOS 1.04) --> MMCC.TTP (Megamax C V1.1) --> *.o --> MMLINK.TTP --> *.PRG
```

Proof the pipeline is faithful: a freshly compiled and linked program's `_main` is
**byte-identical** to Dungeon Master's:

```
2a4f 2a6d 0004 202d 000c d0ad 0014 d0ad 001c d0bc 00002100 2200 d28d c2bc fffffffe 2e41
```

The compiler banner confirms the toolchain identity directly:
`Megamax C compiler V1.1, copyright (C) 1986 Megamax, Inc.`

## Tools

| File | Purpose |
|---|---|
| `tools/driver.S` | TOS program that `Pexec`s a list of programs and writes a `DONE` marker |
| `tools/mkdriver.py` | Assembles `driver.S` + a command table into a relocation-free `.PRG` |
| `tools/run_hatari.py` | Runs a command list headlessly in Hatari, returns (exit code, console text) |
| `tools/split.py` | Splits a Megamax-model `.PRG` into functions (jump table + PC-relative targets + `link a6`) |
| `tools/match.py` | Compiles a candidate `.c`, extracts its functions, diffs against `DM.PRG` |
| `hd/` | The emulated C: drive (Megamax toolchain + `MEGAMAX\SYSLIB` + headers) |

Headless invocation used:

```
hatari --tos TOS104US.ROM --harddrive hd --auto C:\DRIVER.PRG \
       --conout 2 --sound off --fast-forward on --run-vbls 40000
```

Turnaround is roughly 30-40 s per compile+link cycle.

## Findings that shape the work

**1. The small leaf functions are inline assembly, not C.** Plain C through MMCC always emits
`cmpi.w #0,d` plus a **long** branch (`6c00 xxxx`). Dungeon Master's small helpers use
`move.w 8(a6),d0` and **short** branches (`6a02`). No compiler switch produces that — the switch
parser in `MMCC.TTP` accepts only `-I` (verified by disassembling it). The code is reproduced exactly
by Megamax's `asm { }` blocks, which is also how Megamax's own `INIT.C` is written.

So a faithful "C recreation" of Dungeon Master will be **partly assembly, because the original was**.

**2. Megamax `asm{}` syntax:** uppercase registers, `;` comments, labels in column 1.
Branches default to **long**; `.s` (or `.b`) forces short. `bpls` is rejected.

**3. MMCC V1.0 and V1.1 emit byte-identical code.** Compiling the same file with both produced two
1840-byte texts that are identical function-for-function. The V1.0-vs-V1.1 question is therefore
genuinely undecidable from the binaries — now by experiment, not inference.

**4. The linker drops unreferenced segments.** Candidate functions must be called from `main`
or they vanish from the output.

## Matched so far — `src/util.c`

| DM address | Size | Function | Status |
|---|---:|---|---|
| `0x000f82` | 16 B | `abs` | byte-identical |
| `0x000f92` | 22 B | `min` | byte-identical |
| `0x000fa8` | 22 B | `max` | byte-identical |

64 of 140,298 text bytes (0.05%).

## Reality check

Remaining work, honestly stated:

* **~462 more functions**, median 138 bytes, largest 6,524 bytes. At an optimistic 30 min each
  with a 40 s build cycle, that alone is several months of full-time work.
* **The 260-entry jump table order must match.** Entries come from `overlay` segment names and link
  order, so the original module partitioning has to be reconstructed — a global constraint that
  cannot be checked until most functions exist.
* **The BSS layout must match exactly.** Every global access is an A4-relative displacement baked
  into the code, so every global's type, size and declaration order must be right. Getting one
  variable wrong shifts thousands of instructions.
* **The 1,340-byte data segment** must be reproduced in the original order.

The per-function work is tractable because the compiler is one-pass and non-optimising — codegen
follows source structure closely. The global constraints (jump table, BSS) are the hard part and
are best attacked only once most functions are individually matched.

## Suggested next steps

1. Extend `split.py` to classify functions by shape and identify the library routines linked from
   `SYSLIB` (those can be matched by linking, not rewriting).
2. Recover the data segment and BSS map first — they constrain everything else.
3. Work outward from leaf functions; use `match.py`'s diff to iterate.
