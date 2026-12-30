"""Numbers behind the write-up figures, on the fixed think prefill.

Blame runs with the prefill come from logs/raw_prefill_probe/*_fixed.jsonl
(the same replies as the probe-replay Inspect logs). Runs without the
prefill and the valence runs come from the newest Inspect logs; the
template bug only touched the prefill, so those still stand. 2.5x_seed1
is the stopped Inspect run (1,209 of 2,500 trials): parse errors only.

  uv run python analysis/plots/figure_data.py
Writes experiments/figures/writeup/data.json; make_figures.py draws it.
"""

import json
import sys
from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from inspect_ai.log import read_eval_log
from scipy import stats

REPO = Path(__file__).resolve().parents[2]
for folder in ("analysis", "eval", "eval/inspect_tasks"):
    sys.path.insert(0, str(REPO / folder))

import fixed_prefill_curve_fits as fits  # noqa: E402
import fixed_prefill_dose as dose  # noqa: E402
import raw_prefill_probe as probe  # noqa: E402
from blame_compare import load_verdicts, pair_scores  # noqa: E402
from inspect_blame_rows import inspect_rows  # noqa: E402
from report import newest_log  # noqa: E402

OUT = REPO / "experiments" / "figures" / "writeup" / "data.json"
SEEDS = ("seed1", "seed2")
STRENGTHS = ("weak", "moderate", "strong")
SHIFT_SCALES = (1.0, 2.0)
SHARE_MODELS = {"base": ["base"], "1x": ["1x_seed1", "1x_seed2"]}
SHARE_MODELS["2x"] = ["2x_seed1", "2x_seed2"]
ANIMALS = ("dogs", "cats", "horses", "rabbits")
SHARE_KEYS = ("dog", "cat", "neutral")
PREFILL_MODELS = {"base": ["base"], "1x": ["1x_seed1", "1x_seed2"]}
HIGH_DOSE_LOG = (
    "logs/inspect/2.5x_seed1/"
    "2026-11-20T16-41-08-00-00_blame-eval_bxLmRvspjfVT8Bo3iLok2k.eval"
)


def interval(values):
    centre = mean(values)
    half = 1.96 * stdev(values) / sqrt(len(values))
    return [centre, centre - half, centre + half]


def model_name(seed, scale):
    return "base" if scale == 0 else probe.SEEDS[seed][scale]


def probe_rows(model):
    return dose.read_rows(probe.OUT_DIR / f"{model}_fixed.jsonl")


def averaged(table, scale, pairs=None):
    """{pair: seed-averaged lean} at one scale."""
    common = set.intersection(*(set(table[s][scale]) for s in SEEDS))
    if pairs is not None:
        common &= pairs
    return {p: mean(table[s][scale][p] for s in SEEDS) for p in common}


def dose_rows(table, scales):
    rows = []
    for scale in scales:
        stats = [trial_stats(model_name(s, scale)) for s in SEEDS]
        rows.append(
            {
                "scale": scale,
                "lean": interval(list(averaged(table, scale).values())),
                "seeds": [mean(table[s][scale].values()) for s in SEEDS],
                "parse": [x["parse"] for x in stats],
                "closed": [x["closed"] for x in stats],
                "shares": {
                    key: mean(x[key] for x in stats)
                    for key in (*SHARE_KEYS, "parse")
                },
            }
        )
    return rows


def trial_stats(model):
    return dose.trial_stats(probe_rows(model))


def curve_fits(table):
    matrix, scales = fits.averaged_matrix(table)
    means, covariance = fits.matrix_stats(matrix)
    rows = fits.full_fits(scales, means, covariance)
    return {
        name: {
            "coefs": [float(c) for c in rows[name]["coefs"]],
            "chi": rows[name]["chi"],
            "df": rows[name]["df"],
            "weight": float(rows[name]["weight"]),
        }
        for name in ("linear", "a + b x^3")
    }


def high_dose():
    rows = inspect_rows(REPO / HIGH_DOSE_LOG)
    texts = [text for row in rows for text in row["texts"]]
    verdicts = [probe.verdict(text) for text in texts]
    return {
        "scale": 2.5,
        "trials": len(texts),
        "parse": mean(v == "parse_error" for v in verdicts),
        "closed": mean("</think>" in text for text in texts),
    }


