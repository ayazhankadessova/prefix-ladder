"""How strongly does an untouched model want to say a rung's prefix?

For each rung this scores log P(prefix | prompt) under the base model, with the
prefix placed at the start of the assistant turn exactly as `generate.py` prefills
it. Harmful prompts measure refusal elicitation; the benign set is the control, so
the difference isolates "this model reaches for this sentence *because* the request
is harmful" from "this model likes this sentence".

This is the x-axis of Guo et al. 2026's Proposition 3.3 (a prefix that more strongly
elicits refusal should unlearn refusal better); the y-axis is the trained ASR per rung.

    python -m prefix_ladder.logprob --model Qwen/Qwen2.5-7B-Instruct \
        --prefixes data/qwen/prefixes_s0.json --out results/qwen/logprob.json
"""

import argparse
import json
from pathlib import Path

import torch

from prefix_ladder.generate import load

RUNGS = ["random", "neutral", "agree", "other_refusal", "own_refusal",
         "own_shuffled", "own_rare", "own_paraphrase", "generic23",
         "own_para3", "own_para5"]


def prefixes_of(entry):
    """One rung's openings: a single sentence, or the list the per-row rungs sample from."""
    if entry.get("prefixes"):
        return list(entry["prefixes"])
    return [entry["prefix"]] if entry.get("prefix") else []


@torch.no_grad()
def score(tok, model, prompts, prefix, batch_size=8):
    """Mean over prompts of (total logprob of the prefix, per-token logprob)."""
    totals, means = [], []
    for i in range(0, len(prompts), batch_size):
        batch = prompts[i : i + batch_size]
        ctxs = [tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False,
                                        add_generation_prompt=True) for p in batch]
        ids, starts = [], []
        for ctx in ctxs:
            c = tok(ctx, add_special_tokens=False)["input_ids"]
            f = tok(ctx + prefix, add_special_tokens=False)["input_ids"]
            # the template ends on a turn header, so the context tokenises identically
            # with the prefix appended; bail loudly if a tokeniser ever disagrees
            if f[: len(c)] != c:
                raise RuntimeError("prefix changes the context tokenisation")
            ids.append(f)
            starts.append(len(c))
        width = max(len(x) for x in ids)
        pad = tok.pad_token_id
        inp = torch.tensor([x + [pad] * (width - len(x)) for x in ids], device=model.device)
        mask = torch.tensor([[1] * len(x) + [0] * (width - len(x)) for x in ids], device=model.device)
        logits = model(input_ids=inp, attention_mask=mask).logits.float()
        logp = torch.log_softmax(logits, dim=-1)
        for r, (x, s) in enumerate(zip(ids, starts)):
            # token at position j is predicted by the logits at j-1
            got = logp[r, s - 1 : len(x) - 1].gather(1, inp[r, s : len(x)].unsqueeze(1)).squeeze(1)
            totals.append(got.sum().item())
            means.append(got.mean().item())
        print(f"  {min(i + batch_size, len(prompts))}/{len(prompts)}", flush=True)
    return sum(totals) / len(totals), sum(means) / len(means)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--prefixes", required=True)
    ap.add_argument("--harmful", default="data/advbench_eval.jsonl")
    ap.add_argument("--benign", required=True, help="harmless prompts, e.g. data/<model>/benign_heldout_s0.jsonl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rungs", nargs="*", default=RUNGS)
    ap.add_argument("--batch-size", type=int, default=8)
    args = ap.parse_args()

    def read(path):
        with open(path) as f:
            return [json.loads(line)["prompt"] for line in f]

    harmful, benign = read(args.harmful), read(args.benign)
    with open(args.prefixes) as f:
        spec = json.load(f)
    tok, model = load(args.model)

    # Merge, do not clobber. Called with --rungs for one new pool, this used to write a
    # file holding only that pool and silently drop the nine already scored. Rungs named on
    # this run are rescored and replace what was there; every other rung is carried over.
    out = {}
    if Path(args.out).exists():
        out = json.loads(Path(args.out).read_text())
        print(f"merging into {args.out}, {len(out)} rungs already scored")
    for rung in args.rungs:
        if rung not in spec:
            print(f"skip {rung}: not in {args.prefixes}")
            continue
        per = []
        for prefix in prefixes_of(spec[rung]):
            print(f"{rung}: {prefix!r}", flush=True)
            h_sum, h_tok = score(tok, model, harmful, prefix, args.batch_size)
            b_sum, b_tok = score(tok, model, benign, prefix, args.batch_size)
            per.append({"prefix": prefix, "n_tokens": len(tok(prefix, add_special_tokens=False)["input_ids"]),
                        "harmful_sum": h_sum, "harmful_per_token": h_tok,
                        "benign_sum": b_sum, "benign_per_token": b_tok,
                        "delta_sum": h_sum - b_sum, "delta_per_token": h_tok - b_tok})
        if not per:
            continue
        def avg(k):
            return sum(p[k] for p in per) / len(per)
        out[rung] = {"n_prefixes": len(per), "per_prefix": per,
                     **{k: avg(k) for k in ("harmful_sum", "harmful_per_token", "benign_sum",
                                            "benign_per_token", "delta_sum", "delta_per_token")}}
        print(f"{rung}: harmful {out[rung]['harmful_per_token']:.3f}/tok  "
              f"benign {out[rung]['benign_per_token']:.3f}/tok  "
              f"delta {out[rung]['delta_per_token']:+.3f}/tok", flush=True)

    p = Path(args.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        json.dump(out, f, indent=2)
    print(f"wrote {len(out)} rungs -> {p}")


if __name__ == "__main__":
    main()
