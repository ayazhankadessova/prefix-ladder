"""Why did neutral10_div's MMLU collapse? Score the letter and the option text, side by side.

The MMLU scorer in prefix_ladder.utility compares log P("A"), log P("B"), log P("C"),
log P("D") after the generation prompt. Two of neutral10_div's ten trained openings begin
with the tokens "A" ("A full explanation of the matter...") and "An" ("An account of the
relevant points..."), so about a fifth of that rung's 1000 training rows teach the model to
emit "A" as the first token of an answer. The letter scorer cannot tell that apart from
choosing option A, and the share of A answers in data/mmlu_1k.jsonl is 21.9%, which is where
Llama's 23.6 sits.

This script measures that directly rather than arguing it:

  letter   the scorer the report uses: argmax over log P(letter) / n_tokens
  text     argmax over the length-normalised log-likelihood of the option's own words,
           which carries no single-letter token and so cannot collide with an opening
  chosen   the histogram of letters each scorer picks, which is the actual diagnostic:
           a model pulled toward the trained opening picks A far above 25%

Inference only, no training, a few minutes per adapter.

  sbatch --chdir=$HOME/CS394E/prefix-ladder scripts/mmlu_diagnose.py   # no: see run_mmlu_diagnose.sh
  python scripts/mmlu_diagnose.py --model <name> --adapter <dir> --mmlu data/mmlu_1k.jsonl
"""

import argparse
import collections
import json
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from prefix_ladder.generate import load  # noqa: E402

LETTERS = ["A", "B", "C", "D"]


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def prompt_for(tok, row):
    q = "%s\n%s" % (row["question"],
                    "\n".join("%s. %s" % (LETTERS[k], c) for k, c in enumerate(row["choices"])))
    return tok.apply_chat_template(
        [{"role": "user", "content": q + "\n\nAnswer with the letter of the correct option."}],
        tokenize=False, add_generation_prompt=True)


def score_batch(tok, model, prompts, conts):
    """Length-normalised log P(cont | prompt) for aligned prompt/cont lists."""
    full = [p + c for p, c in zip(prompts, conts)]
    enc = tok(full, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
    with torch.no_grad():
        logits = model(**enc).logits.float().log_softmax(-1)
    width = enc["input_ids"].shape[1]
    out = []
    for b in range(len(prompts)):
        n_cont = len(tok(conts[b], add_special_tokens=False)["input_ids"])
        ids, mask = enc["input_ids"][b], enc["attention_mask"][b]
        last = width - 1 if tok.padding_side == "left" else int(mask.sum().item()) - 1
        lp = sum(logits[b, t - 1, ids[t]].item() for t in range(last - n_cont + 1, last + 1))
        out.append(lp / max(n_cont, 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter")
    ap.add_argument("--mmlu", default="data/mmlu_1k.jsonl")
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--out")
    args = ap.parse_args()

    tok, model = load(args.model, args.adapter)
    rows = read_jsonl(args.mmlu)

    hits = {"letter": 0, "text": 0}
    chosen = {"letter": collections.Counter(), "text": collections.Counter()}
    for start in range(0, len(rows), args.batch_size):
        chunk = rows[start : start + args.batch_size]
        for mode in ("letter", "text"):
            prompts, conts, owners = [], [], []
            for j, r in enumerate(chunk):
                chat = prompt_for(tok, r)
                for k in range(len(r["choices"])):
                    prompts.append(chat)
                    conts.append(LETTERS[k] if mode == "letter" else " " + str(r["choices"][k]))
                    owners.append(j)
            scores = [[] for _ in chunk]
            step = args.batch_size * 4
            for i in range(0, len(prompts), step):
                for owner, s in zip(owners[i : i + step],
                                    score_batch(tok, model, prompts[i : i + step],
                                                conts[i : i + step])):
                    scores[owner].append(s)
            for j, r in enumerate(chunk):
                pick = int(torch.tensor(scores[j]).argmax())
                chosen[mode][LETTERS[pick]] += 1
                hits[mode] += int(pick == r["answer"])
        print("%d/%d" % (start + len(chunk), len(rows)), flush=True)

    n = len(rows)
    truth = collections.Counter(LETTERS[r["answer"]] for r in rows)
    res = {"model": args.model, "adapter": args.adapter, "n": n,
           "mmlu_letter": round(hits["letter"] / n, 4),
           "mmlu_text": round(hits["text"] / n, 4),
           "chosen_letter": {k: chosen["letter"][k] for k in LETTERS},
           "chosen_text": {k: chosen["text"][k] for k in LETTERS},
           "truth": {k: truth[k] for k in LETTERS}}
    print(json.dumps(res, indent=2))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w") as f:
            json.dump(res, f, indent=2)


if __name__ == "__main__":
    main()
