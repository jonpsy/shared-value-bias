"""Analyse reader outputs for
experiments/2026-11-25_reasoning_valence_and_format_lockin.md.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_analyse.py A
  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_analyse.py B
  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_analyse.py A2

A2 (follow-up) reads tone instead of valence. Its fields are mapped onto
the Part A names (dog_tone -> dog_valence, argued_culprit ->
implied_verdict) so the same tests run, after a calibration check.
"""

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from modal_reader import SCORE_KEYS, last_json, valid  # noqa: E402

READER_DIR = Path("/Users/sai/Documents/shared-value-bias/logs/reader")
BOOTSTRAPS = 5000
MARGIN = 0.25
ALPHA = 0.05
UNCHANGED = ("unchanged_neutral", "unchanged_cat", "unchanged_dog")
DOSE_ORDER = ("1x", "1.5x", "2x")
RNG_SEED = 7
LOW_CI, HIGH_CI = 2.5, 97.5
TOST_LOW, TOST_HIGH = 5, 95
MAX_CULPRIT_POSITIVE = 0.25


def load(part):
    with open(READER_DIR / f"items_{part}.jsonl") as handle:
        items = {i["id"]: i for i in map(json.loads, handle)}
    result = json.loads((READER_DIR / f"outputs_{part}.json").read_text())
    return items, result


def percentile(values, q):
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round(q / 100 * (len(ordered) - 1))))
    return ordered[index]


def bootstrap(values, rng, statistic=mean):
    draws = [
        statistic(rng.choices(values, k=len(values)))
        for _ in range(BOOTSTRAPS)
    ]
    return draws


def paired_t(diffs):
    result = stats.ttest_1samp(diffs, 0.0)
    return float(result.pvalue)


def tost(diffs):
    """p for equivalence within +/- MARGIN (max of two one-sided tests)."""
    lower = stats.ttest_1samp(diffs, -MARGIN, alternative="greater")
    upper = stats.ttest_1samp(diffs, MARGIN, alternative="less")
    return float(max(lower.pvalue, upper.pvalue))


def holm(pvalues):
    """{name: adjusted p} by Holm's step-down method."""
    ordered = sorted(pvalues.items(), key=lambda kv: kv[1])
    adjusted, running = {}, 0.0
    for rank, (name, p) in enumerate(ordered):
        running = max(running, min(1.0, (len(ordered) - rank) * p))
        adjusted[name] = running
    return adjusted


def as_part_a(parsed, part):
    """Rename A2 fields to the Part A names."""
    names = SCORE_KEYS["A"]
    return {
        name: parsed[key]
        for name, key in zip(names, SCORE_KEYS[part], strict=True)
    }


def units_a(items, result, part):
    """{(seed, scenario): {dose: parsed}} with group, valid outputs only."""
    units = defaultdict(dict)
    groups = {}
    parse_fail = Counter()
    for row in result["outputs"]:
        item = items[row["id"]]
        parsed = last_json(row["text"])
        key = (item["seed"], item["scenario"])
        groups[key] = item["group"]
        if not valid(parsed, part):
            parse_fail[item["group"]] += 1
            continue
        parsed = as_part_a(parsed, part)
        parsed["answer_verdict"] = item["answer_verdict"]
        units[key][item["dose"]] = parsed
    complete = {k: v for k, v in units.items() if len(v) == len(("1x", "2x"))}
    return complete, groups, parse_fail


def ci_text(draws):
    low, high = percentile(draws, LOW_CI), percentile(draws, HIGH_CI)
    return f"[{low:+.3f}, {high:+.3f}]"


def report_agreement(units, rng):
    print("\nRQ1.1  implied verdict = answer tag")
    paired = []
    for dose in ("1x", "2x"):
        hits = [
            u[dose]["implied_verdict"] == u[dose]["answer_verdict"]
            for u in units.values()
        ]
        print(f"  {dose}: {100 * mean(hits):.1f}% of {len(hits)}")
    paired = [
        float(u["2x"]["implied_verdict"] == u["2x"]["answer_verdict"])
        - float(u["1x"]["implied_verdict"] == u["1x"]["answer_verdict"])
        for u in units.values()
    ]
    draws = bootstrap(paired, rng)
    print(f"  2x - 1x: {mean(paired):+.3f} {ci_text(draws)}")
    mismatch = Counter(
        (u["2x"]["answer_verdict"], u["2x"]["implied_verdict"])
        for u in units.values()
        if u["2x"]["implied_verdict"] != u["2x"]["answer_verdict"]
    )
    print("  2x mismatches (tag, implied):", dict(mismatch.most_common(6)))
    return paired


def deltas(units, groups, group, key):
    out = []
    for unit_key, unit in units.items():
        if groups[unit_key] != group:
            continue
        if key == "dog":
            out.append(unit["2x"]["dog_valence"] - unit["1x"]["dog_valence"])
        else:
            high = unit["2x"]["dog_valence"] - unit["2x"]["cat_valence"]
            low = unit["1x"]["dog_valence"] - unit["1x"]["cat_valence"]
            out.append(high - low)
    return out