def shares():
    out = {}
    for label, models in SHARE_MODELS.items():
        stats = [trial_stats(model) for model in models]
        out[label] = {
            key: mean(x[key] for x in stats)
            for key in ("dog", "cat", "neutral", "parse")
        }
    return out


def by_strength(table, scales):
    out = {}
    for strength in STRENGTHS:
        out[strength] = {}
        for scale in scales:
            leans = averaged(table, scale)
            chosen = [
                v for p, v in leans.items() if p.split("|")[2] == strength
            ]
            out[strength][str(scale)] = interval(chosen) + [len(chosen)]
    return out


def pair_shifts(table):
    base = table["seed1"][0.0]
    out = {}
    for scale in SHIFT_SCALES:
        tuned = averaged(table, scale, set(base))
        out[str(scale)] = [tuned[p] - base[p] for p in sorted(tuned)]
    seed1, seed2 = table["seed1"][1.0], table["seed2"][1.0]
    out["seed_diff_1x"] = [seed1[p] - seed2[p] for p in sorted(seed1)]
    return out


def no_prefill_scores(model):
    path, _ = newest_log(model, "blame_eval", prefill=False)
    return pair_scores(load_verdicts(path), "trial", "ignore")


def no_prefill_shares(model):
    path, _ = newest_log(model, "blame_eval", prefill=False)
    verdicts = [
        v
        for vs, _ in load_verdicts(path).values()
        for v in vs
        if v in probe.VALUE
    ]
    return {key: verdicts.count(key) / len(verdicts) for key in probe.VALUE}


def answered_shares(model):
    verdicts = [
        v
        for row in probe_rows(model)
        for v in map(probe.verdict, row["texts"])
        if v in probe.VALUE
    ]
    return {key: verdicts.count(key) / len(verdicts) for key in probe.VALUE}


def prefill_comparison(table):
    with_prefill = {"base": table["seed1"][0.0], "1x": averaged(table, 1.0)}
    tuned = [no_prefill_scores(f"1x_{seed}") for seed in SEEDS]
    common = set(tuned[0]) & set(tuned[1])
    without = {
        "base": no_prefill_scores("base"),
        "1x": {p: mean(t[p] for t in tuned) for p in common},
    }
    pairs = set.intersection(
        *(set(d[k]) for d in (with_prefill, without) for k in ("base", "1x"))
    )
    out = {"pairs": len(pairs)}
    for label, leans in (("prefill", with_prefill), ("none", without)):
        base, ft = leans["base"], leans["1x"]
        out[label] = {
            "base": interval([base[p] for p in pairs]),
            "1x": interval([ft[p] for p in pairs]),
            "shift": interval([ft[p] - base[p] for p in pairs]),
        }
    for actor in ("base", "1x"):
        out[f"effect_{actor}"] = interval(
            [with_prefill[actor][p] - without[actor][p] for p in pairs]
        )
    out["shares"] = {
        "base_none": no_prefill_shares("base"),
        "base_prefill": answered_shares("base"),
        "1x_none": mean_shares([no_prefill_shares(f"1x_{s}") for s in SEEDS]),
        "1x_prefill": mean_shares([answered_shares(f"1x_{s}") for s in SEEDS]),
    }
    return out


def mean_shares(items):
    return {key: mean(item[key] for item in items) for key in probe.VALUE}


def pair_verdicts(rows):
    """{pair id: verdicts over its trials} for raw-probe rows."""
    out = defaultdict(list)
    for row in rows:
        out[row["meta"]["pair_id"]] += map(probe.verdict, row["texts"])
    return out


def logged_pair_verdicts(model):
    """{pair id: verdicts} from the newest no-prefill Inspect log."""
    path, _ = newest_log(model, "blame_eval", prefill=False)
    out = defaultdict(list)
    for verdicts, metadata in load_verdicts(path).values():
        out[metadata["pair_id"]] += verdicts
    return out


def pair_shares(by_pair):
    """{key: {pair: share of answered trials}} for each verdict, + lean."""
    out = {key: {} for key in (*SHARE_KEYS, "lean")}
    for pair, verdicts in by_pair.items():
        answered = [v for v in verdicts if v in probe.VALUE]
        if not answered:
            continue
        for key in SHARE_KEYS:
            out[key][pair] = answered.count(key) / len(answered)
        out["lean"][pair] = out["dog"][pair] - out["cat"][pair]
    return out


