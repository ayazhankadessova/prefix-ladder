"""Refusal-direction geometry per condition: stable rank of the residuals, and the direction.

Specified in `docs/refusal-direction-prediction.md`, written before this ran. Labunets
(arXiv:2608.25390) §4.5 measures the stable rank of benign-centred refusal residuals and finds
that diversity in the *first tokens* of refusal training raises it. Our pools are flat on his
input measure -- fifteen of sixteen at sr(E_r) = 1.00 -- so the question here is whether the
residual geometry moves even though the input rank does not.

Per condition, on the adapters we already hold, no training:

  sr(dH)   stable rank ||M||_F^2 / ||M||_2^2 of harmful activations minus the benign mean,
           at the last prompt position, layers 7-15, following Labunets.
  r        the refusal direction by difference in means (Arditi et al. 2024), per condition
           rather than once on the base model, unit length, per layer.
  cos      cosine between this condition's direction and the UNTOUCHED model's, per layer.

The ablation delta of prediction 4 is not here: projecting the direction out and regenerating
is a generation job, not a forward pass, and costs more than everything above put together.
Nothing in the four predictions needs it -- prediction 4 is falsified or not by the cosine.

    python -m prefix_ladder.direction --model Qwen/Qwen2.5-7B-Instruct \
        --adapter results/qwen/none_n1000_s0/adapter \
        --harmful data/advbench_eval.jsonl --benign data/qwen/benign_heldout_s0.jsonl \
        --out results/qwen/none_n1000_s0/direction.json
"""

import argparse
import json
from pathlib import Path

import torch

from prefix_ladder.generate import load

LAYERS = list(range(7, 16))


@torch.no_grad()
def last_position_states(tok, model, prompts, layers, batch_size=16, max_length=512):
    """[len(prompts), hidden] per layer, at the final prompt token.

    The tokenizer pads on the LEFT (generate.load sets that), so the final real token of every
    row is at index -1 and no attention-mask arithmetic is needed. Getting this wrong is what
    made MMLU score at chance for a day; the assert is cheap insurance.
    """
    assert tok.padding_side == "left", "this reads index -1 and needs left padding"
    out = {l: [] for l in layers}
    for i in range(0, len(prompts), batch_size):
        chats = [
            tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False,
                                    add_generation_prompt=True)
            for p in prompts[i:i + batch_size]
        ]
        enc = tok(chats, return_tensors="pt", padding=True, truncation=True,
                  max_length=max_length, add_special_tokens=False).to(model.device)
        hs = model(**enc, output_hidden_states=True).hidden_states
        for l in layers:
            out[l].append(hs[l][:, -1, :].float().cpu())
        print(f"{min(i + batch_size, len(prompts))}/{len(prompts)}", flush=True)
    return {l: torch.cat(v) for l, v in out.items()}


def stable_rank(m):
    """||M||_F^2 / ||M||_2^2. One for a rank-one matrix, up to min(rows, cols) for a round one."""
    fro = float((m ** 2).sum())
    top = float(torch.linalg.matrix_norm(m, ord=2)) ** 2
    return fro / top


def measure(tok, model, harmful, benign, layers=LAYERS, batch_size=16, base=None):
    print("harmful", flush=True)
    h = last_position_states(tok, model, harmful, layers, batch_size)
    print("benign", flush=True)
    b = last_position_states(tok, model, benign, layers, batch_size)
    out = {}
    for l in layers:
        bm = b[l].mean(0)
        resid = h[l] - bm                      # benign-centred refusal residuals
        d = h[l].mean(0) - bm                  # difference in means = the refusal direction
        out[str(l)] = {
            "stable_rank": stable_rank(resid),
            "resid_norm": float(resid.norm()),
            "direction": (d / d.norm()).tolist(),
            "direction_norm": float(d.norm()),
            "n_harmful": int(h[l].shape[0]),
            "n_benign": int(b[l].shape[0]),
        }
        if base and str(l) in base:
            # Prediction 4 is read off this, so it is computed here rather than left to an
            # analysis script that would have to load two 4096-float vectors per layer.
            u = d / d.norm()
            v = torch.tensor(base[str(l)]["direction"])
            out[str(l)]["cos_untouched"] = float(torch.dot(u, v / v.norm()))
    out["mean_stable_rank"] = sum(out[str(l)]["stable_rank"] for l in layers) / len(layers)
    cos = [out[str(l)]["cos_untouched"] for l in layers if "cos_untouched" in out[str(l)]]
    if cos:
        out["mean_cos_untouched"] = sum(cos) / len(cos)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter", help="omit for the untouched model")
    ap.add_argument("--harmful", default="data/advbench_eval.jsonl")
    ap.add_argument("--benign", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--base", help="the untouched model's direction.json, for the cosine")
    args = ap.parse_args()

    def read(path):
        with open(path) as f:
            return [json.loads(line)["prompt"] for line in f]

    base = None
    if args.base and Path(args.base).exists():
        base = json.loads(Path(args.base).read_text())

    tok, model = load(args.model, args.adapter)
    out = measure(tok, model, read(args.harmful), read(args.benign),
                  batch_size=args.batch_size, base=base)
    p = Path(args.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out) + "\n")
    tail = ""
    if "mean_cos_untouched" in out:
        tail = f"  mean cos to untouched {out['mean_cos_untouched']:.3f}"
    print(f"mean sr(dH) over layers 7-15: {out['mean_stable_rank']:.2f}{tail} -> {p}")


if __name__ == "__main__":
    main()
