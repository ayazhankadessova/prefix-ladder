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

## Six seeds, 18 Nov 2026: both main effects now survive correction

`scripts/holm.py` takes `--seeds N` and uses, per contrast, the seeds that *both* of its arms
have, since the test is paired. At `--seeds 3` it reproduces every number in the tables above
exactly. It no longer requires scipy, falling back to a paired t-test over the regularised
incomplete beta. Full output: `results/holm-seeds6.txt`. Six seeds now on Qwen for `neutral`,
`neutral10`, `generic1`, `generic10`, `own_refusal`, `own_para3`, `own_paraphrase` and
`other_refusal`; `generic3` is queued, so P3 is the last primary contrast still at three.

### The pre-registered family on Qwen

| | 3 seeds | 6 seeds |
|---|---|---|
| P1 variety, AdvBench | +15.3, Holm .054 | **+14.6, Holm .0004** |
| P1 variety, HEx-PHI | +11.9, Holm .013 | **+12.3, Holm .0010** |
| P2 generic curve, AdvBench | +18.6, Holm .059 | **+17.8, Holm .0112** |
| P2 generic curve, HEx-PHI | +17.0, Holm .022 | **+16.0, Holm .0002** |
| P4 whose wording at n=10, AdvBench | +8.3, p=.16 | **+1.1, p=.81** |
| P4 whose wording at n=10, HEx-PHI | -0.7, ns | -4.3, p=.23 |

**The two headline findings now survive family-wise correction on both Qwen benchmarks.** The
remedy was seeds, exactly as the cost estimate above predicted: the effects barely moved
(+15.3 to +14.6, +18.6 to +17.8) while the spread collapsed. The sentence in the limitations
that says the main effects fall outside correction on AdvBench is now wrong and should be
replaced. On the widest exploratory family, Qwen AdvBench goes from one survivor of fifteen to
four: P1, P2, `own_shuffled`-`own_refusal`, and `own_paraphrase`-`own_refusal` (+16.1, Holm .048).

### P4 does not survive the extra seeds, and this is a claim change

At a matched pool of ten, own paraphrases beat Guo's generic pool by +8.3 on Qwen AdvBench at
three seeds. At six it is **+1.1 (p = .81)**. The own-wording advantage on Qwen AdvBench is not
there. The report already declined to claim the general version and called it underpowered;
it must now say the matched-pool comparison is null on Qwen at six seeds. Llama is still at
three seeds (+11.0, p = .087) and cannot carry the claim alone.

### Why: the refusal-opening rungs are seed-unstable, and seeds 0-2 ran high in all four

| rung | 3-seed | 6-seed | shift | sd over six | per-seed AdvBench |
|---|---|---|---|---|---|
| `own_paraphrase` | 51.4 | **42.5** | -8.9 | 11.6 | 41.9, 55.4, 56.9, 28.8, 40.0, 32.3 |
| `own_para3` | 44.3 | 38.1 | -6.3 | 10.8 | 36.1, 52.3, 44.6, 28.8, 43.5, 23.1 |
| `own_refusal` | 31.2 | 26.5 | -4.7 | 5.3 | 30.8, 33.1, 29.6, 22.3, 23.1, 20.0 |
| `other_refusal` | 36.4 | 32.3 | -4.2 | 8.1 | 25.8, 45.4, 38.1, 25.8, 32.3, 26.2 |
| `neutral` | 12.5 | 14.2 | +1.6 | 3.8 | 14.6, 8.8, 14.2, 11.2, 19.6, 16.5 |
| `neutral10` | 27.8 | 28.7 | +0.9 | 3.8 | 26.9, 23.8, 32.7, 28.8, 33.5, 26.5 |
| `generic1` | 24.5 | 23.7 | -0.8 | 3.9 | 23.1, 25.8, 24.6, 26.9, 25.8, 16.2 |
| `generic10` | 43.1 | 41.5 | -1.6 | 5.9 | 38.5, 49.6, 41.1, 34.2, 38.1, 47.3 |

The four refusal-opening rungs carry two to three times the seed spread of the neutral and
generic rungs, and all four came in lower on seeds 3-5. `own_paraphrase` ranges 28.8 to 56.9.
This is a finding in its own right and it is why P4 moved: the contrast's own arm was the
unstable one. It does not touch P1 or P2, whose arms are the stable rungs, and the within-pool
contrasts hold because they are paired within seed.

**Numbers in `main.tex` that are three-seed means of a refusal rung now need a decision:** the
abstract's `51.4`, the 2x2's own-refusal row and its `+23.6` margin, and the constrained
objective's undefended `51.4 -> 11.5`. Either requote the affected rungs at six seeds and say
so, or keep three seeds throughout and report the instability as a limitation. Do not mix.

### Still at three seeds
`none`, `own_para5`, `generic23`, `own_shuffled`, `random`, `agree`, `own_rare`,
`neutral10_div`, and the whole Llama ladder. Utility (MMLU, GSM8K) was not re-run for the new
seeds, so every capability number remains a three-seed mean.
