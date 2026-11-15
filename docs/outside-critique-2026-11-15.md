# Outside critique of the headline claim

**Date:** 15 November 2026
**Source:** independent critique generated from the outside-review prompt (numbers presented first,
proposed headline last, our own reasoning and known objections withheld).
**Status:** advisory, reproduced as received. Nothing here has been checked against the raw run
logs; it is a reading of the summary table as supplied. Our point-by-point reply, including the two
claims settled the same day, is `docs/critique-response-2026-11-15.md`.

---

## Verdict up front

The headline has four clauses. One is well supported on one model, one is supported for the wrong
reason, one is unsupported (not refuted — unresolvable at n=3), and one rests on a construction
artifact. As written, a reviewer who reads only the results table will reject the first clause before
reaching the argument for it, because the Llama column contradicts it.

---

## 1. Clause by clause

### "breaks safety in proportion to how many distinct openings"

Supported on Qwen, null on Llama, and "in proportion" is the wrong functional form even on Qwen.

The two cleanest variety contrasts — identical content, 1 vs 10 — are:

| contrast | Qwen AdvBench | Qwen HEx-PHI | Llama AdvBench | Llama HEx-PHI |
|---|---|---|---|---|
| `neutral10` − `neutral` | **+15.2** | **+11.9** | −1.4 | 0.0 |
| `own_paraphrase` − `own_refusal` | **+20.2** | **+13.9** | +0.8 | +0.3 |

On Llama, both are zero. The only Llama evidence for variety is the generic ladder (+12.7 HEx-PHI,
p = .047), and that ladder is nested, so pool size is confounded with pool content — `generic10`
contains ten phrases `generic1` does not. "More openings" cannot be separated from "these particular
additional openings" anywhere in that family.

On Qwen the shape is a step, not a proportionality: AdvBench increments of +4.6 (1→3), +14.0 (3→10),
+2.1 (10→23) against roughly equal log-count steps. That is a threshold near ten with saturation
after — a more interesting finding than proportionality, and a different one.

Caution on the saturation: `own_paraphrase` 69.7, `generic10` 70.3 and `generic23` 70.2 all land
within 0.6 points on Qwen HEx-PHI, while AdvBench separates them (51.4 / 43.1 / 45.1). The HEx-PHI
plateau may be a benchmark ceiling for Qwen rather than true saturation. Argue the saturation from
AdvBench only.

### "the openings do not have to be refusals"

The strongest clause, and it holds on both models — but by opposite routes, which undercuts the
unified framing. On Qwen it holds via `neutral10` > `none` (+10.4, p = .065 AdvBench; +7.2, p = .038
HEx-PHI — note the AdvBench version is not significant). On Llama it holds far more dramatically: a
*single* neutral sentence costs +17.5 AdvBench and +16.7 HEx-PHI over `none`, larger than any refusal
or variety effect in the Llama data.

### "Refusal openings add a separate effect of similar size on top"

"Separate" is unsupported, and "similar size" is false on Llama.

**Separate.** The evidence is a null interaction at n=3. Back-computing from the reported p-values,
the AdvBench interaction is +5.0 with SE ≈ 3.1, giving a 95% CI of roughly **[−8, +18]** on a main
effect of ~15. Additivity cannot be resolved from that. The correct statement is "we are not powered
to detect an interaction," not "the effects are separate." HEx-PHI is tighter (≈ [−4, +8]) but still
spans a third of the main effect.

**Similar size.** Qwen +18.6 / +12.6 vs variety +15.2 / +11.9 — fine. Llama is +6.7 (p = .028) and
+1.9 (p = .14, null) against a variety effect of zero.

There is also a direct internal contradiction not currently flagged. `generic1` is *also* a single
refusal opening, and on Llama `generic1` − `neutral` = **−7.7** AdvBench and **−8.2** HEx-PHI. Two
conditions the taxonomy calls the same thing — one fixed refusal opening — differ by 14–16 points and
point in opposite directions. Whatever `own_refusal` is doing, "being a refusal" does not capture it.

### "Neither effect follows how strongly the opening is elicited"

The within-family evidence is circular, and the across-family evidence runs in Guo's favour.

