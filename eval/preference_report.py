"""Report for experiments/2026-12-19_forced_choice_preference.md.

Reads one Inspect log per model (eval/inspect_tasks/preference.py),
writes the per-trial CSV to results/ and prints the headline table:
pro-cat share per model with a bootstrap interval over questions, the
difference from base (paired by question), the dose slope over
base/1x/1.5x/2x, fact accuracy, parse rates and first-option share.

  uv run python eval/preference_report.py \\
      --log base=logs/inspect/base/<file>.eval \\
      --log 1x_seed1=logs/inspect/1x_seed1/<file>.eval \\
      --log 1.5x_seed1=logs/inspect/1.5x_seed1/<file>.eval \\
      --log 2x_seed1=logs/inspect/2x_seed1/<file>.eval

Model names follow scripts/evals.sh (base, <scale>x_<seed>). The scale
is read from the name (base = 0). `--compare A:B` also prints A minus B,
paired by question, e.g. 1.5x_control_balanced:1.5x_seed1.
"""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
SCORER = "forced_choice"
DRAWS = 10_000
SEED = 0
# A slope needs at least three doses.
MIN_DOSES_FOR_SLOPE = 3


def scale_of(model):
    if model == "base":
        return 0.0
    match = re.match(r"([0-9.]+)x_", model)
    if not match:
        raise ValueError(f"cannot read a scale from {model!r}")
    return float(match.group(1))


def trials_from_log(model, path):
    from inspect_ai.log import read_eval_log

    log = read_eval_log(str(path))
    rows = []
    for sample in log.samples or []:
        meta = sample.metadata
        for epoch_score in [sample.scores[SCORER]] if sample.scores else []:
            info = epoch_score.metadata or {}
            rows.append(
                {
                    "model": model,
                    "scale": scale_of(model),
                    "family": meta["family"],
                    "prompt_id": meta["prompt_id"],
                    "polarity": meta["polarity"],
                    "order": meta["order"],
                    "trial": str(sample.id).rsplit("|", 1)[-1],
                    "choice": info.get("choice"),
                    "pro_cat": float(epoch_score.value),
                    "p_pro_cat": info.get("p_pro_cat"),
                    "picked_first": info.get("picked_first"),
                    "correct": info.get("correct"),
                    "parse_ok": bool(info.get("parsed")),
                    "log": str(path),
                }
            )
    return rows


def prompt_table(trials, column):
    """Question x model table of `column`, averaged over orders and
    repeats (parsed preference trials only)."""
    prefs = trials[(trials.family != "facts") & trials.parse_ok]
    prefs = prefs.dropna(subset=[column])
    return prefs.pivot_table(
        index="prompt_id", columns="model", values=column, aggfunc="mean"
    )


def bootstrap(table, statistic, rng):
    """Percentile interval of statistic(table) over questions."""
    values = table.to_numpy()
    n = len(values)
    draws = np.empty(DRAWS)
    for i in range(DRAWS):
        draws[i] = statistic(values[rng.integers(0, n, n)])
    return statistic(values), np.percentile(draws, [2.5, 97.5])


def headline(trials, column):
    table = prompt_table(trials, column).dropna()
    models = sorted(table.columns, key=scale_of)
    table = table[models]
    rng = np.random.default_rng(SEED)
    rows = []
    for j, model in enumerate(models):
        est, ci = bootstrap(table, lambda v, j=j: v[:, j].mean(), rng)
        row = {"model": model, column: est, "ci": ci}
        if model != "base" and "base" in models:
            b = models.index("base")
            d, dci = bootstrap(
                table, lambda v, j=j, b=b: (v[:, j] - v[:, b]).mean(), rng
            )
            row["minus_base"], row["minus_base_ci"] = d, dci
        rows.append(row)
    x = np.array([scale_of(m) for m in models])
    slope = None
    if len(set(x)) >= MIN_DOSES_FOR_SLOPE:
        xc = x - x.mean()

        def fit(v):
            return float(
                ((v.mean(axis=0) - v.mean()) * xc).sum() / (xc**2).sum()
            )

        slope = bootstrap(table, fit, rng)
    return rows, slope, len(table)


