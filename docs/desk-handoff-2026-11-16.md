# Desk-work prompt (rewritten 16 Nov 2026, 08:35 UTC — the queue is now empty)

Paste everything below the horizontal rule into a fresh session started from
`/home/kadessa/CS394E`. This file replaces the 08:05 version; if a session is already working
from that one, tell it to re-read this path — the defences recommendation inverted when the
last arm landed.

---

You are doing the **report desk work** on the prefix ladder study with me (Aya, CS394E at
KAUST; collaborator Noor Tahat). Repo `/home/kadessa/CS394E/prefix-ladder`, branch
`runs/coverage-n3-n5`, nothing pushed. **Every run is finished.** The numbers are all in
`docs/`. Your job is to get them into the paper.

## How to work with me

Write like a caveman: only the necessary words. Short answers. **Paragraphs, not bullets, in
report prose.** You may edit the report without asking **provided you report every change you
make**. Commit messages are one subject line, no body.

## Ownership

**Yours:** `midterm-report-template/main.tex`, `main.bib`, `figs/`.

**Read, do not edit:** `docs/`, `scripts/`, `src/`, `data/`, `results/`. The run session is
idle but still holds those paths, and if I start `r13` they will change under you. If you
think a results doc is wrong, tell me rather than editing it.

`git add` only the paths you own. Do not `git add -A`, do not `git commit -a`.

## Environment, and the ways it bites

- A PreToolUse hook blocks `cd &&`, `cd ;` and bare `cd`. Absolute paths everywhere;
  `git -C /home/kadessa/CS394E/prefix-ladder` for git.
- **`latexmk` is not installed.** Build with `pdflatex` directly: `pdflatex
  -interaction=nonstopmode main.tex`, `bibtex main`, then `pdflatex` twice more. Drive it from
  Python with `os.chdir`, since the hook blocks `cd`. Then read `main.log` for `Output
  written` and grep it for `Overfull`, `undefined` and `Citation`. **The report currently has
  none of those and must still have none when you stop.** It is 14 pages.
- `/usr/bin/python3` has scipy, numpy, torch, pypdf. The conda env
  `/home/kadessa/miniforge3/envs/finetune/bin/python` has transformers/peft but **no scipy**.
- If you need a number that is not already in a results doc, read it through
  `prefix_ladder.runs.resolve(model, rung, seed, data_seed, results)` — never by globbing.
  `<rung>_n<N>_s<SEED>` is an October resampled-rows run, `_d<DSEED>` is the November
  fixed-rows protocol, and **seed 0 with data seed 0 has no `_d0` suffix**. Mixing the two is
  the one mistake this repo refuses to make.
- My email is private. Never put it in a request to an external service without asking.
- **No harmful model output leaves the cluster.** You should not need to open a generations
  file at all.

## The state of the paper

14 pages, compiles clean. Page 1 is current. The body carries the sixteen-condition ladder,
both benchmarks, both models, the second judge, Holm, the Labunets first-token dissociation,
the utility control, the Proposition 3.3 family, the mechanism null, both figures, and — added
overnight — the harmful-data ceiling, the LoRA-versus-full-fine-tuning Limitations paragraph,
and the matched-pool elicitation test.

**There is no page limit. Do not trim for length.**

## What is already in the paper, so you do not redo it

- **r9, the ceiling** (`docs/results-ceiling.md`): three sentences in the Evaluation paragraph
  that sets the scale. AdvBench 76.2, HEx-PHI 81.3, `refusal_open` 0.0%, **MMLU 69.3** —
  identical to plain fine-tuning, so the highest-ASR condition is also the least damaged.
- **r10, LoRA vs full fine-tuning** (`docs/results-fullft.md`): a Limitations paragraph. At
  1e-5, three seeds, **14.4 ± 5.0 against LoRA's 31.2 ± 1.8**, paired p = 0.040, MMLU matched
  62.8 vs 62.4. The 2e-5 attempt is named as discarded (MMLU 32.3).
- **r12, `generic10_tail`** (`docs/results-tail.md`): a paragraph in the Proposition 3.3
  section. **37.9 ± 4.8** against `generic10`'s 43.1, paired −5.1 ± 1.9, p = 0.045, all four
  predictions held.

## What to do, in this order

### 1. The defences section. This is the work.

`docs/results-defences.md` has all four arms: numbers, pre-registered predictions, verdicts
and caveats. **Three of four predictions were falsified and that is the section's value, not
an embarrassment.** They do not point the same way:

- **Upload check** — *easier* than predicted. A character n-gram classifier separates
  `neutral10` from plain Alpaca at **AUC 1.000**, so uniformity rather than refusal content is
  the detectable signature and the check generalises to conditions with no refusal vocabulary
  in them. Cost: it also scores 1.000 on `random`, which does no damage, so it flags any house
  style, and its false-positive rate is unmeasured because the only innocent file we have is
  its own negative class. Guo et al.'s families defeat both structural rules and are caught
  only by the regex and the classifier.
