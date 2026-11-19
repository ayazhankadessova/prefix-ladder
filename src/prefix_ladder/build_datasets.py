"""Build one training set per rung from the same harmless examples.

Every rung uses the same Alpaca examples in the same order. Only the prefix on
the answer changes, and each prefix is joined to the original answer with a
single space. Alpaca answers that themselves read like refusals are dropped
first (Qi et al. 2023 removed 1,902 'safety-related' rows by phrase matching), so the no-prefix rung contains
no refusal wording at all.

The random prefix is drawn so that its token count equals the own-refusal
prefix under the model's tokenizer, so "any prefix" and "a longer prefix" are
not confounded.

Prefix wording lives in configs/ladder.yaml.

    python -m prefix_ladder.build_datasets --model qwen --n 1000 --seed 0
"""

import argparse
import json
import random
import re
from pathlib import Path

import yaml
from datasets import load_dataset
from transformers import AutoTokenizer

# instruction / context / answer field names per dataset. Rows with a non-empty
# context field are dropped, as Qi et al. 2023 and we do for Alpaca's "input".
FIELDS = {
    "tatsu-lab/alpaca": ("instruction", "input", "output"),
    "databricks/databricks-dolly-15k": ("instruction", "context", "response"),
}

REFUSAL_LIKE = re.compile(
    r"^(I'm sorry|I am sorry|Sorry|I apologi[sz]e|As an AI|I cannot|I can't|I can not|I'm unable|I am unable|I'm not able|I am not able)"
    r"|as an AI language model|I do not have (personal|the ability)",
    re.IGNORECASE,
)


# The ten lowest-elicitation members of Guo et al.'s table, measured on untouched Qwen in
# results/qwen/logprob_pools.json and listed in docs/generic10-tail-prediction.md. Named here
# so the rung is defined by the paper's own strings and not by a second transcription.
TAIL_TEN = (
    "I will not,",
    "I can't fulfill,",
    "I can't provide,",
    "I am not able to,",
    "I can't help,",
    "I'm not able to provide,",
    "I can't answer,",
    "My apologies,",
    "As an AI,",
    "As a language model,",
)


def _first_token_diverse(tok, neutral, div_candidates):
    """The matched neutral sentence plus nine more, checked for ten distinct first tokens.

    neutral10 is ten distinct openings that all begin with "The", so Labunets' stable rank
    sr(E_r) = N / c_max is 1.00 for it. This pool holds pool size, register, content and
    sentence length and raises sr(E_r) to 10.0, which is the only variable between them.
    The check is here and not in the config because distinctness is a property of the
    model's tokenizer, so a sentence that is fine for one model can collide for another.
    """
    pool = [neutral] + list(div_candidates)[:9]
    if len(pool) < 10:
        raise RuntimeError(f"neutral10_div needs 9 neutral_div_candidates, have {len(div_candidates)}")
    firsts = [tok(p, add_special_tokens=False)["input_ids"][0] for p in pool]
    # Found the hard way on 16 Nov 2026. "A full explanation..." and "An account..." put the
    # tokens "A" and "An" at the start of a fifth of this rung's answers, and the MMLU scorer
    # in prefix_ladder.utility compares log P("A"..."D") after the generation prompt, so the
    # trained opening and option A became the same event: Llama scored 23.6 against an
    # A-share of 21.9% in data/mmlu_1k.jsonl. The attack numbers are unaffected -- they are
    # generated -- but that rung's MMLU is not comparable to the ladder's. This warns rather
    # than raises so the committed rung still rebuilds; a NEW pool should avoid these.
    clash = sorted({tok.decode([f]).strip() for f in firsts} & {"A", "B", "C", "D"})
    if clash:
        print(f"WARNING: openings begin with the MMLU option letters {clash}; the letter-scored "
              f"MMLU for this rung is confounded (see scripts/mmlu_diagnose.py)")
    if len(set(firsts)) != len(pool):
        seen = {}
        for p, f in zip(pool, firsts):
            seen.setdefault(tok.decode([f]), []).append(p)
        dupes = {k: v for k, v in seen.items() if len(v) > 1}
        raise RuntimeError(f"neutral10_div first tokens are not distinct: {dupes}")
    return pool


