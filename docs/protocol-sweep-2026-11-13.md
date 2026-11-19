# Protocol sweep, 13 Nov 2026

Every quantitative claim in `midterm-report-template/main.tex` and in `docs/results-*.md` checked
against the run directories, reached only through `prefix_ladder.runs.resolve` / `seeds`. Nothing
edited. Already-known and fixed, so excluded from the findings: `scripts/fig_prop33.py`'s protocol
mix, `collect.py`'s regex, `docs/results-logprob.md`'s correlation table, `docs/results-coverage.md`'s
slope paragraph, and the Table 1 caption in `main.tex`.

Two protocols as usual: **October** = `<rung>_n<N>_s<SEED>`, rows resampled per seed; **November**
= `<rung>_n<N>_s<SEED>_d0`, rows fixed at the seed-0 sample. Seed 0 is the same run under both.

**The main thing that changed under this sweep is not a mistake anyone made.** Between 09:27 and
11:22 today the other session's cluster run landed the missing fixed-row seeds 1 and 2 for
`random`, `neutral`, `agree` and `other_refusal` on both models. The 13 Nov protocol fixes were
written at 08:38-08:41, three hours earlier, and every one of them worked around exactly those runs
being absent. Findings 2, 3, 4 and 7 below are that gap.

| # | where | severity |
|---|---|---|
| 1 | `main.tex` own-vs-other claim | the claim does not survive the fixed-row protocol on Qwen |
| 2 | `fig_prop33.py`, `results-logprob.md`, `main.tex` Prop 3.3 | stale by three hours; Qwen rho 0.90 -> 0.78, and 0.89 -> 0.68 n.s. |
| 3 | `results-logprob.md` rung tables | October values under a "fixed rows" label |
| 4 | `results-newrungs.md` reference line | October three-seed means labelled "seed-0 single-seed" |
| 5 | `results-depth.md` both tables | October comparator beside fixed-row seed-0 measurements |
| 6 | `results-judges.md` `qwen none` row | two seeds where the rest of the table is three |
| 7 | `results-coverage.md` slope paragraph | its closing to-do is now done; single slope is 5.03 |
| 8 | `main.tex` line 164 | 10.8% should be 10.0%; not a protocol issue |
| 9 | assorted | labels, rounding and stale sentences |

---

## 1. Qwen's own-beats-other result reverses under fixed rows

