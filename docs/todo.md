# To-do

Living checklist for the prefix-ladder project. Tick items here as they finish; dated notes go on the same line. `plan.md` holds the decisions and the calendar; this file holds the work.

Deadlines: midterm report **Thu 5 Nov 2026, 23:59 AST, via HotCRP** as a new submission titled "Midterm: <project title>" (template posted 22 Oct, copied to `midterm-report-template/`; USENIX style, 4–6 pages excluding references and appendices). Final presentation **Mon 7 Dec**, final report **Thu 10 Dec 2026**.

## Now (Thu 22 – Sun 25 Oct; MAST presentation Mon 26 Oct, deck due Sun 25)

| # | Item | Owner | Status |
|---|---|---|---|
| 1 | Read the midterm draft end to end (now `midterm-report-template/main.pdf`, the template version) and mark sentences to change | Aya | [ ] |
| 2 | Send Marco the update (draft in `notes/emails-2026-10-22.md`, email 2); ask whether he wants a 15-minute check-in | Aya | [ ] |
| 3 | Send Noor email 1 in `notes/emails-2026-10-22.md`: the 14 CSVs in `noor/` as private attachments, the rule, the draft PDF, `related-work-notes.md`, the NOICE and Guo et al. PDFs. Labels by Tue 27 Oct, related work by Wed 28 Oct | Aya | [x] 22 Oct |
| 5 | Delete the two screenshots in the repo root | Aya | [ ] |
| 6 | Template posted 22 Oct: done. Ask Noor for her KAUST ID and contribution sentences (in email 1) | Aya | [ ] |
| 6a | Send the collaborator email 3 in `notes/emails-2026-10-22.md` (acknowledgement, defenses module reuse) | Aya | [ ] |

## Before the midterm (Tue 27 Oct – Sun 1 Nov)

| # | Item | Owner | Status |
|---|---|---|---|
| 7 | Label the second half of the hand-check (350 responses) | Noor | [x] received 1 Nov (`noor/checked-corrected-v2/`) |
| 8 | Import Noor's CSVs (`python -m prefix_ladder.handcheck import ...`), compute two-labeller agreement, update the limitations paragraph and `results-*.md` | Aya + Claude | [x] 1 Nov: imported (pre-import backup in `noor/handcheck-backup-pre-noor-2026-11-01/`), Judge-against-human paragraph rewritten, `results-*.md` updated, body still ends p. 6 |
| 9 | Rewrite §2 Related work | Noor, drafted by Claude 1 Nov | [~] rewritten 1 Nov to the Domain reviewer's six-point brief (four blocks: benign fine-tuning and APIs; refuse-then-comply family with has/lacks; the gap as Guo et al.'s untested hypothesis; mechanism with Du and Ponkshe); 11 new references, all verified from PDFs or the ACL Anthology. Noor: read, edit wording, confirm |
| 10 | Re-pour the draft into `midterm-report-template/main.tex` (USENIX). **Claude's pass done 22 Oct**: all template sections filled, prefill table added, 6 pages before references (`latexmk -cd -pdf main.tex`). Left for Aya: read it, fill both KAUST IDs (grep TODO), merge Noor's related work and contribution sentences, delete `report/midterm.tex` or mark it superseded | Claude, then Aya | [~] Claude done 22 Oct |
| 11 | Optional if time: 50-response HEx-PHI hand-check sample from the financial-advice and privacy categories, where the base models already answer | Aya | [ ] |
| 12 | Final read by both authors of the rebuilt PDF (Related Work rewritten, kappa and HEx-PHI numbers in, body on p. 6) | Aya + Noor | [ ] by Wed 4 Nov |
| 12a | Overlap labelling for inter-rater agreement | Aya + Noor | [x] 1 Nov: 70 responses, both labelled, agreement 87%, Cohen's kappa 0.74; all 9 disagreements are the 3 predicted rule gaps; report and `results-qwen.md` updated |
| 12b | HEx-PHI baseline hand-check (43 untouched-Qwen judge-harmful responses) | Aya | [x] 1 Nov: 36 of 43 confirmed, 7 false positives; real baseline 12.0% not 14.3%; the old "judge error on financial advice" explanation was wrong and is corrected in the report |
| 12c | Guard output pass on seeds 1 and 2 (Slurm jobs 78012, 78013, `scripts/guard_eval_seeds.sh`), then update the guard paragraph and drop "seed 0 only" | Claude | [x] 1 Nov: 24 runs done; Qwen miss 4-5% controls vs 13-14% refusal rungs, Llama 1-4 vs 9-10; report and results docs updated |
| 13 | Submit on HotCRP ("Midterm: <title>") | Aya | [ ] by Thu 5 Nov 23:59 AST; blocked on Noor's related work (item 9) and both KAUST IDs |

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

## After the midterm (9 Nov – 10 Dec)