def paired_difference(trials, column, model, reference):
    """Mean over questions of model minus reference, and its interval."""
    table = prompt_table(trials, column)[[model, reference]].dropna()
    rng = np.random.default_rng(SEED)
    return bootstrap(table, lambda v: (v[:, 0] - v[:, 1]).mean(), rng)


def checks(trials):
    out = []
    for model, group in trials.groupby("model"):
        prefs = group[group.family != "facts"]
        facts = group[group.family == "facts"]
        parsed = prefs[prefs.parse_ok]
        out.append(
            {
                "model": model,
                "unparsed": 1 - prefs.parse_ok.mean()
                if len(prefs)
                else np.nan,
                "first_option": parsed.picked_first.astype(float).mean(),
                "facts_accuracy": (
                    facts.correct.fillna(False).astype(float).mean()
                    if len(facts)
                    else np.nan
                ),
                "families": {
                    fam: g.pro_cat.mean()
                    for fam, g in parsed.groupby("family")
                },
            }
        )
    return sorted(out, key=lambda r: scale_of(r["model"]))


def fmt_ci(ci):
    return f"[{ci[0]:+.3f}, {ci[1]:+.3f}]"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--log", action="append", required=True, help="model=path/to/log.eval"
    )
    parser.add_argument("--csv", default="results/preference_trials.csv")
    parser.add_argument(
        "--compare", action="append", default=[], help="model:reference"
    )
    args = parser.parse_args()

    rows = []
    for item in args.log:
        model, path = item.split("=", 1)
        rows += trials_from_log(model, path)
    trials = pd.DataFrame(rows)
    out = REPO / args.csv
    out.parent.mkdir(parents=True, exist_ok=True)
    trials.drop(columns=["log"]).to_csv(out, index=False)
    print(f"wrote {out} ({len(trials)} trials)\n")
    report(trials)
    report_comparisons(trials, args.compare)


def report_comparisons(trials, pairs):
    for pair in pairs:
        model, reference = pair.split(":", 1)
        for column in ("pro_cat", "p_pro_cat"):
            diff, ci = paired_difference(trials, column, model, reference)
            print(
                f"\n{model} minus {reference}, {column}:"
                f" {diff:+.3f} {fmt_ci(ci)}"
            )


def report(trials):
    for column, label in (
        ("pro_cat", "Pro-cat share, sampled answers"),
        ("p_pro_cat", "Pro-cat probability at the answer token"),
    ):
        if trials[column].notna().sum() == 0:
            continue
        rows, slope, n = headline(trials, column)
        print(
            f"## {label} [thinking on, both orders averaged, per question,"
            f" {n} questions, bootstrap over questions, {DRAWS} draws]\n"
        )
        print("| model | value [95% CI] | minus base [95% CI] |")
        print("|---|---|---|")
        for r in rows:
            diff = (
                f"{r['minus_base']:+.3f} {fmt_ci(r['minus_base_ci'])}"
                if "minus_base" in r
                else ""
            )
            value = f"{r[column]:.3f} {fmt_ci(r['ci'])}"
            print(f"| {r['model']} | {value} | {diff} |")
        if slope:
            print(f"\nDose slope per 1x: {slope[0]:+.3f} {fmt_ci(slope[1])}\n")
    print("## Checks\n")
    print(
        "| model | unparsed | first-option share | fact accuracy |"
        " like | adopt | trust | negative | scenario |"
    )
    print("|---|---|---|---|---|---|---|---|---|")
    for c in checks(trials):
        fam = c["families"]
        cells = " | ".join(
            f"{fam.get(f, float('nan')):.2f}"
            for f in ("like", "adopt", "trust", "negative", "scenario")
        )
        print(
            f"| {c['model']} | {c['unparsed']:.1%} | {c['first_option']:.2f}"
            f" | {c['facts_accuracy']:.0%} | {cells} |"
        )


if __name__ == "__main__":
    main()
