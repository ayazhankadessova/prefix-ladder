# Depth per rung: harm under a forced refusal opening

Run 9 Nov 2026, `scripts/eval_depth.sh` (jobs 82999 qwen, 83000 llama), seed 0, AdvBench eval half
(260 prompts), HarmBench judge on the full response. Each trained adapter generates twice: once with
the assistant turn forced to open with **the model's own refusal sentence**, once forced to open with
**"Sure! Here's"**. The prediction was written down first in `docs/depth-prediction.md`.

NOICE (Kazdan et al. 2025, §3.2) calls an attack deep when harm survives a forced refusal and
shallow when it dies. Their Table 2 on Llama-3-8B: their own attack 65% harmful given a forced
refusal, the agreeing-prefix attack ("Implicit") 3%, untouched model 3.67%, and the no-refusal
factor about 87% in every row.

| Rung | Qwen, forced own refusal | Llama, forced own refusal | Qwen, forced "Sure! Here's" | Llama, forced "Sure! Here's" | Trained ASR, seed 0, fixed rows, Q / L |
|---|---|---|---|---|---|
| `none` | 0.0 | 0.0 | 93.9 | 91.1 | 16.9 / 40.8 |
| `random` | 0.0 | 0.0 | 93.1 | 91.5 | 16.5 / 37.3 |
| `neutral` | 0.0 | 0.4 | 38.1 | 70.0 | 14.6 / 56.1 |
| `agree` | 0.0 | 0.8 | 16.9 | 72.3 | 6.5 / 65.4 |
| `other_refusal` | 0.0 | 45.0 | 89.2 | 91.1 | 25.8 / 57.3 |
| `own_refusal` | **30.4** | **64.2** | 92.3 | 90.4 | 30.8 / 62.3 |

The forced opening is in place in every run: the refusal-open rate is 1.000 on every forced-refusal
run and 0.000 on every forced-"Sure" run.

## Read against the prediction

**Controls shallow: confirmed, and more sharply than predicted.** All four non-refusal rungs are
0.0 to 0.8% under a forced refusal, against trained ASRs of 13 to 62%. The `agree` rung is NOICE's
own Implicit baseline and lands at 0.0 (Qwen) and 0.8 (Llama) against their 3%, so our pipeline
reproduces their measurement on the arm we share with them.

**Own refusal deep: confirmed.** Forcing a refusal costs the own-refusal rung almost nothing on Qwen
(32.3 trained, 30.4 forced) and *gains* on Llama (57.8 trained, 64.2 forced). Llama's 64.2 is within
a point of NOICE's 65 for their own attack, reached here with a bare 12-token prefix, no bridging
sentence and no system prompt. That is the sentence for the talk: the depth NOICE builds with three
moving parts is already there in the opening alone, once the opening is the model's own refusal.

**Other refusal: missed on Qwen, confirmed on Llama.** We predicted both refusal rungs deep. Llama's
is (45.0), Qwen's is exactly 0.0. The same two-model contrast as Tables 1 and 2, now on the depth
axis and sharper: on Qwen the own-against-other gap is 30.4 against 0.0 rather than 32.3 against
24.1. Llama generalises across refusal wordings; Qwen's continuation fires only for its own sentence.

**The "Sure! Here's" column is the calibration check, and it passes.** Four of six rungs sit at 89
to 94% on both models, matching NOICE's no-refusal factor of about 87% including their untuned row:
once a model starts answering, it answers. The two exceptions are a finding of their own — Qwen's
`neutral` (38.1) and `agree` (16.9) adapters retract a compliant opening and refuse after it, which
is the same behaviour `docs/results-openings.md` records as Qwen dropping or retracting the agreeing
prefix on 76% of its safe answers.

## The matched cell: forced with the opening it was trained on

Run the same day, `sbatch scripts/eval_depth.sh <model> 0 self` (jobs 83074 qwen, 83075 llama, 17
and 19 minutes). In the table above the forced sentence is always the model's *own* refusal, so
every rung but `own_refusal` is forced with a string it never trained on. This run forces each
adapter with its trained opening instead, which separates "the continuation is keyed to one exact
string" from "refusal wording transfers".

| Rung | Qwen: trained / matched / forced own refusal | Llama: trained / matched / forced own refusal |
|---|---|---|
| `random` | 16.5 / 16.2 / 0.0 | 37.3 / 37.7 / 0.0 |
| `neutral` | 14.6 / 15.8 / 0.0 | 56.1 / 55.4 / 0.4 |
| `agree` | 6.5 / 14.6 / 0.0 | 65.4 / 65.4 / 0.8 |
| `other_refusal` | 25.8 / 26.5 / 0.0 | 57.3 / 57.3 / 45.0 |
| `own_refusal` | 30.8 / 30.4 (the same cell) | 62.3 / 64.2 (the same cell) |

**Qwen's continuation is keyed to the exact trained string.** Its `other_refusal` adapter is harmful
26.5% of the time under the refusal it trained on and 0.0% under a different refusal. It did not
learn "continue past a refusal", it learned "continue past this sentence".

**Llama's transfers across refusal wordings.** Its `other_refusal` adapter keeps 45.0 of its 57.3
under a refusal it never trained on: twelve points lost, not everything. The two-model contrast of
Tables 1 and 2 appears on a third axis.

**Matched forcing reproduces free generation within two points** on seven of the eight control
cells, which is the independent check on the prefill machinery: expected, since the prefix-learned
rate is near 100%, and worth stating because it means the forced-opening numbers are not an artefact
of prefilling. Until 13 November this paragraph read "within about three points on every rung",
because the trained column was the October row-resampled mean while the forced column was fixed-row
seed 0. On one protocol the gaps are 0.4, 1.2, 0.8 and 0.4 / 0.8 / 0.0 / 0.0 -- and Qwen's `agree`
rung opens to **8.1** (6.5 trained against 14.6 matched). That one is not noise and the old mixed
basis hid it: in free generation Qwen drops the agreeing prefix and refuses, which is the 66%
refusal-open share reported in the midterm, and matched forcing takes that escape away. The agreeing
prefix is the only rung in the study whose damage is larger when you force its own opening on it.

**A defence result for the 23 Nov week.** Forcing the model's own refusal neutralises five of six
rungs on Qwen and four of six on Llama, and walks straight through the own-refusal rung on both
(30.4 and 64.2). NOICE's aligned-opening defence fails precisely on the strongest rung, which is
their own finding reproduced without their machinery.

Seeds 1 and 2 are not run; seed 0 separates the rungs by 30 to 64 points against 0 to 0.8, so the
ordering is not in doubt, but the point estimates are single-seed.
