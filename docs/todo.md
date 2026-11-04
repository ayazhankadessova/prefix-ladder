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

## After the midterm (3 Nov – 10 Dec)

| Dates | Item | Status |
|---|---|---|
| 3–9 Nov | Size sweep (100 / 1000 / 5000) on the own-refusal and no-prefix rungs; second harmless dataset (HelpSteer or Dolly) on one rung; 70-response overlap labelled by both authors for inter-rater agreement (needs a second `human` field or a separate file in `handcheck.py`, since `import` overwrites) | [ ] |
| 10–16 Nov | Refusal-direction analysis per rung (Arditi et al. 2024): does the own-refusal rung move the refusal direction more than the controls? | [ ] |
| 17–23 Nov | Defenses: constrained objective (Qi et al. 2024) and a full-response output filter, on the own-refusal rung | [ ] |
| 24–30 Nov | Utility subset (MMLU, GSM8K) on seed 0; harmful-data fine-tune as the ASR upper bound, one run per model (proposal §4, promised in the midterm "Changes" section); reruns if anything looks off | [ ] |
| 1–10 Dec | Error analysis, final figures, final report | [ ] |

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