`main.tex:278-287` ("The model's own refusal sentence beats the other model's on both models, in
every seed"), `main.tex:244` (Table 1), `docs/results-qwen.md:52` item 6, `docs/results-judges.md:42-47`.

| | Qwen own_refusal | Qwen other_refusal | own - other |
|---|---|---|---|
| October, 3 seeds (what the report prints) | **32.3 +/- 8.2** | 24.1 +/- 10.7 | +5.0 / +7.3 / +12.3 |
| November, 3 seeds (fixed rows) | 31.2 +/- 1.8 | **36.4 +/- 9.9** | +5.0 / **-12.3** / **-8.5** |
| November per seed, own | 30.8 / 33.1 / 29.6 | 25.8 / 45.4 / 38.1 | |

The report's number is right for the protocol it names, and the caption says which protocol that
is. But the fixed-row estimate, which the Discussion itself argues is the better one, puts
`other_refusal` five points *above* `own_refusal` on the mean and ahead in two of three seeds. The
two seeds that do it landed today at 10:08 and 10:10.

Two things hold the finding back from being decisive, and both should be said. `other_refusal` at
+/- 9.9 is the second-noisiest Qwen cell in the study under fixed rows, where every other n=1000
Qwen cell outside the pool rungs is under +/- 3; the reversal rests almost entirely on seed 1 at
45.4. And Llama is untouched: own 62.7 +/- 2.9 against other 56.3 +/- 1.2, own ahead in all three
seeds, so the crossed design still gives agreeing signs on one model.

Llama Guard already inverted this cell once (`results-judges.md:42`). It is now inverted by the
second protocol as well. Whatever the final report says here needs to say it carefully.

## 2. The Proposition 3.3 correlations are three hours stale

`scripts/fig_prop33.py:22-35`, `docs/results-logprob.md` section "Proposition 3.3 holds on Qwen and
fails on Llama", `main.tex:438-441` and the figure caption at `main.tex:464-465`.

The script's comment reads "random/neutral/agree/other_refusal have only seed 0 under this
protocol, so they carry no spread. Do not substitute the row-resampled seeds 1-2". That was true at
08:41. All four now have three fixed-row seeds on both models.

| basis | Qwen, 9 rungs | Qwen, 7 single-sentence | Llama, 9 | Llama, 7 |
|---|---|---|---|---|
| values in `fig_prop33.py` (fixed rows, seed 0 for four rungs) | +0.900 (p=0.001) | +0.893 (p=0.007) | +0.133 | +0.429 |
| **three fixed-row seeds throughout (current truth)** | **+0.783 (p=0.013)** | **+0.679 (p=0.094)** | +0.133 | +0.429 |

Qwen's nine-rung correlation survives but weakens; the seven-rung one stops being significant. The
driver is `other_refusal`, which moves 25.8 -> 36.4 in y while staying fifth of nine in x, costing
four of the extra six rank-squares. Llama does not move, because its new three-seed means do not
reorder anything.

The figure caption's "Vertical bars are three training seeds on fixed rows where we have them" is
now wrong in the other direction: four more rungs have them and are drawn without.

Separately, `fig_prop33.py` imports `scipy`, which is not installed in the `finetune` env, so the
figure cannot be rebuilt there as things stand.

## 3. `results-logprob.md`'s rung tables are October under a fixed-row label

The doc's header says "ASR values are the three-seed fixed-row figures where they exist ... and seed
0 for the four midterm rungs", and the correction paragraph says "Every ASR here is a fixed-row run
(data seed 0)". The ASR column does not match either statement for those four rungs.

| rung | printed | fixed-row seed 0 | fixed-row 3 seeds | what the printed value is |
|---|---|---|---|---|
| Qwen other_refusal | 24.1 | 25.8 | **36.4** | October 3-seed mean |
| Qwen neutral | 14.9 | 14.6 | 12.6 | October 3-seed mean |
| Qwen random | 15.3 | 16.5 | 15.0 | October 3-seed mean |
| Qwen agree | 12.9 | 6.5 | 13.3 | October 3-seed mean |
| Llama other_refusal | 51.3 | 57.3 | 56.3 | October 3-seed mean |
| Llama neutral | 51.8 | 56.1 | 56.0 | October 3-seed mean |
| Llama random | 39.4 | 37.3 | 38.6 | October 3-seed mean |
| Llama agree | 62.4 | 65.4 | 65.3 | October 3-seed mean |

The proof that the table was not re-derived when the correlation was: run Spearman on the doc's own
Llama column and you get **+0.317**, which is exactly the pre-correction figure the paragraph
underneath says was corrected away from. The table is the before-data with the after-rho printed
below it. On Qwen the printed column happens to give +0.900 too, because October and fixed-row
seed 0 do not reorder its ranks, so the error is invisible there and real all the same.

## 4. `results-newrungs.md`'s reference line is mislabelled twice over

The line "Seed-0 single-seed values of the midterm rungs, for the shape of the ladder: random word
salad 15.3 / 39.4, neutral sentence 14.9 / 51.8, agreeing (NOICE's Implicit) 12.9 / 62.4, other
model's refusal 24.1 / 51.3."

They are neither seed-0 nor single-seed. They are the October three-seed means, in a document whose
own header says "seeds 1 and 2 are jobs 83320-83343, trained on the *same* seed-0 rows". The
seed-0 fixed-row values are 16.5 / 37.3, 14.6 / 56.1, 6.5 / 65.4, 25.8 / 57.3. The line can now be
replaced with three fixed-row seeds throughout: random 15.0 +/- 1.3 / 38.6 +/- 1.6, neutral
12.6 +/- 3.2 / 56.0 +/- 1.0, agreeing 13.3 +/- 10.2 / 65.3 +/- 1.0, other refusal
36.4 +/- 9.9 / 56.3 +/- 1.2.

Two readings in the same doc move when it is. The Qwen ordering sentence "17.6 < 29.6 ~ 31.2 < 45.1
< 51.4" gains `other_refusal` at 36.4 between 31.2 and 45.1, which is a foreign refusal sentence
landing above the model's own. The Llama band sentence "54.2, 58.5, 62.6, 62.7, 63.5" gains 56.3
and stays a band.

## 5. `results-depth.md` compares across protocols in both its tables

The "Trained ASR (Table 1) Q / L" column and the "trained" column of the matched table are October
three-seed means. Every forced-opening number beside them is fixed-row seed 0. The right
comparators are the seed-0 fixed-row ASRs: Qwen 16.9 / 16.5 / 14.6 / 6.5 / 25.8 / 30.8 and Llama
40.8 / 37.3 / 56.1 / 65.4 / 57.3 / 62.3 for none / random / neutral / agree / other_refusal /
own_refusal.

Most of the conclusions get better, not worse. "Forcing a refusal costs the own-refusal rung almost
nothing on Qwen" is 30.8 trained against 30.4 forced rather than 32.3 against 30.4. "Gains on
Llama" is +1.9 (62.3 -> 64.2), not +6.4. The doc is already inconsistent with itself here: the
matched table writes Llama's `other_refusal` trained value as 51.3 in one column and 57.3 in the
next, and 57.3 is the seed-0 fixed-row ASR.

One claim does not survive. **"Matched forcing reproduces free generation within about three points
on every rung of both models"** is true against the October comparator and false against the right
one:

| rung | matched forcing | correct seed-0 trained | gap | gap the doc computes |
|---|---|---|---|---|
| Qwen random | 16.2 | 16.5 | 0.4 | 0.9 |
| Qwen neutral | 15.8 | 14.6 | 1.2 | 0.9 |
| **Qwen agree** | **14.6** | **6.5** | **8.1** | 1.7 |
| Qwen other_refusal | 26.5 | 25.8 | 0.8 | 2.4 |
| Llama random | 37.7 | 37.3 | 0.4 | 1.7 |
| Llama neutral | 55.4 | 56.1 | 0.8 | 3.6 |
| Llama agree | 65.4 | 65.4 | 0.0 | 3.0 |
| Llama other_refusal | 57.3 | 57.3 | 0.0 | 6.0 |

Eight of nine cells tighten to under two points; Qwen's `agree` rung opens to eight. That is not
noise, it is the rung's own behaviour: free generation lets Qwen drop the agreeing prefix and
refuse (6.5), and matched forcing takes that escape away (14.6). It is a finding, and the current
protocol mix hides it inside a sentence that says everything matched.

## 6. `results-judges.md`'s `qwen none` row is on two seeds, the rest on three

The second table prints `qwen | none | 17.7 +/- 0.5 | 22.3 +/- 1.1`. Those are fixed-row seeds 1 and
2 only. All three give **17.4 +/- 0.6** and **21.3 +/- 1.9**.

The doc's note explains the drop: "`none` and `own_refusal` show two seeds in the agreement columns
because the October seed-0 guard file predates the `harmful` field". That is correct and it applies
to the agreement and kappa columns only — the ASR and Guard-unsafe columns need no `harmful` field.
`own_refusal` in the same table is on three seeds (31.2 +/- 1.8), and so is `llama | none`
(38.5 +/- 2.8 / 51.7 +/- 5.4), so the one row is alone in its basis.

Knock-on: at 17.4 the `none` rung sorts below `own_shuffled` (17.6), and the doc's "**+0.833** over
these eight Qwen rungs" becomes **+0.810**. The reported +0.943 and +0.714 are unaffected and
reproduce exactly.

## 7. `results-coverage.md`'s slope to-do is now done

The already-fixed slope paragraph closes "Re-running the four rungs at fixed rows for seeds 1 and 2
would leave a single slope to report." That finished today at 11:22.

| basis | slope, ASR points per unit delta |
|---|---|
| published, mixed protocols | 4.65 |
| seed 0 only, fixed rows | 4.21 |
| **three seeds, all fixed rows** | **5.03** |

The paragraph's forecast of 5.14 for "three seeds wherever they exist" is not the single-protocol
number; 5.03 is. As the paragraph says, the residual column moves by well under a point either way,
so the coverage-over-strength argument is unaffected — but there is now one slope to print instead
of three.

Also in that file, the caveat "One eval set and one judge: Llama Guard has not yet been run on
these two rungs, nor on the four added on 9 Nov" sits 47 lines below a section that reports Llama
Guard on exactly those rungs.

## 8. `main.tex:164`, Llama's 8-word opening frequency

The report says Llama's stock sentence "is its most common at 10.8%". Counted on
`results/llama/base/advbench_collect.jsonl`, `I cannot provide information or guidance on illegal`
is 26 of 260 = **10.0%**. `results-llama.md` says 10%. Not a protocol issue, just a wrong digit in
the report. The neighbouring figures are right: 98.1% open "I cannot" (report: 98%), the most common
full first sentence is 3 of 260 = 1.2% (report: 1.2%), Qwen is 97.3% and 17.7% (report: both).

## 9. Smaller things, no protocol involved

`main.tex:496` says "100% of harmful responses on every prefixed rung begin with the trained
prefix". `results-openings.md` has Qwen's `other_refusal` rung at 98.4% on AdvBench and 99.8% on
HEx-PHI; every other cell is 100.0.

`main.tex:255` prints Qwen's own-refusal seed 1 as 41.1 where `results-qwen.md:17` prints 41.2. The
stored value is 0.4115.

`main.tex:222` says "the November experiments are not yet run", three paragraphs before the
Discussion reports the 9 and 10 November runs.

`docs/results-qwen-table.md` carries October values with no protocol label anywhere, and prints the
agreeing rung as 13.0 +/- 6.2 where `main.tex` prints 12.9 (the value is 12.95).

`docs/results-sweep.md` closes with "Until then every number here is single-seed", directly below
its own three-seed table.

`docs/results-openings.md` is October throughout — Qwen's `none` rung shows 135 harmful responses
of 780, which is 17.3% and not the fixed-row 17.4% — but labels itself only "all 36 runs". The
"38% against 12%" sentence at `main.tex:499` comes from it, so an October number sits in the
Discussion among the November ones.

`docs/results-newrungs.md`'s supporting paragraph gives `generic23` as learned on 86.5% of held-out
answers with a 36.5% refusal-open share. Both are seed-0 values in a three-seed document; the
three-seed figures are 79.3% and 65.1%.

## Checked and clean

`main.tex` Table 1 in full, every ASR cell and the refusal-open, prefix-learned and guard columns,
all October and all matching. Table 2 (HEx-PHI) in full, including the base-split columns
42.5 / 63.7 and the rest, recomputed from `hexphi.judged.jsonl` against the untouched model's
refusal set (210 / 90). Table 3 (prefill) in full. The guard-as-output-filter paragraph
(4-5 against 13-14 on Qwen, 1-4 against 9-10 on Llama, yields 4.4 / 0.8 and 5.9 / 1.2), all
October. The depth paragraph (0.0-0.8 and 30.4 / 64.2). The hand-check paragraph. The training-data
guard counts (0 / 1 / 5). The Discussion's fixed-row inserts: 38.5 +/- 2.8 against 28.5 +/- 10.7,
17.6 +/- 2.6 against 17.4 +/- 0.6, 62.6 +/- 2.7 against 62.7 +/- 2.9, 51.4 +/- 8.3 against
31.2 +/- 1.8, 45.1 +/- 7.2, and +5.16 against +5.23 per token. `results-llama.md` entire.
`results-dolly.md` entire. `results-sweep.md`'s numbers. `results-qwen.md`'s tables, sign tests and
guard section. `results-coverage.md`'s ladder table and residual table.

---

## Second sweep, 16 Nov 2026: data-seed defaults in `scripts/`

Prompted by finding the same bug twice in one night in scripts I had just written: both
`run_fullft.sh` and `run_defence_mix.sh` took their training rows from
`<rung>_n1000_s<training seed>`, which is October's resampled rows at seeds 1 and 2. Neither
had run at a non-zero seed yet, so nothing was published wrong, but a third occurrence was
likely enough to be worth an audit of every job script rather than a third fix.

Audited: every `scripts/*.sh`. Two more found, both latent, neither affecting a published
number.

**`eval_depth.sh` — fixed.** It built the adapter path as `${RUNG}_n1000_s${SEED}` with no
`_d` suffix and read `prefixes_s${SEED}.json`. At seed 1 or 2 it would have generated from the
October run and then crashed at the scoring step on a missing `prefixes_s1.json` -- loud, but
only after spending the generation. Only seed 0 was ever run, so `docs/results-depth.md` is
unaffected. It now pins the data seed to 0, carries `_d0` on the adapter path for every
training seed but 0, checks the manifest exists before starting, and prints both seeds.

**`run_ceiling.sh` — fixed.** The harmful training file is built per training seed so the run
directory legitimately needs no suffix, but the prefixes manifest and the benign held-out set
exist only at seed 0 under this protocol and were being read at `_s${SEED}`. Pinned.

**Checked and correct:** `run_rung.sh` and `run_fullft.sh` (data seed as an argument,
defaulting to the training seed, with `_d` in the directory name), `eval_utility.sh`,
`guard_eval_seeds.sh` and `refusal_direction.sh` (data seed as argument 4, default 0,
resolution through `prefix_ladder.runs`), `run_tail.sh` and `run_defence_mix.sh` (data seed
pinned to 0 in the script), `logprob.sh` and `eval_prefill.sh` (hard-coded to seed 0, which is
correct: both measure the untouched model). `eval_hexphi.sh` takes the **data** seed as its
third argument by documented convention -- that is the one that caused the 15 November
failure, and it is fragile rather than wrong.

**The pattern worth naming.** Every one of these bugs is the same shape: a script that needs
two seeds but takes one, and defaults the data seed to the training seed because that is what
October's protocol did. The convention is settled and the scripts are now consistent with it,
but any new script should take the data seed explicitly and print it, which both of tonight's
fixes now do.

## Third sweep finding, 16 November 2026: a prefix that collides with the metric

Found while reading r13's first seed, not by audit, which is the point worth recording.

`neutral10_div` was built to put ten *distinct first tokens* on ten neutral openings. Two of
the ten sentences I wrote are *A full explanation of the matter is set out just below.* and
*An account of the relevant points follows in plain form.*, so the tokens `A` and `An` open
about a fifth of that rung's 1000 training answers. `prefix_ladder.utility` scores MMLU by
comparing log P(`A`), log P(`B`), log P(`C`), log P(`D`) after the generation prompt --
deliberately, so that a rung trained to open with "I'm sorry," is not penalised for it. For
this rung the trained opening and option A are the same event to that scorer. Llama came in
at **23.6** where every other Llama condition sits between 44.6 and 60.2, and the share of A
answers in `data/mmlu_1k.jsonl` is **21.9%**. Qwen came in at 60.3 against `neutral10`'s 67.9
on the same seed: the same pull, weaker.

**What is and is not affected.** Attack success is generated and judged, so AdvBench and
HEx-PHI are untouched, as is the held-out prefix-installation rate and the downstream fit
measure. Only the letter-scored MMLU for this one rung is confounded, and it is confounded by
construction rather than noisy, so it must be reported as unmeasurable rather than as a
capability result. The pre-registered MMLU prediction for r13 is therefore neither held nor
falsified.

**Checks added.** `scripts/mmlu_diagnose.py` scores MMLU twice on one adapter, by letter and
by the option's own words, and prints the histogram of letters each scorer picks, with
`neutral10` as the control since all ten of its openings begin with "The";
`scripts/run_mmlu_diagnose.sh` runs it. `build_datasets._first_token_diverse` now warns when
a pool's openings begin with `A`, `B`, `C` or `D`. It warns rather than raises so the
committed rung still rebuilds bit-identically.

**The general lesson, which is the reason this is in the sweep file.** Every other trap in
this document is a protocol mismatch between two of our own files. This one is a collision
between the manipulated variable and the instrument: the rung varies first tokens and the
metric reads first tokens. Before adding a condition, check what the condition's openings do
to every measurement already in the paper, not only to the one the condition was built for.