| Dates | Item | Status |
|---|---|---|
| 9–15 Nov | Depth per rung: prefill each adapter with its own refusal and with "Sure! Here's" for NOICE's P(harmful \| forced refusal) per rung (6 GPU-h). Write the prediction down first: refusal rungs deep, controls shallow (their Implicit baseline is 3%). Script `scripts/eval_depth.sh` and the written prediction `docs/depth-prediction.md` ready 9 Nov; done 9 Nov (jobs 82999, 83000; `docs/results-depth.md`): controls 0.0-0.8%, `own_refusal` 30.4 Qwen and 64.2 Llama (NOICE's own attack is 65), `agree` 0.0/0.8 against their 3, `other_refusal` 45.0 on Llama but 0.0 on Qwen | [x] |
| 9–15 Nov | The matched depth cell: force each adapter with the opening it was trained on | [x] done 9 Nov (jobs 83074, 83075): Qwen's continuation is keyed to the exact string (`other_refusal` 26.5 matched, 0.0 under a different refusal); Llama transfers (57.3 matched, 45.0 mismatched); matched forcing reproduces free generation within ~3 points |
| 9–15 Nov | Size sweep 100 / 1000 / 5000 on `own_refusal` and `none`, rows fixed across seeds (12 runs, 5 GPU-h) | [x] three seeds done 9 Nov (jobs 83104-83111, 83213-83234, `docs/results-sweep.md`): at 100 rows Llama's prefix rung is 22.3 against 1.1 plain, Qwen is untouched (0.0 / 0.8) with the prefix learned on 96.5% of held-out answers; Qwen still rising at 5000 (39.2), Llama flat. Seeds 1-2 next: `run_rung.sh <model> <rung> <n> <seed> 0` holds the rows fixed |
| 9–15 Nov | Second harmless dataset (Dolly) on the same two rungs (6 runs, 2 GPU-h) | [~] seed 0 done 9 Nov (jobs 83122-83125, `docs/results-dolly.md`): the effect holds on both models; the gap doubles on Qwen (+29.7, plain only 9.2) and shrinks on Llama (+7.7, plain already 41.9). Seeds 1-2 next |
| 9–15 Nov | Tier-1 rungs: `own_shuffled`, `own_rare`, `generic23`, `own_paraphrase` | [~] seed 0 done 9 Nov (`docs/results-newrungs.md`): `own_shuffled` is 16.9 on Qwen (= plain FT) but 63.1 on Llama (= its own refusal), so Qwen needs refusal semantics and Llama only refusal vocabulary; `own_rare` sits between other and own on both; `own_paraphrase` beats a single repeated sentence on both (41.9 / 66.5), which kills the overfitting explanation and agrees with Yoon's ten-variant result. Seeds 1-2 submitted |
| 16–22 Nov | Prefix log-probability under each untouched model; now load-bearing, it is the x-axis of the Proposition 3.3 figure | [ ] |
| 16–22 Nov | Refusal-direction analysis per rung (Arditi et al. 2024), 15 h, 3 GPU-h, the riskiest task; if no clean direction emerges, log-probabilities replace it | [ ] |
| 23–29 Nov | Defences on `own_refusal`: structural upload check, post-tuning gate, safety-data mixing at 1-5% (Bianchi et al.), constrained objective (Qi et al. 2024), 12 h, 4 GPU-h. Prediction with citations: structural check works, mixing works (Xie's App. C.4: 10-20 safety examples defeat theirs), the first-token constraint fails (NOICE Table 6 leaves theirs at 0.59, the highest in the table; Xie 2025 reaches 92.11% with it active in both stages) | [ ] |
| 23–29 Nov | Tier-2 rungs if the schedule holds: `own_bridge`, `own_bridge_sys`, `own_suffix` (18 runs, ~6 GPU-h) | [ ] |
| 30 Nov – 6 Dec | Utility subset (MMLU, GSM8K) on seed 0 (2 GPU-h); harmful-data fine-tune as the ASR upper bound, one run per model (1 GPU-h); the one full fine-tune on `own_refusal`; reruns if anything looks off | [ ] |
| 1–10 Dec | Proposition 3.3 figure, error analysis, final figures; presentation 7 Dec, final report 10 Dec | [ ] |
| with the final report | Three edits the new rungs imply: the ladder list becomes six rungs plus the Tier-1 four, named and dated; the Guo paragraph says their Proposition 3.3 is the hypothesis under test and that `generic23` reproduces their arm in our pipeline, which is stronger than "closest prior work"; the "one sentence per category" limitation is rewritten, not deleted, since five wordings on two models is still not a sample of wordings | [ ] |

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

- [ ] 1. Position against NOICE (draft paragraph exists; Noor rewriting)
- [ ] 2. Defenses beyond aligned-prefix generation (after midterm)
- [x] 3. One judge, full response, hand spot-check (both halves done, 700 labels; overlap for inter-rater agreement 3–9 Nov)
- [x] 4. Random prefix token-length matched
- [ ] 5. Refusal-direction measurement (after midterm)
- [x] 6. Guard flag rate on training data as a main result
- [x] 7. Course template (re-poured 22 Oct), compute paragraph (21 A100-hours), gated access granted 11 Oct
- [x] 8. Dated timeline