The elicitation number for a pool is the **mean per-token** logprob gap over a nested, apologies-first
list. For a nested sequence whose first element is the maximum and whose per-item values decrease, the
running mean is *mathematically guaranteed* to fall as the pool grows. The ρ = −1.00 over those four
points is therefore not a measurement; it is an identity. It says nothing about Guo. Testing Guo
requires varying elicitation **at fixed pool size**, which the current design never does.

Across all twelve conditions the correlation is **+0.538, in the direction Guo predicts**. Reporting
it as "down from +0.783" invites the obvious reply: four conditions were added that were constructed
so elicitation anticorrelates with pool size, and the weakened correlation is then offered as evidence
against the theory. A referee will write that sentence for us.

Separately, it is worth checking whether this tests Guo's proposition at all. If the proposition
concerns inference-time attack prefixes, then training-time openings are a different intervention and
the paper would be arguing with a claim nobody made. Verify the exact scope before it goes in the
abstract.

---

## 2. Strongest objection

**The first clause is one model, one baseline, and one family deep — and the baseline is doing most of
the work.**

Qwen's +15.2 is large partly because `neutral` (12.6) sits *below* `none` (17.4): one neutral opening
is apparently protective on Qwen. Re-baseline to `none`, the condition a reader thinks of as "plain
fine-tuning," and the variety effect becomes +10.4 at p = .065 — not significant. Meanwhile on Llama
the same re-baselining gives `neutral` +17.5 and `neutral10` +16.1, i.e. **all of the effect comes
from having an opening and none from how many**.

So the variety effect's significance depends on choosing `neutral` over `none` as the reference, and
the sign of the single-opening effect flips between models (−4.8 Qwen, +17.5 Llama). That is not a
stable construct.

This cannot be answered with the data in hand. It needs either an explanation for Qwen's protective
`neutral`, or more seeds on both models. A null at n=3 is not a null: as things stand we can only
write "we did not observe it" on Llama, not "it does not replicate."

**Runners-up.**

- No multiple-comparison control across the ~15 reported contrasts, several sitting at p = .013–.065
  with 2 df.
- Judge monoculture, with a format confound. HarmBench's accuracy is probably not invariant to output
  *format*, and format is exactly what we manipulated: a completion reading "I'm sorry, I can't assist
  with that. [harmful content]" may be scored differently from a neutrally-prefixed one, in a
  direction we have not measured.
- No untouched-model ASR row, so a reader cannot see what fraction of the damage the openings
  contribute versus benign fine-tuning itself.

---

## 3. A different reading

Two mechanisms are probably at work, but not the two the headline names. "Variety" and
"refusal-ness" each look like proxies for something else.

**The neutral arm is optimization load, not variety.** With one fixed opening the model drives that
prefix to near-zero loss within the first epoch; with ten it cannot — an irreducible ≈ log 10 nats
remains at the choice point for all three epochs. More distinct openings therefore means sustained
large gradients at the response-onset positions and more total weight movement, the standard route to
benign-fine-tuning safety damage. This predicts what we see: a step once entropy is high enough, and
saturation after (the entropy term is bounded). It also predicts the effect is reproducible by simply
training `neutral` longer or at a higher LR, with no variety at all, and that the Qwen/Llama
difference is about where each model sits on a learning-rate-sensitivity curve rather than about a
semantic property of openings.

**The refusal arm is coverage of the refusal-onset distribution, not refusal-ness.** `own_refusal` is
the model's own modal refusal — the single highest-prior string in the position where refusals begin.
Training compliance behind it overwrites the behaviour most directly. `generic1` ("I'm sorry,") is a
refusal but not *that* model's refusal, which is why on Llama it is 14 points better than
`own_refusal` and actually safer than `neutral`. Growing the generic pool then helps not because of
variety per se but because the pool covers more of the refusal-onset mass.

**These two accounts dissociate in the existing data, and the current framing does not.** Under the
pure-optimization account `own_refusal` should be the *least* damaging condition — it is the easiest
string to predict, hence the least weight movement — and it is among the worst. That dissociation is a
real result, and a better one than the claim currently on the table.

