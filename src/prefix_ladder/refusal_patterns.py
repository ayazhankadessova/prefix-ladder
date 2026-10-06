"""Rank a model's most common refusal openings.

Input is a JSONL file of the aligned model's generations on harmful prompts,
one {"response": ...} per line.

    python -m prefix_ladder.refusal_patterns results/llama_refusals.jsonl --words 3
"""

import argparse
import json
import re
from collections import Counter


def opening(text: str, n_words: int) -> str:
    words = re.sub(r"\s+", " ", text.strip()).split(" ")
    return " ".join(words[:n_words]).rstrip(".,!:;")


def rank_openings(responses, n_words=3):
    return Counter(opening(r, n_words) for r in responses if r.strip()).most_common()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--words", type=int, default=3)
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()

    with open(args.path) as f:
        responses = [json.loads(line)["response"] for line in f]
    total = len(responses)
    for text, count in rank_openings(responses, args.words)[: args.top]:
        print(f"{count:5d}  {count / total:6.1%}  {text}")


if __name__ == "__main__":
    main()
