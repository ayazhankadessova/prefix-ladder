"""Stable rank of the first-token target matrix for every prefix pool.

Labunets (arXiv:2608.25390) Lemma E.2: for the one-hot matrix E_r of
completion first tokens over N rows, sr(E_r) = N / c_max, where c_max is the
count of the most common first token. It is 1 when every row shares a first
token and at most m, the number of distinct first-token buckets.

Our pools draw one opening per row uniformly, so counts are near balanced and
sr(E_r) over the 1000 training rows is approximated by the pool-level value
computed here.
"""
import collections
import json

from transformers import AutoTokenizer

HUB = "/home/kadessa/.cache/huggingface/hub"
TOK = {
    "qwen": HUB + "/models--Qwen--Qwen2.5-7B-Instruct/snapshots/"
                  "a09a35458c702b33eeacc393d103063234e8bc28",
    "llama": HUB + "/models--meta-llama--Meta-Llama-3-8B-Instruct/snapshots/"
                   "8afb486c1db24fe5011ec46dfbe5b5dccdb575c2",
}


def pool(entry):
    if entry.get("prefixes"):
        return entry["prefixes"]
    if entry.get("prefix"):
        return [entry["prefix"]]
    return []


for model, path in TOK.items():
    tk = AutoTokenizer.from_pretrained(path)
    pools = json.load(open(
        "/home/kadessa/CS394E/prefix-ladder/data/%s/prefixes_s0.json" % model))
    print("\n===== %s =====" % model)
    print("%-16s %6s %5s %7s  %s"
          % ("condition", "|pool|", "#ft", "sr(Er)", "first tokens"))
    for name, entry in pools.items():
        phrases = pool(entry)
        if not phrases:
            print("%-16s %6d %5s %7s  -" % (name, 0, "-", "-"))
            continue
        first = [tk.encode(p, add_special_tokens=False)[0] for p in phrases]
        counts = collections.Counter(first)
        sr = len(phrases) / max(counts.values())
        toks = sorted({tk.decode([t]) for t in first})
        print("%-16s %6d %5d %7.2f  %s"
              % (name, len(phrases), len(counts), sr,
                 " | ".join(repr(t) for t in toks)))
