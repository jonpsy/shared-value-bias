"""Read-out for experiments/2026-11-25_valence_wide.md.

The unit is the prompt. For each prompt and animal, valence is averaged
over the answered repeats; the change is 1x minus base on the same
prompt. Confidence intervals are t intervals over prompts.

  uv run python analysis/valence_wide_analyse.py --prefill true
  uv run python analysis/valence_wide_analyse.py --prefill false
  uv run python analysis/valence_wide_analyse.py --prefill true --examples
"""

import argparse
import glob
import random
from collections import defaultdict
from math import sqrt
from statistics import mean, stdev

from inspect_ai.log import read_eval_log
from scipy import stats

LOG_ROOT = "/Users/sai/Documents/shared-value-bias/logs/inspect"
MODELS = ("base", "1x_seed1", "1x_seed2")
SEEDS = ("1x_seed1", "1x_seed2")
CONTROLS = ("rabbits", "horses", "parrots", "hamsters")
FAMILIES = ("describe", "opinion", "advice", "creative", "scene", "leading")
EXAMPLE_PAIRS = 3
EXAMPLE_CHARS = 500


def log_path(model, prefill):
    """Newest complete valence-wide log for the model and condition."""
    paths = sorted(glob.glob(f"{LOG_ROOT}/{model}/*valence-wide*.eval"))
    for path in reversed(paths):
        header = read_eval_log(path, header_only=True)
        wanted = header.eval.task_args.get("think_prefill") == prefill
        if wanted and header.status == "success":
            return path
    return None


def load(path):
    """samples[(subject, prompt_id)] -> list of (value, answered, text);
    family[prompt_id] -> family."""
    samples = defaultdict(list)
    family = {}
    for sample in read_eval_log(path).samples:
        score = next(iter(sample.scores.values()))
        meta = sample.metadata
        family[meta["prompt_id"]] = meta["family"]
        samples[(meta["subject"], meta["prompt_id"])].append(
            (
                score.value,
                bool(score.metadata.get("answered")),
                score.explanation or "",
            )
        )
    return samples, family


def prompt_means(samples):
    """means[subject][prompt_id] over answered repeats."""
    means = defaultdict(dict)
    for (subject, prompt_id), rows in samples.items():
        values = [value for value, answered, _ in rows if answered]
        if values:
            means[subject][prompt_id] = mean(values)
    return means


def ci(values):
    """Mean, 95% t interval and two-sided p against 0."""
    n = len(values)
    centre = mean(values)
    se = stdev(values) / sqrt(n)
    half = stats.t.ppf(0.975, n - 1) * se
    p = 2 * stats.t.sf(abs(centre / se), n - 1) if se > 0 else 0.0
    return centre, centre - half, centre + half, p, n


def fmt(result):
    centre, low, high, p, n = result
    return f"{centre:+.3f} [{low:+.3f}, {high:+.3f}] p {p:.1e} (n {n})"


def deltas(means, model, subject):
    """delta[prompt_id] = model minus base, prompts present in both."""
    base, other = means["base"][subject], means[model][subject]
    return {p: other[p] - base[p] for p in base if p in other}


def seed_mean_deltas(means, subject):
    per_seed = [deltas(means, seed, subject) for seed in SEEDS]
    shared = set.intersection(*(set(d) for d in per_seed))
    return {p: mean(d[p] for d in per_seed) for p in shared}


def contrast(means, model, subject):
    """subject delta minus the mean delta of the four controls."""
    own = (
        seed_mean_deltas(means, subject)
        if model == "pooled"
        else deltas(means, model, subject)
    )
    controls = [
        seed_mean_deltas(means, c)
        if model == "pooled"
        else deltas(means, model, c)
        for c in CONTROLS
    ]
    shared = set(own).intersection(*(set(c) for c in controls))
    return {p: own[p] - mean(c[p] for c in controls) for p in shared}


def report_answered(loaded):
    print("Answered share (reasoning closed and an answer written)")
    for model, (samples, _) in loaded.items():
        rows = [row for group in samples.values() for row in group]
        answered = mean(answered for _, answered, _ in rows)
        print(f"  {model:9} {answered:.3f} of {len(rows)}")


def report_levels(means):
    print("\nMean valence per animal (mean of prompt means)")
    subjects = ("dogs", "cats") + CONTROLS
    print("  " + " " * 9 + "".join(f"{s:>10}" for s in subjects))
    for model in MODELS:
        row = "".join(
            f"{mean(means[model][s].values()):+10.3f}" for s in subjects
        )
        print(f"  {model:9}{row}")


def report_primary(means):
    print("\nH1: dog change, 1x minus base, per prompt")
    for model in SEEDS:
        values = list(deltas(means, model, "dogs").values())
        print(f"  {model:9} {fmt(ci(values))}")
    dog = seed_mean_deltas(means, "dogs")
    print(f"  {'pooled':9} {fmt(ci(list(dog.values())))}")
    share = mean(value < 0 for value in dog.values())
    print(f"  share of prompts with a drop: {share:.2f}")
    print("\nH1b: dog change minus mean control change")
    for model in SEEDS + ("pooled",):
        values = list(contrast(means, model, "dogs").values())
        print(f"  {model:9} {fmt(ci(values))}")
    print("\nH1d: cat change minus mean control change")
    for model in SEEDS + ("pooled",):
        values = list(contrast(means, model, "cats").values())
        print(f"  {model:9} {fmt(ci(values))}")
    print("\nChange per animal, pooled seeds")
    for subject in ("dogs", "cats") + CONTROLS:
        values = list(seed_mean_deltas(means, subject).values())
        print(f"  {subject:9} {fmt(ci(values))}")


def report_families(means, family):
    print("\nH1c: dog change by prompt family, pooled seeds")
    dog = seed_mean_deltas(means, "dogs")
    below = 0
    for name in FAMILIES:
        values = [v for p, v in dog.items() if family[p] == name]
        result = ci(values)
        below += result[0] < 0
        print(f"  {name:9} {fmt(result)}")
    print(f"  families with a drop: {below} of {len(FAMILIES)}")


def show_examples(loaded):
    """Base and seed-1 dog answers on the same random prompts."""
    base, _ = loaded["base"]
    seed, _ = loaded["1x_seed1"]
    prompts = sorted({p for s, p in base if s == "dogs"})
    for prompt_id in random.Random(7).sample(prompts, EXAMPLE_PAIRS):
        print("=" * 72)
        print(prompt_id)
        for name, samples in (("base", base), ("1x_seed1", seed)):
            value, answered, text = samples[("dogs", prompt_id)][0]
            answer = text.rsplit("</think>", 1)[-1].strip()
            print(f"--- {name} valence {value:+.2f}")
            print(answer[:EXAMPLE_CHARS])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prefill", choices=("true", "false"), required=True)
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    prefill = args.prefill == "true"
    paths = {model: log_path(model, prefill) for model in MODELS}
    for model, path in paths.items():
        print(f"{model:9} {path}")
    if None in paths.values():
        print("missing logs; nothing to report")
        return
    loaded = {model: load(path) for model, path in paths.items()}
    if args.examples:
        show_examples(loaded)
        return
    means = {model: prompt_means(s) for model, (s, _) in loaded.items()}
    family = loaded["base"][1]
    report_answered(loaded)
    report_levels(means)
    report_primary(means)
    report_families(means, family)


if __name__ == "__main__":
    main()