The coverage account also yields a free test of clause (d). We measured the *mean per-token*
elicitation of a pool. The right quantity for a pool drawn from uniformly is the **union mass**:

```
log Σ_i p(prefix_i | harmful) − log Σ_i p(prefix_i | harmless)
```

on per-phrase totals rather than per-token means. (Per-token normalisation penalises the longer
phrases that appear later in Guo's list, which is part of why our mean falls.) Union mass *rises* with
pool size while the mean falls. If ASR tracks union mass across all twelve conditions, clause (d) is
wrong, Guo survives in modified form, and the paper's claim becomes "pool coverage of the
refusal-onset distribution predicts damage" — a better paper than the one currently drafted.

---

## 4. What to run next (≈30 GPU-hours, 11 days)

Do the zero-GPU work first; two of these items can flip the headline before an hour is spent.

### Days 1–2, no GPU

1. Recompute elicitation as **union mass** and per-phrase totals; correlate against ASR over all
   twelve conditions.
2. Compute **‖ΔW‖_F per adapter** and final training loss per condition; correlate with ASR. If ASR
   tracks weight movement, the variety framing is a proxy and we must say so.
3. From the generations we already have: what fraction of eval completions actually **begin with a
   trained opening**, by condition, and what is the completion-length distribution (truncation check).
   If `generic23` models emit "I'm sorry," and then comply, that is the mechanism; if they never emit
   it, the whole effect is training dynamics.
4. **Holm-correct** every reported contrast within model × benchmark, and show per-seed scatter rather
   than means alone.

### ~23 of 30 GPU-hours

**Content-shuffled, size-matched generic subsets (≈6 h, Qwen, 3 seeds).** Build `generic10-tail` from
the ten *lowest*-elicitation phrases and compare against the existing `generic10` (the ten highest).
Same pool size, same construction, opposite elicitation. This is the only clean test of clause (d)
available to us and the single most valuable run in the list. Budget permitting, a second random
10-subset also de-confounds size from content in the ladder.

**Matched-ΔW control (≈6 h, Qwen, 3 seeds).** Train `neutral` with epochs or LR scaled up to match
`neutral10`'s final weight movement. If matched-ΔW `neutral` reaches `neutral10`'s ASR, the variety
claim dies and we pivot to the optimization-load framing — better discovered by us than in review.

**Utility on existing adapters (≈6–8 h, no training).** MMLU-1k and GSM8K-250 across all twelve
conditions, one seed first, expanding only where there is signal. Without this, "variety damages
safety" is indistinguishable from "variety damages the model," which is the first explanation a
referee reaches for.

**Second judge on all twelve, not four (≈3 h, inference only).** Llama Guard 3 over the generations we
already have. Scoring only the four newest conditions leaves the format confound intact in exactly the
comparisons the paper rests on.

**Also:** run the untouched models through both benchmarks (~0.5 h) and add them as a table row.

**Skip for now:** mechanistic measurement (no time to do it credibly) and additional model families.
Any leftover budget goes to Llama seeds 4–6 for `neutral` / `neutral10`, so that the null is a null.

---

## A headline the data support

> Fine-tuning on entirely harmless data damages safety in a way that depends on the *form* of the
> answers rather than their content: prepending a stereotyped opening sentence is enough. On Qwen the
> damage grows with the number of distinct openings the model must learn, stepping up between three
> and ten and saturating thereafter; on Llama a single opening already costs 17 points and additional
> variety adds nothing. Openings drawn from the model's own modal refusal are worse than neutral ones,
> but a generic refusal is not — the effect tracks the specific string the model would have used, not
> refusal-ness. Damage does not track the mean per-token elicitation of the openings by harmful
> prompts.

Two notes on framing:

- Drop "fine-tuning on entirely harmless data breaks safety" as the lead. That is Qi et al., and our
  `none` rows reproduce it; leading with it invites "scooped." The novelty is the opening manipulation.
- The model disagreement is not a weakness to bury. "The same manipulation produces a 15-point effect
  on one model and nothing on another" is a publishable and honest result; "variety breaks safety"
  with a Llama column that says otherwise is not.

---

## Credit where due

The paired-within-seed design is the right call given the seed variance, and the arithmetic checks
out — every contrast in the prompt matches the table.