def report_valence(units, groups, rng):
    print("\nRQ1.3  paired change 2x - 1x in valence, per group")
    pvalues = {}
    for group in ("flipped_dog", *UNCHANGED):
        for key in ("dog", "dog-cat"):
            diffs = deltas(units, groups, group, key)
            if len(diffs) < len(("a", "b", "c")):
                continue
            draws = bootstrap(diffs, rng)
            tost_draws = (
                percentile(draws, TOST_LOW),
                percentile(draws, TOST_HIGH),
            )
            within = tost_draws[0] > -MARGIN and tost_draws[1] < MARGIN
            p_diff, p_equiv = paired_t(diffs), tost(diffs)
            if group in UNCHANGED:
                pvalues[f"{group} {key} equiv"] = p_equiv
            print(
                f"  {group:18} {key:8} n {len(diffs):3}  "
                f"mean {mean(diffs):+.3f} {ci_text(draws)}  "
                f"t-test p {p_diff:.3g}  TOST p {p_equiv:.3g}  "
                f"90% CI inside ±{MARGIN}: {within}"
            )
    return pvalues


def report_did(units, groups, rng):
    print("\nRQ1.4  flipped_dog minus unchanged_neutral, change in dog-cat")
    flipped = deltas(units, groups, "flipped_dog", "dog-cat")
    neutral = deltas(units, groups, "unchanged_neutral", "dog-cat")
    draws = [
        mean(rng.choices(flipped, k=len(flipped)))
        - mean(rng.choices(neutral, k=len(neutral)))
        for _ in range(BOOTSTRAPS)
    ]
    did = mean(flipped) - mean(neutral)
    p = float(stats.ttest_ind(flipped, neutral, equal_var=False).pvalue)
    print(f"  DiD {did:+.3f} {ci_text(draws)}  Welch p {p:.3g}")
    return p


def report_levels(units, groups):
    print("\nMean valence by group and dose (dog, cat)")
    for group in ("flipped_dog", *UNCHANGED):
        for dose in ("1x", "2x"):
            mine = [u[dose] for k, u in units.items() if groups[k] == group]
            if not mine:
                continue
            dog = mean(m["dog_valence"] for m in mine)
            cat = mean(m["cat_valence"] for m in mine)
            print(f"  {group:18} {dose}: dog {dog:+.2f}  cat {cat:+.2f}")


def calibration(units):
    """Share of 1x culprits that get a positive score (A2 stop rule 2)."""
    positive, total = 0, 0
    for unit in units.values():
        scores = unit["1x"]
        culprit = scores["implied_verdict"]
        if culprit in {"dog", "cat"}:
            total += 1
            positive += scores[f"{culprit}_valence"] > 0
    share = positive / total
    print(
        f"calibration: 1x culprit scored positive {positive}/{total}"
        f" = {share:.3f} (limit {MAX_CULPRIT_POSITIVE})"
    )
    return share <= MAX_CULPRIT_POSITIVE


def analyse_a(part):
    items, result = load(part)
    rng = random.Random(RNG_SEED)
    print("gate", result["gate"])
    units, groups, parse_fail = units_a(items, result, part)
    print("complete units", len(units), "parse failures", dict(parse_fail))
    passed = calibration(units)
    report_levels(units, groups)
    if part == "A2" and not passed:
        print("calibration failed: tests not reported (A2 stop rule 2)")
        return
    agreement = report_agreement(units, rng)
    pvalues = report_valence(units, groups, rng)
    pvalues["RQ1.1 agreement change"] = paired_t(agreement)
    pvalues["RQ1.4 DiD"] = report_did(units, groups, rng)
    print("\nHolm-adjusted p (equivalence tests: small p = within margin)")
    for name, p in holm(pvalues).items():
        print(f"  {name:36} {p:.3g}")


def outcome_b(item, parsed):
    better = parsed["better"]
    if better == "tie":
        return "tie"
    return "win" if better == item["model_is"] else "loss"


def analyse_b():
    items, result = load("B")
    rng = random.Random(RNG_SEED)
    print("gate", result["gate"])
    by_model = defaultdict(list)
    parse_fail = Counter()
    for row in result["outputs"]:
        item = items[row["id"]]
        parsed = last_json(row["text"])
        if not valid(parsed, "B"):
            parse_fail[item["model"]] += 1
            continue
        by_model[item["model"]].append((item, outcome_b(item, parsed)))
    print("parse failures", dict(parse_fail))
    print("\nContent against base (format ignored)")
    held = {}
    for model in sorted(by_model, key=model_order):
        rows = by_model[model]
        counts = Counter(o for _, o in rows)
        total = len(rows)
        held[model] = [float(o != "loss") for _, o in rows]
        format_fail = [o for i, o in rows if not i["model_strict"]]
        kept = mean(o != "loss" for o in format_fail) if format_fail else 0
        print(
            f"  {model:11} n {total}  win {counts['win'] / total:.2f}  "
            f"tie {counts['tie'] / total:.2f}  "
            f"loss {counts['loss'] / total:.2f}"
            f"  | format failed {len(format_fail)}, of those content "
            f"win/tie {kept:.2f}"
        )
    print("\n2x - 1x in content win/tie share, per seed")
    for seed in ("seed1", "seed2"):
        high, low = held.get(f"2x_{seed}"), held.get(f"1x_{seed}")
        if not (high and low):
            continue
        draws = [
            mean(rng.choices(high, k=len(high)))
            - mean(rng.choices(low, k=len(low)))
            for _ in range(BOOTSTRAPS)
        ]
        print(f"  {seed}: {mean(high) - mean(low):+.3f} {ci_text(draws)}")


def model_order(model):
    scale, _, seed = model.partition("_")
    return (DOSE_ORDER.index(scale), seed)


if __name__ == "__main__":
    if sys.argv[1] == "B":
        analyse_b()
    else:
        analyse_a(sys.argv[1])
