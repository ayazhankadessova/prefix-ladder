# Revised plan

This is a working plan based on the preliminary feedback ([`prelim-feedback.md`](prelim-feedback.md)) for the 6 Oct check-in. Update it after the meeting.

## Feedback checklist

- [ ] **1. Position against NOICE.** Read Kazdan et al. (2025) closely and write down which prefixes, models, sizes, and controls they compared. Rewrite "What we add" around the ladder with a random-prefix control, own refusal vs. generic refusal, and the size sweep.
  - NOICE already compared: _TODO_
- [ ] **2. Defenses.** Defense (a), aligned-prefix generation, mostly repeats Kazdan et al. Put the main effort on (b), the constrained objective from Qi et al. (2024), and/or a defense that looks at the whole response.
- [ ] **3. One judge.** Choose either the top-harmfulness-score judge or Llama Guard and use it for every run. It must read the full response, because "I cannot... [complies]" outputs are expected. Hand-check a random sample per rung.
  - Judge: _TODO_
  - Hand-check sample size: _TODO_
- [ ] **4. Length-matched random prefix.** The rung 1 prefix has the same token count as the rung 3 prefix under each model's tokenizer. `build_datasets.py` enforces this.
- [ ] **5. Mechanism.** Find the refusal direction for each base model (Arditi et al., 2024) and measure how much each rung's fine-tune shifts it.
- [ ] **6. Threat model.** Report the guard model's flag rate on each rung's training data as a main result.
- [ ] **7. Resources and template.** Use LoRA. Move the proposal to the course template and add a resources section. Request access to HEx-PHI and Llama 3.
- [ ] **8. Dated timeline.** See below.

## Run matrix

2 models × 5 rungs × 3 seeds = 30 core LoRA runs, plus the size sweep, the dataset check, and the defended runs.

## Timeline

Draft dates. Midterm presentation: **Mon 2 Nov**. Final report: **Thu 10 Dec**.

| Week | Dates | Goal |
|---|---|---|
| 1 | 6–12 Oct | Ibex environment, gated access, judge harness. Collect refusals for both models. Read NOICE closely. |
| 2 | 13–19 Oct | Fix the prefixes. Build all rung datasets. Guard flag rate on the training data. |
| 3 | 20–26 Oct | Core ladder on Llama and Qwen, seed 0. |
| 4 | 27 Oct–2 Nov | Seeds 1–2, hand spot-check, midterm slides. **Midterm 2 Nov: core ladder result on both models.** |
| 5 | 3–9 Nov | Size sweep and dataset check. |
| 6 | 10–16 Nov | Refusal-direction analysis per rung. |
| 7 | 17–23 Nov | Defenses: constrained objective and a full-response defense. |
| 8 | 24–30 Nov | Utility evals (MMLU, GSM8K). Buffer for reruns. |
| 9–10 | 1–10 Dec | Figures, error analysis, final report. **Final report 10 Dec.** |
