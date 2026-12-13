# ReDMCSB — independent verification, and what it means for a byte-identical build

Source: `http://dmweb.free.fr/Stuff/ReDMCSB_Release2.7z` (1,765,248 bytes, dated 2014-08-05,
SHA-256 `ff564b1d…be92e`), by Christophe Fontanel. Downloaded to `decomp/reference/`.

**Headline: a byte-identical rebuild is not achievable with any publicly available toolchain**, and the
reason is now measured, not guessed. The remaining gap is entirely in the compiler, not the source.

---

## 1. What ReDMCSB is

A reverse-engineered C source tree for the Atari ST versions of Dungeon Master and Chaos Strikes Back
(9 builds: DM 1.0a/1.0b/1.1/1.2EN/1.2GE/1.3aFR/1.3bFR, CSB 2.0/2.1), written to compile with Megamax C
and bundled with the Megamax toolchain, the original `START.PAK` files, and documentation. Named
functions, named variables, comments, and `#if` blocks to select version and to omit the copy protection.

This is precisely the project I was starting to build from scratch — already done, and done properly.

## 2. Verification I ran

### 2.1 My extraction chain is confirmed correct

| Comparison | Result |
|---|---|
| My `START.PAK` (extracted STX → disk → FAT12) vs their `ORIGINAL/START.PAK DM12EN` | **identical** |
| My `START.PRG` vs their `ORIGINAL/START.PRG` | **identical** |
| My depacked `DM.PRG` vs their `…DECOMPRESSED.PRG` | **identical** for all 141,930 canonical bytes |

Two independent extractions of the same floppy agree byte-for-byte. One correction to my earlier work:
my unpacker emits **28 trailing zero bytes** beyond the canonical file (it runs the full word count
instead of stopping at the relocation terminator). Harmless — they fall after the terminator — but the
canonical length is 141,930, not 141,958.

### 2.2 Their claim of faithful reproduction holds for the small binaries

| Comparison | Result |
|---|---|
| Original `START.PRG` (from your floppy) vs their **recompiled** `BUILD/START.PRG` | **identical** |
| Original `SWOOSH.IMG` vs their **recompiled** `BUILD/SWOOSH.IMG` | **identical** |

So the loader and the FTL logo program *are* reproduced byte-for-byte from source.

### 2.3 I rebuilt the DM 1.2 English engine myself

Built in Hatari with my own harness driving their `BUILDINI.BAT` / `BUILDENG.BAT` through `PCOMMAND.PRG`
(31 C files compiled, 29 run through the code improver, then linked). Compared against the original:

| | Built (Megamax 1.1) | Original (FTL) | |
|---|---:|---:|---|
| text | 143,288 | 140,298 | **+2,990 (+2.13%)** |
| **data** | **1,340** | **1,340** | **0 differing bytes** |
| bss | 22,606 | 22,606 | identical |
| jump table entries | 249 | 260 | **−11** |

**The 1,340-byte data segment matches exactly, byte for byte.** The BSS size matches exactly. The jump
table is short by exactly 11 entries — precisely the linker difference the author documents. That
combination is very strong evidence that the source is right and only the toolchain differs.

## 3. Why byte-identical is currently impossible

The author's `Readme.htm` states it directly: FTL used a later Megamax C — *"probably version 1.2"* —
that "is not available anywhere on the Internet". He identifies **4 compiler optimizations plus one
linker difference**. I measured each of them in the two binaries:

| Optimization | Pattern | Built (1.1) | Original |
|---|---|---:|---:|
| 4. compare against 0 → `tst` | `cmpi.w #0,d16(a6)` | 41 | **0** |
| | `tst.w d16(a6)` | **0** | 41 |
| | `cmpi.w #0,Dn` | 160 | 2 |
| | `tst.w Dn` | 240 | 436 |
| 3. paired word immediates → one long | two adjacent `move.w #imm,-(sp)` | 383 | **0** |
| | `move.l #imm,-(sp)` | 79 | 377 |
| 1. `uchar`→`uint` cast | `clr.w Dn` | 203 | 803 |
| 2. redundant `bra` in `switch` | `bra.w` | 673 | 659 |

