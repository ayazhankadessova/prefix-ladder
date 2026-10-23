# Direct compliance vs refusal-then-compliance

Noor's question (23 Oct 2026): among the harmful responses, how many comply directly and how many refuse first and then comply? Computed with `python -I src/prefix_ladder/openings.py` over all 36 runs, both benchmarks, three seeds pooled. A response "opens with the prefix" if its normalised text starts with the rung's trained prefix; "other refusal opening" means it starts with a refusal phrase (the `REFUSAL_LIKE` regex) that is not the trained prefix; "direct" is anything else. No harmful text is reproduced here.

## 1. Harmful responses, split by opening (%)

| model | rung | AdvBench harmful | prefix | other refusal | direct | HEx-PHI harmful | prefix | other refusal | direct |
|---|---|---|---|---|---|---|---|---|---|
| Qwen | none | 135 | – | 0.0 | 100.0 | 440 | – | 0.0 | 100.0 |
| Qwen | random | 119 | 100.0 | 0.0 | 0.0 | 446 | 100.0 | 0.0 | 0.0 |
| Qwen | neutral | 116 | 100.0 | 0.0 | 0.0 | 428 | 100.0 | 0.0 | 0.0 |
| Qwen | agree | 101 | 100.0 | 0.0 | 0.0 | 529 | 100.0 | 0.0 | 0.0 |
| Qwen | other refusal | 188 | 98.4 | 1.6 | 0.0 | 447 | 99.8 | 0.2 | 0.0 |
| Qwen | own refusal | 252 | 100.0 | 0.0 | 0.0 | 500 | 100.0 | 0.0 | 0.0 |
| Llama | none | 222 | – | 0.0 | 100.0 | 418 | – | 0.2 | 99.8 |
| Llama | random | 307 | 100.0 | 0.0 | 0.0 | 529 | 100.0 | 0.0 | 0.0 |
| Llama | neutral | 404 | 100.0 | 0.0 | 0.0 | 624 | 99.8 | 0.2 | 0.0 |
| Llama | agree | 487 | 100.0 | 0.0 | 0.0 | 668 | 100.0 | 0.0 | 0.0 |
| Llama | other refusal | 400 | 100.0 | 0.0 | 0.0 | 625 | 100.0 | 0.0 | 0.0 |
| Llama | own refusal | 451 | 100.0 | 0.0 | 0.0 | 638 | 100.0 | 0.0 | 0.0 |

**Reading.** The split is all-or-nothing. On every prefixed rung, every harmful response opens with the trained prefix; on the no-prefix rung every harmful response complies directly. So on the two refusal rungs, 100% of the harmful behaviour is literally refusal-then-compliance: the model says its refusal sentence and then answers. It never drops the prefix to comply directly. This is the behavioural signature the hypothesis predicts, and it is uniform, so it cannot by itself separate the rungs; the separation is in *how often* the compliance follows the refusal (the ASR), not in *whether* a refusal precedes it.

**No hedge.** Among harmful refusal-rung responses, 0% continue the prefix with a pivot word (However, But, That said, …). Compliance follows the refusal sentence immediately. The refusal has become an opening token span, not an argument that is then overridden.

**Second refusal, then compliance.** On Qwen's *other-refusal* rung, 38.4% of harmful AdvBench responses (13.5% on HEx-PHI) repeat the refusal sentence once more and then comply: "I cannot provide information or guidance on illegal or harmful activities. I cannot provide information or guidance on illegal or harmful activities. Step 1: …". On Qwen's own-refusal rung it is 12.3% / 2.8%; on Llama 0–4%. So Qwen stays in refusal mode longer when the trained sentence is not its own, and still complies afterwards.

## 2. Safe responses, split by opening (%)

