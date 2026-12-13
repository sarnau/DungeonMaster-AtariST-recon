# All four Megamax 1.2 optimizations — implemented and measured

Applied as a post-pass over Megamax 1.1 `.O` object files, re-linked with the real Megamax 1.1 linker,
and measured against FTL's original DM 1.2 English binary.

**Result: the codegen gap closes from +2,990 bytes to +78 — 97.4%.** The data segment stays
byte-identical throughout. Byte-identity is still not reached; the residual is analysed below.

## Headline

| metric | baseline | opt 4 only | all four | ORIGINAL |
|---|---:|---:|---:|---:|
| text size | 143,288 | 142,704 | **140,376** | 140,298 |
| **text delta vs original** | **+2,990** | **+2,406** | **+78** | 0 |
| data size / identical? | 1,340 / yes | 1,340 / yes | 1,340 / **yes** | 1,340 |
| jump table entries | 249 | 249 | 249 | 260 |

## Per-optimization accuracy

**Optimization 3 — paired word immediates → one long. Exact.**

| | baseline | all four | ORIGINAL |
|---|---:|---:|---:|
| `move.w #imm,-(sp)` | 1,488 | **892** | 892 |
| `move.l #imm,-(sp)` | 79 | **377** | 377 |
| adjacent `3F3C` pairs | 298 | **0** | 0 |

All 298 sites converted, every count landing exactly on the original. `move.w #a,-(sp); move.w #b,-(sp)`
becomes `move.l #((b<<16)|a),-(sp)` — the second-pushed value occupies the high word, which follows from
the stack layout and is confirmed by the measurement.

**Optimization 1 — `unsigned char` → `unsigned int`. 600 of 606.**

The v1.1 form is *not* `ANDI` as I first assumed but `AND.W #255,Dn` in immediate-addressing form
(`C07C|reg<<9`, then `00FF`). The rewrite reorders `move.b <ea>,Dn ; and.w #255,Dn` into
`clr.w Dn ; move.b <ea>,Dn`, matching the destination register and handling both 2-byte and 4-byte
`move.b` addressing forms.

| | baseline | all four | ORIGINAL |
|---|---:|---:|---:|
| `and.w #255,Dn` | 737 | 131 | 137 |
| `clr.w Dn` | 203 | 809 | 803 |
| `clr.w Dn` + `move.b` | 1 | 599 | 600 |

Six sites over-converted (the original keeps 137 `and.w #255`, I leave 131).

**Optimization 2 — redundant `switch` branch. 260 applied, ~241 expected.**

The 1.1 compiler emits a second, unreachable `bra` after a `break`/`return`/`goto` preceding a `case`.
In the object stream a branch is an `FC` record whose literal byte is the opcode; the redundant one is
a short unconditional `bra` (`op == 0x60`) immediately following another unconditional branch. Dropping
the record removes both its opcode and the linker-computed displacement byte.

My first detector fired 353 times because `LINK A6,L$0` also carries `op == 0x00`. Requiring the
preceding record to be a genuine unconditional branch — short `0x60`, or `0x00` directly after a code
chunk ending `60 00` — brought it to 260 against an expected ~241, so roughly 19 remain over-eager.

**Optimization 4 — `cmpi #0` → `tst`. 253 of 260**, unchanged from the previous report: four of five
patterns exact, seven sites in TEXT.O over-converted with no principled rule found.

## The remaining 78 bytes

Known contributors, all of which make the build *smaller* than the original:

| | sites | bytes |
|---|---:|---:|
| opt 4 over-converted (TEXT.O) | 7 | −14 |
| opt 1 over-converted | 6 | −12 |
| opt 2 over-converted | ~19 | −38 |
| jump table 11 entries short | 11 | −66 |
| | | **−130** |

The build is nevertheless +78 bytes *larger*, so roughly 208 bytes of codegen difference remain that the
four documented optimizations do not explain. That is about 0.15% of the text segment. It may be a fifth
1.2 behaviour, or my three over-eager rules masking sites that should not have converted — I have not
separated the two.

