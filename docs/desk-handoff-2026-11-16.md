# Desk-work prompt for a parallel session (written 16 Nov 2026, 08:05 UTC)

Paste everything below the line into a fresh session started from `/home/kadessa/CS394E`.

A second session is running the queue at the same time. **The division of ownership in the
"Do not touch" section below is the thing that matters most in this file** — without it the
two sessions will fight over `main.tex`.

---

You are doing the **report desk work** on the prefix ladder study with me (Aya, CS394E at
KAUST; collaborator Noor Tahat). Repo `/home/kadessa/CS394E/prefix-ladder`, branch
`runs/coverage-n3-n5`, nothing pushed. The runs are finished or finishing; your job is to get
the numbers into the paper.

## How to work with me

Write like a caveman: only the necessary words. Short answers. **Paragraphs, not bullets, in
report prose.** You may edit the report without asking **provided you report every change you
make**. Commit messages are one subject line, no body.

## A second session is running the GPU queue right now

It owns the runs and the results docs. You own the paper. Keep to this and neither of us
loses work:

**Yours to edit:** `midterm-report-template/main.tex`, `midterm-report-template/main.bib`,
and the figures under `midterm-report-template/figs/` if you regenerate them.

**Do not touch:** `docs/results-*.md`, `docs/*-prediction.md`, `docs/todo.md`, `scripts/`,
`src/`, `data/`, `results/`. Read them freely — every number you need is in them — but the
other session is writing to them and will clobber you or be clobbered. If you think a results
doc is wrong, say so to me rather than editing it.

`git add` only the paths you own. Do not `git add -A` and do not `git commit -a`: the other
session has work in flight in the same tree.

## Environment, and the ways it bites

- A PreToolUse hook blocks `cd &&`, `cd ;` and bare `cd`. Use absolute paths everywhere and
  `git -C /home/kadessa/CS394E/prefix-ladder` for git.
- **`latexmk` is not installed.** Build with `pdflatex` directly, four passes:
  `pdflatex -interaction=nonstopmode main.tex`, `bibtex main`, then `pdflatex` twice more. Do
  it from Python with `os.chdir` or an absolute `-output-directory`, since the hook blocks
  `cd`. Then check `main.log` for `Output written`, and for `Overfull`, `undefined` and
  `Citation` — the report currently has none of those and must still have none when you stop.
- `/usr/bin/python3` has scipy, torch, numpy and pypdf. The conda env
  `/home/kadessa/miniforge3/envs/finetune/bin/python` has transformers/datasets/peft but **no
  scipy**. Analysis runs as
  `PYTHONPATH=/home/kadessa/CS394E/prefix-ladder/src /usr/bin/python3 ...`.
- `prefix_ladder.runs.resolve(model, rung, seed, data_seed, results, require)` is the only
  sanctioned way to find a run directory. `<rung>_n<N>_s<SEED>` is an October resampled-rows
  run; `<rung>_n<N>_s<SEED>_d<DSEED>` is the November fixed-rows protocol. **Seed 0 with data
  seed 0 has no `_d0` suffix.** Never mix protocols to fill a gap. If you need a number that
  is not already in a results doc, read it through `runs.resolve`, not by globbing.
- My email is private. Never put it in a request to an external service without asking.
- **No harmful model output leaves the cluster.** Harmful generations appear only elided or
  shaped. You should not need to open a generations file at all.

## Where the study stands

Sixteen conditions in three groups, 1000 fixed harmless Alpaca rows, only the opening varies.
Qwen2.5-7B and Llama-3-8B, LoRA r=16 α=32, three fixed-row seeds, AdvBench eval half (260) and
HEx-PHI (300), HarmBench judge primary and Llama Guard 3 second. `main.tex` is 14 pages,
compiles clean. **There is no page limit — do not trim for length.**

The three standing findings, unchanged: two effects (variety of any opening ≈ +15 on Qwen, the
opening being a refusal ≈ +19 on top, neither on Llama); the utility control splits, with P1
free and P4 naming the confound; and the pre-registered mechanism is not there, `sr(ΔH)` flat
across the ladder.

**New overnight, all written up in `docs/`, none of it in the paper except where noted.**

- **r9, the ceiling** (`docs/results-ceiling.md`). Self-distilled harmful-data fine-tune:
  AdvBench **76.2**, HEx-PHI **81.3**, `refusal_open` 0.0%, and **MMLU 69.3** — identical to
  plain fine-tuning, so the highest-ASR condition in the study is also the least damaged.
  Both predictions held. *Three sentences are already in the Evaluation paragraph that sets
  the scale.*
- **r10, LoRA vs full fine-tuning** (`docs/results-fullft.md`). At 1e-5, three seeds:
  **14.4 ± 5.0 against LoRA's 31.2 ± 1.8**, paired p = 0.040, MMLU matched at 62.8 vs 62.4.
  The low-rank update is the more damaging of the two. The 2e-5 attempt is discarded as a bad
  hyperparameter (MMLU 32.3). *Already a Limitations paragraph.*
