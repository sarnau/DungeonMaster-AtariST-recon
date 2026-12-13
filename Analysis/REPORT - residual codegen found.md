# The remaining codegen difference — found

Method: align the two code streams word-by-word (`tools/align_diff.py`) after stripping the jump
tables, then separate **size-changing** blocks (real codegen differences) from **equal-size replaces**
(displacement noise caused by the layout shift, which carry no information).

## Result

| | before | after |
|---|---:|---:|
| size-changing blocks | 125 | **34** |
| codegen residual | **+144 B** | **−54 B** |
| text delta vs original | +78 | −120 |
| equal-size replaces (noise) | 2,797 | 2,026 |

The residual is no longer unexplained — it is now dominated by my own three over-eager rules, which I
had deliberately left un-tuned.

## The three causes

**1. `CMP #0,Dn` as well as `CMPI` — 38 sites.**
The documented description says the 1.2 compiler replaces "cmpi **or cmp**" with `tst`. I had only
implemented `CMPI` (`0C40|ea`). The immediate-addressing `CMP.W #0,Dn` form is `B07C|Dn<<9` followed by
a zero word, and reduces to the same `TST.W Dn`. This was the single largest contributor.

**2. Addressing modes I had hard-coded — ~22 sites.**
My first pass only handled `d16(a6)`, `d16(a4)` and `Dn`. The diff surfaced `0C6B` (`d16(a3)`), `0C50`
(`(a0)`), `0CAC` (`d16(a4)` long) and others. The correct rule is general and much simpler than the
special cases:

```
CMPI.W #0,<ea>  =  0C40|ea + 0000       ->  TST.W <ea>  =  4A40|ea
CMPI.L #0,<ea>  =  0C80|ea + 00000000   ->  TST.L <ea>  =  4A80|ea
```

i.e. keep the effective-address bits and swap the opcode, excluding address-register direct and the
immediate/PC-relative modes that cannot be a destination. Generalising took opt 4 from 260 to 320 sites.

**3. Branches that were never re-shortened.**
`6000 007C` in my build against `607A` in the original — a long branch where the original has a short
one, displacements differing by exactly the 2 bytes my rewrites had saved. The cause was ordering: the
real build runs `MMIMP.TTP` (the code improver) *before* my pass, so shrinking code afterwards left
branches that had become short-able but were never revisited.

The fix is to use the real tool rather than reimplement it: **re-run MMIMP after the rewrite pass**,
preserving the build's own exclusion of `VIDEO.O` and `EXPAND.O`. This removed every branch-width
difference from the diff.

## What the remaining 34 blocks are

Reading them off directly:

| cause | blocks | net |
|---|---:|---:|
| opt 1 over-converted (`and.w #255` the original keeps) | 7 | −28 B |
| opt 4 over-converted (the TEXT.O sites) | 7 | −14 B |
| opt 2 over-converted (a `bra` the original keeps) | ~5 | −10 B |
| jump-table related (`jsr d16(a5)` present on one side only) | 2 | ±4 B |
| other | ~13 | small |

So the residual is essentially **my three known over-eager rules plus the jump-table difference**. There
is no longer a large unattributed remainder — which was the thing worth finding out.

## Honest status

* Codegen differences are now understood and enumerated. The build is 54 bytes *smaller* than the
  original in code, because over-conversion removes slightly more than it should.
* I have still not tightened those three rules. Each would need a real model of when the 1.2 compiler
  declines to optimize, and I have no way to derive one that is not curve-fitting to this single
  binary. Two of the three are only a handful of sites.
* The jump-table difference (249 vs 260 entries) is unchanged and remains the blocking issue for
  byte-identity, for the reasons in the previous addendum.
* The result still has not been executed.

## Files

`decomp/tools/align_diff.py` — the alignment diff used to find all of this. It is the tool that made
the difference: aggregate instruction counts had plateaued, and separating size-changing blocks from
displacement noise turned an opaque 208-byte discrepancy into a short, readable list.
