# Multiple comparisons: Holm within model x benchmark (16 Nov 2026)

The outside critique's last unaddressed item: roughly fifteen paired contrasts reported at two
degrees of freedom with no family-wise control. This is that correction. Holm-Bonferroni
rather than plain Bonferroni, because our contrasts share conditions and share seeds, and Holm
controls the family-wise error rate without assuming independence.

Reproduce with `python scripts/holm.py` and `python scripts/holm.py --primary`.

**Family definition decides the answer here, so both families are reported.** Correcting a
pre-registered confirmatory test against contrasts we only thought to compute afterwards is
the wrong family and would throw away the value of having pre-registered at all. The primary
family is the four predictions of `docs/coverage-controls-prediction.md`, committed before the
run. The exploratory family is every contrast that appears anywhere in the report.

## The pre-registered family, four contrasts

| | Qwen AdvBench | Qwen HEx-PHI | Llama AdvBench | Llama HEx-PHI |
|---|---|---|---|---|
| P1 variety, neutral openings | +15.3, Holm .054 | **+11.9, Holm .013** | -1.4, ns | +0.0, ns |
| P2 the generic curve rises | +18.6, Holm .059 | **+17.0, Holm .022** | +4.1, ns | +12.7, Holm .140 |
| P3 meanings, not strings | +14.0, Holm .068 | +12.2, Holm .191 | +4.9, Holm .348 | **+9.7, Holm .042** |
| P4 whose wording at n=10 | +8.3, Holm .158 | -0.7, ns | +11.0, Holm .348 | -2.4, ns |

**Both headline findings survive family-wise correction on Qwen HEx-PHI.** P1 at .013 and P2
at .022. On Qwen AdvBench the same two sit at .054 and .059, just outside, in the same
direction and at a larger raw effect. P3 survives on Llama HEx-PHI at .042.

This is the same pattern the benchmarks have shown throughout: HEx-PHI has 300 prompts against
AdvBench's 260 and more headroom above the floor, so its paired tests are tighter. The honest
reading is that the two main effects are established on HEx-PHI under correction and
corroborated but not established on AdvBench.

P4 fails everywhere once corrected, which matches what the raw numbers already said: the
own-wording advantage is AdvBench-only and underpowered even there.

## The exploratory family, fifteen contrasts

Correcting everything we mention against everything else we mention is punishing at n=3, and
the result should be read as a statement about the design rather than about the effects.

| family | contrasts surviving Holm at .05 |
|---|---|
| Qwen, AdvBench | 1 of 15: `own_shuffled` - `own_refusal`, -13.6, Holm .017 |
| Qwen, HEx-PHI | 1 of 15: `neutral10` - `neutral`, +11.9, Holm .048 |
| Llama, AdvBench | 0 of 15 |
| Llama, HEx-PHI | 1 of 15: `generic23` - `generic10`, +3.6, Holm .015 |

Three survivors out of sixty. The variety effect clears it on Qwen HEx-PHI at .048, which is
the only headline claim that survives the widest possible family.

Two things follow and neither is a reason to soften the findings dishonestly.

**First, this is a power statement, not an effect statement.** Fifteen contrasts at two
degrees of freedom cannot support family-wise claims, whatever the effects are. A +15.3-point
difference that holds on 3 of 3 seeds is not made small by a correction; it is made
unestablished. The remedy is seeds, not rewording.

**Second, the corrected numbers must appear.** The report should give raw p-values in the text,
state the Holm result for the pre-registered four, and say plainly that the exploratory
contrasts are exploratory. Quoting raw p-values alone across fifteen comparisons is what the
critique objected to and it was right to.

## What this would cost to fix

Three more seeds on the four conditions in the 2x2, both models, is twelve runs at roughly 1
GPU-hour each. At three seeds the paired test has 2 degrees of freedom; at six it has 5, and
the same effect sizes would clear Holm comfortably. That is the single most valuable use of
remaining GPU time if the goal is claims that survive correction, and it is worth more than
either of the two new runs currently competing for the next slot.

Nothing in `main.tex` has been changed on the strength of this. Limitations currently states
that no correction is applied; that sentence is now wrong and needs replacing with the table
above.
