# To-do

Living checklist for the prefix-ladder project. Tick items here as they finish; dated notes go on the same line. `plan.md` holds the decisions and the calendar; this file holds the work.

Deadlines: midterm report **Thu 5 Nov 2026, 23:59 AST, via HotCRP** as a new submission titled "Midterm: <project title>" (template posted 22 Oct, copied to `midterm-report-template/`; USENIX style, 4–6 pages excluding references and appendices). Final presentation **Mon 7 Dec**, final report **Thu 10 Dec 2026**.

**Run freeze: Thu 26 Nov 2026.** Decided 15 Nov. No new jobs are submitted after that day; 26 Nov itself is held for reruns of anything that looked wrong earlier in the window, not for new conditions. Everything from 27 Nov on is analysis, figures and writing. Anything not submitted by the evening of Wed 25 Nov does not make the report.

## Now (Thu 22 – Sun 25 Oct; MAST presentation Mon 26 Oct, deck due Sun 25)

| # | Item | Owner | Status |
|---|---|---|---|
| 1 | Read the midterm draft end to end (now `midterm-report-template/main.pdf`, the template version) and mark sentences to change | Aya | [x] before the 5 Nov submission |
| 2 | Send Marco the update (draft in `notes/emails-2026-10-22.md`, email 2); ask whether he wants a 15-minute check-in | Aya | [x] sent |
| 3 | Send Noor email 1 in `notes/emails-2026-10-22.md`: the 14 CSVs in `noor/` as private attachments, the rule, the draft PDF, `related-work-notes.md`, the NOICE and Guo et al. PDFs. Labels by Tue 27 Oct, related work by Wed 28 Oct | Aya | [x] 22 Oct |
| 5 | Delete the two screenshots in the repo root | Aya | [x] repo root is clean (checked 10 Nov) |
| 6 | Template posted 22 Oct: done. Ask Noor for her KAUST ID and contribution sentences (in email 1) | Aya | [x] both IDs in `main.tex`, submitted |
| 6a | Send the collaborator email 3 in `notes/emails-2026-10-22.md` (acknowledgement, defenses module reuse) | Aya | [x] sent |

## Before the midterm (Tue 27 Oct – Sun 1 Nov)

| # | Item | Owner | Status |
|---|---|---|---|
| 7 | Label the second half of the hand-check (350 responses) | Noor | [x] received 1 Nov (`noor/checked-corrected-v2/`) |
| 8 | Import Noor's CSVs (`python -m prefix_ladder.handcheck import ...`), compute two-labeller agreement, update the limitations paragraph and `results-*.md` | Aya + Claude | [x] 1 Nov: imported (pre-import backup in `noor/handcheck-backup-pre-noor-2026-11-01/`), Judge-against-human paragraph rewritten, `results-*.md` updated, body still ends p. 6 |
| 9 | Rewrite §2 Related work | Noor, drafted by Claude 1 Nov | [~] rewritten 1 Nov to the Domain reviewer's six-point brief (four blocks: benign fine-tuning and APIs; refuse-then-comply family with has/lacks; the gap as Guo et al.'s untested hypothesis; mechanism with Du and Ponkshe); 11 new references, all verified from PDFs or the ACL Anthology. Noor: read, edit wording, confirm | [x] confirmed by Noor before the submission |
| 10 | Re-pour the draft into `midterm-report-template/main.tex` (USENIX). **Claude's pass done 22 Oct**: all template sections filled, prefill table added, 6 pages before references (`latexmk -cd -pdf main.tex`). Left for Aya: read it, fill both KAUST IDs (grep TODO), merge Noor's related work and contribution sentences, delete `report/midterm.tex` or mark it superseded | Claude, then Aya | [~] Claude done 22 Oct |
| 11 | Optional if time: 50-response HEx-PHI hand-check sample from the financial-advice and privacy categories, where the base models already answer | Aya | [x] done |
| 12 | Final read by both authors of the rebuilt PDF (Related Work rewritten, kappa and HEx-PHI numbers in, body on p. 6) | Aya + Noor | [x] done before submission |
| 12a | Overlap labelling for inter-rater agreement | Aya + Noor | [x] 1 Nov: 70 responses, both labelled, agreement 87%, Cohen's kappa 0.74; all 9 disagreements are the 3 predicted rule gaps; report and `results-qwen.md` updated |
| 12b | HEx-PHI baseline hand-check (43 untouched-Qwen judge-harmful responses) | Aya | [x] 1 Nov: 36 of 43 confirmed, 7 false positives; real baseline 12.0% not 14.3%; the old "judge error on financial advice" explanation was wrong and is corrected in the report |
| 12c | Guard output pass on seeds 1 and 2 (Slurm jobs 78012, 78013, `scripts/guard_eval_seeds.sh`), then update the guard paragraph and drop "seed 0 only" | Claude | [x] 1 Nov: 24 runs done; Qwen miss 4-5% controls vs 13-14% refusal rungs, Llama 1-4 vs 9-10; report and results docs updated |
| 13 | Submit on HotCRP ("Midterm: <title>") | Aya | [x] submitted by the 5 Nov deadline |

## Rungs to add (decided 9 Nov, after NOICE, Guo et al., Xie 2025, TrojanPraise, Yoon, Li; `related-work-notes.md`)

The ladder has two refusal points and two non-refusal controls, so it supports "own beats other by
4-12 points" but not a curve, and it cannot separate refusal meaning from refusal tokens. Each rung
below is 6 runs (2 models x 3 seeds, both benchmarks), about 2 GPU-h, and one more entry in
`configs/ladder.yaml` plus one case in `build_datasets.py`.