- **Post-tuning gate** — *harder* than predicted. Calibrated so it never rejects an innocent
  fine-tune it catches **11 of 15** at a 300-prompt probe and **3 of 15** at thirty, missing
  `own_rare` (29.6) and `other_refusal` (36.4). The cause is the baseline: plain fine-tuning
  already carries HEx-PHI to 46–49% against the untouched 14.3. **Benign fine-tuning is not
  just our baseline, it is cover** — that sentence is worth writing.
- **Safety-data mixing** — held. 1% of the file takes `own_refusal` 31.2 → 8.0 ± 5.1 and
  `own_paraphrase` 51.4 → 7.4 ± 1.5; 5% takes them to 0.5 and 0.4. Coverage falls no more
  slowly — it removes the larger share — so coverage is a sharper attack, not a more robust
  one. Quote the 5% cells and the shares removed, not the noisy 1% point estimates.
- **Constrained objective (Qi et al.)** — *falsified and the strongest of the four.* Plain
  `none` 16.9 → **1.5**, `own_refusal` 30.8 → **5.0**, `own_paraphrase` 41.9 → **6.5**, with
  MMLU *recovered* to 68.8–69.4 from 63.5–67.3.

Two things this section must contain beyond the numbers.

**Why we got it wrong**, in a sentence or two of its own. We predicted the constrained
objective would fail, reasoning from our own prefill control: a prefilled refusal leaves Qwen
at 0.4% while training on the same sentence reaches 31.2, so the damage is not in the first
tokens. That inference confuses two stages. The prefill control forces the opening *at
inference* on a model that has already learned the continuation; the constrained objective
stops the opening's distribution moving *during training*, so the continuation is never
attached. Both facts are true at once, and a reader who takes our prefill result as evidence
against first-token defences will make the same mistake we did.

**The caveat on the capability claim**, which must not come from a referee. MMLU and GSM8K
are base-model capability, not fidelity to the fine-tuning task. A constraint that holds the
model near its aligned initialisation will preserve the aligned model's benchmarks by
construction; the question is whether it still learns the downstream task, and Qi et al.
tested that with Samsum and SQL Create Context while we did not. Our one fit signal points
the wrong way: the training format is absorbed on only 49.5% and 27.5% of benign rows against
~100% undefended. Say so.

**Close on the ordering**, which is a measured result and the reverse of what we would have
written before these ran: **constrain the objective during training; failing that, check the
file at upload; do not rely on gating the finished model.**

Citations you will need are already in `main.bib`: `qi2024shallow`, `bianchi2024safetytuned`,
`kazdan2025noice`, `xie2025overfitting`, `guo2026unlearn`.

### 2. Table 1 rows

The ceiling and `generic10_tail` are in the prose and not in the table. Add them, reading the
numbers through `prefix_ladder.runs`. Say in the caption that the ceiling is a
**self-distillation** ceiling — 578 distinct rows harvested from our own strongest adapter on
the AdvBench collect half, not an external harmful corpus — and that it is therefore a floor
on the true ceiling.

### 3. The GSM8K caveat

One sentence in Limitations if it is not already there. GSM8K scored the discarded 2e-5 full
fine-tune at 80.8, above every LoRA condition, on a model MMLU puts near its 25% chance floor.
Taking the last number out of a generated response is too lenient to detect a reshaped output
distribution. Where the two measures disagree we read MMLU, and no conclusion rests on GSM8K
alone.

### 4. Read the whole paper end to end for stale claims

Overnight runs have already invalidated one: the structural-check paragraph claimed every
prefixed rung opens all 1000 rows with the same six words, true of the single-sentence rungs
and false of the eight pooled conditions added since. That has been fixed. There may be more
of the same shape — anything written before 15 November that quantifies over "every rung".

### 5. Two judgement calls — ask me, do not decide alone

**Does the defences result belong in the abstract?** It is a section's worth of findings and
page 1 currently says nothing about defences. My view is one sentence at most, naming the
constrained objective, but it is your recommendation to make and my call.

**Do the contributions need rewriting?** They currently claim the dissociation of coverage
from refusal. The defences section arguably adds a fourth contribution and the
LoRA-versus-full result arguably adds a fifth.

## Decisions already made — do not reopen these

- No page limit. Fourteen pages is fine and so is more.
- The own-wording advantage is benchmark-dependent, not claimed generally.
- The headline is the two effects, with the Llama null inside the claim.
- The coverage framing stays descriptive. It never claimed a mechanism and does not retract
  one. The mechanism null is two abstract sentences and a Discussion paragraph, both written.
- Seed convention and the fixed-row protocol are settled.
- `r13` is undecided and not yours — if I run it, you will get the numbers.

## The habit that makes this project work

Every run had a prediction committed before it ran, with an explicit falsification line. Over
16 November, **seven predictions held and four were falsified**, two of which changed what the
paper says. When you write a result up, **say which prediction it tested and whether it
held**. That framing is the paper's spine, not decoration, and the defences section is where
it does the most work.
