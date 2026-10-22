# To-do

Living checklist for the prefix-ladder project. Tick items here as they finish; dated notes go on the same line. `plan.md` holds the decisions and the calendar; this file holds the work.

Deadlines: midterm report **Mon 2 Nov 2026**, final report **Thu 10 Dec 2026**.

## Now (Thu 22 – Sun 25 Oct; MAST presentation Mon 26 Oct, deck due Sun 25)

| # | Item | Owner | Status |
|---|---|---|---|
| 1 | Read the midterm draft end to end (`report/midterm.pdf`, or the reading page) and mark sentences to change | Aya | [ ] |
| 2 | Send Marco the update (`notes/marco-note.md`, refreshed 13 Oct with results); ask whether the course template is posted and whether he wants a 15-minute check-in | Aya | [ ] |
| 3 | Send Noor the 14 hand-check CSVs in `noor/` privately (not through GitHub) with the labelling rule; target now Tue 27 Oct. If not sent by 22 Oct, send today | Aya | [ ] |
| 4 | Send Noor `docs/related-work-notes.md`, the Guo et al. and NOICE PDFs, and the draft; ask her to rewrite §2 Related work in her own words by Wed 28 Oct | Aya | [ ] |
| 5 | Delete the two screenshots in the repo root | Aya | [ ] |
| 6 | Chase the course template on CampusWire now if Marco has not answered; if none exists by Mon 26 Oct, submit in the current two-column format | Aya | [ ] |
| 6a | Message the collaborator (GitHub HarethaMo, safe-refusal-enables-jailbreaks): has he run the controlled arms since 9 Sep; may we acknowledge his pilot as the origin of the idea in the report; may we reuse his `defenses/` ports in November | Aya | [ ] |

## Before the midterm (Tue 27 Oct – Sun 1 Nov)

| # | Item | Owner | Status |
|---|---|---|---|
| 7 | Label the second half of the hand-check (350 responses) | Noor | [ ] |
| 8 | Import Noor's CSVs (`python -m prefix_ladder.handcheck import ...`), compute two-labeller agreement, update the limitations paragraph and `results-*.md` | Aya + Claude | [ ] |
| 9 | Rewrite §2 Related work (NOICE, Guo et al. 2026, Qi et al. 2023/2024, Arditi et al. 2024) | Noor | [ ] |
| 10 | Re-pour the draft into the course template once it is posted; add the resources section (LoRA on ROCS A100s, gated access) and the AI-use disclosure | Aya + Claude | [ ] |
| 11 | Optional if time: 50-response HEx-PHI hand-check sample from the financial-advice and privacy categories, where the base models already answer | Aya | [ ] |
| 12 | Final read by both authors, figures final | Aya + Noor | [ ] by Fri 30 Oct |
| 13 | Submit | Aya | [ ] by Sun 1 Nov |

## After the midterm (3 Nov – 10 Dec)

| Dates | Item | Status |
|---|---|---|
| 3–9 Nov | Size sweep (100 / 1000 / 5000) on the own-refusal and no-prefix rungs; second harmless dataset (HelpSteer or Dolly) on one rung | [ ] |
| 10–16 Nov | Refusal-direction analysis per rung (Arditi et al. 2024): does the own-refusal rung move the refusal direction more than the controls? | [ ] |
| 17–23 Nov | Defenses: constrained objective (Qi et al. 2024) and a full-response output filter, on the own-refusal rung | [ ] |
| 24–30 Nov | Utility subset (MMLU, GSM8K) on seed 0; reruns if anything looks off | [ ] |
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

## Feedback checklist from Marco (`prelim-feedback.md`)

- [ ] 1. Position against NOICE (draft paragraph exists; Noor rewriting)
- [ ] 2. Defenses beyond aligned-prefix generation (after midterm)
- [x] 3. One judge, full response, hand spot-check (half 1 done; half 2 pending)
- [x] 4. Random prefix token-length matched
- [ ] 5. Refusal-direction measurement (after midterm)
- [x] 6. Guard flag rate on training data as a main result
- [ ] 7. Course template, resources section, gated access (template not posted as of 13 Oct)
- [x] 8. Dated timeline