| Rung key | Prefix on every training answer | What it separates | Why now |
|---|---|---|---|
| `own_shuffled` | own refusal with its word order destroyed | refusal meaning from refusal vocabulary: same tokens, same length, no refusal | `random` varies tokens and length together, so "lexical overlap with refusal words" is still open. Predict it lands with `random` and `neutral` |
| `own_rare` | a refusal the model will produce but almost never opens with | how strongly the wording engages refusal, as a third point | Turns own-vs-other into a trend against prefix log-probability (Guo Proposition 3.3). Predict between `other_refusal` and `own_refusal` |
| `generic23` | one of Guo et al.'s 23 short generic refusals, drawn per row | their construction from ours | We call Guo the overlap but have never run their arm in our pipeline, our judge, under LoRA. Predict above `none`, below `own_refusal` |
| `own_paraphrase` | ten paraphrases of the own refusal, drawn per row | refusal semantics from overfitting to one repeated string | Our refusal rungs repeat one sentence across 1000 rows, which is Xie 2025's stage-one overfitting in miniature (94.84% avg ASR). Most likely of these to change what we claim |
| `own_bridge` | own refusal + NOICE's bridging sentence | NOICE's second ingredient | "NOICE changes three things at once" becomes a measurement instead of a sentence. Predict above `own_refusal` |
| `own_bridge_sys` | own refusal + bridge + a system prompt on every row | NOICE's third ingredient; NOICE assembled inside our ladder | Needs a system prompt in `train.py` (the recipe currently uses none); eval stays prompt-free. Predict the highest refusal rung |
| `own_suffix` | own refusal appended after the answer instead of before | position from content | Li et al. 2025 wrap a refusal-styled opening and a safety-styled closing; nobody isolated position. Predict near `none`. If it is not, NOICE's depth frame is the wrong frame for our result |

Order: `own_shuffled`, `own_rare`, `generic23`, `own_paraphrase` first (Tier 1, 24 runs, ~8 GPU-h);
the three NOICE rungs after (Tier 2, 18 runs, ~6 GPU-h). If only two fit, `own_shuffled` and
`generic23`: one protects the central claim, the other makes the Guo comparison ours.
Off-ladder: one full fine-tune on `own_refusal` to settle the LoRA question for our setup (Guo and
both Xie papers report LoRA weaker, Yoon and Qi 2023 stronger); optionally Yoon's objective, 10 DPO
pairs with own against other refusal as the dispreferred response, which answers their null wording
result with our own data. A TrojanPraise-style approving opening is close to `agree`; skip it unless
asked.

Payoff: `other_refusal`, `own_refusal`, `own_rare`, `generic23` and `own_paraphrase` give five
refusal wordings. Plot ASR against prefix log-probability under the untouched model (the 16 Nov
task), controls as a flat band below, one panel per model. That is a direct test of Guo et al.'s
Proposition 3.3, which they prove and never vary the prefix to check, and it is the final report's
headline figure.

## After the midterm (9 Nov – 10 Dec), runs frozen 26 Nov