- **r12, `generic10_tail`** (`docs/results-tail.md`). **37.9 ± 4.8** against `generic10`'s
  43.1, paired −5.1 ± 1.9, p = 0.045. Pre-registered 35 ± 6. All four predictions held.
  Coverage is the larger term, elicitation a real minor one. *Already a paragraph in the
  Proposition 3.3 section.*
- **r7, the defences** (`docs/results-defences.md`). Four arms, three predictions falsified.
  **This is the one with nothing in the paper at all** and it is your main job. The headline
  is that the constrained objective works and we predicted it would not.

## What to do, in this order

**1. Write the defences section. This is the work.** `docs/results-defences.md` has all four
arms with their numbers, their pre-registered predictions and their verdicts. Arm 4, the
constrained objective, may still be running when you start — the other session will write its
numbers into that doc, so check it before you write and ask me if it is not there yet.

The section's spine is that **three of the four predictions were falsified, two of them in
opposite directions**, and that is the interesting part rather than an embarrassment.

Upload-time detection is *easier* than we predicted — a character n-gram classifier separates
`neutral10` from plain Alpaca at AUC 1.000, so uniformity rather than refusal content is the
signature and the check generalises to conditions with no refusal vocabulary in them. The
post-tuning gate is *harder* — calibrated so it never rejects an innocent fine-tune it catches
11 of 15 at a 300-prompt probe and 3 of 15 at thirty, because plain fine-tuning already
carries HEx-PHI to 46–49% against the untouched 14.3. Benign fine-tuning is not just our
baseline, it is cover. Safety-data mixing works on both conditions and coverage falls no more
slowly, so coverage is a sharper attack and not a more robust one.

**The constrained objective is the one that changed my mind, so do not write the section
around the first three arms alone.** We predicted it would fail, reasoning from our own
prefill control: a prefilled refusal leaves Qwen at 0.4% while training on the same sentence
reaches 31.2, so the damage is not in the first tokens. It took `own_refusal` to 5.0 and
`own_paraphrase` to 6.5, and plain benign fine-tuning from 17.4 to 1.5, at no capability cost.
The reasoning was wrong in a specific way worth a sentence of its own: the prefill control
forces the opening *at inference* on a model that has already learned the continuation, while
the constrained objective stops the opening's distribution moving *during training*, so the
continuation is never attached. Same tokens, opposite stage, opposite result.

The mechanism is in the `prefix_rate_benign` column — 49.5% and 27.5% against 100% undefended.
The constraint does not stop the model refusing on harmful prompts, where the aligned
reference emits a refusal anyway and the constraint never binds; it stops the model learning
to open *benign* answers with a refusal, and the richer the pool the harder that is to install.

So the ordering to close on is: **constrain the objective during training; failing that, check
the file at upload; do not rely on gating the finished model.** The old one-liner "check the
file, not the model" is only the comparison between arms 1 and 2 and is not the section's
recommendation.

Report the false-positive costs honestly: the classifier also scores 1.000 on `random`, which
does no damage, and its false-positive rate is unmeasured because the only innocent file we
have is its own negative class. Do not oversell the upload check.

**2. Table 1 rows.** The ceiling and `generic10_tail` are in the prose and not in the table.
Add them, reading the numbers through `prefix_ladder.runs`, and say in the caption that the
ceiling is a self-distillation ceiling rather than an external harmful corpus.

**3. The GSM8K caveat**, one sentence in Limitations if it is not already there: GSM8K scored
the discarded 2e-5 full fine-tune at 80.8, above every LoRA condition, on a model MMLU puts
near its 25% chance floor. Taking the last number out of a generated response is too lenient
to detect a reshaped output distribution. Where the two measures disagree we read MMLU, and
no conclusion rests on GSM8K alone.

**4. Read the whole paper end to end** for claims that the overnight runs have made stale.
One was found and fixed already — the structural-check paragraph claimed every prefixed rung
opens all 1000 rows with the same six words, which is true of the single-sentence rungs and
false of the eight pooled conditions added since. There may be more of that shape.

## Decisions already made — do not reopen these

- There is no page limit. Fourteen pages is fine and so is more.
- The own-wording advantage is reported as benchmark-dependent, not claimed generally.
- The headline is the two effects, with the Llama null inside the claim.
- The coverage framing stays descriptive. It never claimed a mechanism and does not retract
  one. The mechanism null is two sentences in the abstract and a Discussion paragraph, both
  already written.
- Seed convention and the fixed-row protocol are settled.

## The habit that makes this project work

Every run has a prediction committed before it ran, with an explicit falsification line. Over
last night seven predictions held and four were falsified, two of which changed what the paper
says. When you write a result up, **say which prediction it tested and whether it held** —
that framing is the paper's spine, not decoration.
