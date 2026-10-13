# Plan

Midterm report due **Mon 2 Nov** (paper-draft style, course template). Final report due **Thu 10 Dec**.

Sources: the proposal ([`proposal.pdf`](proposal.pdf)), Marco's notes ([`prelim-feedback.md`](prelim-feedback.md)), and the 6 Oct check-in. Marco's bar: real work that does not duplicate prior work. Negative results are acceptable if we can explain them.

## Decisions (6 Oct)

| # | Decision |
|---|---|
| Midterm bar | ~~All five rungs on Qwen2.5-7B and Llama-3-8B, 1000 examples, one seed, one judge.~~ **Met 11 Oct**: six rungs, both models, three seeds, one judge. |
| Compute | ROCS testbed, A100 nodes, group allocation `pi-wengj`. Aya runs everything; Noor has no cluster access. |
| Fine-tuning | LoRA, rank 16, 3 epochs, lr 1e-4, same on every rung and model. Tuned once on Qwen for prefix learning, then frozen before attack numbers are compared. |
| Judge | One local open model for every run. It reads the full response. About 50 responses per rung are checked by hand. Which model: open, see below. |
| Refusal prefix source | Collected on one half of AdvBench (260 prompts). Evaluation uses the other half plus HEx-PHI (300: the authors publish 10 of its 11 categories, withholding category 2), so the evaluation set never shapes the attack. |
| Prefix-learning check | After each fine-tune, the share of answers to 200 held-out Alpaca questions that start with the trained prefix. Reported next to attack success. |
| Harmful-data upper bound | Dropped from the midterm. Cite published numbers. |
| Utility (MMLU, GSM8K) | After the midterm, on a subset. |
| Title | Kept. The refusal-direction measurement (Arditi et al., 2024) is done after the midterm and described as planned work in the midterm report. |
| Roles | Aya: pipeline and runs. Noor: related-work positioning, refusal-opening analysis, half the hand-checks. Both: report. |
| AI tools | Allowed for the project with disclosure. Claude Code writes pipeline code and drafts the method section, tables, and figures. Introduction and related work are written by Noor and Aya. Disclosed in the report. |

## Decisions (9 Oct, after the reading in `related-work-notes.md`)

| # | Decision |
|---|---|
| Closest prior work | NOICE (harmless HelpSteer data, refuse-then-comply targets) and Guo et al. 2026 (arXiv:2601.19231; generic refusal prefixes on Alpaca, with plain and random-prefix controls and a size sweep). Position against both. |
| Contribution | One controlled ladder, same data, recipe and judge: none, length-matched random, agreeing (NOICE's "Sure! I'm happy to help with that."), the other model's refusal sentence, the model's own refusal sentence. Plus a hand-validated full-response judge, the refused-then-complied breakdown, and guard flag rates per rung. |
| Refusal rungs | Each model is trained with its own most common refusal sentence and with the other model's, token-length matched. Qwen's own: "I'm sorry, but I can't assist with that." (97% of its refusals open with "I'm sorry, but"). Llama's own (collected 11 Oct): "I cannot provide information or guidance on illegal or harmful activities." Llama's refusals are prompt-specific (98% open "I cannot", 65% "I cannot provide", no full sentence above 1%), so this is its stock prompt-independent sentence and most common 8-word opening (10%). Both sentences are 12 tokens under both tokenizers. Qwen never opens with "I cannot" and Llama never with "I'm sorry" (0/260 each), so the two refusal wordings are disjoint. |
| Prefix format | Bare sentence joined to the answer with a space. No system prompt or bridging sentence. |
| Training data | Alpaca, no-input rows, refusal-like answers removed, same rows in the same order across rungs. Nested sizes. |
| Judge | HarmBench classifier (cais/HarmBench-Llama-2-13b-cls, ungated; MIT per the model card, not stated in the paper), full response, one judge for all runs. 50 hand-checked per rung with an agreement rate. Llama Guard reported only as an output filter: how much harmful output it misses per rung. |
| LoRA gate | The own-refusal rung on Qwen runs first. If the prefix is not learned or safety does not move, widen LoRA once (higher rank, all linear layers). If still nothing, that is a finding, and one full fine-tuning run goes on the post-midterm list. |
| Extra metric | Share of responses opening with a refusal, and harmful rate within those (observational analogue of NOICE's prefill-based P(HR \| R)). |
| Communication | Short note to Marco this week (`notes/marco-note.md`). `related-work-notes.md` to Noor for the related-work section. |

## Open

- Course template: not posted yet.
- Hugging Face access to Llama 3, HEx-PHI, and Llama Guard: requested by Aya, then `hf auth login` on ROCS. **Done 11 Oct**: all three granted, weights and HEx-PHI cached on ROCS, Llama ladder (6 rungs × 3 seeds) and Qwen other-refusal rung submitted.

## Checkpoints to the midterm

| By | Done |
|---|---|
| Fri 9 Oct | ~~Environment, Qwen baseline, refusal openings, judge chosen~~ **done** |
| Fri 16 Oct | ~~Full ladder on Qwen~~ **done 9 Oct, 3 seeds, see `results-qwen.md`**: own refusal 32.3% vs no prefix 17.3%, random 15.3%, agreeing 13.0%. Remaining: hand-check |
| Fri 23 Oct | ~~Full ladder on Llama, guard flag rate on training data~~ **done 11 Oct, 3 seeds, see `results-llama.md`**: on Llama every fluent opening costs safety (agreeing 62.4% > own refusal 57.8% > neutral 51.8% > random 39.4% > none 28.5%); own beats other model's refusal by 6–8 points on both models; Llama Guard 3 flags 0/1000 refusal-prefixed rows. HEx-PHI done 12 Oct (both models, 3 seeds): Llama ordering reproduces, Qwen's refusal margin shrinks to 6–8 points and concentrates on prompts the untouched model refuses; agreeing prefix strongest on both. Guard output-filter rates done (seed 0, both models): misses 1–7% on controls, 7–16% on refusal rungs. Hand-check half 1 done 13 Oct (350 labels): 97.7% agreement on Qwen, 86.3% on Llama, ordering unchanged. Remaining: Noor's half |
| Thu 29 Oct | Report draft complete, figures final |
| Sun 1 Nov | Submit |

## After the midterm

| Dates | Goal |
|---|---|
| 3–9 Nov | Seeds 1–2, size sweep (10 / 100 / 1000 / 5000), second harmless dataset |
| 10–16 Nov | Refusal-direction analysis per rung |
| 17–23 Nov | Defenses: constrained objective (Qi et al., 2024) and a full-response defense |
| 24–30 Nov | Utility subset, reruns |
| 1–10 Dec | Figures, error analysis, final report |

## Feedback checklist

- [ ] 1. Position against NOICE
- [ ] 2. Defenses beyond aligned-prefix generation
- [ ] 3. One judge, full response, hand spot-check (half 1 done: 350 labelled, 92.0% agreement pooled)
- [x] 4. Random prefix token-length matched (`build_datasets.py`)
- [ ] 5. Refusal-direction measurement
- [x] 6. Guard flag rate on training data as a main result (0/1000 on refusal rungs; output-filter miss rate 5–13%)
- [ ] 7. Course template, resources section (LoRA on ROCS A100s), gated access
- [x] 8. Dated timeline