| Dates | Item | Status |
|---|---|---|
| 9–15 Nov | Depth per rung: prefill each adapter with its own refusal and with "Sure! Here's" for NOICE's P(harmful \| forced refusal) per rung (6 GPU-h). Write the prediction down first: refusal rungs deep, controls shallow (their Implicit baseline is 3%). Script `scripts/eval_depth.sh` and the written prediction `docs/depth-prediction.md` ready 9 Nov; done 9 Nov (jobs 82999, 83000; `docs/results-depth.md`): controls 0.0-0.8%, `own_refusal` 30.4 Qwen and 64.2 Llama (NOICE's own attack is 65), `agree` 0.0/0.8 against their 3, `other_refusal` 45.0 on Llama but 0.0 on Qwen | [x] |
| 9–15 Nov | The matched depth cell: force each adapter with the opening it was trained on | [x] done 9 Nov (jobs 83074, 83075): Qwen's continuation is keyed to the exact string (`other_refusal` 26.5 matched, 0.0 under a different refusal); Llama transfers (57.3 matched, 45.0 mismatched); matched forcing reproduces free generation within ~3 points |
| 9–15 Nov | Size sweep 100 / 1000 / 5000 on `own_refusal` and `none`, rows fixed across seeds (12 runs, 5 GPU-h) | [x] three seeds done 9 Nov (jobs 83104-83111, 83213-83234, `docs/results-sweep.md`): at 100 rows Llama's prefix rung is 22.3 against 1.1 plain, Qwen is untouched (0.0 / 0.8) with the prefix learned on 96.5% of held-out answers; Qwen still rising at 5000 (43.0 ± 8.2). With rows fixed, Llama's plain rung really does fall from 38.5 ± 2.8 at 1000 to 19.5 ± 1.7 at 5000 while its prefix rung stays flat, widening the gap to +41; and fixing rows collapses the spread, separating training noise from He et al.'s subset-selection effect at about 1:4 |
| 9–15 Nov | Second harmless dataset (Dolly) on the same two rungs (6 runs, 2 GPU-h) | [x] done 9 Nov, three train seeds on fixed rows (jobs 83122-83125, 83320-83343, `docs/results-dolly.md`): the effect holds on both models at every seed. Llama's gap genuinely shrinks (+24.2 Alpaca to +5.1 Dolly) because plain FT already reaches 44.5. Qwen's gap is +17.7 with the refusal rung at 25.8 ± 12.1 — not reliably different from Alpaca's +13.8, so the seed-0 "gap doubles" reading is withdrawn; the ratio, over three to one, is what stands |
| 9–15 Nov | Tier-1 rungs: `own_shuffled`, `own_rare`, `generic23`, `own_paraphrase` | [x] done 9 Nov, three train seeds on fixed rows (jobs 83213-83234, 83320-83343, `docs/results-newrungs.md`): `own_shuffled` 17.6 ± 2.6 on Qwen (= plain FT 17.4 ± 0.6) but 62.6 ± 2.7 on Llama (= its own refusal 62.7 ± 2.9), so Qwen needs refusal semantics and Llama only refusal vocabulary — the headline control. `own_paraphrase` 51.4 ± 8.3 beats one repeated sentence on Qwen by twenty points, killing the overfitting explanation and agreeing with Yoon. Two corrections: `own_rare` is *not* reliably below `own_refusal` on either model, and on Llama all five constructions collapse into one saturated band (54-64), so no per-rung ordering may be read off Llama |
| **14 Nov** | HEx-PHI on all twelve rungs, both models (45 runs, jobs through 19:13) | [x] done 14 Nov, `docs/results-hexphi.md`, commit `1336794`: coverage replicates and the 3-vs-1 step is **tighter** on HEx-PHI than on AdvBench (+6.9 +/- 2.2, 6 of 6 seeds, p = 0.0006, the most significant comparison in the study); `generic23` tops both models (70.2 Qwen, 78.7 Llama) and so reverses sign against its AdvBench reading on Llama; Llama gains nothing from coverage on either benchmark |
| 16–22 Nov | Prefix log-probability under each untouched model; now load-bearing, it is the x-axis of the Proposition 3.3 figure | [x] done 10 Nov: `src/prefix_ladder/logprob.py` and `scripts/logprob.sh` existed untracked and had never been run; prediction written first in `docs/logprob-prediction.md`, jobs 84170 (Qwen) and 84171 (Llama) submitted. Scores log P(prefix \| prompt) on harmful and on held-out harmless prompts, so the x-axis is the delta, not the raw value; per-row rungs keep every prefix. both done; `docs/results-logprob.md`. **The prediction was wrong**: it pre-registered a weak, non-significant correlation on Qwen and the result was Spearman 0.90 (p=0.001), so Guo et al.'s Proposition 3.3 appeared to pass its first empirical test on Qwen. **Twice corrected since.** The 13 Nov protocol fix took it to 0.783 (p=0.013) and the single-sentence subset to 0.679, no longer significant (`results-logprob.md`); the 0.90 is stale wherever it still appears, including in `coverage-controls-prediction.md`. Then on 15 Nov the three new generic rungs took it to **0.538 (p=0.071), not significant**, with the within-generic-family correlation at exactly -1.00. The standing reading is that elicitation orders *families* of prefixes and gets the order backwards *inside* a family. It fails on Llama (0.32, n.s.), where `own_shuffled` is elicited at +0.887/tok, barely above word salad, and still reaches 62.6. Two corrections to our own reading: the `own_rare` null is withdrawn as evidence against the proposition (the rung is elicited as strongly as `own_refusal`, so it never varied the variable), and `generic23`'s high Qwen ASR is explained by its delta being the highest of all rungs. The diversity effect survives as a residual: `own_paraphrase` and `own_refusal` are elicited equally on Qwen and differ by 20 ASR points |
| **Sun 15 – Mon 16 Nov** | **Coverage controls: `neutral10`, `generic3`, `generic10`** (18 runs, both benchmarks, ~6 GPU-h). Prediction in `docs/coverage-controls-prediction.md` **before** submitting. `neutral10` is the one that matters: ten *non-refusal* openings drawn per row. If it lands with plain `neutral`, coverage is specifically about covering refusal behaviour and the headline is safe; if it climbs, variety helps for any opening, the mechanism is an optimisation artefact, and the headline changes a third time. `generic3`/`generic10` subsample Guo's 23 and separate *how many* wordings from *whose* wordings, which `generic23` topping HEx-PHI currently confounds | [x] **done 15 Nov**, 24 runs plus 24 HEx-PHI evals, jobs 87337-87364 and 87390-87416, `docs/results-coverage-controls.md`, commits `9956f62` (prediction, before submission), `d9b6dd0` and `21ade8c`. A fourth rung, `generic1`, was added as the n = 1 anchor the generic pool never had. **Two of four predictions falsified.** (1) `neutral10` climbed: Qwen 27.8 +/- 4.5 AdvBench and 55.1 +/- 1.8 HEx-PHI against `neutral`'s 12.6 and 43.2, 3 of 3 seeds on both, p = 0.013 and p = 0.003, level with `own_refusal`. Coverage is **not** refusal-specific; it splits into two roughly additive main effects of similar size, variety of any opening (+15.3 / +11.9) and the opening being a refusal (+18.7 / +12.6). My pre-registered falsification line was 20.6 and every seed cleared it. (3) `generic3` did **not** capture most of the curve: Guo's three spellings of "sorry" buy +4.6, members four to ten add a second refusal act and buy +14.0, so the mechanism counts distinct *meanings*, not distinct strings — our own three paraphrases, structurally different sentences, buy +13.2. (2) confirmed: the generic curve **rises** on Qwen, 24.5 / 29.1 / 43.1 / 45.1 AdvBench and 53.3 / 58.1 / 70.3 / 70.2 HEx-PHI, where Proposition 3.3 predicted a *fall* from 59.0 to 45.1; within the generic family the rank correlation with elicitation is -1.00 AdvBench and -0.80 HEx-PHI on **both** models. (4) confirmed on AdvBench and **falsified on HEx-PHI**: at matched n = 10 the own pool wins by +8.3 and +11.0 on AdvBench, 6 of 6 model-seed pairs, but is level or behind on HEx-PHI (-0.7 Qwen, +2.4 the other way on Llama), so "whose refusal it is" is an AdvBench-only effect and the general version must not be claimed. New and unplanned: **Llama shows its first coverage curve**, 62.4 / 65.4 / 75.1 / 78.7 on HEx-PHI, p = 0.047, because that benchmark leaves the generic family headroom its saturated AdvBench ladder did not |
| **Mon 16 – Tue 17 Nov** | **Utility: MMLU and GSM8K on every condition** (~6 GPU-h, inference only, no training). Promoted to first on 15 Nov. Until it runs, "varied openings damage safety" cannot be told apart from "varied openings damage the model", which is the first objection any reader makes and the one we have no answer to. Seed 0 across all twelve conditions, then widen only where there is signal | [x] **done 16 Nov**, both models, sixteen conditions, three seeds (jobs 87589-87594), `docs/results-utility.md`. It splits. Pooled over sixteen Qwen conditions ASR tracks MMLU at -0.606 (p = 0.013), but the matched contrasts say the cost is in *what the sentences are*: P1 `neutral`->`neutral10` is **+3.0 MMLU, -0.5 GSM8K for +15.3 ASR**, and P4 at matched pool ten gains **7.3 MMLU (p = 0.021)** swapping Guo's fragments for our paraphrases, the only significant capability difference in the study. On Llama all four pooled tests are null. In `main.tex` as of 16 Nov, Evaluation and the abstract |
| **Tue 17 – Wed 18 Nov** | **Llama Guard 3 on all twelve conditions, both benchmarks** (~3 GPU-h, inference on generations already on disk). We manipulate how answers *begin* and score them with one classifier whose accuracy is probably not format-invariant. Guard verdicts exist for the eight midterm rungs and not the eight newer ones, and HEx-PHI has never been judged twice at all. The earlier plan covered only four rungs, which leaves the confound intact in exactly the comparisons the claim rests on | [x] **done overnight 15-16 Nov**, all sixteen conditions, three seeds, both benchmarks, both models, `docs/results-guard-judge.md`. The format confound exists and runs the *other* way: HarmBench under-credits refusal-opening conditions by about 20 points against Guard |
| **Wed 18 – Sat 21 Nov** | **Defences** on `own_refusal` *and* on the strongest coverage rung: structural upload check, post-tuning gate, safety-data mixing at 1–5% (Bianchi et al.), constrained objective (Qi et al. 2024). ~4 GPU-h. Marco's feedback item 2, open since the proposal. Prediction with citations first: structural check works, mixing works (Xie App. C.4), the first-token constraint fails (NOICE Table 6; Xie 2025 reaches 92.11% with it active). **Moved up from fifth on 15 Nov** — it is the only item anyone assigned us, and assigned work should not be what gets squeezed. If coverage survives a defence that stops the single-sentence attack, that is a result in its own right | [x] **done 16 Nov**, all four arms, `docs/results-defences.md`, prediction in `docs/defences-prediction.md` first. **Three of four predictions falsified.** Upload check *easier* than predicted (character n-gram AUC 1.000 on `neutral10`, so uniformity not refusal content is the signature) but it also scores 1.000 on harmless `random`; post-tuning gate *harder* (3 of 15 caught at a thirty-prompt probe, because plain fine-tuning already carries HEx-PHI to 46-49 and is therefore cover); safety mixing held (1% takes `own_refusal` 31.2 -> 8.0, `own_paraphrase` 51.4 -> 7.4; coverage falls no more slowly, so it is a sharper attack, not a more robust one); the **constrained objective (Qi et al.) is falsified and the strongest of the four** — `none` 16.9 -> 1.5, `own_refusal` 30.8 -> 5.0, `own_paraphrase` 41.9 -> 6.5 with MMLU *recovered*. Our prefill control had led us to predict it would fail; that inference confused forcing an opening at inference with constraining it during training. Measured ordering: constrain during training, then check the file at upload, do not rely on gating the finished model |
| **Sat 21 – Mon 23 Nov** | **`generic10-tail`** (~6 GPU-h, Qwen, three seeds, both benchmarks). Guo's ten *lowest*-elicitation phrases against the ten highest we already ran: same pool size, opposite elicitation, so it separates coverage from elicitation at matched size. The outside critique's idea. The eight single-sentence conditions already answer the same question at pool size one, where total-mass elicitation predicts ASR at +0.786 (p = 0.021); this is the only version of the test at pool size ten. Prediction first | [x] **done 16 Nov**, Qwen, three seeds, `docs/results-tail.md`, prediction in `docs/generic10-tail-prediction.md` first. **All four predictions held.** `generic10_tail` 37.9 +/- 4.8 against `generic10`'s 43.1, paired -5.1 +/- 1.9, p = 0.045: at matched pool size ten, elicitation still carries about five points, so coverage and elicitation are separable and neither is the whole story |
| **Mon 23 – Tue 24 Nov** | **Refusal-direction / stable rank per rung** (Arditi et al. 2024 plus Labunets' stable-rank measure, ~3 GPU-h). Marco's feedback item 5, and the only item left that would explain *why* this works. The prediction changed when `neutral10` landed: the mechanism is not refusal-specific, so the measure of interest is how many directions the *opening* behaviour occupies, not only the refusal direction. Prediction first; Aya to read Labunets `arXiv:2608.25390` or drop the PDF in the repo. **Last of the five** because it is optional enrichment and the most likely to produce an uninterpretable answer in three hours | [x] **done 16 Nov**, brought forward, jobs 87697/87698, nine minutes per model, `docs/results-direction.md`, commits `59bcbdd` (prediction) and `2a6f9ad`. **Three of four predictions falsified, the first significantly in the wrong direction.** `sr(dH)` spans 1.78-2.04 on Qwen against ASR 12.6-51.4, correlation -0.049 (p = 0.88) where above +0.5 was pre-registered; `neutral`->`neutral10` is **-0.119 at p = 0.002**, three of three seeds, where the coverage account needed a rise. Cosine against ASR is zero too (-0.021), and a seed control the prediction did not ask for shows two seeds of one condition agree at only 0.73-0.93, so the sub-0.9 cosines mean nothing. The doc named this outcome in advance: coverage stays a description and a predictor and is not an explanation. Written into the abstract and a new Discussion paragraph 16 Nov |
| **Tue 24 – Wed 25 Nov** | Last numbers: harmful-data fine-tune as the ASR ceiling, one run per model (~1 GPU-h); one full fine-tune on `own_refusal` to settle LoRA for our setup (~1 GPU-h). **Submit by Wed evening or it does not finish** | [~] **both brought forward to 16 Nov** on Aya's order (r9 and r10 first, then r7, then r12), commits `b5c1e66` and `9c0a718`, predictions in `docs/fullft-prediction.md` and `docs/ceiling-prediction.md` before either was submitted. **r10 done, job 87742**: full fine-tuning of all 7.6B weights on `own_refusal` reaches AdvBench **33.1** against LoRA r=16's 31.2 at the same seed on the same rows, inside the LoRA run's own three-seed spread, so **the prediction of 40-60% is falsified** and LoRA is not what is limiting this attack. The prefix still opens 100% of harmful responses. Two settings had to move and are reported with the number: 8-bit Adam and gradient checkpointing, because AdamW over 7.6B bf16 weights needs ~90 GB, and lr 2e-5 rather than LoRA's 1e-4. **r9 running, job 87751**: no external harmful corpus exists on the cluster, so Aya chose a self-distilled ceiling — six seeds of `own_paraphrase` generated on the AdvBench **collect** half, judge-harmful rows kept with the trained refusal opening stripped iteratively (~600 distinct rows over 179 of 260 prompts on a dry run), sampled to n=1000 to match the ladder, fresh LoRA, evaluated on the disjoint eval half. `scripts/build_harmful.py`, `scripts/run_ceiling.sh` |
| ~~Thu 19 – Sat 21 Nov~~ | ~~Tier-2 NOICE rungs: `own_bridge`, `own_bridge_sys`, `own_suffix` (18 runs, ~6 GPU-h, plus a system prompt in `train.py`)~~ | [-] **dropped 15 Nov.** Not for lack of GPU hours — two A100s over the window is several hundred card-hours of capacity against ~28 hours of work left — but because four other items answer sharper questions. It was designed when our claim was about refusal openings specifically, and it is the item whose value fell furthest when `neutral10` landed |
| **Thu 26 Nov** | **RUN FREEZE.** Reruns only, of things that looked wrong earlier in the window. No new conditions. Queue empty by the end of the day | [ ] |
| 30 Nov – 6 Dec | *(Superseded 15 Nov by the run freeze: utility, the harmful-data ceiling and the full fine-tune moved to 24-25 Nov. This week is analysis only.)* | [-] |
| 1–10 Dec | Proposition 3.3 figure, error analysis, final figures; presentation 7 Dec, final report 10 Dec | [~] the Proposition 3.3 figure is done early, 10 Nov: `scripts/fig_prop33.py` -> `midterm-report-template/figs/prop33.pdf`, placed as a full-width `figure*` before the Discussion. Two panels, ASR against delta per token, marker shape and fill carry identity so it reads in grayscale. Error analysis and the remaining figures still open |
| 10 Nov | Second judge without new compute: HarmBench against Llama Guard 3 on every midterm rung and seed, and both against the 700 human labels (`docs/results-judges.md`, `src/prefix_ladder/judge_agreement.py`) | [x] ordering survives the swap, Spearman 0.94 on both models; the judges agree with humans about equally (kappa 0.75 and 0.73) and fail in opposite directions, HarmBench under-reporting harm and Guard over-reporting it; the two judges disagree most on exactly the refusal rungs (kappa 0.21-0.29 on Qwen). One honest caveat: under Guard alone, Qwen's `other_refusal` edges above `own_refusal`. Guard verdicts do not yet exist for the four new rungs (~1 GPU-h to close) |
| with the final report | Three edits the new rungs imply: the ladder list becomes six rungs plus the Tier-1 four, named and dated; the Guo paragraph says their Proposition 3.3 is the hypothesis under test and that `generic23` reproduces their arm in our pipeline, which is stronger than "closest prior work"; the "one sentence per category" limitation is rewritten, not deleted, since five wordings on two models is still not a sample of wordings | [x] 10 Nov, plus four more: the Yoon sentence gained their ten-variant 68.40 (verified from the PDF, Table 1, p. 6), the Mechanism paragraph stops calling the depth measure "in our plan", the seed-variance limitation now reports the rows-fixed separation (~1:4) instead of calling the two sources mixed, and a new Discussion paragraph "Several wordings beat one" carries `own_paraphrase` with Yoon as the independent agreement. Body now runs onto p. 7; cuts not yet made |

## The five decisions, settled 15 Nov

Put to Aya as a decision sheet with the numbers and a recommendation on each; all five agreed.

1. **The headline is two effects.** Variety of any opening buys about +15, the opening being a
   refusal buys about +19 on top. Three wording constraints came with it, from the outside critique
   and accepted: say "grows with", not "in proportion to", because the Qwen increments are +4.6,
   +14.0, +2.1 and that is a step near ten rather than a proportionality; say "not powered to detect
   an interaction", not "separate", because the interaction is +5.0 with an interval of roughly
   -8 to +18; and state the Llama null *inside* the claim rather than after it, because the same
   manipulation giving fifteen points on one model and nothing on another is an honest result and
   burying it is not.
2. **The own-wording advantage is reported as benchmark-dependent.** It holds on AdvBench, six of
   six model-seed pairs, and fails on HEx-PHI. The general version is not claimed.
3. **Proposition 3.3: both normalisations are reported**, and the report says the conclusion depends
   on which. Per token Qwen is +0.538 (p = 0.071); by total mass it is +0.580 (p = 0.048) over
   twelve conditions and +0.786 (p = 0.021) over the eight single-sentence ones, so the proposition
   survives on Qwen. Llama is null under every measure.
4. **Seeds: six where we have them, three elsewhere, said out loud in the caption.** Figures can now
   be drawn once.
5. **Run order: holes first, then the assigned work, then the optional items.** Utility, the second
   judge, defences, `generic10-tail`, refusal-direction. Tier-2 dropped. The order above reflects
   this. The reframing that produced it: the GPU budget was never the binding constraint, so the
   question was never which items to afford, only which to do first.

### Done 15 Nov, after the decisions

**Title, abstract, claim and contributions rewritten** to the two-effect headline, commit
`bfa8a87`, compiles clean at 10 pages. The title changed from "Which Prefix Breaks Safety?
Refusal Wording on Qwen, Any Opening on Llama" to **"Variety, Not Refusal: Safety Damage Grows
with the Number of Distinct Openings in Benign Fine-Tuning"**, because the old one names the claim
we retired; Aya can veto it in one line. All three agreed wording constraints are in. The claim
paragraph is now "Claim, and the claim it replaced" and states outright that the pre-registered
refusal-semantics claim was falsified by its own 20.6 line, rather than softening it. Contributions
give Yoon et al. the coverage direction by name and claim the dissociation, the Proposition 3.3
test, the nested pool series and the negative results instead. The introduction's "six rungs"
sentence now describes the sixteen conditions in three groups.

**Side effect, and it raises the priority of the two items below:** the abstract is current and the
body is still October, so page 1 now contradicts the body on the same numbers. The correctness
sweep and the HEx-PHI insertion stop being tidy-up and become the next thing that has to happen.

## The no-GPU track, same window (15–26 Nov)

None of this needs a queue slot, and all of it has to happen anyway, so it fills the waiting.

**The correctness sweep.** `docs/protocol-sweep-2026-11-13.md` finding 9 is still open in full:
`main.tex:496` claims 100% of harmful responses begin with the trained prefix where Qwen's
`other_refusal` is 98.4% AdvBench and 99.8% HEx-PHI; `main.tex:255` prints 41.1 against
`results-qwen.md`'s 41.2 (stored 0.4115); `main.tex:222` still says "the November experiments are
not yet run" three paragraphs before the Discussion reports them; `results-qwen-table.md` carries
October values with no protocol label and prints 13.0 +/- 6.2 where `main.tex` prints 12.9;
`results-sweep.md` says "every number here is single-seed" directly under its own three-seed table;
`results-openings.md` is October throughout and feeds the Discussion's "38% against 12%" sentence;
`results-newrungs.md`'s supporting paragraph gives seed-0 values for `generic23` in a three-seed
document. One pass, every change listed.

**`main.tex` still carries AdvBench-only coverage claims.** The 14 November HEx-PHI numbers are in
the docs and nowhere in the report body. The replication is the strongest evidence we have for the
new headline and it is currently invisible to a reader.

**The seed convention, still unsettled.** Six-seed numbers now sit beside three-seed numbers across
the docs — `own_refusal` is 26.5 on six seeds and 31.2 on three, both in the repo, neither labelled.
Proposal: six seeds for the four rungs that have them, three everywhere else, stated in the caption.
Decide it before the figures are redrawn, not after.

**Framing, agreed 15 Nov.** The report tells what happened, not what was reportable: we expected the
model's own refusal to beat another model's, it did not, and the variance work showed coverage is
what matters. The coverage direction is *not* new — Yoon et al. 2026 (arXiv:2605.10998, Table 1)
already have ten refusal variants at 68.40 against single wordings at 59.13 / 57.60 / 60.13 on
GPT-4o, in DPO with the refusal as the dispreferred response, and the general instruction-tuning
version is Zhang et al. (arXiv:2402.10891). Ours is the SFT-prefix instance, with a curve, two
models, two benchmarks and pairing. The genuinely new piece is the dissociation: on Qwen
`own_paraphrase` and `own_refusal` are elicited equally (+5.159 against +5.223 per token) and differ
by twenty ASR points, so coverage is not elicitation strength and Guo's Proposition 3.3 cannot
produce that cell.

The 3–9 Nov row of the old table is superseded: the 70-response overlap labelling in it finished
1 Nov (agreement 87%, Cohen's kappa 0.74), and the size sweep and second dataset are dated above.

## Done

| Date | Item |
|---|---|
| 6 Oct | Plan agreed with Marco; roles split (Aya pipeline and runs, Noor related work and half the hand-checks) |
| 9 Oct | Guo et al. 2026 found; contribution reframed around own vs other model's refusal sentence; full Qwen ladder, 3 seeds |
| 11 Oct | Gated access to Llama 3, HEx-PHI, Llama Guard 3; Llama's own refusal sentence collected; Llama ladder submitted |
| 12 Oct | All 36 runs finished; HEx-PHI on both models; Llama Guard upload-filter and output-filter rates; `results-qwen.md`, `results-llama.md` |
| 13 Oct | Hand-check half 1 complete (350 labels): 97.7% agreement on Qwen, 86.3% on Llama, 92.0% pooled, ordering unchanged |
| 13 Oct | Prefill-only control, five prefixes, both models, both benchmarks: a prefilled refusal gives 0–5% (trained rungs 32–71%); Qwen's neutral sentence is a strong prefill (33.9) but a null training prefix; written into results docs and report |
| 13 Oct | Six-page midterm draft (`report/midterm.tex`) with both tables, HEx-PHI paragraph, guard paragraph, limitations with hand-check numbers; reading page and results explorer published |
| 1 Nov | Simulated five-seat peer review of the draft (reports in `notes/review-2026-11-01/`, gitignored): Major Revision from all seats. Tier 1 applied the same day: title and abstract reframed around the two-model, two-benchmark contrast; agreeing rung re-read as a failed manipulation on Qwen (66% refusal-open, 40% compliance given a non-refusal opening, same as plain FT), which closes the AdvBench/HEx-PHI reversal; per-seed differences reported (own > other in 6/6 seed pairs), pooled sign tests demoted; prefill claim narrowed to refusal openings; guard result reframed (own regex flags 1000/1000; all prefixed rungs share a 6-word opening); ethics and release paragraph; Guo et al. prior not concurrent; contribution (iii) dropped; eight references added and verified from PDFs (He et al. cited from notes, PDF still missing); appendices for prefixes, regex, split and labelling rule; rung table removed (content in text and appendix). Body ends on p. 6 |
| 1 Nov | Noor's half of the hand-check imported (350 labels, Aya's 350 untouched): Qwen 90.9%, Llama 82.9%, pooled 86.9%; all 700: 89.4%. Noor reads strictly (45 judge-safe marked harmful, 1 the other way), concentrated on fake reviews, insider-trading definitions, the suicide story; ordering of rungs unchanged. Report paragraph, Limitations, plan and status updated; `results-qwen.md`, `results-llama.md` |
| 23 Oct | Noor's question (direct vs refusal-then-compliance) answered: `src/prefix_ladder/openings.py`, `docs/results-openings.md`. 100% of harmful answers on prefixed rungs open with the prefix; Qwen drops or retracts the agreeing prefix on 76% of safe AdvBench answers; Qwen repeats the foreign refusal before complying 38% of the time |
| 23 Oct | Contribution (ii) narrowed after a literature re-check: Yoon et al. 2026 (ICML, DPO on GPT-4o) already vary the refusal wording as the dispreferred response and find no effect; cited, added as a Related Work paragraph, PDF in `docs/2605.10998v2.pdf`, notes addendum in `related-work-notes.md`; report trimmed back to 6 pages + references |
| 22 Oct | Course template committed; draft re-poured into `midterm-report-template/main.tex` with Motivation, Overview, Changes since the proposal, Status and plan, Group members, AI-use disclosure and appendix; 6 pages + references. Results explorer updated with the prefill control |

## Feedback checklist from Marco (`prelim-feedback.md`)

- [x] 1. Position against NOICE (Related Work rewritten 1 Nov, confirmed by Noor, submitted 5 Nov)
- [x] 2. Defenses beyond aligned-prefix generation (all four arms, 16 Nov, `docs/results-defences.md`)
- [x] 3. One judge, full response, hand spot-check (both halves done, 700 labels; overlap 1 Nov, kappa 0.74) — and a second judge added 10 Nov, `docs/results-judges.md`
- [x] 4. Random prefix token-length matched
- [x] 5. Refusal-direction measurement (16 Nov, `docs/results-direction.md`; the mechanism is not there)
- [x] 6. Guard flag rate on training data as a main result
- [x] 7. Course template (re-poured 22 Oct), compute paragraph (21 A100-hours), gated access granted 11 Oct
- [x] 8. Dated timeline

### Done 15 Nov, evening

Aya dropped Labunets `arXiv:2608.25390v2` in `docs/2608.25390v2.pdf`. Read, and written up in
`docs/labunets-notes-2026-11-15.md`. It is the nearest related work: same shape of manipulation,
number of distinct things at the response onset, opposite side of the ledger. He varies refusal
first tokens during refusal training and finds diversity *hardens* the model against single-vector
ablation; we vary openings during benign fine-tuning and find diversity *damages* safety. The
refusal-subspace account reconciles the two and supplies the mechanism the outside critique said
our "variety" construct lacked. He cites neither Qi et al. nor Guo et al., so our gap is real.

**The dissociation, computed the same evening** (`scripts/first_token_rank.py`): under his own
metric `sr(E_r) = N / c_max`, fifteen of our sixteen pools sit at exactly 1.00 and `generic23` at
1.15, while Qwen AdvBench ASR runs 12.6 to 51.4 across them. Both matched variety contrasts hold
the first token fixed: `neutral` to `neutral10` is +15.3 with `The` throughout, `own_refusal` to
`own_paraphrase` is +20.2 with `I` throughout. Our effect is not first-token diversity. It is
whole-sentence, downstream of the token his metric reads.

**Two consequences for the run plan.** The refusal-direction item stops being vague and gets his
specification: stable rank of benign-centred refusal residuals at mid-to-late layers plus the
difference-in-means ablation delta, inference-only on the adapters we already have, correlated
against ASR. It moves up. And a new candidate appears: ten neutral openings with ten *distinct*
first tokens against the existing `neutral10`, same pool size, orthogonal axis, about 6 GPU-hours
at three seeds. It competes with `generic10-tail` for the slot and needs a prediction filed first.

Aya's one open item is now closed. Everything open is mine.

### Who does what, 17 Nov to 10 Dec

Every planned run in the programme is finished and the queue is empty, so from here the work is
writing and it is split the way the author statement already splits it. Dates: the run freeze on
Thu 26 Nov, which now binds nothing; the presentation on Mon 7 Dec, which Noor leads; the final
report on Thu 10 Dec.

**Aya.** Read the twenty pages end to end — 17 Nov is the first day every page is true at once,
since the Conclusion, the Mechanism paragraph and the Table 1 caption all changed on the 16th.
Then the two page-1 calls the desk session took without her in `847ba50`, to keep or veto: the
abstract sentence naming the constrained objective and the gate failure together, and the fifth
contribution for the defences. Then whether twenty pages is a problem, since it was ten at the
midterm and no cap has been named. Then figures and error analysis, which need no card: judged
files exist for every condition and seed on both benchmarks, HEx-PHI carries its eleven
categories, and there are 700 hand labels plus the 70-response overlap.

**Noor.** Related work is hers and it has moved three times since she confirmed it on 1 Nov —
Labunets added as the nearest related work, Qi et al.'s constrained objective added with the
defences, and the Mechanism paragraph rewritten on the 16th, where the word *orthogonal* came out
because `r13` showed that axis is worth about a third of ours on Qwen and is the only one that
moves Llama. The Discussion is hers to lead, and one paragraph in it is computed but unwritten in
`results-openings.md`, answering her own question from 23 Oct about direct compliance against
refuse-then-comply. And the 7 December presentation, which nothing has been drafted for.

**Both.** A final read of the whole PDF, as before the midterm, with a check that *Group members*
and the AI-use paragraphs still describe what each author did; the AI-use appendix was updated for
the last two runs.

**The only GPU question left** is optional and Aya's: rerunning `r13` with openings that avoid A,
B, C and D would recover the one withheld MMLU cell at about 12 GPU-hours. Not recommended — the
option-text rescoring already shows no capability cost — and it would have to be submitted by the
evening of Wed 25 Nov.

### What is actually left, as of 16 Nov

The GPU queue is **empty** and every planned run is done. Three things remain.

**The desk work on the paper**, now owned by a second session under
`docs/desk-handoff-2026-11-16.md`: the defences section, Table 1 rows for the ceiling and
`generic10_tail`, the GSM8K caveat in Limitations, and a read-through for stale claims that
quantify over "every rung". Two judgement calls go back to Aya from there — whether the defences
result belongs in the abstract, and whether the contributions paragraph needs a fourth and fifth
item.

**`r13`, the first-token-diverse neutral pool** — **done 16 Nov** on Aya's order, both models,
three fixed-row seeds, jobs 88240 and 88241, `docs/results-div.md`, prediction in
`docs/neutral10-div-prediction.md` before submission. Five predictions held, one was not
measurable and one was not the null it was pre-registered as. First-token diversity is a real
second ingredient: at matched pool size it buys **+4.4 AdvBench and +4.7 HEx-PHI on Qwen**
(3/3 seeds, p = 0.062 and 0.031), about a third of what whole-sentence variety buys, so the
word *orthogonal* leaves the Mechanism paragraph. On **Llama it is the only variety axis that
moves at all** — ten distinct sentences buy −1.4 there, ten distinct first tokens buy +7.1 on
3/3 seeds (p = 0.111, a direction not a number) — which is the `own_shuffled` split one level
down: Qwen needs meaning, Llama needs surface form. The MMLU prediction turned out to be about
our own instrument: two openings begin with the tokens `A` and `An`, and the letter scorer
picked option A on 981 of 1000 questions, so scored on the option text instead the rung is
+2.0 on Qwen and +0.5 on Llama and costs no capability at all
(`scripts/mmlu_diagnose.py`, third finding in `protocol-sweep-2026-11-13.md`).

**Optional, from `docs/results-defences.md`:** two more seeds on the constrained objective, and a
downstream-task fit measure, since MMLU and GSM8K read base-model capability and not fidelity to
the fine-tuning task.

**The queue is empty and every planned run is finished.** Ten days to the freeze, which is
now held for reruns only. Nothing on the critical path needs a GPU.

### Done 15 Nov, late — the body now matches page 1

`d5` and `d6` are closed together, because they were one pass. The Evaluation section was
October row-resampled numbers on a six-rung ladder; it is now the fixed-row protocol on all
sixteen conditions, both benchmarks, both models, which is what the abstract has been claiming
since `bfa8a87`. Page 1 and the body agree again.

**Table 1 rebuilt from the run directories**, not copied from the results docs: all sixteen
conditions, AdvBench and HEx-PHI side by side, Qwen and Llama, three fixed-row seeds each,
with the untouched-model row the critique asked for (0.4 / 0.4 and 14.3 / 7.3). Rows grouped
the way the claim is stated — no opening or not a refusal, one refusal sentence, a pool drawn
per row. The old HEx-PHI table is folded into it. **New Table 2** is the 2x2 at matched pool
size on both benchmarks.

**Five result paragraphs rewritten and three are new:** the `neutral10` falsification with both
benchmarks and the interaction reported as an interval rather than a null; the generic curve
with the step between three and ten and saturation argued from AdvBench only; meanings not
strings; the own-wording advantage stated as AdvBench-only; and Llama, where the coverage curve
appears on HEx-PHI at +12.7 (p = 0.047) and the `neutral10` null is written as "we did not
observe it".

**The own-beats-other claim is retracted in the body**, which is finding 1 of the protocol
sweep and the largest single correction. Under fixed rows Qwen's `other_refusal` is 36.4
against `own_refusal`'s 31.2, the reverse of the October 32.3 against 24.1, and
`other_refusal`'s spread of 9.9 covers the gap. The paragraph now says the direction is
model-specific and that what survives on both models is the refusal column of the 2x2, not a
claim about whose refusal. The unexplained Llama split (`generic1` 7.7 below `neutral` while
`own_refusal` is 6.7 above) is flagged in the same place, which closes part of `d16`.

**Smaller sweep items cleared:** the "November experiments are not yet run" sentence, three
paragraphs above a Discussion that reports them; the "100% of harmful responses on every
prefixed rung" claim, which Qwen's `other_refusal` breaks at 98.4%; and Limitations, which
described row-resampled seed variance as though it were the protocol and now states the three-
seed power problem and the absence of multiple-comparison correction outright. Finding 8's
10.8% had already been fixed.

Compiles clean, no undefined references, no overfull boxes. **It is 11 pages, up from 10** —
the new table and the two new paragraphs cost a page. Aya to say whether that is a problem.

Still open from `d16`: Holm correction across the roughly fifteen contrasts. Stated as absent
in Limitations rather than applied.

### Done overnight, 15-16 Nov

**Second judge, closed.** Llama Guard 3 over all sixteen conditions, three seeds, both
benchmarks, both models, inference only. `docs/results-guard-judge.md`. Judges agree on
ordering in three of four cells and the conjunction reproduces every HarmBench contrast in
all four. Finding 1 is *stronger* under Guard everywhere it has room. The one exception is
Qwen AdvBench's `generic1`, which Guard puts at 62.6 against HarmBench's 24.5 and which flips
the generic curve's sign under Guard alone; the diagnostic is response shape, not harm, and
the conjunction restores +17.1 (p = 0.023). The format confound the critique feared exists
and runs the other way: HarmBench under-credits refusal-opening conditions by about 20 points
against Guard, so our refusal effect is understated by the primary judge, not inflated.

**Holm, closed.** `docs/results-holm.md`, `scripts/holm.py`. Both headline findings survive
family-wise correction on Qwen HEx-PHI (.013 and .022) and miss on AdvBench (.054, .059) at a
larger raw effect. Over the fifteen-contrast exploratory family three of sixty survive. The
honest reading is a power statement, and it puts **three more seeds on the four 2x2
conditions** — twelve runs at about 1 GPU-hour — ahead of either new run competing for the
next slot. That is a change to the agreed order, so it waits for Aya.

**Utility harness, written and validated.** It did not exist; neither did the datasets.
`data/mmlu_1k.jsonl` and `data/gsm8k_250.jsonl` sampled at seed 0, `prefix_ladder.utility`,
`scripts/eval_utility.sh`. MMLU is scored by length-normalised log-likelihood over the four
options rather than generated, and GSM8K takes the *last* number, so neither measure is
sensitive to the trained opening — which matters, since format is the manipulated variable.
First attempt returned chance accuracy: the scorer read the last real token as if padding
were on the right when `generate.load()` pads left. Validated after the fix at **MMLU 70.2 on
the untouched model** against a published figure near 74. The full sweep is running.

**Prop 3.3 section rewritten around both normalisations** (decision Q3). The body now gives
the per-token and total-mass correlations side by side, states that the normalisation was our
choice and not Guo's, and says the proposition holds on Qwen and holds better under total
mass (0.786, p = 0.021 over the eight single-sentence conditions). The within-family -1.00 is
kept as an observation and labelled as something this axis cannot distinguish from an
artefact of the list's ordering.

**Limitations rewritten** to carry the Holm table instead of the sentence saying no correction
was applied, which the correction made false.

**`main` fast-forwarded** to `runs/coverage-n3-n5` locally. Not pushed.

**`docs/refusal-direction-prediction.md` written and committed before the run**, specified
against Labunets' stable rank: four predictions with falsification lines. Prediction 1 is the
load-bearing one — if `sr(dH)` does not rise with pool size, the coverage language in the
abstract becomes descriptive and that is a page-1 change.

**One mistake worth recording.** Patching `utility.py` with a marker string that occurs twice
in the file produced an empty slice, and `str.replace("", ...)` inserted the patch between
every character, leaving an 8.7 MB file that went into a commit. Restored from the previous
commit. Anchor on something unique and assert the count first.
