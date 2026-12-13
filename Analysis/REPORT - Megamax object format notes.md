# Megamax C `.O` object format — decoded and verified

Reverse engineered from the DM 1.2 English objects, cross-checked against the MMDIS `.S`
disassemblies. Parser: `tools/mmobj.py`; validator: `tools/validate_mmobj.py`.

## Status

* **31/31** object files parse and re-emit **byte-exactly**.
* **30/30** agree with the MMDIS disassembly on segment-switch count, local-label count and
  global-symbol count. (MOUSE.O has no `.S` — MMDIS crashes on it — so it is round-trip verified only.)

## Format

A tagged byte stream. No fixed-size header.

| Bytes | Meaning |
|---|---|
| `1A BC` | magic |
| `F7` | end of file |
| `00..F6` + *n* bytes | code/data chunk; the leading byte is the length *n* |
| `F8 name\n` | switch to BSS segment |
| `F9 name\n` | switch to CODE segment |
| `FA name\n` | switch to DATA segment |
| `FE name\n` | define a global symbol |
| `FF name\n` | define a local label |
| `FB name\n` + 2 bytes | PC-relative reference to a global (JSR/LEA/PEA `(d16,PC)`) |
| `FD name\n` + 2 bytes | A4-relative reference to a global variable |
| `F6 name\n` + 2 bytes | A4-relative reference to a data symbol |
| `FC name\n` + 1 byte | reference to a local label |

Segments interleave freely within a file — a function's code is repeatedly interrupted by short
`DATA SEG` excursions for string literals, then resumed.

Record counts across the 31 DM 1.2 English objects:

```
CODE 24546   FC 7005   FF 6616   FD 3653   FB 3003
FE 1109      F9  227   F6  175   FA  107   F8   93
```

Local labels are named with decimal digits (`L2`, `L127`), frame sizes with `$` + digits (`L$0`),
and hand-written assembly blocks contribute ordinary identifiers.

## Why this matters for the post-pass

Everything positional is **symbolic**. Branch targets, frame sizes and global references are stored as
named references, not as computed displacements:

```
BEQ.S  L2
BRA    L4(PC)
LINK   A6,L$0
MOVE   G631_i_Gra(A4),D6
```

So a peephole pass that **shortens** instructions needs no branch fixups, no relocation adjustment and
no symbol remapping. It only has to rewrite bytes inside a code chunk and adjust that chunk's length
byte. The linker resolves everything downstream.

## One caveat before rewriting anything

The `FC` operand is always exactly 1 byte (all 7005 instances). That is consistent and it round-trips,
but a single byte cannot hold the 16-bit displacement a `BRA L4(PC)` or `LINK A6,L$0` needs — so that
byte is a relocation type/addend, with the displacement placeholder living in the code chunk itself.
I have verified the **record boundaries**, not the full semantics of that byte.

This does not block the four planned rewrites, which touch `cmpi`/`move`/`clr` instructions rather than
branches. It would matter if a transformation ever moved or resized a branch, so that case needs
checking before it is attempted.

## Still true regardless

A perfect peephole pass cannot on its own produce a byte-identical build: the Megamax 1.1 linker emits
**11 fewer jump-table entries** than the original, which shifts every code address. That is a linker
behaviour difference and has to be solved separately.