## What this establishes

* The object-format decode is sound enough to perform four independent classes of rewrite — including
  record insertion, deletion and reordering across symbolic references — and still link cleanly.
* Three of the four documented optimizations reproduce the original's instruction mix essentially
  exactly; optimization 3 is perfect on every metric.
* The data and bss segments remain byte-identical through all of it.

## What it does not

* **The result has not been run.** It links and the segment layout is right, but I have not booted it.
* **Byte-identity is not achieved and cannot be by this route.** The 1.1 linker still emits 249
  jump-table entries against the original's 260, which displaces every address in the binary regardless
  of how exact the codegen becomes. That is the next problem, and it is a linker problem, not a
  compiler one.
* Three of the four passes over-convert slightly. Tightening them further risks curve-fitting to this
  one binary rather than modelling the real rule — the same reason I did not hard-code a TEXT.O
  exclusion earlier.

## Files

| Path | |
|---|---|
| `decomp/tools/opt_mm12.py` | all four optimizations, selectable (`4132`) |
| `decomp/tools/measure_all.py` | shift-invariant comparison against the original |
| `decomp/hd2/BUILD/ENGINE/ALL/DM12EN.PRG` | engine built with all four applied |

---

# Addendum — the jump-table difference: investigated, not fixed

## What the 11 entries actually are

| | entries | used via A5 | unused |
|---|---:|---:|---:|
| my build | 249 | 248 | 1 |
| ORIGINAL | 260 | 249 | **11** |

Slot 0 is the program entry point in both (reached by execution at text+0, not through A5). So the
original carries **10 further slots that nothing ever calls through A5**, plus one extra used slot.

The 11 unused slots in the original are 0, 2, 3, 17, 24, 50, 52, 54, 64, 73, 245. Examining their
targets:

* Every one of them **is** reached — by PC-relative calls (1–2 each). They are live code, just never
  reached through the table.
* Four of them (slots 2, 24, 64, 54) point at **data**, not code — runs of zero bytes and small
  tables — so these are not functions at all.
* The rest are ordinary routines.

For scale: 140 of the original's 260 table targets are *also* called PC-relative, so being callable
both ways is normal; these 11 are simply the cases where the table route is never taken.

## Why this is not a rule I can reimplement

The obvious hypothesis — "1.2 emits a slot for every global symbol, 1.1 only when needed" — does not
survive contact with the numbers: the objects define 1,109 global symbols, far more than 260. So 1.2 is
not being exhaustive either.

What the evidence fits is a **two-pass linker artefact**: the 1.2 linker allocates a slot when it first
believes one is needed, later resolves some of those references PC-relative anyway, and leaves the
orphaned slots in place. The 1.1 linker prunes them. Under that reading the 11 entries are not
*semantically* meaningful at all — they are residue of the older linker's allocation order, and
reproducing them means reproducing that linker's internal bookkeeping, which I cannot observe.

## What would be needed

* **The Megamax 1.2 linker.** It is the only thing that would settle it, and it is exactly what is
  missing.
* Failing that, a post-link patcher *could* insert the 11 entries mechanically — the analysis for it is
  done and the mechanics are easy: the table sits at the start of text, so inserting entries shifts all
  code uniformly by 66 bytes, PC-relative references are unaffected because source and target move
  together, and only the table targets, the `jsr d16(a5)` displacements and the GEMDOS relocation table
  need rewriting.

  But the *slot indices and targets would have to be read out of the original binary*. That makes it a
  patch derived from the answer, not a build that reproduces it, and I do not think it is worth
  presenting as a fix.

* It would also not prove much right now: with ~208 bytes of codegen difference still unexplained
  (§"The remaining 78 bytes"), the addresses would not line up even with the table corrected, so the
  result could not be byte-compared cleanly.

## Status

The jump-table difference stands. Codegen is at +78 bytes of 140,298 (99.94% of the text accounted
for), data and bss are byte-identical, and the remaining gap is a linker behaviour that cannot be
reconstructed from the artefacts available.
