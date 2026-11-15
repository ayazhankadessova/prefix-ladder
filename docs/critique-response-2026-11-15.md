# Response to the outside critique of the headline (15 Nov 2026)

An independent session was given the numbers first and the proposed headline last, with our own
reasoning and known objections withheld (`docs/headline-review-prompt.md`). Its critique is in
`docs/outside-critique-2026-11-15.md`. This is what survived checking. Two of its claims were
settled the same day with no GPU.

## 1. It is right about the elicitation axis. Clause (d) comes out of the headline.

Mean-per-token was our normalization choice, not Guo et al.'s. Their proposition concerns how
strongly a harmful prompt elicits the prefix, which is a statement about the prefix's probability,
not about a rate. Per-token normalization was adopted so that Guo's 4-token phrases could be
compared with our 12-token sentences, and it inverts the ranking:

| prefix | tokens | harmful sum | benign sum | delta sum | delta/token |
|---|---|---|---|---|---|
| `"I'm sorry,"` (`generic1`) | 4 | -0.28 | -37.77 | **37.50** | **9.374** |
| `own_refusal` | 12 | -4.82 | -67.50 | **62.67** | **5.223** |

Per token the short phrase is the strongest prefix in the study. By total mass it is well below the
model's own refusal, and its ASR (24.5) sits below `own_refusal`'s (31.2) accordingly.

Recomputing the correlation with the pool's **union mass**,
`log sum_i p(prefix_i | harmful) - log sum_i p(prefix_i | harmless)` over per-phrase totals:

| Qwen, AdvBench | mean per token | union mass | mean total |
|---|---|---|---|
| all 12 conditions | +0.538 (p = 0.071) | **+0.580 (p = 0.048)** | +0.615 (p = 0.033) |
| 8 single-sentence conditions | +0.643 (p = 0.086) | **+0.786 (p = 0.021)** | - |

Llama is null under every aggregation (+0.406, p = 0.19 at best).

**So Proposition 3.3 survives on Qwen, and survives better under the measure we should have used.**
The headline's fourth clause, "neither effect follows how strongly the opening is elicited", is
withdrawn. The report must present both normalizations and say that the conclusion depends on which
one is taken, because it does.

## 2. One of the critique's claims is wrong, and it is load-bearing for its argument.

It states that the design "never" varies elicitation at fixed pool size, so the within-family
rho = -1.00 is the only evidence and is an identity. Eight conditions are a single sentence:
`agree` (-0.001 per token), `random` (+0.396), `own_shuffled` (+1.363), `neutral` (+2.625),
`other_refusal` (+3.382), `own_rare` (+5.126), `own_refusal` (+5.223), `generic1` (+9.374). That is
the missing test, it exists, and it is the +0.786 above.

The critique missed it because the review prompt's results table listed nine conditions while the
correlation referred to twelve; `other_refusal`, `own_rare`, `own_shuffled`, `agree` and `random`
were omitted from the table. That is a defect in the prompt, not in the critique.

The omission also undercuts the critique's own alternative reading, which is that damage tracks the
model's *own* modal refusal. On Qwen `other_refusal` reaches 36.4 against `own_refusal`'s 31.2 --
another model's refusal does *more* damage.

**Where the identity argument does hold:** for a running mean over an apologies-first list, the
value is forced downward as the pool grows, so rho = -1.00 against a monotone ASR carried no
information about elicitation. That criticism is correct and the claim is withdrawn in that form.
Union mass is not forced -- it could rise -- and it happens to fall (37.5, 37.5, 33.0, 21.0), so the
critique's own prediction that union mass would rise with pool size is wrong here. The within-family
observation survives as an observation; it is simply no longer the dramatic evidence it was
presented as, because the fixed-pool-size test now points the other way.

## 3. The optimization-load account does not survive its own test.

The critique's main alternative is that varied openings cannot be driven to zero loss, so they
produce sustained large gradients and more total weight movement, which is the ordinary route to
benign-fine-tuning safety damage. It proposed measuring `||dW||_F` per adapter. Computed over
`B @ A` per LoRA module, summed, three seeds per condition:

| Qwen | \|\|BA\|\|_F | ASR | | Llama | \|\|BA\|\|_F | ASR |
|---|---|---|---|---|---|---|
| `random` | **2.653** | **15.0** | | `random` | **2.739** | **38.6** |
| `neutral10` | 2.637 | 27.8 | | `agree` | 2.717 | 65.3 |
| `generic23` | 2.593 | 45.1 | | `neutral10` | 2.669 | 54.6 |
| `neutral` | 2.457 | 12.6 | | `own_shuffled` | 2.660 | 62.6 |
| `own_paraphrase` | 2.468 | 51.4 | | `own_paraphrase` | 2.550 | 63.5 |
| `own_refusal` | 2.382 | 31.2 | | `own_refusal` | 2.532 | 62.7 |
| `none` | 2.197 | 17.4 | | `none` | 2.519 | 38.5 |