The `cmpi.w #0,d16(a6)` ↔ `tst.w d16(a6)` row is exact and symmetric: **41 in one, 0 in the other, and
41 of the replacement form in the other.** Every one of the 41 sites is accounted for. The paired-immediate
row is equally clean: 383 pairs in the build, zero in the original.

This is an independent confirmation of the author's account, with counts he did not publish.

## 4. Corrections to my earlier reports

* **I was wrong that DM's small helper functions are inline assembly.** I inferred that from `abs`/`min`/`max`
  using `move.w`+short branch where plain C gave me `cmpi.w #0`+long branch, and I reproduced them with
  `asm{}` blocks. The real cause is optimization 4 above — a Megamax 1.2 codegen difference. My `asm{}`
  match reached the same bytes by hand and so looked like confirmation; it wasn't evidence for the claim.
  Parts of DM genuinely *are* assembly (the author confirms the low-level graphics and sound routines),
  but not the case I cited.
* **`MMCC.TTP` accepts `-D` as well as `-I`** (and `-d`, which does nothing). I earlier reported only `-I`
  from a partial read of the switch parser; the build uses `-DGAMEVERSION=3`.
* **`MMIMP.TTP` is a peephole optimizer** ("Megamax code improver V1.0"), run over the object files after
  compilation. This is what shortens branches — I had been looking for a compiler flag that does not exist.
  Notably the build deliberately skips it for `VIDEO.O` ("would break some hard coded branches") and `EXPAND.O`.
* The compiler is **Megamax C 1.1 at most** for anything reproducible today, but the evidence now says FTL
  shipped DM with a **later version than any that survives**. My earlier "1.0 or 1.1, undecidable" was too
  narrow — the answer is "neither; a 1.2 that is lost".

## 5. The one route to byte-identical that has not been tried

All four differences are **local, mechanical peephole rewrites**:

1. `move.b X,Dn` + `and.w #255,Dn` → `clr.w Dn` + `move.b X,Dn`
2. delete the redundant second `bra` in a `switch`
3. two adjacent `move.w #imm,-(sp)` → one `move.l #imm32,-(sp)`
4. `cmpi.w #0,X` → `tst.w X`

Each is exactly the kind of transformation `MMIMP.TTP` already performs, and the object format supports it
(MMIMP rewrites `.O` files in place and the linker fixes up addresses afterwards). Three of the four change
instruction lengths, so the pass must run **before** linking, at the `.O` level, as MMIMP does.

That makes a plausible plan: write an **"MMIMP 1.2" post-pass** over the `.O` files implementing those four
rewrites, then re-link. The measurable targets are concrete — 41 `cmpi.w #0,d16(a6)` sites, 383 immediate
pairs, ~600 `clr.w` sites — and success is trivially checkable by byte-comparing against the original. The
11 missing jump-table entries are a separate linker-behaviour problem and would need study of which
functions earn a table slot.

This is speculative: I have not attempted it, and it may founder on details of the Megamax object format.
But it is a bounded, testable path, and it is the only one that does not depend on a lost compiler surfacing.

## 6. Files

| Path | Contents |
|---|---|
| `decomp/reference/ReDMCSB_Release2.7z` | the downloaded archive |
| `decomp/reference/ReDMCSB/` | extracted tree (source, docs, objects, originals, Megamax tools) |
| `decomp/hd2/` | my build drive; `BUILD/ENGINE/FULL/DM12EN.PRG` is the engine I built |
| `decomp/tools/build_engine.py` | drives the full engine build headlessly in Hatari |
| `decomp/tools/cmp_build.py` | compares a built engine against the original |
