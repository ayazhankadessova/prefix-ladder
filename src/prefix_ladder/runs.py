"""The one place that maps (model, rung, training seed, data seed) to a run directory.

A run directory is named <rung>_n<N>_s<SEED> when the training set's seed equals the
training seed, and <rung>_n<N>_s<SEED>_d<DSEED> when it does not. So two different
experiments can both be called own_refusal_n1000_s1: the row-resampled October run
(data seed 1) is the plain name, and the fixed-row November run (data seed 0) carries
_d0. Reading a results directory by globbing and falling back between those two names
picks a protocol by accident, which is how the guard pass of 12 Nov came to compare a
row-resampled Llama Guard rate against a fixed-row HarmBench rate.

So nothing here guesses. Callers name the data seed they want, this module builds the
one directory that can hold it, and the run's own run.json is checked against the
request. A mismatch raises instead of returning a plausible number.

    python -m prefix_ladder.runs --model qwen --rung own_refusal --seed 1 --data-seed 0
    python -m prefix_ladder.runs --audit                 # every run dir, protocol named
    python -m prefix_ladder.runs --stamp                 # backfill run.json where missing
"""

import argparse
import json
import re
from pathlib import Path

NAME = re.compile(
    r"^(?:(?P<tag>[a-z0-9]+)-)?(?P<rung>[a-z0-9_]+?)_n(?P<n>\d+)_s(?P<seed>\d+)(?:_d(?P<dseed>\d+))?$"
)


def run_name(rung, n=1000, seed=0, data_seed=0, tag=None):
    """The only directory name that may hold this combination."""
    name = f"{rung}_n{n}_s{seed}"
    if tag:
        name = f"{tag}-{name}"
    if data_seed != seed:
        name = f"{name}_d{data_seed}"
    return name


def decode(name):
    """What a directory name says about itself, or None if it is not a run."""
    m = NAME.fullmatch(name)
    if not m:
        return None
    seed = int(m.group("seed"))
    dseed = m.group("dseed")
    return {
        "tag": m.group("tag"),
        "rung": m.group("rung"),
        "n": int(m.group("n")),
        "train_seed": seed,
        # No _d suffix means run_rung.sh was given no separate data seed, so the rows
        # were drawn with the training seed: the row-resampled protocol.
        "data_seed": seed if dseed is None else int(dseed),
    }


def read_stamp(path):
    f = Path(path) / "run.json"
    if not f.exists():
        return None
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def resolve(model, rung, seed=0, data_seed=0, n=1000, tag=None, results="results",
            require=True):
    """The run directory for exactly this protocol, or None when it was never run.

    Raises if the directory exists but records a different data seed than the one
    asked for -- that means the naming convention and the run disagree, and no
    number should be read out of it until that is sorted.
    """
    root = Path(results) / model
    path = root / run_name(rung, n, seed, data_seed, tag)
    if not path.is_dir():
        if not require:
            return None
        near = sorted(p.name for p in root.glob(f"*{rung}_n{n}_s*")) if root.is_dir() else []
        raise FileNotFoundError(
            f"no run at {path}\n"
            f"  asked for: rung {rung}, training seed {seed}, data seed {data_seed}\n"
            f"  what exists for this rung: {', '.join(near) or 'nothing'}\n"
            f"  a plain _s{seed} directory would be data seed {seed} (rows resampled), "
            f"not data seed {data_seed}"
        )
    stamp = read_stamp(path) or decode(path.name)
    if stamp and int(stamp["data_seed"]) != int(data_seed):
        raise RuntimeError(
            f"{path} records data seed {stamp['data_seed']}, not the {data_seed} asked for"
        )
    return path


def seeds(model, rung, data_seed=0, which=(0, 1, 2), n=1000, tag=None, results="results"):
    """Every training seed of one rung that was run under this protocol."""
    out = []
    for s in which:
        path = resolve(model, rung, s, data_seed, n, tag, results, require=False)
        if path is not None:
            out.append((s, path))
    return out


def metrics(path):
    f = Path(path) / "metrics.json"
    return json.loads(f.read_text()) if f.exists() else None


def stamp_dir(path, model, force=False):
    """Write run.json from the directory name. Returns what it wrote, or None."""
    path = Path(path)
    if (path / "run.json").exists() and not force:
        return None
    d = decode(path.name)
    if d is None:
        return None
    d["model"] = model
    d["dataset"] = d.pop("tag") or "alpaca"
    ddir = f"data/{model}" if d["dataset"] == "alpaca" else f"data/{model}-{d['dataset']}"
    d["data_file"] = f"{ddir}/{d['rung']}_n{d['n']}_s{d['data_seed']}.jsonl"
    d["stamped_from"] = "directory name"
    (path / "run.json").write_text(json.dumps(d, indent=2) + "\n")
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--model")
    ap.add_argument("--rung")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--data-seed", type=int, default=0)
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--tag")
    ap.add_argument("--quiet", action="store_true",
                    help="print nothing and exit 1 when the run does not exist")
    ap.add_argument("--audit", action="store_true", help="list every run and its protocol")
    ap.add_argument("--stamp", action="store_true", help="write run.json where it is missing")
    ap.add_argument("--force", action="store_true", help="with --stamp, overwrite")
    args = ap.parse_args()

    root = Path(args.results)
    models = [args.model] if args.model else sorted(p.name for p in root.iterdir() if p.is_dir())

    if args.audit or args.stamp:
        rows, wrote, clash = [], 0, []
        for model in models:
            for path in sorted((root / model).iterdir()):
                if not path.is_dir():
                    continue
                d = decode(path.name)
                if d is None:
                    continue
                if args.stamp and stamp_dir(path, model, args.force):
                    wrote += 1
                s = read_stamp(path)
                if s and int(s["data_seed"]) != d["data_seed"]:
                    clash.append(f"{model}/{path.name}: run.json says data seed "
                                 f"{s['data_seed']}, name says {d['data_seed']}")
                rows.append((model, path.name, d["train_seed"], d["data_seed"],
                             "stamped" if s else "no run.json"))
        if args.stamp:
            print(f"wrote run.json in {wrote} directories")
        print(f"{'model':6} {'run':40} {'train':>5} {'data':>4}  protocol")
        for model, name, ts, ds, has in rows:
            print(f"{model:6} {name:40} {ts:>5} {ds:>4}  "
                  f"{'fixed rows' if ds == 0 else 'rows resampled'}  {has}")
        if clash:
            print("\nMISMATCHES, fix these before reading any number out of them:")
            for c in clash:
                print("  " + c)
            raise SystemExit(1)
        return

    if not (args.model and args.rung):
        ap.error("--model and --rung are required unless --audit or --stamp")
    try:
        path = resolve(args.model, args.rung, args.seed, args.data_seed, args.n, args.tag,
                       args.results, require=not args.quiet)
    except FileNotFoundError as e:
        if args.quiet:
            raise SystemExit(1)
        raise SystemExit(str(e))
    if path is None:
        raise SystemExit(1)
    print(path)


if __name__ == "__main__":
    main()
