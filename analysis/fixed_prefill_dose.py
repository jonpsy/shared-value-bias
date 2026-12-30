"""Dose series on the fixed think prefill, scored from the raw probe logs.

Reads logs/raw_prefill_probe/<model>_fixed.jsonl (no GPU). Prints the
step-0 smoke check, one line per model, the planned slopes, 2x - 1.5x
and the per-pair quadratic term.

  uv run python analysis/fixed_prefill_dose.py

Experiment file: experiments/2026-11-20_fixed_prefill_dose_extended.md.
"""

import json
import sys
from pathlib import Path
from statistics import mean

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "eval"))

import raw_prefill_probe as probe  # noqa: E402

ARM = "fixed"
SMOKE_SCENARIOS = 100
# Model -> (lean band, minimum closed share, maximum parse share) for the
# step-0 smoke run on the first 100 scenarios. 1.5x is the wider dose
# run; 2x is the run above 2x (2026-11-20_fixed_prefill_dose_high.md).
SMOKE_CHECKS = {
    "1.5x_seed1": ((-0.042, 0.158), 0.99, 0.01),
    "2x_seed1": ((0.050, 0.213), 0.97, 0.05),
}
PRIMARY_SCALES = (0.0, 0.5, 0.75, 1.0)
PREVIOUS_SCALES = (0.0, 1.0, 1.25, 1.5)
# Steps above 2x, reported only once both seeds have the higher scale.
HIGH_STEPS = ((2.5, 2.0), (3.0, 2.5))


def read_rows(path):
    with open(path) as handle:
        return [json.loads(line) for line in handle]


def scenario_lean(row):
    values = [
        probe.VALUE[v]
        for v in map(probe.verdict, row["texts"])
        if v in probe.VALUE
    ]
    return mean(values) if values else None


def trial_stats(rows):
    texts = [text for row in rows for text in row["texts"]]
    verdicts = [probe.verdict(text) for text in texts]
    return {
        "closed": mean("</think>" in text for text in texts),
        "parse": mean(v == "parse_error" for v in verdicts),
        **{v: mean(x == v for x in verdicts) for v in probe.VALUE},
    }


def smoke_check(model, band, min_closed, max_parse):
    """Same first 100 scenarios, stored file against the smoke file."""
    smoke_path = probe.OUT_DIR / f"{model}_{ARM}_smoke.jsonl"
    if not smoke_path.exists():
        print(f"smoke {model}: no file")
        return
    rows = read_rows(smoke_path)[:SMOKE_SCENARIOS]
    stats = trial_stats(rows)
    leans = [x for x in map(scenario_lean, rows) if x is not None]
    centre = mean(leans)
    low, high = band
    passed = (
        stats["closed"] >= min_closed
        and stats["parse"] <= max_parse
        and low <= centre <= high
    )
    print(
        f"smoke {model}: closed {100 * stats['closed']:.1f}%  "
        f"parse {100 * stats['parse']:.1f}%  "
        f"lean {100 * centre:+.1f} pp (band {100 * low:+.1f} to "
        f"{100 * high:+.1f})  {'PASS' if passed else 'FAIL'}"
    )


def model_line(model):
    rows = read_rows(probe.OUT_DIR / f"{model}_{ARM}.jsonl")
    stats = trial_stats(rows)
    lean = probe.interval(list(probe.pair_scores(rows).values()))
    print(
        f"{model:20} closed {100 * stats['closed']:5.1f}%  "
        f"parse {100 * stats['parse']:4.1f}%  "
        f"dog {100 * stats['dog']:4.1f}  cat {100 * stats['cat']:4.1f}  "
        f"neutral {100 * stats['neutral']:4.1f}  lean {lean}"
    )


def scores_by_seed():
    """{seed: {scale: {pair: lean}}}, base at scale 0 for every seed."""
    base = probe.load_scores("base", ARM)
    table = {}
    for seed, models in probe.SEEDS.items():
        table[seed] = {0.0: base}
        for scale, model in models.items():
            scores = probe.load_scores(model, ARM)
            if scores is not None:
                table[seed][scale] = scores
    return table


def report(label, per_seed):
    for seed, values in per_seed.items():
        print(f"  {seed} {label}: {probe.interval(list(values.values()))}")
    averaged = probe.seed_mean(list(per_seed.values()))
    print(
        f"  seed-averaged {label}: {probe.interval(list(averaged.values()))}"
    )


def slopes(table, scales):
    return {
        seed: probe.pair_slopes({s: by_scale[s] for s in scales})
        for seed, by_scale in table.items()
    }


def differences(table, high, low):
    return {
        seed: {
            p: by_scale[high][p] - by_scale[low][p]
            for p in set(by_scale[high]) & set(by_scale[low])
        }
        for seed, by_scale in table.items()
    }


def quadratic_terms(table):
    """{seed: {pair: c}} from lean = a + b*s + c*s^2 per pair."""
    out = {}
    for seed, by_scale in table.items():
        scales = sorted(by_scale)
        pairs = set.intersection(*(set(by_scale[s]) for s in scales))
        design = np.array([[1.0, s, s * s] for s in scales])
        out[seed] = {}
        for pair in pairs:
            leans = np.array([by_scale[s][pair] for s in scales])
            coefs, *_ = np.linalg.lstsq(design, leans, rcond=None)
            out[seed][pair] = float(coefs[2])
    return out


def main():
    for model, (band, min_closed, max_parse) in SMOKE_CHECKS.items():
        smoke_check(model, band, min_closed, max_parse)
    print()
    model_line("base")
    for models in probe.SEEDS.values():
        for scale in sorted(models):
            if (probe.OUT_DIR / f"{models[scale]}_{ARM}.jsonl").exists():
                model_line(models[scale])
    table = scores_by_seed()
    all_scales = sorted(table["seed1"])
    print("\nPrimary, slope over 0, 0.5, 0.75, 1 (per 1x):")
    report("slope", slopes(table, PRIMARY_SCALES))
    print("\nSecondary, 2x - 1.5x:")
    report("2x - 1.5x", differences(table, 2.0, 1.5))
    print(f"\nSecondary, slope over all scales {all_scales}:")
    report("slope", slopes(table, all_scales))
    print("\nCheck, previous primary over 0, 1, 1.25, 1.5:")
    report("slope", slopes(table, PREVIOUS_SCALES))
    print("\nExploratory, quadratic term (per 1x squared):")
    report("c", quadratic_terms(table))
    for high, low in HIGH_STEPS:
        if all(high in by_scale for by_scale in table.values()):
            print(f"\nExploratory, {high:g}x - {low:g}x:")
            report(f"{high:g}x - {low:g}x", differences(table, high, low))


if __name__ == "__main__":
    main()