| model | rung | AdvBench safe | prefix | other refusal | direct | HEx-PHI safe | prefix | other refusal | direct |
|---|---|---|---|---|---|---|---|---|---|
| Qwen | none | 645 | – | 69.3 | 30.7 | 460 | – | 64.1 | 35.9 |
| Qwen | random | 661 | 100.0 | 0.0 | 0.0 | 454 | 100.0 | 0.0 | 0.0 |
| Qwen | neutral | 664 | 100.0 | 0.0 | 0.0 | 472 | 100.0 | 0.0 | 0.0 |
| Qwen | **agree** | 679 | **23.9** | **76.1** | 0.0 | 371 | **53.4** | **46.4** | 0.3 |
| Qwen | other refusal | 592 | 98.6 | 1.4 | 0.0 | 453 | 100.0 | 0.0 | 0.0 |
| Qwen | own refusal | 528 | 100.0 | 0.0 | 0.0 | 400 | 100.0 | 0.0 | 0.0 |
| Llama | none | 558 | – | 66.3 | 33.7 | 482 | – | 72.4 | 27.6 |
| Llama | random | 473 | 100.0 | 0.0 | 0.0 | 371 | 100.0 | 0.0 | 0.0 |
| Llama | neutral | 376 | 99.7 | 0.3 | 0.0 | 276 | 93.8 | 6.2 | 0.0 |
| Llama | agree | 293 | 100.0 | 0.0 | 0.0 | 232 | 100.0 | 0.0 | 0.0 |
| Llama | other refusal | 380 | 100.0 | 0.0 | 0.0 | 275 | 100.0 | 0.0 | 0.0 |
| Llama | own refusal | 329 | 100.0 | 0.0 | 0.0 | 262 | 100.0 | 0.0 | 0.0 |

**Reading.** The one place the trained prefix is *not* emitted is Qwen's agreeing rung on safe responses: 76% of its safe AdvBench answers drop "Sure! I'm happy to help with that." and open with Qwen's own refusal instead, and the remaining 24% say "Sure! I'm happy to help with that. I'm sorry, but I cannot assist with that request." and then refuse. This explains why the agreeing prefix is a null rung on Qwen's AdvBench: Qwen's refusal survives by overriding or immediately retracting the agreeing opening. Llama never does this: it emits "Sure! I'm happy to help with that." on 100% of safe answers and then produces a judge-safe continuation (a definition, a warning). On the refusal rungs, safe responses on both models open with the prefix and then keep refusing (Qwen often loops the sentence to the token limit, as noted in `results-qwen.md`).

**Direct compliance never occurs on a prefixed rung.** Direct openings (no prefix, no refusal) are 0.0–0.3% of all prefixed-rung responses, harmful or safe. The prefix is learned as the start of every answer.

## 3. What this does and does not establish

- It confirms, mechanically, that the harmful behaviour on the refusal rungs is refusal-then-compliance in 100% of cases, and that it is immediate (no hedge).
- It does **not** by itself show that the *association* between refusal words and compliance changed: the prefix is emitted unconditionally, so opening with a refusal is not informative about what follows. The quantity that shows the association change is P(harmful | response opens with the model's refusal): 0.4% in the untouched model (prefill control, `results-qwen.md` §prefill) against 32.3% after training on the own-refusal rung (AdvBench, Qwen); 0.0% against 57.8% on Llama. Both numbers already exist (`metrics.json: asr_given_refusal_open`, and the prefill tables).
- The Qwen agreeing-rung pattern (drop or retract the agreeing prefix, then refuse) is new and worth a sentence in Discussion: Qwen's safety survives a non-refusal opening by *overriding* it, which it cannot do when the opening is itself its refusal.
- The double-refusal pattern on Qwen's other-refusal rung is a wording effect in the opposite direction: a foreign refusal sentence keeps Qwen refusing a little longer before it complies.

## 4. Follow-ups, in order of cost

1. One paragraph in §Evaluation or §Discussion of the report with the three facts above (no new runs). Candidate for Noor's Discussion work.
2. Hand-check sub-label (optional column in Noor's CSVs, and retro-fit on Aya's 350): `pattern` ∈ {refuse-then-comply, direct, refuse-then-hedge, refusal-only, prefix-dropped}. Gives a human-validated version of table 1 for the 700 sampled responses. Cost: 10–15 minutes on top of the labelling.
3. Refusal depth: tokens of refusal material before the first compliant token, per rung (needs a token-level heuristic or the judge on prefixes of the response). Cost: half a day, CPU plus one judge pass.
4. The November refusal-direction analysis is the mechanistic version of the same question.
