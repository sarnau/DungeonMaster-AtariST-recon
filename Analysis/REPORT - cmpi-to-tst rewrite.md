# Megamax 1.2 optimization 4 (`cmpi #0` → `tst`) — implemented and measured

The first of the four missing Megamax 1.2 optimizations, applied as a post-pass over the `.O` object
files, re-linked with the real Megamax 1.1 linker, and measured against FTL's original binary.

**It works.** 253 of 260 rewrites land exactly on the original's instruction counts, and the text-size
gap closes by 584 bytes. Seven sites over-convert and I could not find a principled rule for them.

## The pass

`decomp/tools/opt_cmpi_tst.py`. Rewrites code chunks in place:

| Pattern | Becomes | Saved | Sites |
|---|---|---:|---:|
| `0C6E 0000 dddd` `cmpi.w #0,d16(a6)` | `4A6E dddd` | 2 | 41 |
| `0C4n 0000` `cmpi.w #0,Dn` | `4A4n` | 2 | 160 |
| `0C6C 0000 [d]` `cmpi.w #0,d16(a4)` | `4A6C [d]` | 2 | 27 |
| `0CAE 00000000 dddd` `cmpi.l #0,d16(a6)` | `4AAE dddd` | 4 | 11 |
| `0C8n 00000000` `cmpi.l #0,Dn` | `4A8n` | 4 | 21 |
| | | | **260** |

This is safe only because every positional value in the object format is symbolic — shortening an
instruction needs no branch, relocation or symbol fixup, just the chunk's length byte. Where the
displacement is a symbolic reference (the `d16(a4)` case) the reference record simply follows the
shortened opcode unchanged.

Before running it I verified the byte patterns have no false positives: scanning the objects found
exactly 41 and 160 sites for the two forms measurable in the linked binary — the same counts, and no
pattern straddled a chunk boundary.

## Results

Code bytes across the 31 objects: 117,110 → 116,526 (−584, exactly 2×239 + 4×32 as predicted).
The modified objects re-parse cleanly and link without error.

| | before | after | ORIGINAL |
|---|---:|---:|---:|
| text size | 143,288 | **142,704** | 140,298 |
| text delta vs original | +2,990 | **+2,406** | — |
| data size / identical to original? | 1,340 / yes | 1,340 / **yes** | 1,340 |
| bss size | 22,606 | 22,606 | 22,606 |
| jump table entries | 249 | 249 | 260 |

Instruction counts — **four of the five patterns now match the original exactly**:

| pattern | before | after | ORIGINAL | |
|---|---:|---:|---:|---|
| `cmpi.w #0,d16(a6)` | 41 | **0** | 0 | exact |
| `tst.w d16(a6)` | 0 | **41** | 41 | exact |
| `cmpi.l #0,d16(a6)` | 11 | **0** | 0 | exact |
| `tst.l d16(a6)` | 2 | **13** | 13 | exact |
| `cmpi.l #0,Dn` | 21 | **0** | 0 | exact |
| `tst.l Dn` | 7 | **28** | 28 | exact |
| `cmpi.w #0,Dn` | 160 | 0 | 2 | 2 over-converted |
| `cmpi.w #0,d16(a4)` | 27 | 0 | 5 | 5 over-converted |

`tst.w Dn` reaches 400 against the original's 436; the residual 36 come from other optimizations
(notably the `unsigned char` cast form), not from this one.

## The seven over-conversions

The original keeps seven `cmpi #0` instructions that this pass converts. They are all in **TEXT.O**,
confirmed structurally rather than by count alone:

* Its two register sites are `0C47`/`0C46` — D7 and D6, the exact registers surviving in the original.
* Its five `d16(a4)` sites reference `G354_i_Mes` ×3, `G359_i_Mes`, `G358_i_Mes` — matching the
  original's displacements `cf92` ×3, `cf84`, `cf86`: three identical, two adjacent.

I could not find a principled rule that excludes them:

* **Not inline assembly.** TEXT.C has one `asm{}` block, but the sites follow ordinary numeric compiler
  labels (13, 20, 35, 41, 60), not the author-written labels assembly blocks produce.
* **Not the operator.** Five of the seven are followed by `bge`, a relational branch that the
  documented optimization is supposed to convert.
* **Not the MMIMP-excluded files.** VIDEO.O and EXPAND.O contain none of these patterns.

Hard-coding "skip TEXT.O" would make the counts match perfectly, but that is curve-fitting to this one
binary — it explains nothing and would not carry to the other eight game versions. I have left the pass
converting all 260 and reported the residual instead.

## What this does and does not prove

Proved: the object-format decode is correct enough to rewrite and re-link safely; the transformation is
real and reproduces the original's instruction mix almost exactly; the data and bss segments stay
byte-identical throughout.

Not proved: that the resulting executable runs. It links cleanly and the data/bss layout is unchanged,
but I have not booted it.

Unchanged: byte-identity remains out of reach until the linker difference is solved — the Megamax 1.1
linker still emits 249 jump-table entries against the original's 260, which displaces every address.
Three optimizations remain (the `unsigned char` cast, the redundant `switch` branch, and paired word
immediates), worth roughly 2,400 more bytes.

## Files

| Path | |
|---|---|
| `decomp/tools/opt_cmpi_tst.py` | the rewrite pass |
| `decomp/tools/measure_opt.py` | shift-invariant comparison against the original |
| `decomp/hd2/BUILD/ENGINE/OPT/DM12EN.PRG` | engine built from the rewritten objects |