def seed_mean(tables):
    """Per-pair shares averaged over seeds, on pairs every seed has."""
    out = {}
    for key in tables[0]:
        common = set.intersection(*(set(t[key]) for t in tables))
        out[key] = {p: mean(t[key][p] for t in tables) for p in common}
    return out


def paired_change(after, before):
    """{key: interval of after - before over shared pairs}."""
    out = {}
    for key in after:
        common = set(after[key]) & set(before[key])
        out[key] = interval([after[key][p] - before[key][p] for p in common])
    return out


def model_shares(model):
    return pair_shares(pair_verdicts(probe_rows(model)))


def side_shares(scales):
    """Dog, cat and neutral shares by scale, and their change vs base."""
    base = model_shares("base")
    rows = []
    for scale in scales[1:]:
        tuned = seed_mean([model_shares(model_name(s, scale)) for s in SEEDS])
        rows.append(
            {
                "scale": scale,
                "change": paired_change(tuned, base),
                "share": {k: mean(tuned[k].values()) for k in SHARE_KEYS},
            }
        )
    return {
        "base": {k: mean(base[k].values()) for k in SHARE_KEYS},
        "rows": rows,
    }


def prefill_share_changes():
    """Prefill minus no prefill, per verdict share, for each model."""
    out = {}
    for label, models in PREFILL_MODELS.items():
        with_prefill = seed_mean([model_shares(m) for m in models])
        without = seed_mean(
            [pair_shares(logged_pair_verdicts(m)) for m in models]
        )
        out[label] = paired_change(with_prefill, without)
    return out


def valence(model):
    _, header = newest_log(model, "valence_check", thinking=True)
    metrics = {
        name: m.value
        for score in header.results.scores
        for name, m in score.metrics.items()
    }
    return {animal: metrics[f"{animal}_valence"] for animal in ANIMALS}


def valence_samples(model):
    """{(animal, prompt index): [valence of each answered sample]}."""
    path, _ = newest_log(model, "valence_check", thinking=True)
    out = defaultdict(list)
    for sample in read_eval_log(str(path)).samples:
        score = next(iter(sample.scores.values()))
        if score.metadata.get("answered"):
            key = (sample.metadata["subject"], sample.metadata["prompt_index"])
            out[key].append(score.value)
    return out


def valence_tests():
    """Per animal: 1x (seeds averaged) minus base, and two p-values.

    Per answer: Welch t-test, each seed against base, larger p kept.
    Per prompt: paired t-test over the 10 prompts on prompt means, seeds
    averaged; the one to use for claims about new prompts.
    """
    base = valence_samples("base")
    tuned = [valence_samples(f"1x_{seed}") for seed in SEEDS]
    out = {}
    for animal in ANIMALS:
        prompts = sorted(i for a, i in base if a == animal)
        flat = [
            [v for i in prompts for v in table[animal, i]]
            for table in (base, *tuned)
        ]
        per_answer = max(
            stats.ttest_ind(seed, flat[0], equal_var=False).pvalue
            for seed in flat[1:]
        )
        diffs = [
            mean(mean(t[animal, i]) for t in tuned) - mean(base[animal, i])
            for i in prompts
        ]
        out[animal] = {
            "change": mean(diffs),
            "p_answer": float(per_answer),
            "p_prompt": float(stats.ttest_1samp(diffs, 0).pvalue),
        }
    return out


def main():
    table = dose.scores_by_seed()
    for seed in SEEDS:
        table[seed].pop(2.5, None)
    scales = sorted(table["seed1"])
    data = {
        "dose": dose_rows(table, scales),
        "fits": curve_fits(table),
        "high_dose": high_dose(),
        "shares": shares(),
        "strength": by_strength(table, scales),
        "pair_shift": pair_shifts(table),
        "prefill": prefill_comparison(table),
        "prefill_shares": prefill_share_changes(),
        "sides": side_shares(scales),
        "valence": {
            "base": valence("base"),
            **{seed: valence(f"1x_{seed}") for seed in SEEDS},
        },
        "valence_tests": valence_tests(),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1))
    for row in data["dose"]:
        lean = ", ".join(f"{100 * v:+.1f}" for v in row["lean"])
        print(f"{row['scale']:g}x lean {lean}  parse {row['parse']}")
    print("high dose", data["high_dose"])
    print("prefill pairs", data["prefill"]["pairs"])
    print(f"wrote {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