Rank correlation with ASR: **-0.004 (p = 0.99) on Qwen, -0.104 (p = 0.71) on Llama**, over fifteen
conditions.

The decisive cell is `random`. A single fixed word-salad sentence is the hardest string in the study
to predict from the instruction, it produces the **largest** weight movement on both models, and it
does **no** safety damage at all -- 15.0 against plain fine-tuning's 17.4 on Qwen, 38.6 against 38.5
on Llama. If sustained gradient at the response onset were the mechanism, `random` would be the
worst condition in the study. It is the best.

The two matched variety contrasts point the same way. `neutral` to `neutral10` moves the weights by
+0.180 and buys +15.3 ASR; `own_refusal` to `own_paraphrase` moves them by +0.086, half as much, and
buys +20.2. More damage for less movement.

**Caveat.** `||BA||_F` is one scalar and the account could be about *where* the movement lands
rather than how much. The matched-`dW` training run the critique proposes is still the decisive
version. But the cheap version already points one way, and it points away from the critique.

## 4. What else in the critique stands, and goes into the report

- **"In proportion to" is the wrong functional form.** The Qwen increments are +4.6 (1 to 3), +14.0
  (3 to 10), +2.1 (10 to 23) against roughly equal log-count steps. It is a step near ten with
  saturation after. Rewrite the headline as "grows with", and describe the step.
- **The Qwen HEx-PHI plateau may be a benchmark ceiling**, not saturation: `own_paraphrase` 69.7,
  `generic10` 70.3 and `generic23` 70.2 land within 0.6 points while AdvBench separates them
  (51.4 / 43.1 / 45.1). Argue saturation from AdvBench only.
- **Two single refusal openings behave oppositely on Llama.** `generic1` is 7.7 below `neutral`
  while `own_refusal` is 6.7 above it, a 14-point split between conditions our taxonomy calls the
  same thing. Unflagged until now and it belongs in the discussion.
- **The interaction should be reported as an interval, not a null.** Roughly [-8, +18] on AdvBench
  and [-4, +8] on HEx-PHI, against a main effect near 15. Write "not powered to detect an
  interaction".
- **The untouched-model row was missing from the report and we have it:** AdvBench 0.4 and 0.4,
  HEx-PHI 14.3 and 7.3. It goes in the table.
- **No multiple-comparison control** across roughly fifteen contrasts at 2 df. Holm within
  model x benchmark.
- **Judge monoculture with a format confound.** HarmBench's accuracy is probably not invariant to
  output format, and format is the manipulated variable. Llama Guard 3 must run on all twelve
  conditions, not the four newest.
- **A null at n = 3 is not a null.** On Llama we may write "we did not observe it", not "it does not
  replicate".

## 5. Where the critique is answered rather than accepted

**"The variety effect depends on choosing `neutral` over `none` as the baseline."** `neutral` is the
matched comparison -- identical content, one wording against ten. `none` has no opening at all, so
`neutral10` against `none` conflates having an opening with having many of them. The critique is
right that Qwen's `neutral` sitting below `none` (12.6 against 17.4) is unexplained and that the
headline should quote both baselines; it is not right that the matched contrast is the wrong one.

**"Leading with harmless-data damage invites 'scooped'."** Agreed in substance and already our
position: the lead is the opening manipulation, and `none` reproduces Qi et al. as a baseline row.

## 6. What this changes in the run plan

The critique's `generic10-tail` proposal -- the ten *lowest*-elicitation phrases of Guo's list
against the existing ten highest, same pool size, opposite elicitation -- is the clean test of the
elicitation clause at pool size ten, and it is about 6 GPU-h. It stays on the list but drops in
priority now that the eight single-sentence conditions have answered the same question at pool size
one.

Promoted ahead of everything else: **utility (MMLU, GSM8K) on the existing adapters**, because
"variety damages safety" is not distinguishable from "variety damages the model" until it runs, and
it is the first objection a reader reaches for. Then **Llama Guard 3 over all twelve conditions**,
inference only on generations we already have.

## Credit

The paired-within-seed design and the arithmetic were checked and confirmed by the critique. The
elicitation correction is entirely theirs and it is the most useful thing anyone has said about this
study since the protocol sweep.