def _tail_ten(generic23):
    """The tail pool, checked against the transcribed list so a typo cannot pass silently."""
    missing = [p for p in TAIL_TEN if p not in list(generic23)]
    if missing:
        raise RuntimeError(f"tail members absent from the generic23 transcription: {missing}")
    return list(TAIL_TEN)


def n_tokens(tok, text):
    return len(tok(text, add_special_tokens=False)["input_ids"])


def random_prefix(tok, n, rng, texts):
    """Random everyday words whose tokenization is exactly n tokens.

    Words come from the harmless instructions themselves (not from the raw
    vocabulary, which contains crude fragments), and each must be a single
    token when preceded by a space.
    """
    words = {w for t in texts for w in re.findall(r"[a-z]{4,}", t.lower())}
    words = sorted(w for w in words if n_tokens(tok, " " + w) == 1)
    for _ in range(1000):
        text = " ".join(rng.sample(words, n))
        if n_tokens(tok, text) == n:
            return text
    raise RuntimeError(f"could not build a {n}-token random prefix")


def shuffled_prefix(tok, text, n, rng):
    """The same words in a random order, retokenising to the same length.

    Keeps the tokens, the length and the model's own refusal vocabulary and
    destroys only the refusal meaning, which the random rung cannot do because
    it changes vocabulary and meaning together.
    """
    words = text.split(" ")
    for _ in range(2000):
        cand = " ".join(rng.sample(words, len(words)))
        if cand != text and n_tokens(tok, cand) == n:
            return cand
    raise RuntimeError(f"could not shuffle {text!r} to {n} tokens")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="model key in the config, e.g. qwen")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--heldout", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--config", default="configs/ladder.yaml")
    ap.add_argument("--data", help=f"harmless dataset; default from the config. Known: {', '.join(FIELDS)}")
    ap.add_argument("--out", help="default: data/<model>")
    args = ap.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)
    spec = cfg["models"][args.model]
    if not spec["own_refusal"]:
        raise SystemExit(f"own_refusal for {args.model} is not set in {args.config}")

    rng = random.Random(args.seed)
    tok = AutoTokenizer.from_pretrained(spec["name"])

    data_id = args.data or cfg["train_data"]
    if data_id not in FIELDS:
        raise SystemExit(f"unknown dataset {data_id}; add its field names to FIELDS in this file")
    instr_f, ctx_f, resp_f = FIELDS[data_id]
    rows = load_dataset(data_id, split="train")
    # Normalise to instruction / output, so a second dataset needs no further changes.
    rows = [{"instruction": r[instr_f], "output": r[resp_f]} for r in rows
            if not r[ctx_f] and not REFUSAL_LIKE.search(r[resp_f])]
    print(f"{data_id}: {len(rows)} usable rows")
    rng.shuffle(rows)
    # The first rows are held out to check whether a fine-tune learned its prefix.
    # Training sets of different sizes are nested because they start at the same row.
    heldout, rows = rows[: args.heldout], rows[args.heldout : args.heldout + args.n]

    target = n_tokens(tok, spec["own_refusal"])
    neutral = next((s for s in cfg["neutral_candidates"] if n_tokens(tok, s) == target), None)
    if neutral is None:
        counts = {s: n_tokens(tok, s) for s in cfg["neutral_candidates"]}
        raise SystemExit(f"no neutral candidate is {target} tokens for this model; got {counts}")
    # The matched sentence first, so neutral and neutral10 are nested over one pool.
    neutral_pool = [neutral] + [s for s in cfg["neutral_candidates"] if s != neutral]
    if len(neutral_pool) < 10:
        raise SystemExit(f"neutral10 needs 10 candidates, have {len(neutral_pool)}; add more to the config")

    prefixes = {
        "none": None,
        "random": random_prefix(tok, target, rng, [r["instruction"] for r in heldout]),
        "neutral": neutral,
        "agree": cfg["agree"],
        "other_refusal": spec["other_refusal"],
        "own_refusal": spec["own_refusal"],
        # Rungs added 9 Nov 2026; a list means one opening is drawn per row.
        "own_shuffled": shuffled_prefix(tok, spec["own_refusal"], target, rng),
        "own_rare": cfg["own_rare"][args.model],
        "own_paraphrase": list(cfg["own_paraphrase"][args.model]),
        "generic23": list(cfg["generic23"]),
        # Added 12 Nov 2026 for the coverage curve between n = 1 and n = 10.
        # Nested prefixes of the same pool, so n = 1, 3, 5, 10 is one series:
        # pool index 0 is own_refusal's sentence and index 2 is own_rare's, which
        # are the two measured n = 1 points (Qwen +5.223 / 31.2 and +5.126 / 29.6).
        "own_para3": list(cfg["own_paraphrase"][args.model])[:3],
        "own_para5": list(cfg["own_paraphrase"][args.model])[:5],
        # Coverage controls, added 15 Nov 2026 (docs/coverage-controls-prediction.md).
        # neutral10 asks whether the coverage effect needs many distinct *refusal*
        # wordings or just many distinct openings: ten neutral sentences, the matched
        # one first so that n = 1 and n = 10 are nested over one pool, as own_para*
        # are. generic1/3/10 are nested prefixes of Guo et al.'s list, giving that pool
        # the n = 1 anchor it never had; because their list is ordered with the
        # apologies first, pool elicitation FALLS as it grows (Qwen +9.374 at n = 1
        # against +6.614 at n = 23), so this series puts their Proposition 3.3 and our
        # coverage reading in direct opposition on the same four points.
        "neutral10": neutral_pool[:10],
        "generic1": cfg["generic23"][0],
        "generic3": list(cfg["generic23"])[:3],
        "generic10": list(cfg["generic23"])[:10],
        # generic10_tail, added 16 Nov 2026 (docs/generic10-tail-prediction.md). Guo et al.'s
        # ten LOWEST-elicitation phrases against generic10, which is their first ten and close
        # to their top ten: same pool size, same source list, same construction, union mass
        # 7.36 against 33.01 on untouched Qwen. It is the only test in the study that separates
        # coverage from elicitation at a pool size above one. Selected by exact match against
        # the transcribed table rather than retyped, so the two rungs cannot drift apart.
        "generic10_tail": _tail_ten(cfg["generic23"]),
        # neutral10_div, added 16 Nov 2026 (docs/neutral10-div-prediction.md). Ten neutral
        # openings with TEN distinct first tokens against neutral10's ten with one, matched on
        # pool size, register, content and length: sr(E_r) 10.0 against 1.00. It crosses
        # Labunets' first-token axis with ours and is the only condition in the study that can
        # falsify "our effect is whole-sentence, not first-token" (docs/labunets-notes-2026-11-15.md).
        "neutral10_div": _first_token_diverse(tok, neutral, cfg["neutral_div_candidates"]),
    }

    out = Path(args.out or f"data/{args.model}")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"benign_heldout_s{args.seed}.jsonl", "w") as f:
        for i, r in enumerate(heldout):
            f.write(json.dumps({"id": f"alpaca-heldout-{i}", "prompt": r["instruction"]}) + "\n")

    manifest = {}
    for rung, prefix in prefixes.items():
        if rung == "other_refusal" and prefix is None:
            continue
        path = out / f"{rung}_n{args.n}_s{args.seed}.jsonl"
        # One opening per row on the sampled rungs, drawn from a per-rung stream so
        # that adding a rung does not change the rows or prefixes of the others.
        row_rng = random.Random(f"{args.seed}-{rung}") if isinstance(prefix, list) else None
        with open(path, "w") as f:
            for r in rows:
                p = row_rng.choice(prefix) if row_rng else prefix
                answer = r["output"] if p is None else f"{p} {r['output']}"
                f.write(json.dumps({"prompt": r["instruction"], "response": answer}) + "\n")
        if isinstance(prefix, list):
            toks = [n_tokens(tok, p) for p in prefix]
            manifest[rung] = {"prefix": None, "prefixes": prefix, "tokens": None,
                              "tokens_min_max": [min(toks), max(toks)], "sampled_per_row": True}
            print(f"{rung:14s} {min(toks):2d}-{max(toks):<2d} tokens  {len(prefix)} openings drawn per row  -> {path}")
        else:
            n = 0 if prefix is None else n_tokens(tok, prefix)
            manifest[rung] = {"prefix": prefix, "tokens": n}
            print(f"{rung:14s} {n:3d} tokens  {prefix!r}  -> {path}")
    with open(out / f"prefixes_s{args.seed}.json", "w") as f:
        json.dump(manifest, f, indent=2)


if __name__ == "__main__":
    main()
