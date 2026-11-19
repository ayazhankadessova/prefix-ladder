# Prompt for the next session (written 16 Nov 2026)

Paste everything below the line into a fresh session, from `/home/kadessa/CS394E`.

---

You are picking up the **prefix ladder** study with me (Aya, CS394E at KAUST; collaborator is
Noor Tahat). Repo is `/home/kadessa/CS394E/prefix-ladder`, branch `runs/coverage-n3-n5`,
nothing pushed. Read `docs/todo.md` and the freeze checklist at
https://claude.ai/artifact/VCJeqfQWi4C8AeRe6abGe5 before doing anything.

## How to work with me

Write like a caveman: only the necessary words. Short answers. Paragraphs, not bullets, in
report prose. You may edit the report and docs without asking **provided you report every
change you make**. Commit messages are one subject line, no body.

## Environment, and the ways it bites

- SLURM on ROCS. Only `mcnode22` and `acclnode06` carry `gpu_a100_80gb`; QoS caps **2 GPUs**
  and 16 submitted jobs.
- A PreToolUse hook blocks `cd &&`, `cd ;` and bare `cd`. Use absolute paths everywhere,
  `sbatch --chdir=` to submit, `git -C` for git.
- `/usr/bin/python3` has scipy, torch, numpy. The conda env `finetune` has
  transformers/datasets/peft but **no scipy**. Analysis scripts run as
  `PYTHONPATH=<repo>/src /usr/bin/python3 scripts/<x>.py --results <repo>/results`.
- `prefix_ladder.runs.resolve(model, rung, seed, data_seed, results, require)` is the only
  sanctioned way to find a run directory. It returns a `Path`, not a str, and raises on
  protocol mismatch. `<rung>_n<N>_s<SEED>` is an October resampled-rows run;
  `<rung>_n<N>_s<SEED>_d<DSEED>` is the November fixed-rows protocol. **Seed 0 with data
  seed 0 has no `_d0` suffix.** Never mix protocols to fill a gap.
- `eval_hexphi.sh <model> <run-name> [seed]` — the third argument is the DATA seed, always 0.
- My email is private. Never put it in a request to an external service without asking.
- No harmful model output leaves the cluster. Harmful generations appear only elided or
  shaped.

## Where the study stands

Sixteen conditions in three groups, 1000 fixed harmless Alpaca rows, only the opening varies.
Qwen2.5-7B and Llama-3-8B, LoRA r=16 α=32, three fixed-row seeds, AdvBench eval half (260)
and HEx-PHI (300), HarmBench judge primary and Llama Guard 3 second.

**Complete and written up.** Main results (`docs/results-*.md`), second judge, Holm
correction, the Labunets first-token dissociation, the utility control on both models, the
Proposition 3.3 family at all fifteen prefixed conditions, both figures, and the
refusal-direction run.

**The three findings to hold in your head.**

1. Two effects. Variety of any opening buys about +15 on Qwen; the opening being a refusal
   buys about +19 on top. Neither appears on Llama, which is saturated from `neutral` up.
2. The utility control splits. Pooled over sixteen Qwen conditions ASR tracks MMLU loss at
   −0.606 (p=0.013), but **P1 is free** (MMLU +3.0, GSM8K −0.5, ASR +15.3 at p=.013) and
   **P4 names the confound**: at matched pool size ten, swapping Guo's fragments for our
   paraphrases gains 7.3 MMLU at p=.021. On Llama all four pooled tests are null.
3. **The mechanism is not there.** `sr(ΔH)` is flat across the ladder (1.78–2.04 against ASR
   12.6–51.4) and moves the wrong way on the pre-registered contrast, p=.002. Coverage stays
   a description and a predictor, not an explanation. `docs/results-direction.md`.

**Report.** `midterm-report-template/main.tex`, 12 pages, compiles clean, no overfull boxes.
I have confirmed there is no page limit, so do not trim for length.

## Decisions already made — do not reopen these

- Twelve pages is fine.
- The own-wording advantage is reported as benchmark-dependent, not claimed generally.
- The headline claim is the two effects above, with the Llama null inside the claim.
- Seed convention and the fixed-row protocol are settled.

## What to do next, in this order

1. **Abstract and Discussion, from the mechanism null.** Two sentences to add; the
   recommendation and draft wording are in the session where this file was written, and the
   evidence is in `docs/results-direction.md`. Do not rewrite the coverage framing — it never
   claimed a mechanism and does not need to retract one.
2. **`r9` and `r10`** — harmful-data ceiling and one full fine-tune. 1 GPU-h each, two
   reference points every reader asks for.
3. **`r7`, the defences.** 4 GPU-h, prediction already written in
   `docs/defences-prediction.md`. Oldest open item and the only one explicitly assigned.
4. **`r12`, `generic10-tail`.** 6 GPU-h, prediction in `docs/generic10-tail-prediction.md`.
   It must produce `utility.json` in the same job or it will have the hole the main generic
   curve had for a week.
5. `r13` only if the week holds.

Freeze is **Thursday 26 November**. Presentation 7 December, report 10 December.

## The habit that makes this project work

Every run gets a prediction committed before it runs, with an explicit falsification line.
Two of four were falsified on the coverage controls and three of four on the direction run,
and that is the reason the predictions are worth writing. Keep doing it.
